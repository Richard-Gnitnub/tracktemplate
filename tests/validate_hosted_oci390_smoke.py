"""Prove Docker smoke wiring and failure handling offline."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools import hosted_oci390_smoke as smoke


class DockerSmokeControls(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory(prefix="tt-oci390-smoke-controls-")
        self.addCleanup(directory.cleanup)
        self.env = {
            "GITHUB_ACTIONS": "true",
            "GITHUB_REPOSITORY": "Richard-Gnitnub/tracktemplate",
            "GITHUB_EVENT_NAME": "workflow_dispatch",
            "GITHUB_REF": "refs/heads/main",
            "GITHUB_RUN_ATTEMPT": "1",
            "GITHUB_SHA": "a" * 40,
            "OCI390_SMOKE_SHA": "a" * 40,
            "GITHUB_RUN_ID": "12",
            "RUNNER_TEMP": str(Path(directory.name).resolve()),
        }
        self.work, self.identity = smoke._dispatch(self.env)
        self.calls = []
        self.present = False
        self.container = None
        self.image = "sha256:" + "b" * 64
        self.container_id = "c" * 64
        self.fail_start = False

    def _docker(self, binary, *args, **kwargs):
        self.assertEqual(binary, smoke.guard.DOCKER)
        self.calls.append(args)
        if args[0] == "info":
            return "systemd 2"
        if args[0] == "image":
            if args[1] == "inspect" and self.present:
                return f"{self.image} linux/amd64"
            if args[1] == "inspect":
                raise subprocess.CalledProcessError(1, args, stderr=b"No such image:")
            if args[1] == "pull":
                self.assertEqual(kwargs, {"timeout": 50})
                self.assertEqual(args[2:], (
                    "--platform", "linux/amd64", smoke.build.BASE_IMAGE,
                ))
                self.present = True
                return ""
            if args[1] == "rm":
                self.assertEqual(args[2:], (smoke.build.BASE_IMAGE,))
                self.present = False
                return ""
        if args[:2] == ("container", "ls"):
            return self.container_id if self.container else ""
        if args[:2] == ("container", "create"):
            self._create(args)
            return self.container_id
        self.assertEqual(args[-1], self.container_id)
        if args[1] == "start":
            if self.fail_start:
                raise subprocess.CalledProcessError(1, args, stderr=b"/private/daemon-output")
            for target, path, content in (
                ("/profile", "witness", "tracktemplate\n"),
                ("/evidence", "sentinel", smoke.SENTINEL + "\n"),
            ):
                (self.mounts[target] / path).write_text(content, encoding="ascii")
            return self.container_id
        if args[1] == "inspect":
            return json.dumps([self.container])
        if args[1] == "wait":
            return "0"
        if args[1] == "logs":
            return smoke.SENTINEL
        if args[1] == "rm":
            self.assertEqual(args[2], "--force")
            self.container = None
            return self.container_id
        self.fail(f"Unexpected Docker command: {args}")

    def _create(self, args):
        name = args[args.index("--name") + 1]
        self.assertEqual(name, "tracktemplate-oci390-smoke-12")
        self.assertEqual(args[-3:], (self.image, "-ec", smoke.ENTRY))
        self.assertIn("--read-only", args)
        self.assertEqual([value for flag, value in zip(args, args[1:]) if flag == "--log-opt"],
                         ["max-size=256k", "max-file=1", "compress=false"])
        self.mounts = {}
        mount_records = []
        for flag, value in zip(args, args[1:]):
            if flag != "--mount":
                continue
            _, source, target, *readonly = value.split(",")
            path = source.removeprefix("source=")
            destination = target.removeprefix("target=")
            self.mounts[destination] = Path(path)
            self.assertEqual(readonly, ["readonly"] if destination == "/control" else [])
            mount_records.append({
                "Type": "bind", "Source": path, "Destination": destination, "RW": not readonly,
            })
        self.assertEqual(set(self.mounts), {"/control", "/profile", "/evidence"})
        self.container = {
            "Id": self.container_id, "Name": "/" + name, "Image": self.image,
            "Config": {
                "User": f"{os.getuid()}:{os.getgid()}",
                "Labels": {"org.tracktemplate.oci390": name},
            },
            "HostConfig": {
                "NetworkMode": "none", "IpcMode": "private", "ReadonlyRootfs": True,
                "Privileged": False, "CapDrop": ["ALL"], "Memory": 4096 * 1024**2,
                "MemorySwap": 4096 * 1024**2, "CpuPeriod": 100000, "CpuQuota": 100000,
                "PidsLimit": 128, "RestartPolicy": {"Name": "no", "MaximumRetryCount": 0},
                "SecurityOpt": ["no-new-privileges"], "LogConfig": smoke.guard.CONTAINER_LOGGING,
            },
            "Mounts": mount_records,
        }

    def _run(self):
        with (patch.object(smoke.guard, "_text", side_effect=self._docker),
              patch.object(smoke.guard, "_empty_group", return_value=True)):
            outcome = smoke._run(self.work, self.identity)
        return outcome

    def test_shared_guard_and_exact_readback(self):
        self.assertTrue(self._run())
        self.assertEqual({path.name for path in self.work.iterdir()}, {smoke.REPORT})
        self.assertIsNone(self.container)
        self.assertFalse(self.present)
        readback = self.work / "readback"
        readback.mkdir()
        downloaded = readback / smoke.REPORT
        shutil.copyfile(self.work / smoke.REPORT, downloaded)
        smoke._verify(self.work, self.identity)
        extra = readback / "extra"
        extra.touch()
        with self.assertRaisesRegex(smoke.guard.GuardFailure, "smoke-readback-members"):
            smoke._verify(self.work, self.identity)
        extra.unlink()
        with downloaded.open("a", encoding="ascii") as stream:
            stream.write("\n")
        with self.assertRaisesRegex(smoke.guard.GuardFailure, "smoke-readback-bytes"):
            smoke._verify(self.work, self.identity)

    def test_start_failure_retains_only_fixed_operation_and_cleans_owned_resources(self):
        self.present = True
        self.fail_start = True
        self.assertFalse(self._run())
        contents = (self.work / smoke.REPORT).read_text(encoding="ascii")
        report = json.loads(contents)
        self.assertEqual(report["operation"], "container-start")
        self.assertEqual(report["status"], "FAIL")
        self.assertTrue(all(report["cleanup"].values()))
        self.assertNotIn("/private/daemon-output", contents)
        self.assertIsNone(self.container)
        self.assertTrue(self.present)
        self.assertFalse(any(args[:2] == ("image", "rm") for args in self.calls))

    def test_dispatch_requires_first_attempt_on_exact_protected_commit(self):
        for name, value in (
            ("GITHUB_EVENT_NAME", "pull_request"), ("GITHUB_REF", "refs/heads/staging"),
            ("GITHUB_RUN_ATTEMPT", "2"), ("OCI390_SMOKE_SHA", "d" * 40),
        ):
            with self.subTest(name=name):
                with self.assertRaisesRegex(smoke.guard.GuardFailure, "smoke-dispatch"):
                    smoke._dispatch(dict(self.env, **{name: value}))

    def test_workflow_is_manual_bounded_and_reads_back_by_uploaded_id(self):
        workflow = (ROOT / ".github/workflows/oci390-docker-smoke.yml").read_text()
        for contract in (
            "on:\n  workflow_dispatch:\n", "github.run_attempt == 1",
            "inputs.commit == github.sha", "github.ref == 'refs/heads/main'",
            "runs-on: ubuntu-24.04", "timeout-minutes: 5", "retention-days: 30",
            "OCI390_ARTIFACT_ID: ${{ steps.upload.outputs.artifact-id }}",
            "artifact-ids: ${{ steps.upload.outputs.artifact-id }}",
            "github-token: ${{ github.token }}",
            "repository: ${{ github.repository }}", "run-id: ${{ github.run_id }}",
            "python3 -B tools/hosted_oci390_artifact.py",
            "python3 -B tools/hosted_oci390_smoke.py verify",
        ):
            self.assertIn(contract, workflow)
        for prohibited in ("  pull_request:", "  push:", "AppImage", "FreeCAD"):
            self.assertNotIn(prohibited, workflow)
        self.assertEqual(
            smoke.build.RECIPE.read_text(encoding="utf-8").splitlines()[0].split()[1],
            smoke.build.BASE_IMAGE,
        )


if __name__ == "__main__":
    unittest.main()
