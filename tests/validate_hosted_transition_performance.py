#!/usr/bin/env python3
"""Offline scope, measurement projection and failure-preservation checks."""

import ast
import copy
import json
import os
from contextlib import nullcontext, redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import tarfile
from tempfile import TemporaryDirectory
from time import monotonic
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tests import validate_phase6_transition_pipeline_performance as fixtures  # noqa: E402
from tests import validate_phase10_apply_diagnostic_evidence as diagnostic_fixtures  # noqa: E402
from tools import hosted_transition_performance as hosted  # noqa: E402
from tools import phase5_transition_representative_workload as workload  # noqa: E402
from tracktemplate.ui import transition_parameter_editor as editor  # noqa: E402

COMMIT = "a" * 40
DIGEST = "b" * 64
MARKER = "/private/output-with-user-data.dxf"
IDENTITY = {"stage": "measure", "commit": COMMIT, "run_id": "23"}


def _reject(action):
    try:
        action()
    except (ValueError, RuntimeError):
        return
    raise AssertionError("Invalid evidence was accepted")


def _control(stage="measure"):
    return {
        **copy.deepcopy(hosted.execution_scope(stage)), "schema_version": 1, "stage": stage,
        "source_commit": COMMIT, "execution_authorized": True,
        "owner_decision_sha256": DIGEST, "source_review_sha256": DIGEST,
        "preservation_sha256": DIGEST, "ci_run_id": "21",
        "readiness": None if stage != "measure" else {
            "status": "PASS", "scope_id": hosted.entry.SCOPE_ID, "source_commit": COMMIT,
            "archive_readback_verified": True, "cleanup": True,
            "archive_sha256": DIGEST, "independent_review_sha256": DIGEST,
            "preservation_sha256": DIGEST, "run_id": "22", "artifact_id": "24",
        },
    }


def _controls():
    hosted.validate_control(_control(), **IDENTITY)
    hosted.validate_control(_control("readiness"), **dict(IDENTITY, stage="readiness"))
    for fields in (
        {"readiness": None}, {"execution_authorized": 1}, {"source_commit": "c" * 40},
        {"ci_run_id": "23"}, {"sample_count": 1}, {"extra": MARKER},
        {"runtime": dict(hosted.RUNTIME, freecad_app_commit="f" * 64)},
        {"limits": dict(_control()["limits"], freecad_seconds=301)},
        {"readiness": dict(_control()["readiness"], archive_readback_verified=False)},
        {"readiness": dict(_control()["readiness"], run_id="23")},
        {"readiness": dict(_control()["readiness"], independent_review_sha256=MARKER)},
    ):
        _reject(lambda: hosted.validate_control(dict(_control(), **fields), **IDENTITY))
    assert hosted.INSTALL_SCRIPT.count(hosted.RUNTIME["freecad_app_commit"]) == 1
    assert hosted.INSTALL_SCRIPT.count(hosted.RUNTIME["kde_runtime_commit"]) == 1


def _diagnostic_control():
    stage = hosted.entry.DIAGNOSTIC_STAGE
    identity = dict(IDENTITY, stage=stage)
    record = _control(stage)
    hosted.validate_control(record, **identity)
    assert record["scope_id"] == "D-P10-008"
    assert record["sample_count"] == 1 and record["readiness"] is None
    assert record["limits"]["freecad_seconds"] == 300
    assert record["limits"]["job_minutes"] == 30
    assert record["limits"]["freecad_memory_mib"] == 4096
    assert record["runtime"]["freecad_app_commit"] == (
        "b7e0947f142c4e263d2cf950a7decb5a96f7243b0bf5adc9fda60d8e8d1eb811"
    )
    assert record["runtime"]["kde_runtime_commit"] == (
        "2c059c881e5059ea801dc963cc970b83d775de03b98e9f570b31790e1f92ab5d"
    )
    for fields in (
        {"scope_id": hosted.entry.SCOPE_ID}, {"handling": hosted.HANDLING},
        {"readiness": _control()["readiness"]}, {"runtime": hosted.RUNTIME},
        {"sample_count": 2}, {"source_commit": "c" * 40},
        {"limits": dict(record["limits"], job_minutes=45)},
    ):
        _reject(lambda: hosted.validate_control(dict(record, **fields), **identity))
    _reject(lambda: hosted.validate_control(record, **IDENTITY))


def _diagnostic_display_deadline(work):
    (work / "evidence").mkdir(parents=True)
    group = work / "cgroup"
    group.mkdir()
    for name, value in hosted.gui.display_kernel_limits().items():
        (group / name).write_text(value)
    commands = []

    def launch(argv, **_options):
        if argv[0] == "xauth":
            Path(argv[2]).touch()
        else:
            commands.append(argv)

    def display_path(name):
        if name == "/tmp/.X99-lock":
            return SimpleNamespace(exists=lambda: False)
        if name == "/tmp/.X11-unix/X99":
            return SimpleNamespace(exists=lambda: bool(commands))
        return Path(name)

    state = {
        "InvocationID": "b" * 32, "ControlGroup": "fake", "MainPID": "42",
        "ActiveState": "active", "RuntimeMaxUSec": "6min 40s",
        "TimeoutStopUSec": "5s", "KillMode": "control-group", "Restart": "no",
    }
    with (
        patch.dict(os.environ, GITHUB_RUN_ID=IDENTITY["run_id"]),
        patch.object(hosted.gui, "Path", side_effect=display_path),
        patch.object(hosted.gui.native, "command", return_value=""),
        patch.object(hosted.gui.subprocess, "run", side_effect=launch),
        patch.object(hosted.gui, "_display_show", return_value=state),
        patch.object(hosted.gui, "_display_group", return_value=group),
    ):
        deadline = hosted.STAGES[hosted.entry.DIAGNOSTIC_STAGE][2]
        _reject(lambda: hosted.gui.start_display(work, timeout_seconds=deadline + 1))
        owner = hosted.gui.start_display(work, timeout_seconds=deadline)
    assert owner["invocation"] == state["InvocationID"]
    assert len(commands) == 1 and "--property=RuntimeMaxSec=400" in commands[0]


def _display_handoff(work):
    environment = dict.fromkeys((
        "HOME", "USER", "LOGNAME", "XDG_RUNTIME_DIR", "DBUS_SESSION_BUS_ADDRESS",
        "GITHUB_ACTIONS", "GITHUB_RUN_ID", "GITHUB_SHA", "GITHUB_RUN_ATTEMPT",
    ), "test")
    environment.update(DISPLAY=":29", XAUTHORITY=MARKER, GITHUB_TOKEN=MARKER)
    directory = work / "private/sample-01"
    with patch.dict(os.environ, environment, clear=True), patch.object(
        hosted.guard, "run_guarded_flatpak",
    ) as launch:
        hosted._launch_sample(work, directory, directory / "sample.FCMacro", None, None, 90)
    arguments = launch.call_args.args[0]
    host_environment = launch.call_args.kwargs["env"]
    for key, value in (("DISPLAY", hosted.gui.DISPLAY),
                       ("XAUTHORITY", str(work / "display/Xauthority"))):
        assert host_environment.get(key) == value, f"Missing owned host {key}"
        assert f"--env={key}={value}" in arguments
    assert MARKER not in host_environment.values() and MARKER not in " ".join(arguments)


def _startup_evidence(directory):
    directory.mkdir()
    (directory / "stderr").write_text(
        f"qt.qpa.xcb: could not connect to display {MARKER}\n",
    )
    assert hosted._startup_diagnostic(directory) == {
        "category": "display-connection", "macro_entry_marker": False,
    }
    (directory / "stderr").write_text(f'Could not load the Qt platform plugin {MARKER}\n')
    (directory / "stdout").write_text(hosted.MACRO_ENTERED + "\n" + MARKER)
    assert hosted._startup_diagnostic(directory) == {
        "category": "qt-platform", "macro_entry_marker": True,
    }
    (directory / "stderr").write_text(MARKER)
    assert hosted._startup_diagnostic(directory) == {
        "category": "unclassified", "macro_entry_marker": True,
    }


def _sample_channel(directory):
    directory.mkdir()
    stdout, stderr = StringIO(), StringIO()
    stdout.write("Unterminated native progress")
    window = SimpleNamespace(isVisible=lambda: True)
    exits = []
    qt = SimpleNamespace(
        QtCore=SimpleNamespace(
            QTimer=SimpleNamespace(singleShot=lambda delay, callback: callback()),
            QCoreApplication=SimpleNamespace(exit=exits.append),
        ),
        QtWidgets=SimpleNamespace(
            QApplication=SimpleNamespace(topLevelWidgets=lambda: []),
        ),
    )
    modules = {"FreeCAD": SimpleNamespace(),
               "FreeCADGui": SimpleNamespace(getMainWindow=lambda: window),
               "PySide6": qt}
    with patch.dict(sys.modules, modules), redirect_stdout(stdout), redirect_stderr(stderr):
        with patch.object(hosted.entry, "_run"):
            hosted.entry.start("private config", "test digest")
        assert stdout.getvalue().splitlines().count(hosted.entry.SUCCESS) == 1
        with patch.object(hosted.entry, "_run", side_effect=ValueError(MARKER)):
            hosted.entry.start("private config", "test digest")
    assert exits == [0, 1]
    (directory / "stderr").write_text(stderr.getvalue(), encoding="utf-8")
    found = hosted._worker_failure(directory)
    assert found["type"] == "ValueError" and found["component"] == "worker"
    assert type(found["line"]) is int and found["line"] > 0
    assert MARKER not in json.dumps(found)
    (directory / "stderr").write_text(f"{hosted.entry.FAILURE}ValueError,{MARKER},1\n")
    assert hosted._worker_failure(directory) is None


def _load_probe_functions(filename, names, namespace):
    path = ROOT / "tests" / filename
    functions = [node for node in ast.parse(path.read_bytes()).body
                 if isinstance(node, ast.FunctionDef) and node.name in names]
    assert {node.name for node in functions} == set(names)
    exec(compile(ast.Module(body=functions, type_ignores=[]), str(path), "exec"), namespace.run)


def _hosted_viewport_handoff():
    state = workload.initial_states()[1]
    transition_id = state.intent.transition_id
    preview = SimpleNamespace(
        element_name="TransitionPreviewCentreline",
        selection_for_element=lambda name: SimpleNamespace(domain_id=transition_id),
    )
    target = SimpleNamespace(Name="Exit", Label="Track Template transition",
                             ViewObject=SimpleNamespace(Proxy=preview))
    widget = object()
    rows, actions, observers, timer = [], [], [], []
    popup, correct_pointer, correct_hover, commit_choice = [None], [True], [True], [True]
    hovered = SimpleNamespace(Object=None, SubElementNames=())
    selection = SimpleNamespace(getSelectionEx=lambda *args: tuple(rows),
                                clearSelection=rows.clear,
                                addObserver=lambda observer, mode: observers.append(observer),
                                removeObserver=observers.remove,
                                getPreselection=lambda: hovered)
    adapter = SimpleNamespace(
        read_transition_object=lambda obj: state,
        FreeCADTransitionEditPort=lambda *args: SimpleNamespace(apply_transition_edit=lambda *a: None),
    )

    def dialog(controller, widgets, parent):
        selected = controller.selected().state
        return SimpleNamespace(
            selected_transition_id=selected.intent.transition_id,
            length_edit=SimpleNamespace(text=lambda: f"{selected.analysis.transition_length_mm:.3f}"),
            show=lambda: None,
            last_error=None,
        )

    class Menu:
        def __init__(self, parent, entries):
            self.parentWidget = lambda: parent
            self.actions = lambda: entries

        def close(self):
            popup[0] = None

    leaf = SimpleNamespace(text=lambda: target.Label, menu=lambda: None, isEnabled=lambda: True)
    submenu = Menu(None, [leaf])
    submenu.isVisible = lambda: False
    submenu.actionGeometry = lambda action: SimpleNamespace(center=lambda: (2, 5))
    category = SimpleNamespace(text=lambda: preview.element_name, menu=lambda: submenu,
                               isEnabled=lambda: True)
    menu = Menu(widget, [category])
    menu.metaObject = lambda: SimpleNamespace(className=lambda: "Gui::SelectionMenu")
    menu.setActiveAction = lambda action: None

    def run_command(command):
        assert command == "Std_ClarifySelection"
        actions.append("clarify")
        popup[0] = menu
        choose, deadline = timer[-2:]
        choose()
        if popup[0] is not None:
            deadline()
        assert popup[0] is None

    def keyclick(menu_widget, key):
        assert menu_widget is menu and key == 6
        submenu.isVisible = lambda: True

    def move(mouse_widget, point):
        if mouse_widget is submenu:
            hovered.Object = target if correct_hover[0] else None
            hovered.SubElementNames = (preview.element_name,) if correct_hover[0] else ()

    def click(mouse_widget, button, modifier, point):
        actions.append("menu-choice" if mouse_widget is submenu else "ordinary-click")
        if mouse_widget is submenu and not commit_choice[0]:
            return
        names = (preview.element_name,) if mouse_widget is submenu else ()
        rows.append(SimpleNamespace(Object=target, SubElementNames=names))
        for observer in observers:
            observer.events.append(("Disposable", target.Name, names[0] if names else "", ()))
        popup[0] = None

    gui = SimpleNamespace(Selection=selection, getMainWindow=lambda: None, runCommand=run_command)
    editing = SimpleNamespace(run={
        "Gui": gui, "adapter": adapter, "_process_gui": lambda: None,
        "QtWidgets": SimpleNamespace(QMenu=Menu, QApplication=SimpleNamespace(
            activePopupWidget=lambda: popup[0],
        )),
        "QtTest": SimpleNamespace(QTest=SimpleNamespace(
            mouseMove=move, qWait=lambda milliseconds: None, mouseClick=click, keyClick=keyclick,
        )),
        "QtCore": SimpleNamespace(
            Qt=SimpleNamespace(LeftButton=1, NoModifier=0, Key_Right=6),
            QTimer=lambda: SimpleNamespace(setSingleShot=lambda _: None,
                                           timeout=SimpleNamespace(connect=timer.append),
                                           start=lambda _: None, stop=lambda: None),
        ),
        "_SelectionObserver": lambda: SimpleNamespace(events=[]),
        "editor": SimpleNamespace(
            SelectedTransition=editor.SelectedTransition,
            TransitionParameterEditorController=editor.TransitionParameterEditorController,
            TransitionParameterEditorDialog=dialog,
        ),
    })
    _load_probe_functions("freecad_gui_profile_phase5_transition_interaction_range.py",
                          {"_clarify_target", "_click_target", "_selected_transition", "_open_dialog"},
                          editing)
    editing.run["_visible_centreline_target"] = (
        lambda view, record, **_kwargs: (widget, None, {"viewport_point": (30, 60)})
    )
    pipeline = SimpleNamespace(run={
        "Gui": gui, "editing": SimpleNamespace(**editing.run), "TARGET_TRANSITION_ID": transition_id,
    })
    _load_probe_functions("freecad_gui_profile_phase6_transition_pipeline.py", {"_prepare_edit"}, pipeline)
    prepare = pipeline.run["_prepare_edit"]
    document = SimpleNamespace(Name="Disposable", clearUndos=lambda: None)
    records = [{"initial_state": state, "object": target, "proxy": preview}]
    view = SimpleNamespace(
        getCursorPos=lambda: (30, 60) if correct_pointer[0] else (20, 60),
        getObjectsInfo=lambda point: ({"Object": target.Name, "Component": preview.element_name},),
    )
    _reject(lambda: prepare(document, None, records, view))
    assert actions == ["ordinary-click"] and not observers
    actions.clear()
    _, bound, _ = prepare(document, None, records, view, hosted_pointer=True)
    assert bound.selected_transition_id == transition_id and bound.length_edit.text() == "420.000"
    assert actions == ["clarify", "menu-choice"] and not observers
    actions.clear()
    commit_choice[0] = False
    _reject(lambda: prepare(document, None, records, view, hosted_pointer=True))
    assert actions == ["clarify", "menu-choice"] and popup[0] is None and not rows and not observers
    commit_choice[0] = True
    actions.clear()
    correct_hover[0] = False
    _reject(lambda: prepare(document, None, records, view, hosted_pointer=True))
    assert actions == ["clarify"] and popup[0] is None and not rows and not observers
    actions.clear()
    menu.parentWidget = lambda: object()
    _reject(lambda: prepare(document, None, records, view, hosted_pointer=True))
    assert actions == ["clarify"] and popup[0] is None and not rows and not observers
    actions.clear()
    correct_pointer[0] = False
    _reject(lambda: prepare(document, None, records, view, hosted_pointer=True))
    assert not actions and not observers


def _sample(timing, expected_host=hosted.entry.EXPECTED_HOST):
    sample = fixtures._sample(0, *expected_host)
    sample["setup"] = {
        "fixture": fixtures._measurement(0),
        "select_and_open_dialog": fixtures._measurement(1),
    }
    sample["renderer"] = {
        "platform": "xcb", "renderer": "llvmpipe " + MARKER,
        "gui_up": True, "widget_valid": True,
    }
    sample["gui_monotonic"] = dict(zip(("macro_started", "sample_finished"), timing))
    sample["entry_unchanged"] = True
    sample["runtime"] = {}
    for key, value in hosted.gui.REA_B8_RUNTIME_FIELDS.items():
        section, field = key.split(".", 1)
        sample["runtime"].setdefault(section, {})[field] = value
    sample["runtime"]["local_path"] = MARKER
    sample["fixture"]["pointer_target"] = MARKER
    return sample


def _projection():
    sample = _sample((2, 3))
    projected = hosted._project_sample(sample, 1, 0, 4)
    assert len(projected["warm"]) == 3 and projected["cold"]["objects"] == 2
    assert projected["process_lifecycle_seconds"]["guard_launch_to_macro"] == 2
    assert MARKER not in json.dumps(projected)
    _reject(lambda: hosted.profile.validate_sample(sample))
    _reject(lambda: hosted._project_sample(sample, 1, 3, 4))
    _reject(lambda: hosted._project_sample(dict(sample, entry_unchanged=False), 1, 0, 4))
    assert hosted.profile.summarize_samples(
        [sample, sample, sample], expected_host=hosted.entry.EXPECTED_HOST,
    )["warm_observation_count"] == 9


def _resource_row():
    return {
        "memory.current": "5", "memory.peak": "10", "memory.swap.current": "0",
        "memory.events": "high 0\nmax 0\noom 0\noom_kill 0",
        "memory.pressure": (
            "some avg10=0.00 avg60=0.00 avg300=0.00 total=0\n"
            "full avg10=0.00 avg60=0.00 avg300=0.00 total=0"
        ),
        "cpu.stat": "usage_usec 25", "pids.current": "1",
        "cgroup.events": "populated 1", "cgroup.procs": "1234",
    }


def _resources():
    live = _resource_row()
    removed = dict.fromkeys(live)
    resource = hosted._resource_summary([live], 4096, 128, final=(removed, removed))
    assert resource["memory_peak_bytes"] == 10 and resource["observations"] == 1
    assert resource["accounting"] == "sampled-lower-bound"
    stopped = dict(live, **{"pids.current": "0", "cgroup.procs": "",
                           "cgroup.events": "populated 0"})
    assert hosted._resource_summary([live], 4096, 128, final=(stopped,))["accounting"] == "final"
    for invalid in (
        {"memory.current": None}, {"memory.swap.current": "1"},
        {"memory.events": "high 1\nmax 0\noom 0\noom_kill 0"},
        {"memory.events": live["memory.events"] + "\noom_group_kill 1"},
    ):
        _reject(lambda: hosted._resource_summary(
            [live], 4096, 128, final=(dict(live, **invalid),),
        ))
    _reject(lambda: hosted._resource_summary([live, removed, live], 4096, 128))


def _exercise_run(work, stage, *, fail=False, bad_marker=False, diagnostic=None):
    evidence = work / "evidence"
    evidence.mkdir()
    (work / "private").mkdir()
    control = _control(stage)
    identity = dict(IDENTITY, stage=stage)
    hosted.gui.write(work / "control.json", control)
    hosted.gui.write(evidence / "installer-result.json", {
        "status": "PASS", "cleanup": True, "exit_status": 0, "elapsed_seconds": 5,
        "resource_details": MARKER,
    })
    count, cap, _ = hosted.STAGES[stage]
    row = _resource_row()

    def launch(work, directory, macro, lease, context, seconds):
        assert seconds == cap and macro.is_file()
        guard = directory / "guard"
        guard.mkdir()
        receipt = {
            "status": "failed" if fail else "completed", "process_exit": int(fail),
            "cleanup_proved": True, "failure_reason": "payload-nonzero" if fail else None,
            "error": MARKER,
        }
        if not fail:
            stamp = monotonic(), monotonic()
            sample = _sample(stamp)
            if stage == hosted.entry.DIAGNOSTIC_STAGE:
                sample = _sample(stamp, hosted.entry.DIAGNOSTIC_EXPECTED_HOST)
                sample["apply_diagnostic"] = diagnostic
            hosted.gui.write(directory / "sample.json", sample)
            prefix = "Unterminated progress" if bad_marker else ""
            (guard / "stdout").write_text(prefix + hosted.entry.SUCCESS + "\n")
            (guard / "measurements.jsonl").write_text(json.dumps(row) + "\n")
            receipt.update(
                deadline_cancellation_exit=5, limits=vars(hosted.guard.ValidationLimits(4096, cap)),
                host_memory_bytes_before={"MemAvailable": hosted.AVAILABLE_BEFORE_LAUNCH},
                before_cleanup=dict.fromkeys(row), after_cleanup=dict.fromkeys(row),
                kernel_limits={
                    "memory.max": str(4096 * 1024**2), "memory.high": str(4096 * 1024**2),
                    "memory.swap.max": "0", "cpu.max": "100000 100000", "pids.max": "128",
                },
            )
        hosted.gui.write(guard / "result.json", receipt)
        worker_error = f"{hosted.entry.FAILURE}RuntimeError,worker,123\n" if fail else ""
        (guard / "stderr").write_text(worker_error + MARKER)
        return receipt

    failed = fail or bad_marker
    bindings = {hosted.ENV_PREFIX + "INSTALL_OUTCOME": "success",
                hosted.ENV_PREFIX + "RUN_OUTCOME": "failure" if failed else "success",
                "XDG_RUNTIME_DIR": str(work)}
    for name in ("installer-intent.json", "display-start-intent.json"):
        (evidence / name).touch()
    with (
        patch.dict(os.environ, bindings),
        patch.object(hosted.guard, "acquire_validation_lease", return_value=nullcontext(None)),
        patch.object(hosted.guard, "_sample", return_value=row),
        patch.object(hosted.gui, "start_display"),
        patch.object(hosted.gui, "_display_group"),
        patch.object(hosted.gui, "display_cleanup", return_value={"cleanup": True}),
        patch.object(hosted.gui, "verify_runtime_deployment"),
        patch.object(hosted.installer, "cleanup", return_value={"cleanup": True}),
        patch.object(hosted, "_host_memory",
                     return_value={"MemAvailable": hosted.AVAILABLE_BEFORE_LAUNCH}),
        patch.object(hosted, "_host_pressure", return_value={"some": 0, "full": 0}),
        patch.object(hosted, "_guard_clearance", return_value=(True, True)),
        patch.object(hosted, "_launch_sample", side_effect=launch) as launcher,
    ):
        if failed:
            _reject(lambda: hosted._run(work, identity))
            launcher.assert_called_once()
        else:
            hosted._run(work, identity)
            assert launcher.call_count == count
        expected_status = "FAIL" if failed else "PASS"
        if diagnostic is not None:
            expected_status = diagnostic["status"]
        assert hosted._finalize(work, identity, control) == expected_status
    with tarfile.open(work / "evidence.tar") as archive:
        assert archive.getnames() == ["result.json"]
        raw = archive.extractfile("result.json").read()
    assert MARKER.encode() not in raw
    report = json.loads(raw)
    assert report["status"] == expected_status
    assert report["enters_measurement_series"] is (stage == "measure" and not failed)
    assert report["installer"]["cleanup"]
    assert report["final_process_cleanup"][0]["receipt_present"]
    if fail:
        assert report["assessment"]["process_guards"][0]["failure"] == "payload-nonzero"
        assert report["assessment"]["process_guards"][0]["startup_diagnostic"] == {
            "category": "unclassified", "macro_entry_marker": False,
        }
        assert report["assessment"]["process_guards"][0]["worker_failure"] == {
            "type": "RuntimeError", "component": "worker", "line": 123,
        }
        assert not report["assessment"]["samples"]
    elif bad_marker:
        assessment = report["assessment"]
        assert assessment["failure"] == "gui-sentinel" and not assessment["samples"]
        process = assessment["process_guards"][0]
        assert process["process_exit"] == 0
        assert process["sample_evidence"]["sample_file_present"] is True
        assert process["sample_evidence"]["exact_success_marker"] is False
    else:
        assert len(report["assessment"]["samples"]) == count
        assert all(row["sample_evidence"]["exact_success_marker"]
                   and row["sample_evidence"]["sample_file_present"]
                   for row in report["assessment"]["process_guards"])
        if stage == "measure":
            assert report["assessment"]["summary"]["warm_observation_count"] == 9
        else:
            assert "summary" not in report["assessment"]
        if diagnostic is not None:
            assert report["assessment"]["samples"][0]["apply_diagnostic"] == diagnostic


def main():
    _controls()
    _diagnostic_control()
    _hosted_viewport_handoff()
    _projection()
    _resources()
    with TemporaryDirectory(prefix="tt-phase9b6-offline-") as path:
        _display_handoff(Path(path))
        _diagnostic_display_deadline(Path(path) / "diagnostic-display")
        _startup_evidence(Path(path) / "startup")
        _sample_channel(Path(path) / "channel")
        for name, stage, fail in (
            ("readiness", "readiness", False), ("measure", "measure", False),
            ("first-failure", "measure", True),
        ):
            work = Path(path) / name
            work.mkdir()
            _exercise_run(work, stage, fail=fail)
        for diagnostic in (diagnostic_fixtures.initial_receipt(), diagnostic_fixtures.observed_receipt()):
            work = Path(path) / diagnostic["status"]
            work.mkdir()
            _exercise_run(work, hosted.entry.DIAGNOSTIC_STAGE, diagnostic=diagnostic)
        bad_marker = Path(path) / "bad-marker"
        bad_marker.mkdir()
        _exercise_run(bad_marker, "readiness", bad_marker=True)
    print("Hosted transition performance offline controls passed")


if __name__ == "__main__":
    main()
