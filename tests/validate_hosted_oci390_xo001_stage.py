"""Check isolated OCI staging controls without downloading or opening a model."""

import json
from pathlib import Path
import signal
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import call, patch


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools import hosted_oci390_xo001_stage as oci  # noqa: E402
from tracktemplate.bootstrap import evaluate_runtime  # noqa: E402


class OciXo001StageTests(unittest.TestCase):

    def test_copied_contract_binds_exact_oci_and_leaves_product_guard_closed(self):
        payload = oci._test_contract()
        self.assertEqual(oci.stage._identity(payload)["sha256"],
                         oci.OCI_CONTRACT_SHA256)
        copied = json.loads(payload)
        approved, = copied["runtime_baseline"]["qualified_profiles"]
        self.assertEqual(approved["status"], "single-xo001-svg-oci-test-only")
        self.assertEqual(approved["profile_id"], oci.OCI_PROFILE_ID)

        record = {}
        for name, value in approved["exact_match"].items():
            if "." in name:
                group, key = name.split(".")
                record.setdefault(group, {})[key] = value
            else:
                record[name] = value
        self.assertEqual(evaluate_runtime(record, copied)["matched_profile_id"],
                         oci.OCI_PROFILE_ID)
        production = json.loads((ROOT / oci.stage.CONTRACT).read_bytes())
        self.assertEqual(evaluate_runtime(record, production)["status"],
                         "unqualified")
        record["python"]["version"] = "3.11.15"
        self.assertEqual(evaluate_runtime(record, copied)["status"], "unqualified")

    def test_acquisition_reuses_identity_deadline_and_exclusive_stage_claim(self):
        with TemporaryDirectory(prefix="tracktemplate-oci-xo001-test-") as tmp:
            work = Path(tmp)
            (work / "evidence").mkdir()
            (work / "private").mkdir()
            with (
                patch.object(oci.native, "download_asset") as retrieve,
                patch.object(oci.flatpak, "_extract") as extract,
                patch.object(oci, "rebind", return_value={"installed_file_count": 158}) as rebind,
                patch.object(oci.signal, "alarm") as alarm,
                patch.object(oci.signal, "signal", return_value=signal.SIG_DFL) as handler,
            ):
                result = oci.acquire(work, "isolated-test-token")
                retrieve.assert_called_once_with(
                    oci.flatpak.SOURCE, work / "private/inputs.tar",
                    maximum_bytes=oci.flatpak.SOURCE["bytes"],
                    token="isolated-test-token",
                )
                extract.assert_called_once_with(work / "private/inputs.tar",
                                                work / "private/transfer")
                rebind.assert_called_once_with(
                    ROOT, work / "private/stage", transfer=work / "private/transfer",
                )
                self.assertEqual(alarm.call_args_list, [call(60), call(0)])
                self.assertEqual(handler.call_args_list, [
                    call(signal.SIGALRM, oci.controls._asset_timeout),
                    call(signal.SIGALRM, signal.SIG_DFL),
                ])
                self.assertEqual(result["stage_manifest_sha256"], oci.OCI_STAGE_SHA256)
                self.assertEqual(result["status"], "PASS")
                result_path = work / "evidence/acquire-result.json"
                self.assertNotIn("isolated-test-token", result_path.read_text())
                self.assertEqual(json.loads(result_path.read_bytes()), result)
                with self.assertRaises(FileExistsError):
                    oci.acquire(work, "isolated-test-token")
                self.assertEqual(retrieve.call_count, 1)

    def test_rebind_failure_retains_only_bounded_failure_phase(self):
        with TemporaryDirectory(prefix="tracktemplate-oci-xo001-test-") as tmp:
            work = Path(tmp)
            (work / "evidence").mkdir()
            (work / "private").mkdir()
            with (
                patch.object(oci.native, "download_asset"),
                patch.object(oci.flatpak, "_extract"),
                patch.object(oci, "rebind", side_effect=ValueError("private detail")),
                patch.object(oci.signal, "alarm"),
                patch.object(oci.signal, "signal"),
            ):
                with self.assertRaises(ValueError):
                    oci.acquire(work, "isolated-test-token")
            result = json.loads((work / "evidence/acquire-result.json").read_bytes())
            self.assertEqual(result, {"status": "FAIL", "stage": "rebind"})


if __name__ == "__main__":
    unittest.main()
