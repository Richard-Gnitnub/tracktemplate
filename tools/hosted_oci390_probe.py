"""Read the pinned OCI release and its empty FreeCAD GUI viewport."""

from hashlib import file_digest, sha256
import json
import os
from pathlib import Path
import re
from runpy import run_path
import sys
from time import monotonic


ROOT = Path(__file__).resolve().parents[1]
BUNDLE = Path("/opt/freecad")
SENTINEL = "TRACKTEMPLATE_OCI390_READINESS_PASSED"
RECEIPT_LIMIT = 8192
INVENTORY_LIMIT = 512 * 1024
PROFILE_ENV = {
    "HOME": "user-home",
    "FREECAD_USER_HOME": "user-home",
    "FREECAD_USER_DATA": "user-data",
    "FREECAD_USER_TEMP": "temp",
    "TMPDIR": "temp",
    "XDG_CONFIG_HOME": "xdg-config",
    "XDG_DATA_HOME": "xdg-data",
    "XDG_CACHE_HOME": "xdg-cache",
    "XDG_RUNTIME_DIR": "xdg-runtime",
    "PYTHONPYCACHEPREFIX": "python-cache",
}
EXPECTED_RUNTIME = {
    "system": "Linux",
    "machine": "x86_64",
    "python_implementation": "CPython",
    "python": "3.11.14",
    "freecad": "1.1.4",
    "freecad_commit": "4fd3bf320d9566a27e60069fc8387448aaa3a094",
    "opencascade": "7.8.1",
    "qt_binding": "PySide6",
    "qt": "6.8.3",
    "pyside": "6.8.3",
    "coin": "SIM Coin 4.0.3",
    "pivy": "0.6.9",
}
FREECAD_REVISIONS = {"20260928 (Git shallow)", "45039 (Git)"}
INVENTORIES = {
    "bundle": BUNDLE / "packages.txt",
    "os": Path("/opt/oci390/os-packages.txt"),
    "archive": Path("/opt/oci390/archive-sha256.txt"),
}
STAGE_CHECKS = {
    "window": {"qt-core", "visible-window"},
    "profile": {"directories", "python-flags", "freecad-directories", "qt-paths"},
    "runtime": {"origins", "package-inventory", "versions"},
    "renderer": {"empty-on-entry", "viewport-context", "renderer-identity", "empty-on-exit"},
}
ERROR_CLASSES = (
    AssertionError, AttributeError, ImportError, KeyError, OSError,
    RuntimeError, TypeError, ValueError,
)
ERROR_NAMES = {kind.__name__ for kind in ERROR_CLASSES} | {"OtherError"}
SHA256 = r"[a-f0-9]{64}"
VERSION = r"[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}"
RUNTIME_DIGESTS = {"freecad_executable_sha256", "part_sha256"}


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _matches(pattern, value):
    return type(value) is str and re.fullmatch(pattern, value) is not None


def _runtime_shape(runtime):
    keys = EXPECTED_RUNTIME.keys() | RUNTIME_DIGESTS | {"freecad_revision", "inventories"}
    _require(type(runtime) is dict and runtime.keys() == keys, "Runtime fields differ")
    for name in ("python", "freecad", "opencascade", "qt", "pyside", "pivy"):
        _require(_matches(VERSION, runtime[name]), "Unsafe runtime version")
    for name in ("system", "machine", "python_implementation", "qt_binding"):
        _require(_matches(r"[A-Za-z0-9_]{1,24}", runtime[name]), "Unsafe runtime identity")
    _require(_matches(r"SIM Coin " + VERSION, runtime["coin"])
             and _matches(r"[a-f0-9]{40}", runtime["freecad_commit"])
             and _matches(r"[0-9]{1,8}(?: \+[0-9]{1,8})? \(Git(?: shallow)?\)",
                          runtime["freecad_revision"]), "Unsafe FreeCAD metadata")
    _require(all(_matches(SHA256, runtime[name]) for name in RUNTIME_DIGESTS),
             "Runtime digests differ")
    inventories = runtime["inventories"]
    _require(type(inventories) is dict and inventories.keys() == INVENTORIES.keys(),
             "Missing inventory identities")
    for item in inventories.values():
        _require(type(item) is dict and item.keys() == {"sha256", "bytes", "nonempty_lines"}
                 and _matches(SHA256, item["sha256"])
                 and type(item["bytes"]) is int and 0 < item["bytes"] <= INVENTORY_LIMIT
                 and type(item["nonempty_lines"]) is int
                 and 0 < item["nonempty_lines"] <= item["bytes"], "Inventory identity differs")


def _runtime_matches(runtime):
    return (all(runtime[name] == version for name, version in EXPECTED_RUNTIME.items())
            and runtime["freecad_revision"] in FREECAD_REVISIONS)


def _renderer_shape(renderer):
    _require(type(renderer) is dict and renderer.keys() == {
        "gui_up", "widget_valid", "platform", "vendor", "renderer", "version",
    }, "Renderer fields differ")
    _require(renderer["gui_up"] is True and renderer["widget_valid"] is True
             and renderer["platform"] == "xcb"
             and renderer["vendor"] in ("Mesa", "Mesa/X.org", "Mesa Project"),
             "Renderer identity differs")
    _require(_matches(r"llvmpipe \(LLVM [0-9]{1,2}\.[0-9]{1,2}\.[0-9]{1,2}, 256 bits\)",
                      renderer["renderer"]), "Renderer description differs")
    _require(_matches(
        r"[0-9]\.[0-9] \((?:Core|Compatibility) Profile\) Mesa "
        r"[0-9]{1,2}\.[0-9]{1,2}\.[0-9]{1,2}"
        r"(?:-0ubuntu0\.24\.04\.[0-9]{1,3}| \(git-[0-9a-f]{10}\))?",
        renderer["version"],
    ), "Renderer version differs")


def validate_receipt(receipt):
    """Check the complete public receipt, including safe partial failures."""
    _require(type(receipt) is dict and receipt.keys() == {
        "schema_version", "status", "stage", "runtime_check", "error_class",
        "profile_isolated", "runtime", "renderer", "documents_remaining",
    } and type(receipt["schema_version"]) is int and receipt["schema_version"] == 1,
             "Receipt fields differ")
    runtime, renderer = receipt["runtime"], receipt["renderer"]
    if runtime is not None:
        _runtime_shape(runtime)
    if renderer is not None:
        _renderer_shape(renderer)
    count = receipt["documents_remaining"]
    _require(type(receipt["profile_isolated"]) is bool
             and (count is None or (type(count) is int and 0 <= count <= 8)),
             "Receipt profile or document proof differs")
    stage, check = receipt["stage"], receipt["runtime_check"]
    if receipt["status"] == "PASS":
        _require(stage == "complete" and check is None and receipt["error_class"] is None
                 and receipt["profile_isolated"] and count == 0
                 and runtime is not None and _runtime_matches(runtime)
                 and renderer is not None, "Readiness pass proof differs")
    else:
        _require(receipt["status"] == "FAIL" and type(stage) is str and stage in STAGE_CHECKS
                 and type(check) is str and check in STAGE_CHECKS[stage]
                 and type(receipt["error_class"]) is str
                 and receipt["error_class"] in ERROR_NAMES, "Failure classification differs")
    return receipt


def _profile(app, qtcore, profile, receipt):
    _require(profile.is_dir() and profile.resolve(strict=True) == profile,
             "Profile path differs")
    for name, directory in PROFILE_ENV.items():
        path = profile / directory
        _require(path.is_dir() and path.resolve(strict=True) == path
                 and os.environ.get(name) == str(path), "Isolated profile differs")
    receipt["runtime_check"] = "python-flags"
    _require(sys.flags.optimize == 0 and sys.dont_write_bytecode, "Python flags differ")
    receipt["runtime_check"] = "freecad-directories"
    _require(Path(app.getUserAppDataDir()) == profile / "user-data"
             and Path(app.ConfigGet("AppTempPath")) == profile / "temp"
             and Path(app.ConfigGet("UserParameter")) == profile / "user.cfg"
             and Path(app.ConfigGet("SystemParameter")) == profile / "system.cfg",
             "FreeCAD profile paths differ")
    receipt["runtime_check"] = "qt-paths"
    standard = qtcore.QStandardPaths
    for location, directory in (
        (standard.GenericConfigLocation, "xdg-config"),
        (standard.GenericDataLocation, "xdg-data"),
        (standard.GenericCacheLocation, "xdg-cache"),
        (standard.RuntimeLocation, "xdg-runtime"),
    ):
        _require(Path(standard.writableLocation(location)) == profile / directory,
                 "Qt profile paths differ")
    receipt["profile_isolated"] = True


def _identity(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def _inventory(name, path):
    with path.open("rb") as source:
        content = source.read(INVENTORY_LIMIT + 1)
    _require(0 < len(content) <= INVENTORY_LIMIT, "Package inventory size differs")
    if name == "bundle":
        _require(b"LIST OF PACKAGES:" in content, "Missing bundle inventory marker")
    return {
        "sha256": sha256(content).hexdigest(),
        "bytes": len(content),
        "nonempty_lines": sum(bool(line.strip()) for line in content.splitlines()),
    }


def _runtime(app, qtcore, receipt):
    import Part
    import pivy
    from pivy import coin

    sys.path.insert(0, str(ROOT))
    from tracktemplate.bootstrap import runtime_record

    executable = Path("/proc/self/exe").resolve(strict=True)
    part = Path(Part.__file__).resolve(strict=True)
    _require(executable == BUNDLE / "usr/bin/freecad" and all(
        Path(module.__file__).resolve(strict=True).is_relative_to(BUNDLE / "usr")
        for module in (Part, pivy, coin, qtcore)
    ), "Loaded FreeCAD bundle paths differ")

    receipt["runtime_check"] = "package-inventory"
    inventories = {name: _inventory(name, path) for name, path in INVENTORIES.items()}
    receipt["runtime_check"] = "versions"
    record = runtime_record()
    freecad = record["freecad"]
    runtime = {
        "system": record["platform"]["system"],
        "machine": record["platform"]["machine"],
        "python_implementation": record["python"]["implementation"],
        "python": record["python"]["version"],
        "freecad": ".".join(str(item) for item in freecad["version_info"]),
        "freecad_revision": app.ConfigGet("BuildRevision"),
        "freecad_commit": app.ConfigGet("BuildRevisionHash"),
        "opencascade": freecad["opencascade_version"],
        "qt_binding": freecad["qt_binding"],
        "qt": freecad["qt_version"],
        "pyside": freecad["pyside_version"],
        "coin": freecad["coin_version"],
        "pivy": pivy.__version__,
        "freecad_executable_sha256": _identity(executable),
        "part_sha256": _identity(part),
        "inventories": inventories,
    }
    _runtime_shape(runtime)
    receipt["runtime"] = runtime
    _require(_runtime_matches(runtime), "Loaded release identity differs")


def _renderer(app, gui, qtcore, qtgui, qttest, qtwidgets, receipt):
    _require(not app.listDocuments() and app.ActiveDocument is None,
             "Document registry must be empty")
    receipt["runtime_check"] = "viewport-context"
    inspect_gl = run_path(str(ROOT / "tests/hosted_l1_gui_suite.py"))["_gl_record"]
    document = app.newDocument("OCI390RendererReadiness")
    name = document.Name
    try:
        gui.updateGui()
        qtcore.QCoreApplication.processEvents()
        qttest.QTest.qWait(50)
        qtcore.QCoreApplication.processEvents()
        _require(not document.Objects, "Renderer probe must stay empty")
        renderer = inspect_gl(app, gui, qtgui, qtwidgets)
        receipt["runtime_check"] = "renderer-identity"
        _renderer_shape(renderer)
        receipt["renderer"] = renderer
    finally:
        try:
            _require(app.listDocuments().get(name) is document, "Owned renderer document changed")
            app.closeDocument(name)
        except Exception:
            receipt["runtime_check"] = "empty-on-exit"
            raise
    receipt["runtime_check"] = "empty-on-exit"
    _require(not app.listDocuments() and app.ActiveDocument is None,
             "Renderer document did not close")


def _write_receipt(output, receipt):
    payload = json.dumps(validate_receipt(receipt), sort_keys=True, allow_nan=False) + "\n"
    _require(len(payload.encode()) <= RECEIPT_LIMIT, "Receipt size differs")
    with output.open("x", encoding="utf-8") as stream:
        stream.write(payload)


def _record_error(receipt, error):
    receipt["error_class"] = next(
        (kind.__name__ for kind in ERROR_CLASSES if isinstance(error, kind)), "OtherError",
    )


def start(profile, output):
    """Queue one real GUI readiness probe from the generated macro."""
    # FreeCAD initializes embedded Python with environment processing disabled.
    sys.dont_write_bytecode = True
    receipt = {
        "schema_version": 1, "status": "FAIL", "stage": "window",
        "runtime_check": "qt-core", "error_class": None, "profile_isolated": False,
        "runtime": None, "renderer": None, "documents_remaining": None,
    }
    try:
        from PySide6 import QtCore
    except ImportError as error:
        _record_error(receipt, error)
        _write_receipt(output, receipt)
        raise RuntimeError("Qt start failed") from None

    deadline = monotonic() + 25

    def execute():
        app = None
        try:
            receipt["runtime_check"] = "visible-window"
            import FreeCAD as app
            import FreeCADGui as gui
            from PySide6 import QtGui, QtTest, QtWidgets

            window = gui.getMainWindow()
            splash = any(isinstance(widget, QtWidgets.QSplashScreen) and widget.isVisible()
                         for widget in QtWidgets.QApplication.topLevelWidgets())
            ready = app.GuiUp and window is not None and window.isVisible() and not splash
            if not ready and monotonic() < deadline:
                QtCore.QTimer.singleShot(100, execute)
                return
            _require(ready, "FreeCAD GUI did not become ready")
            receipt.update(stage="profile", runtime_check="directories")
            _profile(app, QtCore, profile, receipt)
            receipt.update(stage="runtime", runtime_check="origins")
            _runtime(app, QtCore, receipt)
            receipt.update(stage="renderer", runtime_check="empty-on-entry")
            _renderer(app, gui, QtCore, QtGui, QtTest, QtWidgets, receipt)
        except Exception as error:
            _record_error(receipt, error)
        try:
            if app is not None:
                receipt["documents_remaining"] = len(app.listDocuments())
        except Exception as error:
            receipt.update(stage="renderer", runtime_check="empty-on-exit")
            _record_error(receipt, error)

        try:
            if receipt["error_class"] is None:
                _require(receipt["documents_remaining"] == 0, "Document cleanup unproved")
                receipt.update(status="PASS", stage="complete", runtime_check=None)
            _write_receipt(output, receipt)
            passed = receipt["status"] == "PASS"
            if passed:
                os.write(1, (SENTINEL + "\n").encode("ascii"))
            QtCore.QCoreApplication.exit(0 if passed else 1)
        except (OSError, ValueError):
            QtCore.QCoreApplication.exit(1)

    QtCore.QTimer.singleShot(0, execute)
