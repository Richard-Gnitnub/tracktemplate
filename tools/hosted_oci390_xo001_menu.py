"""Inspect the staged XO-001 Selected Export menu without invoking it."""

from functools import partial
import json
import os
from pathlib import Path
import re
from runpy import run_path
import sys
from time import monotonic
from unittest.mock import patch


REPORT = "menu-result.json"
REPORT_LIMIT = 2048
SENTINEL = "TRACKTEMPLATE_OCI390_XO001_MENU_PASSED"
DRIVER = "validate_xo001_svg_workbench.py"
STAGES = {
    "window", "load-driver", "verify-addon", "verify-fixture",
    "activate-workbench", "open-source", "select-outline", "lookup-workbench-menu",
    "list-menu-actions", "scan-menu-actions", "read-action-text", "match-action-text",
    "selected-export-action-lookup", "wait-for-menu", "cleanup",
}
CLEANUP = {"document_closed", "selection_cleared", "fixture_unchanged", "output_unchanged"}
ERROR_CLASSES = (AssertionError, AttributeError, ImportError, KeyError, OSError,
                 RuntimeError, TypeError, ValueError)
ERROR_NAMES = {kind.__name__ for kind in ERROR_CLASSES} | {"OtherError"}


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def validate_report(record):
    """Check the complete bounded menu receipt, including partial failures."""
    _require(type(record) is dict and record.keys() == {
        "schema_version", "status", "stage", "error_class", "fixture_sha256",
        "outline_selected", "action_match_count", "cleanup",
    } and type(record["schema_version"]) is int and record["schema_version"] == 1,
             "Menu report fields differ")
    fixture, count, cleanup = (
        record["fixture_sha256"], record["action_match_count"], record["cleanup"],
    )
    _require((fixture is None or (type(fixture) is str
                                 and re.fullmatch(r"[a-f0-9]{64}", fixture)))
             and type(record["outline_selected"]) is bool
             and (count is None or (type(count) is int and 0 <= count <= 2))
             and type(cleanup) is dict and cleanup.keys() == CLEANUP
             and all(type(value) is bool for value in cleanup.values()),
             "Unsafe menu evidence")
    stage, error = record["stage"], record["error_class"]
    if record["status"] == "PASS":
        _require(stage == "complete" and error is None and fixture is not None
                 and record["outline_selected"] and count == 1
                 and all(cleanup.values()), "Incomplete menu pass evidence")
    else:
        _require(record["status"] == "FAIL" and type(stage) is str and stage in STAGES
                 and type(error) is str and error in ERROR_NAMES, "Invalid menu failure")
    return record


def _record_error(record, error, *, stage=None):
    if record["error_class"] is None:
        if stage is not None:
            record["stage"] = stage
        record["error_class"] = next(
            (kind.__name__ for kind in ERROR_CLASSES if isinstance(error, kind)),
            "OtherError",
        )


def _menu_action(window, *, command, record, require, menu_in_action):
    _, label = command
    record.update(stage="lookup-workbench-menu", action_match_count=None)
    # QAction.menu() in PySide 6.8.3 can give the wrapper the wrong owner.
    menus = [menu_in_action(action) for action in window.menuBar().actions()
             if action.text().replace("&", "") == "TrackTemplate"]
    require(len(menus) == 1 and menus[0] is not None,
            "TrackTemplate Workbench menu is missing or ambiguous")

    record["stage"] = "list-menu-actions"
    available = menus[0].actions()
    record["stage"] = "scan-menu-actions"
    actions = []
    for action in available:
        record["stage"] = "read-action-text"
        text = action.text()
        record["stage"] = "match-action-text"
        if text.replace("&", "") == label:
            actions.append(action)
        record["stage"] = "scan-menu-actions"
    # Two denotes two or more matches, regardless of the menu inventory.
    record.update(stage="selected-export-action-lookup",
                  action_match_count=min(len(actions), 2))
    require(len(actions) == 1, "Selected Export menu action is missing or ambiguous")
    record["stage"] = "wait-for-menu"
    return actions[0]


def wait_for_action(wait, *args, record, require, menu_in_action, **kwargs):
    """Use the OCI-safe menu lookup with the unchanged readiness assertions."""
    lookup = partial(_menu_action, record=record, require=require,
                     menu_in_action=menu_in_action)
    with patch.dict(wait.__globals__, {"_menu_action": lookup}):
        return wait(*args, **kwargs)


def _exercise(stage, scope, window, app, gui, qt, driver, record):
    core, test, widgets = qt
    require = driver["_require"]
    addon = stage / "profile/user-data/Mod/tracktemplate_dev"
    fixture = stage / "input.FCStd"
    parent = stage / "exports"
    prior = parent / "Selected_Export_previous"
    source = name = prior_identity = None
    before = {}
    try:
        record["stage"] = "verify-addon"
        require(Path(app.getUserAppDataDir()).resolve(strict=True) == addon.parent.parent,
                "FreeCAD did not use the isolated profile")
        files = driver["_verify_addon"](addon, scope["source_commit"],
                                       scope["installed_manifest_sha256"])
        require(len(files) == scope["installed_file_count"], "Installed Addon inventory differs")
        record["stage"] = "verify-fixture"
        identity = driver["_file_identity"](fixture)
        require(identity == scope["inputs"]["input.FCStd"], "Copied XO-001 identity differs")
        record["fixture_sha256"] = identity["sha256"]
        require(parent.resolve(strict=True) == parent and set(parent.iterdir()) == {prior},
                "Unexpected content under the output directory")
        prior_identity = driver["_previous_identity"](prior)
        driver["_document_names"](app)

        record["stage"] = "activate-workbench"
        workbench = gui.listWorkbenches().get(driver["WORKBENCH_NAME"])
        require(workbench is not None and workbench.qualification is None,
                "Installed Workbench is missing or preactivated")
        driver["_click_selector"](window, core, test, widgets, before)
        require(gui.activeWorkbench() is workbench, "Could not activate the installed Addon")
        evaluation = workbench.qualification["compatibility_evaluation"]
        require(evaluation["status"] == "qualified"
                and evaluation["matched_profile_id"] == scope["profile_id"],
                "FreeCAD runtime does not match the scoped profile")
        command = driver["COMMAND"]
        require(not gui.Command.get(command[0]).isActive(),
                "Selected Export is active before opening the fixture")
        driver["_document_names"](app)

        record["stage"] = "open-source"
        source = app.openDocument(str(fixture))
        name = source.Name
        require(app.listDocuments() == {name: source} and len(source.Objects) == 26,
                "Saved XO-001 did not open as one 26-object document")
        require(not gui.Selection.getSelectionEx("*", 0)
                and not gui.Command.get(command[0]).isActive(),
                "Selected Export is active without a selected outline")
        outline = source.getObject(driver["OUTLINE"])
        require(outline is not None and outline.Label == driver["OUTLINE_LABEL"],
                "The reviewed XO-001 cutting profile is missing")

        record["stage"] = "select-outline"
        driver["select_outline"](window, core, widgets, test, gui, source, outline, {})
        record.update(outline_selected=True, stage="wait-for-menu")
        wait_for_action(driver["_wait_for_menu_action"], app, gui, test, window,
                        source, workbench, {}, command=command, record=record,
                        require=require, menu_in_action=widgets.QMenu.menuInAction)
    except Exception as error:
        _record_error(record, error)
    finally:
        def close_source():
            if source is not None:
                require(name is not None and app.listDocuments().get(name) is source,
                        "Owned fixture document changed")
                app.closeDocument(name)
            driver["_document_names"](app)
            return True

        checks = {
            "document_closed": close_source,
            "selection_cleared": lambda: not gui.Selection.getSelectionEx("*", 0),
            "fixture_unchanged": lambda: driver["_file_identity"](fixture)
            == scope["inputs"]["input.FCStd"],
            "output_unchanged": lambda: prior_identity is not None
            and parent.resolve(strict=True) == parent and set(parent.iterdir()) == {prior}
            and driver["_previous_identity"](prior) == prior_identity,
        }
        for key, check in checks.items():
            try:
                require(check(), "Menu diagnostic cleanup differs")
                record["cleanup"][key] = True
            except Exception as error:
                _record_error(record, error, stage="cleanup")


def start(stage, scope):
    """Schedule the menu diagnostic after the same OCI readiness gate."""
    import FreeCAD as app
    import FreeCADGui as gui
    from PySide6 import QtCore, QtTest, QtWidgets

    record = {
        "schema_version": 1, "status": "FAIL", "stage": "window", "error_class": None,
        "fixture_sha256": None, "outline_selected": False, "action_match_count": None,
        "cleanup": {name: False for name in CLEANUP},
    }
    deadline = monotonic() + 25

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
            record["stage"] = "load-driver"
            sys.path.insert(0, str(stage))
            driver = run_path(str(stage / DRIVER))
            _exercise(stage, scope, window, app, gui, (QtCore, QtTest, QtWidgets),
                      driver, record)
            if record["error_class"] is None:
                record.update(stage="complete", status="PASS")
        except Exception as error:
            _record_error(record, error)
        try:
            payload = json.dumps(validate_report(record), sort_keys=True,
                                 allow_nan=False) + "\n"
            _require(len(payload.encode("utf-8")) <= REPORT_LIMIT, "Menu report exceeds bound")
            with (stage / REPORT).open("x", encoding="utf-8") as stream:
                stream.write(payload)
            if record["status"] == "PASS":
                os.write(1, (SENTINEL + "\n").encode("ascii"))
                code = 0
        except (OSError, ValueError):
            pass
        finally:
            QtCore.QCoreApplication.exit(code)

    QtCore.QTimer.singleShot(750, execute)
