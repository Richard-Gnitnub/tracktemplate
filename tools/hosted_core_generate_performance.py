#!/usr/bin/env python3
"""Run one fixture and four serial Core Generate cases on scoped GitHub Actions."""

import argparse
import errno
import io
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tests import hosted_core_generate_gui_sample as entry  # noqa: E402
from tools import core_generate_baseline as baseline  # noqa: E402
from tools import freecad_validation_guard as guard  # noqa: E402
from tools import hosted_l1_gui_install as installer  # noqa: E402
from tools import hosted_transition_performance as shared  # noqa: E402
from tracktemplate.adapters.export.core_layout_set import (  # noqa: E402
    _rename_noreplace,
    _require_ext4,
)

gui = shared.gui
require = gui.require
REF = "refs/heads/codex/core-generate-performance"
FORMAT_CONTROL_REF = "refs/heads/codex/core-generate-format-controls"
WORKFLOW = ".github/workflows/core-generate-performance.yml"
ENV = "TRACKTEMPLATE_CORE_GENERATE_"
LIMITS = dict(shared.LIMITS, freecad_seconds=180, display_seconds=1000)
RUNTIME = dict(shared.RUNTIME, profile_id=entry.HOST_PROFILE_ID)
HANDLING = dict(shared.HANDLING)
FORMAT_CONTROL_HANDLING = {
    "public_evidence": "format-controls-metadata-only",
    "retention_days": HANDLING["retention_days"],
}
RENDERER = {"platform": "xcb", "driver": "llvmpipe", "view_context_valid": True}
FIXTURE_SOURCES = {
    "AdvancedTurnout.FCMacro":
        "51dc8cc1b3803b870649cb6292fbb1ae6bfbd5dc10733c1e5611892cdaa4e088",
    "tools/freecad_bridge/probes/load_b14.py":
        "13ddd8f728a406f13609582f9e89039e5f4777e3a04765503d70eb2c3adb9336",
    "tools/freecad_bridge/probes/build_b14_default_base.py":
        "bdf0aa3e708477af142f5b74dac8d0aa97e099923089d9eedc948c5ec4d11afa",
    "tools/freecad_bridge/b14_recipe.py":
        "666ae2faec17f5fee7ae3f56d650a2468ebf5567d1046d8ba9d46bed85dbcb28",
    "tools/freecad_bridge/ordinary_track_recipe.py":
        "2745211008d7868e8798e4896a3344d0a284a5625a8a5bd28d934a79d2da3f3d",
}
RECEIPT_ERRORS = (OSError, ValueError, TypeError, KeyError, RuntimeError,
                  subprocess.SubprocessError)


def _scope(format_controls):
    if format_controls:
        return entry.FORMAT_CONTROL_SCOPE_ID, entry.FORMAT_CONTROL_ORDER
    return entry.SCOPE_ID, entry.ORDER


def _expected_control(commit, *, format_controls=False):
    scope_id, order = _scope(format_controls)
    return {
        "schema_version": 1, "scope_id": scope_id,
        "source_commit": commit, "execution_authorized": True,
        "cases": list(order), "fixture_sources": FIXTURE_SOURCES,
        "fixture_semantic_sha256": entry.FIXTURE_SEMANTIC_SHA256,
        "runtime": RUNTIME, "limits": LIMITS,
        "handling": FORMAT_CONTROL_HANDLING if format_controls else HANDLING,
    }


def validate_control(control, *, commit, run_id, format_controls=False):
    """Require exact first-attempt scope with independent review and CI receipts."""
    require(shared._sha(commit, 40) and shared._id(run_id),
            "Hosted identity differs")
    expected = _expected_control(commit, format_controls=format_controls)
    hashes = {"owner_decision_sha256", "source_review_sha256",
              "preservation_sha256"}
    require(shared._matches(control, expected)
            and control.keys() == expected.keys() | hashes | {"ci_run_id"}
            and all(shared._sha(control[name]) for name in hashes)
            and shared._id(control["ci_run_id"]) and control["ci_run_id"] != run_id,
            "Exact reviewed Core Generate control required")


def _host(environ):
    is_format_control = environ.get("GITHUB_REF") == FORMAT_CONTROL_REF
    ref = FORMAT_CONTROL_REF if is_format_control else REF
    expected = dict(shared.HOST_IDENTITY, GITHUB_REF=ref)
    expected["GITHUB_WORKFLOW_REF"] = (
        f"{shared.REPOSITORY}/{WORKFLOW}@{ref}"
    )
    require(os.getuid() != 0 and os.uname().machine == "x86_64"
            and all(environ.get(key) == value for key, value in expected.items())
            and not any(environ.get(name, "").lower() in ("1", "true") for name in (
                "RUNNER_DEBUG", "ACTIONS_STEP_DEBUG", "ACTIONS_RUNNER_DEBUG",
            )), "First-attempt GitHub-hosted Core Generate job required")
    release = Path("/etc/os-release").read_text()
    require(re.search(r"^ID=ubuntu$", release, re.MULTILINE)
            and re.search(r'^VERSION_ID="24\.04"$', release, re.MULTILINE),
            "Ubuntu 24.04 required")
    event = shared._read_json(Path(environ["GITHUB_EVENT_PATH"]))
    require(event["repository"]["private"] is False, "Public repository required")
    commit = environ["GITHUB_SHA"]
    require(commit == subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True, timeout=5,
    ).strip() and shared._sha(commit, 40), "Execution commit differs")
    run_id = environ["GITHUB_RUN_ID"]
    parent = Path(environ["RUNNER_TEMP"])
    require(shared._id(run_id) and parent.is_absolute()
            and parent.resolve(strict=True) == parent, "Invalid runner identity")
    identity = {"commit": commit, "run_id": run_id}
    if is_format_control:
        identity["format_controls"] = True
    return parent / ("l1-gui-" + run_id), identity


def _prepare(work, identity):
    control = json.loads(os.environ[ENV + "CONTROL"])
    validate_control(control, **identity)
    require(shared._host_memory()["MemAvailable"]
            >= LIMITS["available_before_launch_bytes"], "Memory reserve missing")
    require(all(gui.digest(ROOT / name) == digest
                for name, digest in FIXTURE_SOURCES.items()), "Fixture sources differ")
    work.mkdir(mode=0o700)
    for name in ("private", "evidence"):
        (work / name).mkdir(mode=0o700)
    gui.write(work / "control.json", control)


def _prove_output_filesystem(parent):
    """Exercise the actual filesystem and no-replace operation on owned paths."""
    with tempfile.TemporaryDirectory(prefix="publication-check-", dir=parent) as folder:
        path = Path(folder)
        with_source = path / "source"
        destination = path / "destination"
        with_source.mkdir()
        destination.mkdir()
        descriptor = os.open(path, os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC)
        try:
            _require_ext4(descriptor)
            original = with_source.stat().st_ino, destination.stat().st_ino
            try:
                _rename_noreplace(descriptor, "source", "destination")
            except OSError as error:
                require(error.errno == errno.EEXIST, "No-replace check failed")
            else:
                raise RuntimeError("Publication replaced an existing path")
            require(original == (with_source.stat().st_ino, destination.stat().st_ino),
                    "No-replace changed an existing path")
            destination.rmdir()
            _rename_noreplace(descriptor, "source", "destination")
            require(destination.stat().st_ino == original[0] and not with_source.exists(),
                    "Publication did not preserve the source inode")
        finally:
            os.close(descriptor)


def _sample_config(directory, identity, case, fixture_digest, fixture):
    directory.mkdir(mode=0o700)
    output = directory / "output"
    output.mkdir(mode=0o700)
    if case != "fixture":
        require(fixture.is_file() and not fixture.is_symlink()
                and gui.digest(fixture) == fixture_digest, "Saved fixture differs")
        copied = directory / "input.FCStd"
        shutil.copyfile(fixture, copied)
        require(gui.digest(copied) == fixture_digest, "Fixture copy differs")
    config = directory / "config.json"
    scope_id, _ = _scope(identity.get("format_controls", False))
    gui.write(config, {
        "schema_version": 1, "scope_id": scope_id,
        "source_commit": identity["commit"], "run_id": identity["run_id"],
        "case": case, "fixture_sha256": fixture_digest,
    })
    macro = directory / "sample.FCMacro"
    macro.write_text(
        "import sys\n"
        f"print('\\n' + {shared.MACRO_ENTERED!r}, flush=True)\n"
        f"sys.path.insert(0, {str(ROOT)!r})\n"
        "from tests import hosted_core_generate_gui_sample as sample\n"
        f"sample.start({str(config)!r}, {gui.digest(config)!r})\n",
        encoding="utf-8",
    )
    return macro


def _project(raw, case, fixture_digest, *, format_controls=False):
    """Publish only the exact shape and typed values permitted by owner scope."""
    require(shared._matches(raw, {
        "case": case, "runtime_exact_match": True,
        "renderer": RENDERER, "remaining_documents": 0,
    }) and shared._sha(raw.get("fixture_sha256")), "Worker receipt differs")
    result = {name: raw[name] for name in (
        "case", "fixture_sha256", "runtime_exact_match", "renderer",
        "remaining_documents",
    )}
    if case == "fixture":
        require(raw.get("fixture_semantic_sha256") == entry.FIXTURE_SEMANTIC_SHA256
                and type(raw.get("fixture_bytes")) is int
                and 0 < raw["fixture_bytes"] <= 8 * 1024**2, "Fixture receipt differs")
        return dict(result, fixture_semantic_sha256=entry.FIXTURE_SEMANTIC_SHA256,
                    fixture_bytes=raw["fixture_bytes"])
    require(raw["fixture_sha256"] == fixture_digest, "Input fixture identity differs")
    probe = baseline.validate_probe(raw.get("probe"), export_format=case)
    require(probe["host_profile_id"] == entry.HOST_PROFILE_ID,
            "Probe scope differs")
    action, = probe["actions"]
    require(action["objects_before"] == action["objects_after"] == 9,
            "Core document object count differs")
    witness = action["dependency_manifest"]
    hashes = {"logical_output_sha256": action.get("logical_output_sha256"),
              "geometry_metrics_sha256": action.get("export_metrics_sha256"),
              "document_semantic_sha256": action.get("document_semantic_sha256"),
              "dependency_manifest_sha256": witness.get("sha256"),
              "canonical_model_sha256": witness.get("canonical_model_sha256"),
              "generator_source_sha256": witness.get("generator_source_sha256")}
    require(all(shared._sha(value) for value in hashes.values())
            and type(witness.get("dependency_count")) is int
            and witness["dependency_count"] == 10, "Manifest or output proof differs")
    metrics = {key: action[key] for key in (
        "wall_ms", "process_cpu_ms", "rss_before_mb", "rss_after_mb",
        "objects_before", "objects_after",
    )}
    checks = {key: True for key in sorted(probe["checks"])}
    if format_controls:
        controls = probe.get("format_controls")
        require(type(controls) is dict
                and controls.keys() == entry.FORMAT_CONTROL_CHECKS
                and all(value is True for value in controls.values()),
                "Core Generate format control evidence differs")
        result["format_controls"] = controls
    else:
        result["metrics"] = metrics
    return dict(result, payload_files=action["payload_files"],
                payload_count=action["payload_count"], dependency_count=10,
                checks=checks, **hashes)


def _worker_diagnostic(directory, *, format_controls=False):
    log = shared._bounded_log(directory / "stderr").decode("utf-8", "replace")
    matches = [
        line.removeprefix(entry.FAILURE) for line in log.splitlines()
        if line.startswith(entry.FAILURE)
    ]
    if len(matches) != 1:
        return None
    phase = matches[0]
    if phase in entry.SAMPLE_FAILURE_PHASES or (
        format_controls and phase in entry.FORMAT_CONTROL_FAILURE_PHASES
    ):
        return phase
    return None


def _complete_guard(receipt, directory, row, *, format_controls=False):
    deadline_clear, process_clear = shared._guard_clearance(directory, receipt)
    failure = receipt.get("failure_reason")
    row.update(
        process_exit=receipt["process_exit"]
        if type(receipt["process_exit"]) is int else None,
        cleanup=receipt.get("cleanup_proved") is True,
        deadline_clear=deadline_clear, process_clear=process_clear,
        failure=failure if failure in shared.GUARD_FAILURES else (
            "other" if failure else None
        ),
    )
    if receipt.get("status") != "completed":
        row["startup"] = shared._startup_diagnostic(directory / "guard")
        row["worker_failure"] = _worker_diagnostic(
            directory / "guard", format_controls=format_controls,
        )
    shared._verify_guard(receipt, LIMITS["freecad_seconds"], deadline_clear=deadline_clear)
    require(process_clear, "FreeCAD process cleanup unproved")
    with (directory / "guard/measurements.jsonl").open() as stream:
        rows = [json.loads(line) for line in stream]
    terminal = tuple(receipt[key] for key in ("before_cleanup", "after_cleanup"))
    row["resources"] = shared._resource_summary(rows, 4096, 128, final=terminal)
    row["kernel_limits"] = receipt["kernel_limits"]


def _run(work, identity):
    format_controls = identity.get("format_controls", False)
    _, order = _scope(format_controls)
    assessment = {
        "status": "FAIL", "failure": "installer", "active_case": None,
        "samples": [], "process_guards": [], "display_cleanup": False,
    }
    try:
        installed = shared._read_json(work / "evidence/installer-result.json")
        require(installed.get("status") == "PASS" and installed.get("cleanup") is True,
                "Installation and cleanup unproved")
        assessment["failure"] = "output-filesystem"
        _prove_output_filesystem(work / "private")
        assessment["output_ext4_no_replace"] = True
        assessment["failure"] = "display-start"
        runtime = Path(os.environ["XDG_RUNTIME_DIR"])
        display_deadline = time.monotonic() + LIMITS["display_seconds"]
        with guard.acquire_validation_lease(runtime) as lease:
            try:
                display = gui.start_display(work, timeout_seconds=LIMITS["display_seconds"])
                group = gui._display_group(display)
                display_rows = [guard._sample(group)]

                def observe(delay):
                    display_rows.append(guard._sample(group))
                    time.sleep(delay)

                context = guard.GuardContext(runtime_dir=runtime, sleep=observe)
                fixture = work / "private/fixture/output/fixture.FCStd"
                fixture_digest = None
                for case in order:
                    assessment.update(active_case=case, failure="runtime-deployment")
                    gui.verify_runtime_deployment(
                        RUNTIME["freecad_app_commit"], RUNTIME["kde_runtime_commit"],
                    )
                    assessment["failure"] = "sample-setup"
                    directory = work / "private" / case
                    macro = _sample_config(directory, identity, case, fixture_digest, fixture)
                    memory = shared._host_memory()
                    require(memory["MemAvailable"] >= LIMITS["available_before_launch_bytes"],
                            "Memory reserve missing before sample")
                    seconds = LIMITS["freecad_seconds"]
                    require(time.monotonic() + seconds + 10 <= display_deadline,
                            "Display deadline cannot contain sample")
                    row = {"case": case, "host_memory_bytes": memory}
                    assessment["process_guards"].append(row)
                    assessment["failure"] = "guard"
                    started = time.monotonic()
                    receipt = shared._launch_sample(
                        work, directory, macro, lease, context, seconds,
                    )
                    row["guard_wall_seconds"] = time.monotonic() - started
                    dxf_controls = format_controls and case == "dxf"
                    _complete_guard(
                        receipt, directory, row, format_controls=dxf_controls,
                    )
                    assessment["failure"] = "gui-sentinel"
                    log = shared._bounded_log(directory / "guard/stdout")
                    if log.splitlines().count(entry.SUCCESS.encode()) != 1:
                        row["worker_failure"] = _worker_diagnostic(
                            directory / "guard", format_controls=dxf_controls,
                        )
                        raise RuntimeError("GUI success sentinel absent")
                    assessment["failure"] = "gui-evidence"
                    sample = _project(
                        shared._read_json(directory / "sample.json"),
                        case, fixture_digest, format_controls=format_controls,
                    )
                    if case == "fixture":
                        require(fixture.is_file() and not fixture.is_symlink()
                                and fixture.stat().st_size == sample["fixture_bytes"]
                                and gui.digest(fixture) == sample["fixture_sha256"],
                                "Saved fixture SHA-256 or size differs")
                        fixture_digest = sample["fixture_sha256"]
                    assessment["samples"].append(sample)
                assessment["failure"] = "display-resources"
                display_rows.append(guard._sample(group))
                gui.assess_display(display_rows)
                assessment["display_resources"] = shared._resource_summary(
                    display_rows, 256, 16,
                )
                assessment["display_kernel_limits"] = gui.display_kernel_limits()
                assessment["failure"] = "display-cleanup"
            finally:
                assessment["display_cleanup"] = gui.display_cleanup(work)["cleanup"] is True
            require(assessment["display_cleanup"], "Display cleanup unproved")
        assessment.update(status="PASS", failure=None, active_case=None)
    finally:
        gui.write(work / "evidence/assessment.json", assessment)


def _cleanup_result(work, assessment, *, format_controls=False):
    records = {row["case"]: row for row in (assessment or {}).get("process_guards", [])}
    final = []
    _, order = _scope(format_controls)
    for case in order:
        directory = work / "private" / case
        if not (directory / "guard").exists():
            continue
        try:
            original = shared._read_json(directory / "guard/result.json")
            folder = directory / "final-check"
            folder.mkdir(mode=0o700)
            deadline, process = shared._guard_clearance(folder, original)
            clean = records.get(case, {}).get("cleanup") is True
            clean = clean and original.get("cleanup_proved") is True
        except RECEIPT_ERRORS:
            clean = deadline = process = False
        final.append({"case": case, "cleanup": clean,
                      "deadline_clear": deadline, "process_clear": process})
    return final


def _seal(work, report):
    data = (json.dumps(report, sort_keys=True, allow_nan=False) + "\n").encode()
    require(len(data) <= 1024**2, "Metadata exceeds scope")
    with tarfile.open(work / "evidence.tar", "x") as archive:
        member = tarfile.TarInfo("result.json")
        member.size, member.mode = len(data), 0o600
        archive.addfile(member, io.BytesIO(data))


def _finalize(work, identity):
    format_controls = identity.get("format_controls", False)
    scope_id, order = _scope(format_controls)
    install_step, run_step = (os.environ[ENV + key + "_OUTCOME"]
                              for key in ("INSTALL", "RUN"))
    require(install_step in shared.STATES and run_step in shared.STATES,
            "Invalid stage outcomes")
    evidence = work / "evidence"
    attempted = (evidence / "installer-intent.json").exists()
    displayed = (evidence / "display-start-intent.json").exists()
    try:
        install_clean = not attempted or installer.cleanup(
            work, script=shared.INSTALL_SCRIPT,
        )["cleanup"] is True
    except RECEIPT_ERRORS:
        install_clean = False
    try:
        display_clean = not displayed or gui.display_cleanup(work)["cleanup"] is True
    except RECEIPT_ERRORS:
        display_clean = False
    installed = shared._installer_summary(evidence)
    path = evidence / "assessment.json"
    assessment = shared._read_json(path) if path.exists() else None
    final = _cleanup_result(work, assessment, format_controls=format_controls)
    passed = (install_step == run_step == "success" and attempted and displayed
              and install_clean and display_clean and installed is not None
              and installed["status"] == "PASS" and assessment is not None
              and assessment["status"] == "PASS" and assessment["display_cleanup"]
              and [row["case"] for row in assessment["samples"]] == list(order)
              and [row["case"] for row in assessment["process_guards"]] == list(order)
              and [row["case"] for row in final] == list(order)
              and all(all(row[key] for key in (
                  "cleanup", "deadline_clear", "process_clear",
              )) for row in final))
    report = {
        "schema_version": 1, "scope_id": scope_id, "attempt": 1,
        "source_commit": identity["commit"], "run_id": identity["run_id"],
        "status": "PASS" if passed else "FAIL", "runtime": RUNTIME,
        "cases": list(order), "limits": LIMITS,
        "handling": FORMAT_CONTROL_HANDLING if format_controls else HANDLING,
        "control_sha256": gui.digest(work / "control.json"),
        "host": shared._host_description(), "install_step": install_step,
        "run_step": run_step, "installer": installed,
        "installer_cleanup": install_clean, "display_cleanup": display_clean,
        "final_process_cleanup": final, "assessment": assessment,
    }
    _seal(work, report)
    return report["status"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=(
        "prepare", "install", "run", "finalize", "verify", "outcome",
    ))
    action = parser.parse_args().action
    work, identity = _host(os.environ)
    if action == "prepare":
        _prepare(work, identity)
        return 0
    require(work.is_dir() and work.resolve(strict=True) == work
            and work.stat().st_uid == os.getuid(), "Invalid run workspace")
    validate_control(shared._read_json(work / "control.json"), **identity)
    if action == "install":
        return installer.run(work, script=shared.INSTALL_SCRIPT)
    if action == "run":
        elapsed = time.time() - int(os.environ[ENV + "JOB_STARTED"])
        require(math.isfinite(elapsed)
                and 0 <= elapsed <= LIMITS["job_minutes"] * 60
                - LIMITS["display_seconds"] - 120, "Insufficient job time")
        _run(work, identity)
    if action == "finalize":
        _finalize(work, identity)
    if action == "verify":
        artifact = os.environ[ENV + "ARTIFACT_ID"]
        require(shared._id(artifact), "Invalid artifact ID")
        verified = gui.native.verify_artifact(
            work / "evidence.tar", work / "readback/evidence.tar",
            "success", "success", artifact,
        )
        print("TRACKTEMPLATE_CORE_GENERATE_EVIDENCE_VERIFIED "
              + json.dumps(verified, sort_keys=True))
    if action == "outcome":
        with tarfile.open(work / "evidence.tar") as archive:
            report = json.load(archive.extractfile("result.json"))
        return 0 if report["status"] == "PASS" else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
