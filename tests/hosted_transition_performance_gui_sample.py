"""Run one isolated GUI sample for a reviewed transition workload."""

import configparser
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
import json
import os
from pathlib import Path
import re
from stat import S_IMODE
import sys
from time import monotonic
import traceback


ROOT = Path(__file__).resolve().parents[1]
SCOPE_ID = "9B-6-transition-performance"
HOST_PROFILE_ID = "linux-x86_64-flatpak-freecad-1.1.4-9b6-transition-performance"
EXPECTED_HOST = HOST_PROFILE_ID, "1.1.4"
DIAGNOSTIC_STAGE = "apply-diagnostic"
DIAGNOSTIC_SCOPE = "D-P10-008"
DIAGNOSTIC_HOST_PROFILE_ID = "linux-x86_64-flatpak-freecad-1.1.4-dp6-apply-visible"
DIAGNOSTIC_EXPECTED_HOST = DIAGNOSTIC_HOST_PROFILE_ID, "1.1.4"
SUCCESS = "TRACKTEMPLATE_PHASE9B6_SAMPLE_PASSED"
FAILURE = "TRACKTEMPLATE_PHASE9B6_SAMPLE_ERROR="
GUI_READY_SECONDS = 60
CONFIG_KEYS = {"schema_version", "scope_id", "stage", "source_commit", "run_id", "sample"}
ERROR_TYPES = (
    "AssertionError", "AttributeError", "FileNotFoundError", "ImportError",
    "KeyError", "ModuleNotFoundError", "OSError", "PermissionError",
    "RuntimeError", "TypeError", "ValueError", "other",
)
TRACE_COMPONENTS = {
    "tests/hosted_transition_performance_gui_sample.py": "worker",
    "tests/freecad_gui_profile_phase6_transition_pipeline.py": "pipeline",
    "tests/freecad_gui_profile_phase5_transition_interaction_range.py": "interaction",
    "tests/hosted_l1_gui_suite.py": "renderer",
    "tests/phase10_apply_visible_probe.py": "apply-probe",
    "tests/phase10_apply_screen_witness.py": "apply-screen",
    "tools/hosted_transition_performance.py": "controller",
    "tools/phase6_transition_pipeline_performance.py": "validation",
    "tracktemplate/bootstrap.py": "runtime",
    "tracktemplate/adapters/export/transition_dxf.py": "export",
}


def diagnostic_error(error):
    """Keep a known source location and exception type without exception text."""
    name = type(error).__name__
    component, line = "unknown", 0
    for frame in traceback.extract_tb(error.__traceback__):
        path = Path(frame.filename)
        if path.is_relative_to(ROOT):
            key = TRACE_COMPONENTS.get(path.relative_to(ROOT).as_posix())
            if key is not None and 1 <= frame.lineno <= 999999:
                component, line = key, frame.lineno
    return name if name in ERROR_TYPES else "other", component, line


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


def _inputs(config_path, config_sha256):
    config_path = Path(config_path)
    _require(
        config_path.is_absolute()
        and config_path.name == "config.json"
        and config_path.is_file()
        and config_path.resolve(strict=True) == config_path
        and _private_directory(config_path.parent),
        "Expected the exact configuration file inside a private sample directory",
    )
    data = config_path.read_bytes()
    _require(sha256(data).hexdigest() == config_sha256, "Sample configuration hash differs")
    config = json.loads(data)
    _require(
        type(config) is dict
        and config.keys() == CONFIG_KEYS
        and type(config["schema_version"]) is int
        and config["schema_version"] == 1
        and type(config["source_commit"]) is str
        and re.fullmatch("[0-9a-f]{40}", config["source_commit"])
        and type(config["run_id"]) is str
        and re.fullmatch("[0-9]+", config["run_id"])
        and type(config["sample"]) is int
        and (
            (config["scope_id"], config["stage"], config["sample"])
            in ((SCOPE_ID, "readiness", 1), (DIAGNOSTIC_SCOPE, DIAGNOSTIC_STAGE, 1))
            or (config["scope_id"] == SCOPE_ID and config["stage"] == "measure"
                and 1 <= config["sample"] <= 3)
        ),
        "Sample configuration is outside the scope",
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
        all(os.environ.get(key) == value for key, value in expected_environment.items()),
        "Sample environment differs from the reviewed run and display identity",
    )
    output = config_path.parent / "output"
    sample = config_path.parent / "sample.json"
    _require(
        _private_directory(output) and not any(output.iterdir())
        and not sample.exists() and not sample.is_symlink(),
        "Sample requires fresh private output and evidence locations",
    )
    return output, sample, config["stage"]


def _qualification(bootstrap, instance=Path("/.flatpak-info"), *, profile_id=HOST_PROFILE_ID):
    from tools.hosted_l1_gui_validation import REA_B8_RUNTIME_FIELDS
    from tools.hosted_native_geometry_pilot import OBSERVATION_APP_COMMIT, OBSERVATION_RUNTIME_COMMIT

    metadata = configparser.ConfigParser(interpolation=None)
    with instance.open(encoding="utf-8") as stream:
        metadata.read_file(stream)
    _require(
        metadata["Instance"]["app-commit"] == OBSERVATION_APP_COMMIT
        and metadata["Instance"]["runtime-commit"] == OBSERVATION_RUNTIME_COMMIT,
        "The FreeCAD Flatpak deployment differs from the reviewed builds",
    )
    _require(
        Path(bootstrap.__file__).resolve() == ROOT / "tracktemplate/bootstrap.py",
        "Bootstrap was loaded outside the exact source checkout",
    )
    runtime = bootstrap.runtime_record()
    contract = {"runtime_baseline": {"qualified_profiles": [{
        "profile_id": profile_id,
        "exact_match": REA_B8_RUNTIME_FIELDS,
    }]}}
    evaluation = bootstrap.evaluate_runtime(runtime, contract)
    _require(
        evaluation["status"] == "qualified"
        and evaluation["matched_profile_id"] == profile_id,
        "FreeCAD runtime differs from the scoped profile",
    )
    return {
        "schema_version": 1,
        "development_checkpoint": bootstrap.DEVELOPMENT_CHECKPOINT,
        "runtime": runtime,
        "compatibility_evaluation": evaluation,
    }


def _empty(app):
    return not app.listDocuments() and app.ActiveDocument is None


def _run(config_path, config_sha256, app, *, macro_started):
    from tools.phase6_transition_pipeline_performance import validate_sample
    from tracktemplate import bootstrap

    output, destination, stage = _inputs(config_path, config_sha256)
    _require(not sys.flags.optimize, "The scoped sample requires its runtime assertions")
    _require(app.GuiUp and _empty(app), "An isolated GUI with no open documents is required")
    diagnostic = stage == DIAGNOSTIC_STAGE
    expected_host = DIAGNOSTIC_EXPECTED_HOST if diagnostic else EXPECTED_HOST
    qualification = _qualification(bootstrap, profile_id=expected_host[0])

    os.environ["TRACKTEMPLATE_REPO"] = str(ROOT)
    from tests import freecad_gui_profile_phase6_transition_pipeline as sample_probe

    _require(
        Path(sample_probe.__file__).resolve()
        == ROOT / "tests/freecad_gui_profile_phase6_transition_pipeline.py",
        "The sample probe was loaded outside the exact source checkout",
    )
    try:
        with redirect_stdout(StringIO()):
            if diagnostic:
                from tests import phase10_apply_visible_probe as observe

                _require(
                    Path(observe.__file__).resolve() == ROOT / "tests/phase10_apply_visible_probe.py",
                    "The Apply observer was loaded outside the exact source checkout",
                )
                sample, receipt = observe.measure_pipeline(
                    sample_probe, output, qualification, validate_sample,
                )
                sample["apply_diagnostic"] = receipt
            else:
                sample = sample_probe.validate(output, qualification=qualification)
        _require(_empty(app), "The sample did not close its document")
        if not diagnostic:
            validate_sample(sample, expected_host=expected_host)
    finally:
        # The session was empty before the fixture. Any residual documents are ours.
        for name in tuple(app.listDocuments()):
            app.closeDocument(name)
        _require(_empty(app), "The isolated sample could not clean up its documents")

    sample["gui_monotonic"] = {"macro_started": macro_started, "sample_finished": monotonic()}
    sample["runtime"] = qualification["runtime"]
    content = json.dumps(sample, sort_keys=True, indent=2, allow_nan=False) + "\n"
    fd = os.open(destination, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as stream:
        stream.write(content)


def start(config_path, config_sha256):
    """Schedule one sample on the FreeCAD Qt event loop."""
    macro_started = monotonic()
    import FreeCAD as App
    import FreeCADGui as Gui
    from PySide6 import QtCore, QtWidgets

    deadline = macro_started + GUI_READY_SECONDS

    def execute():
        status = 1
        try:
            window = Gui.getMainWindow()
            splash_visible = any(
                isinstance(widget, QtWidgets.QSplashScreen) and widget.isVisible()
                for widget in QtWidgets.QApplication.topLevelWidgets()
            )
            if window is None or not window.isVisible() or splash_visible:
                _require(monotonic() < deadline, "FreeCAD GUI did not become ready")
                QtCore.QTimer.singleShot(100, execute)
                return
            _run(config_path, config_sha256, App, macro_started=macro_started)
            # Native progress output can leave a line open.
            print("\n" + SUCCESS, flush=True)
            status = 0
        except BaseException as error:
            diagnostic = ",".join(map(str, diagnostic_error(error)))
            print("\n" + FAILURE + diagnostic, file=sys.stderr, flush=True)
            traceback.print_exc()
        sys.stdout.flush()
        sys.stderr.flush()
        QtCore.QCoreApplication.exit(status)

    QtCore.QTimer.singleShot(0, execute)
