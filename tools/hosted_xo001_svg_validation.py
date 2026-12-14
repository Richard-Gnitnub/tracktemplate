"""Coordinate one bound, public XO-001 SVG Workbench check on GitHub."""

import argparse
from functools import partial
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import resource
import signal
import sys
import tarfile
import time
from unittest.mock import patch
from urllib.error import URLError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True

from tests.hosted_l1_gui_suite import validate_gl  # noqa: E402
from tests.hosted_xo001_svg_gui import MODAL_MARKER, MODAL_STATES, RUNTIME_CHECKS  # noqa: E402
from tools import check_xo001_svg_evidence as checker  # noqa: E402
from tools import freecad_validation_guard as guard  # noqa: E402
from tools import hosted_c12_bc_validation as controls  # noqa: E402
from tools import hosted_l1_gui_install as installer  # noqa: E402
from tools import hosted_l1_gui_validation as gui  # noqa: E402
from tools import hosted_l1_private_validation as native  # noqa: E402
from tools import hosted_transition_performance as shared  # noqa: E402
from tools import l1_private_payload as payload  # noqa: E402
from tools import stage_xo001_svg_workbench as stage  # noqa: E402

require = gui.require
REF = "refs/heads/agent/xo001-svg-hosted"
WORKFLOW = ".github/workflows/l1-gui-validation.yml"
ENTRY = ROOT / "tests/hosted_xo001_svg_gui.py"
SOURCE = {
    "asset_id": 875486076, "bytes": 13_639_680,
    "sha256": "efe94315844f27dfd1812d7acf5a49bb90d5b5146318cce39a7bdd5ecd0e5ef4",
}
MANIFEST = {
    "bytes": 2650,
    "sha256": "ac307e5b46ada821e9b168827449a59938146a9f70b8a1871ffc203680e1d1d9",
}
MEMBERS = {
    "input.FCStd": stage.FIXTURE_IDENTITY,
    (stage.ADDON_ROOT / stage.CONTRACT).as_posix(): stage.TEST_CONTRACT_IDENTITY,
    stage.STAGE_MANIFEST: MANIFEST,
}
HOST_FILES = {
    "Mod/Draft/importSVG.py": stage.SVG_WRITER_SHA256,
    "lib/Part.so": "a5781e0febf5fcd4d5cd3db92cca31acc1052beecef1bf9e74bb8dbe109df9fd",
}
FREECAD_SECONDS = 300
DISPLAY_SECONDS = 1000
ACQUIRE_SECONDS = 60
JOB_SECONDS = 1800
RESERVE = 8192 * 1024**2
LIMITS = guard.ValidationLimits(4096, FREECAD_SECONDS)
ARCHIVE = "publication.tar"
REPORT_LIMIT = 64 * 1024
EXPORT_LIMIT = 4 * 1024**2
EXPORTS = {checker.SVG_BASENAME, checker.CSV_BASENAME}
READINESS_SENTINEL = b"TRACKTEMPLATE_XO001_HOST_READY"
RESULT_SENTINEL = stage.SENTINEL.encode()
DRIVER_STAGES = {
    "verify-installed-addon", "open-reviewed-source", "trigger-svg-once",
    "verify-svg-and-csv", "complete",
}
STAGE_ERRORS = (*controls.STAGE_ERRORS, AssertionError, URLError)
PREPARE_FAILURES = {
    "First-attempt hosted XO-001 job required": "host-identity",
    "Ubuntu 24.04 required": "runner-release",
    "XO-001 dispatch scope differs": "dispatch-scope",
    "Exact clean checkout required": "checkout",
    "Entry is unavailable": "entry",
    "Invalid run identity": "run-identity",
    "Insufficient bounded job time": "job-time",
    "Host memory reserve absent": "memory-reserve",
}
PROFILE_ENV = {
    "FREECAD_USER_HOME": "user-home", "FREECAD_USER_DATA": "user-data",
    "FREECAD_USER_TEMP": "temp", "XDG_CACHE_HOME": "xdg-cache",
    "XDG_CONFIG_HOME": "xdg-config", "XDG_DATA_HOME": "xdg-data",
    "PYTHONPYCACHEPREFIX": "python-cache",
}
XDG_VARS = ("XDG_CONFIG_HOME", "XDG_DATA_HOME", "XDG_CACHE_HOME")
XDG_HANDOFF = (
    'for path in "$1" "$2" "$3"; do '
    'if [ ! -d "$path" ] || [ -L "$path" ]; then '
    'echo "The isolated XDG directory is unavailable" >&2; exit 125; '
    'fi; done; '
    'export XDG_CONFIG_HOME="$1" XDG_DATA_HOME="$2" XDG_CACHE_HOME="$3"; '
    'shift 3; '
)
USER_CONFIG = """<?xml version="1.0" encoding="UTF-8" standalone="no" ?>
<FCParameters><FCParamGroup Name="Root"><FCParamGroup Name="BaseApp">
<FCParamGroup Name="Preferences"><FCParamGroup Name="General">
<FCText Name="AutoloadModule">PartDesignWorkbench</FCText>
<FCText Name="LastModule">PartDesignWorkbench</FCText>
</FCParamGroup></FCParamGroup></FCParamGroup></FCParamGroup></FCParameters>
"""
SYSTEM_CONFIG = """<?xml version="1.0" encoding="UTF-8" standalone="no" ?>
<FCParameters><FCParamGroup Name="Root"/></FCParameters>
"""


def _host(environ):
    expected = dict(
        shared.HOST_IDENTITY, GITHUB_REF=REF, GITHUB_JOB="xo001-svg-gui",
        GITHUB_WORKFLOW_REF=f"{shared.REPOSITORY}/{WORKFLOW}@{REF}",
    )
    require(
        os.getuid() != 0 and os.uname().machine == "x86_64"
        and all(environ.get(key) == value for key, value in expected.items())
        and not any(environ.get(key, "").lower() in ("1", "true") for key in (
            "RUNNER_DEBUG", "ACTIONS_STEP_DEBUG", "ACTIONS_RUNNER_DEBUG",
        )), "First-attempt hosted XO-001 job required",
    )
    release = Path("/etc/os-release").read_text(encoding="utf-8")
    require(re.search(r"^ID=ubuntu$", release, re.MULTILINE)
            and re.search(r'^VERSION_ID="24\.04"$', release, re.MULTILINE),
            "Ubuntu 24.04 required")
    event = controls._read(Path(environ["GITHUB_EVENT_PATH"]))
    inputs, source = event["inputs"], environ["GITHUB_SHA"]
    require(
        shared._sha(source, 40) and source == environ.get("XO001_DISPATCH_SHA")
        and source == inputs.get("xo001_dispatch_sha")
        and inputs.get("workload") == "xo001-svg" and inputs.get("stage") == "gui"
        and inputs.get("lifecycle_diagnostic") in (False, "false")
        and event["repository"]["full_name"] == shared.REPOSITORY
        and event["repository"]["private"] is False,
        "XO-001 dispatch scope differs",
    )
    workspace = controls._directory(Path(environ["GITHUB_WORKSPACE"]))
    require(
        ROOT == workspace and controls._git(ROOT, "rev-parse", "HEAD") == source
        and not controls._git(ROOT, "status", "--porcelain=v1", "--untracked-files=all"),
        "Exact clean checkout required",
    )
    require(controls._regular(ENTRY).st_size > 0, "Entry is unavailable")
    run = environ["GITHUB_RUN_ID"]
    require(shared._id(run), "Invalid run identity")
    parent = controls._directory(Path(environ["RUNNER_TEMP"]))
    return parent / ("l1-gui-" + run), {
        "scope": "XO-001-SVG-HOSTED-001", "run_id": run, "attempt": 1,
        "dispatch_sha": source, "addon_source_sha": stage.SOURCE_COMMIT,
    }


def _job_time(required_seconds):
    start = int(os.environ["L1_JOB_START_SECONDS"])
    require(0 <= time.time() - start <= JOB_SECONDS - required_seconds,
            "Insufficient bounded job time")


def _require_memory():
    require(shared._host_memory()["MemAvailable"] >= RESERVE,
            "Host memory reserve absent")


def _prepare(work, identity):
    _job_time(installer.RUNTIME_SECONDS + ACQUIRE_SECONDS + FREECAD_SECONDS + 120)
    _require_memory()
    work.mkdir(mode=0o700)
    (work / "evidence").mkdir(mode=0o700)
    (work / "private").mkdir(mode=0o700)
    controls._record(work / "identity.json", identity)


def _install_script():
    # The asset and historical Addon stay in the owned runner scratch root.
    trailing = (
        'test ! -e /home/richard\n'
        'sudo -n install -d -m 700 -o "$(id -u)" -g "$(id -g)" /home/richard\n'
    )
    script = gui._b8_install_script()
    require(script.endswith(trailing), "Unexpected installer staging")
    return script.removesuffix(trailing)


def _identity(data):
    return {"bytes": len(data), "sha256": sha256(data).hexdigest()}


def _extract(source, destination):
    """Extract only the frozen exact three ordinary members."""
    require(controls._regular(source).st_size == SOURCE["bytes"]
            and gui.digest(source) == SOURCE["sha256"], "Input archive differs")
    archive, members = payload._archive_records(source)
    with archive:
        require({member.name for member in members} == MEMBERS.keys(),
                "Unexpected transfer members")
        contents = {}
        for member in members:
            pin = MEMBERS[member.name]
            require(member.size == pin["bytes"], "Transfer size differs")
            with archive.extractfile(member) as stream:
                contents[member.name] = stream.read(pin["bytes"] + 1)
            require(_identity(contents[member.name]) == pin, "Transfer hash differs")
    destination.mkdir(mode=0o700)
    for name, data in contents.items():
        path = destination / name
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        stage._write_new(path, data)


def _acquire(work):
    controls._start(work, "acquire")
    record = {"status": "FAIL", "stage": "download"}
    private = work / "private"
    try:
        source = private / "inputs.tar"
        previous = signal.signal(signal.SIGALRM, controls._asset_timeout)
        try:
            signal.alarm(ACQUIRE_SECONDS)
            native.download_asset(SOURCE, source, maximum_bytes=SOURCE["bytes"],
                                  token=os.environ["XO001_READ_TOKEN"])
        finally:
            signal.alarm(0)
            signal.signal(signal.SIGALRM, previous)
        record["stage"] = "rebind"
        transfer = private / "transfer"
        _extract(source, transfer)
        rebound = stage.rebind(ROOT, private / "stage", transfer=transfer,
                               stage_manifest_sha256=MANIFEST["sha256"])
        require(rebound["execution_authorised"] is False
                and rebound["format"] == "SVG" and rebound["csv"] is True
                and rebound["installed_file_count"] == 158, "Stage identity differs")
        record.update(status="PASS", stage="complete", asset=SOURCE,
                      stage_manifest_sha256=MANIFEST["sha256"])
    finally:
        controls._record(work / "evidence/acquire-result.json", record)


def _bound_runtime():
    deployment = gui.verify_runtime_deployment(
        stage.RUNTIME["app_commit"], stage.RUNTIME["platform_commit"],
    )
    location = Path(native.command(
        "flatpak", "info", "--system", "--show-location", guard.APP_ID,
    )).resolve(strict=True)
    require(location.is_relative_to("/var/lib/flatpak")
            and location.name == stage.RUNTIME["app_commit"],
            "Flatpak app deployment differs")
    for name, pin in HOST_FILES.items():
        require(gui.digest(location / "files/freecad" / name) == pin,
                "Installed host file differs")
    return {**deployment, "host_file_sha256": HOST_FILES}


def _profile_launch(work, sealed, macro):
    """Bind the staged profile and display with no ambient credentials."""
    clean = {name: os.environ[name] for name in (
        "HOME", "USER", "LOGNAME", "XDG_RUNTIME_DIR", "DBUS_SESSION_BUS_ADDRESS",
    )}
    clean.update(PATH="/usr/bin:/bin", LANG="C.UTF-8")
    child = {name: os.environ[name] for name in (
        "GITHUB_ACTIONS", "GITHUB_RUN_ID", "GITHUB_SHA", "GITHUB_RUN_ATTEMPT",
    )}
    profile = sealed / "profile"
    child.update({name: str(profile / path) for name, path in PROFILE_ENV.items()})
    child.update(
        DISPLAY=gui.DISPLAY, XAUTHORITY=str(work / "display/Xauthority"),
        QT_QPA_PLATFORM="xcb", LIBGL_ALWAYS_SOFTWARE="1", GALLIUM_DRIVER="llvmpipe",
        OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1",
        PYTHONOPTIMIZE="0", PYTHONPATH="",
    )
    clean.update({name: child[name] for name in ("DISPLAY", "XAUTHORITY")})
    arguments = ["/usr/bin/flatpak", "run", "--command=FreeCAD"]
    arguments.extend(f"--env={name}={value}" for name, value in child.items())
    arguments.extend((guard.APP_ID, "--user-cfg", str(profile / "user.cfg"),
                      "--system-cfg", str(profile / "system.cfg"), str(macro)))
    return arguments, clean


def _xdg_payload_command(build_payload, argv, *, profile):
    """Restore the staged XDG paths between sandbox setup and FreeCAD."""
    command = build_payload(argv)
    app_index = command.index(guard.APP_ID)
    stop = 'echo TT_SCOPE_GATE_READY; kill -STOP "$$"; '
    release = 'echo TT_SCOPE_GATE_RELEASED; exec "$@"'
    require(command[app_index - 1:app_index + 5] == [
        "--command=sh", guard.APP_ID, "-c", stop + release,
        "tracktemplate-validation-gate", "FreeCAD",
    ], "Unexpected guarded XO-001 entry")
    require(profile.is_dir() and profile.resolve() == profile,
            "Expected a direct staged profile directory")
    options = command[2:app_index - 1]
    paths = []
    for name in XDG_VARS:
        path = profile / PROFILE_ENV[name]
        require(path.is_dir() and path.resolve() == path,
                f"The staged {name} directory is unavailable")
        prefix = f"--env={name}="
        require([item for item in options if item.startswith(prefix)]
                == [f"{prefix}{path}"], f"The staged {name} option differs")
        paths.append(str(path))

    # Flatpak applies its XDG defaults after processing command-line --env.
    return [
        *command[:app_index + 2], stop + XDG_HANDOFF + release,
        command[app_index + 3], *paths, *command[app_index + 4:],
    ]


def _create_entry(work, sealed):
    profile = sealed / "profile"
    stage._write_new(profile / "user.cfg", USER_CONFIG.encode())
    stage._write_new(profile / "system.cfg", SYSTEM_CONFIG.encode())
    macro = work / "private/check-xo001-svg.FCMacro"
    # The checkout would shadow the installed Addon on FreeCAD's search path.
    stage._write_new(macro, (
        "import runpy\nimport sys\n"
        "from pathlib import Path\n"
        "sys.dont_write_bytecode = True\n"
        f"runpy.run_path({str(ENTRY)!r})['start'](Path({str(sealed)!r}))\n"
    ).encode())
    return macro


def _readiness(path, log):
    report = controls._read(path)
    require(report.keys() == {
        "schema_version", "status", "stage", "runtime", "renderer",
        "error_class", "documents_remaining",
    } and report["schema_version"] == 1 and report["status"] == "PASS"
        and report["stage"] == "complete" and report["runtime"] == stage.RUNTIME
        and report["error_class"] is None and report["documents_remaining"] == 0
        and log.count(READINESS_SENTINEL) == 1, "Live hosted readiness absent")
    validate_gl(report["renderer"])
    return report


def _export_files(sealed, published, reference, *, publication_root=None):
    require(re.fullmatch(r"Selected_Export_[a-f0-9]{32}", published),
            "Unexpected published output")
    output = controls._directory(sealed / "exports" / published)
    require(all(0 < controls._regular(output / name).st_size <= EXPORT_LIMIT
                for name in EXPORTS), "Output file exceeds bounds")
    published_folder = None if publication_root is None else publication_root / published
    return output, checker.check_xo001_svg_files(
        output, reference, include_csv=True, published_folder=published_folder,
    )


def _proof(sealed, stdout, *, installed_sha256=stage.INSTALLED_MANIFEST_SHA256,
           publication_root=None):
    raw = controls._read(sealed / "result.json")
    binding = controls._read(sealed / stage.STAGE_MANIFEST)
    require(raw.get("status") == "PASS" and raw.get("sentinel") == stage.SENTINEL
            and stdout.count(RESULT_SENTINEL) == 1 and raw.get("stage") == "complete"
            and raw.get("source_commit") == stage.SOURCE_COMMIT
            and raw.get("input_sha256") == stage.FIXTURE_IDENTITY["sha256"]
            and raw.get("remaining_documents") == [] and raw.get("action_triggers") == 1
            and raw.get("previous_output_preserved") is True
            and raw.get("source_preserved") is True, "Original XO-001 proof differs")
    selection = raw["selection"]
    require(selection["object"] == "RailwayCrossoverIntegratedOutline_XO_001"
            and selection["subelements"] == [], "Whole cutter was not selected")
    rename, = raw["publication"]
    writer, = raw["writer_calls"]
    require(rename["published"] is True and writer["returned"] is True
            and writer["writer"] == "importSVG.export"
            and writer["stage"] == rename["stage"]
            and writer["file"] == checker.SVG_BASENAME and writer["objects"] == 1
            and raw["format_dialog"]["format"] == "SVG"
            and raw["format_dialog"]["csv"] is True,
            "Stock writer, format or atomic publication proof differs")
    _, files = _export_files(
        sealed, rename["destination"], binding["xo_svg_reference"],
        publication_root=publication_root,
    )
    require(raw["exports"] == files
            and rename["staged"] == {name: row["sha256"] for name, row in files.items()}
            and _identity((sealed / "input.FCStd").read_bytes()) == stage.FIXTURE_IDENTITY
            and gui.digest(sealed / stage.ADDON_ROOT / stage.addon_builder.MANIFEST_NAME)
            == stage.INSTALLED_MANIFEST_SHA256,
            "Hosted outputs or fixture readback differ")
    return {
        "source_commit": stage.SOURCE_COMMIT, "fixture": stage.FIXTURE_IDENTITY,
        "installed_manifest_sha256": installed_sha256,
        "selection": selection["object"], "csv": True, "format": "SVG",
        "stock_writer": writer["writer"], "output_directory": rename["destination"],
        "atomic_publication": True, "source_preserved": True,
        "previous_output_preserved": True, "remaining_documents": 0,
        "sentinel": stage.SENTINEL, "files": files,
    }


def _guard_proof(receipt, deadline, processes):
    kernel = {
        "memory.max": str(4096 * 1024**2), "memory.high": str(4096 * 1024**2),
        "memory.swap.max": "0", "cpu.max": "100000 100000", "pids.max": "128",
    }
    require(receipt.get("status") == "completed" and receipt.get("process_exit") == 0
            and receipt.get("cleanup_proved") is True and deadline and processes
            and receipt.get("deadline_cancellation_exit") in (0, 5)
            and receipt.get("kernel_limits") == kernel
            and receipt.get("limits") == vars(LIMITS)
            and receipt["host_memory_bytes_before"]["MemAvailable"] >= RESERVE,
            "FreeCAD containment or process proof differs")
    return {
        "limits": vars(LIMITS), "kernel_limits": kernel, "process_exit": 0,
        "cleanup": True, "deadline_clear": True,
        "host_memory_bytes_before": receipt["host_memory_bytes_before"],
    }


def _run_gui(work, assessment):
    controls._installed(work)
    acquired = controls._read(work / "evidence/acquire-result.json")
    require(acquired["status"] == "PASS" and acquired["asset"] == SOURCE
            and acquired["stage_manifest_sha256"] == MANIFEST["sha256"],
            "Rebound source absent")
    _job_time(FREECAD_SECONDS + 120)
    assessment["failure"] = "deployment"
    assessment["deployment"] = _bound_runtime()
    private = work / "private"
    sealed = private / "stage"
    macro = _create_entry(work, sealed)
    arguments, environment = _profile_launch(work, sealed, macro)
    samples = []
    runtime_dir = Path(environment["XDG_RUNTIME_DIR"])
    guard_dir = private / "guard"
    with guard.acquire_validation_lease(runtime_dir) as lease:
        assessment["failure"] = "display"
        with patch.object(gui.original, "OUTPUT", work / "evidence"):
            require(gui.original._clearance(), "Foreign FreeCAD instances observed")
        try:
            started = time.monotonic()
            owner = gui.start_display(work, timeout_seconds=DISPLAY_SECONDS)
            group = gui._display_group(owner)
            require(time.monotonic() - started + FREECAD_SECONDS + 10 <= DISPLAY_SECONDS,
                    "Display deadline too short")
            _require_memory()

            def observe(delay):
                samples.append(guard._sample(group))
                time.sleep(delay)

            observe(0)
            assessment["failure"] = "guard"
            controls._record(work / "evidence/freecad-start-intent.json",
                             {"started": True})
            payload_builder = partial(
                _xdg_payload_command, guard._payload_command,
                profile=sealed / "profile",
            )
            with patch.object(guard, "_payload_command", payload_builder):
                receipt = guard.run_guarded_flatpak(
                    arguments, limits=LIMITS, evidence_dir=guard_dir, lease=lease,
                    context=guard.GuardContext(sleep=observe, runtime_dir=runtime_dir),
                    cwd=sealed / "profile/cwd", env=environment,
                )
            observe(0)
            assessment["failure"] = "containment"
            deadline, processes = shared._guard_clearance(work / "evidence", receipt)
            assessment["guard"] = _guard_proof(receipt, deadline, processes)
            gui.assess_display(samples)
            assessment["display_resources"] = shared._resource_summary(samples, 256, 16)
            with (guard_dir / "measurements.jsonl").open(encoding="utf-8") as stream:
                assessment["freecad_resources"] = shared._resource_summary(
                    [json.loads(line) for line in stream], 4096, 128,
                    final=(receipt["before_cleanup"], receipt["after_cleanup"]),
                )
            assessment["failure"] = "witness"
            log = shared._bounded_log(guard_dir / "stdout").splitlines()
            assessment["readiness"] = _readiness(sealed / "host-readiness.json", log)
            assessment["proof"] = _proof(sealed, log)
        finally:
            assessment["display_cleanup"] = gui.display_cleanup(work)["cleanup"]
    require(assessment["display_cleanup"] is True, "Display cleanup unproved")


def _last_marker(lines, prefix, codes):
    marker = prefix.encode("ascii")
    labels = {code.encode("ascii"): code for code in codes}
    for line in reversed(lines):
        if line.startswith(marker) and line[len(marker):] in labels:
            return labels[line[len(marker):]]
    return None


def _guard_progress(path):
    result = {}
    try:
        size = controls._regular(path).st_size
        with path.open("rb") as stream:
            stream.seek(max(0, size - REPORT_LIMIT))
            lines = stream.read(REPORT_LIMIT).splitlines()
    except STAGE_ERRORS:
        return result
    for field, prefix, codes in (
        ("driver_checkpoint", "TRACKTEMPLATE_XO001_SVG_STAGE=", DRIVER_STAGES),
        ("last_modal_sample", MODAL_MARKER, MODAL_STATES),
    ):
        label = _last_marker(lines, prefix, codes)
        if label is not None:
            result[field] = label
    return result


def _diagnostic(work):
    sealed = work / "private/stage"
    guard_dir = work / "private/guard"
    bounded = _guard_progress(guard_dir / "stdout")
    entry_stages = {"inputs", "runtime", "window", "renderer", "cleanup", "driver",
                    "complete"}
    for filename, name, allowed in (
        ("host-readiness.json", "entry_stage", entry_stages),
        ("result.json", "driver_stage", DRIVER_STAGES),
    ):
        try:
            result = controls._read(sealed / filename)
            if result.get("stage") in allowed:
                bounded[name] = result["stage"]
            if result.get("error_class") in controls.ERROR_CLASSES:
                bounded["entry_error_class"] = result["error_class"]
            if name == "entry_stage" and result.get("runtime_check") in RUNTIME_CHECKS:
                bounded["runtime_check"] = result["runtime_check"]
        except STAGE_ERRORS:
            pass
    try:
        receipt = controls._read(guard_dir / "result.json")
        if receipt.get("failure_reason") in shared.GUARD_FAILURES:
            bounded["guard_failure"] = receipt["failure_reason"]
        exit_status = receipt.get("process_exit")
        if type(exit_status) is int and -255 <= exit_status <= 255:
            bounded["process_exit"] = exit_status
    except STAGE_ERRORS:
        pass
    return bounded


def _run(work):
    controls._start(work, "run")
    assessment = {"status": "FAIL", "failure": "inputs"}
    try:
        _run_gui(work, assessment)
        assessment.update(status="PASS", failure=None)
    finally:
        assessment["diagnostic"] = _diagnostic(work)
        controls._record(work / "evidence/run-result.json", assessment)


def _project_exports(work, assessment):
    sealed = work / "private/stage"
    record = controls._read(sealed / stage.STAGE_MANIFEST)
    proof = assessment["proof"]
    directory, files = _export_files(sealed, proof["output_directory"],
                                     record["xo_svg_reference"])
    require(files == proof["files"], "Preservable exports changed")
    return {name: (directory / name).read_bytes() for name in files}


def _cleanup_proof(work):
    evidence = work / "evidence"
    cleanup = dict.fromkeys(("installer", "display", "freecad", "scratch"), False)
    try:
        setup = ((evidence / "installer-intent.json").exists()
                 or (work / "installer.sh").exists())
        cleanup["installer"] = (not setup or installer.cleanup(
            work, script=_install_script(),
        )["cleanup"] is True)
    except STAGE_ERRORS:
        pass
    try:
        cleanup["display"] = gui.display_cleanup(work)["cleanup"] is True
    except STAGE_ERRORS:
        pass
    try:
        started = (evidence / "freecad-start-intent.json").exists()
        path = work / "private/guard/result.json"
        if started:
            receipt = controls._read(path)
            cleanup["freecad"] = receipt.get("cleanup_proved") is True and all(
                shared._guard_clearance(evidence, receipt),
            )
        else:
            cleanup["freecad"] = not path.exists()
    except STAGE_ERRORS:
        pass
    return cleanup


def _stage_summary(path, read, *, maximum_bytes=REPORT_LIMIT):
    if not path.exists() and not path.is_symlink():
        return None, "missing"
    try:
        require(controls._regular(path).st_size <= maximum_bytes,
                "Stage summary exceeds its limit")
        summary = read(path)
        require(isinstance(summary, dict) and summary.get("status") in ("PASS", "FAIL"),
                "Stage summary status differs")
    except (*STAGE_ERRORS, AttributeError):
        return None, "unreadable"
    return summary, None


def _finish(work, identity):
    outcomes = {name: os.environ[f"XO001_{name.upper()}_OUTCOME"]
                for name in ("install", "acquire", "run")}
    require(all(value in shared.STATES for value in outcomes.values()),
            "Workflow outcomes differ")
    evidence, private = work / "evidence", work / "private"
    cleanup = _cleanup_proof(work)
    installed, install_error = _stage_summary(
        evidence / "installer-result.json", lambda path: shared._installer_summary(path.parent),
        maximum_bytes=1024**2,
    )
    acquired, acquire_error = _stage_summary(evidence / "acquire-result.json", controls._read)
    assessment, run_error = _stage_summary(evidence / "run-result.json", controls._read)
    passed = (
        set(outcomes.values()) == {"success"}
        and (evidence / "installer-intent.json").is_file()
        and (evidence / "display-ownership.json").is_file()
        and (evidence / "freecad-start-intent.json").is_file()
        and installed is not None and installed["status"] == "PASS"
        and acquired is not None and acquired["status"] == "PASS"
        and assessment is not None and assessment["status"] == "PASS"
    )
    exports = {}
    if passed:
        try:
            exports = _project_exports(work, assessment)
        except STAGE_ERRORS:
            passed = False
    if all(cleanup[name] for name in ("installer", "display", "freecad")):
        try:
            sealed = private / "stage"
            if sealed.exists() or sealed.is_symlink():
                controls._directory(sealed)
                stage._discard_stage(sealed, sealed.lstat())
            controls._clean_work(work)
            cleanup["scratch"] = True
        except STAGE_ERRORS:
            pass
    record = {
        **identity, "schema_version": 1, "asset": SOURCE,
        "status": "PASS" if passed and all(cleanup.values()) else "FAIL",
        "outcomes": outcomes, "installer": installed, "acquisition": acquired,
        "assessment": assessment, "cleanup": cleanup,
        "summary_errors": {"install": install_error, "acquire": acquire_error, "run": run_error},
        "format": "SVG", "csv": True,
    }
    receipt = stage._json_bytes(record)
    require(len(receipt) <= REPORT_LIMIT, "Evidence exceeds public limit")
    with tarfile.open(work / ARCHIVE, "x", format=tarfile.USTAR_FORMAT) as archive:
        payload._add_bytes(archive, "result.json", receipt)
        for name, data in sorted(exports.items()):
            payload._add_bytes(archive, name, data)


def _outcome(work, identity):
    require(shared._id(os.environ["XO001_ARTIFACT_ID"])
            and all(os.environ[name] == "success"
                    for name in ("XO001_FINISH", "XO001_UPLOAD", "XO001_READBACK")),
            "Published artifact readback absent")
    source = work / ARCHIVE
    readback = work / "downloaded" / ARCHIVE
    ceiling = REPORT_LIMIT + len(EXPORTS) * EXPORT_LIMIT + 10_240
    require(0 < controls._regular(source).st_size == controls._regular(readback).st_size
            <= ceiling and gui.digest(source) == gui.digest(readback),
            "Published artifact readback differs")
    archive, members = payload._archive_records(readback)
    with archive:
        require({member.name for member in members} == EXPORTS | {"result.json"},
                "Required success evidence absent")
        result = archive.getmember("result.json")
        require(0 < result.size <= REPORT_LIMIT, "Public result is oversized")
        with archive.extractfile(result) as stream:
            record = json.load(stream)
        require(all(record[key] == value for key, value in identity.items())
                and record["status"] == "PASS" and record["asset"] == SOURCE
                and record["format"] == "SVG" and record["csv"] is True
                and set(record["outcomes"].values()) == {"success"}
                and record["cleanup"] == dict.fromkeys(
                    ("installer", "display", "freecad", "scratch"), True,
                ), "XO-001 hosted validation did not pass")
        files = record["assessment"]["proof"]["files"]
        for name in EXPORTS:
            member = archive.getmember(name)
            require(0 < member.size <= EXPORT_LIMIT, "Published export is oversized")
            with archive.extractfile(member) as stream:
                require(_identity(stream.read()) == {
                    key: files[name][key] for key in ("bytes", "sha256")
                }, "Published export identity differs")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=(
        "prepare", "install", "acquire", "run", "finish", "outcome",
    ))
    action = parser.parse_args().action
    os.umask(0o077)
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    try:
        work, identity = _host(os.environ)
        if action == "prepare":
            _prepare(work, identity)
            return 0
        require(controls._read(controls._directory(work) / "identity.json") == identity,
                "Prepared run identity differs")
        if action == "install":
            controls._start(work, "install")
            return installer.run(work, script=_install_script())
        if action == "acquire":
            _acquire(work)
        elif action == "run":
            _run(work)
        elif action == "finish":
            _finish(work, identity)
        else:
            _outcome(work, identity)
    except STAGE_ERRORS as error:
        if action == "prepare":
            reason = PREPARE_FAILURES.get(str(error), "preflight-error")
            print(f"TRACKTEMPLATE_XO001_PREPARE_FAILURE={reason}", file=sys.stderr)
        else:
            print(f"XO-001 {action} failed.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
