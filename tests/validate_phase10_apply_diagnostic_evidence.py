"""Verify the public Apply receipt without FreeCAD or Qt."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools import phase10_apply_diagnostic_evidence as evidence  # noqa: E402


def duration(wall_ns, process_cpu_ns):
    return {"wall_ns": wall_ns, "process_cpu_ns": process_cpu_ns}


def initial_receipt():
    return {
        "scope": "D-P10-008",
        "status": "INCOMPLETE",
        "reason": "screen-witness-occluded",
        "witness_setup": duration(30, 23),
        "observer_setup": duration(12, 12),
        "observer_teardown": duration(3, 3),
        "trace_callback_time": duration(0, 0),
        "event_counts": {
            "apply_presses": 0, "input_actions": 1, "application_edits": 1,
            "gui_drains": 2, "target_swaps_after_press": 0,
        },
    }


def observed_receipt():
    value = initial_receipt()
    value.update(
        status="OBSERVED", reason=None,
        before={
            "old_red_pixels": 8, "revised_red_pixels": 0,
            "old_signature": evidence.OLD_SIGNATURE,
            "expected_revised_signature": evidence.REVISED_SIGNATURE,
            "old_center": [1024, 100], "revised_center": [1024, 120],
            "crop": [1023, 99, 3, 23],
        },
        after={
            "old_red_pixels": 0, "revised_red_pixels": 7,
            "revised_signature": evidence.REVISED_SIGNATURE,
            "revised_swaps": 1,
            "transition_id": "SET-001/curve-track/2/transition/exit",
            "transition_length_mm": 359.9999999962357,
        },
        edit_breakdown={
            "input_events": duration(40, 32), "input_event_drain_within_input": duration(15, 10),
            "application_edit": duration(60, 55), "post_apply_event_drain": duration(19, 16),
            "unattributed_edit": duration(1, 1), "retained_edit": duration(120, 104),
        },
        screen_observation=duration(31, 28),
        apply_to_last_swap=duration(71, 60),
        apply_to_verified_screen_upper_bound=duration(104, 90),
    )
    value["event_counts"].update(apply_presses=1, target_swaps_after_press=2)
    return value


class EvidenceTests(unittest.TestCase):
    def test_receipt_is_a_copy_of_the_observed_proof(self):
        raw = observed_receipt()
        projected = evidence.project(raw)
        self.assertEqual(projected, raw)
        projected["before"]["crop"][0] = 0
        self.assertEqual(raw["before"]["crop"][0], 1023)

    def test_incomplete_preflight_preserves_known_reason_and_context(self):
        raw = initial_receipt()
        self.assertEqual(evidence.project(raw), raw)

    def test_exit_length_uses_retained_tolerance_on_both_sides(self):
        for length in (359.999999995, 360.000000005):
            with self.subTest(length=length):
                raw = observed_receipt()
                raw["after"]["transition_length_mm"] = length
                self.assertEqual(evidence.project(raw), raw)

    def test_incomplete_after_apply_keeps_checked_timing_without_claiming_visibility(self):
        raw = observed_receipt()
        for field in evidence.OBSERVATION_FIELDS:
            del raw[field]
        raw.update(status="INCOMPLETE", reason="revised-exit-pixels-unconfirmed")
        projected = evidence.project(raw)
        self.assertEqual(projected, raw)
        raw["after"] = observed_receipt()["after"]
        with self.assertRaisesRegex(ValueError, "contains an observed result"):
            evidence.project(raw)

    def test_unapproved_data_is_rejected_at_each_boundary(self):
        secret = "/synthetic/private/operator.FCStd"
        for field in ("receipt", "before", "after", "witness_setup", "event_counts"):
            with self.subTest(field=field):
                raw = observed_receipt()
                target = raw if field == "receipt" else raw[field]
                target["raw_traceback"] = secret
                with self.assertRaisesRegex(ValueError, "fields differ"):
                    evidence.project(raw)
        raw = initial_receipt()
        raw["reason"] = secret
        with self.assertRaisesRegex(ValueError, "status differs") as raised:
            evidence.project(raw)
        self.assertNotIn(secret, str(raised.exception))

    def test_observed_witness_rejects_forged_identity_counts_and_times(self):
        for section, key, value in (
            ("after", "revised_signature", evidence.OLD_SIGNATURE),
            ("after", "revised_red_pixels", True),
            ("after", "transition_length_mm", 359.99999998),
            ("after", "transition_length_mm", 360.00000002),
            ("after", "transition_length_mm", float("nan")),
            ("after", "transition_length_mm", 10**1000),
            ("before", "crop", [1250, 100, 640, 480]),
            ("before", "revised_center", [1024, 102]),
            ("after", "revised_swaps", 3),
            ("event_counts", "gui_drains", 3),
            ("observer_setup", "wall_ns", float("nan")),
            ("witness_setup", "process_cpu_ns", evidence.MAX_DURATION_NS + 1),
            ("apply_to_last_swap", "wall_ns", 105),
            ("edit_breakdown", "unattributed_edit", duration(0, 1)),
        ):
            with self.subTest(field=key):
                raw = observed_receipt()
                raw[section][key] = value
                with self.assertRaises(ValueError):
                    evidence.project(raw)


if __name__ == "__main__":
    unittest.main()
