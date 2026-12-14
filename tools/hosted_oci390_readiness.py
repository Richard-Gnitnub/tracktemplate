"""Coordinate the single issue 390 hosted OCI readiness check."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import shutil
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools import hosted_c12_bc_validation as files  # noqa: E402
from tools import hosted_oci390_guard as guard  # noqa: E402
from tools import hosted_oci390_probe as probe  # noqa: E402
from tools import hosted_transition_performance as shared  # noqa: E402
from tools.oci390 import build  # noqa: E402

REF = "refs/heads/agent/oci390-readiness"
WORKFLOW = ".github/workflows/l1-gui-validation.yml"
JOB = "oci390-readiness"
SCOPE = "ISSUE-390-OCI-READINESS-001"
REPORT = "readiness.json"
REPORT_LIMIT = 64 * 1024
JOB_SECONDS = 1800
HEADROOM = 8192 * 1024**2
CONTROL_FILES = (
    "tools/hosted_oci390_probe.py",
    "tests/hosted_l1_gui_suite.py",
    "tracktemplate/bootstrap.py",
    "tracktemplate/__init__.py",
)
MACRO = """from pathlib import Path
from runpy import run_path

run_path('/control/tools/hosted_oci390_probe.py')['start'](
    Path('/profile'), Path('/evidence/readiness.json'),
)
"""
PHASES = {"runtime-preparation", "control-staging", "guarded-readiness",
          "probe-evidence", "complete"}
require = files.require


def _dispatch(environ):
    expected = dict(
        shared.HOST_IDENTITY, GITHUB_REF=REF, GITHUB_JOB=JOB,
        GITHUB_WORKFLOW_REF=f"{shared.REPOSITORY}/{WORKFLOW}@{REF}",
    )
    require(
        os.getuid() != 0 and os.uname().machine == "x86_64"
        and all(environ.get(key) == value for key, value in expected.items())
        and not any(environ.get(key, "").lower() in ("1", "true") for key in (
            "RUNNER_DEBUG", "ACTIONS_STEP_DEBUG", "ACTIONS_RUNNER_DEBUG",
        )), "Expected first-attempt OCI readiness host",
    )
    release = Path("/etc/os-release").read_text(encoding="utf-8")
    require(re.search(r"^ID=ubuntu$", release, re.MULTILINE)
            and re.search(r'^VERSION_ID="24\.04"$', release, re.MULTILINE),
            "Expected Ubuntu 24.04")
    event = files._read(Path(environ["GITHUB_EVENT_PATH"]))
    inputs = event["inputs"]
    source = environ["GITHUB_SHA"]
    require(
        shared._sha(source, 40) and source == environ.get("OCI390_DISPATCH_SHA")
        and source == inputs.get("xo001_dispatch_sha")
        and inputs.get("workload") == "xo001-svg" and inputs.get("stage") == "readiness"
        and inputs.get("lifecycle_diagnostic") in (False, "false")
        and event["repository"]["full_name"] == shared.REPOSITORY
        and event["repository"]["private"] is False,
        "OCI readiness dispatch scope differs",
    )
    require(
        ROOT == files._directory(Path(environ["GITHUB_WORKSPACE"]))
        and files._git(ROOT, "rev-parse", "HEAD") == source
        and not files._git(ROOT, "status", "--porcelain=v1", "--untracked-files=all"),
        "Expected exact clean checkout",
    )
    run_id = environ["GITHUB_RUN_ID"]
    require(shared._id(run_id), "Invalid run identity")
    prefix = files._directory(Path(environ["RUNNER_TEMP"]))
    return prefix / f"oci390-{run_id}", {
        "scope": SCOPE, "run_id": run_id, "attempt": 1, "dispatch_sha": source,
    }


def _reserve(seconds):
    elapsed = time.time() - int(os.environ["OCI390_JOB_STARTED"])
    require(0 <= elapsed <= JOB_SECONDS - seconds, "Insufficient job time")
    available = shared._host_memory()["MemAvailable"]
    require(available >= HEADROOM, "Insufficient free runner memory")
    return available


def _read_bounded(path, limit):
    require(files._regular(path).st_size <= limit, "Evidence exceeds byte limit")
    with path.open("rb") as stream:
        raw = stream.read(limit + 1)
    require(len(raw) <= limit, "Evidence exceeds byte limit")
    return raw


def _prepare(work):
    work.mkdir(mode=0o700)
    (work / "private").mkdir(mode=0o700)
    (work / "evidence").mkdir(mode=0o700)


def _stage_control(private):
    control = private / "control"
    for name in CONTROL_FILES:
        target = control / name
        target.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
        files._regular(ROOT / name)
        shutil.copyfile(ROOT / name, target)
    (control / "Readiness.FCMacro").write_text(MACRO, encoding="utf-8")
    return control


def _run(work, identity):
    private = files._directory(work / "private")
    journal = {"phase": "runtime-preparation", "build": None, "assessment": {},
               "error": None, "memory_available_at_launch_bytes": None}
    try:
        _reserve(570 + 300 + 240)
        journal["build"] = build.prepare(work, identity["run_id"])
        journal["phase"] = "control-staging"
        control = _stage_control(private)
        journal["memory_available_at_launch_bytes"] = _reserve(300 + 210)
        journal["phase"] = "guarded-readiness"
        guard.run(work, journal["build"]["image_id"], control, journal["assessment"])
        journal["phase"] = "probe-evidence"
        receipt = probe.validate_receipt(json.loads(_read_bounded(
            private / "probe" / REPORT, probe.RECEIPT_LIMIT,
        )))
        require(receipt["status"] == "PASS", "Readiness probe gave a failure result")
        journal["phase"] = "complete"
    except build.BuildError as error:
        journal["error"] = error.stage
        return 1
    except Exception:
        journal["error"] = journal["phase"]
        return 1
    finally:
        files._record(work / "evidence" / "journal.json", journal)
    return 0


def _cleanup_call(cleanup, *args):
    try:
        return cleanup(*args)
    except Exception:
        return {}


def _scratch_cleanup(work):
    try:
        directories = ("private", "evidence", "display", "build-context", "buildx-config")
        for name in directories:
            path = work / name
            if os.path.lexists(path):
                shutil.rmtree(files._directory(path))
        owner = work / "build-owner.json"
        if os.path.lexists(owner):
            files._regular(owner)
            owner.unlink()
        return not any(work.iterdir())
    except (OSError, ValueError):
        return False


def _finish(work, identity, run_outcome):
    private = work / "private"
    journal, receipt = {}, None
    try:
        journal = files._read(work / "evidence" / "journal.json")
    except (OSError, ValueError):
        pass
    try:
        receipt = probe.validate_receipt(json.loads(_read_bounded(
            private / "probe" / REPORT, probe.RECEIPT_LIMIT,
        )))
    except (OSError, ValueError):
        pass
    guard_cleanup = _cleanup_call(guard.cleanup, work)
    build_cleanup = _cleanup_call(build.cleanup, work, identity["run_id"])
    known_guard_clean = all(guard_cleanup.get(name) is True for name in (
        "container", "deadline", "display",
    ))
    known_build_clean = all(build_cleanup.get(name) is True for name in (
        "builder", "cache", "image", "scratch",
    ))
    scratch_clean = known_guard_clean and known_build_clean and _scratch_cleanup(work)
    cleanup = {
        "container": guard_cleanup.get("container") is True,
        "deadline": guard_cleanup.get("deadline") is True,
        "display": guard_cleanup.get("display") is True,
        "builder": build_cleanup.get("builder") is True,
        "build_cache": build_cleanup.get("cache") is True,
        "images": build_cleanup.get("image") is True,
        "scratch": scratch_clean and build_cleanup.get("scratch") is True,
    }
    phase = journal.get("phase")
    assessment = journal.get("assessment", {})
    build_proof = journal.get("build")
    guard_proof = assessment.get("guard")
    try:
        build.validate_report(build_proof, identity["run_id"])
    except (build.BuildError, TypeError, ValueError):
        build_proof = None
    try:
        guard.validate_guard_report(guard_proof)
    except (guard.GuardFailure, TypeError, ValueError):
        guard_proof = None
    passed = (
        run_outcome == "success" and phase == "complete" and build_proof is not None
        and assessment.get("guard_stage") == "complete" and guard_proof is not None
        and receipt is not None and receipt["status"] == "PASS"
        and all(cleanup.values())
    )
    failure = journal.get("error")
    report = {
        "schema_version": 1, "identity": identity, "status": "PASS" if passed else "FAIL",
        "run_outcome": run_outcome if run_outcome in ("success", "failure", "cancelled")
        else "unavailable",
        "phase": phase if phase in PHASES else "unavailable",
        "failure": failure if failure in PHASES | build.ERROR_STAGES else None,
        "build": build_proof, "guard": guard_proof,
        "guard_stage": assessment.get("guard_stage"),
        "guard_failure": assessment.get("guard_failure"),
        "gate_failure": guard.public_gate_failure(assessment.get("gate_failure")),
        "docker_start_failure": guard.public_docker_start_failure(
            assessment.get("docker_start_failure"),
        ),
        "host_available_at_launch_bytes": journal.get("memory_available_at_launch_bytes"),
        "probe": receipt, "cleanup": cleanup,
    }
    encoded = (json.dumps(report, sort_keys=True, allow_nan=False) + "\n").encode()
    require(len(encoded) <= REPORT_LIMIT, "Readiness report exceeds byte limit")
    with (work / REPORT).open("xb") as stream:
        stream.write(encoded)


def _verify(work, identity, environ):
    require(environ.get("OCI390_UPLOAD") == environ.get("OCI390_READBACK") == "success"
            and shared._id(environ.get("OCI390_ARTIFACT_ID")), "Artifact transport failed")
    readback = files._directory(work / "readback")
    require({p.name for p in readback.iterdir()} == {REPORT}, "Unexpected artifact members")
    original = _read_bounded(work / REPORT, REPORT_LIMIT)
    require(_read_bounded(readback / REPORT, REPORT_LIMIT) == original,
            "Artifact readback differs")
    report = json.loads(original)
    require(report["identity"] == identity, "Readiness report identifies another execution")
    print("TRACKTEMPLATE_OCI390_PRESERVED_SHA256=" + hashlib.sha256(original).hexdigest())
    return 0 if report["status"] == "PASS" else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "run", "finish", "verify"))
    args = parser.parse_args()
    os.umask(0o077)
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    try:
        work, identity = _dispatch(os.environ)
        if args.stage == "prepare":
            _prepare(work)
            return 0
        files._directory(work)
        if args.stage == "run":
            return _run(work, identity)
        if args.stage == "finish":
            _finish(work, identity, os.environ.get("OCI390_RUN_OUTCOME"))
            return 0
        return _verify(work, identity, os.environ)
    except Exception:
        print(f"TRACKTEMPLATE_OCI390_ENTRY_FAILURE={args.stage}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
