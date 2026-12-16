#!/usr/bin/env python3
"""Run durable regression layers with concise output and retained raw logs."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import datetime, timezone
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys


ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools import validation_execution_policy as execution_policy  # noqa: E402


SENTINEL = "TRACKTEMPLATE_REGRESSION_PIPELINE="
SYNTAX_SENTINEL = "Tracked Python and FCMacro parsing passed"
STANDALONE_SENTINEL = "TRACKTEMPLATE_STANDALONE_VALIDATION="
GUI_SENTINEL = "TRACKTEMPLATE_PHASE5_VIEWPROVIDER_GUI="
PROFILES = (
    "standalone",
    "transition",
    "transition-gui",
)


@dataclass(frozen=True)
class PipelineStep:
    """Describe one ordered command and its required success sentinel."""

    name: str
    command: tuple[str, ...]
    sentinel: str
    freecad_limits: tuple[int, int] | None = None
    environment: tuple[tuple[str, str], ...] = ()


def build_steps(
    profile,
    *,
    root=ROOT,
    python_executable=sys.executable,
    memory_max_mib=None,
    timeout_seconds=None,
):
    """Return the ordered durable regression steps for ``profile``."""
    if profile not in PROFILES:
        raise ValueError("unknown regression profile: {!r}".format(profile))
    if profile != "standalone":
        if memory_max_mib is None or timeout_seconds is None:
            raise ValueError(
                "FreeCAD profiles require explicit memory and time limits"
            )
        _guard_module().ValidationLimits(
            memory_max_mib=memory_max_mib,
            timeout_seconds=timeout_seconds,
        )
    freecad_limits = (memory_max_mib, timeout_seconds)

    root = pathlib.Path(root).resolve()
    steps = [
        PipelineStep(
            "validation-preflight-and-ruff",
            (
                str(python_executable),
                str(
                    root
                    / "tools"
                    / "development_toolchain_preflight.py"
                ),
                "--stage",
                "validation",
                "--run-ruff",
            ),
            "TRACKTEMPLATE_RUFF=",
        ),
        PipelineStep(
            "python-syntax",
            (
                str(python_executable),
                str(root / "tools" / "validate_python_syntax.py"),
            ),
            SYNTAX_SENTINEL,
        ),
        PipelineStep(
            "standalone-contracts",
            (
                str(python_executable),
                str(root / "tools" / "run_standalone_validators.py"),
                "--workers",
                "2",
                "--profile",
                "ci",
            ),
            STANDALONE_SENTINEL,
        ),
    ]

    if profile in ("transition", "transition-gui"):
        system_flatpak = shutil.which("flatpak", path=os.defpath)
        if system_flatpak:
            system_flatpak = str(pathlib.Path(system_flatpak).resolve())
        else:
            system_flatpak = "flatpak"
        freecad_prefix = (
            system_flatpak,
            "run",
            "--command=FreeCADCmd",
            "org.freecad.FreeCAD",
        )
        steps.extend(
            (
                PipelineStep(
                    "freecad-preflight",
                    (
                        str(python_executable),
                        str(
                            root
                            / "tools"
                            / "development_toolchain_preflight.py"
                        ),
                        "--stage",
                        "freecad",
                    ),
                    "TRACKTEMPLATE_TOOLCHAIN_PREFLIGHT=",
                ),
                PipelineStep(
                    "transition-persistence",
                    freecad_prefix
                    + (
                        str(
                            root
                            / "tests"
                            / (
                                "freecad_validate_phase4_"
                                "transition_persistence.py"
                            )
                        ),
                    ),
                    (
                        "Phase 4 transition FreeCAD persistence "
                        "validation passed"
                    ),
                    freecad_limits=freecad_limits,
                ),
                PipelineStep(
                    "transition-coin-scene",
                    freecad_prefix
                    + (
                        str(
                            root
                            / "tests"
                            / "freecad_validate_phase5_transition_coin_scene.py"
                        ),
                    ),
                    "Phase 5 transition Coin host validation passed",
                    freecad_limits=freecad_limits,
                ),
                PipelineStep(
                    "transition-edit-lifecycle",
                    freecad_prefix
                    + (
                        str(
                            root
                            / "tests"
                            / "freecad_validate_phase5_transition_edit.py"
                        ),
                    ),
                    "Phase 5 transition edit FreeCAD validation passed",
                    freecad_limits=freecad_limits,
                ),
            )
        )

    if profile == "transition-gui":
        steps.extend(
            (
                PipelineStep(
                    "freecad-gui-preflight",
                    (
                        str(python_executable),
                        str(
                            root
                            / "tools"
                            / "development_toolchain_preflight.py"
                        ),
                        "--stage",
                        "freecad-gui",
                    ),
                    "TRACKTEMPLATE_TOOLCHAIN_PREFLIGHT=",
                ),
                PipelineStep(
                    "transition-viewprovider-gui",
                    (
                        str(
                            root
                            / "tools"
                            / "freecad_bridge"
                            / "run-phase5-transition-viewprovider"
                        ),
                    ),
                    GUI_SENTINEL,
                    environment=(
                        ("TRACKTEMPLATE_VALIDATION_MEMORY_MAX_MIB",
                         str(memory_max_mib)),
                        ("TRACKTEMPLATE_VALIDATION_TIMEOUT_SECONDS",
                         str(timeout_seconds)),
                    ),
                ),
            )
        )

    return tuple(steps)


def _guard_module():
    """Load the Linux validation tool only for a FreeCAD profile."""
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from tools import freecad_validation_guard
    return freecad_validation_guard


def _run_step(
    step, root, log, evidence_dir, *, local_owner_exception=None,
):
    """Preserve proof output; resource or cleanup failure cannot pass."""
    environment = dict(os.environ, **dict(step.environment))
    if local_owner_exception is not None:
        environment[execution_policy.EXCEPTION_ENV] = local_owner_exception
    if step.freecad_limits is None:
        return subprocess.run(
            step.command, cwd=root, env=environment, stdout=log,
            stderr=subprocess.STDOUT, check=False,
        ).returncode
    guard = _guard_module()
    memory_mib, seconds = step.freecad_limits
    result = guard.run_guarded_flatpak(
        step.command,
        limits=guard.ValidationLimits(
            memory_max_mib=memory_mib, timeout_seconds=seconds,
        ),
        evidence_dir=evidence_dir, cwd=root, env=environment,
        isolate_profile=True,
    )
    for key in ("stdout_path", "stderr_path"):
        path = result.get(key)
        if path:
            with pathlib.Path(path).open(
                encoding="utf-8", errors="replace",
            ) as stream:
                shutil.copyfileobj(stream, log)
    log.write("\nTRACKTEMPLATE_PIPELINE_RESOURCE_RECEIPT="
              + str(result["receipt_path"]) + "\n")
    if (result["status"] != "completed" or result["process_exit"] != 0
            or not result["cleanup_proved"]):
        return result["process_exit"] or 1
    return result["process_exit"]


def default_run_directory(root=ROOT):
    """Return a new ignored log-directory path for one pipeline run."""
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    return (
        pathlib.Path(root)
        / "benchmark-output"
        / "validation-pipeline"
        / stamp
    )


def _display_path(path, root):
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return str(path)


def _success_line(line, sentinel):
    """Match the complete message emitted by the step."""
    if not line.startswith(sentinel):
        return False
    suffix = line[len(sentinel):].rstrip("\n")
    if sentinel == SYNTAX_SENTINEL:
        return re.fullmatch(r" \([1-9][0-9]* files\)", suffix) is not None
    if not sentinel.endswith("="):
        return not suffix

    try:
        record = json.loads(suffix)
    except (ValueError, RecursionError):
        return False
    if not isinstance(record, dict):
        return False
    if sentinel == STANDALONE_SENTINEL:
        total = record.get("total_count")
        return (
            record.get("profile") == "ci"
            and type(total) is int
            and total > 0
            and type(record.get("passed_count")) is int
            and record.get("passed_count") == total
            and type(record.get("failed_count")) is int
            and record.get("failed_count") == 0
            and record.get("failed") == []
        )
    if sentinel == GUI_SENTINEL:
        ready = record.get("gui_ready")
        result = record.get("result")
        return (
            isinstance(ready, dict)
            and ready.get("main_window_visible") is True
            and ready.get("splash_visible") is False
            and isinstance(result, dict)
            and bool(result)
        )
    return record.get("status") == "passed"


def _log_contains(path, sentinel):
    with path.open(
        "r",
        encoding="utf-8",
        errors="replace",
    ) as stream:
        next(stream, None)  # The pipeline records the command first.
        return any(_success_line(line, sentinel) for line in stream)


def _validate_steps(steps):
    names = []
    for step in steps:
        if not isinstance(step, PipelineStep):
            raise TypeError("every pipeline step must be a PipelineStep")
        if (
            not step.name
            or not step.command
            or not step.sentinel
        ):
            raise ValueError("pipeline steps require a name, command and sentinel")
        if any(
            character not in "abcdefghijklmnopqrstuvwxyz0123456789-"
            for character in step.name
        ):
            raise ValueError(
                "pipeline step names must be lowercase ASCII slugs"
            )
        names.append(step.name)
    if len(names) != len(set(names)):
        raise ValueError("pipeline step names must be unique")


def run_pipeline(
    *,
    profile,
    steps,
    root,
    run_directory,
    local_owner_exception=None,
):
    """Run ordered steps, stopping after a failed prerequisite."""
    if profile not in PROFILES:
        raise ValueError("unknown regression profile: {!r}".format(profile))

    steps = tuple(steps)
    _validate_steps(steps)
    exception_receipt = None
    if profile != "standalone" or any(
        step.freecad_limits is not None for step in steps
    ):
        exception_receipt = execution_policy.require_local_exception(
            profile, local_owner_exception,
        )
        execution_policy.report_exception(exception_receipt)
    root = pathlib.Path(root).resolve()
    run_directory = pathlib.Path(run_directory)
    if not run_directory.is_absolute():
        run_directory = root / run_directory
    run_directory = run_directory.resolve()
    if run_directory == root:
        raise ValueError("the repository root cannot be a pipeline log directory")
    run_directory.mkdir(parents=True, exist_ok=False)

    results = []
    failed = []
    skipped = []

    for index, step in enumerate(steps, start=1):
        print(
            "[{}/{}] Running {}...".format(
                index,
                len(steps),
                step.name,
            ),
            flush=True,
        )
        log_path = run_directory / "{:02d}-{}.log".format(
            index,
            step.name,
        )
        return_code = 127
        command_started = False
        with log_path.open("w", encoding="utf-8") as log:
            log.write(
                "TRACKTEMPLATE_PIPELINE_COMMAND="
                + json.dumps(step.command)
                + "\n"
            )
            log.flush()
            try:
                return_code = _run_step(
                    step, root, log,
                    run_directory / (step.name + "-resources"),
                    local_owner_exception=local_owner_exception,
                )
                command_started = True
            except OSError as error:
                log.write(
                    "TRACKTEMPLATE_PIPELINE_START_ERROR="
                    + repr(error)
                    + "\n"
                )

        sentinel_found = _log_contains(log_path, step.sentinel)
        if not command_started:
            failure_reason = "command-not-started"
        elif return_code:
            failure_reason = "nonzero-exit"
        elif not sentinel_found:
            failure_reason = "missing-success-sentinel"
        else:
            failure_reason = None

        result = {
            "failure_reason": failure_reason,
            "log": _display_path(log_path, root),
            "name": step.name,
            "return_code": return_code,
            "sentinel_found": sentinel_found,
            "status": "passed" if failure_reason is None else "failed",
        }
        results.append(result)
        if failure_reason is None:
            print(
                "PASS {} (log: {})".format(
                    step.name,
                    result["log"],
                ),
                flush=True,
            )
            continue

        failed.append(step.name)
        skipped.extend(
            remaining.name
            for remaining in steps[index:]
        )
        print(
            "FAIL {} [{}] (log: {})".format(
                step.name,
                failure_reason,
                result["log"],
            ),
            flush=True,
        )
        break

    passed = [
        result["name"]
        for result in results
        if result["status"] == "passed"
    ]
    summary = {
        "completed_count": len(results),
        "failed": failed,
        "log_directory": _display_path(run_directory, root),
        "local_owner_exception": exception_receipt,
        "passed": passed,
        "profile": profile,
        "requested_count": len(steps),
        "results": results,
        "skipped": skipped,
    }
    print(
        SENTINEL
        + json.dumps(
            summary,
            sort_keys=True,
            separators=(",", ":"),
        ),
        flush=True,
    )
    return summary


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--profile",
        choices=PROFILES,
        default="standalone",
        help=(
            "standalone is the default; transition adds qualified headless "
            "FreeCAD; transition-gui also runs the isolated real-GUI proof"
        ),
    )
    parser.add_argument("--memory-max-mib", type=int)
    parser.add_argument("--timeout-seconds", type=int)
    parser.add_argument(
        "--local-owner-exception",
        help=(
            "Reference to the owner's explicit exception for this local "
            "FreeCAD workload; acknowledgement does not grant authority"
        ),
    )
    arguments = parser.parse_args(argv)
    try:
        if arguments.profile != "standalone":
            execution_policy.require_local_exception(
                arguments.profile, arguments.local_owner_exception,
            )
        steps = build_steps(
            arguments.profile,
            memory_max_mib=arguments.memory_max_mib,
            timeout_seconds=arguments.timeout_seconds,
        )
    except ValueError as error:
        parser.error(str(error))
    summary = run_pipeline(
        profile=arguments.profile,
        steps=steps,
        root=ROOT,
        run_directory=default_run_directory(),
        local_owner_exception=arguments.local_owner_exception,
    )
    return int(bool(summary["failed"]))


if __name__ == "__main__":
    raise SystemExit(main())
