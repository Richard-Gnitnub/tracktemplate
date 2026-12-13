"""Prove the diagnostic overlay's control flow using standalone doubles."""

from contextlib import contextmanager
from hashlib import sha256
from itertools import count
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tests import hosted_transition_performance_gui_sample as worker  # noqa: E402
from tests import phase10_apply_visible_probe as overlay  # noqa: E402
from tests.phase10_apply_visible_probe import (  # noqa: E402
    PROFILE_ID,
    TARGET_ID,
    WitnessUnavailable,
    measure_pipeline,
)


class Pipeline:
    TARGET_TRANSITION_ID = TARGET_ID
    WARM_REPETITIONS = 3
    EXACT_CHORD_ERROR_MM = 0.05
    EXACT_MAXIMUM_SEGMENTS = 64

    def __init__(self, *, swap=True, fail=False, extra_drain=False):
        self.event = []
        self.swap = swap
        self.fail = fail
        self.extra_drain = extra_drain
        self.apply_pressed = self.frame_swapped = None
        self.dialog = SimpleNamespace(apply_button=object())
        self.editing = SimpleNamespace(
            _replace_line_edit_text=self.type_input,
            _process_gui=self.drain,
            editor=SimpleNamespace(edit_transition_length_mm=self.product_edit),
        )
        self.sample = {"retained_pr50_sample": True}

    def type_input(self, _value):
        self.event.append("type")
        self.editing._process_gui()

    def drain(self):
        self.event.append("drain")

    def product_edit(self):
        self.event.append("edit")
        if self.fail:
            raise RuntimeError("fixture failure")
        return "expected state"

    def _prepare_edit(self, _doc, _store, _records, _view, **kwargs):
        assert kwargs == {"hosted_pointer": True}
        self.event.append("prepare")
        return object(), self.dialog, None

    def _measured_edit(self, _dialog, _target):
        if self.swap and self.frame_swapped:
            self.frame_swapped()  # A stale swap must not count.
        self.editing._replace_line_edit_text("360.000")
        self.event.append("click")
        if self.apply_pressed:
            self.apply_pressed()
        state = self.editing.editor.edit_transition_length_mm()
        self.editing._process_gui()
        if self.extra_drain:
            self.editing._process_gui()
        if self.swap and self.frame_swapped:
            self.frame_swapped()
        return state, {"wall_ms": 1.0, "process_cpu_ms": 0.5}

    def validate(self, _output, *, qualification):
        assert qualification["compatibility_evaluation"]["status"] == "qualified"
        target, dialog, _ = self._prepare_edit(
            None, None, [], None, hosted_pointer=True,
        )
        self.event.append("cold")
        self._measured_edit(dialog, target)
        self.event.extend(("validate", "export", "warmup", "reuse") + ("reuse",) * 2)
        self.event.append("cleanup")
        return self.sample


class Witness:
    before = {"pre_click": True}

    def __init__(
        self, pipeline, *, missing=False, attach_failure=None,
        initial_api_failure=False, revised_api_failure=False,
    ):
        if initial_api_failure:
            raise RuntimeError("closed viewport wrapper")
        self.pipeline = pipeline
        self.missing = missing
        self.attach_failure = attach_failure
        self.revised_api_failure = revised_api_failure

    @contextmanager
    def listen(self, button, on_apply, on_swap):
        assert button is self.pipeline.dialog.apply_button
        if self.attach_failure is not None:
            raise self.attach_failure
        self.pipeline.apply_pressed, self.pipeline.frame_swapped = on_apply, on_swap
        try:
            yield
        finally:
            self.pipeline.apply_pressed = self.pipeline.frame_swapped = None

    def after(self, state):
        assert state == "expected state"
        if self.revised_api_failure:
            raise RuntimeError("screen capture wrapper expired")
        if self.missing:
            raise WitnessUnavailable("revised-pixels-unproved")
        return {"revised_pixels": True}


class ProbeTests(unittest.TestCase):
    def setUp(self):
        self.qualification = {"compatibility_evaluation": {
            "status": "qualified", "matched_profile_id": PROFILE_ID,
        }}

    def run_case(self, pipeline, **options):
        def verify_sample(sample, *, expected_host):
            self.assertIs(sample, pipeline.sample)
            self.assertEqual(expected_host, (PROFILE_ID, "1.1.4"))
            self.assertEqual(pipeline.event[-1], "cleanup")

        clock = count(1000, 100)

        def read_clock():
            now = next(clock)
            return now, now // 2

        return measure_pipeline(
            pipeline, None, self.qualification, verify_sample,
            make_witness=lambda *_args: Witness(pipeline, **options),
            clock=read_clock,
        )

    def test_observed_preserves_entry_and_complete_original_sequence(self):
        pipeline = Pipeline()
        original = pipeline.editing._process_gui
        sample, receipt = self.run_case(pipeline)
        self.assertIs(sample, pipeline.sample)
        self.assertIs(pipeline.editing._process_gui, original)
        self.assertEqual(pipeline.event, [
            "prepare", "cold", "type", "drain", "click", "edit", "drain",
            "validate", "export", "warmup", "reuse", "reuse", "reuse", "cleanup",
        ])
        self.assertEqual(receipt["status"], "OBSERVED")
        self.assertEqual(receipt["event_counts"]["gui_drains"], 2)
        self.assertEqual(receipt["event_counts"]["target_swaps_after_press"], 1)
        bound = receipt["apply_to_verified_screen_upper_bound"]["wall_ns"]
        self.assertGreater(bound, receipt["apply_to_last_swap"]["wall_ns"])
        self.assertIsNone(pipeline.apply_pressed)
        breakdown = receipt["edit_breakdown"]
        self.assertEqual(sum(breakdown[name]["wall_ns"] for name in (
            "input_events", "application_edit", "post_apply_event_drain",
            "unattributed_edit",
        )), breakdown["retained_edit"]["wall_ns"])

    def test_matching_frame_is_mandatory(self):
        _, receipt = self.run_case(Pipeline(swap=False))
        self.assertEqual(receipt["status"], "INCOMPLETE")
        self.assertEqual(receipt["reason"], "target-frame-unobserved")

    def test_new_frame_without_correct_screen_pixels_is_incomplete(self):
        _, receipt = self.run_case(Pipeline(), missing=True)
        self.assertEqual(receipt["status"], "INCOMPLETE")
        self.assertEqual(receipt["reason"], "revised-pixels-unproved")
        self.assertNotIn("apply_to_verified_screen_upper_bound", receipt)

    def test_listener_failure_preserves_legacy_journey(self):
        pipeline = Pipeline()
        _, receipt = self.run_case(
            pipeline, attach_failure=WitnessUnavailable("observer-unavailable"),
        )
        self.assertEqual(receipt["status"], "INCOMPLETE")
        self.assertEqual(receipt["reason"], "observer-unavailable")
        self.assertEqual(pipeline.event[-1], "cleanup")

    def test_listener_api_failure_preserves_retained_journey(self):
        pipeline = Pipeline()
        _, receipt = self.run_case(
            pipeline, attach_failure=AttributeError("missing native wrapper"),
        )
        self.assertEqual(receipt["status"], "INCOMPLETE")
        self.assertEqual(receipt["reason"], "observer-attachment-unavailable")
        self.assertEqual(pipeline.event[-1], "cleanup")

    def test_initial_screen_api_failure_preserves_dialog_and_cleanup(self):
        pipeline = Pipeline()
        _, receipt = self.run_case(pipeline, initial_api_failure=True)
        self.assertEqual(receipt["status"], "INCOMPLETE")
        self.assertEqual(receipt["reason"], "initial-screen-observation-unavailable")
        self.assertIn("edit_breakdown", receipt)
        self.assertNotIn("apply_to_verified_screen_upper_bound", receipt)
        self.assertEqual(pipeline.event[-5:], ["warmup", "reuse", "reuse", "reuse", "cleanup"])

    def test_revised_screen_api_failure_preserves_validate_and_export(self):
        pipeline = Pipeline()
        _, receipt = self.run_case(pipeline, revised_api_failure=True)
        self.assertEqual(receipt["status"], "INCOMPLETE")
        self.assertEqual(receipt["reason"], "revised-screen-observation-unavailable")
        self.assertNotIn("apply_to_verified_screen_upper_bound", receipt)
        self.assertEqual(pipeline.event[-7:], [
            "validate", "export", "warmup", "reuse", "reuse", "reuse", "cleanup",
        ])

    def test_extra_event_drain_does_not_pass(self):
        _, receipt = self.run_case(Pipeline(extra_drain=True))
        self.assertEqual(receipt["status"], "INCOMPLETE")
        self.assertEqual(receipt["reason"], "edit-event-order-unproved")

    def test_original_failure_unhooks_every_observer(self):
        pipeline = Pipeline(fail=True)
        original = pipeline.editing.editor.edit_transition_length_mm
        with self.assertRaisesRegex(RuntimeError, "fixture failure"):
            self.run_case(pipeline)
        self.assertIs(pipeline.editing.editor.edit_transition_length_mm, original)
        self.assertIsNone(pipeline.apply_pressed)
        self.assertIsNone(pipeline.frame_swapped)

    def test_older_performance_profile_is_rejected_before_edit(self):
        pipeline = Pipeline()
        self.qualification["compatibility_evaluation"]["matched_profile_id"] = (
            "linux-x86_64-flatpak-freecad-1.1.3"
        )
        with self.assertRaisesRegex(ValueError, "exact scoped profile"):
            self.run_case(pipeline)
        self.assertEqual(pipeline.event, [])

    def test_changed_workload_is_rejected_before_edit(self):
        pipeline = Pipeline()
        pipeline.WARM_REPETITIONS = 1
        with self.assertRaisesRegex(ValueError, "PR #50 workload"):
            self.run_case(pipeline)
        self.assertEqual(pipeline.event, [])


class NativeWorkerTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory(prefix="tt-apply-sample-")
        self.addCleanup(temporary.cleanup)
        self.sample = Path(temporary.name)
        self.config = self.sample / "config.json"
        (self.sample / "output").mkdir(mode=0o700)
        self.envelope = {
            "schema_version": 1, "scope_id": worker.DIAGNOSTIC_SCOPE,
            "stage": worker.DIAGNOSTIC_STAGE, "source_commit": "a" * 40,
            "run_id": "23", "sample": 1,
        }
        self.environment = {
            "GITHUB_ACTIONS": "true", "GITHUB_RUN_ID": "23", "GITHUB_SHA": "a" * 40,
            "GITHUB_RUN_ATTEMPT": "1", "QT_QPA_PLATFORM": "xcb",
            "LIBGL_ALWAYS_SOFTWARE": "1", "GALLIUM_DRIVER": "llvmpipe",
        }

    def configuration(self, **changes):
        data = json.dumps(dict(self.envelope, **changes)).encode()
        self.config.write_bytes(data)
        return sha256(data).hexdigest()

    def test_exact_worker_scope_and_first_attempt(self):
        digest = self.configuration()
        with patch.dict(os.environ, self.environment, clear=True):
            self.assertEqual(worker._inputs(self.config, digest), (
                self.sample / "output", self.sample / "sample.json", worker.DIAGNOSTIC_STAGE,
            ))
            with self.assertRaisesRegex(RuntimeError, "hash differs"):
                worker._inputs(self.config, "0" * 64)
            for changes in (
                {"scope_id": worker.SCOPE_ID},
                {"stage": "measure"},
                {"sample": 2},
                {"source_commit": "b" * 40},
            ):
                with self.subTest(changes=changes), self.assertRaises(RuntimeError):
                    worker._inputs(self.config, self.configuration(**changes))
            with patch.dict(os.environ, GITHUB_RUN_ATTEMPT="2"):
                with self.assertRaisesRegex(RuntimeError, "environment differs"):
                    worker._inputs(self.config, self.configuration())

    def test_worker_attaches_private_sidecar_using_diagnostic_qualification(self):
        self.assertEqual(PROFILE_ID, worker.DIAGNOSTIC_HOST_PROFILE_ID)
        app = SimpleNamespace(GuiUp=True, ActiveDocument=None, listDocuments=dict)
        module_name = "tests.freecad_gui_profile_phase6_transition_pipeline"
        pipeline = SimpleNamespace(
            __file__=worker.ROOT / "tests/freecad_gui_profile_phase6_transition_pipeline.py",
        )
        qualification = {"runtime": {"scope": "test"}}
        receipt = {"status": "INCOMPLETE", "reason": "target-frame-unobserved"}
        with (
            patch.dict(os.environ, self.environment, clear=True),
            patch.dict(sys.modules, {module_name: pipeline}),
            patch.object(worker, "_qualification", return_value=qualification) as qualify,
            patch.object(overlay, "measure_pipeline", return_value=({}, receipt)) as measure,
        ):
            worker._run(self.config, self.configuration(), app, macro_started=0)
        self.assertEqual(qualify.call_args.kwargs, {"profile_id": PROFILE_ID})
        self.assertEqual(measure.call_args.args[:3], (pipeline, self.sample / "output", qualification))
        destination = self.sample / "sample.json"
        self.assertEqual(json.loads(destination.read_text())["apply_diagnostic"], receipt)
        self.assertEqual(destination.stat().st_mode & 0o777, 0o600)


if __name__ == "__main__":
    unittest.main()
