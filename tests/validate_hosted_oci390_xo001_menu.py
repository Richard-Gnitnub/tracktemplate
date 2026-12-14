"""Prove the menu-only driver can isolate GUI-call errors without exporting."""

import json
from pathlib import Path
from runpy import run_path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch


ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests"), str(ROOT / "tools")]

from tools import hosted_oci390_xo001_menu as menu  # noqa: E402


class MenuDiagnostic(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory(prefix="tt-oci-xo001-menu-")
        self.addCleanup(scratch.cleanup)
        self.stage = Path(scratch.name).resolve()
        self.profile = self.stage / "profile/user-data"
        self.addon = self.profile / "Mod/tracktemplate_dev"
        self.addon.mkdir(parents=True)
        self.fixture = self.stage / "input.FCStd"
        self.fixture.write_bytes(b"offline fixture marker")
        self.prior = self.stage / "exports/Selected_Export_previous"
        self.prior.mkdir(parents=True)
        (self.prior / "previous.txt").write_text("protected output marker")
        self.driver = run_path(str(ROOT / "tests/freecad_validate_xo001_svg_workbench.py"))
        self.scope = {
            "source_commit": "a" * 40, "installed_manifest_sha256": "b" * 64,
            "installed_file_count": 1, "profile_id": "test-profile",
            "inputs": {"input.FCStd": self.driver["_file_identity"](self.fixture)},
        }
        self.driver["_verify_addon"] = Mock(return_value={"test": {}})
        self.driver["start"] = Mock(side_effect=AssertionError("An export driver was started"))
        self.outline = SimpleNamespace(Label=self.driver["OUTLINE_LABEL"])
        self.document = SimpleNamespace(Name="private-document", Objects=[None] * 26,
                                        getObject=lambda name: self.outline)
        self.app = SimpleNamespace(
            ActiveDocument=None,
            getUserAppDataDir=lambda: str(self.profile),
            listDocuments=lambda: ({self.document.Name: self.document}
                                   if self.app.ActiveDocument is self.document else {}),
            openDocument=Mock(side_effect=self._open),
            closeDocument=Mock(side_effect=self._close),
        )
        self.selected = []
        self.workbench = SimpleNamespace(qualification=None)
        self.gui = SimpleNamespace(
            listWorkbenches=lambda: {self.driver["WORKBENCH_NAME"]: self.workbench},
            activeWorkbench=lambda: self.workbench,
            activeDocument=lambda: SimpleNamespace(Document=self.app.ActiveDocument),
            Selection=SimpleNamespace(getSelectionEx=lambda *args: self.selected),
            Command=SimpleNamespace(get=lambda name: SimpleNamespace(
                isActive=lambda: bool(self.selected))),
            runCommand=Mock(side_effect=AssertionError("A GUI command was triggered")),
        )
        self.driver["_click_selector"] = Mock(side_effect=self._activate)
        self.driver["select_outline"] = Mock(side_effect=self._select)
        self.action = SimpleNamespace(
            text=Mock(return_value="Selected &Export XO-001"),
            trigger=Mock(side_effect=AssertionError("Selected Export was triggered")),
            isEnabled=lambda: True, isVisible=lambda: True,
        )
        self.menu = SimpleNamespace(actions=Mock(return_value=[self.action]))
        self.top_action = SimpleNamespace(
            text=lambda: "Track&Template",
            menu=Mock(side_effect=RuntimeError("Simulated QMenu wrapper invalidation")),
        )
        self.window = SimpleNamespace(
            isVisible=lambda: True,
            menuBar=lambda: SimpleNamespace(actions=lambda: [self.top_action]),
        )
        self.gui.getMainWindow = lambda: self.window
        self.widgets = SimpleNamespace(
            QMenu=SimpleNamespace(menuInAction=Mock(return_value=self.menu)),
            QSplashScreen=type("Splash", (), {}),
            QApplication=SimpleNamespace(topLevelWidgets=lambda: []),
        )
        self.exit = Mock()
        self.timer = Mock()
        self.qt = SimpleNamespace(
            QtCore=SimpleNamespace(QTimer=SimpleNamespace(singleShot=self.timer),
                                   QCoreApplication=SimpleNamespace(exit=self.exit)),
            QtTest=SimpleNamespace(QTest=SimpleNamespace(qWait=Mock())),
            QtWidgets=self.widgets,
        )

    def _open(self, name):
        self.assertEqual(name, str(self.fixture))
        self.app.ActiveDocument = self.document
        return self.document

    def _close(self, name):
        self.assertEqual(name, self.document.Name)
        self.app.ActiveDocument = None
        self.selected.clear()

    def _activate(self, window, core, test, widgets, observations):
        self.workbench.qualification = {"compatibility_evaluation": {
            "status": "qualified", "matched_profile_id": self.scope["profile_id"],
        }}

    def _select(self, window, core, widgets, test, gui, document, outline, observations):
        self.assertIs(document, self.document)
        self.assertIs(outline, self.outline)
        self.selected.append(outline)

    def _run_guest(self):
        with (patch.dict(sys.modules, {"FreeCAD": self.app, "FreeCADGui": self.gui,
                                      "PySide6": self.qt}),
              patch.object(sys, "path", sys.path[:]),
              patch.object(menu, "run_path", return_value=self.driver),
              patch.object(menu.os, "write") as emit):
            menu.start(self.stage, self.scope)
            self.timer.assert_called_once()
            delay, callback = self.timer.call_args.args
            self.assertEqual(delay, 750)
            callback()
        data = (self.stage / menu.REPORT).read_bytes()
        self.assertLessEqual(len(data), menu.REPORT_LIMIT)
        self.assertNotIn(b"private", data)
        self.assertNotIn(b"Traceback", data)
        record = menu.validate_report(json.loads(data))
        if record["status"] == "PASS":
            emit.assert_called_once_with(1, (menu.SENTINEL + "\n").encode("ascii"))
            self.exit.assert_called_once_with(0)
        else:
            emit.assert_not_called()
            self.exit.assert_called_once_with(1)
        self.driver["start"].assert_not_called()
        self.action.trigger.assert_not_called()
        self.gui.runCommand.assert_not_called()
        self.driver["select_outline"].assert_called_once()
        self.app.closeDocument.assert_called_once_with(self.document.Name)
        return record

    def test_found_menu_action_stops_and_cleans_up(self):
        record = self._run_guest()
        self.assertEqual(record["status"], "PASS")
        self.assertEqual(record["stage"], "complete")
        self.assertEqual(record["action_match_count"], 1)
        self.assertTrue(record["outline_selected"])
        self.assertTrue(all(record["cleanup"].values()))
        self.top_action.menu.assert_not_called()
        self.widgets.QMenu.menuInAction.assert_called_once_with(self.top_action)
        invalid = {**record, "cleanup": {**record["cleanup"], "output_unchanged": False}}
        with self.assertRaises(ValueError):
            menu.validate_report(invalid)
        with self.assertRaises(ValueError):
            menu.validate_report({**record, "traceback": "private details"})

    def test_action_list_failure_retains_call(self):
        self.menu.actions.side_effect = RuntimeError("private native menu list error")
        record = self._run_guest()
        self.assertEqual((record["status"], record["stage"], record["error_class"]),
                         ("FAIL", "list-menu-actions", "RuntimeError"))
        self.assertTrue(all(record["cleanup"].values()))
        self.action.text.assert_not_called()

    def test_reading_action_text_is_distinct(self):
        self.action.text.side_effect = RuntimeError("private native label error")
        record = self._run_guest()
        self.assertEqual((record["status"], record["stage"], record["error_class"]),
                         ("FAIL", "read-action-text", "RuntimeError"))
        self.assertTrue(all(record["cleanup"].values()))

    def test_missing_action_preserves_assertion(self):
        self.menu.actions.return_value = []
        record = self._run_guest()
        self.assertEqual((record["status"], record["stage"], record["action_match_count"]),
                         ("FAIL", "selected-export-action-lookup", 0))

    def test_duplicate_actions_preserve_bounded_match_count(self):
        self.menu.actions.return_value = [self.action] * 3
        record = self._run_guest()
        self.assertEqual((record["status"], record["stage"], record["action_match_count"]),
                         ("FAIL", "selected-export-action-lookup", 2))

    def test_first_failure_survives_cleanup_failure(self):
        self.action.text.side_effect = RuntimeError("private native label error")
        self.app.closeDocument.side_effect = ValueError("private cleanup error")
        record = self._run_guest()
        self.assertEqual((record["status"], record["stage"], record["error_class"]),
                         ("FAIL", "read-action-text", "RuntimeError"))
        self.assertEqual(record["cleanup"], {
            "document_closed": False, "selection_cleared": False,
            "fixture_unchanged": True, "output_unchanged": True,
        })

    def test_changed_output_after_lookup_fails_cleanup(self):
        def changed_output():
            (self.prior / "previous.txt").write_text("changed witness")
            return "Selected Export XO-001"

        self.action.text.side_effect = changed_output
        record = self._run_guest()
        self.assertEqual((record["status"], record["stage"]), ("FAIL", "cleanup"))
        self.assertFalse(record["cleanup"]["output_unchanged"])


if __name__ == "__main__":
    unittest.main()
