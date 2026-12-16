#!/usr/bin/env python3
"""Exercise the modular SET-001 route through atomic publication offline."""

import csv
from hashlib import sha256
import json
from pathlib import Path
import sys
import tempfile
from types import ModuleType, SimpleNamespace
from unittest import TestCase, main
from unittest.mock import Mock, patch


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.freecad_bridge.ordinary_track_export_recipe import (  # noqa: E402
    MANIFEST_FIELDS,
    payload_filenames,
)
from tracktemplate import freecad_composition  # noqa: E402
from tracktemplate.adapters.freecad import set001_export  # noqa: E402
from tracktemplate.application.core_dependency_manifest import (  # noqa: E402
    content_digest,
)
from tracktemplate.ui import set001_export as export_ui  # noqa: E402
from validate_core_export_atomic_files import witness  # noqa: E402
from validate_set001_source import make_fixture  # noqa: E402


FORMATS = ("dxf", "svg", "stl", "step")
DEPENDENCY = "Core_Dependency_Manifest.json"
CSV = "Curve_Set_001_Export_Manifest.csv"
B15 = "3ac26e395a8d4eacb1ae6108c12986932fbce94bb2f8d398ee0ec80c0706a848"
RUNTIME = {"freecad": {
    "available": True, "version_info": [1, 1, 0], "opencascade_version": "7.8.1",
    "qt_binding": "PySide6", "qt_version": "6.8.3", "pyside_version": "6.8.3",
    "coin_version": "4.0.3",
}}
QUALIFICATION = {"runtime": RUNTIME, "development_checkpoint": "10.2A8A7B16"}

# SET-001 manifests for input 82b896b3, results.json e3b5fc79b859.
# See RC1 output tests for Exits 11-3 and 11-4 in PHASE_EVIDENCE.md.
REVIEWED_MODEL_HASHES = {
    ("dxf", False):
        "e78cd5152ee174b7ac54b796ddceee2607b1d620673c6250996976df349eaa06",
    ("svg", False):
        "5223c2f9aa3c70ef759e6ddcd9a334f841c211be3efda10bacd71699e45dce32",
    ("stl", False):
        "a831f73399d9fa08b02a2fa15e6ffbbe140176b915ca0ebf7bd0e19b1bd755a4",
    ("step", False):
        "8b28aeecf52a82a2df911553131810bc1a72f09d75960339f322f2128378eae6",
    ("step", True):
        "3678b83a7538535cbc5c10e14ef51b75eaa874a25b9112cfa49a66d69dadc944",
}


def _metadata(path):
    payload = path.read_bytes()
    return {"bytes": len(payload), "sha256": sha256(payload).hexdigest()}


def _write_addon(folder):
    """Make an isolated fake installation with a verifiable byte inventory."""
    members = {}
    for name in (
        "tracktemplate/__init__.py",
        "tracktemplate/freecad_composition.py",
        "tracktemplate/adapters/freecad/set001_export.py",
        "freecad/tracktemplate_dev/init_gui.py",
    ):
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# Fixture " + name + "\n", encoding="utf-8")
        members[name] = dict(_metadata(path), source=name)
    manifest = folder / "development-addon-manifest.json"
    manifest.write_text(json.dumps({
        "schema_version": 1, "source_commit": "a" * 40, "files": members,
    }), encoding="utf-8")
    return {
        name: entry["sha256"] for name, entry in members.items()
    } | {manifest.name: _metadata(manifest)["sha256"]}


class ExportRoute(TestCase):
    def setUp(self):
        temporary_root = ROOT / "tmp"
        temporary_root.mkdir(exist_ok=True)
        area = tempfile.TemporaryDirectory(prefix="set001-route-", dir=temporary_root)
        self.addCleanup(area.cleanup)
        root = Path(area.name)
        self.output = root / "output"
        self.output.mkdir()
        self.prior = self.output / "Core_Export_previous"
        self.prior.mkdir()
        (self.prior / "previous.svg").write_bytes(b"Previous export\n")
        self.prior_witness = witness(self.prior)
        self.addon = root / "Addon"
        self.source_hashes = _write_addon(self.addon)
        self.document = make_fixture()
        self.app = ModuleType("FreeCAD")
        self.app.ActiveDocument = self.document
        self.app.listDocuments = lambda: {self.document.Name: self.document}
        self.app.__spec__ = SimpleNamespace(origin="built-in")
        self.gui = ModuleType("FreeCADGui")
        self.gui.getMainWindow = Mock()
        self.qt = ModuleType("PySide6")
        self.pick_directory = Mock(return_value=str(self.output))
        self.qt.QtWidgets = SimpleNamespace(
            QFileDialog=SimpleNamespace(getExistingDirectory=self.pick_directory),
        )
        stock_modules = {}
        for name in ("Part", "Mesh", "importDXF", "importSVG"):
            path = root / (name + ".py")
            path.write_text("# fixture stock writer\n", encoding="ascii")
            module = ModuleType(name)
            module.__file__ = str(path)
            module.export = Mock(side_effect=AssertionError("unexpected native writer"))
            stock_modules[name] = module
        self.host_paths = {name: Path(module.__file__)
                           for name, module in stock_modules.items()}
        self.enterContext(patch.dict(sys.modules, {
            "FreeCAD": self.app, "FreeCADGui": self.gui, "PySide6": self.qt,
            "tracktemplate.compatibility": None, **stock_modules,
        }))
        self.enterContext(patch.object(
            set001_export, "__file__",
            str(self.addon / "tracktemplate/adapters/freecad/set001_export.py"),
        ))
        self.prompt = self.enterContext(patch.object(
            export_ui, "prompt_set001_export", return_value=("dxf", False),
        ))
        self.write_task = self.enterContext(patch.object(
            set001_export, "write_core_generated_export", side_effect=self._write_task,
        ))
        # The writer suite exercises isolated documents and native API doubles.
        # This suite observes routing, preparation, and the real directory operation.
        self.isolate = self.enterContext(patch.object(
            set001_export, "CoreExportDocument", side_effect=lambda writer: writer,
        ))
        self.addCleanup(self._assert_prior_preserved)

    def _assert_prior_preserved(self):
        self.assertEqual(witness(self.prior), self.prior_witness)

    def _write_task(self, document, task, destination):
        self.assertIs(document, self.document)
        actual = Path(destination)
        self.assertFalse(Path(task["path"]).exists())
        self.assertNotEqual(actual, Path(task["path"]))
        self.assertEqual(actual.suffix, "." + task["format"])
        for record in task["records"]:
            source_shape = self.document.getObject(record["source_name"]).Shape
            self.assertIsNot(source_shape, record["shape"])
            self.assertEqual(source_shape.content, record["shape"].content)
        actual.write_bytes(("Test " + task["format"] + "\n").encode("ascii"))

    def _run(self):
        return freecad_composition.generate_set001_interactively(
            QUALIFICATION, self.document, command_enabled=lambda: True,
        )

    def _assert_no_output(self):
        self.assertEqual(set(self.output.iterdir()), {self.prior})

    def _assert_manifest(self, parent, fmt, *, csv_enabled):
        manifest = json.loads((parent / DEPENDENCY).read_bytes())
        self.assertEqual(manifest["schema_version"], 1)
        self.assertEqual(manifest["project_status"]["status"], "unknown")
        self.assertEqual(manifest["intended_uses"], ["private-development"])
        dependencies = {entry["identifier"]: entry for entry in manifest["dependencies"]}
        installed = dependencies["tracktemplate:core-generator-source"]
        self.assertEqual(installed["name"], "Installed TrackTemplate Addon")
        _, installed_sources = installed["source"]["locator"].split(": ", 1)
        inventory = json.loads(installed_sources)
        self.assertEqual({entry["path"]: entry["sha256"] for entry in inventory},
                         self.source_hashes)
        self.assertEqual(manifest["subject"]["generator"]["source_sha256"],
                         content_digest(inventory))
        self.assertNotIn(B15, installed_sources)
        history = dependencies["legacy.b14-b15-version-and-release-boundary"]
        self.assertIn(B15, " ".join(history["conditions"]))
        host = dependencies["tracktemplate:core-host-exporters"]["source"]["locator"]
        _, host_inventory = host.split(": ", 1)
        host_inventory = json.loads(host_inventory)
        self.assertEqual(host_inventory["runtime"], RUNTIME)
        host_hashes = {entry["path"]: entry["sha256"]
                       for entry in host_inventory["exporters"]}
        expected_modules = {"Part", dict(set001_export.CORE_EXPORTER_MODULES)[fmt]}
        self.assertEqual(host_hashes, {
            f"{name}:{self.host_paths[name].name}": _metadata(self.host_paths[name])["sha256"]
            for name in expected_modules
        })
        expected_artifacts = payload_filenames(fmt) | ({CSV} if csv_enabled else set())
        self.assertEqual({entry["path"] for entry in manifest["subject"]["artifacts"]},
                         expected_artifacts)
        for entry in manifest["subject"]["artifacts"]:
            self.assertEqual(entry["sha256"], _metadata(parent / entry["path"])["sha256"])

    def test_each_format_uses_the_existing_atomic_output_route(self):
        self.assertTrue(freecad_composition.can_generate_set001(self.document))
        objects = tuple(self.document.Objects)
        settings_index = self.document.getObject("Settings").ProductionRecordIndexJSON
        paths = []
        for fmt in FORMATS:
            with self.subTest(format=fmt):
                self.prompt.return_value = (fmt, False)
                self.write_task.reset_mock()
                self.isolate.reset_mock()
                result = self._run()
                self.assertEqual(result["publication_state"], "published")
                self.assertEqual(result["failed_files"], 0)
                self.assertEqual(result["formats"], [fmt.upper()])
                parent = Path(result["output_directory"])
                self.assertEqual(parent.parent, self.output)
                self.assertTrue(parent.name.startswith("Core_Export_"))
                files = payload_filenames(fmt)
                self.assertEqual({path.name for path in parent.iterdir()}, files | {DEPENDENCY})
                self.assertEqual(result["successful_files"], len(files) + 1)
                self.assertEqual(self.write_task.call_count, len(files))
                self.isolate.assert_called_once_with(self.write_task)
                self._assert_manifest(parent, fmt, csv_enabled=False)
                paths.append(parent)
        self.assertEqual(tuple(self.document.Objects), objects)
        self.assertIs(self.app.ActiveDocument, self.document)
        self.assertEqual(self.document.getObject("Settings").ProductionRecordIndexJSON,
                         settings_index)
        self.assertEqual(len(set(paths)), len(FORMATS))
        self.assertEqual(set(self.output.iterdir()), {self.prior, *paths})

    def test_manifest_identity_tracks_export_choices(self):
        # Use the saved lengths in mm. The usual fixture rounds them.
        settings = self.document.getObject("Settings")
        tracks = json.loads(settings.TrackConfigurationJSON)
        tracks[0].update(
            entry_transition_length=559.4102547270278,
            exit_transition_length=559.4102547270278,
        )
        settings.TrackConfigurationJSON = json.dumps(tracks)

        other = self.output.with_name("other")
        other.mkdir()
        input_id = "tracktemplate:core-canonical-input"
        cases = [(fmt, False, self.output) for fmt in FORMATS]
        cases.extend([("step", True, self.output), ("step", False, other)])
        for fmt, include_csv, folder in cases:
            with self.subTest(fmt=fmt, csv=include_csv, folder=folder.name):
                self.prompt.return_value = (fmt, include_csv)
                self.pick_directory.return_value = str(folder)
                result = self._run()
                self.assertEqual(result["publication_state"], "published")
                output = Path(result["output_directory"])
                self.assertEqual(output.parent, folder)
                manifest = json.loads((output / DEPENDENCY).read_bytes())
                expected = REVIEWED_MODEL_HASHES[fmt, include_csv]
                subject = manifest["subject"]
                self.assertEqual(subject["canonical_model_sha256"], expected)
                source, = (
                    item["source"] for item in manifest["dependencies"]
                    if item["identifier"] == input_id
                )
                self.assertEqual(source["evidence_sha256"], expected)
                self.assertEqual(
                    source["locator"],
                    f"core-generate-curved-plain-line-v1:{expected}",
                )

    def test_csv_is_optional_and_part_of_the_same_set(self):
        self.prompt.return_value = ("step", True)
        result = self._run()
        self.assertEqual(result["publication_state"], "published")
        parent = Path(result["output_directory"])
        self.assertEqual({path.name for path in parent.iterdir()},
                         payload_filenames("step") | {CSV, DEPENDENCY})
        self._assert_manifest(parent, "step", csv_enabled=True)
        with (parent / CSV).open(encoding="utf-8-sig", newline="") as stream:
            rows = csv.DictReader(stream)
            self.assertEqual(tuple(rows.fieldnames), MANIFEST_FIELDS)
            exported = [row for row in rows if row["Export status"] == "Success"]
        self.assertEqual({row["Full export path"] for row in exported},
                         {str(parent / name) for name in payload_filenames("step")})

    def test_cancellation_and_invalid_request_do_not_publish(self):
        self.prompt.return_value = None
        self.assertIsNone(self._run())
        self.pick_directory.assert_not_called()
        self.prompt.return_value = ("dxf", False)
        self.pick_directory.return_value = ""
        self.assertIsNone(self._run())
        self.prompt.return_value = ("dxf,svg", False)
        self.pick_directory.return_value = str(self.output)
        with self.assertRaisesRegex(ValueError, "exactly one"):
            self._run()
        self.write_task.assert_not_called()
        self._assert_no_output()

    def test_changes_during_directory_selection_refuse_before_writing(self):
        def choose(*_):
            self.document.getObject("Solid0").Shape.content += "-changed"
            return str(self.output)

        self.pick_directory.side_effect = choose
        with self.assertRaisesRegex(ValueError, "document changed"):
            self._run()
        self.write_task.assert_not_called()
        self._assert_no_output()

    def test_writer_failure_does_not_publish_a_partial_set(self):
        def broken_writer(document, task, path):
            self._write_task(document, task, path)
            if self.write_task.call_count == 2:
                raise OSError("injected writer failure")

        self.write_task.side_effect = broken_writer
        result = self._run()
        self.assertEqual(self.write_task.call_count, 2)
        self.assertEqual(result["publication_state"], "not-published")
        self.assertEqual(result["successful_files"], 0)
        self.assertIn("injected writer failure", "\n".join(result["failure_details"]))
        self._assert_no_output()

    def test_changes_after_staging_stop_publication(self):
        def stale_writer(document, task, path):
            self._write_task(document, task, path)
            if self.write_task.call_count == len(payload_filenames("dxf")):
                self.document.getObject("Solid0").Shape.content += "-changed"

        self.write_task.side_effect = stale_writer
        result = self._run()
        self.assertEqual(result["publication_state"], "not-published")
        self.assertEqual(result["successful_files"], 0)
        self.assertIn("document changed", "\n".join(result["failure_details"]))
        self._assert_no_output()

    def test_incomplete_installed_provenance_refuses_before_writing(self):
        path = self.addon / "tracktemplate/freecad_composition.py"
        path.write_text("# altered bytes\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "file differs from its manifest"):
            self._run()
        self.write_task.assert_not_called()
        self._assert_no_output()


if __name__ == "__main__":
    main(verbosity=2)
