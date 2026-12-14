#!/usr/bin/env python3
"""Run every standalone validator under an explicit evidence profile."""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import nullcontext
import datetime
import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys
import time


ROOT = pathlib.Path(__file__).resolve().parents[1]
SENTINEL = "TRACKTEMPLATE_STANDALONE_VALIDATION="
PROFILES = ("ci", "local")
RECOVERY_VALIDATOR = "validate_recovery_controls.py"
DEFAULT_LOG_ROOT = pathlib.Path("benchmark-output") / "standalone-validation"
FAILURE_EXCERPT_BYTES = 4096
MANIFEST_NAME = "manifest.json"
TRANSITION_COMMANDS = ("Create Transition", "Edit Transition", "Validate Transition")
B8_COMMANDS = ("Create B8 Turnout", "Build B8 Reference Turnout")
SET001_COMMAND = ("Core Generate SET-001",)
XO001_COMMAND = ("Selected Export XO-001",)
EXPORT_COMMANDS = SET001_COMMAND + XO001_COMMAND
WORKBENCH_COMMANDS = TRANSITION_COMMANDS + B8_COMMANDS + EXPORT_COMMANDS
WORKBENCH_PATHS = (
    ((), (
        "README.md",
        "reference/OPERATOR_GUIDE.md",
        "reference/current/PHASE_EVIDENCE.md",
        "reference/ste-review-state.json",
    )),
    (WORKBENCH_COMMANDS, (
        "reference/contracts/phase1-compatibility.json",
        "tools/build_development_addon.py",
        "tools/development_addon/*",
        "tools/development_addon/freecad/tracktemplate_dev/*.py",
        "tracktemplate/bootstrap.py",
        "tracktemplate/freecad_composition.py",
        "tests/freecad_validate_development_workbench.py",
        "tests/validate_development_addon_build.py",
        "tests/validate_development_workbench_command.py",
    )),
    (TRANSITION_COMMANDS, (
        "tracktemplate/adapters/freecad/transition_exact.py",
        "tracktemplate/adapters/freecad/transition_state.py",
        "tracktemplate/presentation/transition_coin.py",
        "tracktemplate/presentation/transition_coin_attachment.py",
        "tracktemplate/presentation/transition_coin_viewprovider.py",
        "tracktemplate/presentation/transition_preview.py",
        "tracktemplate/ui/transition_creation.py",
        "tracktemplate/ui/transition_editing_lifecycle.py",
        "tracktemplate/ui/transition_parameter_editor.py",
        "tests/freecad_gui_validate_development_transition_editor.py",
        "tests/validate_development_transition_creation.py",
        "tests/validate_development_transition_creation_gui_driver.py",
        "tests/validate_development_transition_validation.py",
        "tests/validate_phase5_transition_edit_command.py",
        "tests/validate_phase5_transition_editing_lifecycle.py",
    )),
    (B8_COMMANDS, (
        "tracktemplate/adapters/freecad/b8_*.py",
        "tracktemplate/application/b8_*.py",
        "tests/validate_b8_*.py",
    )),
    (EXPORT_COMMANDS, (
        "tracktemplate/adapters/export/core_layout_set.py",
        "tracktemplate/adapters/freecad/core_export_document.py",
        "tracktemplate/adapters/freecad/core_generated_export.py",
        "tracktemplate/application/core_export_set.py",
        "tracktemplate/application/selected_export_set.py",
        "tracktemplate/ui/export_format.py",
    )),
    (SET001_COMMAND, (
        "tracktemplate/adapters/freecad/set001_export.py",
        "tracktemplate/adapters/freecad/set001_source.py",
        "tracktemplate/ui/set001_export.py",
        "tests/validate_set001_*.py",
        "tools/check_set001_*_evidence.py",
    )),
    (XO001_COMMAND, (
        "tracktemplate/adapters/freecad/xo001_export.py",
        "tracktemplate/adapters/freecad/xo001_source.py",
        "tracktemplate/ui/xo001_export.py",
        "tests/validate_freecad_model_tree_selection.py",
        "tests/validate_xo001_*.py",
        "tools/check_xo001_*_evidence.py",
        "tools/freecad_model_tree_selection.py",
    )),
)


def _git(root, *arguments):
    return subprocess.run(
        ("git", "--no-replace-objects", "--no-optional-locks",
         "-c", "core.fsmonitor=false", *arguments),
        cwd=root,
        env={key: value for key, value in os.environ.items() if not key.startswith("GIT_")},
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        check=True,
        timeout=5,
    ).stdout


def _full_sha(value):
    return (
        isinstance(value, str)
        and re.fullmatch(r"[0-9a-f]{40}", value) is not None
        and value != "0" * 40
    )


def _event_commits(event, payload):
    if event == "push":
        return payload["before"], payload["after"]
    pull_request = payload["pull_request"]
    return pull_request["base"]["sha"], pull_request["head"]["sha"]


def _commands_for_paths(paths):
    affected = set()
    unmapped = []
    for path in paths:
        absolute_path = pathlib.PurePosixPath("/" + path)
        matches = [
            commands
            for commands, patterns in WORKBENCH_PATHS
            if any(absolute_path.match("/" + pattern) for pattern in patterns)
        ]
        if not matches:
            unmapped.append(path)
        for commands in matches:
            affected.update(commands)
    if unmapped:
        affected.update(WORKBENCH_COMMANDS)
    return [command for command in WORKBENCH_COMMANDS if command in affected], unmapped


def build_change_impact(root, environ):
    """Describe the tested tree's impact without selecting work to execute."""
    event = environ.get("GITHUB_EVENT_NAME")
    report = {
        "mode": "report_only",
        "status": "full_review",
        "reason": "checkout_unavailable",
        "event": event if event in ("pull_request", "push", "workflow_dispatch") else None,
        "checkout_commit": None,
        "checkout_tree": None,
        "base_commit": None,
        "event_head_commit": None,
        "changed_paths": None,
        "unmapped_paths": [],
        "workbench_commands": list(WORKBENCH_COMMANDS),
    }
    try:
        checkout, tree = _git(root, "rev-parse", "HEAD", "HEAD^{tree}").decode("ascii").split()
        if not (_full_sha(checkout) and _full_sha(tree)):
            return report
        report.update(checkout_commit=checkout, checkout_tree=tree)

        report["reason"] = "event_unavailable"
        if event not in ("pull_request", "push") or "GITHUB_EVENT_PATH" not in environ:
            return report
        with pathlib.Path(environ["GITHUB_EVENT_PATH"]).open(encoding="utf-8") as stream:
            base, head = _event_commits(event, json.load(stream))

        report["reason"] = "commit_mismatch"
        if not (_full_sha(base) and _full_sha(head)):
            return report
        report.update(base_commit=base, event_head_commit=head)
        if (environ.get("GITHUB_SHA", checkout) != checkout
                or (event == "push" and head != checkout)):
            return report
        _git(root, "merge-base", "--is-ancestor", base, checkout)
        if event == "pull_request":
            _git(root, "merge-base", "--is-ancestor", head, checkout)

        report["reason"] = "checkout_dirty"
        if _git(root, "status", "--porcelain=v1", "--untracked-files=normal"):
            return report

        report["reason"] = "diff_unavailable"
        changed = _git(
            root, "diff", "--no-ext-diff", "--no-textconv", "--no-renames",
            "--name-only", "-z", base, checkout, "--",
        )
        paths = sorted(os.fsdecode(path) for path in changed.split(b"\0") if path)
    except (KeyError, OSError, RecursionError, TypeError, ValueError, subprocess.SubprocessError):
        return report

    commands, unmapped = _commands_for_paths(paths)
    report.update(
        status="full_review" if unmapped else "mapped",
        reason="unmapped_paths" if unmapped else None,
        changed_paths=paths,
        unmapped_paths=unmapped,
        workbench_commands=commands,
    )
    return report


def discover_validators(root=ROOT):
    """Return the complete deterministic standalone-validator list."""
    return sorted((root / "tests").glob("validate_*.py"))


def validator_command(path, profile, python_executable=sys.executable):
    """Build one validator command for the selected evidence profile."""
    command = [python_executable, str(path)]
    if profile == "local" and path.name == RECOVERY_VALIDATOR:
        command.append("--live-workstation")
    return command


def default_run_directory(root=ROOT, now=None):
    """Return one unique ignored directory for retained validator output."""
    if now is None:
        now = datetime.datetime.now(datetime.timezone.utc)
    run_name = now.strftime("%Y%m%dT%H%M%S%fZ")
    return pathlib.Path(root) / DEFAULT_LOG_ROOT / run_name


def _display_path(path, root):
    path = pathlib.Path(path).resolve()
    root = pathlib.Path(root).resolve()
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return str(path)


def _prepare_log_directory(root, log_directory):
    root = pathlib.Path(root).resolve()
    log_directory = pathlib.Path(log_directory)
    if not log_directory.is_absolute():
        log_directory = root / log_directory
    log_directory = log_directory.resolve()
    if log_directory == root:
        raise ValueError(
            "the repository root cannot be a standalone-validation log "
            "directory"
        )
    log_directory.mkdir(parents=True, exist_ok=False)
    return log_directory


def _sha256_file(path):
    digest = hashlib.sha256()
    with pathlib.Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _failure_excerpt(path, limit=FAILURE_EXCERPT_BYTES):
    """Return bounded head and tail bytes from one complete retained log."""
    path = pathlib.Path(path)
    size = path.stat().st_size
    with path.open("rb") as stream:
        if size <= limit:
            return stream.read(), b"", 0
        head_size = limit // 2
        tail_size = limit - head_size
        head = stream.read(head_size)
        stream.seek(-tail_size, 2)
        tail = stream.read(tail_size)
    return head, tail, size - len(head) - len(tail)


def _emit_failure(result, log_path, stream=None):
    if stream is None:
        stream = sys.stderr
    head, tail, omitted_bytes = _failure_excerpt(log_path)
    metadata = {
        "excerpt_bytes": len(head) + len(tail),
        "exit_code": result["exit_code"],
        "log": result["log"],
        "omitted_bytes": omitted_bytes,
        "output_bytes": result["output_bytes"],
        "output_sha256": result["output_sha256"],
        "path": result["path"],
        "truncated": bool(omitted_bytes),
    }
    print(
        "TRACKTEMPLATE_VALIDATOR_FAILURE="
        + json.dumps(metadata, sort_keys=True, separators=(",", ":")),
        file=stream,
    )
    print(
        "TRACKTEMPLATE_VALIDATOR_FAILURE_OUTPUT_BEGIN="
        + json.dumps({"path": result["path"]}, separators=(",", ":")),
        file=stream,
    )
    stream.write(head.decode("utf-8", errors="replace"))
    if omitted_bytes:
        stream.write(
            "\n... {} bytes omitted; use the retained log ...\n".format(
                omitted_bytes
            )
        )
        stream.write(tail.decode("utf-8", errors="replace"))
    if head or tail:
        stream.write("\n")
    print(
        "TRACKTEMPLATE_VALIDATOR_FAILURE_OUTPUT_END="
        + json.dumps({"path": result["path"]}, separators=(",", ":")),
        file=stream,
        flush=True,
    )


def run_validators(
    *,
    root,
    validators,
    profile,
    log_directory,
    python_executable=sys.executable,
    failure_stream=None,
    workers=1,
):
    """Run all validators and retain their complete combined command output."""
    if type(workers) is not int or workers not in (1, 2):
        raise ValueError("workers must be 1 or 2")
    if workers == 2 and profile != "ci":
        raise ValueError("two workers require the ci profile")
    root = pathlib.Path(root).resolve()
    log_directory = _prepare_log_directory(root, log_directory)

    def run_one(entry):
        index, path = entry
        relative_path = path.relative_to(root).as_posix()
        command = validator_command(path, profile, python_executable)
        log_path = log_directory / "{:03d}-{}.log".format(
            index,
            path.name,
        )
        with log_path.open("wb") as log:
            started_ns = time.monotonic_ns()
            completed = subprocess.run(
                command,
                cwd=root,
                stdout=log,
                stderr=subprocess.STDOUT,
                check=False,
            )
            elapsed_ms = (time.monotonic_ns() - started_ns) // 1_000_000
        result = {
            "command": command,
            "elapsed_ms": elapsed_ms,
            "exit_code": completed.returncode,
            "log": _display_path(log_path, root),
            "output_bytes": log_path.stat().st_size,
            "output_sha256": _sha256_file(log_path),
            "path": relative_path,
            "status": "passed" if completed.returncode == 0 else "failed",
        }
        if workers == 2:
            result["started_offset_ms"] = (started_ns - dispatch_ns) // 1_000_000
        return result, log_path

    results = []
    executor = ThreadPoolExecutor(max_workers=workers) if workers == 2 else nullcontext()
    with executor as pool:
        dispatch = map if pool is None else pool.map
        dispatch_ns = time.monotonic_ns()
        for result, log_path in dispatch(run_one, enumerate(validators, start=1)):
            results.append(result)
            if result["exit_code"]:
                _emit_failure(result, log_path, stream=failure_stream)
    return results


def build_summary(profile, results):
    """Return the stable machine-readable result summary."""
    failed = [result["path"] for result in results if result["exit_code"]]
    return {
        "failed": failed,
        "failed_count": len(failed),
        "passed_count": len(results) - len(failed),
        "profile": profile,
        "total_count": len(results),
    }


def write_manifest(
    *, root, log_directory, profile, results, summary, change_impact=None, execution=None,
):
    """Write the complete validator result index beside the retained logs."""
    manifest_path = pathlib.Path(log_directory) / MANIFEST_NAME
    manifest = {
        "change_impact": (
            build_change_impact(root, os.environ) if change_impact is None else change_impact
        ),
        "profile": profile,
        "results": results,
        "schema": 1,
        "summary": summary,
    }
    if execution is not None:
        manifest["execution"] = execution
    manifest_path.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return _display_path(manifest_path, root)


def _cgroup_memory():
    """Read cgroup v2 lifetime peak and limit when available on Linux."""
    try:
        membership = pathlib.Path("/proc/self/cgroup").read_text(encoding="utf-8")
        group = next(line[3:] for line in membership.splitlines() if line.startswith("0::"))
        path = pathlib.PurePosixPath(group)
        if not path.is_absolute() or ".." in path.parts:
            return None, None
    except (OSError, ValueError, StopIteration):
        return None, None
    directory = pathlib.Path("/sys/fs/cgroup").joinpath(*path.parts[1:])

    def read_bytes(name):
        try:
            return int((directory / name).read_text(encoding="ascii"))
        except (OSError, ValueError):
            return None

    return read_bytes("memory.peak"), read_bytes("memory.max")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--profile",
        choices=PROFILES,
        required=True,
        help=(
            "'ci' runs clean-checkout contracts; 'local' additionally requires "
            "the workstation-only recovery evidence"
        ),
    )
    parser.add_argument(
        "--workers", type=int, choices=(1, 2), default=1,
        help="number of validator subprocesses to run at once (ci only for two)",
    )
    arguments = parser.parse_args(argv)
    if arguments.workers == 2 and arguments.profile != "ci":
        parser.error("two workers require the ci profile")

    validators = discover_validators()
    if not validators:
        parser.error("no tests/validate_*.py validators were found")

    change_impact = build_change_impact(ROOT, os.environ)
    log_directory = default_run_directory()
    collect_linux_usage = arguments.workers == 2 and sys.platform == "linux"
    if collect_linux_usage:
        import resource

        children_before = resource.getrusage(resource.RUSAGE_CHILDREN)
    started_ns = time.monotonic_ns()
    results = run_validators(
        root=ROOT,
        validators=validators,
        profile=arguments.profile,
        log_directory=log_directory,
        workers=arguments.workers,
    )
    elapsed_ms = (time.monotonic_ns() - started_ns) // 1_000_000
    execution = None
    if arguments.workers == 2:
        child_cpu_ms = largest_child_rss = memory_peak = memory_limit = None
        if collect_linux_usage:
            children_after = resource.getrusage(resource.RUSAGE_CHILDREN)
            child_cpu_ms = round(1000 * (
                children_after.ru_utime - children_before.ru_utime
                + children_after.ru_stime - children_before.ru_stime
            ))
            largest_child_rss = children_after.ru_maxrss
            memory_peak, memory_limit = _cgroup_memory()
        execution = {
            "workers": arguments.workers,
            "elapsed_ms": elapsed_ms,
            "child_cpu_ms": child_cpu_ms,
            "largest_reaped_child_rss_kib": largest_child_rss,
            "cgroup_lifetime_memory_peak_bytes": memory_peak,
            "cgroup_memory_max_bytes": memory_limit,
        }
    summary = build_summary(arguments.profile, results)
    manifest = write_manifest(
        root=ROOT,
        log_directory=log_directory,
        profile=arguments.profile,
        results=results,
        summary=summary,
        change_impact=change_impact,
        execution=execution,
    )
    summary = {
        **summary,
        "log_directory": _display_path(log_directory, ROOT),
        "manifest": manifest,
    }
    print(
        SENTINEL + json.dumps(summary, sort_keys=True, separators=(",", ":")),
        flush=True,
    )
    return int(bool(summary["failed_count"]))


if __name__ == "__main__":
    raise SystemExit(main())
