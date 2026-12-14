"""Prove the issue 390 readiness entry and evidence boundary offline."""

import contextlib
import errno
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools import hosted_oci390_readiness as entry  # noqa: E402
from tools import hosted_oci390_xo001_probe as comparison_probe  # noqa: E402

PRIVATE_FAILURE_DETAIL = "/home/runner/not-for-publication"


class HostedOciReadiness(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="tracktemplate-oci390-controls-")
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name).resolve() / "oci390-1"
        self.identity = {
            "scope": entry.SCOPE, "dispatch_sha": "a" * 40, "run_id": "1", "attempt": 1,
        }
        entry._prepare(self.work)

    def test_control_boundary_contains_only_the_probe_and_import_helpers(self):
        control = entry._stage_control(self.work / "private")
        self.assertEqual(
            {p.relative_to(control).as_posix() for p in control.rglob("*") if p.is_file()},
            set(entry.CONTROL_FILES) | {"Readiness.FCMacro"},
        )
        for name in entry.CONTROL_FILES:
            self.assertEqual((control / name).read_bytes(), (ROOT / name).read_bytes())

    def test_prepare_refuses_to_reuse_run_directory(self):
        with self.assertRaises(FileExistsError):
            entry._prepare(self.work)

    def test_build_failure_seals_safe_summary_and_no_scratch(self):
        with (
            patch.object(entry, "_reserve", return_value=entry.HEADROOM),
            patch.object(entry.build, "prepare",
                         side_effect=entry.build.BuildError("appimage-identity")),
            patch.object(entry.guard, "run") as run,
        ):
            self.assertEqual(entry._run(self.work, self.identity), 1)
            run.assert_not_called()
        (self.work / "private" / "unapproved.log").write_text("not for publication")
        self._finish("failure")
        report = self._report()
        self.assertEqual((report["status"], report["failure"]), ("FAIL", "appimage-identity"))
        self.assertTrue(all(report["cleanup"].values()))
        self.assertEqual(list(self.work.iterdir()), [self.work / entry.REPORT])
        self.assertNotIn("not for publication", (self.work / entry.REPORT).read_text())

    def test_candidate_identity_rejects_an_appimage_pin_change(self):
        _, _, _, tag = entry.build._names(self.identity["run_id"])
        report = dict(entry.build._pins(tag), image_id="sha256:" + "b" * 64,
                      elapsed_seconds=1.0)
        entry.build.validate_report(report, self.identity["run_id"])
        report["appimage_sha256"] = "d" * 64
        with self.assertRaises(entry.build.BuildError):
            entry.build.validate_report(report, self.identity["run_id"])

    def test_container_create_disables_compression_with_one_bounded_log_file(self):
        guard = entry.guard
        owner = {"name": "tracktemplate-oci390-1", "image": "sha256:" + "b" * 64}
        with (patch.object(guard, "X_SOCKET", self.work),
              patch.object(guard, "_text", return_value="1" * 64) as command):
            guard._create(owner, self.work, self.work, self.work, self.work)
        args = command.call_args.args
        self.assertEqual([value for flag, value in zip(args, args[1:]) if flag == "--log-driver"],
                         ["local"])
        self.assertCountEqual([value for flag, value in zip(args, args[1:]) if flag == "--log-opt"],
                              ["max-size=256k", "max-file=1", "compress=false"])

    def test_container_configuration_requires_exact_bounded_log_settings(self):
        guard = entry.guard
        options = {"max-size": "256k", "max-file": "1", "compress": "false"}
        host = {
            "NetworkMode": "none", "IpcMode": "private", "ReadonlyRootfs": True,
            "Privileged": False, "CapDrop": ["ALL"], "Memory": guard.MEMORY,
            "MemorySwap": guard.MEMORY, "CpuPeriod": 100000, "CpuQuota": 100000,
            "PidsLimit": 128, "RestartPolicy": {"Name": "no", "MaximumRetryCount": 0},
            "SecurityOpt": ["no-new-privileges"],
            "LogConfig": {"Type": "local", "Config": options},
        }
        record = {
            "HostConfig": host, "Config": {"User": f"{os.getuid()}:{os.getgid()}"},
            "Mounts": [
                {"Type": "bind", "Source": str(self.work), "Destination": target, "RW": writable}
                for target, writable in (
                    ("/control", False), ("/profile", True), ("/evidence", True),
                    ("/run/oci390/Xauthority", False), ("/tmp/.X11-unix/X99", False),
                )
            ],
        }
        mounts = (self.work, self.work, self.work, self.work)
        with patch.object(guard, "X_SOCKET", self.work):
            guard._verify_configuration(record, *mounts)
            for driver, config in (
                ("local", {"max-size": "256k", "max-file": "1"}),
                ("local", dict(options, compress="true")),
                ("local", dict(options, **{"max-size": "512k"})),
                ("json-file", options),
            ):
                with self.subTest(driver=driver, config=config):
                    host["LogConfig"] = {"Type": driver, "Config": config}
                    with self.assertRaisesRegex(guard.GuardFailure, "container-configuration"):
                        guard._verify_configuration(record, *mounts)

    def test_xo001_container_verifies_readonly_inputs_and_fixed_entry(self):
        guard = entry.guard
        owner = {"name": "tracktemplate-oci390-1", "image": "sha256:" + "b" * 64}
        profile, control, stage = (self.work / name for name in
                                   ("profile", "control", "stage"))
        authority, socket = (self.work / name for name in ("Xauthority", "X99"))
        addon = "profile/user-data/Mod/tracktemplate_dev"
        for path in (profile, control, stage / addon):
            path.mkdir(parents=True)
        for path in (stage / "input.FCStd", stage / "stage-manifest.json",
                     authority, socket):
            path.touch()
        mounts = {
            "/control": (control, False), "/profile": (profile, True),
            "/evidence": (stage, True), "/run/oci390/Xauthority": (authority, False),
            "/tmp/.X11-unix/X99": (socket, False),
            "/evidence/input.FCStd": (stage / "input.FCStd", False),
            "/evidence/stage-manifest.json": (stage / "stage-manifest.json", False),
            f"/evidence/{addon}": (stage / addon, False),
        }
        with (patch.object(guard, "X_SOCKET", socket),
              patch.object(guard, "_text", return_value="1" * 64) as command):
            guard._create(owner, profile, control, stage, authority, xo001=True)
            args = command.call_args.args
        self.assertCountEqual(
            [value for flag, value in zip(args, args[1:]) if flag == "--mount"],
            [f"type=bind,source={src},target={target}" + ("" if rw else ",readonly")
             for target, (src, rw) in mounts.items()],
        )
        self.assertEqual(args[-2:], ("-ec", guard.XO001_ENTRY))
        self.assertIn("/control/XO001.FCMacro", args[-1])
        self.assertIn("/profile/start", args[-1])
        self.assertIn("/evidence/profile/user.cfg", args[-1])
        env = [value for flag, value in zip(args, args[1:]) if flag == "--env"]
        self.assertIn("FREECAD_USER_DATA=/evidence/profile/user-data", env)
        record = {
            "HostConfig": {
                "NetworkMode": "none", "IpcMode": "private", "ReadonlyRootfs": True,
                "Privileged": False, "CapDrop": ["ALL"], "Memory": guard.MEMORY,
                "MemorySwap": guard.MEMORY, "CpuPeriod": 100000, "CpuQuota": 100000,
                "PidsLimit": 128, "RestartPolicy": {"Name": "no", "MaximumRetryCount": 0},
                "SecurityOpt": ["no-new-privileges"], "LogConfig": guard.CONTAINER_LOGGING,
            },
            "Config": {
                "User": f"{os.getuid()}:{os.getgid()}", "Entrypoint": ["/bin/sh"],
                "Cmd": ["-ec", args[-1]], "WorkingDir": "/evidence/profile/cwd",
                "Env": env,
            },
            "Mounts": [
                {"Type": "bind", "Source": str(src), "Destination": target, "RW": rw}
                for target, (src, rw) in mounts.items()
            ],
        }
        options = (record, profile, control, stage, authority)
        with patch.object(guard, "X_SOCKET", socket):
            guard._verify_configuration(*options, xo001=True)
            record["Mounts"][-1]["RW"] = True
            with self.assertRaisesRegex(guard.GuardFailure, "container-configuration"):
                guard._verify_configuration(*options, xo001=True)
            record["Mounts"][-1]["RW"] = False
            env.append("FREECAD_USER_DATA=/profile/user-data")
            with self.assertRaisesRegex(guard.GuardFailure, "xo001-container-configuration"):
                guard._verify_configuration(*options, xo001=True)

    def test_xo001_requires_both_distinct_native_sentinels_once(self):
        guard = entry.guard
        ready, export = guard.XO001_READY + b"\n", guard.XO001_SENTINEL + b"\n"
        guard._check_sentinels(ready + export, xo001=True)
        for malformed in (ready, export, ready + ready + export,
                          ready + export + export, ready + export + bytes(64 * 1024)):
            with self.subTest(length=len(malformed)):
                with self.assertRaisesRegex(guard.GuardFailure, "probe-sentinel"):
                    guard._check_sentinels(malformed, xo001=True)
        guard._check_sentinels(guard.PROBE_SENTINEL + b"\n", xo001=False)

    def test_menu_guard_requires_the_menu_sentinel_and_rejects_export(self):
        guard = entry.guard
        ready = guard.XO001_READY + b"\n"
        export = guard.XO001_SENTINEL + b"\n"
        menu = guard.XO001_MENU_SENTINEL + b"\n"
        guard._check_sentinels(ready + menu, xo001=True, menu_only=True)
        for log, menu_only in (
            (ready + export, True), (ready + menu, False),
            (ready + export + menu, True), (ready + export + menu, False),
            (ready + menu + menu, True), (menu, True),
        ):
            with self.subTest(log=log, menu_only=menu_only):
                with self.assertRaisesRegex(guard.GuardFailure, "probe-sentinel"):
                    guard._check_sentinels(log, xo001=True, menu_only=menu_only)

    def test_menu_probe_loads_only_the_controlled_menu_entry(self):
        stage = self.work / "private" / "stage"
        scope = {"scope": "verified"}
        calls = []

        def start(path, config):
            calls.append((path, config))

        with patch.object(comparison_probe, "run_path", return_value={"start": start}) as load:
            comparison_probe._load_driver(stage, scope, None, menu_only=True)

        control = Path(comparison_probe.__file__).with_name("hosted_oci390_xo001_menu.py")
        load.assert_called_once_with(str(control))
        self.assertEqual(calls, [(stage, scope)])

    def test_probe_failure_is_safe_to_publish_and_rejects_extra_detail(self):
        receipt = {
            "schema_version": 1, "stage": "window", "status": "FAIL",
            "runtime_check": "qt-core", "error_class": "ImportError",
            "profile_isolated": False, "runtime": None, "renderer": None,
            "documents_remaining": None,
        }
        self.assertEqual(entry.probe.validate_receipt(receipt), receipt)
        with self.assertRaises(ValueError):
            entry.probe.validate_receipt(dict(receipt, path="/home/runner/private"))

    def test_container_create_failure_names_its_gate_operation(self):
        self._check_gate_failure("container-create", self._command_error(), "command-exit", 1)

    def test_deadline_arm_failure_names_its_gate_operation(self):
        self._check_gate_failure("deadline-arm", self._command_error(), "command-exit", 1)

    def test_container_start_failure_names_its_gate_operation(self):
        self._check_gate_failure("container-start", self._command_error(), "command-exit", 1)

    def test_container_start_failure_records_safe_owned_state_before_cleanup(self):
        cli = subprocess.CalledProcessError(
            1, [PRIVATE_FAILURE_DETAIL],
            stderr=f"OCI runtime create failed: {PRIVATE_FAILURE_DETAIL}".encode(),
        )
        state = {
            "Status": "created", "ExitCode": 128,
            "Error": (
                "OCI runtime create failed: error mounting /tmp/.X11-unix/X99: "
                f"not a directory: {PRIVATE_FAILURE_DETAIL}"
            ),
        }
        report, calls = self._check_gate_failure(
            "container-start", cli, "command-exit", 1, start_inspect={"State": state},
        )
        diagnostic = report["docker_start_failure"]
        self.assertEqual(set(diagnostic), {
            "state", "container_exit_code", "cli_error", "daemon_error",
        })
        self.assertEqual(diagnostic["state"], "created")
        self.assertEqual(diagnostic["container_exit_code"], 128)
        self.assertIn("oci-runtime", diagnostic["cli_error"])
        self.assertTrue({"oci-runtime", "mount-not-directory", "x11-socket"}
                        <= set(diagnostic["daemon_error"]))
        self.assertEqual(calls, [
            ("inspect", None), ("inspect", "1" * 64), ("cleanup", None),
        ])
        self.assertNotIn("/tmp/.X11-unix/X99", (self.work / entry.REPORT).read_text())

    def test_failed_start_inspect_preserves_original_gate_failure(self):
        cli = self._command_error()
        inspect_error = subprocess.CalledProcessError(
            17, [PRIVATE_FAILURE_DETAIL], stderr=PRIVATE_FAILURE_DETAIL.encode(),
        )
        report, calls = self._check_gate_failure(
            "container-start", cli, "command-exit", 1, start_inspect=inspect_error,
        )
        diagnostic = report["docker_start_failure"]
        self.assertIsNone(diagnostic["state"])
        self.assertIsNone(diagnostic["container_exit_code"])
        self.assertEqual(diagnostic["daemon_error"], [])
        self.assertEqual(calls, [
            ("inspect", None), ("inspect", "1" * 64), ("cleanup", None),
        ])

    def test_cgroup_limits_failure_names_its_gate_operation(self):
        error = PermissionError(errno.EACCES, PRIVATE_FAILURE_DETAIL)
        self._check_gate_failure("cgroup-limits", error, "os-error", errno.EACCES)

    def test_gate_failure_survives_cleanup_exception(self):
        self._check_gate_failure(
            "deadline-arm", self._command_error(), "command-exit", 1,
            cleanup_error=OSError(errno.EIO, PRIVATE_FAILURE_DETAIL),
        )

    def test_unrecognised_gate_diagnostic_is_omitted(self):
        entry.files._record(self.work / "evidence" / "journal.json", {
            "phase": "guarded-readiness", "error": "guarded-readiness",
            "assessment": {"guard_stage": "gate", "gate_failure": {
                "operation": "container-create", "kind": "command-exit", "code": 1,
                "reason": PRIVATE_FAILURE_DETAIL,
            }},
        })
        self._finish("failure")
        self.assertEqual(self._report()["status"], "FAIL")
        self.assertIsNone(self._report()["gate_failure"])
        self.assertNotIn(PRIVATE_FAILURE_DETAIL, (self.work / entry.REPORT).read_text())

    def test_cleanup_failure_cannot_convert_valid_probe_into_pass(self):
        probe_directory = self.work / "private" / "probe"
        probe_directory.mkdir()
        (probe_directory / entry.REPORT).write_text('{"status": "PASS"}')
        entry.files._record(self.work / "evidence" / "journal.json", {
            "phase": "complete", "build": {"image_id": "sha256:" + "a" * 64},
            "assessment": {"guard_stage": "complete", "guard": {"samples": 2}},
        })
        with (
            patch.object(entry.probe, "validate_receipt", side_effect=lambda receipt: receipt),
            patch.object(entry.build, "validate_report"),
            patch.object(entry.guard, "validate_guard_report"),
        ):
            self._finish("success", container_clean=False)
        report = self._report()
        self.assertEqual(report["status"], "FAIL")
        self.assertFalse(report["cleanup"]["container"])
        self.assertFalse(report["cleanup"]["scratch"])

    def test_final_check_rejects_different_readback_and_preserves_failure_exit(self):
        self._finish("cancelled")
        report = self.work / entry.REPORT
        readback = self.work / "readback"
        readback.mkdir()
        shutil.copyfile(report, readback / entry.REPORT)
        environment = {
            "OCI390_UPLOAD": "success", "OCI390_READBACK": "success",
            "OCI390_ARTIFACT_ID": "17",
        }
        with contextlib.redirect_stdout(io.StringIO()) as stdout:
            self.assertEqual(entry._verify(self.work, self.identity, environment), 1)
        self.assertIn("TRACKTEMPLATE_OCI390_PRESERVED_SHA256=", stdout.getvalue())
        (readback / entry.REPORT).write_bytes(report.read_bytes() + b" ")
        with self.assertRaises(ValueError):
            entry._verify(self.work, self.identity, environment)

    def test_workflow_remains_manual_serial_and_limits_artifact_to_report(self):
        text = (ROOT / entry.WORKFLOW).read_text()
        shared, job = text.split("\n  oci390-readiness:\n", 1)
        job = job.split("\n  oci390-xo001-comparison:\n", 1)[0]
        self.assertIn("workflow_dispatch:", shared)
        self.assertIn("group: issue230-native-geometry\n  cancel-in-progress: false", shared)
        for constraint in (
            "inputs.workload == 'xo001-svg'", "inputs.stage == 'readiness'",
            "inputs.lifecycle_diagnostic == false", "inputs.xo001_dispatch_sha == github.sha",
            "github.ref == 'refs/heads/agent/oci390-readiness'", "github.run_attempt == 1",
            "runs-on: ubuntu-24.04", "timeout-minutes: 30", "retention-days: 30",
            "path: ${{ runner.temp }}/oci390-${{ github.run_id }}/readiness.json",
            "artifact-ids: ${{ steps.oci390_upload.outputs.artifact-id }}",
        ):
            self.assertIn(constraint, job)
        self.assertNotIn("secrets.", job)
        self.assertNotIn("continue-on-error:", job)

    def _command_error(self):
        output = PRIVATE_FAILURE_DETAIL.encode()
        return subprocess.CalledProcessError(1, [PRIVATE_FAILURE_DETAIL],
                                             output=output, stderr=output)

    def _check_gate_failure(self, operation, error, kind, code, *,
                            start_inspect=None, cleanup_error=None):
        guard = entry.guard
        _, _, _, tag = entry.build._names(self.identity["run_id"])
        build = dict(entry.build._pins(tag), image_id="sha256:" + "b" * 64, elapsed_seconds=1.0)
        group = Path("/sys/fs/cgroup/fake")
        calls = []
        inspect_results = iter((None, start_inspect or {"State": {"Pid": 2}}))

        def command(*args, **kwargs):
            if args[:2] == (guard.DOCKER, "info"):
                return "systemd 2"
            if args[:3] == (guard.DOCKER, "container", "start"):
                if operation == "container-start":
                    raise error
                return "1" * 64
            if args[:2] == ("dpkg-query", "-W"):
                return guard.XVFB_VERSION
            self.fail(f"Unexpected command in offline gate test: {args[0]}")

        def inspect(owner):
            calls.append(("inspect", owner.get("id")))
            result = next(inspect_results)
            if isinstance(result, Exception):
                raise result
            return result

        def cleanup_once(_work):
            calls.append(("cleanup", None))
            if cleanup_error is not None:
                raise cleanup_error
            return dict.fromkeys(("container", "deadline", "display"), True)

        with contextlib.ExitStack() as stack:
            for module, name, value in (
                (entry, "_reserve", entry.HEADROOM),
                (entry.build, "prepare", build),
                (guard, "_owner_name", "tracktemplate-oci390-1"),
                (guard, "_ensure_user_manager", None),
                (guard, "_mem_available", entry.HEADROOM),
                (guard.gui, "start_display", {}),
                (guard.gui, "_display_group", group),
                (guard.limits, "_sample", {}),
                (guard, "_verify_configuration", None),
                (guard, "_group", group),
            ):
                stack.enter_context(patch.object(module, name, return_value=value))
            for name, gate, value in (
                ("_create", "container-create", "1" * 64),
                ("_arm", "deadline-arm", None),
                ("_set_and_read", "cgroup-limits", guard.KERNEL_LIMITS),
            ):
                stack.enter_context(patch.object(
                    guard, name, return_value=value,
                    side_effect=error if gate == operation else None,
                ))
            stack.enter_context(patch.object(guard, "_user_bus", side_effect=contextlib.nullcontext))
            stack.enter_context(patch.object(guard, "_container", side_effect=inspect))
            stack.enter_context(patch.object(guard, "_text", side_effect=command))
            cleanup = stack.enter_context(patch.object(guard, "cleanup", side_effect=cleanup_once))
            self.assertEqual(entry._run(self.work, self.identity), 1)
            cleanup.assert_called_once_with(self.work)
        self.assertFalse((self.work / "private" / "profile" / "start").exists())
        self._finish("failure")
        report = self._report()
        self.assertEqual((report["status"], report["guard_stage"]), ("FAIL", "gate"))
        self.assertEqual(report["gate_failure"],
                         {"operation": operation, "kind": kind, "code": code, "reason": None})
        self.assertIsNone(report["probe"])
        self.assertTrue(all(report["cleanup"].values()))
        self.assertNotIn(PRIVATE_FAILURE_DETAIL, (self.work / entry.REPORT).read_text())
        return report, calls

    def _finish(self, outcome, *, container_clean=True):
        with (
            patch.object(entry.guard, "cleanup", return_value={
                "container": container_clean, "deadline": True, "display": True,
            }),
            patch.object(entry.build, "cleanup",
                         return_value=dict.fromkeys(("builder", "cache", "image", "scratch"), True)),
        ):
            entry._finish(self.work, self.identity, outcome)

    def _report(self):
        return json.loads((self.work / entry.REPORT).read_bytes())


if __name__ == "__main__":
    unittest.main()
