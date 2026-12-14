"""Verify the OCI candidate and start the selected XO-001 check."""

from functools import partial
from hashlib import sha256
from importlib import import_module
import json
import os
from pathlib import Path
from runpy import run_path
import sys
from time import monotonic
from types import SimpleNamespace


native = SimpleNamespace(**run_path(str(Path(__file__).with_name(
    "hosted_oci390_probe.py",
))))
STAGE = Path("/evidence")
MANIFEST = "stage-manifest.json"
STAGE_SHA256 = "7bcf8a23dac01259c9fd83d54b3eb89f83b5ab2585b0af9cf6371063d25ebcc7"
DRIVER = "validate_xo001_svg_workbench.py"
RECEIPT = "oci-readiness.json"
READY = "TRACKTEMPLATE_OCI390_XO001_HOST_READY"
PROFILE_ID = "phase11-xo001-svg-oci-comparison-test-only"
ADDON_PATH = Path("profile/user-data/Mod/tracktemplate_dev")
SVG_PATH = native.BUNDLE / "usr/Mod/Draft/importSVG.py"
PART_PATH = native.BUNDLE / "usr/lib/Part.so"
SVG_SHA256 = "7124f8b47f664a07a9ab37dd40832ac34d2fc4f3cbdbef6f0ea35a08de9e99b6"
STAGE_CHECKS = {
    **native.STAGE_CHECKS,
    "inputs": {"manifest", "staged-files", "claim"},
    "runtime": native.STAGE_CHECKS["runtime"] | {"addon-origin", "release-match"},
    "renderer": native.STAGE_CHECKS["renderer"] | {"renderer-match"},
    "driver": {"host-sources", "entry"},
}


def _require(passed, message):
    if not passed:
        raise ValueError(message)


def _read(path, limit):
    _require(path.is_file() and path.resolve(strict=True) == path,
             "Expected a direct staged file")
    with path.open("rb") as source:
        payload = source.read(limit + 1)
    _require(len(payload) <= limit, "Staged file exceeds its bound")
    return payload


def read_scope(stage):
    """Read the exact reviewed binding used by the hosted comparison."""
    payload = _read(stage / MANIFEST, 16 * 1024)
    _require(sha256(payload).hexdigest() == STAGE_SHA256,
             "Comparison binding differs")
    scope = json.loads(payload)
    _require(scope["profile_id"] == PROFILE_ID and scope["svg_writer_sha256"] == SVG_SHA256,
             "Comparison scope differs")
    native._runtime_shape(scope["runtime"])
    native._renderer_shape(scope["renderer"])
    return scope


def _bind_inputs(stage, receipt):
    scope = read_scope(stage)
    receipt["runtime_check"] = "staged-files"
    for name, expected in scope["inputs"].items():
        content = _read(stage / name, expected["bytes"])
        _require(len(content) == expected["bytes"]
                 and sha256(content).hexdigest() == expected["sha256"],
                 "Staged input identity differs")
    receipt["runtime_check"] = "claim"
    with (stage / "native-entry-claim.json").open("x", encoding="utf-8") as claim:
        json.dump({"attempt": 1, "stage_manifest_sha256": STAGE_SHA256}, claim)
        claim.write("\n")
    return scope


def validate_receipt(receipt, scope=None):
    """Check the bounded preparation receipt before accepting driver proof."""
    _require(type(receipt) is dict and receipt.keys() == {
        "schema_version", "status", "stage", "runtime_check", "error_class",
        "profile_isolated", "runtime", "renderer", "documents_remaining",
    } and type(receipt["schema_version"]) is int and receipt["schema_version"] == 1,
             "Comparison readiness fields differ")
    runtime, renderer = receipt["runtime"], receipt["renderer"]
    if runtime is not None:
        native._runtime_shape(runtime)
    if renderer is not None:
        native._renderer_shape(renderer)
    count = receipt["documents_remaining"]
    _require(type(receipt["profile_isolated"]) is bool
             and (count is None or (type(count) is int and 0 <= count <= 8)),
             "Comparison profile or document proof differs")
    stage, check = receipt["stage"], receipt["runtime_check"]
    if receipt["status"] == "PASS":
        _require(scope is not None and stage == "complete" and check is None
                 and receipt["error_class"] is None and receipt["profile_isolated"]
                 and count == 0 and runtime == scope["runtime"]
                 and renderer == scope["renderer"], "Comparison readiness proof differs")
    else:
        _require(receipt["status"] == "FAIL" and type(stage) is str and stage in STAGE_CHECKS
                 and type(check) is str and check in STAGE_CHECKS[stage]
                 and type(receipt["error_class"]) is str
                 and receipt["error_class"] in native.ERROR_NAMES,
                 "Invalid comparison readiness failure")
    return receipt


def _file_identity(path, digest):
    _require(path.is_file() and path.resolve(strict=True) == path
             and native._identity(path) == digest, "Stock host file identity differs")


def _module_identity(module, path, digest):
    _require(Path(module.__file__).resolve(strict=True) == path,
             "Stock host module origin differs")
    _file_identity(path, digest)


def _host_sources(svg, writer_sha256, *, part_sha256):
    _require(writer_sha256 == SVG_SHA256 and callable(svg.export),
             "Expected the pinned stock SVG exporter")
    _module_identity(svg, SVG_PATH, SVG_SHA256)
    _module_identity(import_module("Part"), PART_PATH, part_sha256)
    return {str(SVG_PATH): SVG_SHA256, str(PART_PATH): part_sha256}


def _load_driver(stage, scope, host_sources, *, menu_only=False):
    control = run_path(str(Path(__file__).with_name(
        "hosted_oci390_xo001_menu.py",
    )))
    if menu_only:
        control["start"](stage, scope)
        return
    from PySide6 import QtWidgets

    sys.path.insert(0, str(stage))
    entry = run_path(str(stage / DRIVER))["start"]
    driver = entry.__globals__
    driver["host_sources"] = host_sources
    driver["_wait_for_menu_action"] = partial(
        control["wait_for_action"], driver["_wait_for_menu_action"],
        record={}, require=driver["_require"],
        menu_in_action=QtWidgets.QMenu.menuInAction,
    )
    entry(stage, scope)


def _write_receipt(stage, receipt, scope):
    payload = json.dumps(validate_receipt(receipt, scope), sort_keys=True,
                         allow_nan=False) + "\n"
    _require(len(payload.encode()) <= native.RECEIPT_LIMIT, "Readiness receipt too large")
    with (stage / RECEIPT).open("x", encoding="utf-8") as output:
        output.write(payload)


def start(stage=STAGE, *, menu_only=False):
    """Queue one checked OCI preflight and the selected XO-001 check."""
    stage = Path(stage)
    _require(stage.is_absolute() and stage.is_dir()
             and stage.resolve(strict=True) == stage, "Expected a direct run directory")
    sys.dont_write_bytecode = True
    receipt = {
        "schema_version": 1, "status": "FAIL", "stage": "window",
        "runtime_check": "qt-core", "error_class": None, "profile_isolated": False,
        "runtime": None, "renderer": None, "documents_remaining": None,
    }
    try:
        from PySide6 import QtCore
    except ImportError as error:
        native._record_error(receipt, error)
        _write_receipt(stage, receipt, None)
        raise RuntimeError("Qt start failed") from None

    deadline = monotonic() + 25

    def execute():
        scope, app = None, None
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
            receipt.update(stage="inputs", runtime_check="manifest")
            scope = _bind_inputs(stage, receipt)
            receipt.update(stage="profile", runtime_check="directories")
            native._profile(app, QtCore, stage / "profile", receipt)
            receipt.update(stage="runtime", runtime_check="addon-origin")
            # Load bootstrap only from the same copied Addon that the driver checks.
            addon = stage / ADDON_PATH
            sys.path.insert(0, str(addon))
            bootstrap = import_module("tracktemplate.bootstrap")
            _require(Path(bootstrap.__file__).resolve(strict=True)
                     == addon / "tracktemplate/bootstrap.py", "Copied Addon origin differs")
            receipt["runtime_check"] = "origins"
            native._runtime(app, QtCore, receipt)
            receipt["runtime_check"] = "release-match"
            _require(receipt["runtime"] == scope["runtime"], "Readiness runtime differs")
            receipt.update(stage="renderer", runtime_check="empty-on-entry")
            native._renderer(app, gui, QtCore, QtGui, QtTest, QtWidgets, receipt)
            receipt["runtime_check"] = "renderer-match"
            _require(receipt["renderer"] == scope["renderer"], "Readiness renderer differs")
            receipt["documents_remaining"] = len(app.listDocuments())
            _require(receipt["documents_remaining"] == 0, "Preflight document remained open")

            receipt.update(stage="driver", runtime_check="host-sources")
            host_sources = partial(_host_sources, part_sha256=scope["runtime"]["part_sha256"])
            # Leave the SVG module import to the unchanged driver.
            _file_identity(SVG_PATH, scope["svg_writer_sha256"])
            receipt["runtime_check"] = "entry"
            _load_driver(stage, scope, host_sources, menu_only=menu_only)
            receipt.update(status="PASS", stage="complete", runtime_check=None)
        except Exception as error:
            native._record_error(receipt, error)
            if app is not None:
                try:
                    count = len(app.listDocuments())
                    receipt["documents_remaining"] = count if 0 <= count <= 8 else None
                except Exception:
                    receipt["documents_remaining"] = None

        try:
            _write_receipt(stage, receipt, scope)
            if receipt["status"] == "PASS":
                os.write(1, (READY + "\n").encode("ascii"))
                return
        except (OSError, ValueError):
            pass
        QtCore.QCoreApplication.exit(1)

    QtCore.QTimer.singleShot(0, execute)
