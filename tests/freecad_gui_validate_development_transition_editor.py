"""Prove one edit and save/reopen from the installed development Addon."""

from hashlib import sha256
import json
import os
from pathlib import Path
from stat import S_IMODE
import sys
from time import monotonic
import traceback
import zipfile

from freecad_validate_development_workbench import (
    WORKBENCH_NAME,
    _click_selector,
    _DocumentObserver,
    _document_names,
    _module_evidence,
    _require,
    _verify_addon,
)


COMMAND_NAME = "TrackTemplate_EditTransition"
COMPOSITION_MODULE = "tracktemplate.freecad_composition"
COMPOSITION_PATH = "tracktemplate/freecad_composition.py"
EDITOR_TITLE = "TrackTemplate transition editor"
SENTINEL = "TRACKTEMPLATE_DEVELOPMENT_TRANSITION_EDITOR_PASSED"
ACTION_REFRESH_LIMIT_SECONDS = 1


def _menu_action(window):
    menus = [action.menu() for action in window.menuBar().actions()
             if action.text().replace("&", "") == "TrackTemplate"]
    _require(len(menus) == 1 and menus[0] is not None,
             "TrackTemplate Workbench menu is missing or ambiguous")
    actions = [action for action in menus[0].actions()
               if action.text().replace("&", "") == "Edit Transition"]
    _require(len(actions) == 1, "Edit Transition is missing or ambiguous")
    return actions[0]


def _menu_state(app, gui, window, document, workbench):
    action = _menu_action(window)
    app_document = app.ActiveDocument
    gui_app_document = getattr(gui.activeDocument(), "Document", None)
    active_workbench = gui.activeWorkbench()
    return action, {
        "app_document": getattr(app_document, "Name", None),
        "app_document_matches": app_document is document,
        "gui_document": getattr(gui_app_document, "Name", None),
        "gui_document_matches": gui_app_document is document,
        "workbench": type(active_workbench).__name__,
        "workbench_matches": active_workbench is workbench,
        "command_active": gui.Command.get(COMMAND_NAME).isActive(),
        "menu_enabled": action.isEnabled(),
        "menu_visible": action.isVisible(),
    }


def _wait_for_menu_action(app, gui, qt_test, window, document, workbench,
                          result):
    """Observe FreeCAD's normal action refresh before using the menu."""
    started = monotonic()
    deadline = started + ACTION_REFRESH_LIMIT_SECONDS
    action, state = _menu_state(app, gui, window, document, workbench)
    refresh = {
        "target_document": document.Name,
        "target_workbench": WORKBENCH_NAME,
        "before": state,
    }
    result["menu_action_refresh"] = refresh
    while not state["menu_enabled"]:
        remaining_ms = int((deadline - monotonic()) * 1000)
        if remaining_ms <= 0:
            break
        qt_test.QTest.qWait(min(50, remaining_ms))
        action, state = _menu_state(app, gui, window, document, workbench)

    elapsed = monotonic() - started
    refresh.update(after=state, elapsed_seconds=elapsed)
    _require(state["app_document_matches"] and state["gui_document_matches"]
             and state["workbench_matches"],
             "Edit Transition target document or Workbench is not active")
    _require(state["menu_enabled"] and state["menu_visible"]
             and state["command_active"]
             and elapsed <= ACTION_REFRESH_LIMIT_SECONDS,
             "Edit Transition did not become available within one second")
    return action


def _editors(window, qt_widgets):
    return [dialog for dialog in window.findChildren(qt_widgets.QDialog)
            if dialog.windowTitle() == EDITOR_TITLE]


def _flush_dialog_deletion(qt_core):
    qt_core.QCoreApplication.sendPostedEvents(
        None, qt_core.QEvent.Type.DeferredDelete,
    )


def _stored_state(adapter, document):
    records = adapter.read_transition_objects(document)
    _require(len(records) == len(document.Objects) == 1,
             "Expected one canonical object")
    obj, state = records[0]
    _require(not hasattr(obj, "Shape"), "Edit added exact geometry")
    return obj, state


def _read_only_modes(root):
    modes = {path.relative_to(root).as_posix(): S_IMODE(path.stat().st_mode)
             for path in (root, *root.rglob("*"))}
    _require(all(not mode & 0o222 for mode in modes.values()),
             "Installed Addon is writable")
    return modes


def _exercise_edit(app, gui, qt_core, qt_test, qt_widgets, workbench,
                   qualification, output, result):
    from phase5_transition_representative_workload import (
        EDITED_EXIT_TRANSITION_LENGTH_MM,
        EXIT_TRANSITION_LENGTH_MM,
        state_for_end,
    )
    from tracktemplate.adapters.freecad import transition_state as adapter
    from tracktemplate.presentation.transition_coin_viewprovider import (
        TRANSITION_COIN_RESIDUAL_NODE_NAME,
    )

    window = gui.getMainWindow()
    initial = state_for_end("Exit", EXIT_TRANSITION_LENGTH_MM)
    expected = state_for_end("Exit", EDITED_EXIT_TRANSITION_LENGTH_MM)
    document = app.newDocument("DevelopmentTransitionEditor")
    try:
        document.UndoMode = 1
        obj = adapter.FreeCADTransitionStore(qualification).create(
            document, initial,
        )
        document.recompute()
        document.clearUndos()
        baseline_proxy = obj.ViewObject.Proxy
        switch = obj.ViewObject.SwitchNode
        baseline_children = int(switch.getNumChildren())
        baseline_child = switch.whichChild.getValue()
        gui.updateGui()
        action = _wait_for_menu_action(
            app, gui, qt_test, window, document, workbench, result,
        )
        action.trigger()
        gui.updateGui()
        dialogs = _editors(window, qt_widgets)
        _require(len(dialogs) == 1 and dialogs[0].isVisible(),
                 "Menu did not open one transition editor")
        dialog = dialogs[0]
        proxy = obj.ViewObject.Proxy
        _require(proxy is not baseline_proxy and proxy.attached,
                 "Menu did not attach the existing preview")
        _require(_stored_state(adapter, document)[1] == initial
                 and int(document.UndoCount) == 0,
                 "Opening the editor changed the document")

        gui.Selection.addSelection(document.Name, obj.Name, proxy.element_name)
        gui.runCommand(COMMAND_NAME)
        gui.updateGui()
        _require(_editors(window, qt_widgets) == [dialog]
                 and dialog.isVisible()
                 and obj.ViewObject.Proxy is proxy,
                 "Refreshing selection duplicated the editor or preview")
        identity = dialog.findChild(
            qt_widgets.QLabel, "TrackTemplateSelectedTransition",
        )
        length = dialog.findChild(
            qt_widgets.QLineEdit, "TrackTemplateTransitionLength",
        )
        apply = dialog.findChild(
            qt_widgets.QPushButton, "TrackTemplateApplyTransitionEdit",
        )
        _require(identity is not None and length is not None
                 and apply is not None and apply.isEnabled()
                 and identity.text() == initial.intent.transition_id
                 and length.text() == f"{EXIT_TRANSITION_LENGTH_MM:.3f}",
                 "Editor did not resolve the selected canonical transition")
        length.setText(f"{EDITED_EXIT_TRANSITION_LENGTH_MM:.3f}")
        apply.click()
        gui.updateGui()
        edited = _stored_state(adapter, document)[1]
        _require(edited == expected and int(document.UndoCount) == 1,
                 "Apply did not save the expected state in one transaction")

        _require(not os.path.lexists(output), "Save target already exists")
        document.saveAs(str(output))
        gui.updateGui()
        _flush_dialog_deletion(qt_core)
        _require(output.is_file() and output.stat().st_size > 0,
                 "Save did not produce a FreeCAD document")
        _require(not _editors(window, qt_widgets)
                 and not proxy.attached
                 and obj.ViewObject.Proxy == baseline_proxy
                 and int(switch.getNumChildren()) == baseline_children + 1
                 and switch.whichChild.getValue() == baseline_child
                 and not gui.Selection.getSelectionEx(document.Name),
                 "Save did not retire the derived preview and editor")
        residuals = [
            child for child in
            (switch.getChild(index) for index in range(baseline_children + 1))
            if str(child.getName()) == TRANSITION_COIN_RESIDUAL_NODE_NAME
        ]
        _require(len(residuals) == 1 and residuals[0].getNumChildren() == 0,
                 "Save left more than the permitted empty view residual")
    finally:
        app.closeDocument(document.Name)

    with zipfile.ZipFile(output) as archive:
        view_xml = archive.read("GuiDocument.xml")
        _require(not any(marker in view_xml for marker in (
            b"TransitionCoinViewProviderFixture",
            TRANSITION_COIN_RESIDUAL_NODE_NAME.encode("ascii"),
        )), "Transient view state was persisted")
    payload_hash = sha256(output.read_bytes()).hexdigest()
    reopened = app.openDocument(str(output))
    try:
        reopened_obj, reopened_state = _stored_state(adapter, reopened)
        _require(reopened_state == edited,
                 "The reopened transition differs from the edited state")
        _require(not _editors(window, qt_widgets),
                 "Reopen started a transition editor")
        gui.runCommand(COMMAND_NAME)
        gui.updateGui()
        reopened_proxy = reopened_obj.ViewObject.Proxy
        reopened_editors = _editors(window, qt_widgets)
        _require(reopened_proxy.attached
                 and len(reopened_editors) == 1
                 and reopened_editors[0].isVisible(),
                 "Could not open the editor for the direct close check")
    finally:
        app.closeDocument(reopened.Name)
    gui.updateGui()
    _flush_dialog_deletion(qt_core)
    _require(not reopened_proxy.attached
             and not _editors(window, qt_widgets),
             "Direct close did not retire the preview and editor")
    _require(sha256(output.read_bytes()).hexdigest() == payload_hash,
             "Reopen changed the saved document")
    result.update(
        transition_id=initial.intent.transition_id,
        length_before_mm=initial.analysis.transition_length_mm,
        length_reopened_mm=edited.analysis.transition_length_mm,
        undo_transactions=1,
        empty_residual_count=1,
        direct_close_cleanup=True,
        saved_sha256=payload_hash,
    )


def start(addon_root, source_commit, manifest_sha256, profile_id, result_path):
    """Schedule one guarded GUI proof and write an exclusive result."""
    import FreeCAD as app
    import FreeCADGui as gui
    from PySide6 import QtCore, QtTest, QtWidgets

    addon_root = Path(addon_root)
    result_path = Path(result_path)
    _require(result_path.is_absolute()
             and result_path.parent.resolve(strict=True) == result_path.parent
             and not os.path.lexists(result_path),
             "Result path must be absent in a canonical run directory")
    result = {
        "schema_version": 1,
        "source_commit": source_commit,
        "manifest_sha256": manifest_sha256,
        "command_name": COMMAND_NAME,
        "status": "FAIL",
    }
    deadline = monotonic() + 25

    def execute():
        code = 1
        try:
            window = gui.getMainWindow()
            splash_visible = any(
                isinstance(widget, QtWidgets.QSplashScreen)
                and widget.isVisible()
                for widget in QtWidgets.QApplication.topLevelWidgets()
            )
            ready = window is not None and window.isVisible() and not splash_visible
            if not ready and monotonic() < deadline:
                QtCore.QTimer.singleShot(100, execute)
                return
            _require(ready, "FreeCAD main window did not become ready")
            user_data = Path(os.environ["FREECAD_USER_DATA"]).resolve(strict=True)
            _require(Path(app.getUserAppDataDir()).resolve(strict=True)
                     == user_data and addon_root.parent == user_data / "Mod",
                     "Addon is outside the isolated FreeCAD Mod directory")
            files = _verify_addon(addon_root, source_commit, manifest_sha256)
            modes_before = _read_only_modes(addon_root)
            result["documents_before"] = _document_names(app)
            _require(not result["documents_before"],
                     "The isolated session started with open documents")
            workbench = gui.listWorkbenches().get(WORKBENCH_NAME)
            _require(workbench is not None and workbench.qualification is None,
                     "Expected an installed, uninitialised Workbench")
            observer = _DocumentObserver()
            app.addDocumentObserver(observer)
            try:
                _click_selector(window, QtCore, QtTest, QtWidgets, result)
                _require(gui.activeWorkbench() is workbench,
                         "Selector did not start the installed Workbench")
                result["documents_after_selection"] = _document_names(app)
            finally:
                app.removeDocumentObserver(observer)
                result["selector_document_events"] = observer.events
            _require(not observer.events, "Selecting Workbench changed documents")
            _require(not result["documents_after_selection"],
                     "Selecting Workbench left open documents")
            qualification = workbench.qualification
            evaluation = qualification["compatibility_evaluation"]
            _require(evaluation.get("status") == "qualified"
                     and evaluation.get("matched_profile_id") == profile_id,
                     "Workbench started with a different runtime profile")
            result["qualification"] = qualification
            _module_evidence(addon_root, files)
            _menu_action(window)
            _exercise_edit(
                app, gui, QtCore, QtTest, QtWidgets, workbench, qualification,
                result_path.with_name("edited-transition.FCStd"), result,
            )
            result["documents_after"] = _document_names(app)
            _require(not result["documents_after"],
                     "The workflow left open documents")
            origins = _module_evidence(addon_root, files)
            _require(origins.get(COMPOSITION_MODULE) == COMPOSITION_PATH,
                     "Editor did not use the installed composition module")
            result["module_origins"] = origins
            result["composition_sha256"] = files[COMPOSITION_PATH]["sha256"]
            _verify_addon(addon_root, source_commit, manifest_sha256)
            _require(_read_only_modes(addon_root) == modes_before,
                     "Installed Addon file modes changed during the workflow")
            result["installed_modes_unchanged"] = True
            result.update(status="PASS", sentinel=SENTINEL)
            code = 0
        except Exception:
            result["diagnostic"] = traceback.format_exc()
            traceback.print_exc()
        try:
            with result_path.open("x", encoding="utf-8") as stream:
                json.dump(result, stream, indent=2, sort_keys=True,
                          allow_nan=False)
                stream.write("\n")
            if code == 0:
                os.write(1, (SENTINEL + "\n").encode("ascii"))
        except Exception:
            code = 1
            traceback.print_exc()
        finally:
            sys.stderr.flush()
            QtCore.QCoreApplication.exit(code)

    QtCore.QTimer.singleShot(750, execute)
