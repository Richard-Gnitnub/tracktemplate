#!/usr/bin/env python3
"""Exercise the hosted Core Generate control and evidence path offline."""

from contextlib import ExitStack, nullcontext
import copy
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import tarfile
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools import hosted_core_generate_performance as hosted  # noqa: E402


COMMIT = "a" * 40
DIGEST = "b" * 64
MARKER = "/private/core-generate-user-data.FCStd"
IDENTITY = {"commit": COMMIT, "run_id": "42"}
FIXTURE = b"Synthetic FCStd data for the handoff test\n"
FIXTURE_DIGEST = sha256(FIXTURE).hexdigest()
CASES = ("fixture", "dxf", "svg", "stl", "step")
FORMAT_CASES = ("fixture", "dxf")
DXF_FAILURE_STAGES = (
    "route-load", "probe-setup", "format-controls", "verify-files",
    "probe-finish", "verify-probe",
)
PRIVATE_DIAGNOSTIC = f"Injected control failure for {MARKER}"
APP_KERNEL_LIMITS = {
    "memory.max": str(4096 * 1024**2),
    "memory.high": str(4096 * 1024**2),
    "memory.swap.max": "0",
    "cpu.max": "100000 100000",
    "pids.max": "128",
}
DISPLAY_KERNEL_LIMITS = {
    "memory.max": str(256 * 1024**2),
    "memory.high": str(256 * 1024**2),
    "memory.swap.max": "0",
    "cpu.max": "25000 100000",
    "pids.max": "16",
}


def _reject(operation, match=None):
    try:
        operation()
    except (ValueError, RuntimeError) as error:
        assert match is None or match in str(error), str(error)
        return
    raise AssertionError("Invalid evidence was accepted")


def _control(*, format_controls=False):
    return dict(
        copy.deepcopy(hosted._expected_control(
            COMMIT, format_controls=format_controls,
        )),
        owner_decision_sha256=DIGEST,
        source_review_sha256=DIGEST,
        preservation_sha256=DIGEST,
        ci_run_id="41",
    )


def _host_and_controls(parent):
    assert tuple(hosted.entry.ORDER) == CASES
    assert hosted.LIMITS["freecad_memory_mib"] == 4096
    assert hosted.LIMITS["freecad_seconds"] == 180
    assert hosted.LIMITS["display_seconds"] == 1000
    assert hosted.LIMITS["display_memory_mib"] == 256
    assert hosted.LIMITS["swap_bytes"] == 0
    assert hosted.LIMITS["job_minutes"] == 45
    assert hosted.LIMITS["install_seconds"] == 570
    assert hosted.HANDLING == {
        "public_evidence": "measurement-metadata-only",
        "retention_days": 30,
    }
    event = parent / "event.json"
    hosted.gui.write(event, {"repository": {"private": False}, "sender": MARKER})
    env = dict(
        hosted.shared.HOST_IDENTITY,
        GITHUB_REF=hosted.REF,
        GITHUB_WORKFLOW_REF=(
            f"{hosted.shared.REPOSITORY}/{hosted.WORKFLOW}@{hosted.REF}"
        ),
        GITHUB_SHA=COMMIT,
        GITHUB_RUN_ID=IDENTITY["run_id"],
        GITHUB_EVENT_PATH=str(event),
        RUNNER_TEMP=str(parent),
    )
    read_text = Path.read_text

    def ubuntu(path, *args, **kwargs):
        if path == Path("/etc/os-release"):
            return 'ID=ubuntu\nVERSION_ID="24.04"\n'
        return read_text(path, *args, **kwargs)

    with (
        patch.object(hosted.os, "getuid", return_value=1234),
        patch.object(hosted.os, "uname", return_value=SimpleNamespace(machine="x86_64")),
        patch.object(Path, "read_text", ubuntu),
        patch.object(hosted.subprocess, "check_output", return_value=COMMIT + "\n") as git,
    ):
        work, identity = hosted._host(env)
        assert work == parent / "l1-gui-42" and identity == IDENTITY
        git.assert_called_once_with(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True, timeout=5,
        )
        for change in (
            {"GITHUB_RUN_ATTEMPT": "2"},
            {"GITHUB_EVENT_NAME": "pull_request"},
            {"RUNNER_ENVIRONMENT": "self-hosted"},
            {"GITHUB_REF": "refs/heads/main"},
            {"GITHUB_WORKFLOW_REF": MARKER},
            {"GITHUB_SHA": "c" * 40},
            {"RUNNER_DEBUG": "1"},
            {"ACTIONS_STEP_DEBUG": "true"},
        ):
            _reject(lambda: hosted._host(dict(env, **change)))
        private_event = parent / "private-event.json"
        hosted.gui.write(private_event, {"repository": {"private": True}})
        _reject(lambda: hosted._host(dict(env, GITHUB_EVENT_PATH=str(private_event))),
                "Public repository")
        ui_ref = hosted.FORMAT_CONTROL_REF
        ui_env = dict(
            env, GITHUB_REF=ui_ref,
            GITHUB_WORKFLOW_REF=(
                f"{hosted.shared.REPOSITORY}/{hosted.WORKFLOW}@{ui_ref}"
            ),
        )
        assert hosted._host(ui_env) == (work, dict(identity, format_controls=True))
        _reject(lambda: hosted._host(dict(ui_env, GITHUB_WORKFLOW_REF=env["GITHUB_WORKFLOW_REF"])))

    control = _control()
    hosted.validate_control(control, **IDENTITY)
    ui_control = _control(format_controls=True)
    ui_identity = dict(IDENTITY, format_controls=True)
    assert ui_control["cases"] == list(FORMAT_CASES)
    assert ui_control["handling"] == hosted.FORMAT_CONTROL_HANDLING
    hosted.validate_control(ui_control, **ui_identity)
    _reject(lambda: hosted.validate_control(control, **ui_identity))
    _reject(lambda: hosted.validate_control(ui_control, **IDENTITY))
    for change in (
        {"execution_authorized": 1},
        {"schema_version": True},
        {"source_commit": "c" * 40},
        {"owner_decision_sha256": MARKER},
        {"source_review_sha256": "f" * 63},
        {"preservation_sha256": None},
        {"ci_run_id": IDENTITY["run_id"]},
        {"cases": list(reversed(CASES))},
        {"fixture_semantic_sha256": DIGEST},
        {"fixture_sources": {}},
        {"runtime": dict(hosted.RUNTIME, freecad_app_commit=DIGEST)},
        {"limits": dict(hosted.LIMITS, freecad_seconds=181)},
        {"handling": dict(hosted.HANDLING, retention_days=31)},
        {"raw_path": MARKER},
    ):
        _reject(lambda: hosted.validate_control(dict(control, **change), **IDENTITY))
    _reject(lambda: hosted.validate_control(control, commit=COMMIT, run_id="0"))
    available = {"MemAvailable": hosted.LIMITS["available_before_launch_bytes"]}
    with (
        patch.dict(os.environ, {hosted.ENV + "CONTROL": json.dumps(control)}),
        patch.object(hosted.shared, "_host_memory", return_value=available),
    ):
        hosted._prepare(work, identity)
    assert json.loads((work / "control.json").read_bytes()) == control
    assert all((work / folder).stat().st_mode & 0o777 == 0o700
               for folder in ("private", "evidence"))
    with patch.dict(os.environ, env, clear=True):
        install = hosted.installer._identity(
            work, script=hosted.shared.INSTALL_SCRIPT,
        )
    assert install["run_id"] == int(IDENTITY["run_id"])
    assert install["source_commit"] == COMMIT
    assert install["runtime_seconds"] == hosted.LIMITS["install_seconds"]
    assert install["command"] == ["/bin/bash", str(work / "installer.sh")]


def _sample(case):
    sample = {
        "case": case,
        "fixture_sha256": FIXTURE_DIGEST,
        "runtime_exact_match": True,
        "renderer": dict(hosted.RENDERER),
        "remaining_documents": 0,
        "runtime_private": MARKER,
    }
    if case == "fixture":
        return dict(
            sample, fixture_bytes=len(FIXTURE),
            fixture_semantic_sha256=hosted.entry.FIXTURE_SEMANTIC_SHA256,
        )
    files = sorted(hosted.baseline.payload_filenames(case))
    sample["probe"] = {
        "schema_version": 1,
        "profile_id": hosted.baseline.FORMAT_PROFILE,
        "export_format": case,
        "host_profile_id": hosted.entry.HOST_PROFILE_ID,
        "status": "completed",
        "sentinel": hosted.baseline.FORMAT_SENTINEL,
        "checks": {
            key: True for key in hosted.baseline.CHECKS
            if key != "repeated_contract_equal"
        },
        "actions": [{
            "label": "first-generate",
            "status": "completed",
            "previous_outputs_preserved": True,
            "objects_before": 9,
            "objects_after": 9,
            "wall_ms": 21.0,
            "process_cpu_ms": 13.25,
            "rss_before_mb": 40.0,
            "rss_after_mb": 50.0,
            "payload_files": files,
            "payload_count": len(files),
            "output_dir": MARKER,
            "output_contract_sha256": DIGEST,
            "logical_output_sha256": DIGEST,
            "export_metrics_sha256": DIGEST,
            "document_semantic_sha256": DIGEST,
            "dependency_manifest": {
                "sha256": DIGEST,
                "canonical_model_sha256": DIGEST,
                "generator_source_sha256": DIGEST,
                "artifact_count": len(files),
                "dependency_count": 10,
                "schema_and_actual_hashes_verified": True,
                "project_clearance_refused": True,
                "path": MARKER,
            },
        }],
    }
    return sample


def _projection():
    fixture = _sample("fixture")
    assert hosted._project(fixture, "fixture", None) == {
        key: value for key, value in fixture.items() if key != "runtime_private"
    }
    for invalid in (
        {"fixture_bytes": 0},
        {"fixture_bytes": True},
        {"fixture_bytes": 8 * 1024**2 + 1},
        {"fixture_semantic_sha256": DIGEST},
        {"fixture_sha256": MARKER},
    ):
        _reject(lambda: hosted._project(dict(fixture, **invalid), "fixture", None))

    counts = {"dxf": 5, "svg": 5, "stl": 1, "step": 2}
    for case, count in counts.items():
        sample = _sample(case)
        result = hosted._project(sample, case, FIXTURE_DIGEST)
        assert set(result) == {
            "case", "fixture_sha256", "runtime_exact_match", "renderer",
            "remaining_documents", "metrics", "payload_files", "payload_count",
            "dependency_count", "checks", "logical_output_sha256",
            "geometry_metrics_sha256", "document_semantic_sha256",
            "dependency_manifest_sha256", "canonical_model_sha256",
            "generator_source_sha256",
        }
        assert result["payload_count"] == count
        assert all(Path(name).suffix == "." + case for name in result["payload_files"])
        assert result["metrics"]["wall_ms"] == 21.0 and MARKER not in json.dumps(result)
        for invalid in (
            {"remaining_documents": False},
            {"remaining_documents": 1},
            {"runtime_exact_match": 1},
            {"renderer": dict(hosted.RENDERER, file=MARKER)},
            {"fixture_sha256": DIGEST},
        ):
            _reject(lambda: hosted._project(dict(sample, **invalid), case, FIXTURE_DIGEST))
        for invalid in (
            {"objects_after": 8},
            {"wall_ms": True},
            {"wall_ms": float("inf")},
            {"process_cpu_ms": -1},
            {"logical_output_sha256": MARKER},
            {"payload_count": float(count)},
            {"payload_files": [MARKER] * count},
        ):
            wrong = copy.deepcopy(sample)
            wrong["probe"]["actions"][0].update(invalid)
            _reject(lambda: hosted._project(wrong, case, FIXTURE_DIGEST))
        for invalid in (
            {"artifact_count": float(count)},
            {"dependency_count": 9},
            {"dependency_count": 10.0},
            {"sha256": MARKER},
            {"schema_and_actual_hashes_verified": False},
        ):
            wrong = copy.deepcopy(sample)
            wrong["probe"]["actions"][0]["dependency_manifest"].update(invalid)
            _reject(lambda: hosted._project(wrong, case, FIXTURE_DIGEST))


def _format_projection():
    raw = _sample("dxf")
    flags = dict.fromkeys(hosted.entry.FORMAT_CONTROL_CHECKS, True)
    raw["probe"]["format_controls"] = flags
    projected = hosted._project(raw, "dxf", FIXTURE_DIGEST, format_controls=True)
    assert projected["format_controls"] == flags
    assert "metrics" not in projected and MARKER not in json.dumps(projected)
    check = "fresh_none_selected"
    for wrong in (None, {}, dict(flags, **{check: False}),
                  dict(flags, extra=MARKER), dict(flags, **{check: 1})):
        raw["probe"]["format_controls"] = wrong
        _reject(lambda: hosted._project(
            raw, "dxf", FIXTURE_DIGEST, format_controls=True,
        ))


def _resource_row():
    return {
        "memory.current": "5",
        "memory.peak": "10",
        "memory.swap.current": "0",
        "memory.events": "high 0\nmax 0\noom 0\noom_kill 0",
        "memory.pressure": (
            "some avg10=0.00 avg60=0.00 avg300=0.00 total=0\n"
            "full avg10=0.00 avg60=0.00 avg300=0.00 total=0"
        ),
        "cpu.stat": "usage_usec 25",
        "pids.current": "1",
        "cgroup.events": "populated 1",
        "cgroup.procs": "1234",
    }


def _diagnostic_allowlist(guard):
    stderr = guard / "stderr"
    assert hosted._worker_diagnostic(guard, format_controls=True) is None

    def write_diagnostic(*stages):
        stderr.write_text("".join(
            hosted.entry.FAILURE + stage + "\n" for stage in stages
        ))

    for stage in DXF_FAILURE_STAGES:
        write_diagnostic(stage)
        assert hosted._worker_diagnostic(guard, format_controls=True) == stage
        assert hosted._worker_diagnostic(guard) is None

    write_diagnostic("generate")
    assert hosted._worker_diagnostic(guard) == "generate"
    assert hosted._worker_diagnostic(guard, format_controls=True) == "generate"
    for stages in (("outside-scope",), ("format-controls", "format-controls"),
                   ("format-controls", "outside-scope"),
                   ("generate", "outside-scope")):
        write_diagnostic(*stages)
        for format_controls in (False, True):
            assert hosted._worker_diagnostic(
                guard, format_controls=format_controls,
            ) is None


def _exercise_run(work, *, fault=None, format_controls=False, fault_case="svg"):
    """Stub system boundaries and exercise real stage, guard and tar checks."""
    work.mkdir()
    evidence = work / "evidence"
    evidence.mkdir()
    (work / "private").mkdir()
    control = _control(format_controls=format_controls)
    identity = dict(IDENTITY, format_controls=True) if format_controls else IDENTITY
    order = FORMAT_CASES if format_controls else CASES
    hosted.gui.write(work / "control.json", control)
    hosted.gui.write(evidence / "installer-result.json", {
        "status": "PASS", "cleanup": True, "exit_status": 0, "elapsed_seconds": 5,
        "path": MARKER, "resources": {"memory_peak_bytes": 25, "raw_path": MARKER},
    })
    for name in ("installer-intent.json", "display-start-intent.json"):
        (evidence / name).touch()
    seen = []
    resource = _resource_row()
    available = {"MemAvailable": hosted.LIMITS["available_before_launch_bytes"]}

    def launch(run, directory, macro, _lease, _context, seconds):
        case = directory.name
        assert run == work and case == order[len(seen)]
        seen.append(case)
        assert seconds == 180 and macro.is_file()
        config = json.loads((directory / "config.json").read_bytes())
        assert config == {
            "schema_version": 1, "scope_id": control["scope_id"],
            "source_commit": COMMIT, "run_id": IDENTITY["run_id"], "case": case,
            "fixture_sha256": None if case == "fixture" else FIXTURE_DIGEST,
        }
        if case == "fixture":
            assert not (directory / "input.FCStd").exists()
            (directory / "output/fixture.FCStd").write_bytes(FIXTURE)
        else:
            assert (directory / "input.FCStd").read_bytes() == FIXTURE
        guard = directory / "guard"
        guard.mkdir()
        nonzero = fault == "guard" and case == fault_case
        bad_marker = fault == "sentinel" and case == fault_case
        diagnostic_fault = fault == "diagnostic" and case == fault_case
        receipt = {
            "status": "failed" if nonzero else "completed",
            "process_exit": int(nonzero),
            "cleanup_proved": True,
            "failure_reason": "payload-nonzero" if nonzero else None,
            "deadline_cancellation_exit": 0,
            "limits": vars(hosted.guard.ValidationLimits(4096, seconds)),
            "host_memory_bytes_before": available,
            "before_cleanup": dict.fromkeys(resource),
            "after_cleanup": dict.fromkeys(resource),
            "kernel_limits": APP_KERNEL_LIMITS,
            "raw_error": MARKER,
        }
        hosted.gui.write(guard / "result.json", receipt)
        observation = resource
        if fault == "resources" and case == fault_case:
            observation = dict(resource, **{"memory.swap.current": "1"})
        (guard / "measurements.jsonl").write_text(json.dumps(observation) + "\n")
        if not (nonzero or diagnostic_fault):
            sample = _sample(case)
            if format_controls and case == "dxf":
                sample["probe"]["format_controls"] = dict.fromkeys(
                    hosted.entry.FORMAT_CONTROL_CHECKS, True,
                )
            hosted.gui.write(directory / "sample.json", sample)
        marker = (
            "" if bad_marker or nonzero or diagnostic_fault
            else hosted.entry.SUCCESS + "\n"
        )
        (guard / "stdout").write_text(hosted.shared.MACRO_ENTERED + "\n" + marker)
        (guard / "stderr").write_text(
            "TRACKTEMPLATE_CORE_GENERATE_SAMPLE_ERROR=generate\n" + MARKER
            if nonzero or bad_marker else MARKER
        )
        if diagnostic_fault:
            injected = ValueError(PRIVATE_DIAGNOSTIC)
            try:
                with hosted.entry._sample_step(
                    "generate", progress={"phase": "format-controls"},
                ):
                    raise injected
            except hosted.entry.SampleFailure as error:
                assert error.__cause__ is injected
                assert str(error) == "format-controls"
                (guard / "stderr").write_text(
                    hosted.entry.FAILURE + str(error) + "\n" + repr(injected),
                )
            else:
                raise AssertionError("Injected worker error was lost")
        return receipt

    def clearance(directory, _receipt):
        final = directory.name == "final-check"
        return (not (final and directory.parent.name == "stl" and fault == "cleanup"),
                True)

    stops = fault in ("guard", "resources", "sentinel", "diagnostic")
    bindings = {
        hosted.ENV + "INSTALL_OUTCOME": "success",
        hosted.ENV + "RUN_OUTCOME": "failure" if stops else "success",
        "XDG_RUNTIME_DIR": str(work),
    }
    with ExitStack() as stack:
        stack.enter_context(patch.dict(os.environ, bindings))
        for owner, name, value in (
            (hosted.guard, "acquire_validation_lease", nullcontext(None)),
            (hosted.guard, "_sample", resource),
            (hosted.gui, "start_display", object()),
            (hosted.gui, "_display_group", object()),
            (hosted.gui, "display_cleanup", {"cleanup": True}),
            (hosted.gui, "display_kernel_limits", DISPLAY_KERNEL_LIMITS),
            (hosted.gui, "verify_runtime_deployment", None),
            (hosted.installer, "cleanup", {"cleanup": True}),
            (hosted.shared, "_host_memory", available),
            (hosted.shared, "_host_description", {"runner_arch": "X64"}),
            (hosted, "_prove_output_filesystem", None),
        ):
            stack.enter_context(patch.object(owner, name, return_value=value))
        stack.enter_context(patch.object(hosted.shared, "_launch_sample", side_effect=launch))
        stack.enter_context(patch.object(hosted.shared, "_guard_clearance", side_effect=clearance))
        if stops:
            _reject(lambda: hosted._run(work, identity))
        else:
            hosted._run(work, identity)
        assert hosted._finalize(work, identity) == ("FAIL" if fault else "PASS")

    with tarfile.open(work / "evidence.tar") as archive:
        assert archive.getnames() == ["result.json"]
        raw = archive.extractfile("result.json").read()
    assert MARKER.encode() not in raw
    assert PRIVATE_DIAGNOSTIC.encode() not in raw
    assert b"ValueError" not in raw
    report = json.loads(raw)
    assert report["status"] == ("FAIL" if fault else "PASS")
    assert report["assessment"]["display_cleanup"] and report["installer_cleanup"]
    assert report["installer"]["resources"] == {"memory_peak_bytes": 25}
    assert report["control_sha256"] == hosted.gui.digest(work / "control.json")
    assert report["scope_id"] == control["scope_id"]
    assert report["handling"] == control["handling"]
    expected = order[:order.index(fault_case) + 1] if stops else order
    assert tuple(seen) == expected
    assessment = report["assessment"]
    assert assessment["output_ext4_no_replace"]
    assert [row["case"] for row in assessment["samples"]] == list(
        expected[:-1] if stops else expected,
    )
    assert [row["case"] for row in report["final_process_cleanup"]] == seen
    if format_controls and not stops:
        dxf = assessment["samples"][1]
        assert dxf["format_controls"] == dict.fromkeys(
            hosted.entry.FORMAT_CONTROL_CHECKS, True,
        )
        assert "metrics" not in dxf
    if stops:
        assert assessment["active_case"] == fault_case
        failed = assessment["process_guards"][-1]
        assert failed["case"] == fault_case
        if fault == "guard":
            assert assessment["failure"] == "guard"
            assert failed["process_exit"] == 1 and failed["failure"] == "payload-nonzero"
            assert failed["worker_failure"] == "generate"
        elif fault == "resources":
            assert assessment["failure"] == "guard" and failed["process_exit"] == 0
            assert "resources" not in failed
        else:
            assert assessment["failure"] == "gui-sentinel" and failed["process_exit"] == 0
            if fault == "diagnostic":
                expected_stage = (
                    "format-controls" if format_controls and fault_case == "dxf"
                    else None
                )
                assert failed["worker_failure"] == expected_stage
                assert not (work / "private" / fault_case / "sample.json").exists()
            else:
                assert failed["worker_failure"] == "generate"
        assert all(not (work / "private" / later).exists()
                   for later in CASES if later not in expected)
    elif fault == "cleanup":
        assert assessment["status"] == "PASS"
        stl = report["final_process_cleanup"][3]
        assert stl["case"] == "stl" and stl["deadline_clear"] is False
    else:
        assert assessment["status"] == "PASS"
    if fault != "cleanup":
        assert all(row["cleanup"] and row["deadline_clear"] and row["process_clear"]
                   for row in report["final_process_cleanup"])


def main():
    _projection()
    _format_projection()
    with TemporaryDirectory() as temporary:
        parent = Path(temporary).resolve()
        _host_and_controls(parent)
        _diagnostic_allowlist(parent)
        for fault in (None, "guard", "resources", "sentinel", "cleanup"):
            _exercise_run(parent / (fault or "pass"), fault=fault)
        _exercise_run(parent / "format-controls", format_controls=True)
        _exercise_run(parent / "diagnostic", fault="diagnostic",
                      format_controls=True, fault_case="dxf")
        _exercise_run(parent / "fixture-diagnostic", fault="diagnostic",
                      format_controls=True, fault_case="fixture")
    print("Hosted Core Generate performance validation passed")


if __name__ == "__main__":
    main()
