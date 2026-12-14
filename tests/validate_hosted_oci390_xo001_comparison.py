"""Prove comparison dispatch, readback and guest publication checks offline."""

import contextlib
import io
import json
from pathlib import Path
import shutil
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tests import validate_xo001_svg_evidence as svg_test  # noqa: E402
from tools import check_xo001_svg_evidence as checker  # noqa: E402
from tools import hosted_oci390_xo001_comparison as comparison  # noqa: E402


class OciComparisonControls(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory(prefix="tt-oci-xo001-controls-")
        self.addCleanup(scratch.cleanup)
        self.work = Path(scratch.name).resolve() / "oci390-1"
        self.identity = {
            "scope": comparison.SCOPE, "run_id": "1", "attempt": 1,
            "dispatch_sha": "a" * 40,
        }
        comparison.host._prepare(self.work)

    def test_csv_must_name_exact_guest_publication_during_host_readback(self):
        name = "Selected_Export_" + "a" * 32
        mounted = self.work / name
        mounted.mkdir()
        (mounted / checker.SVG_BASENAME).write_text(svg_test.SVG, encoding="utf-8")
        guest = Path("/evidence/exports") / name
        svg_test.write_manifest(mounted / checker.CSV_BASENAME, svg_test.manifest_rows(guest))
        result = checker.check_xo001_svg_files(
            mounted, svg_test.REFERENCE, include_csv=True, published_folder=guest,
        )
        self.assertEqual(result[checker.CSV_BASENAME]["rows"], 2)
        with self.assertRaises(ValueError):
            checker.check_xo001_svg_files(mounted, svg_test.REFERENCE, include_csv=True)
        with self.assertRaises(ValueError):
            checker.check_xo001_svg_files(
                mounted, svg_test.REFERENCE, include_csv=True,
                published_folder=Path("/unrelated") / name,
            )

    def test_failed_acquisition_seals_only_bounded_report(self):
        self._finish("skipped")
        with tarfile.open(self.work / comparison.ARCHIVE, "r:") as archive:
            self.assertEqual(archive.getnames(), [comparison.REPORT])
            with archive.extractfile(comparison.REPORT) as stream:
                report = json.load(stream)
        self.assertEqual(report["status"], "FAIL")
        self.assertIsNone(report["proof"])
        self.assertEqual(self._readback(), 1)

    def test_missing_either_sentinel_prevents_publication(self):
        self._record_success(sentinels=False)
        with patch.object(comparison, "_prove_outputs") as prove:
            self._finish("success")
        prove.assert_not_called()
        with tarfile.open(self.work / comparison.ARCHIVE, "r:") as archive:
            self.assertEqual(archive.getnames(), [comparison.REPORT])
        self.assertEqual(self._readback(), 1)

    def test_successful_export_is_read_back_with_only_approved_files(self):
        self._record_success()
        exports = {name: name.encode() for name in comparison.xo001.EXPORTS}
        proof = {"files": {name: comparison.xo001._identity(data) for name, data in exports.items()}}
        with patch.object(comparison, "_prove_outputs", return_value=(proof, exports)):
            self._finish("success")
        with tarfile.open(self.work / comparison.ARCHIVE, "r:") as archive:
            self.assertEqual(set(archive.getnames()), {comparison.REPORT, *exports})
        self.assertEqual(self._readback(), 0)

    def test_success_report_with_failed_cleanup_cannot_publish_exports(self):
        self._record_success()
        exports = {name: b"content" for name in comparison.xo001.EXPORTS}
        with patch.object(comparison, "_prove_outputs", return_value=({"proof": True}, exports)):
            self._finish("success", scratch_clean=False)
        with tarfile.open(self.work / comparison.ARCHIVE, "r:") as archive:
            self.assertEqual(archive.getnames(), [comparison.REPORT])
        self.assertEqual(self._readback(), 1)

    def test_workflow_selects_one_comparison_path(self):
        workflow = (ROOT / comparison.host.WORKFLOW).read_text()
        shared, job = workflow.split("\n  oci390-xo001-comparison:\n", 1)
        self.assertIn("group: issue230-native-geometry\n  cancel-in-progress: false", shared)
        for condition in (
            "inputs.workload == 'xo001-svg'", "inputs.stage == 'gui'",
            "inputs.lifecycle_diagnostic == false", "inputs.xo001_dispatch_sha == github.sha",
            "github.ref == 'refs/heads/agent/oci390-xo001-comparison'",
            "github.run_attempt == 1", "runs-on: ubuntu-24.04", "timeout-minutes: 30",
            "retention-days: 30", "path: ${{ runner.temp }}/oci390-${{ github.run_id }}/publication.tar",
        ):
            self.assertIn(condition, job)

    def _record_success(self, *, sentinels=True):
        journal = self.work / "evidence" / "journal.json"
        comparison.files._record(self.work / "evidence" / "acquire.json", {"status": "PASS"})
        comparison.files._record(journal, {
            "phase": "complete", "build": {},
            "assessment": {
                "guard_stage": "complete", "guard": {}, "xo001_sentinels": sentinels,
            },
        })

    def _finish(self, outcome, *, scratch_clean=True):
        with (
            patch.object(comparison.build, "validate_report"),
            patch.object(comparison.guard, "validate_guard_report"),
            patch.object(comparison, "_read_live_readiness", return_value={"status": "PASS"}),
            patch.object(comparison, "_cleanup", return_value={
                "container": True, "deadline": True, "display": True, "builder": True,
                "build_cache": True, "images": True, "scratch": scratch_clean,
            }),
        ):
            comparison._finish(self.work, self.identity, outcome)

    def _readback(self):
        directory = self.work / "readback"
        directory.mkdir()
        shutil.copyfile(self.work / comparison.ARCHIVE, directory / comparison.ARCHIVE)
        environ = {"OCI390_UPLOAD": "success", "OCI390_READBACK": "success",
                   "OCI390_ARTIFACT_ID": "1"}
        with contextlib.redirect_stdout(io.StringIO()) as output:
            result = comparison._verify(self.work, self.identity, environ)
        self.assertIn("TRACKTEMPLATE_OCI390_XO001_PRESERVED_SHA256=", output.getvalue())
        return result


if __name__ == "__main__":
    unittest.main()
