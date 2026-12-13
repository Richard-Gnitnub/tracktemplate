"""Observe one retained PR #50 edit without changing the product path."""

from contextlib import ExitStack
from time import perf_counter_ns, process_time_ns
from unittest.mock import patch

from tests.phase10_apply_screen_witness import (
    OBSERVER_API_ERRORS, ScreenWitness, WitnessUnavailable,
)


PROFILE_ID = "linux-x86_64-flatpak-freecad-1.1.4-dp6-apply-visible"
TARGET_ID = "SET-001/curve-track/2/transition/exit"


def _clock():
    return perf_counter_ns(), process_time_ns()


def _elapsed(start, finish):
    return {
        "wall_ns": finish[0] - start[0],
        "process_cpu_ns": finish[1] - start[1],
    }


class EditTrace:
    """Record only the original input, application and GUI boundaries."""

    def __init__(self, clock):
        self.clock = clock
        self.click = None
        self.clicks = 0
        self.last_swap = None
        self.swaps = 0
        self.inputs = []
        self.drains = []
        self.edits = []
        self.callback_cost = {"wall_ns": 0, "process_cpu_ns": 0}

    def apply_pressed(self):
        started = self.clock()
        self.clicks += 1
        if self.click is None:
            self.click = started
        self._record_callback_cost(started)

    def frame_swapped(self):
        started = self.clock()
        if self.click is not None:
            self.last_swap = started
            self.swaps += 1
        self._record_callback_cost(started)

    def _record_callback_cost(self, started):
        for name, value in _elapsed(started, self.clock()).items():
            self.callback_cost[name] += value

    def timed(self, action, spans, *args, **kwargs):
        start = self.clock()
        try:
            return action(*args, **kwargs)
        finally:
            spans.append((start, self.clock()))

    def ordered(self):
        counts = len(self.inputs), len(self.drains), len(self.edits)
        if counts != (1, 2, 1):
            return False
        input_events, = self.inputs
        before, after = self.drains
        apply, = self.edits
        return (
            input_events[0][0] <= before[0][0] <= before[1][0]
            <= input_events[1][0] <= apply[0][0]
            <= apply[1][0] <= after[0][0] <= after[1][0]
        )

    def click_ordered(self):
        return (
            self.clicks == 1
            and self.inputs[0][1][0] <= self.click[0] <= self.edits[0][0][0]
        )

    def breakdown(self, historical_edit):
        if not self.ordered():
            return None
        input_events, = self.inputs
        before, after = self.drains
        apply, = self.edits
        timings = {
            "input_events": _elapsed(*input_events),
            "application_edit": _elapsed(*apply),
            "post_apply_event_drain": _elapsed(*after),
        }
        legacy = {
            "wall_ns": round(historical_edit["wall_ms"] * 1_000_000),
            "process_cpu_ns": round(
                historical_edit["process_cpu_ms"] * 1_000_000,
            ),
        }
        remainder = {
            name: value - sum(span[name] for span in timings.values())
            for name, value in legacy.items()
        }
        if min(remainder.values()) < 0:
            return None
        return {
            **timings, "input_event_drain_within_input": _elapsed(*before),
            "unattributed_edit": remainder, "retained_edit": legacy,
        }


def measure_pipeline(
    pipeline, output, qualification, verify_sample, *,
    make_witness=ScreenWitness, clock=_clock,
):
    """Return the original checked sample and a diagnostic sidecar.

    The authorised hosted controller must already have checked the exact
    source, Flatpak deployments, containment, clean GUI and runtime scope.
    This overlay supplies no controller, authority token or launch command.
    """
    evaluation = qualification["compatibility_evaluation"]
    if (evaluation["status"], evaluation["matched_profile_id"]) != (
        "qualified", PROFILE_ID,
    ):
        raise ValueError("The diagnostic requires its exact scoped profile")
    if (
        pipeline.TARGET_TRANSITION_ID, pipeline.WARM_REPETITIONS,
        pipeline.EXACT_CHORD_ERROR_MM, pipeline.EXACT_MAXIMUM_SEGMENTS,
    ) != (TARGET_ID, 3, 0.05, 64):
        raise ValueError("The PR #50 workload differs")
    editing = pipeline.editing
    replace_text = editing._replace_line_edit_text
    prepare = pipeline._prepare_edit
    measure = pipeline._measured_edit
    process_gui = editing._process_gui
    product_edit = editing.editor.edit_transition_length_mm
    trace = EditTrace(clock)
    sidecar = {
        "scope": "D-P10-008", "status": "INCOMPLETE",
        "reason": "edit-not-observed",
    }
    witness = None
    prepare_calls = 0
    edit_calls = 0

    def prepare_edit(document, store, records, view, **kwargs):
        nonlocal witness, prepare_calls
        prepare_calls += 1
        target, dialog, pointer = prepare(document, store, records, view, **kwargs)
        started = clock()
        try:
            candidate = make_witness(editing, document, view, records, target)
            sidecar["before"] = candidate.before
            witness = candidate
        except WitnessUnavailable as error:
            sidecar["reason"] = error.code
        except OBSERVER_API_ERRORS:
            sidecar["reason"] = "initial-screen-observation-unavailable"
        finally:
            sidecar["witness_setup"] = _elapsed(started, clock())
        return target, dialog, pointer

    def measured_edit(dialog, record):
        nonlocal edit_calls
        edit_calls += 1
        listening = False
        with ExitStack() as observers:
            started = clock()
            if witness is not None:
                try:
                    observers.enter_context(witness.listen(
                        dialog.apply_button, trace.apply_pressed,
                        trace.frame_swapped,
                    ))
                    listening = True
                except WitnessUnavailable as error:
                    sidecar["reason"] = error.code
                except OBSERVER_API_ERRORS:
                    sidecar["reason"] = "observer-attachment-unavailable"
            observers.enter_context(patch.object(
                editing, "_replace_line_edit_text",
                lambda *args, **kwargs: trace.timed(
                    replace_text, trace.inputs, *args, **kwargs,
                ),
            ))
            observers.enter_context(patch.object(
                editing, "_process_gui",
                lambda: trace.timed(process_gui, trace.drains),
            ))
            observers.enter_context(patch.object(
                editing.editor, "edit_transition_length_mm",
                lambda *args, **kwargs: trace.timed(
                    product_edit, trace.edits, *args, **kwargs,
                ),
            ))
            sidecar["observer_setup"] = _elapsed(started, clock())
            state, historical_edit = measure(dialog, record)
            teardown_started = clock()
        sidecar["observer_teardown"] = _elapsed(teardown_started, clock())

        sidecar["event_counts"] = {
            "apply_presses": trace.clicks, "input_actions": len(trace.inputs),
            "application_edits": len(trace.edits),
            "gui_drains": len(trace.drains), "target_swaps_after_press": trace.swaps,
        }
        sidecar["trace_callback_time"] = trace.callback_cost
        spans = trace.breakdown(historical_edit)
        if spans is not None:
            sidecar["edit_breakdown"] = spans
        if not listening:
            return state, historical_edit
        if spans is None or not trace.click_ordered():
            sidecar["reason"] = "edit-event-order-unproved"
            return state, historical_edit
        if trace.last_swap is None:
            sidecar["reason"] = "target-frame-unobserved"
            return state, historical_edit

        started = clock()
        try:
            sidecar["after"] = witness.after(state)
        except WitnessUnavailable as error:
            sidecar["reason"] = error.code
        except OBSERVER_API_ERRORS:
            sidecar["reason"] = "revised-screen-observation-unavailable"
        else:
            captured = clock()
            sidecar.update(
                status="OBSERVED", reason=None,
                apply_to_verified_screen_upper_bound=_elapsed(
                    trace.click, captured,
                ),
                apply_to_last_swap=_elapsed(trace.click, trace.last_swap),
            )
        finally:
            sidecar["screen_observation"] = _elapsed(started, clock())
        return state, historical_edit

    with (
        patch.object(pipeline, "_prepare_edit", prepare_edit),
        patch.object(pipeline, "_measured_edit", measured_edit),
    ):
        sample = pipeline.validate(output, qualification=qualification)

    verify_sample(sample, expected_host=(PROFILE_ID, "1.1.4"))
    if (prepare_calls, edit_calls) != (1, 1):
        raise RuntimeError("The retained pipeline did not perform exactly one edit")
    return sample, sidecar
