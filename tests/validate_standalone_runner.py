#!/usr/bin/env python3
"""Validate complete-run and evidence-profile behaviour of the CI runner."""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import pathlib
import subprocess
import sys
import tempfile


ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools import run_standalone_validators as runner  # noqa: E402


def _write_validator(path, marker_name, exit_code, output_statement):
    path.write_text(
        "\n".join(
            (
                "import pathlib",
                "import sys",
                "import time",
                "time.sleep(0.02)",
                output_statement,
                f"pathlib.Path({marker_name!r}).write_text(",
                "    'ran\\n', encoding='utf-8'",
                ")",
                f"raise SystemExit({exit_code})",
                "",
            )
        ),
        encoding="utf-8",
    )


def _git(root, *arguments):
    environment = {
        name: value for name, value in os.environ.items() if not name.startswith("GIT_")
    }
    environment.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
    return subprocess.run(
        [
            "git",
            "-C",
            str(root),
            "-c",
            f"core.hooksPath={os.devnull}",
            "-c",
            "commit.gpgsign=false",
            "-c",
            "user.name=TrackTemplate Test",
            "-c",
            "user.email=test@example.invalid",
            *arguments,
        ],
        check=True,
        capture_output=True,
        env=environment,
        text=True,
    ).stdout.strip()


def _stage(root, path, content):
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    _git(root, "add", "--", path)


def _impact(root, event, event_data, checkout):
    event_path = root / ".git" / "test-event.json"
    event_path.write_text(json.dumps(event_data), encoding="utf-8")
    return runner.build_change_impact(
        root,
        {
            "GITHUB_ACTIONS": "true",
            "GITHUB_EVENT_NAME": event,
            "GITHUB_EVENT_PATH": str(event_path),
            "GITHUB_SHA": checkout,
        },
    )


def _assert_full_review(impact, commands, changed_paths):
    if (
        impact["mode"] != "report_only"
        or impact["status"] != "full_review"
        or impact["workbench_commands"] != commands
        or impact["changed_paths"] != changed_paths
        or not impact["reason"]
    ):
        raise AssertionError(f"Uncertain impact did not recommend full review: {impact}")


def _validate_change_impact(root):
    commands = [
        "Create Transition",
        "Edit Transition",
        "Validate Transition",
        "Create B8 Turnout",
        "Build B8 Reference Turnout",
        "Core Generate SET-001",
        "Selected Export XO-001",
    ]
    root.mkdir()
    _git(root, "init", "--initial-branch=main")
    _stage(root, "README.md", "Original documentation\n")
    _git(root, "commit", "-m", "Initial fixture tree")
    initial = _git(root, "rev-parse", "HEAD")
    _stage(root, "README.md", "Updated documentation\n")
    _git(root, "commit", "-m", "Documentation change")
    base = _git(root, "rev-parse", "HEAD")
    docs = _impact(root, "push", {"before": initial, "after": base}, base)
    if (
        docs["mode"] != "report_only"
        or docs["status"] != "mapped"
        or docs["base_commit"] != initial
        or docs["checkout_commit"] != base
        or docs["checkout_tree"] != _git(root, "rev-parse", "HEAD^{tree}")
        or docs["changed_paths"] != ["README.md"]
        or docs["workbench_commands"]
    ):
        raise AssertionError(f"Docs-only push impact is incorrect: {docs}")

    _git(root, "switch", "-c", "topic", initial)
    transition = "tracktemplate/ui/transition_parameter_editor.py"
    _stage(root, transition, "# Sole change in the topic tree\n")
    _git(root, "commit", "-m", "Transition change")
    topic = _git(root, "rev-parse", "HEAD")
    _git(root, "switch", "main")
    _git(root, "merge", "--no-ff", "--no-commit", "topic")
    b8 = "tracktemplate/adapters/freecad/b8_selected_source.py"
    _stage(root, b8, "# Additional change in the tested merge tree\n")
    _git(root, "commit", "-m", "Combine with tested merge content")
    merge = _git(root, "rev-parse", "HEAD")
    pr_event = {"pull_request": {"base": {"sha": base}, "head": {"sha": topic}}}
    pr = _impact(root, "pull_request", pr_event, merge)
    if (
        pr["status"] != "mapped"
        or pr["base_commit"] != base
        or pr["checkout_commit"] != merge
        or pr["checkout_tree"] != _git(root, "rev-parse", "HEAD^{tree}")
        or pr["changed_paths"] != sorted((b8, transition))
        or pr["workbench_commands"] != commands[:5]
    ):
        raise AssertionError(f"PR impact did not use the tested merge tree: {pr}")

    previous = merge
    for path, expected_commands in (
        ("tracktemplate/adapters/freecad/set001_source.py", commands[5:6]),
        ("tracktemplate/adapters/freecad/xo001_source.py", commands[6:]),
        ("tests/validate_freecad_model_tree_selection.py", commands[6:]),
        ("tools/freecad_model_tree_selection.py", commands[6:]),
        ("tracktemplate/ui/export_format.py", commands[5:]),
        ("tracktemplate/freecad_composition.py", commands),
    ):
        _stage(root, path, "# Workflow input changed\n")
        _git(root, "commit", "-m", "Workflow change")
        checkout = _git(root, "rev-parse", "HEAD")
        impact = _impact(root, "push", {"before": previous, "after": checkout}, checkout)
        if (
            impact["status"] != "mapped"
            or impact["changed_paths"] != [path]
            or impact["unmapped_paths"]
            or impact["workbench_commands"] != expected_commands
        ):
            raise AssertionError(f"Incorrect workflow impact for {path}: {impact}")
        previous = checkout

    _stage(root, "unclassified.py", "# Unclassified change\n")
    _git(root, "commit", "-m", "Unknown change")
    unknown = _git(root, "rev-parse", "HEAD")
    _assert_full_review(
        _impact(root, "push", {"before": previous, "after": unknown}, unknown),
        commands,
        ["unclassified.py"],
    )
    for impact in (
        _impact(root, "push", {"before": base, "after": merge}, unknown),
        _impact(root, "push", {"before": "HEAD~1", "after": unknown}, unknown),
        _impact(root, "pull_request", {"pull_request": []}, unknown),
        runner.build_change_impact(root, {}),
    ):
        _assert_full_review(impact, commands, None)
    (root / "untracked.txt").write_text("Unverified input\n", encoding="utf-8")
    _assert_full_review(
        _impact(root, "push", {"before": previous, "after": unknown}, unknown),
        commands,
        None,
    )


def _validate_parallel_run(root):
    tests_root = root / "tests"
    tests_root.mkdir(parents=True)
    cases = (
        ("validate_a_failure", 3, "validate_c_success"),
        ("validate_b_failure", 4, "validate_a_failure"),
        ("validate_c_success", 0, ""),
        ("validate_d_success", 0, ""),
    )
    for name, exit_code, wait_for in cases:
        # A can finish only after C starts. B must observe A, then fail and
        # free a slot for C while A is still waiting.
        (tests_root / f"{name}.py").write_text(
            f"""import pathlib
import sys
import time

pathlib.Path({name!r}).touch(exist_ok=False)
peer = {wait_for!r}
deadline = time.monotonic() + 10
while peer and not pathlib.Path(peer).is_file():
    if time.monotonic() >= deadline:
        raise AssertionError("Concurrent validator did not start")
    time.sleep(0.01)
print({name!r}, "stdout", flush=True)
print({name!r}, "stderr", file=sys.stderr, flush=True)
raise SystemExit({exit_code})
""",
            encoding="utf-8",
        )

    validators = runner.discover_validators(root)
    errors = io.StringIO()
    log_directory = root / "retained-output"
    results = runner.run_validators(
        root=root,
        validators=validators,
        profile="ci",
        log_directory=log_directory,
        python_executable=sys.executable,
        failure_stream=errors,
        workers=2,
    )
    expected = [(f"tests/{name}.py", code) for name, code, _ in cases]
    actual = [(result["path"], result["exit_code"]) for result in results]
    if actual != expected:
        raise AssertionError(f"Parallel results lost discovery order or a result: {actual}")

    for index, (result, (name, _, _)) in enumerate(zip(results, cases), start=1):
        log_path = root / result["log"]
        raw = log_path.read_bytes()
        expected_output = [f"{name} stdout", f"{name} stderr"]
        if (
            log_path != log_directory / f"{index:03d}-{name}.py.log"
            or raw.decode().splitlines() != expected_output
            or result["output_bytes"] != len(raw)
            or result["output_sha256"] != hashlib.sha256(raw).hexdigest()
        ):
            raise AssertionError(f"Parallel output evidence drifted: {name}")

    expected_markers = [
        (marker, path)
        for path, code in expected if code
        for marker in (
            "TRACKTEMPLATE_VALIDATOR_FAILURE",
            "TRACKTEMPLATE_VALIDATOR_FAILURE_OUTPUT_BEGIN",
            "TRACKTEMPLATE_VALIDATOR_FAILURE_OUTPUT_END",
        )
    ]
    observed_markers = []
    for line in errors.getvalue().splitlines():
        marker, _, payload = line.partition("=")
        if marker.startswith("TRACKTEMPLATE_VALIDATOR_FAILURE"):
            observed_markers.append((marker, json.loads(payload)["path"]))
    if observed_markers != expected_markers:
        raise AssertionError(f"Parallel failure evidence interleaved: {observed_markers}")

    summary = runner.build_summary("ci", results)
    manifest_path = runner.write_manifest(
        root=root,
        log_directory=log_directory,
        profile="ci",
        results=results,
        summary=summary,
        execution={"workers": 2},
    )
    manifest = json.loads((root / manifest_path).read_text(encoding="utf-8"))
    if (
        manifest["results"] != results
        or manifest["summary"] != summary
        or manifest["execution"] != {"workers": 2}
        or summary["failed"] != [path for path, code in expected if code]
        or summary["passed_count"] != 2
    ):
        raise AssertionError("Parallel manifest does not index every result")

    try:
        runner.run_validators(
            root=root,
            validators=(),
            profile="local",
            log_directory=root / "local-parallel",
            workers=2,
        )
    except ValueError:
        if (root / "local-parallel").exists():
            raise AssertionError("Rejected local parallel run created a log directory")
    else:
        raise AssertionError("Runner accepted parallel workstation validation")


def validate():
    recovery = pathlib.Path("tests") / runner.RECOVERY_VALIDATOR
    local_command = runner.validator_command(
        recovery,
        "local",
        python_executable="python-under-test",
    )
    ci_command = runner.validator_command(
        recovery,
        "ci",
        python_executable="python-under-test",
    )
    if local_command[-1] != "--live-workstation":
        raise AssertionError("local profile lost workstation recovery evidence")
    if "--live-workstation" in ci_command:
        raise AssertionError("CI profile incorrectly requires local-only evidence")

    with tempfile.TemporaryDirectory(
        prefix="tracktemplate-standalone-runner-"
    ) as temporary:
        fixture_root = pathlib.Path(temporary)
        tests_root = fixture_root / "tests"
        tests_root.mkdir()
        _write_validator(
            tests_root / "validate_a_failure.py",
            "failure.marker",
            3,
            (
                "sys.stdout.write('failure-start\\n' + "
                "('x' * 12000) + '\\nfailure-end\\n'); "
                "sys.stderr.write('failure-stderr\\n')"
            ),
        )
        _write_validator(
            tests_root / "validate_b_success.py",
            "success.marker",
            0,
            "sys.stdout.write('success-noise-' + ('y' * 12000) + '\\n')",
        )
        (tests_root / "not_a_validator.py").write_text(
            "raise AssertionError('must not run')\n",
            encoding="utf-8",
        )

        validators = runner.discover_validators(fixture_root)
        if [path.name for path in validators] != [
            "validate_a_failure.py",
            "validate_b_success.py",
        ]:
            raise AssertionError("validator discovery is incomplete or unordered")

        captured_output = io.StringIO()
        captured_errors = io.StringIO()
        log_directory = fixture_root / "retained-output"
        with contextlib.redirect_stdout(captured_output), contextlib.redirect_stderr(
            captured_errors
        ):
            results = runner.run_validators(
                root=fixture_root,
                validators=validators,
                profile="ci",
                log_directory=log_directory,
                python_executable=sys.executable,
            )
        if not (fixture_root / "failure.marker").is_file():
            raise AssertionError("failing validator did not run")
        if not (fixture_root / "success.marker").is_file():
            raise AssertionError("runner stopped after the first failure")
        if captured_output.getvalue():
            raise AssertionError("successful validator output reached stdout")
        failure_output = captured_errors.getvalue()
        if failure_output.count("TRACKTEMPLATE_VALIDATOR_FAILURE=") != 1:
            raise AssertionError("runner did not emit one bounded failure record")
        if "failure-start" not in failure_output or "failure-end" not in failure_output:
            raise AssertionError("bounded failure detail lost the head or tail")
        if "success-noise" in failure_output:
            raise AssertionError("successful validator output reached stderr")
        if len(failure_output.encode("utf-8")) > (
            runner.FAILURE_EXCERPT_BYTES + 2048
        ):
            raise AssertionError("failure detail exceeded its bounded allowance")

        by_path = {result["path"]: result for result in results}
        failure = by_path["tests/validate_a_failure.py"]
        success = by_path["tests/validate_b_success.py"]
        for result in (failure, success):
            if result["command"][0] != sys.executable:
                raise AssertionError("retained validator command is incorrect")
            if type(result["elapsed_ms"]) is not int or result["elapsed_ms"] <= 0:
                raise AssertionError("retained validator elapsed time is invalid")
            log_path = fixture_root / result["log"]
            raw_output = log_path.read_bytes()
            if result["output_bytes"] != len(raw_output):
                raise AssertionError("retained output byte count is incorrect")
            if result["output_sha256"] != hashlib.sha256(raw_output).hexdigest():
                raise AssertionError("retained output identity is incorrect")
        failure_log = (fixture_root / failure["log"]).read_text(
            encoding="utf-8"
        )
        if not all(
            value in failure_log
            for value in ("failure-start", "failure-end", "failure-stderr")
        ):
            raise AssertionError("failing validator output was not retained")
        success_log = (fixture_root / success["log"]).read_text(
            encoding="utf-8"
        )
        if "success-noise" not in success_log:
            raise AssertionError("successful validator output was not retained")

        summary = runner.build_summary("ci", results)
        expected = {
            "failed": ["tests/validate_a_failure.py"],
            "failed_count": 1,
            "passed_count": 1,
            "profile": "ci",
            "total_count": 2,
        }
        if summary != expected:
            raise AssertionError(
                "standalone summary drifted: {!r}".format(summary)
            )

        manifest_path = runner.write_manifest(
            root=fixture_root,
            log_directory=log_directory,
            profile="ci",
            results=results,
            summary=summary,
        )
        manifest = json.loads((fixture_root / manifest_path).read_text())
        if manifest["summary"] != expected or manifest["results"] != results:
            raise AssertionError("retained manifest does not index the full run")
        impact = manifest["change_impact"]
        if impact["mode"] != "report_only" or impact["status"] != "full_review":
            raise AssertionError("retained manifest did not report missing Git context")

        try:
            runner.run_validators(
                root=fixture_root,
                validators=(),
                profile="ci",
                log_directory=fixture_root,
                python_executable=sys.executable,
            )
        except ValueError:
            pass
        else:
            raise AssertionError("runner accepted the repository root as a log")

        _validate_change_impact(fixture_root / "git-impact")
        _validate_parallel_run(fixture_root / "parallel")

    print("Standalone validation runner contract passed")


if __name__ == "__main__":
    validate()
