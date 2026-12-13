"""Check XO-001 hosted inputs and readiness without starting FreeCAD."""

from contextlib import redirect_stderr
from hashlib import sha256
from io import BytesIO, StringIO
import json
import os
from pathlib import Path
from runpy import run_path
import signal
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory
import time
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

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

    def test_finish_projects_a_large_successful_installer_receipt(self):
        evidence = self.root / "evidence"
        evidence.mkdir()
        (self.root / "private").mkdir()
        sample = {
            "memory.current": "1024", "memory.peak": "2048",
            "memory.events": "low 0\nhigh 0\nmax 0\noom 0\noom_kill 0",
            "memory.swap.current": "0",
            "memory.pressure": ("some avg10=0.00 avg60=0.00 avg300=0.00 total=0\n"
                                "full avg10=0.00 avg60=0.00 avg300=0.00 total=0"),
            "cpu.stat": "usage_usec 3000", "pids.current": "1",
            "cgroup.events": "populated 1", "cgroup.procs": "100",
            "monotonic_seconds": 0.5,
        }
        summary = {
            "status": "PASS", "cleanup": True, "exit_status": 0,
            "elapsed_seconds": 91.0,
            "resources": {"memory_peak_bytes": 2048, "cpu_usage_usec": 3000,
                          "tasks_peak": 1, "samples": 183},
        }
        receipt = evidence / "installer-result.json"
        hosted.installer._write(receipt, {**summary, "samples": [sample] * 183})
        self.assertGreater(receipt.stat().st_size, hosted.REPORT_LIMIT)
        self.assertLessEqual(receipt.stat().st_size, 1024**2)
        hosted.controls._installed(self.root)

        cleanup = {"installer": True, "display": True, "freecad": True, "scratch": False}
        with (patch.object(hosted, "_cleanup_proof", return_value=cleanup),
              patch.dict(os.environ, XO001_INSTALL_OUTCOME="success",
                         XO001_ACQUIRE_OUTCOME="skipped", XO001_RUN_OUTCOME="skipped")):
            hosted._finish(self.root, {"run_id": "123"})
        with tarfile.open(self.root / hosted.ARCHIVE, "r:") as archive:
            self.assertEqual(archive.getnames(), ["result.json"])
            self.assertLessEqual(archive.getmember("result.json").size, hosted.REPORT_LIMIT)
            with archive.extractfile("result.json") as report:
                result = json.load(report)
        self.assertEqual(result["installer"], summary)
        self.assertIsNone(result["summary_errors"]["install"])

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

    def test_native_macro_preserves_addon_import_order(self):
        sealed = self.root / "stage"
        (sealed / "profile").mkdir(parents=True)
        (self.root / "private").mkdir()
        addon = sealed / staging.ADDON_ROOT
        search_path = [str(addon), *sys.path]
        start = Mock()
        macro = hosted._create_entry(self.root, sealed)

        with (patch.object(sys, "path", search_path.copy()),
              patch("runpy.run_path", return_value={"start": start}) as load):
            run_path(str(macro))
            self.assertEqual(sys.path, search_path)

        load.assert_called_once_with(str(hosted.ENTRY))
        start.assert_called_once_with(sealed)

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

    def test_runtime_failure_retains_only_the_rejected_check_name(self):
        work = self.root / "work"
        stage = work / "private" / "stage"
        profile = stage / "profile"
        profile.mkdir(parents=True)
        env = {key: str(profile / value) for key, value in entry.PROFILE_ENV.items()}
        env["XDG_CONFIG_HOME"] = "/unwanted-flatpak-default/config"
        receipt = {"stage": "runtime", "error_class": "RuntimeError"}
        with patch.dict(os.environ, env), self.assertRaises(RuntimeError):
            entry._runtime(stage, None, receipt)
        (stage / "host-readiness.json").write_text(json.dumps(receipt), encoding="utf-8")
        self.assertEqual(hosted._diagnostic(work), {
            "entry_stage": "runtime",
            "entry_error_class": "RuntimeError",
            "runtime_check": "env-XDG_CONFIG_HOME",
        })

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

    def _isolated_xdg_profile(self):
        profile = self.root / "isolated profile's directory"
        profile.mkdir()
        paths = {
            key: str(profile / hosted.PROFILE_ENV[key])
            for key in hosted.XDG_VARS
        }
        for path in paths.values():
            Path(path).mkdir()
        return profile, paths

    def _observe_xdg_gate(self, guarded, defaults):
        """Release only a stopped shell whose payload is an inert probe."""
        arguments = guarded[guarded.index(hosted.guard.APP_ID) + 1:]
        self.assertEqual(arguments[-2], "FreeCAD")
        arguments[-2:-1] = [
            sys.executable, "-I", "-B", "-c",
            "import json, os, sys; print(json.dumps(["
            "{key: os.environ[key] for key in "
            "('XDG_CONFIG_HOME','XDG_DATA_HOME','XDG_CACHE_HOME')}, "
            "os.environ['PRESERVE'], sys.argv[1]]))",
        ]
        with subprocess.Popen(
            ["/bin/sh", *arguments], env={**defaults, "PRESERVE": "same"},
            text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        ) as child:
            try:
                deadline = time.monotonic() + 3
                while time.monotonic() < deadline:
                    pid, status = os.waitpid(child.pid, os.WNOHANG | os.WUNTRACED)
                    if pid:
                        if not os.WIFSTOPPED(status):
                            child.returncode = os.waitstatus_to_exitcode(status)
                            self.fail("Gate exited without stopping")
                        self.assertEqual(os.WSTOPSIG(status), signal.SIGSTOP)
                        break
                    time.sleep(0.01)
                else:
                    self.fail("Gate did not stop")
                self.assertEqual(child.stdout.readline(), hosted.guard.READY)
                child.send_signal(signal.SIGCONT)
                stdout, stderr = child.communicate(timeout=3)
            finally:
                if child.poll() is None:
                    child.kill()
                    child.wait(timeout=3)
        return child.returncode, stdout, stderr

    def test_xdg_handoff_exports_paths_after_the_sandbox_sets_defaults(self):
        profile, paths = self._isolated_xdg_profile()
        defaults = {key: f"/flatpak-default/{key}" for key in paths}
        argument = "literal proof with spaces"
        argv = [
            "flatpak", "run",
            *(f"--env={key}={path}" for key, path in paths.items()),
            hosted.guard.APP_ID, argument,
        ]
        builder = hosted.guard._payload_command
        baseline = builder(argv)
        corrected = hosted._xdg_payload_command(builder, argv, profile=profile)
        self.assertEqual(hosted.guard._payload_command(argv), baseline)
        for command, expected in ((baseline, defaults), (corrected, paths)):
            status, stdout, stderr = self._observe_xdg_gate(command, defaults)
            self.assertEqual((status, stderr), (0, ""))
            released, evidence = stdout.splitlines(keepends=True)
            self.assertEqual(released, hosted.guard.RELEASED)
            self.assertEqual(json.loads(evidence), [expected, "same", argument])
        Path(paths["XDG_CACHE_HOME"]).rmdir()
        status, stdout, stderr = self._observe_xdg_gate(corrected, defaults)
        self.assertEqual((status, stdout), (125, ""))
        self.assertIn("The isolated XDG directory is unavailable", stderr)

    def test_xdg_handoff_rejects_ambiguous_paths_and_wrong_entry(self):
        profile, paths = self._isolated_xdg_profile()
        options = [f"--env={key}={path}" for key, path in paths.items()]
        builder = hosted.guard._payload_command
        for wrong in (
            options[1:], options + [options[0]],
            ["--env=XDG_CONFIG_HOME=/wrong", *options[1:]],
            ["--command=FreeCADCmd", *options],
        ):
            with self.subTest(options=wrong), self.assertRaises(ValueError):
                hosted._xdg_payload_command(
                    builder, ["flatpak", "run", *wrong, hosted.guard.APP_ID],
                    profile=profile,
                )
        alias = self.root / "alias"
        alias.symlink_to(profile)
        with self.assertRaises(ValueError):
            hosted._xdg_payload_command(
                builder, ["flatpak", "run", *options, hosted.guard.APP_ID],
                profile=alias,
            )

    def test_timed_out_driver_retains_only_known_stdout_breadcrumbs(self):
        work = self.root / "work"
        guard_dir = work / "private" / "guard"
        guard_dir.mkdir(parents=True)
        (guard_dir / "stdout").write_bytes(
            b"TRACKTEMPLATE_XO001_SVG_STAGE=verify-installed-addon\n"
            b"TRACKTEMPLATE_XO001_ACTIVE_MODAL=none\n"
            b"TRACKTEMPLATE_XO001_SVG_STAGE=trigger-svg-once\n"
            b"TRACKTEMPLATE_XO001_ACTIVE_MODAL=other-message\n"
            b"TRACKTEMPLATE_XO001_ACTIVE_MODAL=/private/fixture\n"
            b"TRACKTEMPLATE_XO001_SVG_STAGE=unrecognised-checkpoint\n"
        )
        (guard_dir / "result.json").write_text(
            '{"failure_reason":"deadline-exceeded","process_exit":-9}', encoding="utf-8",
        )
        self.assertEqual(hosted._diagnostic(work), {
            "driver_checkpoint": "trigger-svg-once",
            "last_modal_sample": "other-message",
            "guard_failure": "deadline-exceeded",
            "process_exit": -9,
        })

    def test_modal_classification_does_not_expose_dialog_title(self):
        class Dialog:
            def windowTitle(self):
                return "/private/operator-document"

        class ExportDialog(Dialog):
            def windowTitle(self):
                return "Selected Export XO-001"

        class MessageBox(Dialog):
            pass

        class FileDialog(Dialog):
            pass

        selection = SimpleNamespace(dialog=None, popup=None)
        widgets = SimpleNamespace(QDialog=Dialog, QMessageBox=MessageBox, QFileDialog=FileDialog,
                                  QApplication=SimpleNamespace(
                                      activeModalWidget=lambda: selection.dialog,
                                      activePopupWidget=lambda: selection.popup,
                                  ))
        for dialog, expected in (
            (None, "none"), (ExportDialog(), "export-format"), (MessageBox(), "other-message"),
            (FileDialog(), "folder-picker"), (Dialog(), "other-dialog"),
        ):
            selection.dialog = dialog
            self.assertEqual(entry._modal_state(SimpleNamespace(QtWidgets=widgets)), expected)
        selection.dialog, selection.popup = None, object()
        self.assertEqual(entry._modal_state(SimpleNamespace(QtWidgets=widgets)), "popup")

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
