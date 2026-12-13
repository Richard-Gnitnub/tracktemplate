"""Verify hosted GUI readiness and enter the pinned installed-Addon driver."""

from configparser import ConfigParser
from hashlib import sha256
import json
import os
from pathlib import Path
from runpy import run_path
import sys
from time import monotonic
from types import SimpleNamespace


STAGE_SHA256 = "ac307e5b46ada821e9b168827449a59938146a9f70b8a1871ffc203680e1d1d9"
RUNTIME = {
    "app_commit": "b7e0947f142c4e263d2cf950a7decb5a96f7243b0bf5adc9fda60d8e8d1eb811",
    "platform_commit": "2c059c881e5059ea801dc963cc970b83d775de03b98e9f570b31790e1f92ab5d",
}
HOST_MODULES = {
    Path("/app/freecad/Mod/Draft/importSVG.py"):
        "7124f8b47f664a07a9ab37dd40832ac34d2fc4f3cbdbef6f0ea35a08de9e99b6",
    Path("/app/freecad/lib/Part.so"):
        "a5781e0febf5fcd4d5cd3db92cca31acc1052beecef1bf9e74bb8dbe109df9fd",
}
PROFILE_ENV = {
    "FREECAD_USER_HOME": "user-home",
    "FREECAD_USER_DATA": "user-data",
    "FREECAD_USER_TEMP": "temp",
    "XDG_CONFIG_HOME": "xdg-config",
    "XDG_DATA_HOME": "xdg-data",
    "XDG_CACHE_HOME": "xdg-cache",
    "PYTHONPYCACHEPREFIX": "python-cache",
}
RUNTIME_CHECKS = {f"env-{key}" for key in PROFILE_ENV} | {
    "python-flags", "profile-directory", "freecad-data-directory",
    "flatpak-identity", "flatpak-commits", "svg-writer-file", "part-file",
}
ERROR_CLASSES = (
    AssertionError, ImportError, KeyError, OSError, RuntimeError, TypeError,
    ValueError,
)
READY = "TRACKTEMPLATE_XO001_HOST_READY"
MODAL_MARKER = "TRACKTEMPLATE_XO001_ACTIVE_MODAL="
MODAL_STATES = {
    "none", "popup", "export-format", "export-confirmation", "export-result",
    "export-message", "folder-picker",
    "other-message", "other-dialog", "other-modal", "unavailable",
}


def _require(passed, message):
    if not passed:
        raise RuntimeError(message)


def _read(path, maximum_bytes):
    _require(path.is_file() and path.resolve(strict=True) == path,
             "Expected a direct input file")
    with path.open("rb") as source:
        payload = source.read(maximum_bytes + 1)
    _require(len(payload) <= maximum_bytes, "Unexpected input size")
    return payload


def _stage_scope(stage):
    payload = _read(stage / "stage-manifest.json", 16 * 1024)
    _require(sha256(payload).hexdigest() == STAGE_SHA256,
             "Stage manifest identity differs")
    scope = json.loads(payload)
    for name, expected in scope["inputs"].items():
        content = _read(stage / name, expected["bytes"])
        _require(len(content) == expected["bytes"]
                 and sha256(content).hexdigest() == expected["sha256"],
                 "Staged input identity differs")
    with (stage / "native-entry-claim.json").open("x", encoding="utf-8") as claim:
        json.dump({"attempt": 1, "stage_manifest_sha256": STAGE_SHA256}, claim)
        claim.write("\n")
    return scope


def _runtime(stage, app, receipt):
    receipt["runtime_check"] = "python-flags"
    _require(sys.flags.optimize == 0 and sys.dont_write_bytecode,
             "Python test flags differ")
    profile = stage / "profile"
    receipt["runtime_check"] = "profile-directory"
    _require(profile.is_dir() and profile.resolve(strict=True) == profile,
             "Expected an isolated profile directory")
    for key, name in PROFILE_ENV.items():
        receipt["runtime_check"] = f"env-{key}"
        _require(os.environ.get(key) == str(profile / name),
                 "Isolated process environment differs")
    receipt["runtime_check"] = "freecad-data-directory"
    _require(Path(app.getUserAppDataDir()).resolve(strict=True) == profile / "user-data",
             "FreeCAD data directory differs")
    metadata = ConfigParser(interpolation=None)
    receipt["runtime_check"] = "flatpak-identity"
    _require(metadata.read("/.flatpak-info") == ["/.flatpak-info"]
             and metadata["Application"]["name"] == "org.freecad.FreeCAD"
             and metadata["Application"]["runtime"].removeprefix("runtime/")
             == "org.kde.Platform/x86_64/6.11", "Flatpak identity differs")
    observed = {
        "app_commit": metadata["Instance"]["app-commit"],
        "platform_commit": metadata["Instance"]["runtime-commit"],
    }
    receipt["runtime_check"] = "flatpak-commits"
    _require(observed == RUNTIME, "Flatpak deployment differs")
    for path, expected in HOST_MODULES.items():
        receipt["runtime_check"] = "svg-writer-file" if path.suffix == ".py" else "part-file"
        _require(sha256(_read(path, 32 * 1024**2)).hexdigest() == expected,
                 "FreeCAD host module identity differs")
    del receipt["runtime_check"]
    return observed


def _renderer(app, gui, qt):
    _require(not app.listDocuments() and app.ActiveDocument is None,
             "Document registry must be empty for renderer proof")
    helper = Path(__file__).with_name("hosted_l1_gui_suite.py")
    inspect_gl = run_path(str(helper))["_gl_record"]
    document = app.newDocument("XO001HostedRendererPreflight")
    name = document.Name
    try:
        gui.updateGui()
        qt.QtCore.QCoreApplication.processEvents()
        qt.QtTest.QTest.qWait(50)
        qt.QtCore.QCoreApplication.processEvents()
        _require(not document.Objects, "Renderer probe must stay empty")
        evidence = inspect_gl(app, gui, qt.QtGui, qt.QtWidgets)
        _require(all(len(evidence[key]) <= 256 and evidence[key].isascii()
                     and evidence[key].isprintable()
                     for key in ("vendor", "renderer", "version")),
                 "Unexpected renderer evidence")
    finally:
        _require(app.listDocuments().get(name) is document,
                 "Owned renderer document changed")
        app.closeDocument(name)
    _require(not app.listDocuments() and app.ActiveDocument is None,
             "Renderer document did not close")
    return evidence


def _modal_state(qt):
    dialog = qt.QtWidgets.QApplication.activeModalWidget()
    if dialog is None:
        return "popup" if qt.QtWidgets.QApplication.activePopupWidget() else "none"
    if isinstance(dialog, qt.QtWidgets.QFileDialog):
        return "folder-picker"
    export = dialog.windowTitle() == "Selected Export XO-001"
    if isinstance(dialog, qt.QtWidgets.QMessageBox):
        if not export:
            return "other-message"
        return {
            "Export the selected XO-001 files?": "export-confirmation",
            "Export complete. Files: 2": "export-result",
        }.get(dialog.text(), "export-message")
    if isinstance(dialog, qt.QtWidgets.QDialog):
        return "export-format" if export else "other-dialog"
    return "other-modal"


def _observe_modals(qt):
    """Retain changes in dialog class without recording its text or values."""
    previous = None

    def sample():
        nonlocal previous
        try:
            state = _modal_state(qt)
        except RuntimeError:
            state = "unavailable"
        if state != previous:
            os.write(1, (MODAL_MARKER + state + "\n").encode("ascii"))
            previous = state
        qt.QtCore.QTimer.singleShot(1000, sample)

    qt.QtCore.QTimer.singleShot(0, sample)


def start(stage: Path):
    """Queue one renderer probe and the existing XO-001 SVG check."""
    stage = Path(stage)
    _require(stage.is_absolute() and stage.is_dir()
             and stage.resolve(strict=True) == stage, "Expected an isolated stage")
    from PySide6 import QtCore

    sys.dont_write_bytecode = True
    deadline = monotonic() + 25

    def execute():
        receipt = {
            "schema_version": 1, "status": "FAIL", "stage": "window",
            "error_class": None, "runtime": None, "renderer": None,
            "documents_remaining": None,
        }
        app = None
        try:
            import FreeCAD as app
            import FreeCADGui as gui
            from PySide6 import QtGui, QtTest, QtWidgets

            window = gui.getMainWindow()
            widgets = QtWidgets.QApplication.topLevelWidgets()
            splash = any(isinstance(widget, QtWidgets.QSplashScreen)
                         and widget.isVisible() for widget in widgets)
            ready = (app.GuiUp and window is not None and window.isVisible()
                     and not splash)
            if not ready and monotonic() < deadline:
                QtCore.QTimer.singleShot(100, execute)
                return
            _require(ready, "FreeCAD GUI did not become ready")
            receipt["stage"] = "inputs"
            scope = _stage_scope(stage)
            receipt["stage"] = "runtime"
            receipt["runtime"] = _runtime(stage, app, receipt)
            receipt["stage"] = "renderer"
            qt = SimpleNamespace(QtCore=QtCore, QtGui=QtGui, QtTest=QtTest,
                                 QtWidgets=QtWidgets)
            receipt["renderer"] = _renderer(app, gui, qt)
            receipt["stage"] = "driver"
            sys.path.insert(0, str(stage))
            driver = stage / "validate_xo001_svg_workbench.py"
            _observe_modals(qt)
            run_path(str(driver))["start"](stage, scope)
            receipt.update(status="PASS", stage="complete")
        except Exception as error:
            receipt["error_class"] = next(
                (kind.__name__ for kind in ERROR_CLASSES if isinstance(error, kind)),
                "OtherError",
            )
        finally:
            if app is not None:
                receipt["documents_remaining"] = len(app.listDocuments())

        try:
            with (stage / "host-readiness.json").open("x", encoding="utf-8") as output:
                json.dump(receipt, output, sort_keys=True, allow_nan=False)
                output.write("\n")
            if receipt["status"] == "PASS":
                os.write(1, (READY + "\n").encode())
            else:
                QtCore.QCoreApplication.exit(1)
        except OSError:
            QtCore.QCoreApplication.exit(1)

    QtCore.QTimer.singleShot(0, execute)
