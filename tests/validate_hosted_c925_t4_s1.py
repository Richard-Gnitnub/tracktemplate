"""Offline checks of the C9.25 evidence and cleanup boundary."""

from contextlib import redirect_stdout
import importlib.util
from io import StringIO
import json
import os
from pathlib import Path
import sys
import tarfile
from tempfile import TemporaryDirectory
import unittest
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools import hosted_c925_t4_s1_validation as gate  # noqa: E402


def witness():
    return {
        "schema_version": 1, "status": "PASS", "checkpoint": "complete",
        "error_class": None, "tests": 1, "failures": 0, "errors": 0, "skips": 0,
        "checks": dict.fromkeys(gate.CHECKS, True),
        "guide_layers": 2, "chair_solids": 17, "fixing_group_sizes": [4, 4, 4],
        "frame_origin_mm": [1654.514076325, -8.7, 0.0], "documents_remaining": 0,
    }


class C925Evidence(unittest.TestCase):
    def setUp(self):
        directory = self.enterContext(TemporaryDirectory())
        self.work = Path(directory).resolve() / "l1-gui-1234"
        self.identity = {"scope": gate.SCOPE, "run_id": "1234", "attempt": 1,
                         "dispatch_sha": "a" * 40, "product_sha": gate.PRODUCT}
        with patch.object(gate.shared, "_host_memory", return_value={
            "MemAvailable": gate.LIMITS["available_before_launch_bytes"],
        }):
            gate._prepare(self.work, self.identity)
        self.evidence = self.work / "evidence"
        self.private = self.work / "private"

    def evidence_record(self, name, content):
        gate._record(self.evidence / name, content)

    def install_record(self):
        gate._start(self.work, "install")
        self.evidence_record("installer-intent.json", {})
        self.evidence_record("installer-result.json", {
            "status": "PASS", "cleanup": True,
        })

    def test_gui_preserves_failure_before_any_frame_exists(self):
        entry = ROOT / "tests/hosted_c925_t4_s1_gui.py"
        spec = importlib.util.spec_from_file_location("c925_driver", entry)
        driver = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(driver)
        exits = []
        core = SimpleNamespace(
            QTimer=SimpleNamespace(singleShot=lambda _, launch: launch()),
            QCoreApplication=SimpleNamespace(exit=exits.append),
        )
        for phase, documents in (("inputs", None), ("preview", 0)):
            def sample(_app, _model, _path, result):
                result["checkpoint"] = phase
                result["documents_remaining"] = documents
                raise AssertionError("/private/scratch")

            path = self.private / f"{phase}.json"
            out = StringIO()
            with (patch.dict(sys.modules, {"PySide6": SimpleNamespace(QtCore=core)}),
                  patch.object(driver, "_sample", side_effect=sample),
                  redirect_stdout(out)):
                driver.start(str(ROOT), "/synthetic-model", str(path))
            safe = gate._receipt(gate._read(path))
            self.assertEqual(safe["status"], "FAIL")
            self.assertEqual(safe["checkpoint"], phase)
            self.assertEqual(safe["error_class"], "AssertionError")
            self.assertIsNone(safe["frame_origin_mm"])
            self.assertNotIn("/private/", out.getvalue())
            self.assertNotIn(driver.SENTINEL, out.getvalue())
        self.assertEqual(exits, [1, 1])
        with self.assertRaises(ValueError):
            gate._receipt(dict(witness(), documents_remaining=None))

        self.install_record()
        gate._start(self.work, "run")
        self.evidence_record("display-start-intent.json", {})
        self.evidence_record("run-result.json", {
            "status": "FAIL", "failure": "witness", "runtime_verified": True,
            "display_cleanup": True, "gui": safe,
        })
        with self.outcomes(run="failure"), patch.object(
            gate.installer, "cleanup", return_value={"cleanup": True},
        ), patch.object(gate.gui, "display_cleanup", return_value={"cleanup": True}):
            gate._finish(self.work, self.identity)
        self.assertEqual(self.published()["assessment"]["gui"], safe)

    def outcomes(self, install="success", acquire="success", run="success"):
        return patch.dict(os.environ, {
            gate.ENV + "INSTALL_OUTCOME": install,
            gate.ENV + "ACQUIRE_OUTCOME": acquire,
            gate.ENV + "RUN_OUTCOME": run,
        })

    def published(self):
        with tarfile.open(self.work / gate.ARCHIVE, "r:") as archive:
            self.assertEqual(archive.getnames(), ["result.json"])
            return json.load(archive.extractfile("result.json"))

    def test_reviewed_result_schema_rejects_extras_and_false_witness(self):
        self.assertEqual(gate._receipt(witness()), witness())
        for changed in (
            dict(witness(), internal="/private/data"),
            dict(witness(), frame_origin_mm=[0, 0, 0]),
            dict(witness(), frame_origin_mm=[float("nan"), -8.7, 0.0]),
            dict(witness(), tests=True),
        ):
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                gate._receipt(changed)

    def test_install_pins_and_duplicate_stage_refusal(self):
        script = gate._install_script()
        for key in ("freecad_app_commit", "kde_runtime_commit"):
            self.assertIn(gate.RUNTIME[key], script)
        self.assertNotIn("/home/richard", script)
        gate._start(self.work, "acquire")
        with self.assertRaises(FileExistsError):
            gate._start(self.work, "acquire")

    def test_failed_acquisition_preserves_safe_result_and_cleans(self):
        self.install_record()
        gate._start(self.work, "acquire")
        (self.private / "S1.FCStd").write_bytes(b"partial input")
        with self.outcomes(acquire="failure", run="skipped"), patch.object(
            gate.installer, "cleanup", return_value={"cleanup": True},
        ):
            gate._finish(self.work, self.identity)
        record = self.published()
        self.assertEqual(record["status"], "FAIL")
        self.assertTrue(all(record["cleanup"].values()))
        self.assertEqual(record["outcomes"]["acquire"], "failure")
        self.assertFalse(self.private.exists())
        with self.assertRaises(ValueError):
            gate._outcome(self.work, self.identity)

    def test_cleanup_failure_keeps_private_state_and_seals_safe_failure(self):
        self.install_record()
        gate._start(self.work, "run")
        self.evidence_record("display-start-intent.json", {})
        self.evidence_record("run-result.json", {
            "status": "FAIL", "failure": "guard", "path": "/hidden/input",
        })
        (self.private / "guard").mkdir()
        with self.outcomes(run="failure"), patch.object(
            gate.installer, "cleanup", return_value={"cleanup": False},
        ), patch.object(gate.gui, "display_cleanup",
                        return_value={"cleanup": False}) as display:
            gate._finish(self.work, self.identity)
        display.assert_called_once_with(self.work)
        record = self.published()
        self.assertEqual(record["status"], "FAIL")
        self.assertFalse(any(record["cleanup"].values()))
        self.assertIsNone(record["assessment"])
        self.assertTrue(self.private.is_dir())
        self.assertNotIn("/hidden/", json.dumps(record))
        with self.assertRaises(ValueError):
            gate._outcome(self.work, self.identity)

    def test_complete_clean_result_passes_after_seal(self):
        self.install_record()
        gate._start(self.work, "acquire")
        gate._start(self.work, "run")
        self.evidence_record("acquire-result.json", {"status": "PASS"})
        self.evidence_record("display-start-intent.json", {})
        resources = {
            "memory_peak_bytes": 24, "tasks_peak": 1, "cpu_usage_usec": 600,
            "observations": 2, "accounting": "final",
        }
        self.evidence_record("run-result.json", {
            "status": "PASS", "failure": None, "runtime_verified": True,
            "display_cleanup": True, "gui": witness(),
            "freecad_resources": resources, "display_resources": resources,
            "host_resources": {
                "total_bytes": 16 * 1024**3,
                "min_available_bytes": 11 * 1024**3,
                "observations": 3,
                "pressure_stall_usec": {"some": 220, "full": 10},
            },
        })
        (self.private / "guard").mkdir()
        gate._record(self.private / "guard/result.json", {})
        with self.outcomes(), patch.object(
            gate.installer, "cleanup", return_value={"cleanup": True},
        ), patch.object(gate.gui, "display_cleanup",
                        return_value={"cleanup": True}), patch.object(
            gate.shared, "_guard_clearance", return_value=(True, True),
        ):
            gate._finish(self.work, self.identity)
        record = self.published()
        self.assertEqual(record["status"], "PASS")
        self.assertTrue(all(record["cleanup"].values()))
        self.assertFalse(self.private.exists())
        gate._outcome(self.work, self.identity)


if __name__ == "__main__":
    unittest.main()
