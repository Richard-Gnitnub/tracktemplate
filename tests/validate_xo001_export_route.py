"""Prove the installed XO-001 route up to native document and writer adapters."""

import csv
from pathlib import Path
import sys
import tempfile
from types import ModuleType, SimpleNamespace
from unittest import TestCase, main
from unittest.mock import Mock, patch


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tracktemplate import freecad_composition  # noqa: E402
from tracktemplate.adapters.freecad import xo001_export, xo001_source  # noqa: E402
from tracktemplate.adapters.freecad.xo001_source import (  # noqa: E402
    read_xo001_source,
)
from tracktemplate.ui import export_format  # noqa: E402
from validate_core_export_atomic_files import witness  # noqa: E402
from validate_xo001_source import (  # noqa: E402
    INTEGRATION_SIGNATURE,
    make_fixture,
)


PAYLOAD = "Straight_Integrated_managed_crossover_Set_001_Integrated_Crossover_Template_01"
CSV = "Curve_Set_001_Selected_Objects_1652b8ca_Export_Manifest.csv"
CATEGORIES = {"dxf": "CuttingProfile", "svg": "CuttingProfile", "stl": "Solid", "step": "Solid"}
PAIR = (
    ("CrossoverIntegratedHostTemplate", "track_template_compound_3d", "Solid", "Template"),
    ("CrossoverIntegratedHostOutline", "track_template_compound_2d", "CuttingProfile", "Outline"),
)


class ExportRoute(TestCase):
    def setUp(self):
        temporary_root = ROOT / "tmp"
        temporary_root.mkdir(exist_ok=True)
        area = tempfile.TemporaryDirectory(prefix="xo001-route-", dir=temporary_root)
        self.addCleanup(area.cleanup)
        self.parent = Path(area.name)
        self.previous = self.parent / "Selected_Export_previous"
        self.previous.mkdir()
        (self.previous / "previous.svg").write_bytes(b"Previous export\n")
        before = witness(self.previous)
        self.addCleanup(lambda: self.assertEqual(witness(self.previous), before))

        self.document = SimpleNamespace(Name="SavedXo001")
        self.outline = SimpleNamespace(Document=self.document)
        self.selection = SimpleNamespace(Object=self.outline, SubElementNames=())
        self.app = ModuleType("FreeCAD")
        self.app.ActiveDocument = self.document
        self.app.listDocuments = lambda: {self.document.Name: self.document}
        self.gui = ModuleType("FreeCADGui")
        self.gui.getMainWindow = Mock()
        self.gui.Selection = Mock()
        self.gui.Selection.getSelectionEx.return_value = [self.selection]
        self.records = tuple({
            "record_id": (f"SET-001|XO-001|{role}|TrackTemplateCrossoverIntegrated|"
                          f"{category}|T00|P00|S000|F001|{key}"),
            "role": role, "category": category,
            "source_label": f"XO-001 Integrated {suffix}",
            "source_version": "10.2A8A7B15 Chair Performance and Representation",
            "source_name": f"RailwayCrossoverIntegrated{suffix}",
            "section_length": 816.123, "shape": object(),
        } for role, key, category, suffix in PAIR)
        self.source = SimpleNamespace(records=self.records, verify_current=Mock())
        self.read_source = self.enterContext(patch.object(
            xo001_source, "read_xo001_source", return_value=self.source,
        ))
        self.eligible = self.enterContext(patch.object(
            xo001_source, "can_read_xo001_source", return_value=True,
        ))
        self.pick = Mock(return_value=str(self.parent))
        self.preview = Mock(return_value=1)
        self.box = Mock()
        self.box.exec = self.preview
        self.box.clickedButton.return_value = None
        qt = SimpleNamespace(
            QFileDialog=SimpleNamespace(getExistingDirectory=self.pick),
            QMessageBox=Mock(return_value=self.box),
        )
        qt.QMessageBox.StandardButton = SimpleNamespace(Yes=1, Cancel=2, Close=4)
        qt.QMessageBox.ButtonRole = SimpleNamespace(ActionRole=0)
        self.qt = ModuleType("PySide6")
        self.qt.QtWidgets = qt
        self.qt_core = ModuleType("PySide6.QtCore")
        self.qt_core.Qt = SimpleNamespace(TextFormat=SimpleNamespace(PlainText=0))
        self.qt_core.QUrl = SimpleNamespace(fromLocalFile=Mock(side_effect=lambda path: path))
        self.qt_gui = ModuleType("PySide6.QtGui")
        self.qt_gui.QDesktopServices = SimpleNamespace(openUrl=Mock(return_value=True))
        stock_writers = {}
        for name in ("importDXF", "importSVG", "Mesh", "Part"):
            stock_writers[name] = ModuleType(name)
            stock_writers[name].export = Mock(side_effect=AssertionError("native writer access"))
        self.enterContext(patch.dict(sys.modules, {
            "FreeCAD": self.app, "FreeCADGui": self.gui, "PySide6": self.qt,
            "PySide6.QtCore": self.qt_core, "PySide6.QtGui": self.qt_gui,
            "tracktemplate.compatibility": None,
            **stock_writers,
        }))
        self.prompt = self.enterContext(patch.object(
            export_format, "prompt_export_format", return_value=("svg", False),
        ))
        self.writer = self.enterContext(patch.object(
            xo001_export, "write_core_generated_export", side_effect=self._write_payload,
        ))
        self.dispatch = self.enterContext(patch.object(
            xo001_export, "CoreExportDocument", side_effect=lambda writer: writer,
        ))

    def _write_payload(self, document, task, destination):
        self.assertIs(document, self.document)
        self.assertFalse(Path(task["path"]).parent.exists())
        self.assertNotEqual(Path(task["path"]), Path(destination))
        fmt = task["format"]
        record, = task["records"]
        self.assertEqual(record["category"], CATEGORIES[fmt])
        self.assertIs(record["shape"], next(
            item["shape"] for item in self.records if item["category"] == CATEGORIES[fmt]
        ))
        Path(destination).write_bytes((fmt + " payload\n").encode("ascii"))

    def _run(self, *, enabled=lambda: True):
        return freecad_composition.export_selected_xo001_interactively(
            self.document, command_enabled=enabled,
        )

    def _assert_previous_only(self):
        self.assertEqual({entry.name for entry in self.parent.iterdir()}, {self.previous.name})

    def test_each_format_preserves_member_and_csv_contract(self):
        for fmt in CATEGORIES:
            with self.subTest(format=fmt):
                self.prompt.return_value = (fmt, fmt == "svg")
                self.writer.reset_mock()
                self.dispatch.reset_mock()
                result = self._run()
                self.writer.assert_called_once()
                self.dispatch.assert_called_once()
                self.assertEqual(result["publication_state"], "published")
                self.assertEqual(result["formats"], [fmt.upper()])
                folder = Path(result["output_directory"])
                self.assertEqual(folder.parent, self.parent)
                self.assertTrue(folder.name.startswith("Selected_Export_"))
                expected = {f"{PAYLOAD}.{fmt}"}
                if fmt == "svg":
                    expected.add(CSV)
                    with (folder / CSV).open(encoding="utf-8-sig", newline="") as stream:
                        written, skipped = list(csv.DictReader(stream))
                    self.assertEqual(written["Export status"], "Success")
                    self.assertEqual(written["Section length"], "816.123")
                    self.assertEqual(written["Generated object role"], PAIR[1][0])
                    self.assertEqual(written["Full export path"], str(folder / f"{PAYLOAD}.svg"))
                    self.assertEqual(skipped["Export status"], "Skipped")
                    self.assertEqual(skipped["Generated object role"], PAIR[0][0])
                self.assertEqual({entry.name for entry in folder.iterdir()}, expected)
                self.assertEqual(result["successful_files"], len(expected))
                preview = self.box.setInformativeText.call_args_list[-2].args[0]
                for name in expected:
                    self.assertIn(str(folder / name), preview)
                self.assertIn("XO-001 chair assignment and fit checks are outstanding.", preview)
        self.assertEqual(len(list(self.parent.iterdir())), 5)
        self.assertEqual(len(self.read_source.call_args_list), 4)
        self.read_source.assert_called_with(self.document, self.outline)

    def test_unconfirmed_preview_creates_no_files(self):
        self.preview.return_value = 2
        self.assertIsNone(self._run())
        self.writer.assert_not_called()
        self._assert_previous_only()

    def test_cancelled_format_never_picks_directory(self):
        self.prompt.return_value = None
        self.assertIsNone(self._run())
        self.pick.assert_not_called()
        self.preview.assert_not_called()
        self._assert_previous_only()

    def test_missing_or_foreign_selection_never_prompts(self):
        for selection in (
            [], [self.selection, self.selection],
            [SimpleNamespace(Object=self.outline, SubElementNames=("Edge1",))],
            [SimpleNamespace(Object=SimpleNamespace(Document=object()))],
        ):
            self.gui.Selection.getSelectionEx.return_value = selection
            self.assertFalse(freecad_composition.can_export_selected_xo001(self.document))
            with self.assertRaises(ValueError):
                self._run()
        self.read_source.assert_not_called()
        self.prompt.assert_not_called()
        self._assert_previous_only()

    def test_source_change_before_confirmation_reaches_no_writer(self):
        def refuse_preview():
            self.source.verify_current.side_effect = ValueError("stored source changed")
            return 1

        self.preview.side_effect = refuse_preview
        with self.assertRaisesRegex(ValueError, "stored source changed"):
            self._run()
        self.writer.assert_not_called()
        self._assert_previous_only()

    def test_source_change_after_staging_blocks_publication(self):
        self.enterContext(patch.object(
            xo001_source, "_INTEGRATION_SIGNATURE", INTEGRATION_SIGNATURE,
        ))
        self.read_source.side_effect = read_xo001_source
        for fmt in CATEGORIES:
            with self.subTest(fmt=fmt):
                self._check_staged_source_change(fmt)

    def _check_staged_source_change(self, fmt):
        self.document, self.outline, solid, _ = make_fixture()
        self.app.ActiveDocument = self.document
        self.selection.Object = self.outline
        self.prompt.return_value = (fmt, fmt == "svg")
        member = solid if CATEGORIES[fmt] == "Solid" else self.outline
        original = member.Shape.content
        before = read_xo001_source(self.document, self.outline)

        def stage_then_edit(document, task, destination):
            self.assertIs(document, self.document)
            self.assertEqual(task["format"], fmt)
            record, = task["records"]
            self.assertEqual(record["source_name"], member.Name)
            self.assertIsNot(record["shape"], member.Shape)
            self.assertFalse(Path(task["path"]).parent.exists())
            Path(destination).write_bytes(b"Staged payload\n")
            member.Shape.content = "Edited during export"
            self.assertEqual(record["shape"].content, original)

        self.writer.reset_mock()
        self.writer.side_effect = stage_then_edit
        result = self._run()

        self.writer.assert_called_once()
        self.assertEqual(result["publication_state"], "not-published")
        self.assertEqual(result["successful_files"], 0)
        self.assertEqual(result["output_directory"], str(self.parent))
        self.assertEqual(result["manifest_path"], "")
        details = "\n".join(result["failure_details"])
        self.assertIn("prepared source changed during export", details)
        self.box.setDetailedText.assert_called_with(details)
        self.box.addButton.assert_not_called()
        self._assert_previous_only()
        selected, = self.gui.Selection.getSelectionEx.return_value
        self.assertIs(selected.Object, self.outline)
        self.assertFalse(selected.SubElementNames)
        self.assertEqual(member.Shape.content, "Edited during export")
        member.Shape.content = original
        before.verify_current()

    def test_selection_change_inside_last_writer_blocks_publication(self):
        def change_selection(*args):
            self._write_payload(*args)
            self.gui.Selection.getSelectionEx.return_value = []

        self.writer.side_effect = change_selection
        result = self._run()
        self.assertEqual(result["publication_state"], "not-published")
        self.assertEqual(result["successful_files"], 0)
        self.assertTrue(result["failure_details"])
        self.box.addButton.assert_not_called()
        self._assert_previous_only()

    def test_replacing_whole_selection_after_csv_blocks_publication(self):
        self.prompt.return_value = ("svg", True)
        replacement = SimpleNamespace(Document=self.document)
        self.assertEqual(replacement, self.outline)
        self.assertIsNot(replacement, self.outline)
        selection = self.gui.Selection.getSelectionEx
        write_csv = xo001_export.write_core_export_csv
        staged = set()

        def replace_after_csv(path, rows):
            write_csv(path, rows)
            staged.update(item.name for item in Path(path).parent.iterdir())
            selection.return_value = [
                SimpleNamespace(Object=replacement, SubElementNames=()),
            ]

        with patch.object(
            xo001_export, "write_core_export_csv", replace_after_csv,
        ):
            result = self._run()

        self.assertEqual(staged, {f"{PAYLOAD}.svg", CSV})
        self.assertIs(selection.return_value[0].Object, replacement)
        self.assertEqual(result["publication_state"], "not-published")
        self.assertEqual(result["successful_files"], 0)
        self.assertEqual(result["output_directory"], str(self.parent))
        self.assertEqual(result["manifest_path"], "")
        details = "\n".join(result["failure_details"])
        self.assertIn("document, selection or Workbench changed", details)
        self.box.setDetailedText.assert_called_with(details)
        self.box.addButton.assert_not_called()
        self.qt_gui.QDesktopServices.openUrl.assert_not_called()
        self._assert_previous_only()

    def test_completed_result_opens_only_the_published_folder(self):
        self.box.clickedButton.return_value = self.box.addButton.return_value
        result = self._run()
        self.assertEqual(result["publication_state"], "published")
        self.qt_gui.QDesktopServices.openUrl.assert_called_once_with(result["output_directory"])
        self.qt_gui.QDesktopServices.openUrl.return_value = False
        result = self._run()
        self.assertEqual(result["publication_state"], "published")
        self.assertEqual(result["successful_files"], 1)
        self.assertIn("Could not open", " ".join(result["failure_details"]))

    def test_writer_error_preserves_previous_output(self):
        def fail(*args):
            self._write_payload(*args)
            raise RuntimeError("injected writer failure")

        self.writer.side_effect = fail
        self.prompt.return_value = ("step", True)
        result = self._run()
        self.assertEqual(result["publication_state"], "not-published")
        self.assertEqual(result["successful_files"], 0)
        self.assertIn("injected writer failure", " ".join(result["failure_details"]))
        self._assert_previous_only()


if __name__ == "__main__":
    main(verbosity=2)
