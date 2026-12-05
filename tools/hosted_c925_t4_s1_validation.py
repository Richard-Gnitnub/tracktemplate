#!/usr/bin/env python3
"""Coordinate one bound C9.25 T4 S1 GUI check on GitHub Actions."""

import argparse
import io
import json
import math
import os
from pathlib import Path
import re
import resource
import shutil
import signal
import stat
import subprocess
import sys
import tarfile
import time
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True

from tools import freecad_validation_guard as guard  # noqa: E402
from tools import hosted_l1_gui_install as installer  # noqa: E402
from tools import hosted_l1_gui_validation as gui  # noqa: E402
from tools import hosted_l1_private_validation as native  # noqa: E402
from tools import hosted_transition_performance as shared  # noqa: E402

require = gui.require
REF = "refs/heads/codex/c925-t4-s1-hosted"
WORKFLOW = ".github/workflows/l1-gui-validation.yml"
PRODUCT = "aa2f2e24e89f79e8fdfa7b9398590336050389a1"
ENTRY = ROOT / "tests/hosted_c925_t4_s1_gui.py"
SCOPE = "C925-T4-S1-GUI-001"
ENV = "TRACKTEMPLATE_C925_"
RUNTIME = gui.REA_B8_RUNTIME
LIMITS = dict(
    shared.LIMITS, freecad_seconds=900, display_seconds=1000, acquire_seconds=60,
)
MODEL = {
    "asset_id": 829004370, "bytes": 150_989,
    "sha256": "a3c8c99a67d9f18b0ee5668400a8bf94f9f39fa641a22da7477141b74cc120eb",
}
PREFIX = b"TRACKTEMPLATE_C925_T4_S1="
SUCCESS = b"C9.25 T4 S1 hosted GUI validation passed"
CHECKS = {
    "source_origins", "runtime", "llvmpipe", "saved_reopened", "preview",
    "coordinates", "unchanged", "cleanup",
}
CHECKPOINTS = {
    "inputs", "runtime", "renderer", "create", "reopen", "preview",
    "measure", "preserve", "cleanup",
}
ERROR_CLASSES = {
    "AssertionError", "ImportError", "KeyError", "OSError", "RuntimeError",
    "TypeError", "ValueError", "OtherError",
}
FAILURES = {"inputs", "deployment", "display", "guard", "containment", "witness"}
STAGE_ERRORS = (OSError, ValueError, KeyError, TypeError, RuntimeError,
                subprocess.SubprocessError, tarfile.TarError)
ARCHIVE = "publication.tar"
REPORT_LIMIT = 64 * 1024


def _directory(path):
    require(path.is_absolute() and path.resolve(strict=True) == path
            and path.is_dir() and path.stat().st_uid == os.getuid(),
            "Directory identity differs")
    return path


def _regular(path):
    require(path.is_absolute() and path.resolve(strict=True) == path,
            "Evidence path is linked or moved")
    seen = path.stat()
    require(stat.S_ISREG(seen.st_mode) and seen.st_uid == os.getuid()
            and seen.st_nlink == 1, "Unexpected evidence file")
    return seen


def _read(path):
    require(_regular(path).st_size <= 1024**2, "Oversized evidence")
    return shared._read_json(path)


def _record(path, data):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(data, stream, sort_keys=True, allow_nan=False)
        stream.write("\n")


def _git(directory, *args):
    return subprocess.check_output(
        ["git", "--no-optional-locks", *args], cwd=directory, timeout=10,
        text=True, env={"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8"},
    ).strip()


def _host(environ):
    """Prove dispatch and both exact checkouts before any side effects."""
    expected = dict(shared.HOST_IDENTITY, GITHUB_REF=REF)
    expected.update(
        GITHUB_JOB="c925-t4-s1-gui",
        GITHUB_WORKFLOW_REF=f"{shared.REPOSITORY}/{WORKFLOW}@{REF}",
    )
    require(os.getuid() != 0 and os.uname().machine == "x86_64"
            and all(environ.get(key) == value for key, value in expected.items())
            and not any(environ.get(name, "").lower() in ("1", "true")
                        for name in ("RUNNER_DEBUG", "ACTIONS_STEP_DEBUG",
                                     "ACTIONS_RUNNER_DEBUG")),
            "First-attempt hosted C9.25 job required")
    release = Path("/etc/os-release").read_text(encoding="utf-8")
    require(re.search(r"^ID=ubuntu$", release, re.MULTILINE)
            and re.search(r'^VERSION_ID="24\.04"$', release, re.MULTILINE),
            "Ubuntu 24.04 required")
    event = _read(Path(environ["GITHUB_EVENT_PATH"]))
    source = environ["GITHUB_SHA"]
    inputs = event["inputs"]
    require(shared._sha(source, 40)
            and source == environ.get(ENV + "DISPATCH_SHA")
            and source == inputs.get("c925_dispatch_sha")
            and inputs.get("workload") == "c925-t4-s1"
            and inputs.get("stage") == "gui"
            and inputs.get("lifecycle_diagnostic") in (False, "false")
            and event["repository"]["full_name"] == shared.REPOSITORY
            and event["repository"]["private"] is False,
            "Public execution scope differs")
    workspace = _directory(Path(environ["GITHUB_WORKSPACE"]))
    product = _directory(Path(environ[ENV + "PRODUCT"]))
    require(ROOT == workspace / "harness" and product == workspace / "product",
            "Checkout arrangement differs")
    for checkout, sha in ((ROOT, source), (product, PRODUCT)):
        require(_git(checkout, "rev-parse", "--show-toplevel") == str(checkout)
                and _git(checkout, "rev-parse", "HEAD") == sha
                and not _git(checkout, "status", "--porcelain=v1",
                             "--untracked-files=all"),
                "The exact clean checked-out source is required")
    require(_regular(ENTRY).st_size > 0, "GUI entry was not frozen")
    parent = _directory(Path(environ["RUNNER_TEMP"]))
    run = environ["GITHUB_RUN_ID"]
    require(shared._id(run), "Invalid run identity")
    identity = {"scope": SCOPE, "run_id": run, "attempt": 1,
                "dispatch_sha": source, "product_sha": PRODUCT}
    return parent / ("l1-gui-" + run), product, identity


def _prepare(work, identity):
    require(shared._host_memory()["MemAvailable"]
            >= LIMITS["available_before_launch_bytes"], "Memory reserve absent")
    work.mkdir(mode=0o700)
    for name in ("evidence", "private"):
        (work / name).mkdir(mode=0o700)
    _record(work / "identity.json", identity)


def _start(work, name):
    _directory(work / "evidence")
    _directory(work / "private")
    _record(work / "evidence" / f"{name}-started.json", {"started": True})


def _install_script():
    # The copied product and public asset can stay in their runner roots.
    staging = ('test ! -e /home/richard\n'
               'sudo -n install -d -m 700 -o "$(id -u)" -g "$(id -g)" '
               '/home/richard\n')
    script = gui._b8_install_script()
    require(script.endswith(staging), "Unexpected installer staging")
    return script.removesuffix(staging)


def _installed(work):
    seen = _read(work / "evidence/installer-result.json")
    require(seen.get("status") == "PASS" and seen.get("cleanup") is True,
            "Installer completion unproved")


def _asset_timeout(_signum, _frame):
    raise TimeoutError("Public asset transfer exceeded its deadline")


def _acquire(work):
    _start(work, "acquire")
    _installed(work)
    report = {"status": "FAIL"}
    previous = signal.signal(signal.SIGALRM, _asset_timeout)
    signal.setitimer(signal.ITIMER_REAL, LIMITS["acquire_seconds"])
    try:
        token = os.environ.get("GITHUB_TOKEN")
        require(bool(token), "Public asset read token missing")
        native.download_asset(
            MODEL, work / "private/S1.FCStd", maximum_bytes=MODEL["bytes"],
            token=token,
        )
        report["status"] = "PASS"
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)
        _record(work / "evidence/acquire-result.json", report)


def _receipt(record):
    """Allow only reviewed field types and finite, bounded values."""
    counts = {"tests", "failures", "errors", "skips", "guide_layers", "chair_solids"}
    keys = counts | {"schema_version", "status", "checkpoint", "error_class",
                     "checks", "fixing_group_sizes", "frame_origin_mm",
                     "documents_remaining"}
    require(type(record) is dict and record.keys() == keys
            and type(record["schema_version"]) is int
            and record["schema_version"] == 1
            and all(type(record[key]) is int and 0 <= record[key] <= 128
                    for key in counts), "Unexpected GUI result schema")
    documents = record["documents_remaining"]
    require((type(documents) is int and 0 <= documents <= 128)
            or (record["status"] == "FAIL" and documents is None),
            "Unexpected document registry evidence")
    checks = record["checks"]
    require(type(checks) is dict and checks.keys() == CHECKS
            and all(type(value) is bool for value in checks.values()),
            "Unexpected GUI check evidence")
    fixings = record["fixing_group_sizes"]
    require(type(fixings) is list and len(fixings) <= 3
            and all(type(value) is int and 0 <= value <= 4 for value in fixings),
            "Unexpected fixing evidence")
    frame = record["frame_origin_mm"]
    require(frame is None or (
        type(frame) is list and len(frame) == 3
        and all(type(value) in (int, float) and abs(value) <= 10_000
                for value in frame)
    ), "Unexpected frame coordinates")
    if record["status"] == "PASS":
        require(record["checkpoint"] == "complete"
                and record["error_class"] is None and all(checks.values())
                and record["tests"] == 1
                and all(record[key] == 0 for key in (
                    "failures", "errors", "skips", "documents_remaining",
                ))
                and record["guide_layers"] == 2 and record["chair_solids"] == 17
                and fixings == [4, 4, 4] and frame is not None
                and math.dist(frame, (1654.514076325, -8.7, 0.0)) <= 1e-7,
                "C9.25 retained proof differs")
    else:
        require(record["status"] == "FAIL"
                and isinstance(record["checkpoint"], str)
                and record["checkpoint"] in CHECKPOINTS
                and isinstance(record["error_class"], str)
                and record["error_class"] in ERROR_CLASSES,
                "Unexpected failure evidence")
    return record


def _macro(work, product):
    private = work / "private"
    macro = private / "sample.FCMacro"
    with macro.open("x", encoding="utf-8") as stream:
        stream.write(
            "import runpy\nimport sys\nsys.dont_write_bytecode = True\n"
            f"runpy.run_path({str(ENTRY)!r})['start']("
            f"{str(product)!r}, {str(private / 'S1.FCStd')!r}, "
            f"{str(private / 'gui-result.json')!r})\n"
        )
    return macro


def _sample(work, product, assessment):
    private = work / "private"
    model = private / "S1.FCStd"
    _installed(work)
    require(_read(work / "evidence/acquire-result.json") == {"status": "PASS"}
            and _regular(model).st_size == MODEL["bytes"]
            and gui.digest(model) == MODEL["sha256"], "Acquired S1 differs")
    gui.require_rea_finalization_time("gui", os.environ, time.time())
    assessment["failure"] = "deployment"
    deployment = gui.verify_runtime_deployment(
        RUNTIME["freecad_app_commit"], RUNTIME["kde_runtime_commit"],
    )
    require(deployment["freecad_app_commit"] == RUNTIME["freecad_app_commit"]
            and deployment["kde_runtime_commit"] == RUNTIME["kde_runtime_commit"],
            "Runtime deployment differs")
    assessment["runtime_verified"] = True
    macro = _macro(work, product)
    rows = []
    runtime_dir = Path(os.environ["XDG_RUNTIME_DIR"])
    with guard.acquire_validation_lease(runtime_dir) as lease:
        assessment["failure"] = "display"
        with patch.object(gui.original, "OUTPUT", work / "evidence"):
            require(gui.original._clearance(), "Foreign FreeCAD instance")
        started = time.monotonic()
        try:
            owner = gui.start_display(work, timeout_seconds=LIMITS["display_seconds"])
            group = gui._display_group(owner)
            require(time.monotonic() - started + LIMITS["freecad_seconds"] + 10
                    <= LIMITS["display_seconds"], "Display deadline too short")
            memory = shared._host_memory()
            pressure = shared._host_pressure()
            require(memory["MemAvailable"]
                    >= LIMITS["available_before_launch_bytes"],
                    "FreeCAD launch memory reserve absent")
            host_available = []

            def observe(delay):
                rows.append(guard._sample(group))
                host_available.append(shared._host_memory()["MemAvailable"])
                time.sleep(delay)

            observe(0)
            assessment["failure"] = "guard"
            result = shared._launch_sample(
                work, private, macro, lease, guard.GuardContext(sleep=observe),
                LIMITS["freecad_seconds"],
            )
            observe(0)
            final_pressure = shared._host_pressure()
            assessment["host_resources"] = {
                "total_bytes": memory["MemTotal"],
                "min_available_bytes": min(host_available),
                "observations": len(host_available),
                "pressure_stall_usec": {
                    name: final_pressure[name] - value
                    for name, value in pressure.items()
                },
            }
            _host_resources(assessment["host_resources"])
            log = shared._bounded_log(private / "guard/stdout").splitlines()
            receipt_path = private / "gui-result.json"
            if receipt_path.exists():
                candidate = _receipt(_read(receipt_path))
                printed = [json.loads(line.removeprefix(PREFIX))
                           for line in log if line.startswith(PREFIX)]
                require(printed == [candidate], "GUI result readback differs")
                assessment["gui"] = candidate
            gui.assess_display(rows)
            assessment["display_resources"] = shared._resource_summary(rows, 256, 16)
            assessment["failure"] = "containment"
            deadline, processes = shared._guard_clearance(work / "evidence", result)
            shared._verify_guard(result, LIMITS["freecad_seconds"],
                                 deadline_clear=deadline)
            require(processes, "FreeCAD scope cleanup unproved")
            samples = (private / "guard/measurements.jsonl").read_text().splitlines()
            terminal = tuple(result[name] for name in ("before_cleanup", "after_cleanup"))
            assessment["freecad_resources"] = shared._resource_summary(
                [json.loads(line) for line in samples], 4096, 128, final=terminal,
            )
            assessment["failure"] = "witness"
            require(assessment.get("gui", {}).get("status") == "PASS"
                    and log.count(SUCCESS) == 1, "GUI success proof missing")
        finally:
            assessment["display_cleanup"] = gui.display_cleanup(work)["cleanup"]
    require(assessment.get("display_cleanup") is True, "Display cleanup unproved")


def _run(work, product):
    _start(work, "run")
    assessment = {"status": "FAIL", "failure": "inputs"}
    try:
        _sample(work, product, assessment)
        assessment.update(status="PASS", failure=None)
    finally:
        _record(work / "evidence/run-result.json", assessment)


def _resources(record, memory_mib, tasks_max):
    limits = {"memory_peak_bytes": memory_mib * 1024**2, "tasks_peak": tasks_max,
              "cpu_usage_usec": 2_700_000_000, "observations": 100_000}
    require(type(record) is dict and record.keys() == limits.keys() | {"accounting"}
            and all(type(record[key]) is int and 0 <= record[key] <= limit
                    for key, limit in limits.items())
            and record["observations"] > 0
            and record["accounting"] in ("final", "sampled-lower-bound"),
            "Unexpected public resource evidence")


def _host_resources(record):
    require(type(record) is dict and record.keys() == {
        "total_bytes", "min_available_bytes", "observations",
        "pressure_stall_usec",
    }, "Unexpected host resource evidence")
    total, available, observations, pressure = (
        record[key] for key in (
            "total_bytes", "min_available_bytes", "observations",
            "pressure_stall_usec",
        )
    )
    require(type(total) is int and type(available) is int
            and 0 < available <= total <= 1024**4
            and type(observations) is int and 2 <= observations <= 100_000
            and type(pressure) is dict and pressure.keys() == {"some", "full"}
            and all(type(value) is int and 0 <= value <= 2_700_000_000
                    for value in pressure.values()),
            "Host resource observations differ")


def _assessment(record):
    required = {"status", "failure"}
    optional = {"runtime_verified", "display_cleanup", "gui",
                "display_resources", "freecad_resources", "host_resources"}
    require(type(record) is dict
            and required <= record.keys() <= required | optional
            and record["status"] in ("PASS", "FAIL")
            and all(type(record[key]) is bool for key in
                    record.keys() & {"runtime_verified", "display_cleanup"}),
            "Unexpected coordinator result schema")
    if "gui" in record:
        _receipt(record["gui"])
    if "display_resources" in record:
        _resources(record["display_resources"], 256, 16)
    if "freecad_resources" in record:
        _resources(record["freecad_resources"], 4096, 128)
    if "host_resources" in record:
        _host_resources(record["host_resources"])
    if record["status"] == "PASS":
        require(record.keys() == required | optional
                and record["failure"] is None
                and record["runtime_verified"] is True
                and record["display_cleanup"] is True
                and record["gui"]["status"] == "PASS", "C9.25 result incomplete")
    else:
        require(isinstance(record["failure"], str)
                and record["failure"] in FAILURES, "Unexpected failure stage")
    return record


def _clean_work(work):
    require(shutil.rmtree.avoids_symlink_attacks, "Unsafe scratch removal")
    for name in ("private", "display", "evidence"):
        path = work / name
        if path.exists() or path.is_symlink():
            shutil.rmtree(_directory(path))
        require(not path.exists() and not path.is_symlink(), "Scratch remains")
    path = work / "installer.sh"
    if path.exists() or path.is_symlink():
        _regular(path)
        path.unlink()
    require(not path.exists() and not path.is_symlink(), "Installer script remains")


def _cleanup(work, evidence, private):
    cleaned = dict.fromkeys(("installer", "display", "freecad", "scratch"), False)
    setup = ((evidence / "installer-intent.json").exists()
             or (work / "installer.sh").exists())
    display = (evidence / "display-start-intent.json").exists()
    guarded = (private / "guard").exists()
    with patch.object(gui.original, "OUTPUT", evidence):
        for name, observe in (
            ("installer", lambda: not setup or installer.cleanup(
                work, script=_install_script(),
            )["cleanup"] is True),
            ("display", lambda: not display or gui.display_cleanup(work)["cleanup"] is True),
            ("freecad", lambda: not guarded or all(shared._guard_clearance(
                evidence, _read(private / "guard/result.json"),
            ))),
        ):
            try:
                cleaned[name] = observe()
            except STAGE_ERRORS:
                pass
    return setup, display, guarded, cleaned


def _finish(work, identity):
    outcomes = {name: os.environ[ENV + name.upper() + "_OUTCOME"]
                for name in ("install", "acquire", "run")}
    require(all(value in shared.STATES for value in outcomes.values()),
            "Invalid stage outcomes")
    evidence = _directory(work / "evidence")
    private = _directory(work / "private")
    setup, display, guarded, cleaned = _cleanup(work, evidence, private)
    installed = shared._installer_summary(evidence)
    path = evidence / "run-result.json"
    assessment = None
    if path.exists():
        try:
            assessment = _assessment(_read(path))
        except STAGE_ERRORS:
            pass
    started = all((evidence / f"{name}-started.json").exists() for name in outcomes)
    acquired = evidence / "acquire-result.json"
    passed = (
        set(outcomes.values()) == {"success"} and started
        and installed is not None and installed["status"] == "PASS" and setup
        and acquired.exists() and _read(acquired) == {"status": "PASS"}
        and guarded and display and assessment is not None
        and assessment["status"] == "PASS"
    )
    if all(cleaned[key] for key in ("installer", "display", "freecad")):
        try:
            _clean_work(work)
            cleaned["scratch"] = True
        except STAGE_ERRORS:
            pass
    report = {
        "schema_version": 1, **identity,
        "status": "PASS" if passed and all(cleaned.values()) else "FAIL",
        "runtime": RUNTIME, "limits": LIMITS, "asset": MODEL, "outcomes": outcomes,
        "installer": installed, "assessment": assessment,
        "cleanup": cleaned,
    }
    data = (json.dumps(report, sort_keys=True, allow_nan=False) + "\n").encode()
    require(len(data) <= REPORT_LIMIT, "Public result exceeds the approved size")
    with tarfile.open(work / ARCHIVE, "x") as archive:
        member = tarfile.TarInfo("result.json")
        member.size, member.mode = len(data), 0o600
        archive.addfile(member, io.BytesIO(data))


def _outcome(work, identity):
    path = work / ARCHIVE
    require(_regular(path).st_size <= REPORT_LIMIT + 10_240, "Unexpected archive size")
    with tarfile.open(path, "r:") as archive:
        member, = archive.getmembers()
        require(member.isfile() and member.name == "result.json"
                and member.size <= REPORT_LIMIT, "Unexpected archive member")
        record = json.load(archive.extractfile(member))
    require(all(record[key] == value for key, value in identity.items())
            and record["status"] == "PASS"
            and record["runtime"] == RUNTIME and record["limits"] == LIMITS
            and record["asset"] == MODEL
            and set(record["outcomes"].values()) == {"success"}
            and record["cleanup"] == dict.fromkeys(
                ("installer", "display", "freecad", "scratch"), True,
            ) and _assessment(record["assessment"])["status"] == "PASS",
            "C9.25 hosted check failed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=(
        "prepare", "install", "acquire", "run", "finish", "outcome",
    ))
    action = parser.parse_args().action
    os.umask(0o077)
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    try:
        work, product, identity = _host(os.environ)
        if action == "prepare":
            _prepare(work, identity)
            return 0
        require(_read(_directory(work) / "identity.json") == identity,
                "Prepared scope changed")
        if action == "install":
            _start(work, "install")
            return installer.run(work, script=_install_script())
        if action == "acquire":
            _acquire(work)
        elif action == "run":
            _run(work, product)
        elif action == "finish":
            _finish(work, identity)
        else:
            _outcome(work, identity)
    except STAGE_ERRORS:
        print(f"C9.25 {action} failed.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
