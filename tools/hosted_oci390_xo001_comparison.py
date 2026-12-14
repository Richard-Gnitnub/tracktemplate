"""Coordinate one hosted OCI comparison using the retained XO-001 SVG proof."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import resource
import shutil
import sys
import tarfile
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools import hosted_c12_bc_validation as files  # noqa: E402
from tools import hosted_oci390_guard as guard  # noqa: E402
from tools import hosted_oci390_readiness as host  # noqa: E402
from tools import hosted_oci390_xo001_menu as menu  # noqa: E402
from tools import hosted_oci390_xo001_probe as probe  # noqa: E402
from tools import hosted_oci390_xo001_stage as staging  # noqa: E402
from tools import hosted_transition_performance as shared  # noqa: E402
from tools import hosted_xo001_svg_validation as xo001  # noqa: E402
from tools import l1_private_payload as payload  # noqa: E402
from tools import stage_xo001_svg_workbench as original_staging  # noqa: E402
from tools.oci390 import build, retained_delivery, retained_image  # noqa: E402


REF = "refs/heads/agent/oci390-xo001-comparison"
MAIN_REF = "refs/heads/main"
JOB = "oci390-xo001-comparison"
SCOPE = "ISSUE-390-OCI-XO001-COMPARISON-001"
MENU_SCOPE = "ISSUE-390-OCI-XO001-MENU-001"
CONFIRMATION_SCOPE = "ISSUE-266-OCI-XO001-CONFIRMATION-001"
CONFIRMATION_DECISION = "D-GOV-028"
CONFIRMATION_PANEL = "reference/current/PHASE_EVIDENCE.md#oci-xo001-confirmation-panel"
ARCHIVE = xo001.ARCHIVE
REPORT = "result.json"
BASELINE = {"run_id": 49150617168, "artifact_id": 16691647887,
            "report_sha256": "5a8b23a9944ae17b3f6d34df8a16c2c74f440795849ad06a1d2512248d9e1f17"}
READINESS = {"run_id": 49268324658, "artifact_id": 16741178246,
             "commit": "337abd01ba22820ef56e58f088c80a9ed9a1be58",
             "report_sha256": "7168997c5509b2ee286b654da1381fdfc8184e294b1d8ade7eaec7a14b9b067f"}
CONTROL_FILES = (
    "tools/hosted_oci390_xo001_probe.py",
    "tools/hosted_oci390_xo001_menu.py",
    "tools/hosted_oci390_probe.py",
    "tests/hosted_l1_gui_suite.py",
)
MACRO = """import sys
from runpy import run_path

sys.dont_write_bytecode = True
run_path('/control/tools/hosted_oci390_xo001_probe.py')['start']()
"""
PHASES = {"runtime-preparation", "control-staging", "guarded-comparison", "complete"}
GUARD_STAGES = {"preflight", "display", "gate", "probe", "complete"}
require = files.require

# These lines identify operations in the exact frozen driver. Check its
# digest before interpreting any traceback, including one from cleanup.
SOURCE_STAGE = "open-reviewed-source"
SOURCE_CHECKS = (
    (364, 366, "import-addon"),
    (368, 369, "open-document"),
    (371, 378, "check-document"),
    (379, 382, "select-outline"),
    (383, 384, "activate-menu"),
    (386, 393, "read-source"),
    (394, 395, "load-svg-writer"),
    (396, 397, "check-svg-style"),
    (399, 399, "discover-formats"),
    (448, 450, "close-document"),
)
DRIVER_FRAME = re.compile(
    rf'  File "/evidence/{re.escape(original_staging.DRIVER)}", '
    r'line ([0-9]{1,4}), in exercise'
)


# These call sites belong to the frozen helper shared with Flatpak.
# Interpret them only after checking the staged files against the manifest.
MENU_HELPER = "freecad_gui_validate_development_transition_editor.py"
MENU_FRAME = re.compile(
    rf'  File "/evidence/{re.escape(MENU_HELPER)}", '
    r'line ([0-9]{1,4}), in (_menu_action|_menu_state|_wait_for_menu_action|<listcomp>)'
)
REQUIRE_FRAME = (
    f'  File "/evidence/{original_staging.WORKBENCH_HELPER}", '
    'line 34, in _require'
)
MENU_CHECKS = {
    ("_menu_action", 43): ("workbench-menu-lookup", ()),
    ("_menu_action", 47): ("selected-export-action-lookup", ()),
    ("_wait_for_menu_action", 97): (
        "active-target", ("app_document_matches", "gui_document_matches",
                          "workbench_matches"),
    ),
    ("_wait_for_menu_action", 100): (
        "action-availability", ("menu_enabled", "menu_visible", "command_active"),
    ),
}
# Python 3.11 can put menu lookups in a separate list comprehension frame.
# Python 3.12 can report the same source lines directly in _menu_action.
MENU_CALLS = {
    **{(name, line): "read-workbench-menu"
       for name in ("_menu_action", "<listcomp>") for line in (41, 42)},
    **{(name, line): "read-selected-export-action"
       for name in ("_menu_action", "<listcomp>") for line in (45, 46)},
    ("_menu_state", 54): "read-active-app-document",
    ("_menu_state", 55): "read-active-gui-document",
    ("_menu_state", 56): "read-active-workbench",
    ("_menu_state", 58): "read-active-app-document",
    ("_menu_state", 60): "read-active-gui-document",
    ("_menu_state", 64): "read-command-active",
    ("_menu_state", 65): "read-action-enabled",
    ("_menu_state", 66): "read-action-visible",
    ("_wait_for_menu_action", 81): "read-target-document",
    ("_wait_for_menu_action", 90): "wait-for-gui-events",
}
MENU_REFRESH_SECONDS = 1  # ACTION_REFRESH_LIMIT_SECONDS in the pinned helper.


def _require_confirmation_decision():
    registry = files._read(ROOT / "reference/current/gate-decisions.json")
    matches = [item for item in registry["decisions"] if item["id"] == CONFIRMATION_DECISION]
    require(
        len(matches) == 1 and matches[0]["status"] == "Accepted"
        and matches[0]["panel_required_under_current_policy"] is True
        and matches[0]["panel_record"] == CONFIRMATION_PANEL,
        "OCI confirmation decision differs",
    )


def _dispatch(environ):
    ref = environ.get("GITHUB_REF")
    confirmation = ref == MAIN_REF
    expected = dict(
        shared.HOST_IDENTITY, GITHUB_REF=ref, GITHUB_JOB=JOB,
        GITHUB_WORKFLOW_REF=f"{shared.REPOSITORY}/{host.WORKFLOW}@{ref}",
    )
    require(
        ref in (REF, MAIN_REF) and os.getuid() != 0 and os.uname().machine == "x86_64"
        and all(environ.get(key) == value for key, value in expected.items())
        and not any(environ.get(key, "").lower() in ("1", "true") for key in (
            "RUNNER_DEBUG", "ACTIONS_STEP_DEBUG", "ACTIONS_RUNNER_DEBUG",
        )), "Expected first-attempt hosted comparison",
    )
    release = Path("/etc/os-release").read_text(encoding="utf-8")
    require(re.search(r"^ID=ubuntu$", release, re.MULTILINE)
            and re.search(r'^VERSION_ID="24\.04"$', release, re.MULTILINE),
            "Expected Ubuntu 24.04")
    event = files._read(Path(environ["GITHUB_EVENT_PATH"]))
    inputs, source = event["inputs"], environ["GITHUB_SHA"]
    workload = inputs.get("workload")
    require(
        shared._sha(source, 40) and source == environ.get("OCI390_DISPATCH_SHA")
        and source == inputs.get("xo001_dispatch_sha")
        and workload in ("xo001-svg", "xo001-menu")
        and inputs.get("stage") == "gui"
        and inputs.get("lifecycle_diagnostic") in (False, "false")
        and event["repository"]["full_name"] == shared.REPOSITORY
        and event["repository"]["private"] is False,
        "OCI comparison dispatch scope differs",
    )
    if confirmation:
        require(
            environ.get("GITHUB_REF_PROTECTED") == "true"
            and inputs.get("oci266_confirmation") in (True, "true")
            and workload == "xo001-svg" and source == environ.get("OCI266_REVIEWED_HEAD"),
            "Protected-main confirmation scope differs",
        )
        _require_confirmation_decision()
    else:
        require(inputs.get("oci266_confirmation") in (None, False, "false"),
                "OCI confirmation requires protected main")
    require(
        ROOT == files._directory(Path(environ["GITHUB_WORKSPACE"]))
        and files._git(ROOT, "rev-parse", "HEAD") == source
        and not files._git(ROOT, "status", "--porcelain=v1", "--untracked-files=all"),
        "Expected exact clean checkout",
    )
    run_id = environ["GITHUB_RUN_ID"]
    require(shared._id(run_id), "Invalid run identity")
    prefix = files._directory(Path(environ["RUNNER_TEMP"]))
    scope = MENU_SCOPE if workload == "xo001-menu" else SCOPE
    identity = {
        "scope": CONFIRMATION_SCOPE if confirmation else scope,
        "run_id": run_id, "attempt": 1, "dispatch_sha": source,
    }
    if confirmation:
        identity["decision"] = CONFIRMATION_DECISION
    return prefix / f"oci390-{run_id}", identity


def _stage_control(private, *, menu_only=False):
    control = private / "control"
    for name in CONTROL_FILES:
        target = control / name
        target.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
        files._regular(ROOT / name)
        shutil.copyfile(ROOT / name, target)
    macro = MACRO.replace("['start']()", "['start'](menu_only=True)") if menu_only else MACRO
    (control / "XO001.FCMacro").write_text(macro, encoding="utf-8")
    return control


def _stage_pin(work):
    sealed = files._directory(work / "private" / "stage")
    digest = sha256(host._read_bounded(
        sealed / original_staging.STAGE_MANIFEST, original_staging.STAGE_MANIFEST_MAX_BYTES,
    )).hexdigest()
    require(digest == staging.OCI_STAGE_SHA256, "Rebound stage differs")
    return sealed


def _acquire(work, token):
    started = time.monotonic()
    record = {"status": "FAIL", "asset": xo001.SOURCE}
    try:
        host._reserve(60 + 570 + 300 + 240)
        staging.acquire(work, token)
        _stage_pin(work)
        record.update(status="PASS", stage_sha256=staging.OCI_STAGE_SHA256)
    finally:
        record["elapsed_seconds"] = round(time.monotonic() - started, 3)
        files._record(work / "evidence" / "acquire.json", record)


def _run(work, identity, *, artifact_token=None, session_key=None):
    private = files._directory(work / "private")
    journal = {"phase": "runtime-preparation", "build": None, "assessment": {}}
    menu_only = identity["scope"] == MENU_SCOPE
    confirmation = identity["scope"] == CONFIRMATION_SCOPE
    try:
        acquired = files._read(work / "evidence" / "acquire.json")
        require(acquired["status"] == "PASS", "Input acquisition did not pass")
        _stage_pin(work)
        host._reserve(570 + 300 + 240)
        if confirmation:
            started = time.monotonic()
            image_tar = retained_delivery.acquire(
                work, artifact_token=artifact_token, session_key=session_key,
                deadline=started + build.PREPARATION_SECONDS - build.CLEANUP_SECONDS,
            )
            runtime = retained_image.prepare(work, identity["run_id"], image_tar, started=started)
            journal["retained_image"] = runtime
            image_tar.unlink()
        else:
            runtime = build.prepare(work, identity["run_id"])
            journal["build"] = runtime
        journal["phase"] = "control-staging"
        control = _stage_control(private, menu_only=menu_only)
        host._reserve(300 + 210)
        journal["phase"] = "guarded-comparison"
        guard.run_xo001(
            work, runtime["image_id"], control, journal["assessment"],
            menu_only=menu_only,
        )
        journal["phase"] = "complete"
    except build.BuildError as error:
        journal["build_error"] = error.stage
        return 1
    except Exception:
        return 1
    finally:
        files._record(work / "evidence" / "journal.json", journal)
    return 0


def _read_mapping(path):
    try:
        value = files._read(path)
    except (OSError, ValueError):
        return {}
    return value if type(value) is dict else {}


def _menu_diagnostic(stage, result, frames):
    assertion_error = len(frames) >= 2 and frames[-1] == REQUIRE_FRAME
    if assertion_error:
        frame = MENU_FRAME.fullmatch(frames[-2])
    else:
        frame = next((match for entry in reversed(frames)
                      if (match := MENU_FRAME.fullmatch(entry)) is not None),
                     None)
    if frame is None:
        return {"capture": "helper-frame-unavailable"}
    location = (frame[2], int(frame[1]))
    check = MENU_CHECKS.get(location) if assertion_error else MENU_CALLS.get(location)
    if check is None:
        return {"capture": "unrecognized-helper-frame"}
    try:
        inputs = probe.read_scope(stage)["inputs"]
        for name in (MENU_HELPER, original_staging.WORKBENCH_HELPER):
            pin = inputs[name]
            payload = host._read_bounded(stage / name, pin["bytes"])
            if original_staging._identity(payload) != pin:
                return {"capture": "helper-identity-unverified"}
    except (OSError, ValueError, KeyError, TypeError, AssertionError, RecursionError):
        return {"capture": "helper-identity-unverified"}

    if not assertion_error:
        return {"call": check}
    assertion, predicates = check
    diagnostic = {"assertion": assertion}
    if not predicates:
        return diagnostic
    refresh = result.get("menu_action_refresh")
    if type(refresh) is not dict:
        return diagnostic
    after = refresh.get("after")
    if type(after) is not dict or any(
        type(after.get(key)) is not bool for key in predicates
    ):
        return diagnostic
    failed = [key for key in predicates if not after[key]]
    if assertion == "action-availability":
        elapsed = refresh.get("elapsed_seconds")
        if type(elapsed) not in (int, float) or not 0 <= elapsed < float("inf"):
            return diagnostic
        if elapsed > MENU_REFRESH_SECONDS:
            failed.append("refresh_deadline")
    if failed:
        diagnostic["failed_predicates"] = failed
    return diagnostic


def _driver_diagnostic(stage):
    try:
        result = json.loads(host._read_bounded(
            stage / REPORT, xo001.REPORT_LIMIT,
        ))
    except (OSError, ValueError, RecursionError):
        return None, None
    if type(result) is not dict:
        return None, None
    checkpoint = result.get("stage")
    if type(checkpoint) is not str or checkpoint not in xo001.DRIVER_STAGES:
        return None, None
    trace = result.get("diagnostic")
    if (checkpoint != SOURCE_STAGE or result.get("status") != "FAIL"
            or type(trace) is not str):
        return checkpoint, None

    pin = original_staging.DRIVER_IDENTITY
    try:
        driver = host._read_bounded(stage / original_staging.DRIVER, pin["bytes"])
    except (OSError, ValueError):
        return checkpoint, None
    if len(driver) != pin["bytes"] or sha256(driver).hexdigest() != pin["sha256"]:
        return checkpoint, None

    # A document-close exception can follow the original error in the
    # formatted chain. Take the first matching operation. Discard all text.
    for block in trace.split("Traceback (most recent call last):\n")[1:]:
        operation = None
        frames = []
        for line in block.splitlines():
            if line.startswith('  File "'):
                frames.append(line)
            frame = DRIVER_FRAME.fullmatch(line)
            if frame is not None:
                number = int(frame[1])
                operation = next(
                    (name for first, last, name in SOURCE_CHECKS
                     if first <= number <= last), None,
                )
            elif line and not line[0].isspace():
                if operation is not None:
                    category = line.partition(":")[0]
                    if category == "ModuleNotFoundError":
                        category = "ImportError"
                    if category not in probe.native.ERROR_NAMES:
                        category = "OtherError"
                    error = {"operation": operation, "error_class": category}
                    if operation == "activate-menu" and category == "RuntimeError":
                        error["menu_check"] = _menu_diagnostic(stage, result, frames)
                    return checkpoint, error
                break
    return checkpoint, None


def _read_live_readiness(stage):
    try:
        record = json.loads(host._read_bounded(stage / probe.RECEIPT, 8192))
        scope = probe.read_scope(stage) if record["status"] == "PASS" else None
        return probe.validate_receipt(record, scope)
    except (OSError, ValueError, TypeError, KeyError, AssertionError):
        return None


def _menu_receipt(record):
    receipt = menu.validate_report(record)
    require(receipt["fixture_sha256"] in (None, original_staging.FIXTURE_IDENTITY["sha256"]),
            "Menu report fixture differs")
    return receipt


def _read_menu_receipt(stage):
    try:
        return _menu_receipt(json.loads(host._read_bounded(stage / menu.REPORT, 2048)))
    except (*xo001.STAGE_ERRORS, RecursionError):
        return None


def _menu_output_unchanged(stage):
    try:
        outputs = files._directory(stage / "exports")
        witness = Path(original_staging.PRIOR_WITNESS)
        previous = files._directory(stage / witness.parent)
        return (
            {path.name for path in outputs.iterdir()} == {previous.name}
            and {path.name for path in previous.iterdir()} == {witness.name}
            and host._read_bounded(stage / witness, 64) == b"Prior export witness\n"
        )
    except (OSError, ValueError):
        return False


def _prove_outputs(work):
    sealed = _stage_pin(work)
    published = Path("/evidence/exports")
    proof = xo001._proof(
        sealed, xo001.RESULT_SENTINEL, installed_sha256=staging.OCI_INSTALLED_SHA256,
        publication_root=published,
    )
    binding = files._read(sealed / original_staging.STAGE_MANIFEST)
    directory, identities = xo001._export_files(
        sealed, proof["output_directory"], binding["xo_svg_reference"],
        publication_root=published,
    )
    require(identities == proof["files"] and set(identities) == xo001.EXPORTS,
            "Preservable exports changed")
    exports = {}
    for name, identity in identities.items():
        data = host._read_bounded(directory / name, xo001.EXPORT_LIMIT)
        require(xo001._identity(data) == {key: identity[key] for key in ("bytes", "sha256")},
                "Preservable bytes changed")
        exports[name] = data
    return proof, exports


def _cleanup(work, run_id, *, confirmation=False):
    guarded = host._cleanup_call(guard.cleanup, work)
    retire_image = retained_image.cleanup if confirmation else build.cleanup
    built = host._cleanup_call(retire_image, work, run_id)
    cleanup = {
        "container": guarded.get("container") is True,
        "deadline": guarded.get("deadline") is True,
        "display": guarded.get("display") is True,
        "builder": built.get("builder") is True,
        "build_cache": built.get("cache") is True,
        "images": built.get("image") is True,
        "scratch": False,
    }
    if all(value for name, value in cleanup.items() if name != "scratch"):
        try:
            sealed = work / "private" / "stage"
            if os.path.lexists(sealed):
                files._directory(sealed)
                original_staging._discard_stage(sealed, sealed.lstat())
            cleanup["scratch"] = built.get("scratch") is True and host._scratch_cleanup(work)
        except (OSError, ValueError):
            pass
    return cleanup


def _finish(work, identity, outcome):
    acquired = _read_mapping(work / "evidence" / "acquire.json")
    journal = _read_mapping(work / "evidence" / "journal.json")
    assessment = journal.get("assessment", {})
    phase, guard_stage = journal.get("phase"), assessment.get("guard_stage")
    confirmation = identity["scope"] == CONFIRMATION_SCOPE
    runtime_key = "retained_image" if confirmation else "build"
    runtime_proof, guard_proof = journal.get(runtime_key), assessment.get("guard")
    runtime_check = retained_image.validate_report if confirmation else build.validate_report
    try:
        runtime_check(runtime_proof, identity["run_id"])
    except (ValueError, TypeError):
        runtime_proof = None
    try:
        guard.validate_guard_report(guard_proof)
    except (guard.GuardFailure, ValueError, TypeError):
        guard_proof = None
    sealed = work / "private" / "stage"
    receipt = _read_live_readiness(sealed)
    menu_only = identity["scope"] == MENU_SCOPE
    driver_stage, driver_error = (None, None) if menu_only else _driver_diagnostic(sealed)
    menu_result = _read_menu_receipt(sealed) if menu_only else None
    acquire_stage = _read_mapping(work / "evidence" / "acquire-result.json").get("stage")
    proof, exports = None, {}
    proved = False
    if (
        outcome == "success" and phase == "complete"
        and acquired.get("status") == "PASS" and runtime_proof is not None
        and guard_stage == "complete" and guard_proof is not None
        and assessment.get("xo001_sentinels") is True
        and receipt is not None and receipt["status"] == "PASS"
    ):
        if menu_only:
            proved = (menu_result is not None and menu_result["status"] == "PASS"
                      and _menu_output_unchanged(sealed))
        else:
            try:
                proof, exports = _prove_outputs(work)
                proved = proof is not None
            except (*xo001.STAGE_ERRORS, KeyError, AttributeError):
                pass
    cleanup = _cleanup(work, identity["run_id"], confirmation=confirmation)
    passed = proved and all(cleanup.values())
    build_error = journal.get("build_error")
    report = {
        "schema_version": 1, "identity": identity, "status": "PASS" if passed else "FAIL",
        "run_outcome": outcome if outcome in shared.STATES else "unavailable",
        "phase": phase if phase in PHASES else "unavailable",
        "baseline": BASELINE, "reviewed_readiness": READINESS,
        "asset": xo001.SOURCE, "stage_sha256": staging.OCI_STAGE_SHA256,
        "acquisition": {
            "status": "PASS" if acquired.get("status") == "PASS" else "FAIL",
            "elapsed_seconds": acquired.get("elapsed_seconds"),
            "stage": acquire_stage if acquire_stage in {"download", "rebind", "complete"}
            else None,
        },
        "build": runtime_proof if not confirmation else None,
        "build_error": build_error if not confirmation and build_error in build.ERROR_STAGES else None,
        "guard": guard_proof, "guard_stage": guard_stage if guard_stage in GUARD_STAGES else None,
        "gate_failure": guard.public_gate_failure(assessment.get("gate_failure")),
        "docker_start_failure": guard.public_docker_start_failure(
            assessment.get("docker_start_failure"),
        ),
        "live_readiness": receipt,
        "driver_stage": driver_stage, "driver_error": driver_error,
        "proof": proof if passed else None, "cleanup": cleanup,
    }
    if confirmation:
        error_stages = retained_delivery.ERROR_STAGES | retained_image.ERROR_STAGES
        report["retained_image"] = runtime_proof
        report["retained_image_error"] = build_error if build_error in error_stages else None
    if menu_only:
        report["menu_diagnostic"] = menu_result
    data = original_staging._json_bytes(report)
    require(len(data) <= xo001.REPORT_LIMIT, "Comparison report exceeds byte limit")
    with tarfile.open(work / ARCHIVE, "x", format=tarfile.USTAR_FORMAT) as archive:
        payload._add_bytes(archive, REPORT, data)
        if passed:
            for name, content in sorted(exports.items()):
                payload._add_bytes(archive, name, content)


def _verify(work, identity, environ):
    require(environ.get("OCI390_UPLOAD") == environ.get("OCI390_READBACK") == "success"
            and shared._id(environ.get("OCI390_ARTIFACT_ID")), "Artifact transport failed")
    readback = files._directory(work / "readback")
    require({p.name for p in readback.iterdir()} == {ARCHIVE}, "Unexpected artifact members")
    bound = xo001.REPORT_LIMIT + len(xo001.EXPORTS) * xo001.EXPORT_LIMIT + 10_240
    original = host._read_bounded(work / ARCHIVE, bound)
    require(host._read_bounded(readback / ARCHIVE, bound) == original,
            "Artifact readback differs")
    archive, members = payload._archive_records(readback / ARCHIVE)
    with archive:
        result = archive.getmember(REPORT)
        require(0 < result.size <= xo001.REPORT_LIMIT, "Public result exceeds bound")
        with archive.extractfile(result) as stream:
            record = json.load(stream)
        require(record["identity"] == identity, "Comparison identifies another execution")
        passed = record["status"] == "PASS"
        if passed and identity["scope"] == CONFIRMATION_SCOPE:
            require(record["build"] is None, "Confirmation unexpectedly rebuilt the image")
            retained_image.validate_report(record["retained_image"], identity["run_id"])
        menu_only = identity["scope"] == MENU_SCOPE
        names = {REPORT} | (xo001.EXPORTS if passed and not menu_only else set())
        require({member.name for member in members} == names, "Unexpected evidence members")
        if menu_only:
            diagnostic = record["menu_diagnostic"]
            require(record["proof"] is None, "Menu check cannot prove an export")
            if diagnostic is not None:
                _menu_receipt(diagnostic)
            require(not passed or (diagnostic is not None and diagnostic["status"] == "PASS"),
                    "Missing successful menu evidence")
        elif passed:
            for name in xo001.EXPORTS:
                member = archive.getmember(name)
                require(0 < member.size <= xo001.EXPORT_LIMIT, "Published export exceeds bound")
                with archive.extractfile(member) as stream:
                    expected = record["proof"]["files"][name]
                    require(xo001._identity(stream.read()) == {
                        key: expected[key] for key in ("bytes", "sha256")
                    }, "Published export identity differs")
    print("TRACKTEMPLATE_OCI390_XO001_PRESERVED_SHA256=" + sha256(original).hexdigest())
    return 0 if passed else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "acquire", "run", "finish", "verify"))
    args = parser.parse_args()
    os.umask(0o077)
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    try:
        work, identity = _dispatch(os.environ)
        if args.stage == "prepare":
            host._prepare(work)
            return 0
        files._directory(work)
        if args.stage == "acquire":
            _acquire(work, os.environ["XO001_READ_TOKEN"])
            return 0
        if args.stage == "run":
            return _run(
                work, identity, artifact_token=os.environ.pop("OCI266_READ_TOKEN", None),
                session_key=os.environ.pop("OCI266_IMAGE_SESSION_KEY", None),
            )
        if args.stage == "finish":
            _finish(work, identity, os.environ.get("OCI390_RUN_OUTCOME"))
            return 0
        return _verify(work, identity, os.environ)
    except Exception:
        print(f"TRACKTEMPLATE_OCI390_XO001_ENTRY_FAILURE={args.stage}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
