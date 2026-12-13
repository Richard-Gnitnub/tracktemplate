"""Check XO-001 hosted inputs and readiness without starting FreeCAD."""

from contextlib import redirect_stderr
from hashlib import sha256
from io import BytesIO, StringIO
import json
import os
from pathlib import Path
import sys
import tarfile
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import hosted_xo001_svg_gui as entry


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools import hosted_xo001_svg_validation as hosted  # noqa: E402
from tools import stage_xo001_svg_workbench as staging  # noqa: E402


def identity(data):
    return {"bytes": len(data), "sha256": sha256(data).hexdigest()}


class HostedXo001Controls(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory(prefix="tracktemplate-xo001-controls-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.inputs = {
            "input.FCStd": b"synthetic fixture",
            (staging.ADDON_ROOT / staging.CONTRACT).as_posix(): b"test-only contract",
            staging.STAGE_MANIFEST: b"synthetic staging manifest",
        }
        self.members = {name: identity(data) for name, data in self.inputs.items()}

    def test_prepare_logs_only_a_bounded_failure_code(self):
        for message, reason in (
            ("XO-001 dispatch scope differs", "dispatch-scope"),
            ("Untrusted detail", "preflight-error"),
        ):
            output = StringIO()
            with (patch.object(sys, "argv", ["launcher", "prepare"]),
                  patch.object(hosted.os, "umask"),
                  patch.object(hosted.resource, "setrlimit"),
                  patch.object(hosted, "_host", side_effect=ValueError(message)),
                  redirect_stderr(output)):
                self.assertEqual(hosted.main(), 1)
            self.assertEqual(output.getvalue(),
                             f"TRACKTEMPLATE_XO001_PREPARE_FAILURE={reason}\n")

    def test_finish_preserves_failure_when_a_stage_summary_is_torn(self):
        evidence = self.root / "evidence"
        evidence.mkdir()
        (self.root / "private").mkdir()
        (evidence / "installer-result.json").write_bytes(b"[]")
        (evidence / "run-result.json").write_bytes(b'{"status":')
        cleanup = {"installer": True, "display": True, "freecad": True, "scratch": False}
        with (patch.object(hosted, "_cleanup_proof", return_value=cleanup),
              patch.dict(os.environ, XO001_INSTALL_OUTCOME="success",
                         XO001_ACQUIRE_OUTCOME="success", XO001_RUN_OUTCOME="cancelled")):
            hosted._finish(self.root, {"run_id": "123"})
        with tarfile.open(self.root / hosted.ARCHIVE, "r:") as archive:
            self.assertEqual(archive.getnames(), ["result.json"])
            with archive.extractfile("result.json") as report:
                result = json.load(report)
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["outcomes"]["run"], "cancelled")
        self.assertEqual(result["summary_errors"]["install"], "unreadable")
        self.assertEqual(result["summary_errors"]["run"], "unreadable")
        self.assertTrue(all(result["cleanup"].values()))
        self.assertFalse(evidence.exists())

    def make_archive(self, parts):
        archive = self.root / "public.tar"
        with tarfile.open(archive, "w", format=tarfile.USTAR_FORMAT) as target:
            for name, data in parts:
                member = tarfile.TarInfo(name)
                member.mode = 0o400
                if data is None:
                    member.type = tarfile.SYMTYPE
                    member.linkname = "input.FCStd"
                    target.addfile(member)
                else:
                    member.size = len(data)
                    target.addfile(member, BytesIO(data))
        return archive, {"asset_id": 1, **identity(archive.read_bytes())}

    def test_extracts_the_exact_frozen_members(self):
        archive, source = self.make_archive(sorted(self.inputs.items()))
        stage = self.root / "received"
        with patch.multiple(hosted, SOURCE=source, MEMBERS=self.members):
            hosted._extract(archive, stage)
        actual = {
            path.relative_to(stage).as_posix(): path.read_bytes()
            for path in stage.rglob("*") if path.is_file()
        }
        self.assertEqual(actual, self.inputs)

    def test_rejects_archive_identity_before_extraction(self):
        archive, source = self.make_archive(sorted(self.inputs.items()))
        stage = self.root / "rejected"
        for wrong in (dict(source, sha256="0" * 64),
                      dict(source, bytes=source["bytes"] + 1)):
            with self.subTest(wrong=wrong), patch.multiple(
                hosted, SOURCE=wrong, MEMBERS=self.members,
            ), self.assertRaises(ValueError):
                hosted._extract(archive, stage)
            self.assertFalse(stage.exists())

    def test_rejects_wrong_members_even_with_matching_outer_identity(self):
        parts = sorted(self.inputs.items())
        cases = (
            parts + [("raw-local-reference.json", b"extra")],
            parts + [parts[0]],
            [(name, data) for name, data in parts if name != "input.FCStd"],
            [(name, None if name == "input.FCStd" else data) for name, data in parts],
            [(name, b"synthetic Fixture" if name == "input.FCStd" else data)
             for name, data in parts],
        )
        for index, case in enumerate(cases):
            archive, source = self.make_archive(case)
            stage = self.root / f"rejected-{index}"
            with self.subTest(case=index), patch.multiple(
                hosted, SOURCE=source, MEMBERS=self.members,
            ), self.assertRaises((ValueError, tarfile.TarError)):
                hosted._extract(archive, stage)
            self.assertFalse(stage.exists())

    def test_host_requires_the_first_attempt_of_the_bound_dispatch(self):
        source = "a" * 40
        repo = "Richard-Gnitnub/tracktemplate"
        ref = "refs/heads/agent/xo001-svg-hosted"
        environ = {
            "GITHUB_ACTIONS": "true", "RUNNER_ENVIRONMENT": "github-hosted",
            "GITHUB_RUN_ATTEMPT": "1", "GITHUB_EVENT_NAME": "workflow_dispatch",
            "GITHUB_REPOSITORY": repo, "GITHUB_REF": ref,
            "RUNNER_OS": "Linux", "RUNNER_ARCH": "X64",
            "GITHUB_JOB": "xo001-svg-gui",
            "GITHUB_WORKFLOW_REF": f"{repo}/.github/workflows/l1-gui-validation.yml@{ref}",
            "XO001_DISPATCH_SHA": source, "GITHUB_SHA": source, "GITHUB_RUN_ID": "42",
            "GITHUB_EVENT_PATH": str(self.root / "event.json"),
            "GITHUB_WORKSPACE": str(ROOT), "RUNNER_TEMP": str(self.root),
        }
        event = {
            "inputs": {
                "workload": "xo001-svg", "stage": "gui",
                "lifecycle_diagnostic": "false", "xo001_dispatch_sha": source,
            },
            "repository": {"full_name": repo, "private": False},
        }

        def git(directory, *args):
            self.assertEqual(directory, ROOT)
            return source if args == ("rev-parse", "HEAD") else ""

        with (patch.object(hosted.os, "getuid", return_value=1000),
              patch.object(hosted.os, "uname", return_value=SimpleNamespace(machine="x86_64")),
              patch.object(Path, "read_text", return_value='ID=ubuntu\nVERSION_ID="24.04"\n'),
              patch.object(hosted.controls, "_read", return_value=event),
              patch.object(hosted.controls, "_git", side_effect=git),
              patch.object(hosted.controls, "_directory", side_effect=lambda path: path),
              patch.object(hosted.controls, "_regular", return_value=SimpleNamespace(st_size=1))):
            work, record = hosted._host(environ)
            self.assertEqual(work, self.root / "l1-gui-42")
            self.assertEqual(record["attempt"], 1)
            self.assertEqual(record["dispatch_sha"], source)
            for changes in (
                {"GITHUB_RUN_ATTEMPT": "2"},
                {"XO001_DISPATCH_SHA": "b" * 40},
                {"GITHUB_REF": "refs/heads/main"},
                {"RUNNER_ENVIRONMENT": "self-hosted"},
                {"RUNNER_DEBUG": "1"},
            ):
                with self.subTest(changes=changes), self.assertRaises(ValueError):
                    hosted._host(dict(environ, **changes))

    def test_native_entry_verifies_bytes_and_claims_once(self):
        fixture = self.root / "input.FCStd"
        fixture.write_bytes(b"known")
        scope = {"inputs": {fixture.name: identity(b"known")}}
        manifest = json.dumps(scope).encode()
        (self.root / "stage-manifest.json").write_bytes(manifest)
        claim = self.root / "native-entry-claim.json"
        with patch.object(entry, "STAGE_SHA256", identity(manifest)["sha256"]):
            fixture.write_bytes(b"wrong")
            with self.assertRaises(RuntimeError):
                entry._stage_scope(self.root)
            self.assertFalse(claim.exists())

            fixture.write_bytes(b"known")
            self.assertEqual(entry._stage_scope(self.root), scope)
            self.assertEqual(json.loads(claim.read_bytes()), {
                "attempt": 1,
                "stage_manifest_sha256": identity(manifest)["sha256"],
            })
            with self.assertRaises(FileExistsError):
                entry._stage_scope(self.root)

    def test_guard_arguments_bind_the_staged_profile_and_drop_ambient_secrets(self):
        sealed = self.root / "stage"
        profile = sealed / "profile"
        macro = self.root / "entry.FCMacro"
        environ = {
            "HOME": "/home/runner", "USER": "runner", "LOGNAME": "runner",
            "XDG_RUNTIME_DIR": "/run/user/1001",
            "DBUS_SESSION_BUS_ADDRESS": "unix:path=/run/user/1001/bus",
            "GITHUB_ACTIONS": "true", "GITHUB_RUN_ID": "42",
            "GITHUB_SHA": "a" * 40, "GITHUB_RUN_ATTEMPT": "1",
            "XO001_READ_TOKEN": "test-only-token",
            "FREECAD_USER_DATA": "/unrelated-profile",
        }
        with patch.dict(os.environ, environ, clear=True):
            args, clean = hosted._profile_launch(self.root, sealed, macro)
        self.assertEqual(clean["DISPLAY"], hosted.gui.DISPLAY)
        self.assertEqual(clean["XAUTHORITY"], str(self.root / "display/Xauthority"))
        self.assertNotIn("XO001_READ_TOKEN", clean)
        self.assertNotIn("/unrelated-profile", str((args, clean)))
        self.assertNotIn("test-only-token", str((args, clean)))
        self.assertIn(f"--env=FREECAD_USER_DATA={profile / 'user-data'}", args)
        self.assertIn("--env=GALLIUM_DRIVER=llvmpipe", args)
        self.assertEqual(args[-5:], [
            "--user-cfg", str(profile / "user.cfg"),
            "--system-cfg", str(profile / "system.cfg"), str(macro),
        ])
        self.assertEqual(hosted.guard._payload_command(args)[-5:], args[-5:])

    def test_readiness_requires_one_sentinel_and_live_software_renderer(self):
        receipt = {
            "schema_version": 1, "status": "PASS", "stage": "complete",
            "error_class": None, "runtime": entry.RUNTIME, "documents_remaining": 0,
            "renderer": {
                "gui_up": True, "widget_valid": True, "platform": "xcb",
                "vendor": "Mesa", "renderer": "llvmpipe (LLVM 20.1.2, 256 bits)",
                "version": "4.5 (Compatibility Profile) Mesa 25.0.7",
            },
        }
        path = self.root / "host-readiness.json"
        path.write_text(json.dumps(receipt), encoding="utf-8")
        sentinel = entry.READY.encode()
        self.assertEqual(hosted._readiness(path, [sentinel]), receipt)
        for log in ([], [sentinel, sentinel]):
            with self.subTest(log=log), self.assertRaises(ValueError):
                hosted._readiness(path, log)

        for invalid in (
            dict(receipt, documents_remaining=1),
            dict(receipt, renderer={**receipt["renderer"], "platform": "offscreen"}),
            dict(receipt, renderer={**receipt["renderer"], "renderer": "hardware"}),
            dict(receipt, renderer={**receipt["renderer"], "widget_valid": False}),
        ):
            path.write_text(json.dumps(invalid), encoding="utf-8")
            with self.subTest(invalid=invalid), self.assertRaises(
                (ValueError, AssertionError),
            ):
                hosted._readiness(path, [sentinel])


if __name__ == "__main__":
    unittest.main()
