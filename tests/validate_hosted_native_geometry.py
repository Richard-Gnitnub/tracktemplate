#!/usr/bin/env python3
"""Check hosted-pilot admission and evidence without launching FreeCAD."""

import ast
import contextlib
import copy
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools import hosted_native_geometry_pilot as pilot  # noqa: E402


PROFILE = (
    "linux-x86_64-flatpak-freecad-1.1.4-"
    "py3.13.15-qt6.11.2-coin4.0.10"
)
GEOMETRY_SENTINEL = (
    "Phase 6 transition transient exact geometry validation passed"
)
RUNTIME_SENTINEL = "TRACKTEMPLATE_HOSTED_RUNTIME="


def hosted_environment():
    return {
        "GITHUB_ACTIONS": "true",
        "GITHUB_REPOSITORY": "Richard-Gnitnub/tracktemplate",
        "GITHUB_EVENT_NAME": "workflow_dispatch",
        "GITHUB_RUN_ATTEMPT": "1",
        "RUNNER_ENVIRONMENT": "github-hosted",
        "RUNNER_OS": "Linux",
        "RUNNER_ARCH": "X64",
    }


def meminfo(available_kib=12 * 1024**2):
    return (
        "MemTotal:       16777216 kB\n"
        f"MemAvailable:   {available_kib} kB\n"
        "SwapTotal:             0 kB\n"
        "SwapFree:              0 kB\n"
    )


def live_sample():
    return {
        "monotonic_seconds": 1.0,
        "memory.current": "1048576",
        "memory.peak": "2097152",
        "memory.events": "low 0\nhigh 0\nmax 0\noom 0\noom_kill 0\n",
        "memory.swap.current": "0",
        "memory.pressure": (
            "some avg10=0.00 avg60=0.00 avg300=0.00 total=0\n"
            "full avg10=0.00 avg60=0.00 avg300=0.00 total=0\n"
        ),
        "cpu.stat": (
            "usage_usec 300000\nuser_usec 250000\nsystem_usec 50000\n"
            "nr_periods 4\nnr_throttled 0\nthrottled_usec 0\n"
        ),
        "pids.current": "3",
        "cgroup.events": "populated 1\nfrozen 0\n",
        "cgroup.procs": "101\n102\n103\n",
    }


def good_guard():
    return {
        "schema_version": 1,
        "status": "completed",
        "process_exit": 0,
        "process_exit_after_cleanup": 0,
        "cleanup_proved": True,
        "failure_reason": None,
        "execution_failure_reason": None,
        "deadline_cancellation_exit": 0,
        "scope": "tracktemplate-validation-example.scope",
        "invocation": "0123456789abcdef0123456789abcdef",
        "cgroup": "/user.slice/example.scope",
        "limits": {
            "memory_max_mib": 4096,
            "timeout_seconds": 900,
            "cpu_percent": 100,
            "tasks_max": 128,
        },
        "kernel_limits": {
            "memory.max": "4294967296",
            "memory.high": "4294967296",
            "memory.swap.max": "0",
            "cpu.max": "100000 100000",
            "pids.max": "128",
        },
    }


def qualified_output():
    runtime = {
        "compatibility_evaluation": {
            "status": "qualified",
            "matched_profile_id": PROFILE,
            "mismatches": [],
        },
    }
    return RUNTIME_SENTINEL + json.dumps(runtime) + "\n" + (
        GEOMETRY_SENTINEL + "\n"
    )


def native_report():
    return "\nRan 1 test in 0.500s\n\nOK\n"


def rea_report(mode):
    paths = (
        "tests/fixtures/phase9b-rea-bc-source.json",
        "tests/validate_phase1_turnout.py",
        "reference/contracts/phase1-compatibility.json",
        "reference/contracts/phase1-transition-pilot.json",
        "TrackTemplate.FCMacro",
        "model_railway_curve_template_multitrack_v10_2a8a7b15_"
        "chair_performance_and_representation.FCMacro",
    )
    native = mode == "native"
    checks = {
        "source_scalars": 425, "timber_records": 165, "rail_anchors": 70,
        "mapped_points": 1, "scene_lines": 319, "canonical_reads": 13,
        "negative_controls": 7, "undo_redo": 2, "save_reopen": 2, "no_op": 1,
    }
    if not native:
        checks = dict.fromkeys(checks, 0)
    return {
        "mode": mode, "status": "PASS", "tests": 2 if native else 1,
        "failures": 0, "errors": 0, "skips": 0,
        "documents_created": 2 if native else 0, "documents_remaining": 0,
        "input_sha256": {
            path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
            for path in paths
        },
        "checks": checks, "elapsed_seconds": 0.5,
    }


class ReaWorkloadTests(unittest.TestCase):
    def assess(self, mode, *, report=None, stdout=None, stderr=None):
        record = rea_report(mode) if report is None else report
        output = qualified_output().replace(GEOMETRY_SENTINEL + "\n", "")
        output += "TRACKTEMPLATE_REA_TRACKWORK=" + json.dumps(record) + "\n"
        return pilot.assess_result(
            good_guard(), output if stdout is None else stdout,
            (f"\nRan {record['tests']} tests in 0.500s\n\nOK\n"
             if stderr is None else stderr), [live_sample()], True,
            workload="rea-bc-" + mode,
        )

    def test_workload_commands_are_fixed_and_default_is_unchanged(self):
        transition = [
            "flatpak", "run", "--command=FreeCADCmd",
            "--env=OMP_NUM_THREADS=1", "--env=OPENBLAS_NUM_THREADS=1",
            pilot.guard.APP_ID, "-P", str(ROOT / "tests"), "-t",
            "hosted_transition_geometry_suite.TestTransitionGeometry."
            "test_transition",
        ]
        self.assertEqual(pilot._native_command(), transition)
        for mode in ("readiness", "native"):
            with self.subTest(mode=mode):
                expected = transition[:5] + [
                    "--env=TRACKTEMPLATE_REA_MODE=" + mode,
                    *transition[5:-1], "freecad_validate_rea_trackwork",
                ]
                self.assertEqual(pilot._native_command("rea-bc-" + mode),
                                 expected)
        for name in ("", "REA-BC-native", "native", "x; echo unsafe"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                pilot._native_command(name)

    def test_readiness_and_lifecycle_have_distinct_pass_classifications(self):
        for mode, count, classification in (
            ("readiness", 1, "REA_BC_READINESS_PASS"),
            ("native", 2, "REA_BC_NATIVE_PASS"),
        ):
            with self.subTest(mode=mode):
                result = self.assess(mode)
                self.assertEqual(result["status"], "PASS", result)
                self.assertEqual(result["classification"], classification)
                self.assertEqual(result["workload"], "rea-bc-" + mode)
                self.assertEqual(result["completed_native_tests"], count)
                self.assertEqual(result["rea_trackwork"], rea_report(mode))

    def test_incomplete_or_geometry_bearing_reports_fail_closed(self):
        for mode in ("readiness", "native"):
            variants = [
                {"mode": "native" if mode == "readiness" else "readiness"},
                {"status": "FAIL"}, {"tests": True}, {"failures": 1},
                {"errors": False}, {"skips": 1}, {"documents_remaining": 1},
                {"documents_created": 1}, {"elapsed_seconds": float("nan")},
                {"elapsed_seconds": -1.0}, {"elapsed_seconds": True},
                {"elapsed_seconds": 901.0}, {"elapsed_seconds": 10**400},
                {"unexpected_geometry": [1, 2, 3]}, {"input_sha256": {}},
                {"checks": {}},
            ]
            for updates in variants:
                with self.subTest(mode=mode, updates=updates):
                    record = rea_report(mode)
                    record.update(updates)
                    result = self.assess(mode, report=record)
                    self.assertEqual(result["classification"],
                                     "EVIDENCE_INCOMPLETE", result)
                    self.assertEqual(result["expected_native_tests"],
                                     1 if mode == "readiness" else 2)

    def test_hashes_and_check_counters_must_match_the_selected_mode(self):
        for mode in ("readiness", "native"):
            record = rea_report(mode)
            for group, key, value in (
                ("input_sha256", next(iter(record["input_sha256"])), "0" * 64),
                ("input_sha256", "extra-file", "0" * 64),
                ("checks", "source_scalars", -1),
                ("checks", "source_scalars", True),
                ("checks", "source_scalars", 0 if mode == "native" else 1),
                ("checks", "save_reopen", 1),
                ("checks", "geometry", [1, 2, 3]),
            ):
                with self.subTest(mode=mode, group=group, key=key, value=value):
                    changed = copy.deepcopy(record)
                    changed[group][key] = value
                    self.assertEqual(self.assess(mode, report=changed)[
                        "classification"], "EVIDENCE_INCOMPLETE")

    def test_count_runtime_report_and_no_skips_remain_mandatory(self):
        runtime = qualified_output().replace(GEOMETRY_SENTINEL + "\n", "")
        sentinel = "TRACKTEMPLATE_REA_TRACKWORK="
        report = sentinel + json.dumps(rea_report("native")) + "\n"
        for stdout, stderr in (
            (runtime, None), (runtime + report * 2, None),
            (report, None), (runtime * 2 + report, None),
            (qualified_output(), None),
            (runtime + report, native_report()),
            (runtime + report, "Ran 2 tests in 0.1s\nOK (skipped=1)\n"),
            (runtime + report.replace('"status": "PASS"',
                                      '"status": "FAIL", "status": "PASS"'),
             None),
        ):
            with self.subTest(stdout=stdout, stderr=stderr):
                self.assertEqual(self.assess(
                    "native", stdout=stdout, stderr=stderr,
                )["classification"], "EVIDENCE_INCOMPLETE")

    def test_native_requires_every_deterministic_check_total(self):
        record = rea_report("native")
        for key, count in record["checks"].items():
            if key == "mapped_points":
                continue
            for value in (count - 1, count + 1):
                with self.subTest(key=key, value=value):
                    changed = copy.deepcopy(record)
                    changed["checks"][key] = value
                    self.assertEqual(self.assess("native", report=changed)[
                        "classification"], "EVIDENCE_INCOMPLETE")
        for value in (0, -1, True):
            with self.subTest(mapped_points=value):
                changed = copy.deepcopy(record)
                changed["checks"]["mapped_points"] = value
                self.assertEqual(self.assess("native", report=changed)[
                    "classification"], "EVIDENCE_INCOMPLETE")


class HostedAdmissionTests(unittest.TestCase):
    def test_exact_host_and_minimum_headroom_are_admitted(self):
        result = pilot.validate_admission(hosted_environment(), meminfo())
        self.assertIsInstance(result, dict)
        self.assertTrue(result)

    def test_missing_hosted_authority_is_rejected(self):
        for key in hosted_environment():
            with self.subTest(key=key):
                environment = hosted_environment()
                del environment[key]
                with self.assertRaises(ValueError):
                    pilot.validate_admission(environment, meminfo())

    def test_wrong_repository_trigger_retry_or_runner_is_rejected(self):
        alternatives = {
            "GITHUB_ACTIONS": "false",
            "GITHUB_REPOSITORY": "someone/tracktemplate",
            "GITHUB_EVENT_NAME": "pull_request",
            "GITHUB_RUN_ATTEMPT": "2",
            "RUNNER_ENVIRONMENT": "self-hosted",
            "RUNNER_OS": "Windows",
            "RUNNER_ARCH": "ARM64",
        }
        for key, value in alternatives.items():
            with self.subTest(key=key):
                environment = hosted_environment()
                environment[key] = value
                with self.assertRaises(ValueError):
                    pilot.validate_admission(environment, meminfo())

    def test_insufficient_headroom_is_rejected(self):
        with self.assertRaises(ValueError):
            pilot.validate_admission(
                hosted_environment(), meminfo(12 * 1024**2 - 1),
            )

    def test_missing_or_invalid_memory_telemetry_is_rejected(self):
        for text in ("", "MemAvailable: invalid kB\n", "MemTotal: 0 kB\n"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                pilot.validate_admission(hosted_environment(), text)


class HostedResultTests(unittest.TestCase):
    def assess(self, *, guard=None, stdout=None, stderr=None, samples=None,
               clearance=True):
        return pilot.assess_result(
            good_guard() if guard is None else guard,
            qualified_output() if stdout is None else stdout,
            native_report() if stderr is None else stderr,
            [live_sample()] if samples is None else samples,
            clearance,
        )

    def assert_failed(self, result, classification=None):
        self.assertEqual(result["status"], "FAIL", result)
        self.assertIn(result["classification"], {
            "SETUP_FAILURE", "TIMEOUT", "MEMORY_LIMIT", "CLEANUP_FAILURE",
            "GEOMETRY_FAILURE", "EVIDENCE_INCOMPLETE",
        })
        if classification is not None:
            self.assertEqual(result["classification"], classification)

    def test_complete_single_native_test_passes(self):
        result = self.assess()
        self.assertEqual(result["status"], "PASS")
        # The L1 controller also reuses the default resource assessor.
        self.assertNotIn("workload", result)

    def test_prelaunch_refusal_is_setup_failure(self):
        guard = good_guard()
        guard.update(status="refused", process_exit=None,
                     failure_reason="foreign-freecad-instance")
        self.assert_failed(self.assess(guard=guard), "SETUP_FAILURE")

    def test_failed_prerequisites_are_not_geometry_failures(self):
        for reason in (
            "scope-gate-unproved", "containment-unproved", "deadline-unarmed",
        ):
            with self.subTest(reason=reason):
                guard = good_guard()
                guard.update(
                    status="failed", process_exit=-15,
                    failure_reason=reason, execution_failure_reason=reason,
                )
                self.assert_failed(self.assess(guard=guard), "SETUP_FAILURE")

    def test_deadline_and_memory_stops_remain_distinct(self):
        for reason, classification in (
            ("deadline-exceeded", "TIMEOUT"),
            ("memory-limit", "MEMORY_LIMIT"),
        ):
            with self.subTest(reason=reason):
                guard = good_guard()
                guard.update(status="failed", process_exit=1,
                             failure_reason=reason)
                self.assert_failed(self.assess(guard=guard), classification)

    def test_nonzero_geometry_exit_cannot_pass(self):
        guard = good_guard()
        guard.update(status="failed", process_exit=1,
                     failure_reason="payload-nonzero")
        self.assert_failed(self.assess(guard=guard), "GEOMETRY_FAILURE")

    def test_nonzero_exit_without_runtime_qualification_is_setup_failure(self):
        guard = good_guard()
        guard.update(status="failed", process_exit=1,
                     failure_reason="payload-nonzero")
        self.assert_failed(
            self.assess(guard=guard, stdout=""), "SETUP_FAILURE",
        )

    def test_final_memory_stop_overrides_earlier_payload_failure(self):
        guard = good_guard()
        guard.update(
            status="failed", process_exit=1,
            failure_reason="memory-limit",
            execution_failure_reason="payload-nonzero",
        )
        self.assert_failed(self.assess(guard=guard), "MEMORY_LIMIT")

    def test_cleanup_and_deadline_cancellation_are_required(self):
        for key, value in (
            ("cleanup_proved", False),
            ("deadline_cancellation_exit", 5),
        ):
            with self.subTest(key=key):
                guard = good_guard()
                guard[key] = value
                self.assert_failed(self.assess(guard=guard))
        self.assert_failed(self.assess(clearance=False), "CLEANUP_FAILURE")

    def test_geometry_sentinel_must_appear_exactly_once(self):
        for stdout in (
            qualified_output().replace(GEOMETRY_SENTINEL, ""),
            qualified_output() + GEOMETRY_SENTINEL + "\n",
        ):
            with self.subTest(stdout=stdout):
                self.assert_failed(self.assess(stdout=stdout))

    def test_runtime_report_must_be_exact_and_qualified(self):
        for stdout in (
            GEOMETRY_SENTINEL + "\n",
            qualified_output().replace(PROFILE, "unqualified-profile"),
            qualified_output().replace('"qualified"', '"unqualified"'),
            RUNTIME_SENTINEL + "not JSON\n" + GEOMETRY_SENTINEL + "\n",
        ):
            with self.subTest(stdout=stdout):
                self.assert_failed(self.assess(stdout=stdout))

    def test_native_count_success_and_no_skips_are_required(self):
        for stderr in (
            "", "Ran 0 tests in 0.1s\n\nOK\n",
            "Ran 2 tests in 0.1s\n\nOK\n",
            "Ran 1 test in 0.1s\n\nOK (skipped=1)\n",
            "Ran 1 test in 0.1s\n\nFAILED (failures=1)\n",
        ):
            with self.subTest(stderr=stderr):
                self.assert_failed(self.assess(stderr=stderr))

    def test_missing_live_sample_or_live_field_fails(self):
        self.assert_failed(self.assess(samples=[]), "EVIDENCE_INCOMPLETE")
        for key in live_sample():
            if key == "monotonic_seconds":
                continue
            with self.subTest(key=key):
                sample = live_sample()
                del sample[key]
                self.assert_failed(self.assess(samples=[sample]))

    def test_memory_limit_events_or_swap_cannot_pass(self):
        for name in ("high", "max", "oom", "oom_kill"):
            with self.subTest(name=name):
                sample = live_sample()
                sample["memory.events"] = sample["memory.events"].replace(
                    name + " 0\n", name + " 1\n",
                )
                self.assert_failed(
                    self.assess(samples=[sample]), "MEMORY_LIMIT",
                )
        sample = live_sample()
        sample["memory.swap.current"] = "4096"
        self.assert_failed(self.assess(samples=[sample]), "MEMORY_LIMIT")

    def test_removed_terminal_sample_requires_live_evidence_and_cleanup(self):
        terminal = {key: None for key in live_sample()}
        terminal["monotonic_seconds"] = 2.0
        self.assertEqual(
            self.assess(samples=[live_sample(), terminal])["status"], "PASS",
        )
        self.assert_failed(self.assess(samples=[terminal]))
        self.assert_failed(self.assess(
            samples=[live_sample(), terminal], clearance=False,
        ))

    def test_partially_missing_terminal_sample_fails(self):
        terminal = copy.deepcopy(live_sample())
        terminal["monotonic_seconds"] = 2.0
        terminal["memory.current"] = None
        self.assert_failed(self.assess(samples=[live_sample(), terminal]))

    def test_final_samples_contribute_peak_memory_and_cpu(self):
        before = live_sample()
        before["memory.peak"] = "33554432"
        before["cpu.stat"] = before["cpu.stat"].replace(
            "usage_usec 300000", "usage_usec 900000",
        )
        after = live_sample()
        after["memory.peak"] = "67108864"
        after["cpu.stat"] = after["cpu.stat"].replace(
            "usage_usec 300000", "usage_usec 1200000",
        )
        after["pids.current"] = "0"
        after["cgroup.events"] = "populated 0\nfrozen 0\n"
        after["cgroup.procs"] = ""
        for final_samples, expected_peak, expected_cpu in (
            ({"before_cleanup": before}, 33554432, 900000),
            ({"after_cleanup": after}, 67108864, 1200000),
            ({"before_cleanup": before, "after_cleanup": after},
             67108864, 1200000),
        ):
            with self.subTest(final_samples=list(final_samples)):
                guard = good_guard()
                guard.update(final_samples)
                result = self.assess(guard=guard)
                self.assertEqual(result["status"], "PASS", result)
                self.assertEqual(
                    result["peak_cgroup_memory_bytes"], expected_peak,
                )
                self.assertEqual(result["cpu_usage_usec"], expected_cpu)

    def test_absent_final_accounting_is_labelled_as_sampled_lower_bound(self):
        removed = {key: None for key in live_sample()}
        for final_samples in (
            {}, {"before_cleanup": removed, "after_cleanup": removed},
        ):
            with self.subTest(final_samples=list(final_samples)):
                guard = good_guard()
                guard.update(final_samples)
                result = self.assess(guard=guard)
                self.assertEqual(result["status"], "PASS", result)
                self.assertEqual(
                    result.get("resource_accounting"), "sampled-lower-bound",
                )

    def test_memory_limit_events_in_final_samples_cannot_pass(self):
        for name in ("before_cleanup", "after_cleanup"):
            with self.subTest(name=name):
                final = live_sample()
                final["memory.events"] = final["memory.events"].replace(
                    "oom_kill 0", "oom_kill 1",
                )
                guard = good_guard()
                guard[name] = final
                self.assert_failed(self.assess(guard=guard), "MEMORY_LIMIT")


class DeadlineResultTests(unittest.TestCase):
    def test_failed_cancellation_needs_independent_true_clearance(self):
        result = good_guard()
        result["deadline_cancellation_exit"] = 5
        for clearance in (False, None, "true", 1, True):
            with self.subTest(clearance=clearance):
                assessment = pilot.assess_result(
                    result, qualified_output(), native_report(),
                    [live_sample()], True, deadline_clearance=clearance,
                )
                self.assertEqual(assessment["status"],
                                 "PASS" if clearance is True else "FAIL")
                if clearance is not True:
                    self.assertEqual(assessment["classification"],
                                     "CLEANUP_FAILURE")

    def test_unexpected_cancellation_exit_cannot_be_overridden(self):
        result = good_guard()
        result["deadline_cancellation_exit"] = 1
        assessment = pilot.assess_result(
            result, qualified_output(), native_report(), [live_sample()],
            True, deadline_clearance=True,
        )
        self.assertEqual(assessment["status"], "FAIL")
        self.assertEqual(assessment["classification"], "CLEANUP_FAILURE")

    def test_deadline_proof_does_not_override_other_failures(self):
        for changes, classification in (
            ({"cleanup_proved": False}, "CLEANUP_FAILURE"),
            ({"status": "failed", "failure_reason": "deadline-exceeded"},
             "TIMEOUT"),
            ({"status": "failed", "failure_reason": "memory-limit"},
             "MEMORY_LIMIT"),
            ({"status": "failed", "process_exit": 1,
              "failure_reason": "payload-nonzero"}, "GEOMETRY_FAILURE"),
        ):
            with self.subTest(classification=classification):
                result = good_guard()
                result["deadline_cancellation_exit"] = 5
                result.update(changes)
                assessment = pilot.assess_result(
                    result, qualified_output(), native_report(),
                    [live_sample()], True, deadline_clearance=True,
                )
                self.assertEqual(assessment["status"], "FAIL")
                self.assertEqual(assessment["classification"], classification)


class DeadlineClearanceTests(unittest.TestCase):
    watchdog = "tracktemplate-validation-0123456789abcdef0123456789abcdef"

    def properties(self, suffix, load_state="not-found"):
        values = {
            "Id": self.watchdog + suffix,
            "LoadState": load_state,
            "ActiveState": "inactive",
            "SubState": "dead",
            "Job": "",
        }
        if suffix == ".service":
            values.update(MainPID="0", ControlPID="0", ControlGroup="")
        return values

    def readback(self, suffix, load_state="not-found"):
        return "".join(name + "=" + value + "\n" for name, value in
                       self.properties(suffix, load_state).items())

    def probe(self, *, outputs=None, fail_suffix=None, failure=None,
              result=None):
        result = good_guard() if result is None else result
        result.setdefault("watchdog", self.watchdog)
        observed = []
        outputs = outputs or {}

        def command(argv, **kwargs):
            observed.append(list(argv))
            self.assertEqual(argv[:4],
                             ["systemctl", "--user", "show", "--all"])
            unit = argv[-1]
            self.assertIn(unit, [self.watchdog + ".timer",
                                 self.watchdog + ".service"])
            suffix = ".timer" if unit.endswith(".timer") else ".service"
            fields = list(self.properties(suffix))
            self.assertEqual(argv[4:-1:2], ["-p"] * len(fields))
            self.assertEqual(set(argv[5:-1:2]), set(fields))
            self.assertFalse(kwargs["check"])
            self.assertTrue(kwargs["capture_output"])
            self.assertTrue(kwargs["text"])
            self.assertEqual(kwargs["timeout"], 15)
            if suffix == fail_suffix and isinstance(failure, Exception):
                raise failure
            return subprocess.CompletedProcess(
                argv, failure if suffix == fail_suffix else 0,
                outputs.get(suffix, self.readback(suffix)), "query diagnostic",
            )

        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            with patch.object(pilot, "OUTPUT", directory), patch.object(
                pilot.subprocess, "run", side_effect=command,
            ):
                proved = pilot._deadline_clearance(result)
            receipt = json.loads(
                (directory / "deadline-clearance.json").read_text(),
            )
        self.assertIs(receipt["proved"], proved)
        self.assertEqual(receipt["watchdog"], result.get("watchdog"))
        self.assertEqual([row["command"] for row in receipt["observations"]],
                         observed)
        for row in receipt["observations"]:
            if "error" not in row:
                self.assertEqual(row["stderr"], "query diagnostic")
                suffix = (".timer" if row["command"][-1].endswith(".timer")
                          else ".service")
                self.assertEqual(row["stdout"], outputs.get(
                    suffix, self.readback(suffix),
                ))
                self.assertIn("returncode", row)
        return proved, observed

    def test_loaded_or_unloaded_inactive_deadline_units_are_proved(self):
        for timer in ("loaded", "not-found"):
            for service in ("loaded", "not-found"):
                with self.subTest(timer=timer, service=service):
                    proved, observed = self.probe(outputs={
                        ".timer": self.readback(".timer", timer),
                        ".service": self.readback(".service", service),
                    })
                    self.assertIs(proved, True)
                    self.assertEqual(len(observed), 2)

    def test_active_missing_duplicate_or_wrong_unit_readback_is_rejected(self):
        for suffix in (".timer", ".service"):
            original = self.readback(suffix)
            variants = (
                original.replace("ActiveState=inactive", "ActiveState=active"),
                original.replace("SubState=dead", "SubState=running"),
                original.replace("LoadState=not-found", "LoadState=error"),
                original.replace("Job=\n", "Job=123 /job/123\n"),
                original.replace("Id=" + self.watchdog,
                                 "Id=tracktemplate-validation-foreign"),
                original + "Id=" + self.watchdog + suffix + "\n",
                "", "malformed output\n",
                *(original.replace(name + "=" + value + "\n", "")
                  for name, value in self.properties(suffix).items()),
            )
            for output in variants:
                with self.subTest(suffix=suffix, output=output):
                    self.assertIs(self.probe(outputs={suffix: output})[0],
                                  False)

    def test_service_processes_or_control_group_cannot_pass(self):
        original = self.readback(".service")
        for field, value in (("MainPID", "900"), ("ControlPID", "901"),
                             ("ControlGroup", "/user.slice/owned.service")):
            with self.subTest(field=field):
                output = original.replace(
                    field + "=" + self.properties(".service")[field],
                    field + "=" + value,
                )
                self.assertIs(self.probe(outputs={".service": output})[0],
                              False)

    def test_errors_and_timeouts_cannot_prove_clearance(self):
        for suffix in (".timer", ".service"):
            for failure in (
                1, OSError("query unavailable"),
                subprocess.TimeoutExpired("systemctl", 15),
            ):
                with self.subTest(suffix=suffix, failure=str(failure)):
                    self.assertIs(self.probe(fail_suffix=suffix,
                                             failure=failure)[0], False)

    def test_invalid_owned_name_or_unproved_cleanup_never_queries(self):
        variants = [
            {"watchdog": value} for value in (
                None, "", "--all", self.watchdog + ".service",
                "tracktemplate-validation-" + "g" * 32,
                "tracktemplate-validation-" + "0" * 31,
                self.watchdog + "\n",
            )
        ] + [{"cleanup_proved": False}]
        for changes in variants:
            with self.subTest(changes=changes):
                result = good_guard()
                result.update(changes)
                proved, observed = self.probe(result=result)
                self.assertIs(proved, False)
                self.assertEqual(observed, [])


class NativeWrapperTests(unittest.TestCase):
    def load_wrapper(self):
        path = ROOT / "tests/hosted_transition_geometry_suite.py"
        specification = importlib.util.spec_from_file_location(
            "_hosted_geometry_offline_wrapper", path,
        )
        module = importlib.util.module_from_spec(specification)
        with patch.dict(sys.modules, {"FreeCAD": None, "Part": None}):
            specification.loader.exec_module(module)
        return module

    def test_import_is_safe_without_freecad(self):
        module = self.load_wrapper()
        self.assertTrue(issubclass(module.TestTransitionGeometry,
                                   unittest.TestCase))

    def test_one_method_uses_unchanged_validator_and_reports_runtime(self):
        module = self.load_wrapper()
        report = {"compatibility_evaluation": {
            "status": "qualified", "matched_profile_id": PROFILE,
        }}
        output = io.StringIO()
        with patch("tracktemplate.bootstrap.require_qualified_runtime",
                   return_value=report), patch.object(
                       module.runpy, "run_path", return_value={},
                   ) as run_path, contextlib.redirect_stdout(output):
            result = unittest.TestResult()
            module.TestTransitionGeometry("test_transition").run(result)
        self.assertTrue(result.wasSuccessful(), result.errors)
        self.assertEqual(result.testsRun, 1)
        self.assertEqual(result.skipped, [])
        self.assertEqual(run_path.call_count, 1)
        self.assertEqual(
            Path(run_path.call_args.args[0]),
            ROOT / "tests/freecad_validate_phase6_transition_exact_geometry.py",
        )
        self.assertIn(RUNTIME_SENTINEL, output.getvalue())
        self.assertIn(PROFILE, output.getvalue())

    def test_verbose_runner_keeps_runtime_report_on_its_own_line(self):
        module = self.load_wrapper()
        report = {"compatibility_evaluation": {
            "status": "qualified", "matched_profile_id": PROFILE,
            "mismatches": [],
        }}
        output = io.StringIO()
        with (
            patch("tracktemplate.bootstrap.require_qualified_runtime",
                  return_value=report),
            patch.object(module.runpy, "run_path", side_effect=lambda _path:
                         print(GEOMETRY_SENTINEL)) as run_path,
            contextlib.redirect_stdout(output),
        ):
            result = unittest.TextTestRunner(stream=output, verbosity=2).run(
                unittest.TestSuite([
                    module.TestTransitionGeometry("test_transition"),
                ]),
            )
        self.assertTrue(result.wasSuccessful(), result.errors)
        self.assertEqual(result.testsRun, 1)
        self.assertEqual(result.skipped, [])
        run_path.assert_called_once_with(str(
            ROOT / "tests/freecad_validate_phase6_transition_exact_geometry.py"
        ))
        assessment = pilot.assess_result(
            good_guard(), output.getvalue(), "", [live_sample()], True,
        )
        self.assertEqual(assessment["status"], "PASS", output.getvalue())
        self.assertEqual(sum(line.startswith(RUNTIME_SENTINEL)
                             for line in output.getvalue().splitlines()), 1)

    def test_original_validator_failure_propagates(self):
        module = self.load_wrapper()
        report = {"compatibility_evaluation": {
            "status": "qualified", "matched_profile_id": PROFILE,
        }}
        original_error = AssertionError("original geometry comparison failed")
        with patch("tracktemplate.bootstrap.require_qualified_runtime",
                   return_value=report), patch.object(
                       module.runpy, "run_path", side_effect=original_error,
                   ) as run_path, contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(AssertionError) as caught:
                case = module.TestTransitionGeometry("test_transition")
                case.test_transition()
        self.assertIs(caught.exception, original_error)
        run_path.assert_called_once()

    def test_other_qualified_profile_is_refused_before_geometry(self):
        module = self.load_wrapper()
        report = {"compatibility_evaluation": {
            "status": "qualified", "matched_profile_id": "other-profile",
        }}
        with patch("tracktemplate.bootstrap.require_qualified_runtime",
                   return_value=report), patch.object(
                       module.runpy, "run_path",
                   ) as run_path, contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(AssertionError):
                case = module.TestTransitionGeometry("test_transition")
                case.test_transition()
        run_path.assert_not_called()


def exit_profile_report(mode):
    record = rea_report(mode)
    if mode == "readiness":
        record["checks"] = {
            "profile_constructors": 1, "profile_constructor_refusals": 1,
            "schema2_round_trips": 1, "schema2_refusals": 2,
        }
    else:
        record["checks"] = {
            "source_roads": 3, "baseline_rail_records": 90,
            "baseline_timber_records": 96, "unchanged_connector_paths": 4,
            "exit_body_records": 6, "exit_local_corners": 24,
            "exit_mapped_points": 102, "exit_scene_lines": 6,
            "initial_selected_scene_lines": 196, "canonical_reads": 12,
            "schema1_reads": 4, "schema2_reads": 8,
            "successful_profile_toggles": 4, "default_scene_equalities": 3,
            "reselect_scene_equalities": 2, "rollback_scene_equalities": 1,
            "redo_scene_equalities": 1, "reopen_scene_equalities": 2,
            "no_op": 1, "post_write_rollback": 1,
            "stale_profile_refusal": 1, "undo_redo": 2, "save_reopen": 2,
        }
    name = "tests/freecad_validate_rea_trackwork.py"
    record["input_sha256"][name] = hashlib.sha256(
        (ROOT / name).read_bytes(),
    ).hexdigest()
    return record


class ExitProfileWorkloadTests(unittest.TestCase):
    def assess(self, mode, *, report=None, stdout=None, stderr=None):
        record = exit_profile_report(mode) if report is None else report
        output = qualified_output().replace(GEOMETRY_SENTINEL + "\n", "")
        output += "TRACKTEMPLATE_REA_EXIT_PROFILE=" + json.dumps(record) + "\n"
        return pilot.assess_result(
            good_guard(), output if stdout is None else stdout,
            (f"\nRan {record['tests']} tests in 0.500s\n\nOK\n"
             if stderr is None else stderr), [live_sample()], True,
            workload="rea-bc-exit-" + mode,
        )

    def test_exit_commands_use_only_the_new_explicit_entry(self):
        for mode in ("readiness", "native"):
            command = pilot._native_command("rea-bc-" + mode)
            command[-1] = "freecad_validate_rea_exit_profile"
            self.assertEqual(
                pilot._native_command("rea-bc-exit-" + mode), command,
            )
        for name in ("rea-bc-exit", "rea-bc-exit-gui", "rea-bc-exit-native;"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                pilot._native_command(name)

    def test_exit_readiness_and_native_have_distinct_reports(self):
        for mode in ("readiness", "native"):
            result = self.assess(mode)
            self.assertEqual(result["status"], "PASS", result)
            self.assertEqual(result["classification"],
                             "REA_BC_EXIT_" + mode.upper() + "_PASS")
            self.assertEqual(result["rea_exit_profile"],
                             exit_profile_report(mode))
            self.assertNotIn("rea_trackwork", result)

    def test_exit_counts_and_seventh_input_are_exact(self):
        for mode in ("readiness", "native"):
            original = exit_profile_report(mode)
            for key, count in original["checks"].items():
                for bad in (count + 1, count - 1, True, float(count)):
                    with self.subTest(mode=mode, key=key, bad=bad):
                        changed = copy.deepcopy(original)
                        changed["checks"][key] = bad
                        self.assertEqual(self.assess(mode, report=changed)[
                            "classification"], "EVIDENCE_INCOMPLETE")
            for change in ("missing", "wrong", "extra"):
                changed = copy.deepcopy(original)
                key = "tests/freecad_validate_rea_trackwork.py"
                if change == "missing":
                    del changed["input_sha256"][key]
                elif change == "wrong":
                    changed["input_sha256"][key] = "0" * 64
                else:
                    changed["input_sha256"]["unapproved"] = "0" * 64
                self.assertEqual(self.assess(mode, report=changed)[
                    "classification"], "EVIDENCE_INCOMPLETE")

    def test_exit_report_shape_and_completion_fail_closed(self):
        for mode in ("readiness", "native"):
            for updates in (
                {"mode": "native" if mode == "readiness" else "readiness"},
                {"tests": True}, {"failures": 1}, {"errors": False},
                {"status": "FAIL"}, {"skips": 1}, {"documents_created": 1},
                {"documents_remaining": 1}, {"checks": {}},
                {"elapsed_seconds": float("nan")}, {"elapsed_seconds": True},
                {"elapsed_seconds": -1}, {"elapsed_seconds": 901},
                {"elapsed_seconds": 10**400}, {"geometry": [[1, 2, 3]]},
            ):
                with self.subTest(mode=mode, updates=updates):
                    changed = exit_profile_report(mode)
                    changed.update(updates)
                    self.assertEqual(self.assess(mode, report=changed)[
                        "classification"], "EVIDENCE_INCOMPLETE")

    def test_exit_requires_its_unique_sentinel_runtime_and_test_count(self):
        runtime = qualified_output().replace(GEOMETRY_SENTINEL + "\n", "")
        line = "TRACKTEMPLATE_REA_EXIT_PROFILE=" + json.dumps(
            exit_profile_report("native"),
        ) + "\n"
        for stdout, stderr in (
            (runtime, None), (runtime + line * 2, None), (line, None),
            (runtime * 2 + line, None), (qualified_output(), None),
            (runtime + line, native_report()),
            (runtime + line, "Ran 2 tests in 0.1s\nOK (skipped=1)\n"),
            (runtime + line.replace("REA_EXIT_PROFILE=", "REA_TRACKWORK="),
             None),
            (runtime + line.replace('"status": "PASS"',
                                    '"status": "FAIL", "status": "PASS"'),
             None),
        ):
            with self.subTest(stdout=stdout, stderr=stderr):
                self.assertEqual(self.assess(
                    "native", stdout=stdout, stderr=stderr,
                )["classification"], "EVIDENCE_INCOMPLETE")

    def test_exit_entry_import_and_discovery_never_load_host_or_product(self):
        script = r'''
import importlib.abc
import os
from pathlib import Path
import sys
import unittest
class RefuseHost(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname.split('.')[0] in (
            'FreeCAD', 'FreeCADGui', 'Part', 'pivy', 'PySide6', 'tracktemplate',
        ):
            raise AssertionError('Import-only host/product load: ' + fullname)
sys.meta_path.insert(0, RefuseHost())
sys.path.insert(0, str(Path.cwd() / 'tests'))
import freecad_validate_rea_exit_profile as entry
expected = {
    'readiness': ['Readiness.test_profile_contract_and_entry'],
    'native': ['Native.test_turnout_selected_toggle_and_reopen',
               'Native.test_crossover_selected_toggle_and_reopen'],
}
for mode, names in expected.items():
    os.environ['TRACKTEMPLATE_REA_MODE'] = mode
    suite = entry.load_tests(unittest.defaultTestLoader, None, None)
    assert suite.countTestCases() == len(names)
    assert [test.id().split('.', 1)[1] for test in suite] == names
for mode in ('', 'gui', 'Native'):
    os.environ['TRACKTEMPLATE_REA_MODE'] = mode
    try:
        entry.load_tests(unittest.defaultTestLoader, None, None)
    except ValueError:
        pass
    else:
        raise AssertionError('Unsupported discovery mode admitted')
print('Exit profile native import/discovery passed')
'''
        result = subprocess.run([sys.executable, "-c", script], cwd=ROOT,
                                capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Exit profile native import/discovery passed",
                      result.stdout)

    def test_exit_and_inherited_entries_are_frozen_before_runtime_commands(self):
        read_bytes = Path.read_bytes
        commit = "1" * 40

        def command(*args):
            if args == ("git", "rev-parse", "HEAD"):
                return commit
            if args == (
                "git", "status", "--porcelain", "--untracked-files=no",
            ):
                return ""
            self.fail("Unfrozen exit entry reached runtime metadata")

        for target in ("new", "inherited"):
            def changed_read(path):
                if (target == "inherited"
                        and path == ROOT / pilot.REA_TEST_PATH):
                    return b"changed inherited native helper"
                if path == ROOT / pilot.REA_EXIT_TEST_PATH:
                    return b"exit entry"
                return read_bytes(path)

            frozen = ("0" * 64 if target == "new" else
                      hashlib.sha256(b"exit entry").hexdigest())
            for mode in ("readiness", "native"):
                with (
                    self.subTest(target=target, mode=mode),
                    patch.object(pilot, "REA_EXIT_TEST_SHA256", frozen),
                    patch.object(Path, "read_bytes", changed_read),
                    patch.object(pilot, "_command", side_effect=command),
                    patch.object(pilot.os, "getuid", return_value=1000),
                    patch.dict(pilot.os.environ, {"GITHUB_SHA": commit}),
                    self.assertRaises(ValueError),
                ):
                    pilot._identity("rea-bc-exit-" + mode)


def straight_report(mode):
    record = exit_profile_report(mode)
    if mode == "readiness":
        record["checks"] = {
            "binding_checks": 1, "canonical_round_trips": 5,
            "invalid_source_refusals": 5,
        }
    else:
        record["checks"] = {
            "source_roads": 3, "source_scalars": 27, "rail_records": 90,
            "rail_anchors": 36,
            "timber_records": 135, "exit_body_records": 6,
            "scene_lines": 235, "mapped_points": 1, "line_rail_samples": 1,
            "boundary_cases": 4, "boundary_line_points": 2,
            "cap_controls": 1, "unsupported_controls": 3,
            "canonical_reads": 9, "no_op": 1, "source_changeback": 2,
            "undo_redo": 2, "save_reopen": 2,
            "reopen_scene_equalities": 2, "changeback_scene_equalities": 1,
            "redo_scene_equalities": 1, "boundary_refusal": 1,
        }
    name = "tests/validate_rea_straight_closure.py"
    record["input_sha256"][name] = hashlib.sha256(
        (ROOT / name).read_bytes(),
    ).hexdigest()
    return record


class StraightWorkloadTests(unittest.TestCase):
    @contextlib.contextmanager
    def _composed_readiness_case(self):
        """Use both real session layers without a host runtime or document."""
        import types
        import freecad_validate_rea_straight as entry
        from tracktemplate import api
        from tracktemplate.compatibility import (
            b15_workflow_host, transition_workflow,
        )
        from validate_phase7_concentric_core import _fixture
        from validate_rea_straight_consumers import (
            CALLERS, INNER, actual_functions, railway_module,
        )

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            contract = _fixture(root)
            host = b15_workflow_host.load_b15_workflow_host(root, contract)
            module = host.module
            actual_functions(module, (*CALLERS, INNER))
            railway = railway_module()
            for name in ("TURNOUT_HAND_LEFT", "TURNOUT_ORIENTATION_FACING"):
                setattr(module, name, getattr(railway, name))
            for _, name in (
                transition_workflow.CORE_LAYOUT_EXPORT_HOST_OPERATIONS
            ):
                exec(f"def {name}(*args, **kwargs):\n"
                     "    raise AssertionError('Unexpected export')\n",
                     module.__dict__)
            tree = ast.parse((root / "legacy.FCMacro").read_text())
            caller = next(node for node in tree.body
                          if isinstance(node, ast.FunctionDef)
                          and node.name == "run_macro")
            caller.body.insert(0, ast.parse("run_production_export()").body[0])
            exec(compile(ast.Module(body=[caller], type_ignores=[]),
                         str(root / "legacy.FCMacro"), "exec"),
                 module.__dict__)
            functions = {name: getattr(api, name) for name in
                         transition_workflow.PRODUCT_FUNCTION_NAMES}
            inner = transition_workflow.ModularTransitionWorkflowSession(
                host, functions,
            )
            outer = transition_workflow.ModularCoreLayoutWorkflowSession(
                inner, api.run_core_layout_export,
            )
            self.assertFalse(hasattr(outer, "_validate_binding"))
            self.assertEqual(outer.routing_record(), inner.routing_record())
            case = entry.Readiness("test_line_contract_and_entry")
            case.session = outer
            case.module = module
            case.state = {
                "app": types.SimpleNamespace(listDocuments=lambda: {}),
                "documents_created": 0,
                "checks": dict.fromkeys(
                    straight_report("readiness")["checks"], 0,
                ),
            }
            yield case

    def test_straight_readiness_runs_through_actual_composed_session(self):
        with self._composed_readiness_case() as case:
            case.test_line_contract_and_entry()
            self.assertEqual(case.state["checks"],
                             straight_report("readiness")["checks"])
            self.assertEqual(case.state["documents_created"], 0)
            self.assertEqual(case.state["app"].listDocuments(), {})

    def test_straight_readiness_refuses_changed_calculation_and_export(self):
        from tracktemplate.compatibility.transition_workflow import (
            TransitionWorkflowError,
        )

        for name in ("build_concentric_core", "run_production_export"):
            with (
                self.subTest(binding=name),
                self._composed_readiness_case() as case,
            ):
                setattr(case.module, name, lambda *args, **kwargs: None)
                with self.assertRaisesRegex(TransitionWorkflowError, "mixed"):
                    case.test_line_contract_and_entry()
                self.assertEqual(case.state["checks"], dict.fromkeys(
                    straight_report("readiness")["checks"], 0,
                ))
                self.assertEqual(case.state["documents_created"], 0)
                self.assertEqual(case.state["app"].listDocuments(), {})

    def assess(self, mode, *, report=None, stdout=None, stderr=None):
        record = straight_report(mode) if report is None else report
        output = qualified_output().replace(GEOMETRY_SENTINEL + "\n", "")
        output += "TRACKTEMPLATE_REA_STRAIGHT=" + json.dumps(record) + "\n"
        return pilot.assess_result(
            good_guard(), output if stdout is None else stdout,
            (f"\nRan {record['tests']} tests in 0.500s\n\nOK\n"
             if stderr is None else stderr), [live_sample()], True,
            workload="rea-bc-straight-" + mode,
        )

    def test_straight_commands_use_only_the_new_explicit_entry(self):
        for mode in ("readiness", "native"):
            command = pilot._native_command("rea-bc-" + mode)
            command[-1] = "freecad_validate_rea_straight"
            self.assertEqual(
                pilot._native_command("rea-bc-straight-" + mode), command,
            )
        for name in ("rea-bc-straight", "rea-bc-straight-gui", "rea-bc-straight-native;"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                pilot._native_command(name)

    def test_straight_readiness_and_native_have_distinct_reports(self):
        for mode in ("readiness", "native"):
            result = self.assess(mode)
            self.assertEqual(result["status"], "PASS", result)
            self.assertEqual(result["classification"],
                             "REA_BC_STRAIGHT_" + mode.upper() + "_PASS")
            self.assertEqual(result["rea_straight"],
                             straight_report(mode))
            self.assertNotIn("rea_trackwork", result)

    def test_straight_counts_and_all_eight_inputs_are_exact(self):
        for mode in ("readiness", "native"):
            original = straight_report(mode)
            for key, count in original["checks"].items():
                for bad in ((0, -1, True, float(count)) if key in (
                        "mapped_points", "line_rail_samples") else
                            (count + 1, count - 1, True, float(count))):
                    with self.subTest(mode=mode, key=key, bad=bad):
                        changed = copy.deepcopy(original)
                        changed["checks"][key] = bad
                        self.assertEqual(self.assess(mode, report=changed)[
                            "classification"], "EVIDENCE_INCOMPLETE")
            for key in original["input_sha256"]:
                for change in ("missing", "wrong", "extra"):
                    changed = copy.deepcopy(original)
                    if change == "missing":
                        del changed["input_sha256"][key]
                    elif change == "wrong":
                        changed["input_sha256"][key] = "0" * 64
                    else:
                        changed["input_sha256"]["unapproved"] = "0" * 64
                    self.assertEqual(self.assess(mode, report=changed)[
                        "classification"], "EVIDENCE_INCOMPLETE")

    def test_straight_report_shape_and_completion_fail_closed(self):
        for mode in ("readiness", "native"):
            for updates in (
                {"mode": "native" if mode == "readiness" else "readiness"},
                {"tests": True}, {"failures": 1}, {"errors": False},
                {"status": "FAIL"}, {"skips": 1}, {"documents_created": 1},
                {"documents_remaining": 1}, {"checks": {}},
                {"elapsed_seconds": float("nan")}, {"elapsed_seconds": True},
                {"elapsed_seconds": -1}, {"elapsed_seconds": 901},
                {"elapsed_seconds": 10**400}, {"geometry": [[1, 2, 3]]},
            ):
                with self.subTest(mode=mode, updates=updates):
                    changed = straight_report(mode)
                    changed.update(updates)
                    self.assertEqual(self.assess(mode, report=changed)[
                        "classification"], "EVIDENCE_INCOMPLETE")

    def test_straight_requires_its_unique_sentinel_runtime_and_test_count(self):
        runtime = qualified_output().replace(GEOMETRY_SENTINEL + "\n", "")
        line = "TRACKTEMPLATE_REA_STRAIGHT=" + json.dumps(
            straight_report("native"),
        ) + "\n"
        for stdout, stderr in (
            (runtime, None), (runtime + line * 2, None), (line, None),
            (runtime * 2 + line, None), (qualified_output(), None),
            (runtime + line, native_report()),
            (runtime + line, "Ran 2 tests in 0.1s\nOK (skipped=1)\n"),
            (runtime + line.replace("REA_STRAIGHT=", "REA_TRACKWORK="),
             None),
            (runtime + line.replace('"status": "PASS"',
                                    '"status": "FAIL", "status": "PASS"'),
             None),
        ):
            with self.subTest(stdout=stdout, stderr=stderr):
                self.assertEqual(self.assess(
                    "native", stdout=stdout, stderr=stderr,
                )["classification"], "EVIDENCE_INCOMPLETE")

    def test_straight_entry_import_and_discovery_never_load_host_or_product(self):
        script = r'''
import importlib.abc
import os
from pathlib import Path
import sys
import unittest
class RefuseHost(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname.split('.')[0] in (
            'FreeCAD', 'FreeCADGui', 'Part', 'pivy', 'PySide6', 'tracktemplate',
        ):
            raise AssertionError('Import-only host/product load: ' + fullname)
sys.meta_path.insert(0, RefuseHost())
sys.path.insert(0, str(Path.cwd() / 'tests'))
import freecad_validate_rea_straight as entry
expected = {
    'readiness': ['Readiness.test_line_contract_and_entry'],
    'native': ['Native.test_turnout_line_changeback_and_reopen',
               'Native.test_crossover_line_and_reopen'],
}
for mode, names in expected.items():
    os.environ['TRACKTEMPLATE_REA_MODE'] = mode
    suite = entry.load_tests(unittest.defaultTestLoader, None, None)
    assert suite.countTestCases() == len(names)
    assert [test.id().split('.', 1)[1] for test in suite] == names
for mode in ('', 'gui', 'Native'):
    os.environ['TRACKTEMPLATE_REA_MODE'] = mode
    try:
        entry.load_tests(unittest.defaultTestLoader, None, None)
    except ValueError:
        pass
    else:
        raise AssertionError('Unsupported discovery mode admitted')
print('Straight native import/discovery passed')
'''
        result = subprocess.run([sys.executable, "-c", script], cwd=ROOT,
                                capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Straight native import/discovery passed",
                      result.stdout)

    def test_straight_and_inherited_entries_are_frozen_before_runtime_commands(self):
        read_bytes = Path.read_bytes
        commit = "1" * 40

        def command(*args):
            if args == ("git", "rev-parse", "HEAD"):
                return commit
            if args == (
                "git", "status", "--porcelain", "--untracked-files=no",
            ):
                return ""
            self.fail("Unfrozen straight entry reached runtime metadata")

        for target in ("new", "inherited", "oracle"):
            def changed_read(path):
                if (target == "inherited"
                        and path == ROOT / pilot.REA_TEST_PATH):
                    return b"changed inherited native helper"
                if (target == "oracle"
                        and path == ROOT / pilot.REA_STRAIGHT_ORACLE_PATH):
                    return b"changed independent oracle"
                if path == ROOT / pilot.REA_STRAIGHT_TEST_PATH:
                    return b"straight entry"
                return read_bytes(path)

            frozen = ("0" * 64 if target == "new" else
                      hashlib.sha256(b"straight entry").hexdigest())
            for mode in ("readiness", "native"):
                with (
                    self.subTest(target=target, mode=mode),
                    patch.object(pilot, "REA_STRAIGHT_TEST_SHA256", frozen),
                    patch.object(Path, "read_bytes", changed_read),
                    patch.object(pilot, "_command", side_effect=command),
                    patch.object(pilot.os, "getuid", return_value=1000),
                    patch.dict(pilot.os.environ, {"GITHUB_SHA": commit}),
                    self.assertRaises(ValueError),
                ):
                    pilot._identity("rea-bc-straight-" + mode)


    def test_straight_witnesses_reach_actual_analytical_roads_without_cad(self):
        import types
        import freecad_validate_rea_straight as entry
        from tracktemplate.compatibility.rea_turnout import (
            ReaTurnoutGeometryAdapter,
        )
        from tracktemplate.domain.rea_turnout import (
            ReaExitSleeperProfile, ReaTurnoutSpecification,
        )
        from validate_rea_straight_consumers import railway_module
        import validate_phase9b_rea_bc_consumers as fixture

        case = entry.Native("test_crossover_line_and_reopen")
        case.state = {"checks": dict.fromkeys(
            straight_report("native")["checks"], 0)}
        case.module = railway_module()
        case._boundaries()
        adapter = ReaTurnoutGeometryAdapter(case.module)
        doc = types.SimpleNamespace(turnouts=[], crossovers=[])
        a = fixture.host(case.module)
        b = fixture.host(case.module, offset=50, name="HostB")
        spec = ReaTurnoutSpecification("B", entry.HEEL_N)
        profile = ReaExitSleeperProfile(entry.PROFILE_ID)
        road = adapter.turnout(
            doc, a, 1500, case.module.TURNOUT_HAND_LEFT,
            case.module.TURNOUT_ORIENTATION_FACING, spec,
            exit_sleeper_profile=profile,
        )
        crossing = adapter.crossover(
            doc, a, b, 1500, spec, minimum_radius=600,
            exit_sleeper_profile=profile,
        )
        for road, offset in ((road, 0), (crossing["turnout_a"], 0),
                             (crossing["turnout_b"], 50)):
            case._road(road, offset)
        for key in ("source_roads", "source_scalars", "rail_records",
                    "rail_anchors", "timber_records", "exit_body_records",
                    "boundary_cases", "boundary_line_points", "cap_controls",
                    "unsupported_controls"):
            self.assertEqual(case.state["checks"][key],
                             straight_report("native")["checks"][key], key)
        for key in ("line_rail_samples", "mapped_points"):
            self.assertGreater(case.state["checks"][key], 0)
        self.assertEqual(vars(doc), {"turnouts": [], "crossovers": []})


class PilotIdentityTests(unittest.TestCase):
    def test_rea_entry_is_frozen_before_runtime_commands(self):
        read_bytes = Path.read_bytes
        entry = b"reviewed REA entry fixture"
        digest = hashlib.sha256(entry).hexdigest()
        commit = "1" * 40

        def changed_read(path):
            return entry if path == ROOT / pilot.REA_TEST_PATH else read_bytes(
                path,
            )

        def command(*args):
            if args == ("git", "rev-parse", "HEAD"):
                return commit
            if args == (
                "git", "status", "--porcelain", "--untracked-files=no",
            ):
                return ""
            self.fail("Unfrozen entry reached runtime metadata: " + repr(args))

        for mode in ("readiness", "native"):
            for frozen in (None, "", "0" * 64, digest + "\n"):
                with (
                    self.subTest(mode=mode, frozen=frozen),
                    patch.object(pilot, "REA_TEST_SHA256", frozen),
                    patch.object(Path, "read_bytes", changed_read),
                    patch.object(pilot, "_command", side_effect=command),
                    patch.object(pilot.os, "getuid", return_value=1000),
                    patch.dict(pilot.os.environ, {"GITHUB_SHA": commit}),
                    self.assertRaises(ValueError),
                ):
                    pilot._identity("rea-bc-" + mode)

    def test_validator_and_guard_match_retained_hashes(self):
        expected = {
            "tests/freecad_validate_rea_trackwork.py": (
                "ac316a5e49794361186f0f78e54db45839ca77f6d0b3905745b350c86c558e3d"
            ),
            "tests/freecad_validate_phase6_transition_exact_geometry.py": (
                "e9df630ef1a33a20b52b0bd961dd4255e9e23ad8344f8832718a095baee7cf51"
            ),
            "tools/freecad_validation_guard.py": (
                "1c8c68350f82133d282e5a79914e44be8b6a5dbf564f7f261448e0e9c66b41f2"
            ),
        }
        self.assertEqual(pilot.TEST_SHA256, expected[pilot.TEST_PATH])
        self.assertEqual(pilot.REA_TEST_SHA256, expected[pilot.REA_TEST_PATH])
        self.assertEqual(
            pilot.GUARD_SHA256, expected["tools/freecad_validation_guard.py"],
        )
        for name, digest in expected.items():
            with self.subTest(name=name):
                self.assertEqual(
                    hashlib.sha256((ROOT / name).read_bytes()).hexdigest(),
                    digest,
                )

    def test_changed_frozen_input_is_rejected_before_runtime_commands(self):
        read_bytes = Path.read_bytes
        commit = "1" * 40

        def command(*args):
            if args == ("git", "rev-parse", "HEAD"):
                return commit
            if args == (
                "git", "status", "--porcelain", "--untracked-files=no",
            ):
                return ""
            self.fail("Changed input reached a runtime command: " + repr(args))

        for name in (pilot.TEST_PATH, "tools/freecad_validation_guard.py"):
            with self.subTest(name=name):
                def changed_read(path):
                    original = read_bytes(path)
                    if path == ROOT / name:
                        return original + b"\n"
                    return original

                with (
                    patch.object(Path, "read_bytes", changed_read),
                    patch.object(pilot, "_command", side_effect=command),
                    patch.object(pilot.os, "getuid", return_value=1000),
                    patch.dict(pilot.os.environ, {"GITHUB_SHA": commit}),
                    self.assertRaisesRegex(ValueError, "identity changed"),
                ):
                    pilot._identity()

    def test_workflow_is_manual_read_only_pinned_and_non_cancelling(self):
        path = ROOT / ".github/workflows/native-geometry-pilot.yml"
        workflow = path.read_text()

        def top_block(name):
            match = re.search(
                rf"^{name}:\n((?:[ \t].*\n|\n)*)", workflow, re.MULTILINE,
            )
            self.assertIsNotNone(match, name)
            return [
                line.strip() for line in match[1].splitlines() if line.strip()
            ]

        self.assertEqual(top_block("on"), [
            "workflow_dispatch:", "inputs:", "workload:",
            "description: Bounded native workload", "required: true",
            "type: choice", "default: transition", "options:",
            "- transition", "- rea-bc-readiness", "- rea-bc-native",
            "- rea-bc-exit-readiness", "- rea-bc-exit-native",
            "- rea-bc-straight-readiness", "- rea-bc-straight-native",
            "- runtime-observation", "- compatibility-readiness",
            "- compatibility-acquisition-diagnostic",
            "- compatibility-qualification",
            "readiness_control:",
            "description: Exact reviewed compatibility readiness control JSON",
            "required: false", "type: string", "readiness_review:",
            "description: Independent readiness review receipt JSON",
            "required: false", "type: string", "readiness_recovery:",
            "description: Independent preservation receipt JSON",
            "required: false", "type: string",
        ])
        self.assertIn("TRACKTEMPLATE_HOSTED_WORKLOAD: ${{ inputs.workload }}",
                      workflow)
        self.assertIn("'workload': os.environ['PILOT_WORKLOAD']", workflow)
        self.assertIn("PILOT_WORKLOAD: ${{ inputs.workload }}", workflow)
        uploaded_paths = re.findall(
            r"^            (benchmark-output/[^\n]+)$", workflow, re.MULTILINE,
        )
        self.assertEqual(len(uploaded_paths), 14)
        self.assertFalse(any("*" in path or "FCStd" in path
                             for path in uploaded_paths))
        self.assertEqual(top_block("permissions"), ["contents: read"])
        self.assertEqual(len(re.findall(r"^\s*permissions:", workflow,
                                       re.MULTILINE)), 1)
        self.assertEqual(
            re.findall(r"^\s*cancel-in-progress:\s*(\S+)", workflow,
                       re.MULTILINE), ["false"],
        )
        uses = r"^\s*uses:\s*(\S+)"
        actions = re.findall(uses, workflow, re.MULTILINE)
        child_actions = []
        for local, expected_calls in (
            ("./.github/actions/readiness-primary-readback", 1),
            ("./.github/actions/readiness-final-readback", 1),
            ("./.github/actions/matrix-artifact-readback", 2),
        ):
            self.assertEqual(actions.count(local), expected_calls)
            actions = [action for action in actions if action != local]
            source = ROOT / local / "action.yml"
            pin = hashlib.sha256(source.read_bytes()).hexdigest()
            self.assertIn(
                f"'{pin}  {source.relative_to(ROOT)}' | sha256sum --check --status",
                workflow,
            )
            nested = re.findall(uses, source.read_text(), re.MULTILINE)
            self.assertEqual(len(nested), 1)
            child_actions.extend(nested)
        self.assertTrue(actions)
        for action in actions + child_actions:
            self.assertRegex(action, r"^[A-Za-z0-9_./-]+@[0-9a-f]{40}$")

    def test_matrix_artifacts_each_wait_before_one_exact_download(self):
        workflow = (ROOT / ".github/workflows/native-geometry-pilot.yml").read_text()
        job = workflow.split("\n  compatibility-matrix:\n", 1)[1]
        action_dir = ".github/actions/matrix-artifact-readback"

        def step(step_id):
            body = job.split(f"        id: {step_id}\n", 1)[1]
            return body.split("\n      - name:", 1)[0]

        for kind in ("primary", "final"):
            with self.subTest(kind=kind):
                download = step(f"{kind}_download")
                upload_id = f"steps.{kind}_upload.outputs.artifact-id"
                self.assertIn(f"uses: ./{action_dir}", download)
                self.assertIn("timeout-minutes: 1", download)
                self.assertIn(
                    f"steps.{kind}_upload.outcome == 'success'", download,
                )
                self.assertIn(
                    "steps.seed.outputs.readback-source == 'verified'", download,
                )
                self.assertEqual(download.split("        with:\n", 1)[1].splitlines(), [
                    "          artifact-id: ${{ " + upload_id + " }}",
                    f"          kind: {kind}",
                ])
                self.assertNotIn("continue-on-error", download)
                for suffix, value in (
                    ("UPLOAD", f"steps.{kind}_upload.outcome"),
                    ("DOWNLOAD", f"steps.{kind}_download.outcome"),
                    ("ID", upload_id),
                ):
                    self.assertIn(
                        f"L1_{kind.upper()}_{suffix}: " + "${{ " + value + " }}",
                        job,
                    )
        self.assertIn("runtime_compatibility_transport.py publish", job)
        self.assertIn("runtime_compatibility_transport.py complete", job)
        self.assertRegex(
            step("seed"), r"(?s)sha256sum --check --status.*"
            r"readback-source=verified.*runtime_compatibility_transport\.py seed",
        )

        action = (ROOT / action_dir / "action.yml").read_text()
        steps = action.split("  steps:\n", 1)[1].split("    - ")[1:]
        self.assertEqual(len(steps), 2)
        delay, download = steps
        self.assertIn("MATRIX_ARTIFACT_ID: ${{ inputs.artifact-id }}", delay)
        self.assertIn("MATRIX_ARTIFACT_KIND: ${{ inputs.kind }}", delay)
        delay_commands = delay.split("      run: |\n", 1)[1]
        for kind, artifact_id, status, wait in (
            ("primary", "101", 0, "2\n"),
            ("final", "102", 0, "2\n"),
            ("primary", "", 1, ""),
            ("primary", "101,102", 1, ""),
            ("final", "0", 1, ""),
            ("../final", "102", 1, ""),
        ):
            with self.subTest(kind=kind, artifact_id=artifact_id):
                stub = 'sleep() { printf "%s\\n" "$@"; }\n'
                result = subprocess.run(
                    ["/bin/bash", "--noprofile", "--norc", "-e", "-o",
                     "pipefail", "-c", stub + delay_commands],
                    env={"MATRIX_ARTIFACT_ID": artifact_id,
                         "MATRIX_ARTIFACT_KIND": kind},
                    capture_output=True, text=True, check=False, timeout=5,
                )
                self.assertEqual(result.returncode, status)
                self.assertEqual(result.stdout, wait)
        self.assertIn("uses: actions/download-artifact@"
                      "d3f86a106a0bac45b974a628896c90dbdf5c8093", download)
        self.assertEqual(download.split("      with:\n", 1)[1].splitlines(), [
            "        artifact-ids: ${{ inputs.artifact-id }}",
            "        merge-multiple: true",
            "        path: ${{ runner.temp }}/compatibility-matrix-"
            "${{ inputs.kind }}-readback",
        ])
        self.assertNotRegex(action, r"(?m)^\s*(if|continue-on-error):")


_SETUP_STUB = r"""import json
import os
from pathlib import Path
import sys

command = [Path(sys.argv[0]).name, *sys.argv[1:]]
with open(os.environ["SETUP_CALLS"], "a") as stream:
    stream.write(json.dumps(command) + "\n")
fixture = json.loads(Path(os.environ["SETUP_FIXTURE"]).read_text())
manager = "user@1001.service"
group = "/user.slice/user-1001.slice/" + manager
output = "benchmark-output/hosted-native-geometry"
if command == ["mkdir", "-p", output]:
    Path(output).mkdir(parents=True)
elif command == ["tee", output + "/setup.log"]:
    data = sys.stdin.read()
    Path(output, "setup.log").write_text(data)
    sys.stdout.write(data)
elif command == ["id", "-u"]:
    print("1001")
elif command == ["id", "-un"]:
    print("runner")
elif command[:2] == ["sudo", "apt-get"]:
    assert command[2:] in (
        ["update"],
        ["install", "--no-install-recommends", "-y", "flatpak",
         "dbus-user-session"],
    ), command
elif command[:2] == ["sudo", "flatpak"]:
    assert command[2] in ("remote-add", "install", "update"), command
    if command[2] == "update" and command[-1] == fixture.get("fail_update"):
        sys.exit(47)
elif command == ["sudo", "loginctl", "enable-linger", "runner"]:
    pass
elif command == ["sudo", "systemctl", "start", manager]:
    pass
elif command[:3] == ["sudo", "systemctl", "set-property"]:
    print("Cannot set property Delegate, or unknown property.",
          file=sys.stderr)
    sys.exit(1)
elif command[:3] == ["systemctl", "show", manager]:
    arguments = command[3:]
    properties = []
    while arguments:
        option = arguments.pop(0)
        if option == "-p":
            properties.append(arguments.pop(0))
        else:
            assert option == "--value", command
    if fixture.get("failed_property") in properties:
        print("Injected systemctl query failure", file=sys.stderr)
        sys.exit(1)
    for name in properties:
        value = fixture["properties"][name]
        print(value if "--value" in command else name + "=" + value)
elif command == ["cat", "/sys/fs/cgroup" + group + "/cgroup.controllers"]:
    if fixture["kernel_controllers"] is None:
        print("Injected cgroup read failure", file=sys.stderr)
        sys.exit(1)
    print(fixture["kernel_controllers"])
else:
    raise AssertionError("Unexpected command: " + repr(command))
"""


class HostedSetupTests(unittest.TestCase):
    """Run the workflow's setup shell with no access to host commands."""

    def setup_shell(self):
        path = ROOT / ".github/workflows/native-geometry-pilot.yml"
        workflow = path.read_text()
        setup = workflow.split("        id: setup\n", 1)[1]
        body = setup.split("        run: |\n", 1)[1]
        body = body.split("\n      - name:", 1)[0]
        lines = body.splitlines()
        self.assertTrue(all(not line or line.startswith("          ")
                            for line in lines))
        return "\n".join(line[10:] for line in lines) + "\n"

    def execute_setup(self, *, properties=None, kernel_controllers=None,
                      failed_property=None, unreadable_kernel=False,
                      workload="transition", fail_update=None):
        fixture = {
            "properties": {
                "ActiveState": "active",
                "ControlGroup": (
                    "/user.slice/user-1001.slice/user@1001.service"
                ),
                "Delegate": "yes",
                "DelegateControllers": "pids memory cpu",
            },
            "kernel_controllers": "cpuset cpu io memory pids",
            "failed_property": failed_property,
            "fail_update": fail_update,
        }
        fixture["properties"].update(properties or {})
        if kernel_controllers is not None:
            fixture["kernel_controllers"] = kernel_controllers
        if unreadable_kernel:
            fixture["kernel_controllers"] = None
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            binary = directory / "bin"
            binary.mkdir()
            stub = binary / "stub"
            stub.write_text(f"#!{sys.executable}\n" + _SETUP_STUB)
            stub.chmod(0o700)
            for command in ("sudo", "id", "systemctl", "cat", "mkdir", "tee"):
                (binary / command).symlink_to(stub)
            inputs = directory / "fixture.json"
            inputs.write_text(json.dumps(fixture))
            calls = directory / "calls.jsonl"
            environment_file = directory / "github-env"
            result = subprocess.run(
                ["/bin/bash", "--noprofile", "--norc", "-c",
                 self.setup_shell()],
                cwd=directory,
                env={
                    "PATH": str(binary),
                    "GITHUB_RUN_ATTEMPT": "1",
                    "TRACKTEMPLATE_HOSTED_WORKLOAD": workload,
                    "GITHUB_ENV": str(environment_file),
                    "SETUP_FIXTURE": str(inputs),
                    "SETUP_CALLS": str(calls),
                },
                text=True, capture_output=True, timeout=10, check=False,
            )
            observed = [
                json.loads(line) for line in calls.read_text().splitlines()
            ]
            exported = (environment_file.read_text()
                        if environment_file.exists() else "")
        return result, observed, exported

    def assert_refused_after_query(self, result, calls, exported):
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertTrue(any(command[:2] == ["systemctl", "show"]
                            for command in calls), calls)
        self.assertEqual(exported, "")

    def test_observation_setup_pins_timeout_and_failure_stop(self):
        workflow = (
            ROOT / ".github/workflows/native-geometry-pilot.yml"
        ).read_text()
        self.assertIn(
            "timeout-minutes: ${{ inputs.workload == 'runtime-observation' && 9 || 10 }}",
            workflow,
        )
        refs = (
            "app/org.freecad.FreeCAD/x86_64/stable",
            "runtime/org.kde.Platform/x86_64/6.11",
        )
        for workload, pins in (
            ("transition", (pilot.APP_COMMIT, pilot.RUNTIME_COMMIT)),
            (
                "runtime-observation",
                (
                    RuntimeObservationTests.app_pin,
                    RuntimeObservationTests.runtime_pin,
                ),
            ),
        ):
            result, calls, _exported = self.execute_setup(workload=workload)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(
                [c for c in calls if c[:3] == ["sudo", "flatpak", "update"]],
                [
                    [
                        "sudo",
                        "flatpak",
                        "update",
                        "--system",
                        "--noninteractive",
                        "-y",
                        "--no-related",
                        "--no-deps",
                        "--commit=" + pin,
                        ref,
                    ]
                    for pin, ref in zip(pins, refs)
                ],
            )
        for index, ref in enumerate(refs):
            result, calls, exported = self.execute_setup(
                workload="runtime-observation",
                fail_update=ref,
            )
            self.assertEqual(result.returncode, 47)
            updates = [c for c in calls if c[:3] == ["sudo", "flatpak", "update"]]
            self.assertEqual(len(updates), index + 1)
            self.assertEqual(exported, "")
            self.assertFalse(
                any(
                    "FreeCADCmd" in c or c[:2] == ["systemctl", "show"]
                    for c in calls
                )
            )

    def test_existing_delegation_admits_without_runtime_mutation(self):
        result, calls, exported = self.execute_setup()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(["sudo", "loginctl", "enable-linger", "runner"], calls)
        self.assertIn(
            ["sudo", "systemctl", "start", "user@1001.service"], calls,
        )
        self.assertIn(
            ["cat", "/sys/fs/cgroup/user.slice/user-1001.slice/"
             "user@1001.service/cgroup.controllers"], calls,
        )
        self.assertEqual(exported.splitlines(), [
            "XDG_RUNTIME_DIR=/run/user/1001",
            "DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1001/bus",
        ])
        self.assertFalse(any("set-property" in command or "restart" in command
                             for command in calls), calls)

    def test_inactive_wrong_or_undelegated_manager_is_refused(self):
        for name, value in (
            ("ActiveState", "inactive"), ("ActiveState", ""),
            ("ActiveState", "active\ninactive"),
            ("ControlGroup", "/user.slice/user-1002.slice/user@1002.service"),
            ("ControlGroup", ""), ("Delegate", "no"),
            ("Delegate", ""), ("Delegate", "yes\nno"),
        ):
            with self.subTest(name=name, value=value):
                self.assert_refused_after_query(*self.execute_setup(
                    properties={name: value},
                ))

    def test_missing_or_malformed_unit_controllers_are_refused(self):
        for controllers in (
            "", "memory pids", "cpu pids", "cpu memory", "cpux memory pids",
        ):
            with self.subTest(controllers=controllers):
                self.assert_refused_after_query(*self.execute_setup(
                    properties={"DelegateControllers": controllers},
                ))

    def test_missing_or_malformed_kernel_controllers_are_refused(self):
        for controllers in (
            "", "memory pids", "cpu pids", "cpu memory", "cpu memory pidsx",
        ):
            with self.subTest(controllers=controllers):
                self.assert_refused_after_query(*self.execute_setup(
                    kernel_controllers=controllers,
                ))

    def test_failed_metadata_or_kernel_queries_are_refused(self):
        for name in ("ActiveState", "ControlGroup", "Delegate",
                     "DelegateControllers"):
            with self.subTest(name=name):
                self.assert_refused_after_query(*self.execute_setup(
                    failed_property=name,
                ))
        self.assert_refused_after_query(*self.execute_setup(
            unreadable_kernel=True,
        ))


class HostObservationTests(unittest.TestCase):
    def test_rea_main_passes_only_the_selected_workload_to_guard(self):
        read_text = Path.read_text

        def host_read(path, *args, **kwargs):
            if path == Path("/proc/meminfo"):
                return meminfo()
            if path == Path("/proc/pressure/memory"):
                return live_sample()["memory.pressure"]
            return read_text(path, *args, **kwargs)

        for mode in ("readiness", "native"):
            with self.subTest(mode=mode):
                record = rea_report(mode)

                def guarded_run(argv, *, evidence_dir, limits, **_kwargs):
                    self.assertEqual(argv, pilot._native_command(
                        "rea-bc-" + mode,
                    ))
                    self.assertEqual(vars(limits), good_guard()["limits"])
                    evidence_dir.mkdir()
                    (evidence_dir / "stdout").write_text(
                        qualified_output().replace(GEOMETRY_SENTINEL, "")
                        + "TRACKTEMPLATE_REA_TRACKWORK=" + json.dumps(record)
                        + "\n",
                    )
                    (evidence_dir / "stderr").write_text(
                        f"Ran {record['tests']} tests in 0.5s\nOK\n",
                    )
                    (evidence_dir / "measurements.jsonl").write_text(
                        json.dumps(live_sample()) + "\n",
                    )
                    return good_guard()

                with tempfile.TemporaryDirectory() as temporary:
                    output = Path(temporary) / "evidence"
                    with (
                        patch.object(pilot, "OUTPUT", output),
                        patch.object(pilot, "_identity", return_value={
                            "source_commit": "1" * 40,
                        }) as identity,
                        patch.dict(pilot.os.environ, {
                            **hosted_environment(),
                            "TRACKTEMPLATE_HOSTED_WORKLOAD": "rea-bc-" + mode,
                        }),
                        patch.object(Path, "read_text", host_read),
                        patch.object(pilot.guard, "run_guarded_flatpak",
                                     side_effect=guarded_run) as guarded,
                        patch.object(pilot, "_clearance", return_value=True),
                        patch.object(pilot, "_deadline_clearance",
                                     return_value=True),
                        contextlib.redirect_stdout(io.StringIO()),
                    ):
                        self.assertEqual(pilot.main(), 0)
                    identity.assert_called_once_with("rea-bc-" + mode)
                    guarded.assert_called_once()
                    summary = json.loads((output / "summary.json").read_text())
                    self.assertEqual(summary["workload"], "rea-bc-" + mode)
                    self.assertEqual(summary["expected_native_tests"],
                                     record["tests"])

    def test_main_requires_fresh_deadline_clearance_for_every_exit(self):
        read_text = Path.read_text

        def host_read(path, *args, **kwargs):
            if path == Path("/proc/meminfo"):
                return meminfo()
            if path == Path("/proc/pressure/memory"):
                return live_sample()["memory.pressure"]
            return read_text(path, *args, **kwargs)

        for cancellation_exit in (0, 5):
            for cleared in (False, True):
                with self.subTest(exit=cancellation_exit, cleared=cleared):
                    result = good_guard()
                    result["deadline_cancellation_exit"] = cancellation_exit
                    result["watchdog"] = DeadlineClearanceTests.watchdog

                    def guarded_run(_argv, *, evidence_dir, **_kwargs):
                        evidence_dir.mkdir()
                        (evidence_dir / "stdout").write_text(
                            qualified_output(),
                        )
                        (evidence_dir / "stderr").write_text(native_report())
                        (evidence_dir / "measurements.jsonl").write_text(
                            json.dumps(live_sample()) + "\n",
                        )
                        return result

                    with tempfile.TemporaryDirectory() as temporary:
                        output = Path(temporary) / "evidence"
                        with (
                            patch.object(pilot, "OUTPUT", output),
                            patch.object(pilot, "_identity", return_value={
                                "source_commit": "1" * 40,
                            }),
                            patch.dict(pilot.os.environ, hosted_environment()),
                            patch.object(Path, "read_text", host_read),
                            patch.object(pilot.guard, "run_guarded_flatpak",
                                         side_effect=guarded_run),
                            patch.object(pilot, "_clearance",
                                         return_value=True),
                            patch.object(pilot, "_deadline_clearance",
                                         return_value=cleared) as clearance,
                            contextlib.redirect_stdout(io.StringIO()),
                        ):
                            exit_code = pilot.main()
                        clearance.assert_called_once_with(result)
                        self.assertEqual(exit_code, 0 if cleared else 1)
                        summary = json.loads(
                            (output / "summary.json").read_text(),
                        )
                        self.assertEqual(summary["status"],
                                         "PASS" if cleared else "FAIL")
                        if not cleared:
                            self.assertEqual(summary["classification"],
                                             "CLEANUP_FAILURE")

    def test_observation_write_failure_cannot_interrupt_guard_cleanup(self):
        read_text = Path.read_text
        path_open = Path.open
        cleanup = {"entered": False, "completed": False}

        def host_read(path, *args, **kwargs):
            if path == Path("/proc/meminfo"):
                return meminfo()
            if path == Path("/proc/pressure/memory"):
                return live_sample()["memory.pressure"]
            return read_text(path, *args, **kwargs)

        def evidence_open(path, *args, **kwargs):
            if path.name == "host.jsonl" and cleanup["entered"]:
                raise OSError("injected host telemetry write failure")
            return path_open(path, *args, **kwargs)

        def simulated_guard(_argv, *, evidence_dir, context, **_kwargs):
            evidence_dir.mkdir()
            (evidence_dir / "stdout").write_text(qualified_output())
            (evidence_dir / "stderr").write_text(native_report())
            (evidence_dir / "measurements.jsonl").write_text(
                json.dumps(live_sample()) + "\n",
            )
            cleanup["entered"] = True
            context.sleep(0)
            cleanup["completed"] = True
            return good_guard()

        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "evidence"
            with (
                patch.object(pilot, "OUTPUT", output),
                patch.object(
                    pilot, "_identity", return_value={
                        "source_commit": "1" * 40,
                    },
                ),
                patch.dict(pilot.os.environ, hosted_environment()),
                patch.object(Path, "read_text", host_read),
                patch.object(Path, "open", evidence_open),
                patch.object(
                    pilot.guard, "run_guarded_flatpak",
                    side_effect=simulated_guard,
                ) as guarded,
                patch.object(pilot, "_clearance", return_value=True),
                patch.object(pilot, "_deadline_clearance", return_value=True,
                             create=True),
                patch.object(pilot.time, "sleep"),
                contextlib.redirect_stdout(io.StringIO()),
            ):
                status = pilot.main()
            self.assertEqual(status, 1)
            guarded.assert_called_once()
            self.assertTrue(cleanup["completed"])
            summary = json.loads((output / "summary.json").read_text())
            self.assertEqual(summary["status"], "FAIL")
            self.assertEqual(summary["classification"], "EVIDENCE_INCOMPLETE")


class RuntimeObservationTests(unittest.TestCase):
    """Observe the real metadata producer with inert native-module doubles."""

    app_pin = (
        "b7e0947f142c4e263d2cf950a7decb5a96f7243b0bf5adc9fda60d8e8d1eb811"
    )
    runtime_pin = (
        "2c059c881e5059ea801dc963cc970b83d775de03b98e9f570b31790e1f92ab5d"
    )
    probe_path = "tools/runtime_compatibility_probe.py"

    def produced(self, *, qt_version="6.11.2", metadata=None):
        from types import SimpleNamespace
        from tracktemplate import bootstrap

        modules = {
            "FreeCAD": SimpleNamespace(
                Version=lambda: ["1", "1", "4"] + (
                    ["45039 (Git)", "https://github.com/FreeCAD/FreeCAD.git",
                     "2026/09/28 13:46:34", "(HEAD detached at 1.1.4)",
                     "4fd3bf320d9566a27e60069fc8387448aaa3a094"]
                    if metadata is None else metadata
                )
            ),
            "Part": SimpleNamespace(OCC_VERSION_STRING="7.8.1"),
            "PySide6": SimpleNamespace(__version__=qt_version),
            "PySide6.QtCore": SimpleNamespace(qVersion=lambda: qt_version),
            "pivy.coin": SimpleNamespace(
                SoDB=SimpleNamespace(
                    getVersion=lambda: "SIM Coin 4.0.10",
                )
            ),
        }
        spec = importlib.util.spec_from_file_location(
            "runtime_compatibility_probe",
            ROOT / self.probe_path,
        )
        module = importlib.util.module_from_spec(spec)
        output = io.StringIO()
        with (
            patch.dict(sys.modules, modules),
            patch.dict(
                pilot.os.environ, {"FLATPAK_ID": "org.freecad.FreeCAD"}
            ),
            patch.object(sys, "argv", [str(ROOT / self.probe_path)]),
            patch.object(
                bootstrap.platform,
                "python_implementation",
                return_value="CPython",
            ),
            patch.object(
                bootstrap.platform, "python_version", return_value="3.13.15"
            ),
            patch.object(bootstrap.platform, "system", return_value="Linux"),
            patch.object(bootstrap.platform, "machine", return_value="x86_64"),
            patch.object(sys, "version_info", (3, 13, 15)),
            contextlib.redirect_stdout(output),
        ):
            spec.loader.exec_module(module)
        return output.getvalue()

    def assess(
        self,
        *,
        stdout=None,
        result=None,
        samples=None,
        clearance=True,
        deadline_clearance=False,
    ):
        guard = good_guard() if result is None else result
        if result is None:
            guard["limits"]["timeout_seconds"] = 90
        return pilot.assess_result(
            guard,
            self.produced() if stdout is None else stdout,
            "",
            [live_sample()] if samples is None else samples,
            clearance,
            deadline_clearance=deadline_clearance,
            workload="runtime-observation",
        )

    def test_fixed_direct_probe_command_and_selected_limits(self):
        self.assertEqual(
            pilot._native_command("runtime-observation"),
            [
                "flatpak",
                "run",
                "--command=FreeCADCmd",
                "--env=OMP_NUM_THREADS=1",
                "--env=OPENBLAS_NUM_THREADS=1",
                "org.freecad.FreeCAD",
                str(ROOT / self.probe_path),
            ],
        )
        self.assertEqual(pilot.LIMITS.timeout_seconds, 900)
        self.assertEqual(self.assess()["status"], "PASS")
        self.assertEqual(self.assess(result=good_guard())["status"], "FAIL")

    def test_actual_probe_qualified_and_unqualified_are_observations_only(
        self,
    ):
        for qt, expected in (
            ("6.11.2", "qualified"),
            ("6.11.3", "unqualified"),
        ):
            with self.subTest(qt=qt):
                output = self.produced(qt_version=qt)
                record = json.loads(output.split("=", 1)[1])
                self.assertEqual(
                    record["compatibility_evaluation"]["status"], expected
                )
                result = self.assess(stdout=output)
                self.assertEqual(result["status"], "PASS", result)
                self.assertEqual(
                    result["classification"], "RUNTIME_OBSERVATION_COMPLETE"
                )
                self.assertEqual(result["runtime_observation"], record)
                self.assertIs(result["runtime_admission_granted"], False)
                self.assertFalse(
                    {
                        "completed_native_tests",
                        "expected_native_tests",
                        "native_test_seconds",
                        "skips",
                    }
                    & result.keys()
                )
                self.assertEqual(
                    result["resource_accounting"], "sampled-lower-bound"
                )

    def test_optional_version_metadata_is_preserved_as_opaque_strings(self):
        for metadata in (["", ""], ["Git build", "", "branch – local"],
                         ["line one\nline two"]):
            with self.subTest(metadata=metadata):
                result = self.assess(stdout=self.produced(metadata=metadata))
                self.assertEqual(result["status"], "PASS", result)
                self.assertEqual(
                    result["runtime_observation"]["freecad"]["version"][3:],
                    metadata,
                )
                self.assertIs(result["runtime_admission_granted"], False)

    def test_missing_duplicate_malformed_and_forged_probe_records_refused(
        self,
    ):
        output = self.produced()
        record = json.loads(output.split("=", 1)[1])
        variants = [
            "",
            output + output,
            "TRACKTEMPLATE_RUNTIME_PROBE={}\n",
            output.replace(
                '"schema_version":1', '"schema_version":1,"schema_version":1'
            ),
            "TRACKTEMPLATE_RUNTIME_PROBE={broken}\n",
            qualified_output() + native_report(),
        ]
        for path, value in (
            (("schema_version",), True),
            (("extra",), 1),
            (("freecad", "available"), False),
            (("freecad", "qt_version"), "unavailable"),
            (("freecad", "version_info"), [True, 1, 4]),
            (("freecad", "version"), ["1", "2", "4"]),
            (("python", "version"), "3.12.0"),
            (("platform", "packaging"), "native-or-unknown"),
            (("platform", "flatpak_id"), "foreign"),
            (("compatibility_evaluation", "status"), "unqualified"),
            (("compatibility_evaluation", "mismatches"), ["forged"]),
            (("freecad", "coin_version"), "x" * 17000),
        ):
            changed = copy.deepcopy(record)
            target = changed
            for key in path[:-1]:
                target = target[key]
            target[path[-1]] = value
            variants.append(
                "TRACKTEMPLATE_RUNTIME_PROBE=" + json.dumps(changed) + "\n"
            )
        for key in record:
            changed = dict(record)
            del changed[key]
            variants.append(
                "TRACKTEMPLATE_RUNTIME_PROBE=" + json.dumps(changed) + "\n"
            )
        for stdout in variants:
            with self.subTest(stdout=stdout[:100]):
                result = self.assess(stdout=stdout)
                self.assertEqual(result["status"], "FAIL", result)
                self.assertNotIn("completed_native_tests", result)

    def test_observation_preserves_exit_cleanup_limits_and_telemetry_refusals(
        self,
    ):
        for changes in (
            {"process_exit": 1},
            {"status": "refused"},
            {"cleanup_proved": False},
            {"deadline_cancellation_exit": 1},
            {"failure_reason": "deadline-exceeded"},
            {"failure_reason": "memory-limit"},
            {"kernel_limits": {}},
        ):
            guard = good_guard()
            guard["limits"]["timeout_seconds"] = 90
            guard.update(changes)
            with self.subTest(changes=changes):
                result = self.assess(result=guard)
                self.assertEqual(result["status"], "FAIL", result)
                self.assertNotIn("expected_native_tests", result)
        for samples in (
            [],
            [{}],
            [dict(live_sample(), **{"cpu.stat": None})],
            [dict(live_sample(), **{"memory.swap.current": "1"})],
        ):
            self.assertEqual(self.assess(samples=samples)["status"], "FAIL")
        self.assertEqual(self.assess(clearance=False)["status"], "FAIL")
        guard = good_guard()
        guard["limits"]["timeout_seconds"] = 90
        guard["deadline_cancellation_exit"] = 5
        self.assertEqual(self.assess(result=guard)["status"], "FAIL")
        self.assertEqual(
            self.assess(result=guard, deadline_clearance=True)["status"],
            "PASS",
        )

    def test_candidate_identity_checks_all_frozen_inputs_and_deployments(self):
        commit = "1" * 40
        calls = []
        deployment = {
            "app": self.app_pin,
            "runtime": pilot.RUNTIME,
            "runtime_commit": self.runtime_pin,
        }

        def command(*args):
            calls.append(args)
            if args[:2] == ("git", "rev-parse"):
                return commit
            if args[:2] == ("git", "status"):
                return ""
            if args == (
                "flatpak",
                "info",
                "--system",
                "--show-runtime",
                "org.freecad.FreeCAD",
            ):
                return deployment["runtime"]
            if args[:4] == ("flatpak", "info", "--system", "--show-commit"):
                return deployment[
                    "app"
                    if args[4] == "org.freecad.FreeCAD"
                    else "runtime_commit"
                ]
            return "inert version/environment"

        with (
            patch.object(pilot, "_command", side_effect=command),
            patch.object(pilot.os, "getuid", return_value=1000),
            patch.dict(pilot.os.environ, {"GITHUB_SHA": commit}),
        ):
            identity = pilot._identity("runtime-observation")
            self.assertEqual(identity["app_commit"], self.app_pin)
            self.assertEqual(identity["runtime_commit"], self.runtime_pin)
            self.assertEqual(identity["limits"]["timeout_seconds"], 90)
            self.assertNotIn(
                "tests/hosted_transition_geometry_suite.py",
                identity["files_sha256"],
            )
            for key, wrong in (
                ("app", pilot.APP_COMMIT),
                ("runtime", "foreign"),
                ("runtime_commit", pilot.RUNTIME_COMMIT),
            ):
                before = deployment[key]
                deployment[key] = wrong
                with self.subTest(key=key), self.assertRaises(ValueError):
                    pilot._identity("runtime-observation")
                deployment[key] = before
            read_bytes = Path.read_bytes
            for name in (
                self.probe_path,
                "tracktemplate/bootstrap.py",
                "reference/contracts/phase1-compatibility.json",
                "tools/freecad_validation_guard.py",
            ):
                calls.clear()

                def changed(path):
                    return read_bytes(path) + (
                        b"\n" if path == ROOT / name else b""
                    )

                with (
                    patch.object(Path, "read_bytes", changed),
                    self.assertRaises(ValueError),
                ):
                    pilot._identity("runtime-observation")
                self.assertFalse(any(call[0] == "flatpak" for call in calls))

    def test_main_uses_one_90_second_probe_and_never_claims_native_tests(self):
        output_text = self.produced(qt_version="6.11.3")
        original_read = Path.read_text

        def read(path, *args, **kwargs):
            if path == Path("/proc/meminfo"):
                return meminfo()
            if path == Path("/proc/pressure/memory"):
                return "observed pressure"
            return original_read(path, *args, **kwargs)

        def guarded(argv, *, evidence_dir, limits, **kwargs):
            self.assertEqual(
                argv, pilot._native_command("runtime-observation")
            )
            self.assertEqual(
                vars(limits), dict(good_guard()["limits"], timeout_seconds=90)
            )
            self.assertIs(kwargs["isolate_profile"], True)
            evidence_dir.mkdir()
            (evidence_dir / "stdout").write_text(output_text)
            (evidence_dir / "stderr").write_text("")
            (evidence_dir / "measurements.jsonl").write_text(
                json.dumps(live_sample()) + "\n"
            )
            result = good_guard()
            result["limits"]["timeout_seconds"] = 90
            return result

        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / "evidence"
            with (
                patch.object(pilot, "OUTPUT", destination),
                patch.object(
                    pilot,
                    "_identity",
                    return_value={"source_commit": "1" * 40},
                ),
                patch.dict(
                    pilot.os.environ,
                    {
                        **hosted_environment(),
                        "TRACKTEMPLATE_HOSTED_WORKLOAD": "runtime-observation",
                    },
                ),
                patch.object(Path, "read_text", read),
                patch.object(
                    pilot.guard, "run_guarded_flatpak", side_effect=guarded
                ) as run,
                patch.object(pilot, "_clearance", return_value=True),
                patch.object(pilot, "_deadline_clearance", return_value=True),
                contextlib.redirect_stdout(io.StringIO()),
            ):
                self.assertEqual(pilot.main(), 0)
                self.assertEqual(run.call_count, 1)
            summary = json.loads((destination / "summary.json").read_text())
            self.assertEqual(
                summary["classification"], "RUNTIME_OBSERVATION_COMPLETE"
            )
            self.assertNotIn("expected_native_tests", summary)
            self.assertNotIn("completed_native_tests", summary)


if __name__ == "__main__":
    result = unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__]),
    )
    if not result.wasSuccessful():
        raise SystemExit(1)
    print("Hosted native geometry offline validation passed")
