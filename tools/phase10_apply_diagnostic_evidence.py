"""Project one Apply observation into the approved metadata-only receipt."""

SCOPE = "D-P10-008"
EXIT_ID = "SET-001/curve-track/2/transition/exit"
EXIT_LENGTH_MM = 360.0
EXIT_OBSERVATION_TOLERANCE_MM = 0.01
OLD_SIGNATURE = "sha256:33a6440534108f193780fab7ea21e93411ebb18172306a4f1b5ec278c6ac7ced"
REVISED_SIGNATURE = "sha256:39f375f499e3c280a500cb184ec41d0cbaf67f1a8cefaa4307a4e0a88ffc7eb3"
INCOMPLETE = frozenset({
    "active-viewport-changed", "apply-click-unconfirmed", "apply-observer-failed",
    "apply-observer-unavailable", "duplicate-after-screen-read",
    "duplicate-screen-listener", "edit-event-order-unproved", "edit-not-observed",
    "exit-preview-unconfirmed", "exit-state-unconfirmed", "initial-exit-pixels-unconfirmed",
    "initial-screen-observation-unavailable", "no-active-viewport",
    "no-separated-screen-witness", "no-unique-visible-viewport", "no-visible-viewport",
    "observer-attachment-unavailable", "observer-cleanup-failed",
    "revised-exit-pixels-unconfirmed", "revised-screen-observation-unavailable",
    "revised-state-unconfirmed", "revised-swap-unconfirmed", "screen-read-unavailable",
    "screen-witness-occluded", "swap-observer-failed", "swap-observer-unavailable",
    "target-frame-unobserved", "unchanged-preview-signature", "unsupported-screen-origin",
    "unsupported-screen-platform", "unsupported-screen-scale", "viewport-outside-screen",
    "viewport-pose-changed", "viewport-size-mismatch", "wrong-entry-fixture",
    "wrong-exit-fixture", "wrong-preview-segment-count",
})
TIMING_FIELDS = {
    "witness_setup", "observer_setup", "observer_teardown", "trace_callback_time",
}
OBSERVATION_FIELDS = {
    "after", "apply_to_verified_screen_upper_bound", "apply_to_last_swap",
}
BREAKDOWN_PARTS = {
    "input_events", "application_edit", "post_apply_event_drain", "unattributed_edit",
}
EXPECTED_EDIT_EVENTS = {
    "apply_presses": 1, "input_actions": 1, "application_edits": 1, "gui_drains": 2,
}
TIMING_UNITS = {"wall_ns", "process_cpu_ns"}
MAX_DURATION_NS = 300 * 1_000_000_000
MAX_CAPTURE_PIXELS = 16_384
SCREEN_WIDTH, SCREEN_HEIGHT = 1280, 960


def exit_length_matches(length_mm):
    """Check the nominal Exit length for the diagnostic observation."""
    return type(length_mm) in (int, float) and (
        EXIT_LENGTH_MM - EXIT_OBSERVATION_TOLERANCE_MM
        <= length_mm
        <= EXIT_LENGTH_MM + EXIT_OBSERVATION_TOLERANCE_MM
    )


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _bounded_int(value, maximum, minimum=0):
    return type(value) is int and minimum <= value <= maximum


def _keys(record, expected):
    _require(type(record) is dict and record.keys() == expected,
             "Apply diagnostic fields differ")


def _duration(record):
    _keys(record, TIMING_UNITS)
    _require(all(_bounded_int(record[key], MAX_DURATION_NS) for key in TIMING_UNITS),
             "Apply diagnostic duration differs")
    return dict(record)


def _coordinates(values, limits):
    _require(
        type(values) is list and len(values) == len(limits)
        and all(_bounded_int(value, limit) for value, limit in zip(values, limits)),
        "Apply screen coordinates differ",
    )
    return list(values)


def _before(record):
    _keys(record, {
        "old_red_pixels", "revised_red_pixels", "old_signature",
        "expected_revised_signature", "old_center", "revised_center", "crop",
    })
    _require(record["old_signature"] == OLD_SIGNATURE
             and record["expected_revised_signature"] == REVISED_SIGNATURE
             and _bounded_int(record["old_red_pixels"], 9, 3)
             and _bounded_int(record["revised_red_pixels"], 0),
             "Initial Exit witness differs")
    screen = SCREEN_WIDTH, SCREEN_HEIGHT
    old_center = _coordinates(record["old_center"], screen)
    revised_center = _coordinates(record["revised_center"], screen)
    crop = _coordinates(record["crop"], (*screen, *screen))
    left, top, width, height = crop
    _require(
        9 <= width * height <= MAX_CAPTURE_PIXELS
        and left + width <= SCREEN_WIDTH and top + height <= SCREEN_HEIGHT
        and all(left < x < left + width - 1 and top < y < top + height - 1
                for x, y in (old_center, revised_center))
        and max(abs(left - right) for left, right in zip(old_center, revised_center)) >= 3,
        "Apply screen crop differs",
    )
    return {**record, "old_center": old_center, "revised_center": revised_center, "crop": crop}


def _after(record, swaps):
    _keys(record, {
        "old_red_pixels", "revised_red_pixels", "revised_signature",
        "revised_swaps", "transition_id", "transition_length_mm",
    })
    _require(
        record["revised_signature"] == REVISED_SIGNATURE
        and record["transition_id"] == EXIT_ID
        and exit_length_matches(record["transition_length_mm"])
        and _bounded_int(record["old_red_pixels"], 0)
        and _bounded_int(record["revised_red_pixels"], 9, 3)
        and _bounded_int(record["revised_swaps"], swaps, 1),
        "Revised Exit witness differs",
    )
    return dict(record)


def project(diagnostic):
    """Accept only known scalar observations and consistent proof of the revised Exit."""
    required = TIMING_FIELDS | {"scope", "status", "reason", "event_counts"}
    allowed = required | OBSERVATION_FIELDS | {"before", "edit_breakdown", "screen_observation"}
    _require(type(diagnostic) is dict and required <= diagnostic.keys() <= allowed,
             "Apply diagnostic fields differ")
    status, reason = diagnostic["status"], diagnostic["reason"]
    observed = status == "OBSERVED"
    _require(diagnostic["scope"] == SCOPE and (
        (observed and reason is None)
        or (status == "INCOMPLETE" and type(reason) is str and reason in INCOMPLETE)
    ), "Apply diagnostic status differs")

    timing_fields = TIMING_FIELDS | (diagnostic.keys() & {"screen_observation"})
    projected = {key: _duration(diagnostic[key]) for key in timing_fields}
    events = diagnostic["event_counts"]
    _keys(events, EXPECTED_EDIT_EVENTS.keys() | {"target_swaps_after_press"})
    _require(all(_bounded_int(value, 1_000_000) for value in events.values()),
             "Apply diagnostic event counts differ")
    projected.update(scope=SCOPE, status=status, reason=reason, event_counts=dict(events))
    if "before" in diagnostic:
        projected["before"] = _before(diagnostic["before"])
    if "edit_breakdown" in diagnostic:
        breakdown = diagnostic["edit_breakdown"]
        _keys(breakdown, BREAKDOWN_PARTS | {"input_event_drain_within_input", "retained_edit"})
        breakdown = {key: _duration(value) for key, value in breakdown.items()}
        _require(all(
            sum(breakdown[key][unit] for key in BREAKDOWN_PARTS)
            == breakdown["retained_edit"][unit]
            and breakdown["input_event_drain_within_input"][unit]
            <= breakdown["input_events"][unit]
            for unit in TIMING_UNITS
        ), "Apply diagnostic timing reconciliation differs")
        projected["edit_breakdown"] = breakdown
    if not observed:
        _require(not OBSERVATION_FIELDS.intersection(diagnostic),
                 "Incomplete Apply diagnostic contains an observed result")
        return projected

    observed_fields = OBSERVATION_FIELDS | {"before", "edit_breakdown", "screen_observation"}
    _require(observed_fields <= diagnostic.keys()
             and all(events[key] == count for key, count in EXPECTED_EDIT_EVENTS.items()),
             "Observed Apply event sequence differs")
    bound = _duration(diagnostic["apply_to_verified_screen_upper_bound"])
    swap = _duration(diagnostic["apply_to_last_swap"])
    _require(all(0 < swap[unit] <= bound[unit] for unit in TIMING_UNITS),
             "Observed Apply screen time differs")
    projected.update(
        after=_after(diagnostic["after"], events["target_swaps_after_press"]),
        apply_to_verified_screen_upper_bound=bound,
        apply_to_last_swap=swap,
    )
    return projected
