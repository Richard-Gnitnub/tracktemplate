"""Prove transition workflows in the installed development Addon."""

from dataclasses import replace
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
CREATE_COMMAND_NAME = "TrackTemplate_CreateTransition"
EDIT_MENU_COMMAND = (COMMAND_NAME, "Edit Transition")
CREATE_MENU_COMMAND = (CREATE_COMMAND_NAME, "Create Transition")
COMPOSITION_MODULE = "tracktemplate.freecad_composition"
COMPOSITION_PATH = "tracktemplate/freecad_composition.py"
CREATION_MODULE = "tracktemplate.ui.transition_creation"
CREATION_PATH = "tracktemplate/ui/transition_creation.py"
EDITOR_TITLE = "TrackTemplate transition editor"
SENTINEL = "TRACKTEMPLATE_DEVELOPMENT_TRANSITION_EDITOR_PASSED"
CREATION_SENTINEL = "TRACKTEMPLATE_DEVELOPMENT_TRANSITION_CREATION_PASSED"
ACTION_REFRESH_LIMIT_SECONDS = 1


def _menu_action(window, *, command=EDIT_MENU_COMMAND):
    _command_name, label = command
    menus = [action.menu() for action in window.menuBar().actions()
             if action.text().replace("&", "") == "TrackTemplate"]
    _require(len(menus) == 1 and menus[0] is not None,
             "TrackTemplate Workbench menu is missing or ambiguous")
    actions = [action for action in menus[0].actions()
               if action.text().replace("&", "") == label]
    _require(len(actions) == 1, f"{label} is missing or ambiguous")
    return actions[0]


def _menu_state(app, gui, window, document, workbench, *, command):
    command_name, _label = command
    action = _menu_action(window, command=command)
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
        "command_active": gui.Command.get(command_name).isActive(),
        "menu_enabled": action.isEnabled(),
        "menu_visible": action.isVisible(),
    }


def _wait_for_menu_action(app, gui, qt_test, window, document, workbench,
                          result, *, command=EDIT_MENU_COMMAND,
                          refresh_key="menu_action_refresh"):
    """Observe FreeCAD's normal action refresh before using the menu."""
    _command_name, label = command
    started = monotonic()
    deadline = started + ACTION_REFRESH_LIMIT_SECONDS
    action, state = _menu_state(
        app, gui, window, document, workbench, command=command,
    )
    refresh = {
        "target_document": document.Name,
        "target_workbench": WORKBENCH_NAME,
        "before": state,
    }
    result[refresh_key] = refresh
    while not state["menu_enabled"]:
        remaining_ms = int((deadline - monotonic()) * 1000)
        if remaining_ms <= 0:
            break
        qt_test.QTest.qWait(min(50, remaining_ms))
        action, state = _menu_state(
            app, gui, window, document, workbench, command=command,
        )

    elapsed = monotonic() - started
    refresh.update(after=state, elapsed_seconds=elapsed)
    _require(state["app_document_matches"] and state["gui_document_matches"]
             and state["workbench_matches"],
             f"{label} target document or Workbench is not active")
    _require(state["menu_enabled"] and state["menu_visible"]
             and state["command_active"]
             and elapsed <= ACTION_REFRESH_LIMIT_SECONDS,
             f"{label} did not become available within one second")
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


def _fill_creation_dialog(dialog, qt_widgets, intent):
    form = dialog.layout()
    _require(isinstance(form, qt_widgets.QFormLayout),
             "Create Transition has no form layout")
    role = qt_widgets.QFormLayout.ItemRole
    fields = {}
    for row in range(form.rowCount()):
        label_item = form.itemAt(row, role.LabelRole)
        if label_item is None:
            continue
        field_item = form.itemAt(row, role.FieldRole)
        label = label_item.widget()
        _require(isinstance(label, qt_widgets.QLabel)
                 and field_item is not None and label.text() not in fields,
                 "Malformed or duplicate Create Transition form label")
        fields[label.text()] = field_item.widget()

    values = {
        "Track name": intent.track_name,
        "Circle centre Y (mm)": intent.circle_centre_y_mm,
        "Radius (mm)": intent.radius_mm,
        "Target signed offset (mm)": intent.target_signed_offset_mm,
        "Total turn angle (rad)": intent.total_angle_rad,
    }
    _require(fields.keys() == {*values, "Transition end"},
             "Create Transition form fields differ from the reviewed input")
    for label, value in values.items():
        field = fields[label]
        _require(isinstance(field, qt_widgets.QLineEdit)
                 and field.isVisible() and field.isEnabled(),
                 f"Create Transition text field unavailable: {label}")
        field.setText(str(value))
    end = fields["Transition end"]
    _require(isinstance(end, qt_widgets.QComboBox)
             and end.isVisible() and end.isEnabled(),
             "Create Transition end selector unavailable")
    index = end.findText(intent.end_name)
    _require(index >= 0, "Expected transition end is unavailable")
    end.setCurrentIndex(index)


def _submit_create_dialog(action, window, qt_core, qt_widgets, intent):
    """Submit the real Create button while the command owns the modal loop."""
    _command_name, label = CREATE_MENU_COMMAND

    def visible_dialogs():
        return [
            dialog for dialog in window.findChildren(qt_widgets.QDialog)
            if dialog.windowTitle() == label and dialog.isVisible()
        ]

    _require(not visible_dialogs(), "A Create Transition dialog is open")
    timer = qt_core.QTimer()
    timer.setSingleShot(True)
    deadline = monotonic() + ACTION_REFRESH_LIMIT_SECONDS
    active = True
    accepted = False
    failure = None

    def submit():
        nonlocal accepted, failure
        if not active:
            return
        dialogs = []
        try:
            dialogs = visible_dialogs()
            if not dialogs and monotonic() < deadline:
                timer.start(25)
                return
            _require(monotonic() < deadline and len(dialogs) == 1,
                     "Expected one visible Create Transition dialog")
            dialog = dialogs[0]
            _fill_creation_dialog(dialog, qt_widgets, intent)
            boxes = dialog.findChildren(qt_widgets.QDialogButtonBox)
            _require(len(boxes) == 1, "Expected one Create button box")
            standard = qt_widgets.QDialogButtonBox.StandardButton
            button = boxes[0].button(standard.Ok)
            _require(button is not None and button.isVisible()
                     and button.isEnabled() and button.text() == "Create",
                     "The Create Transition button is unavailable")
            button.click()
            accepted_code = qt_widgets.QDialog.DialogCode.Accepted
            _require(not dialog.isVisible() and dialog.result() == accepted_code,
                     "The Create button did not accept the input")
            accepted = True
        except Exception as error:
            failure = error
            for dialog in dialogs:
                if dialog.isVisible():
                    dialog.reject()

    timer.timeout.connect(submit)
    timer.start(0)
    try:
        action.trigger()
    finally:
        active = False
        timer.stop()
    if failure is not None:
        raise RuntimeError("Create Transition input failed") from failure
    _require(accepted, "Create Transition returned before dialog acceptance")


def _create_initial_transition(app, gui, qt_core, qt_test, qt_widgets,
                               workbench, document, adapter, initial, result):
    window = gui.getMainWindow()
    _require(not document.Objects
             and int(document.UndoCount) == int(document.RedoCount) == 0,
             "Create Transition did not start with an empty document")
    creation = {"objects_before": len(document.Objects)}
    result["creation"] = creation
    gui.updateGui()
    action = _wait_for_menu_action(
        app, gui, qt_test, window, document, workbench, result,
        command=CREATE_MENU_COMMAND, refresh_key="create_menu_action_refresh",
    )
    _submit_create_dialog(action, window, qt_core, qt_widgets, initial.intent)
    gui.updateGui()
    _flush_dialog_deletion(qt_core)
    _require(not any(
        dialog.windowTitle() == CREATE_MENU_COMMAND[1]
        for dialog in window.findChildren(qt_widgets.QDialog)
    ), "Create Transition left a dialog")
    creation.update(
        objects_after_create=len(document.Objects),
        undo_transactions=int(document.UndoCount),
    )
    _obj, created = _stored_state(adapter, document)
    identity = created.intent.transition_id
    expected = replace(
        initial, intent=replace(initial.intent, transition_id=identity),
    )
    _require(identity != initial.intent.transition_id
             and created == expected
             and int(document.UndoCount) == 1 and int(document.RedoCount) == 0,
             "Create did not produce the expected state in one transaction")
    creation["transition_id"] = identity

    document.undo()
    gui.updateGui()
    creation["objects_after_undo"] = len(document.Objects)
    _require(not document.Objects
             and not adapter.read_transition_objects(document)
             and int(document.UndoCount) == 0 and int(document.RedoCount) == 1,
             "Undo did not remove the created transition")
    document.redo()
    gui.updateGui()
    creation["objects_after_redo"] = len(document.Objects)
    obj, restored = _stored_state(adapter, document)
    _require(restored == created
             and int(document.UndoCount) == 1 and int(document.RedoCount) == 0,
             "Redo did not restore the created transition and its identity")
    return obj, restored


def _exercise_edit(app, gui, qt_core, qt_test, qt_widgets, workbench,
                   qualification, output, result, *, create_transition=False):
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
        if create_transition:
            obj, initial = _create_initial_transition(
                app, gui, qt_core, qt_test, qt_widgets, workbench, document,
                adapter, initial, result,
            )
            expected = replace(
                expected,
                intent=replace(
                    expected.intent,
                    transition_id=initial.intent.transition_id,
                ),
            )
        else:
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
    """Schedule the existing Edit proof and write an exclusive result."""
    _start(
        addon_root, source_commit, manifest_sha256, profile_id, result_path,
        create_transition=False,
    )


def start_creation(addon_root, source_commit, manifest_sha256, profile_id,
                   result_path):
    """Schedule the Create, Undo, Redo, Edit and save/reopen proof."""
    _start(
        addon_root, source_commit, manifest_sha256, profile_id, result_path,
        create_transition=True,
    )


def _start(addon_root, source_commit, manifest_sha256, profile_id, result_path,
           *, create_transition):
    import FreeCAD as app
    import FreeCADGui as gui
    from PySide6 import QtCore, QtTest, QtWidgets

    addon_root = Path(addon_root)
    result_path = Path(result_path)
    _require(result_path.is_absolute()
             and result_path.parent.resolve(strict=True) == result_path.parent
             and not os.path.lexists(result_path),
             "Result path must be absent in a canonical run directory")
    sentinel = CREATION_SENTINEL if create_transition else SENTINEL
    command_name = CREATE_COMMAND_NAME if create_transition else COMMAND_NAME
    result = {
        "schema_version": 1,
        "source_commit": source_commit,
        "manifest_sha256": manifest_sha256,
        "command_name": command_name,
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
                create_transition=create_transition,
            )
            result["documents_after"] = _document_names(app)
            _require(not result["documents_after"],
                     "The workflow left open documents")
            origins = _module_evidence(addon_root, files)
            _require(origins.get(COMPOSITION_MODULE) == COMPOSITION_PATH,
                     "Editor did not use the installed composition module")
            result["module_origins"] = origins
            result["composition_sha256"] = files[COMPOSITION_PATH]["sha256"]
            if create_transition:
                _require(origins.get(CREATION_MODULE) == CREATION_PATH,
                         "Create did not use its installed form module")
                result["creation"]["form_sha256"] = (
                    files[CREATION_PATH]["sha256"]
                )
            _verify_addon(addon_root, source_commit, manifest_sha256)
            _require(_read_only_modes(addon_root) == modes_before,
                     "Installed Addon file modes changed during the workflow")
            result["installed_modes_unchanged"] = True
            result.update(status="PASS", sentinel=sentinel)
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
                os.write(1, (sentinel + "\n").encode("ascii"))
        except Exception:
            code = 1
            traceback.print_exc()
        finally:
            sys.stderr.flush()
            QtCore.QCoreApplication.exit(code)

    QtCore.QTimer.singleShot(750, execute)
