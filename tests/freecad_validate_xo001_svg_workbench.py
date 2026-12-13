"""Exercise one installed XO-001 Selected Export action on the saved fixture."""

from hashlib import file_digest
from importlib import import_module
import json
import os
from pathlib import Path
import re
from time import monotonic
import traceback
from unittest.mock import patch

from freecad_gui_validate_development_transition_editor import _wait_for_menu_action
from freecad_model_tree_selection import wait_for_model_tree_row
from freecad_validate_development_workbench import (
    WORKBENCH_NAME, _click_selector, _document_names, _module_evidence,
    _require, _verify_addon,
)


# Reuse the accepted activation, cleanup and export observation pattern.
REVIEWED_SVG_DRIVER_SHA256 = "2738aafd9bf40d822b6fc841cc6483394758c321923946235bdb0aec79723b5c"
COMMAND = ("TrackTemplate_SelectedExportXo001", "Selected Export XO-001")
SENTINEL = "TRACKTEMPLATE_XO001_SVG_WORKBENCH_PASSED"
SVG = "Straight_Integrated_managed_crossover_Set_001_Integrated_Crossover_Template_01.svg"
CSV = "Curve_Set_001_Selected_Objects_1652b8ca_Export_Manifest.csv"
FILES = {SVG, CSV}
OUTLINE = "RailwayCrossoverIntegratedOutline_XO_001"
OUTLINE_LABEL = "XO-001 Integrated Cutting Profile"
SOLID = "RailwayCrossoverIntegratedTemplate_XO_001"
SOLID_LABEL = "XO-001 Integrated Crossover Template"
FORMATS = {"DXF", "SVG", "STL", "STEP"}
CSV_LABEL = "Include CSV inventory"
STAGE_PREFIX = ".tracktemplate_core_export_set_"
DESTINATION = re.compile(r"Selected_Export_[0-9a-f]{32}")
CONFIRM_TEXT = "Export the selected XO-001 files?"
RESULT_TEXT = "Export complete. Files: 2"
PICKER_TITLE = "Select export parent folder"
SVG_SHA256 = "7124f8b47f664a07a9ab37dd40832ac34d2fc4f3cbdbef6f0ea35a08de9e99b6"
PART_SHA256 = "a5781e0febf5fcd4d5cd3db92cca31acc1052beecef1bf9e74bb8dbe109df9fd"


def _identity(path):
    info = path.stat()
    return info.st_dev, info.st_ino


def _file_identity(path):
    _require(not path.is_symlink() and path.is_file(), f"Expected a regular file: {path.name}")
    with path.open("rb") as stream:
        checksum = file_digest(stream, "sha256").hexdigest()
    return {"bytes": path.stat().st_size, "sha256": checksum}


def _previous_identity(prior):
    _require(not prior.is_symlink() and prior.is_dir()
             and {child.name for child in prior.iterdir()} == {"previous.txt"},
             "Previous output witness is missing or changed")
    witness = prior / "previous.txt"
    return _identity(prior), _identity(witness), _file_identity(witness)


def _export_inventory(folder):
    _require(not folder.is_symlink() and folder.is_dir()
             and {file.name for file in folder.iterdir()} == FILES,
             "Publication does not contain the complete SVG and CSV set")
    return {name: _file_identity(folder / name)["sha256"] for name in sorted(FILES)}


def observe_rename(native_rename, parent, observations):
    """Observe the same directory and bytes either side of one native no-replace call."""
    def rename(descriptor, stage, destination):
        _require(not observations and Path(stage).name == stage and stage.startswith(STAGE_PREFIX)
                 and DESTINATION.fullmatch(destination), "Unexpected publication call")
        parent_info = os.fstat(descriptor)
        published = parent / destination
        _require((parent_info.st_dev, parent_info.st_ino) == _identity(parent)
                 and not os.path.lexists(published), "Publication parent or previous destination differs")
        staged = parent / stage
        inventory = _export_inventory(staged)
        device, inode = _identity(staged)
        event = {"stage": stage, "destination": destination, "device": device, "inode": inode,
                 "staged": inventory, "published": False}
        observations.append(event)
        native_rename(descriptor, stage, destination)
        _require(not os.path.lexists(staged) and _identity(published) == (device, inode)
                 and _export_inventory(published) == inventory,
                 "The staged set did not appear as the same complete directory")
        event["published"] = True

    return rename


def observe_export(native_export, parent, source, observations):
    """Observe the stock writer without replacing serialization."""
    def export(objects, filename):
        path = Path(filename)
        _require(not observations and path.name == SVG and path.parent.name.startswith(STAGE_PREFIX)
                 and path.parent.parent == parent and not os.path.lexists(path),
                 "Unexpected SVG name, extra writer call or staging path")
        _require(len(objects) == 1, "The SVG writer needs one cutting profile")
        obj, = objects
        temporary = obj.Document
        _require(temporary is not source and temporary.Temporary is True and not temporary.FileName
                 and temporary.getObject(obj.Name) is obj and obj.TypeId == "Part::Feature"
                 and obj.Name.startswith("TemporaryProductionExport_")
                 and obj.Label.startswith(OUTLINE_LABEL)
                 and not obj.Shape.isNull() and bool(obj.Shape.Edges) and not obj.Shape.Solids,
                 "The stock writer did not receive the owned temporary cutting profile")
        event = {"writer": "importSVG.export", "stage": path.parent.name, "file": path.name,
                 "objects": 1, "temporary_document": temporary.Name, "returned": False}
        observations.append(event)
        value = native_export(objects, filename)
        event["returned"] = True
        return value

    return export


def _selection_state(gui, source, outline):
    selected = gui.Selection.getSelectionEx("*", 0)
    _require(len(selected) == 1, "Expected one selected XO-001 object")
    item, = selected
    _require(item.Object is outline and item.DocumentName == source.Name
             and item.ObjectName == OUTLINE and not item.SubElementNames
             and not item.PickedPoints and gui.Selection.isSelected(outline, "", 0),
             "The model tree did not select the exact whole cut profile")
    return {"document": item.DocumentName, "object": item.ObjectName, "label": outline.Label,
            "subelements": list(item.SubElementNames)}


def select_outline(window, core, qt, qt_test, gui, source, outline, observations):
    """Click one model-tree row and verify that FreeCAD selected the whole object."""
    tree, item, document_root = wait_for_model_tree_row(
        window, core, qt, qt_test, document_label=source.Label,
        object_name=OUTLINE, object_label=OUTLINE_LABEL,
        parent_names=(
            "ModelRailwayCurve",
            "RailwayCrossover_XO_001",
            "RailwayCrossoverHostIntegration_XO_001",
        ),
        observations=observations,
    )
    parent = item.parent()
    while parent is not None:
        tree.expandItem(parent)
        parent = parent.parent()
    tree.scrollToItem(item)
    rect = tree.visualItemRect(item)
    _require(rect.isValid() and tree.viewport().rect().contains(rect.center()),
             "The cutting profile row is outside the model tree viewport")
    qt_test.QTest.mouseClick(tree.viewport(), core.Qt.MouseButton.LeftButton,
                             core.Qt.KeyboardModifier.NoModifier, rect.center())
    _require(tree.selectedItems() == [item], "Model tree did not retain the clicked row")
    selection = _selection_state(gui, source, outline)
    # Keep the root wrapper alive through the click and selection check.
    _require(document_root.text(0) == source.Label,
             "The model-tree document changed during selection")
    return selection


def choose_svg(dialog, qt, available, *, include_csv):
    """Inspect format availability, prove checkbox exclusivity, then submit once."""
    checks = dialog.findChildren(qt.QCheckBox)
    boxes = {box.text(): box for box in checks}
    _require(len(checks) == 5 and boxes.keys() == FORMATS | {CSV_LABEL}
             and not any(box.isChecked() for box in boxes.values()),
             "Unexpected initial format choices")
    button_box, = dialog.findChildren(qt.QDialogButtonBox)
    button = button_box.button(qt.QDialogButtonBox.StandardButton.Ok)
    svg, csv = boxes["SVG"], boxes[CSV_LABEL]
    _require(button is not None and button.text() == "Choose output folder"
             and not button.isEnabled() and "SVG" in available and csv.isEnabled()
             and {name for name in FORMATS if boxes[name].isEnabled()} == available,
             "Initial format availability or CSV option differs")
    svg.click()
    _require(svg.isChecked() and svg.isEnabled() and button.isEnabled()
             and all(not boxes[name].isEnabled() and not boxes[name].isChecked()
                     for name in FORMATS - {"SVG"}), "SVG selection is not exclusive")
    svg.click()
    _require(not button.isEnabled() and not any(boxes[name].isChecked() for name in FORMATS)
             and {name for name in FORMATS if boxes[name].isEnabled()} == available,
             "Clearing SVG did not restore format availability")
    svg.click()
    if include_csv:
        csv.click()
    _require(csv.isChecked() is include_csv and svg.isChecked() and button.isEnabled(),
             "CSV changed the selected SVG format")
    details = {"format": "SVG", "csv": include_csv, "exclusive": True,
               "available": sorted(available), "availability_restored": True}
    button.click()
    return details


def confirmation_folder(box, parent, prior, prior_identity, qt, *, include_csv=True):
    """Check absolute planned paths and confirm they do not exist yet."""
    standard = qt.QMessageBox.StandardButton
    text = box.informativeText().splitlines()
    names = [SVG, CSV] if include_csv else [SVG]
    paths = [Path(value) for value in text[:len(names)]]
    _require(len(paths) == len(names), "The confirmation omitted a planned file")
    folder = paths[0].parent
    _require(folder.parent == parent and DESTINATION.fullmatch(folder.name)
             and paths == [folder / name for name in names]
             and text[len(names):] == [
                 "", f"Skipped for this format: {SOLID_LABEL}",
                 "These files go in a new folder. Previous outputs stay available.",
                 "XO-001 chair assignment and fit checks are outstanding.",
             ] and box.standardButtons() == standard.Yes | standard.Cancel
             and box.defaultButton() is box.button(standard.Cancel),
             "The XO-001 confirmation paths, scope or default differ")
    _require(not os.path.lexists(folder) and set(parent.iterdir()) == {prior}
             and _previous_identity(prior) == prior_identity,
             "Output or staging changed before confirmation")
    return folder


def verify_result_box(box, folder, parent, prior, publication, qt):
    """Accept only the final result backed by the observed complete directory."""
    standard = qt.QMessageBox.StandardButton
    event, = publication
    _require(box.text() == RESULT_TEXT and box.informativeText() == str(folder)
             and not box.detailedText() and box.standardButtons() == standard.Close
             and any(button.text() == "Open output folder" for button in box.buttons())
             and event["published"] and event["destination"] == folder.name
             and set(parent.iterdir()) == {prior, folder}
             and _export_inventory(folder) == event["staged"],
             "Success message did not correspond to the complete published set")


def trigger(action, window, core, qt, parent, prior, prior_identity, available, result):
    """Trigger the genuine action once; bypass only the disposable folder chooser."""
    timer = core.QTimer()
    timer.setSingleShot(True)
    phase = "format"
    directory_requests = []
    failures = []
    folder = None

    def pick(owner, title, initial):
        directory_requests.append(title)
        _require(len(directory_requests) == 1 and owner is window
                 and title == PICKER_TITLE and initial == "", "Unexpected folder picker request")
        return str(parent)

    def advance_dialog():
        nonlocal phase, folder
        dialog = qt.QApplication.activeModalWidget()
        try:
            if dialog is None:
                timer.start(25)
                return
            _require(isinstance(dialog, qt.QDialog) and dialog.windowTitle() == COMMAND[1],
                     "Unexpected modal dialog during Selected Export")
            if phase == "format":
                _require(not isinstance(dialog, qt.QMessageBox), "Missing format dialog")
                phase = "confirmation"
                timer.start(25)
                result["format_dialog"] = choose_svg(dialog, qt, available, include_csv=True)
            elif phase == "confirmation":
                _require(isinstance(dialog, qt.QMessageBox) and dialog.text() == CONFIRM_TEXT,
                         "Expected the real XO-001 confirmation")
                folder = confirmation_folder(dialog, parent, prior, prior_identity, qt)
                result["confirmation"] = {"directory": folder.name,
                                          "files": [SVG, CSV], "default_cancel": True}
                phase = "result"
                timer.start(25)
                dialog.button(qt.QMessageBox.StandardButton.Yes).click()
            elif phase == "result":
                _require(isinstance(dialog, qt.QMessageBox), "Expected the real XO-001 result")
                verify_result_box(dialog, folder, parent, prior, result["publication"], qt)
                result["result_dialog"] = {"files": 2, "directory": folder.name, "close": True}
                phase = "done"
                dialog.button(qt.QMessageBox.StandardButton.Close).click()
        except Exception as error:
            timer.stop()
            failures.append(str(error))
            if isinstance(dialog, qt.QDialog) and dialog.windowTitle() == COMMAND[1]:
                dialog.reject()

    timer.timeout.connect(advance_dialog)
    with patch.object(qt.QFileDialog, "getExistingDirectory", side_effect=pick):
        timer.start(0)
        try:
            result["action_triggers"] = 1
            action.trigger()
        finally:
            timer.stop()
    result["directory_requests"] = directory_requests
    _require(not failures and phase == "done" and len(directory_requests) == 1,
             f"XO-001 dialogs did not complete: {failures}")


def host_sources(svg_module, writer_sha256):
    """Check the installed stock SVG and Part sources before touching the writer."""
    _require(writer_sha256 == SVG_SHA256 and callable(svg_module.export), "Unexpected SVG writer")
    host = {}
    for module, path, checksum in (
        (svg_module, Path("/app/freecad/Mod/Draft/importSVG.py"), SVG_SHA256),
        (import_module("Part"), Path("/app/freecad/lib/Part.so"), PART_SHA256),
    ):
        _require(Path(module.__file__).resolve(strict=True) == path
                 and _file_identity(path)["sha256"] == checksum, f"Unexpected host module: {path.name}")
        host[str(path)] = checksum
    return host


def _source_state(source):
    return tuple((obj.Name, obj.Label, tuple(obj.State), obj.ViewObject.Visibility)
                 for obj in source.Objects)


def start(run, scope):
    import FreeCAD as app
    import FreeCADGui as gui
    from PySide6 import QtCore, QtTest, QtWidgets

    from check_xo001_svg_evidence import check_xo001_svg_files

    addon = run / "profile/user-data/Mod/tracktemplate_dev"
    fixture = run / "input.FCStd"
    parent = run / "exports"
    prior = parent / "Selected_Export_previous"
    result = {"status": "FAIL", "source_commit": scope["source_commit"], "input_sha256": None,
              "publication": [], "writer_calls": [], "entry": COMMAND[0], "remaining_documents": None}
    deadline = monotonic() + 25

    def stage(name):
        result["stage"] = name
        os.write(1, ("TRACKTEMPLATE_XO001_SVG_STAGE=" + name + "\n").encode())

    def exercise(window):
        stage("verify-installed-addon")
        _require(scope["test_entry"] == "xo001_svg" and scope["sentinel"] == SENTINEL
                 and scope["format"] == "SVG" and scope["csv"] is True,
                 "The launch scope does not identify this test")
        _require(Path(app.getUserAppDataDir()).resolve(strict=True) == addon.parent.parent,
                 "FreeCAD did not use the isolated profile")
        files = _verify_addon(addon, scope["source_commit"], scope["installed_manifest_sha256"])
        _require(len(files) == scope["installed_file_count"], "Installed Addon inventory differs")
        input_identity = _file_identity(fixture)
        result["input_sha256"] = input_identity["sha256"]
        _require(input_identity == scope["inputs"]["input.FCStd"], "Copied XO-001 identity differs")
        _require(parent.resolve(strict=True) == parent and set(parent.iterdir()) == {prior},
                 "Unexpected output before invoking Selected Export")
        prior_identity = _previous_identity(prior)
        _document_names(app)
        workbench = gui.listWorkbenches().get(WORKBENCH_NAME)
        _require(workbench is not None and workbench.qualification is None,
                 "Installed Workbench is missing or preactivated")
        _click_selector(window, QtCore, QtTest, QtWidgets, result)
        _require(gui.activeWorkbench() is workbench, "Could not activate the installed Addon")
        qualification = workbench.qualification
        result["qualification"] = qualification
        evaluation = qualification["compatibility_evaluation"]
        _require(evaluation["status"] == "qualified"
                 and evaluation["matched_profile_id"] == scope["profile_id"],
                 "FreeCAD runtime does not match the scoped profile")
        _require(not gui.Command.get(COMMAND[0]).isActive(),
                 "Selected Export is active before opening the fixture")
        _document_names(app)

        stage("open-reviewed-source")
        from tracktemplate.adapters.export import core_layout_set
        from tracktemplate.adapters.freecad.core_generated_export import available_core_formats
        from tracktemplate.adapters.freecad.xo001_source import read_xo001_source

        source = app.openDocument(str(fixture))
        name = source.Name
        try:
            _require(app.listDocuments() == {name: source} and len(source.Objects) == 26,
                     "Saved XO-001 did not open as one 26-object document")
            _require(not gui.Selection.getSelectionEx("*", 0)
                     and not gui.Command.get(COMMAND[0]).isActive(),
                     "Selected Export is active without a selected outline")
            outline = source.getObject(OUTLINE)
            _require(outline is not None and outline.Label == OUTLINE_LABEL,
                     "The reviewed XO-001 cutting profile is missing")
            result["selection"] = selection = select_outline(
                window, QtCore, QtWidgets, QtTest, gui, source, outline,
                result.setdefault("tree_lookup", {}),
            )
            action = _wait_for_menu_action(app, gui, QtTest, window, source, workbench,
                                           result, command=COMMAND)
            result["active_without_selection"] = False
            snapshot = read_xo001_source(source, outline)
            records = {record["source_name"]: record for record in snapshot.records}
            _require({key: record["category"] for key, record in records.items()}
                     == {OUTLINE: "CuttingProfile", SOLID: "Solid"}
                     and records[SOLID]["source_label"] == SOLID_LABEL,
                     "The selected cutting and solid record pair differs")
            result["record_ids"] = [record["record_id"] for record in snapshot.records]
            state = _source_state(source)
            svg = import_module("importSVG")
            result["host_sources"] = host_sources(svg, scope["svg_writer_sha256"])
            style = svg.params.get_param("svg_export_style")
            _require(type(style) is int and style == 0, "Unexpected translated SVG page style")
            result["svg_export_style"] = style
            available = {key.upper() for key in available_core_formats()}
            stage("trigger-svg-once")
            rename = observe_rename(core_layout_set._rename_noreplace, parent, result["publication"])
            writer = observe_export(svg.export, parent, source, result["writer_calls"])
            with (patch.object(core_layout_set, "_rename_noreplace", new=rename),
                  patch.object(svg, "export", new=writer)):
                trigger(action, window, QtCore, QtWidgets, parent, prior,
                        prior_identity, available, result)

            stage("verify-svg-and-csv")
            call, = result["writer_calls"]
            event, = result["publication"]
            published = parent / event["destination"]
            result["command_status"] = window.statusBar().currentMessage()
            _require(event["published"] and call["returned"] and call["stage"] == event["stage"]
                     and result["confirmation"]["directory"] == published.name
                     and set(parent.iterdir()) == {prior, published}
                     and result["command_status"]
                     == f"TrackTemplate Selected Export XO-001: wrote 2 files to {published}.",
                     "Selected Export did not report the confirmed SVG and CSV set")
            _require(_previous_identity(prior) == prior_identity, "Previous output changed")
            result["previous_output_preserved"] = True
            artifacts = check_xo001_svg_files(
                published, scope["xo_svg_reference"], include_csv=True,
            )
            _require({filename: item["sha256"] for filename, item in artifacts.items()}
                     == event["staged"], "Parsed files differ from the published set")
            result["exports"] = artifacts
            snapshot.verify_current()
            _require(app.ActiveDocument is source and app.listDocuments() == {name: source}
                     and _selection_state(gui, source, outline) == selection
                     and _source_state(source) == state,
                     "Source, selection or temporary document cleanup differs")
            _require(not any(dialog.isVisible() and dialog.windowTitle() == COMMAND[1]
                             for dialog in window.findChildren(QtWidgets.QDialog)),
                     "A Selected Export dialog remained open")
            _require(_file_identity(fixture) == input_identity, "The copied XO-001 file changed")
            result["source_preserved"] = True
            result["module_origins"] = _module_evidence(addon, files)
            _require({"tracktemplate.adapters.export.core_layout_set",
                      "tracktemplate.adapters.freecad.core_export_document",
                      "tracktemplate.adapters.freecad.core_generated_export",
                      "tracktemplate.adapters.freecad.xo001_export",
                      "tracktemplate.adapters.freecad.xo001_source",
                      "tracktemplate.freecad_composition",
                      "tracktemplate.ui.export_format", "tracktemplate.ui.xo001_export"}
                     <= result["module_origins"].keys(),
                     "Selected Export did not use the installed modular route")
        finally:
            _require(app.listDocuments().get(name) is source, "Owned fixture document changed")
            app.closeDocument(name)
            result["remaining_documents"] = sorted(app.listDocuments())
        _document_names(app)
        _require(not gui.Selection.getSelectionEx("*", 0), "Selection remained after fixture closure")
        _require(_file_identity(fixture) == input_identity, "The copied XO-001 file changed during closure")
        _verify_addon(addon, scope["source_commit"], scope["installed_manifest_sha256"])
        stage("complete")

    def execute():
        code = 1
        try:
            window = gui.getMainWindow()
            splash = any(isinstance(widget, QtWidgets.QSplashScreen) and widget.isVisible()
                         for widget in QtWidgets.QApplication.topLevelWidgets())
            ready = window is not None and window.isVisible() and not splash
            if not ready and monotonic() < deadline:
                QtCore.QTimer.singleShot(100, execute)
                return
            _require(ready, "FreeCAD window did not become ready")
            exercise(window)
            result.update(status="PASS", sentinel=SENTINEL)
            code = 0
        except Exception:
            result["diagnostic"] = traceback.format_exc()
        try:
            with (run / "result.json").open("x", encoding="utf-8") as stream:
                json.dump(result, stream, indent=2, sort_keys=True, allow_nan=False)
                stream.write("\n")
            if code == 0:
                os.write(1, (SENTINEL + "\n").encode())
        except Exception:
            code = 1
            traceback.print_exc()
        finally:
            QtCore.QCoreApplication.exit(code)

    QtCore.QTimer.singleShot(750, execute)
