#!/usr/bin/env python3
"""Coordinate one scoped, first-attempt hosted transition performance stage."""

import argparse
import io
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import time
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tests import hosted_transition_performance_gui_sample as entry  # noqa: E402
from tools import freecad_validation_guard as guard  # noqa: E402
from tools import hosted_l1_gui_install as installer  # noqa: E402
from tools import hosted_l1_gui_validation as gui  # noqa: E402
from tools import phase10_apply_diagnostic_evidence as diagnostic_evidence  # noqa: E402
from tools import phase6_transition_pipeline_performance as profile  # noqa: E402

SOURCE_REF = "refs/heads/codex/9b6-hosted-measurement"
DIAGNOSTIC_REF = "refs/heads/agent/phase10-apply-diagnostic"
REPOSITORY = "Richard-Gnitnub/tracktemplate"
ENV_PREFIX = "TRACKTEMPLATE_PHASE9B6_"
RESERVE = 8192 * 1024**2
AVAILABLE_BEFORE_LAUNCH = RESERVE + (4096 + 256) * 1024**2
HOST_IDENTITY = {
    "GITHUB_ACTIONS": "true", "RUNNER_ENVIRONMENT": "github-hosted",
    "GITHUB_RUN_ATTEMPT": "1", "GITHUB_EVENT_NAME": "workflow_dispatch",
    "GITHUB_REPOSITORY": REPOSITORY, "GITHUB_REF": SOURCE_REF,
    "RUNNER_OS": "Linux", "RUNNER_ARCH": "X64",
}
STAGES = {
    "readiness": (1, 90, 190), "measure": (3, 300, 1000),
    entry.DIAGNOSTIC_STAGE: (1, 300, 400),
}
RUNTIME = {
    "profile_id": entry.HOST_PROFILE_ID,
    "freecad_app_commit": gui.original.OBSERVATION_APP_COMMIT,
    "kde_runtime_commit": gui.original.OBSERVATION_RUNTIME_COMMIT,
}
INSTALL_SCRIPT = installer.INSTALL_SCRIPT.replace(
    gui.original.APP_COMMIT, RUNTIME["freecad_app_commit"],
).replace(gui.original.RUNTIME_COMMIT, RUNTIME["kde_runtime_commit"])
HANDLING = {"public_evidence": "measurement-metadata-only", "retention_days": 30}
DIAGNOSTIC_HANDLING = {"public_evidence": "apply-diagnostic-metadata-only", "retention_days": 30}
LIMITS = {
    "job_minutes": 45, "install_seconds": 570, "memory_reserve_bytes": RESERVE,
    "available_before_launch_bytes": AVAILABLE_BEFORE_LAUNCH,
    "freecad_memory_mib": 4096, "freecad_cpu_percent": 100, "freecad_tasks": 128,
    "display_memory_mib": 256, "display_cpu_percent": 25, "display_tasks": 16,
    "swap_bytes": 0,
}
RECONCILIATION = (
    "child_wall_ms", "child_process_cpu_ms",
    "uncovered_wall_ms", "uncovered_process_cpu_ms",
)
STATES = ("success", "failure", "cancelled", "skipped")
MACRO_ENTERED = "TRACKTEMPLATE_PHASE9B6_MACRO_ENTERED"
GUARD_FAILURES = {
    "cleanup-unproved", "containment-unproved", "deadline-exceeded",
    "deadline-unarmed", "foreign-freecad-instance", "interrupted", "memory-limit",
    "payload-nonzero", "residual-scope", "scope-gate-unproved", "validation-busy",
}
require = gui.require


def _sha(value, size=64):
    return type(value) is str and re.fullmatch(rf"[0-9a-f]{{{size}}}", value)


def _id(value):
    return type(value) is str and re.fullmatch(r"[1-9][0-9]{0,19}", value)


def _matches(record, expected):
    return type(record) is dict and all(
        type(record.get(key)) is type(value)
        and json.dumps(record[key], sort_keys=True) == json.dumps(value, sort_keys=True)
        for key, value in expected.items()
    )


def execution_scope(stage):
    """Return the distinct runtime, handling and limits for one reviewed stage."""
    count, seconds, display_seconds = STAGES[stage]
    diagnostic = stage == entry.DIAGNOSTIC_STAGE
    return {
        "scope_id": entry.DIAGNOSTIC_SCOPE if diagnostic else entry.SCOPE_ID,
        "runtime": dict(RUNTIME, profile_id=entry.DIAGNOSTIC_HOST_PROFILE_ID) if diagnostic else RUNTIME,
        "handling": DIAGNOSTIC_HANDLING if diagnostic else HANDLING,
        "sample_count": count,
        "limits": dict(LIMITS, freecad_seconds=seconds, display_seconds=display_seconds,
                       job_minutes=30 if diagnostic else LIMITS["job_minutes"]),
    }


def validate_control(record, *, stage, commit, run_id):
    """Accept only exact-scope owner authority and independently checked inputs."""
    require(stage in STAGES and _sha(commit, 40) and _id(run_id), "Run identity differs")
    expected = {
        **execution_scope(stage), "schema_version": 1, "stage": stage,
        "source_commit": commit, "execution_authorized": True,
    }
    hashes = {"owner_decision_sha256", "source_review_sha256", "preservation_sha256"}
    require(
        _matches(record, expected)
        and record.keys() == expected.keys() | hashes | {"ci_run_id", "readiness"}
        and all(_sha(record[key]) for key in hashes)
        and _id(record["ci_run_id"]) and record["ci_run_id"] != run_id,
        "Reviewed execution control differs",
    )
    ready = record["readiness"]
    if stage != "measure":
        require(ready is None, "This stage cannot reuse another execution")
        return
    expected_ready = {
        "status": "PASS", "scope_id": entry.SCOPE_ID, "source_commit": commit,
        "archive_readback_verified": True, "cleanup": True,
    }
    hashes = {"archive_sha256", "independent_review_sha256", "preservation_sha256"}
    require(
        _matches(ready, expected_ready)
        and ready.keys() == expected_ready.keys() | hashes | {"run_id", "artifact_id"}
        and all(_sha(ready[key]) for key in hashes)
        and _id(ready["run_id"]) and ready["run_id"] not in (run_id, record["ci_run_id"])
        and _id(ready["artifact_id"]),
        "Independently reviewed exact-source readiness required",
    )


def _host_memory():
    raw = Path("/proc/meminfo").read_text()
    values = {}
    for name in ("MemTotal", "MemAvailable", "SwapTotal", "SwapFree"):
        found = re.findall(rf"^{name}:\s+([0-9]+) kB$", raw, re.MULTILINE)
        require(len(found) == 1, "Host memory evidence absent")
        values[name] = int(found[0]) * 1024
    require(0 < values["MemAvailable"] <= values["MemTotal"], "Host RAM evidence differs")
    return values


def _host_pressure():
    text = Path("/proc/pressure/memory").read_text()
    totals = {}
    for name in ("some", "full"):
        value = re.findall(rf"^{name} [^\n]+ total=([0-9]+)$", text, re.MULTILINE)
        require(len(value) == 1, "Host pressure evidence absent")
        totals[name] = int(value[0])
    return totals


def _host_description():
    cpuinfo = Path("/proc/cpuinfo").read_text()
    hardware = {}
    for key in ("cpu family", "model", "stepping"):
        observed = re.findall(rf"^{key}\s*:\s*([0-9]+)$", cpuinfo, re.MULTILINE)
        require(observed, "CPU identity absent")
        hardware[key.replace(" ", "_")] = sorted({int(value) for value in observed})
    version = os.uname().release
    require(re.fullmatch(r"[A-Za-z0-9.\-]{1,80}", version), "Kernel identity differs")
    image_version = os.environ.get("ImageVersion", "")
    if not re.fullmatch(r"[0-9.]{1,40}", image_version):
        image_version = None
    return {"os": "Ubuntu 24.04", "arch": "X64", "kernel_release": version,
            "image_version": image_version, "logical_cpus": len(os.sched_getaffinity(0)),
            **hardware}


def _check_host(environ):
    stage = environ[ENV_PREFIX + "STAGE"]
    require(stage in STAGES, "Invalid stage")
    host_identity = dict(HOST_IDENTITY, GITHUB_REF=DIAGNOSTIC_REF) if (
        stage == entry.DIAGNOSTIC_STAGE
    ) else HOST_IDENTITY
    require(
        os.getuid() != 0 and os.uname().machine == "x86_64"
        and all(environ.get(k) == v for k, v in host_identity.items())
        and not any(environ.get(name, "").lower() in ("1", "true") for name in (
            "RUNNER_DEBUG", "ACTIONS_STEP_DEBUG", "ACTIONS_RUNNER_DEBUG",
        )),
        "First-attempt hosted runner required",
    )
    release = Path("/etc/os-release").read_text()
    require(re.search(r"^ID=ubuntu$", release, re.MULTILINE)
            and re.search(r'^VERSION_ID="24\.04"$', release, re.MULTILINE),
            "Ubuntu 24.04 required")
    event = json.loads(Path(environ["GITHUB_EVENT_PATH"]).read_text())
    require(event["repository"]["private"] is False, "Public project scope required")
    sha = environ["GITHUB_SHA"]
    actual = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True, timeout=5,
    ).strip()
    require(sha == actual, "Execution commit differs")
    run_id = environ["GITHUB_RUN_ID"]
    require(_id(run_id), "Invalid run identity")
    runner_temp = Path(environ["RUNNER_TEMP"])
    require(runner_temp.is_absolute() and runner_temp.resolve(strict=True) == runner_temp,
            "Runner directory differs")
    return runner_temp / ("l1-gui-" + run_id), stage, sha, run_id


def _read_json(path):
    require(path.is_file() and not path.is_symlink() and path.stat().st_size <= 1024**2,
            "Missing or oversized JSON evidence")
    return json.loads(path.read_text(encoding="utf-8"))


def _prepare(work, identity):
    require(_host_memory()["MemAvailable"] >= AVAILABLE_BEFORE_LAUNCH,
            "Host memory reserve absent")
    control = "TRACKTEMPLATE_PHASE10_APPLY_CONTROL" if (
        identity["stage"] == entry.DIAGNOSTIC_STAGE
    ) else ENV_PREFIX + "CONTROL"
    record = json.loads(os.environ[control])
    validate_control(record, **identity)
    work.mkdir(mode=0o700)
    (work / "private").mkdir(mode=0o700)
    (work / "evidence").mkdir(mode=0o700)
    gui.write(work / "control.json", record)


def _sample_config(directory, identity, number):
    directory.mkdir(mode=0o700)
    (directory / "output").mkdir(mode=0o700)
    config = directory / "config.json"
    gui.write(config, {
        "schema_version": 1, "scope_id": execution_scope(identity["stage"])["scope_id"],
        "stage": identity["stage"], "source_commit": identity["commit"],
        "run_id": identity["run_id"], "sample": number,
    })
    macro = directory / "sample.FCMacro"
    macro.write_text(
        "import sys\n"
        f"print('\\n' + {MACRO_ENTERED!r}, flush=True)\n"
        f"sys.path.insert(0, {str(ROOT)!r})\n"
        "from tests import hosted_transition_performance_gui_sample as sample\n"
        f"sample.start({str(config)!r}, {gui.digest(config)!r})\n",
        encoding="utf-8",
    )
    return macro


def _launch_sample(work, directory, macro, lease, context, seconds):
    clean = {name: os.environ[name] for name in (
        "HOME", "USER", "LOGNAME", "XDG_RUNTIME_DIR", "DBUS_SESSION_BUS_ADDRESS",
    )}
    clean.update(PATH="/usr/bin:/bin", LANG="C.UTF-8")
    flatpak_env = {name: os.environ[name] for name in (
        "GITHUB_ACTIONS", "GITHUB_RUN_ID", "GITHUB_SHA", "GITHUB_RUN_ATTEMPT",
    )}
    flatpak_env.update(
        DISPLAY=gui.DISPLAY, XAUTHORITY=str(work / "display/Xauthority"),
        QT_QPA_PLATFORM="xcb", LIBGL_ALWAYS_SOFTWARE="1", GALLIUM_DRIVER="llvmpipe",
        OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
    )
    # Flatpak uses the host values to bind the X11 socket and authentication.
    clean.update({name: flatpak_env[name] for name in ("DISPLAY", "XAUTHORITY")})
    arguments = ["flatpak", "run", "--command=FreeCAD"]
    arguments += [f"--env={key}={value}" for key, value in flatpak_env.items()]
    arguments.extend((guard.APP_ID, str(macro)))
    return guard.run_guarded_flatpak(
        arguments, limits=guard.ValidationLimits(4096, seconds),
        evidence_dir=directory / "guard", cwd=ROOT, env=clean,
        lease=lease, context=context, isolate_profile=True,
    )


def _bounded_log(path):
    if path.is_file() and not path.is_symlink():
        try:
            with path.open("rb") as stream:
                return stream.read(65536)
        except OSError:
            pass
    return b""


def _startup_diagnostic(directory):
    """Report fixed categories from bounded private output."""
    stderr = _bounded_log(directory / "stderr").lower()
    category = "unclassified"
    if re.search(rb"^(?:qt\.qpa\.xcb: )?could not connect to display\b",
                 stderr, re.MULTILINE):
        category = "display-connection"
    elif re.search(rb"^(?:qt\.qpa\.plugin: )?could not load the qt platform plugin\b",
                   stderr, re.MULTILINE):
        category = "qt-platform"
    return {
        "category": category,
        "macro_entry_marker": MACRO_ENTERED.encode()
        in _bounded_log(directory / "stdout").splitlines(),
    }


def _worker_failure(directory):
    types = "|".join(entry.ERROR_TYPES)
    components = "|".join((*entry.TRACE_COMPONENTS.values(), "unknown"))
    pattern = rf"^{entry.FAILURE}({types}),({components}),(0|[1-9][0-9]{{0,5}})$"
    log = _bounded_log(directory / "stderr").decode("utf-8", errors="replace")
    matches = re.findall(pattern, log, re.MULTILINE)
    if len(matches) == 1:
        kind, component, line = matches[0]
        return {"type": kind, "component": component, "line": int(line)}
    return None


def _resource_summary(rows, memory_mib, tasks_max, *, final=()):
    require(rows, "Resource evidence absent")
    peaks = {"memory_peak_bytes": 0, "tasks_peak": 0, "cpu_usage_usec": 0}
    removed = final_accounting = False
    observations = 0
    fields = gui.original.SAMPLE_FIELDS
    for row in (*rows, *final):
        if all(row.get(key) is None for key in fields):
            removed = True
            continue
        require(not removed and all(isinstance(row.get(key), str) for key in fields),
                "Incomplete resource evidence")
        events = dict(line.split() for line in row["memory.events"].splitlines())
        limit_events = {"high", "max", "oom", "oom_kill"}
        require(limit_events <= events.keys()
                and all(int(events.get(key, 0)) == 0
                        for key in limit_events | {"oom_group_kill"})
                and int(row["memory.swap.current"]) == 0, "Memory or swap limit observed")
        memory, tasks = int(row["memory.peak"]), int(row["pids.current"])
        cpu = int(dict(line.split() for line in row["cpu.stat"].splitlines())["usage_usec"])
        require(0 <= int(row["memory.current"]) <= memory <= memory_mib * 1024**2
                and 0 <= tasks <= tasks_max and cpu >= peaks["cpu_usage_usec"],
                "Resource ceiling or CPU accounting differs")
        peaks.update(memory_peak_bytes=max(peaks["memory_peak_bytes"], memory),
                     tasks_peak=max(peaks["tasks_peak"], tasks), cpu_usage_usec=cpu)
        observations += 1
        population = dict(line.split() for line in row["cgroup.events"].splitlines())
        final_accounting |= (
            any(row is terminal for terminal in final) and tasks == 0
            and not row["cgroup.procs"].strip() and population.get("populated") == "0"
        )
    require(observations > 0, "No complete resource sample")
    return dict(peaks, observations=observations,
                accounting="final" if final_accounting else "sampled-lower-bound")


def _metrics(record, extra=()):
    fields = profile.MEASUREMENT_FIELDS + extra
    require(all(type(record[key]) in (int, float) and math.isfinite(record[key])
                for key in fields), "Measurement contains non-numeric data")
    return {key: record[key] for key in fields}


def _cycle_metrics(cycle):
    return {
        "parent": _metrics(cycle["parent"], RECONCILIATION),
        "validation": _metrics(cycle["validation"]),
        "export": _metrics(cycle["export"]),
        "output_audit": _metrics(cycle["export"]["post_action_audit"]),
        "document_unchanged": cycle["document_unchanged"] is True,
    }


def _project_sample(sample, number, started, finished, *, expected_host=entry.EXPECTED_HOST):
    """Publish only validated scalar results for the synthetic fixture."""
    identity = profile.validate_sample(sample, expected_host=expected_host)
    cold = sample["end_to_end"]
    output = cold["export"]["output"]
    size = {kind: output[kind]["size_bytes"] for kind in ("dxf", "manifest")}
    require(all(type(value) is int and value > 0 for value in size.values()),
            "Output size differs")
    require(sample.get("entry_unchanged") is True, "Original Entry changed")
    observed = sample["renderer"]
    require(observed["platform"] == "xcb" and observed["gui_up"] is True
            and observed["widget_valid"] is True
            and "llvmpipe" in observed["renderer"].lower(), "Renderer proof differs")
    runtime = {}
    for name in gui.REA_B8_RUNTIME_FIELDS:
        section, field = name.split(".", 1)
        runtime[name] = sample["runtime"][section][field]
    require(_matches(runtime, gui.REA_B8_RUNTIME_FIELDS), "Observed FreeCAD runtime differs")
    timing = sample["gui_monotonic"]
    entered, closed = timing["macro_started"], timing["sample_finished"]
    require(type(entered) in (float, int) and type(closed) in (float, int)
            and started <= entered <= closed <= finished, "Lifecycle timing differs")
    return {
        "sample": number, "correctness": identity, "output_bytes": size,
        "runtime_exact_match": runtime,
        "renderer": {"platform": "xcb", "driver": "llvmpipe", "view_context_valid": True},
        "process_lifecycle_seconds": {
            "guard_launch_to_macro": entered - started,
            "macro_to_document_cleanup": closed - entered,
            "document_cleanup_to_guard_return": finished - closed,
        },
        "setup": {key: _metrics(sample["setup"][key])
                  for key in ("fixture", "select_and_open_dialog")},
        "cold": {
            "parent": _metrics(cold, RECONCILIATION),
            "edit": _metrics(cold["edit"]),
            "validation": _metrics(cold["exact_validation"]),
            "export": _metrics(cold["export"]),
            "output_audit": _metrics(cold["export"]["post_action_audit"]),
            "transition_length_mm": float(cold["edit"]["transition_length_mm"]),
            "entry_unchanged": True,
            "preview_regenerations": cold["edit"]["cache_regeneration_delta"],
            "preview_requests": cold["edit"]["cache_request_delta"],
            "geometry_builds": cold["exact_validation"]["geometry_build_count"],
            "objects": cold["final_snapshot"]["document_object_count"],
            "undo_count": cold["final_snapshot"]["undo_count"],
        },
        "warmup_excluded": _cycle_metrics(sample["warmup"]),
        "warm": [_cycle_metrics(cycle) for cycle in sample["warm"]],
        "document_cleanup": _metrics(sample["cleanup"]),
        "disposed_proxies": sample["cleanup"]["disposed_proxy_count"],
        "discarded_caches": sample["cleanup"]["discarded_cache_count"],
        "remaining_documents": 0,
    }


def _verify_guard(receipt, seconds, *, deadline_clear):
    kernel = {
        "memory.max": str(4096 * 1024**2), "memory.high": str(4096 * 1024**2),
        "memory.swap.max": "0", "cpu.max": "100000 100000", "pids.max": "128",
    }
    require(
        receipt.get("status") == "completed" and receipt.get("process_exit") == 0
        and receipt.get("cleanup_proved") is True
        and receipt.get("deadline_cancellation_exit") in (0, 5) and deadline_clear
        and receipt.get("kernel_limits") == kernel
        and receipt.get("limits") == vars(guard.ValidationLimits(4096, seconds))
        and receipt["host_memory_bytes_before"]["MemAvailable"] >= AVAILABLE_BEFORE_LAUNCH,
        "FreeCAD process or containment failed",
    )


def _guard_clearance(directory, receipt):
    with patch.object(gui.original, "OUTPUT", directory):
        deadline_clear = gui.original._deadline_clearance(receipt)
        try:
            processes_clear = gui.original._clearance()
        except (OSError, ValueError, subprocess.SubprocessError):
            processes_clear = False
    return deadline_clear, processes_clear


def _run(work, identity):
    count, seconds, display_seconds = STAGES[identity["stage"]]
    diagnostic = identity["stage"] == entry.DIAGNOSTIC_STAGE
    assessment = {"status": "FAIL", "samples": [], "process_guards": [],
                  "display_cleanup": False, "failure": "display-start"}
    raw_samples = []
    display_rows = []
    timing_started = time.monotonic()
    try:
        installed = _read_json(work / "evidence/installer-result.json")
        require(installed.get("status") == "PASS" and installed.get("cleanup") is True,
                "Installation and cleanup unproved")
        runtime_dir = Path(os.environ["XDG_RUNTIME_DIR"])
        with guard.acquire_validation_lease(runtime_dir) as lease:
            try:
                owner = gui.start_display(work, timeout_seconds=display_seconds)
                group = gui._display_group(owner)
                display_deadline = timing_started + display_seconds

                def observe(delay):
                    display_rows.append(guard._sample(group))
                    host_available.append(_host_memory()["MemAvailable"])
                    time.sleep(delay)

                context = guard.GuardContext(runtime_dir=runtime_dir, sleep=observe)
                display_rows.append(guard._sample(group))
                for number in range(1, count + 1):
                    assessment["failure"] = "runtime-deployment"
                    gui.verify_runtime_deployment(
                        RUNTIME["freecad_app_commit"], RUNTIME["kde_runtime_commit"],
                    )
                    assessment["failure"] = "sample-setup"
                    directory = work / "private" / f"sample-{number:02d}"
                    macro = _sample_config(directory, identity, number)
                    assessment["failure"] = "available-memory"
                    memory = _host_memory()
                    pressure = _host_pressure()
                    host_available = [memory["MemAvailable"]]
                    require(memory["MemAvailable"] >= AVAILABLE_BEFORE_LAUNCH,
                            "Memory reserve missing before sample")
                    require(time.monotonic() + seconds + 10 <= display_deadline,
                            "Display has insufficient time for another sample")
                    assessment["failure"] = "guard"
                    started = time.monotonic()
                    receipt = _launch_sample(work, directory, macro, lease, context, seconds)
                    finished = time.monotonic()
                    reason = receipt.get("failure_reason")
                    guard_record = {
                        "sample": number, "host_memory_bytes": memory,
                        "guard_wall_seconds": finished - started,
                        "process_exit": receipt["process_exit"],
                        "cleanup": receipt["cleanup_proved"] is True,
                        "deadline_cancellation_exit": receipt.get("deadline_cancellation_exit"),
                        "failure": (reason if reason in GUARD_FAILURES else "other")
                        if reason else None,
                    }
                    assessment["process_guards"].append(guard_record)
                    if receipt.get("status") != "completed":
                        guard_record["startup_diagnostic"] = _startup_diagnostic(
                            directory / "guard",
                        )
                        guard_record["worker_failure"] = _worker_failure(directory / "guard")
                    host_available.append(_host_memory()["MemAvailable"])
                    pressure_after = _host_pressure()
                    require(all(pressure_after[key] >= pressure[key] for key in pressure),
                            "Host pressure accounting differs")
                    guard_record["host_min_available_bytes"] = min(host_available)
                    guard_record["host_pressure_stall_usec"] = {
                        key: pressure_after[key] - value for key, value in pressure.items()
                    }
                    deadline_clear, process_clear = _guard_clearance(directory, receipt)
                    guard_record.update(deadline_clear=deadline_clear, process_clear=process_clear)
                    _verify_guard(receipt, seconds, deadline_clear=deadline_clear)
                    require(deadline_clear and process_clear, "FreeCAD cleanup unproved")
                    assessment["failure"] = "resource-measurement"
                    with (directory / "guard/measurements.jsonl").open() as stream:
                        rows = [json.loads(line) for line in stream]
                    terminal = tuple(receipt[key] for key in ("before_cleanup", "after_cleanup"))
                    guard_record["resources"] = _resource_summary(
                        rows, 4096, 128, final=terminal,
                    )
                    guard_record["kernel_limits"] = receipt["kernel_limits"]
                    assessment["failure"] = "gui-sentinel"
                    lines = (directory / "guard/stdout").read_text(
                        encoding="utf-8", errors="replace",
                    ).splitlines()
                    proof = {
                        "macro_entry_marker": MACRO_ENTERED in lines,
                        "exact_success_marker": lines.count(entry.SUCCESS) == 1,
                        "sample_file_present": (directory / "sample.json").is_file(),
                        "worker_failure": _worker_failure(directory / "guard"),
                    }
                    guard_record["sample_evidence"] = proof
                    require(proof["exact_success_marker"], "GUI success sentinel absent")
                    assessment["failure"] = "gui-receipt"
                    sample = _read_json(directory / "sample.json")
                    assessment["failure"] = "gui-projection"
                    try:
                        expected_host = entry.DIAGNOSTIC_EXPECTED_HOST if diagnostic else entry.EXPECTED_HOST
                        projected = _project_sample(
                            sample, number, started, finished, expected_host=expected_host,
                        )
                        if diagnostic:
                            projected["apply_diagnostic"] = diagnostic_evidence.project(sample["apply_diagnostic"])
                    except (KeyError, TypeError, ValueError, RuntimeError) as error:
                        kind, component, line = entry.diagnostic_error(error)
                        proof["projection_failure"] = {
                            "type": kind, "component": component, "line": line,
                        }
                        raise
                    assessment["samples"].append(projected)
                    raw_samples.append(sample)
                assessment["failure"] = "sample-equivalence"
                if identity["stage"] == "measure":
                    assessment["summary"] = profile.summarize_samples(
                        raw_samples, expected_host=entry.EXPECTED_HOST,
                    )
                assessment["failure"] = "display-resource-measurement"
                display_rows.append(guard._sample(group))
                gui.assess_display(display_rows)
                assessment["display_resources"] = _resource_summary(display_rows, 256, 16)
                assessment["display_kernel_limits"] = gui.display_kernel_limits()
                assessment["failure"] = "display-cleanup"
            finally:
                assessment["display_cleanup"] = gui.display_cleanup(work)["cleanup"] is True
            require(assessment["display_cleanup"], "Display cleanup unproved")
        assessment.update(status="PASS", failure=None)
    finally:
        gui.write(work / "evidence/assessment.json", assessment)


def _installer_summary(evidence):
    path = evidence / "installer-result.json"
    if not path.exists():
        return None
    seen = _read_json(path)
    resources = {name: value for name, value in seen.get("resources", {}).items()
                 if name in ("memory_peak_bytes", "cpu_usage_usec", "tasks_peak", "samples")
                 and type(value) is int and value >= 0}
    elapsed, exit_status = seen.get("elapsed_seconds"), seen.get("exit_status")
    return {
        "status": "PASS" if seen.get("status") == "PASS" else "FAIL",
        "cleanup": seen.get("cleanup") is True,
        "elapsed_seconds": elapsed if type(elapsed) in (int, float)
        and math.isfinite(elapsed) and elapsed >= 0 else None,
        "exit_status": exit_status if type(exit_status) is int else None,
        "resources": resources,
    }


def _process_cleanup(work, assessment):
    """Require an original receipt and a fresh process/deadline readback."""
    records = assessment["process_guards"] if assessment is not None else []
    index = {row["sample"]: row for row in records}
    observed = []
    for number in range(1, 4):
        directory = work / "private" / f"sample-{number:02d}"
        launched = directory / "guard"
        if not launched.exists():
            continue
        path = launched / "result.json"
        original = _read_json(path) if path.exists() else {}
        folder = directory / "final-check"
        folder.mkdir(mode=0o700)
        deadline_clear, process_clear = _guard_clearance(folder, original)
        observed.append({
            "sample": number, "receipt_present": bool(original),
            "cleanup": (original.get("cleanup_proved") is True
                        and index.get(number, {}).get("cleanup") is True),
            "deadline_clear": deadline_clear, "process_clear": process_clear,
        })
    return observed


def _finalize(work, identity, control):
    install_step, run_step = (os.environ[ENV_PREFIX + key + "_OUTCOME"]
                              for key in ("INSTALL", "RUN"))
    require(install_step in STATES and run_step in STATES, "Invalid stage outcomes")
    evidence = work / "evidence"
    attempted_install = (evidence / "installer-intent.json").exists()
    install_clean = not attempted_install or installer.cleanup(
        work, script=INSTALL_SCRIPT,
    )["cleanup"] is True
    display_started = (evidence / "display-start-intent.json").exists()
    display_clean = not display_started or gui.display_cleanup(work)["cleanup"] is True
    path = evidence / "assessment.json"
    assessment = _read_json(path) if path.exists() else None
    count, _, _ = STAGES[identity["stage"]]
    final_guards = _process_cleanup(work, assessment)
    installed = _installer_summary(evidence)
    passed = (
        install_step == run_step == "success" and install_clean and display_clean
        and attempted_install and display_started and assessment is not None
        and assessment["status"] == "PASS" and assessment["display_cleanup"] is True
        and len(assessment["samples"]) == count
        and len(assessment["process_guards"]) == count
        and installed is not None and installed["status"] == "PASS"
        and len(final_guards) == count
        and all(all(row[key] for key in ("cleanup", "deadline_clear", "process_clear"))
                for row in final_guards)
    )
    status = "PASS" if passed else "FAIL"
    if passed and identity["stage"] == entry.DIAGNOSTIC_STAGE:
        status = assessment["samples"][0]["apply_diagnostic"]["status"]
    report = {
        "schema_version": 1, "scope_id": control["scope_id"], "attempt": 1,
        "stage": identity["stage"], "source_commit": identity["commit"],
        "run_id": identity["run_id"], "status": status,
        "enters_measurement_series": passed and identity["stage"] == "measure",
        "runtime": control["runtime"], "limits": control["limits"], "handling": control["handling"],
        "control_sha256": gui.digest(work / "control.json"),
        "host": _host_description(),
        "install_step": install_step, "run_step": run_step, "installer": installed,
        "installer_cleanup": install_clean, "display_cleanup": display_clean,
        "final_process_cleanup": final_guards,
        "assessment": assessment,
    }
    data = (json.dumps(report, sort_keys=True, allow_nan=False) + "\n").encode()
    require(len(data) <= 1024**2, "Evidence exceeds the metadata limit")
    with tarfile.open(work / "evidence.tar", "x") as archive:
        member = tarfile.TarInfo("result.json")
        member.size = len(data)
        member.mode = 0o600
        archive.addfile(member, io.BytesIO(data))
    return report["status"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "install", "run", "finalize", "verify", "outcome"))
    action = parser.parse_args().action
    work, stage, commit, run_id = _check_host(os.environ)
    identity = {"stage": stage, "commit": commit, "run_id": run_id}
    if action == "prepare":
        _prepare(work, identity)
        return 0
    require(work.is_dir() and work.resolve(strict=True) == work
            and work.stat().st_uid == os.getuid(), "Invalid run workspace")
    control = _read_json(work / "control.json")
    validate_control(control, **identity)
    if action == "install":
        return installer.run(work, script=INSTALL_SCRIPT)
    if action == "run":
        started = int(os.environ[ENV_PREFIX + "JOB_STARTED"])
        elapsed = time.time() - started
        require(0 <= elapsed <= control["limits"]["job_minutes"] * 60 - STAGES[stage][2] - 120,
                "Insufficient job time for display and finalization")
        _run(work, identity)
    if action == "finalize":
        _finalize(work, identity, control)
    if action == "verify":
        artifact_id = os.environ[ENV_PREFIX + "ARTIFACT_ID"]
        require(_id(artifact_id), "Artifact ID is invalid")
        verified = gui.native.verify_artifact(
            work / "evidence.tar", work / "readback/evidence.tar", "success",
            "success", artifact_id,
        )
        print("TRACKTEMPLATE_PHASE9B6_EVIDENCE_VERIFIED " + json.dumps(verified, sort_keys=True))
    if action == "outcome":
        with tarfile.open(work / "evidence.tar") as archive:
            report = json.load(archive.extractfile("result.json"))
        success = "OBSERVED" if stage == entry.DIAGNOSTIC_STAGE else "PASS"
        return 0 if report["status"] == success else 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
