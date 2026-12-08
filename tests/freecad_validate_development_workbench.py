"""Prove one source-bound Addon activation through the real selector."""

from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sys
from time import monotonic
import traceback


WORKBENCH_NAME = "TrackTemplateDevelopmentWorkbench"
WORKBENCH_LABEL = "TrackTemplate (Development)"
ENTRY_MODULE = "freecad.tracktemplate_dev.init_gui"
ENTRY_PATH = "freecad/tracktemplate_dev/init_gui.py"
PROFILE_ID = "linux-x86_64-flatpak-freecad-1.1.4-py3.13.15-qt6.11.2-coin4.0.10"
MANIFEST_NAME = "development-addon-manifest.json"
SENTINEL = "TRACKTEMPLATE_DEVELOPMENT_WORKBENCH_PASSED"
LEGACY_MODULES = {
    "tracktemplate.compatibility.b15_workflow_host",
    "tracktemplate.compatibility.transition_workflow",
}
LEGACY_FILENAMES = {
    "AdvancedTurnout.FCMacro",
    "TrackTemplate.FCMacro",
    "model_railway_curve_template_multitrack_v10_2a8a7b15_"
    "chair_performance_and_representation.FCMacro",
}


def _require(condition, diagnostic):
    if not condition:
        raise RuntimeError(diagnostic)


def _verify_addon(root, source_commit, manifest_sha256):
    _require(root.is_absolute() and root.resolve(strict=True) == root,
             "Addon directory is not canonical")
    manifest_path = root / MANIFEST_NAME
    _require(manifest_path.is_file() and not manifest_path.is_symlink(),
             "Installed Addon manifest is missing")
    payload = manifest_path.read_bytes()
    _require(sha256(payload).hexdigest() == manifest_sha256,
             "Installed Addon manifest differs from frozen input")
    manifest = json.loads(payload)
    _require(manifest.get("schema_version") == 1
             and re.fullmatch(r"[0-9a-f]{40}", source_commit)
             and manifest.get("source_commit") == source_commit,
             "Installed Addon source revision differs from frozen input")
    files = manifest["files"]
    _require(isinstance(files, dict) and {
        ENTRY_PATH, "tracktemplate/__init__.py", "tracktemplate/bootstrap.py",
        "reference/contracts/phase1-compatibility.json", "LICENSE",
    } <= files.keys(), "Installed Addon files are incomplete")
    actual = {}
    for path in root.rglob("*"):
        name = path.relative_to(root).as_posix()
        _require(not path.is_symlink(), f"Symlink in installed Addon: {name}")
        if path.is_dir():
            continue
        _require(path.is_file(), f"Unexpected installed entry: {name}")
        if name != MANIFEST_NAME:
            actual[name] = path
    _require(actual.keys() == files.keys(),
             "Installed Addon membership differs from the manifest")
    for name, path in actual.items():
        identity = files[name]
        _require(path.suffix.lower() not in {".fcmacro", ".fcstd"}
                 and path.stat().st_size == identity["bytes"]
                 and sha256(path.read_bytes()).hexdigest() == identity["sha256"],
                 f"Unexpected installed Addon content: {name}")
    return files


def _document_names(app):
    names = sorted(app.listDocuments())
    _require(not names and app.ActiveDocument is None,
             "The isolated FreeCAD document registry is not empty")
    return names


class _DocumentObserver:
    def __init__(self):
        self.events = []

    def slotCreatedDocument(self, document):
        self.events.append(("created", document.Name))

    def slotDeletedDocument(self, document):
        self.events.append(("deleted", document.Name))


def _module_evidence(addon_root, files):
    evidence = {}
    for name, module in tuple(sys.modules.items()):
        filename = getattr(module, "__file__", None)
        _require(name not in LEGACY_MODULES
                 and not name.startswith("_tracktemplate_b15_workflow_")
                 and (filename is None
                      or Path(filename).name not in LEGACY_FILENAMES),
                 f"Legacy launcher or module loaded: {name}")
        if not (name == "tracktemplate" or name.startswith("tracktemplate.")
                or name == ENTRY_MODULE):
            continue
        _require(filename is not None,
                 f"Loaded Addon module has no source origin: {name}")
        origin = Path(filename).resolve(strict=True)
        _require(origin.is_relative_to(addon_root),
                 f"Wrong origin for installed module: {name}")
        relative = origin.relative_to(addon_root).as_posix()
        _require(relative in files, f"Untracked module loaded: {name}")
        evidence[name] = relative
    for name, relative in {
        ENTRY_MODULE: ENTRY_PATH,
        "tracktemplate": "tracktemplate/__init__.py",
        "tracktemplate.bootstrap": "tracktemplate/bootstrap.py",
    }.items():
        _require(evidence.get(name) == relative,
                 f"The Workbench did not load its installed module: {name}")
    return evidence


def _click_selector(window, qt_core, qt_test, qt_widgets, result):
    # The default qualified FreeCAD selector is the C++ WorkbenchComboBox.
    choices = []
    for widget in window.findChildren(qt_widgets.QComboBox):
        if not (widget.isVisible() and widget.isEnabled()
                and widget.inherits("Gui::WorkbenchComboBox")):
            continue
        indexes = [index for index in range(widget.count())
                   if widget.itemText(index) == WORKBENCH_LABEL]
        if indexes:
            _require(len(indexes) == 1, "Duplicate Workbench selector entry")
            choices.append((widget, indexes[0]))
    _require(len(choices) == 1, "Expected one visible Workbench selector")

    selector, item = choices[0]
    signals = []
    selector.activated.connect(signals.append)
    result["selector"] = {
        "class": selector.metaObject().className(),
        "label": selector.itemText(item),
        "previous_label": selector.currentText(),
        "index": item,
        "activated": signals,
    }
    selector.showPopup()
    view = selector.view()
    index = selector.model().index(item, selector.modelColumn())
    _require(index.isValid(), "Workbench selector item is missing")
    view.scrollTo(index)
    qt_test.QTest.qWait(100)
    position = view.visualRect(index).center()
    _require(view.isVisible() and view.viewport().rect().contains(position)
             and view.indexAt(position) == index,
             "Workbench selector item is not visible")
    qt_test.QTest.mouseMove(view.viewport(), position)
    qt_test.QTest.mouseClick(
        view.viewport(), qt_core.Qt.MouseButton.LeftButton,
        qt_core.Qt.KeyboardModifier.NoModifier, position,
    )
    qt_test.QTest.qWait(100)
    _require(signals == [item] and selector.currentIndex() == item,
             "Expected one activation from the clicked Workbench selector")


def _validate_startup(app, gui, qt_core, qt_test, qt_widgets, addon_root,
                      source_commit, manifest_sha256, result):
    user_data = Path(os.environ["FREECAD_USER_DATA"]).resolve(strict=True)
    _require(Path(app.getUserAppDataDir()).resolve(strict=True) == user_data
             and addon_root.parent == user_data / "Mod",
             "The Addon is outside the isolated FreeCAD Mod directory")
    files = _verify_addon(addon_root, source_commit, manifest_sha256)
    result["installed_file_count"] = len(files)
    result["documents_before"] = _document_names(app)
    result["active_before"] = gui.activeWorkbench().name()
    _require(result["active_before"] != WORKBENCH_NAME,
             "Development Workbench activated before the selector check")
    workbench = gui.listWorkbenches().get(WORKBENCH_NAME)
    _require(workbench is not None and workbench.qualification is None,
             "Expected an installed and uninitialised Development Workbench")
    observer = _DocumentObserver()
    app.addDocumentObserver(observer)
    try:
        _click_selector(gui.getMainWindow(), qt_core, qt_test, qt_widgets, result)
        active = gui.activeWorkbench()
        result["active_after"] = active.name()
        _require(active is workbench and result["active_after"] == WORKBENCH_NAME,
                 "FreeCAD did not activate the Development Workbench")
        qualification = workbench.qualification
        _require(isinstance(qualification, dict),
                 "Workbench activation did not qualify the runtime")
        evaluation = qualification["compatibility_evaluation"]
        result["qualification"] = qualification
        _require(evaluation.get("status") == "qualified"
                 and evaluation.get("matched_profile_id") == PROFILE_ID,
                 "Workbench startup used the wrong runtime profile")
        result["module_origins"] = _module_evidence(addon_root, files)
        _verify_addon(addon_root, source_commit, manifest_sha256)
        result["documents_after"] = _document_names(app)
    finally:
        app.removeDocumentObserver(observer)
        result["document_events"] = observer.events
    _require(not observer.events,
             "Document lifecycle changed during Workbench activation")


def start(addon_root, source_commit, manifest_sha256, result_path):
    """Schedule the single selector proof, write its receipt, and quit."""
    import FreeCAD as app
    import FreeCADGui as gui
    from PySide6 import QtCore, QtTest, QtWidgets

    addon_root = Path(addon_root)
    result_path = Path(result_path)
    result = {
        "schema_version": 1,
        "source_commit": source_commit,
        "manifest_sha256": manifest_sha256,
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
            _validate_startup(
                app, gui, QtCore, QtTest, QtWidgets, addon_root, source_commit,
                manifest_sha256, result,
            )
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
