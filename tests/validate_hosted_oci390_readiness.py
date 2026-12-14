"""Prove the issue 390 readiness entry and evidence boundary offline."""

import contextlib
import io
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools import hosted_oci390_readiness as entry  # noqa: E402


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
