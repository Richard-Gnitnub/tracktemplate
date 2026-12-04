"""Run the approved fixture build or one isolated Core Generate sample."""

import configparser
from contextlib import contextmanager, redirect_stdout
import hashlib
import io
import json
import os
from pathlib import Path
import re
import runpy
from stat import S_IMODE
import sys
from time import monotonic
import traceback
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
PROBES = ROOT / "tools/freecad_bridge/probes"
COMPATIBILITY_CONTRACT = ROOT / "reference/contracts/phase1-compatibility.json"
SCOPE_ID = "9B-6-core-generate-single-format"
FORMAT_CONTROL_SCOPE_ID = "core-generate-format-controls"
HOST_PROFILE_ID = "linux-x86_64-flatpak-freecad-1.1.4-9b6-core-generate"
ORDER = ("fixture", "dxf", "svg", "stl", "step")
FORMAT_CONTROL_ORDER = ("fixture", "dxf")
FORMAT_CONTROL_CHECKS = {
    "fresh_none_selected",
    "selection_disables_other_formats",
    "clearing_restores_exporter_availability",
    "zero_selection_disables_export",
    "disabled_exporter_stays_unavailable",
    "selected_dxf_for_generate",
}
SUCCESS = "TRACKTEMPLATE_CORE_GENERATE_SAMPLE_PASSED"
FAILURE = "TRACKTEMPLATE_CORE_GENERATE_SAMPLE_ERROR="
SAMPLE_FAILURE_PHASES = frozenset({
    "fixture", "runtime", "renderer", "config", "input", "generate", "cleanup",
    "evidence", "unknown",
})
FORMAT_CONTROL_FAILURE_PHASES = (
    "route-load", "probe-setup", "format-controls", "verify-files",
    "probe-finish", "verify-probe",
)
FIXTURE_SEMANTIC_SHA256 = (
    "a3486db6f02370e61432a480bfb6c9261bc9357cc2af5111f93135e3372d0a4e"
)
CONFIG_KEYS = {
    "schema_version", "scope_id", "source_commit", "run_id", "case",
    "fixture_sha256",
}
GUI_READY_SECONDS = 60


class SampleFailure(RuntimeError):
    """Carry a fixed phase name for the host's safe failure record."""


@contextmanager
def _sample_step(phase, *, progress=None):
    try:
        yield
    except Exception as error:
        detail = progress.get("phase") if progress is not None else None
        if detail in FORMAT_CONTROL_FAILURE_PHASES:
            phase = detail
        raise SampleFailure(phase) from error


def _require(condition, message):
    if not condition:
        raise RuntimeError(message)


def _private_directory(path):
    return (
        path.is_dir()
        and path.resolve(strict=True) == path
        and path.stat().st_uid == os.geteuid()
        and S_IMODE(path.stat().st_mode) == 0o700
    )


def _owned_file(path):
    return (
        path.is_file()
        and path.resolve(strict=True) == path
        and path.stat().st_uid == os.geteuid()
    )


def _digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _matches(value, pattern):
    return isinstance(value, str) and re.fullmatch(pattern, value) is not None


def _inputs(config_path, config_sha256):
    path = Path(config_path)
    _require(
        path.is_absolute()
        and path.name == "config.json"
        and _private_directory(path.parent)
        and _owned_file(path),
        "Expected an owned configuration in a private sample directory",
    )
    data = path.read_bytes()
    _require(
        hashlib.sha256(data).hexdigest() == config_sha256,
        "Sample configuration hash differs",
    )
    config = json.loads(data)
    _require(
        type(config) is dict
        and config.keys() == CONFIG_KEYS
        and type(config["schema_version"]) is int
        and config["schema_version"] == 1
        and (
            (config["scope_id"] == SCOPE_ID and config["case"] in ORDER)
            or (
                config["scope_id"] == FORMAT_CONTROL_SCOPE_ID
                and config["case"] in FORMAT_CONTROL_ORDER
            )
        )
        and _matches(config["source_commit"], "[0-9a-f]{40}")
        and _matches(config["run_id"], "[1-9][0-9]*"),
        "Sample configuration is outside the approved scope",
    )
    expected_environment = {
        "GITHUB_ACTIONS": "true",
        "GITHUB_RUN_ID": config["run_id"],
        "GITHUB_SHA": config["source_commit"],
        "GITHUB_RUN_ATTEMPT": "1",
        "QT_QPA_PLATFORM": "xcb",
        "LIBGL_ALWAYS_SOFTWARE": "1",
        "GALLIUM_DRIVER": "llvmpipe",
    }
    _require(
        all(os.environ.get(key) == value
            for key, value in expected_environment.items()),
        "The hosted sample environment differs from the approved scope",
    )
    output = path.parent / "output"
    destination = path.parent / "sample.json"
    _require(
        _private_directory(output) and not any(output.iterdir())
        and not destination.exists() and not destination.is_symlink(),
        "Expected fresh private output and sample locations",
    )
    return config, output, destination, path.parent / "input.FCStd"


def _check_fixture(config, fixture):
    fixture_sha256 = config["fixture_sha256"]
    if config["case"] == "fixture":
        _require(
            fixture_sha256 is None
            and not fixture.exists() and not fixture.is_symlink(),
            "The fixture process requires an empty input location",
        )
    else:
        _require(
            _matches(fixture_sha256, "[0-9a-f]{64}")
            and _owned_file(fixture)
            and _digest(fixture) == fixture_sha256,
            "The copied fixture does not match the generated fixture",
        )


def _qualification(bootstrap, instance=Path("/.flatpak-info")):
    from tools.hosted_l1_gui_validation import REA_B8_RUNTIME_FIELDS
    from tools.hosted_native_geometry_pilot import (
        OBSERVATION_APP_COMMIT,
        OBSERVATION_RUNTIME_COMMIT,
    )

    metadata = configparser.ConfigParser(interpolation=None)
    with instance.open(encoding="utf-8") as stream:
        metadata.read_file(stream)
    deployed = metadata["Instance"]
    _require(
        deployed["app-commit"] == OBSERVATION_APP_COMMIT
        and deployed["runtime-commit"] == OBSERVATION_RUNTIME_COMMIT,
        "The FreeCAD and KDE Flatpak deployments differ",
    )
    _require(
        Path(bootstrap.__file__).resolve()
        == ROOT / "tracktemplate/bootstrap.py",
        "Bootstrap must come from the scoped source checkout",
    )
    runtime = bootstrap.runtime_record()
    contract = {"runtime_baseline": {"qualified_profiles": [{
        "profile_id": HOST_PROFILE_ID,
        "exact_match": REA_B8_RUNTIME_FIELDS,
    }]}}
    evaluation = bootstrap.evaluate_runtime(runtime, contract)
    _require(
        evaluation["status"] == "qualified"
        and evaluation["matched_profile_id"] == HOST_PROFILE_ID,
        "The FreeCAD runtime differs from the exact scoped profile",
    )
    return {
        "schema_version": 1,
        "development_checkpoint": bootstrap.DEVELOPMENT_CHECKPOINT,
        "runtime": runtime,
        "compatibility_evaluation": evaluation,
    }


def _renderer(app, gui, qtgui, qtwidgets):
    from tests import hosted_l1_gui_suite

    _require(
        Path(hosted_l1_gui_suite.__file__).resolve()
        == ROOT / "tests/hosted_l1_gui_suite.py",
        "The renderer check must come from the scoped source checkout",
    )
    gui.activeDocument().activeView().redraw()
    for _ in range(5):
        gui.updateGui()
        qtwidgets.QApplication.processEvents()
    record = hosted_l1_gui_suite._gl_record(app, gui, qtgui, qtwidgets)
    return {
        "platform": record["platform"],
        "driver": "llvmpipe",
        "view_context_valid": record["widget_valid"],
    }


def _build_fixture(app, output):
    from tools.freecad_bridge.b14_recipe import freecad_base_snapshot

    path = output / "fixture.FCStd"
    with patch.dict(os.environ, {"TRACKTEMPLATE_B14_BASE_OUTPUT": str(path)}):
        runpy.run_path(str(PROBES / "load_b14.py"))
        built = runpy.run_path(str(PROBES / "build_b14_default_base.py"))
    _require(
        built["result"]["snapshot"]["semantic_sha256"]
        == FIXTURE_SEMANTIC_SHA256
        and _owned_file(path) and path.stat().st_size > 0,
        "The generated B14 fixture differs from the frozen recipe",
    )
    _require(_empty(app), "The B14 builder left a document open")
    document = app.openDocument(str(path))
    _require(document is not None, "The saved fixture could not be reopened")
    app.setActiveDocument(document.Name)
    reopened = freecad_base_snapshot(built["module"], document)
    _require(
        reopened["semantic_sha256"] == FIXTURE_SEMANTIC_SHA256,
        "Reopening changed the fixture semantics",
    )
    return {
        "fixture_sha256": _digest(path),
        "fixture_semantic_sha256": reopened["semantic_sha256"],
        "fixture_bytes": path.stat().st_size,
    }


def _generate(case, output, bootstrap, qualification, *, progress=None):
    from tools.core_generate_baseline import validate_probe

    def require_scoped_runtime(contract_path, record=None):
        _require(
            Path(contract_path) == COMPATIBILITY_CONTRACT and record is None,
            "Unexpected runtime qualification call during Generate setup",
        )
        return qualification

    # Admit this exact process only at the historical loader's runtime check.
    # The loader then constructs the normal modular B16 workflow.
    with patch.object(
        bootstrap, "require_qualified_runtime", require_scoped_runtime,
    ):
        route = runpy.run_path(
            str(PROBES / "load_phase3_transition_workflow.py"),
            init_globals={"TRACKTEMPLATE_PHASE3_ROUTE": "modular"},
        )
    probe_globals = {
        key: route[key] for key in (
            "TRACKTEMPLATE_WORKFLOW_MODULE_NAME",
            "_PHASE3_REPOSITORY_ROOT",
            "_PHASE3_PRODUCT_COMPOSITION",
            "_PHASE3_QUALIFICATION",
            "_PHASE3_ROUTING",
            "_PHASE3_SESSION",
        )
    }
    probe_globals.update(
        TRACKTEMPLATE_BASELINE_DIRECTORY=str(output),
        TRACKTEMPLATE_BASELINE_FORMAT=case,
        TRACKTEMPLATE_BASELINE_HOST_PROFILE=HOST_PROFILE_ID,
    )
    if progress is not None:
        progress["phase"] = "probe-setup"
        probe_globals.update(
            TRACKTEMPLATE_VERIFY_FORMAT_CONTROLS=True,
            TRACKTEMPLATE_FORMAT_CONTROL_PROGRESS=progress,
        )
    runpy.run_path(
        str(PROBES / "core_generate_baseline.py"), init_globals=probe_globals,
    )
    if progress is not None:
        progress["phase"] = "verify-probe"
    report_path = output / "probe" / "probe.json"
    _require(_owned_file(report_path), "The private probe result is missing")
    report = json.loads(report_path.read_text(encoding="utf-8"))
    _require(
        report.get("host_profile_id") == HOST_PROFILE_ID,
        "The Generate probe reported a different runtime scope",
    )
    return validate_probe(report, export_format=case)


def _empty(app):
    return not app.listDocuments() and app.ActiveDocument is None


def _run(config_path, config_sha256, app, gui, qtgui, qtwidgets):
    from tracktemplate import bootstrap

    with _sample_step("config"):
        config, output, destination, fixture = _inputs(
            config_path, config_sha256,
        )
    with _sample_step("input"):
        _check_fixture(config, fixture)
    with _sample_step("runtime"):
        _require(not sys.flags.optimize, "Sample checks require assertions")
        _require(app.GuiUp and _empty(app), "Expected an isolated FreeCAD GUI")
        qualification = _qualification(bootstrap)
    case = config["case"]

    try:
        with redirect_stdout(io.StringIO()):
            with patch.dict(os.environ, {"TRACKTEMPLATE_REPO": str(ROOT)}):
                if case == "fixture":
                    with _sample_step("fixture"):
                        sample = _build_fixture(app, output)
                else:
                    with _sample_step("input"):
                        document = app.openDocument(str(fixture))
                        _require(
                            document is not None,
                            "The copied fixture could not be opened",
                        )
                        app.setActiveDocument(document.Name)
                with _sample_step("renderer"):
                    renderer = _renderer(app, gui, qtgui, qtwidgets)
                if case != "fixture":
                    progress = (
                        {"phase": "route-load"}
                        if config["scope_id"] == FORMAT_CONTROL_SCOPE_ID
                        else None
                    )
                    with _sample_step("generate", progress=progress):
                        sample = {
                            "fixture_sha256": config["fixture_sha256"],
                            "probe": _generate(
                                case, output, bootstrap, qualification,
                                progress=progress,
                            ),
                        }
    finally:
        # Startup required an empty session. Residual documents are ours.
        with _sample_step("cleanup"):
            for name in tuple(app.listDocuments()):
                app.closeDocument(name)
            _require(_empty(app), "The isolated sample left a document open")

    with _sample_step("evidence"):
        sample.update(
            case=case,
            runtime_exact_match=True,
            renderer=renderer,
            remaining_documents=len(app.listDocuments()),
        )
        content = json.dumps(sample, sort_keys=True, allow_nan=False) + "\n"
        fd = os.open(destination, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            stream.write(content)


def start(config_path, config_sha256):
    """Schedule exactly one scoped sample on the FreeCAD Qt event loop."""
    import FreeCAD as App
    import FreeCADGui as Gui
    from PySide6 import QtCore, QtGui, QtWidgets

    deadline = monotonic() + GUI_READY_SECONDS

    def execute():
        status = 1
        try:
            window = Gui.getMainWindow()
            splash_visible = any(
                isinstance(widget, QtWidgets.QSplashScreen)
                and widget.isVisible()
                for widget in QtWidgets.QApplication.topLevelWidgets()
            )
            if window is None or not window.isVisible() or splash_visible:
                _require(monotonic() < deadline, "FreeCAD GUI did not settle")
                QtCore.QTimer.singleShot(100, execute)
                return
            _run(config_path, config_sha256, App, Gui, QtGui, QtWidgets)
            # Native FreeCAD output may have left a line open.
            print("\n" + SUCCESS, flush=True)
            status = 0
        except Exception as error:
            phase = (
                str(error) if isinstance(error, SampleFailure) else "unknown"
            )
            print("\n" + FAILURE + phase, file=sys.stderr, flush=True)
            traceback.print_exc()
        sys.stdout.flush()
        sys.stderr.flush()
        QtCore.QCoreApplication.exit(status)

    QtCore.QTimer.singleShot(0, execute)
