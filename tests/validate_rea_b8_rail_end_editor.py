#!/usr/bin/env python3
"""Verify the Normal B8 editor choice, intent and rebuilt display."""

from copy import deepcopy
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from tracktemplate.adapters.freecad import rea_turnout_state as adapter
from tracktemplate.application import rea_turnout_state as state
from validate_phase9b_rea_bc_consumers import host
from validate_phase9b_rea_turnout_state import encoded, record
from validate_rea_b8_rail_ends import (
    PROFILE_ID,
    SOURCE_FIXTURE,
    SOURCE_FIXTURE_SHA256,
    source_endpoints,
)
from validate_rea_exit_sleepers import expected_profile
from validate_rea_trackwork_editor import EditorTests


def selected_record(exit_sleepers=None, kind="turnout"):
    result = record(kind)
    result["schema_version"] = 3
    result["intent"].update(
        rail_end_profile=PROFILE_ID, exit_sleeper_profile=exit_sleepers,
    )
    return result


class B8RailEndIntentTests(unittest.TestCase):
    def test_versions_round_trip_and_switch_back_exactly(self):
        for exit_sleepers in (None, expected_profile()):
            with self.subTest(exit_sleepers=exit_sleepers is not None):
                earlier = record()
                if exit_sleepers is not None:
                    earlier["schema_version"] = 2
                    earlier["intent"]["exit_sleeper_profile"] = exit_sleepers
                original = state.rea_trackwork_intent_from_json(
                    encoded(earlier),
                )
                self.assertIsNone(original.rail_end_profile)
                self.assertEqual(state.rea_trackwork_intent_to_json(original),
                                 encoded(earlier))
                selected = replace(original, rail_end_profile=PROFILE_ID)
                text = state.rea_trackwork_intent_to_json(selected)
                self.assertEqual(text, encoded(selected_record(exit_sleepers)))
                self.assertEqual(state.rea_trackwork_intent_from_json(text),
                                 selected)
                self.assertNotEqual(
                    state.rea_trackwork_intent_signature(original),
                    state.rea_trackwork_intent_signature(selected),
                )
                restored = replace(selected, rail_end_profile=None)
                self.assertEqual(state.rea_trackwork_intent_to_json(restored),
                                 encoded(earlier))

    def test_invalid_selected_records_are_refused(self):
        invalid = [selected_record(kind="crossover")]
        for value in (None, True, 5, "unknown", {"profile_id": PROFILE_ID}):
            candidate = selected_record()
            candidate["intent"]["rail_end_profile"] = value
            invalid.append(candidate)
        for required in ("rail_end_profile", "exit_sleeper_profile"):
            candidate = selected_record()
            candidate["intent"].pop(required)
            invalid.append(candidate)
        for field, value in (
            ("switch_size", "C"),
            ("crossing_ratio", 7.99),
        ):
            candidate = selected_record()
            candidate["intent"]["source_specification"][field] = value
            invalid.append(candidate)
        altered_sleepers = deepcopy(expected_profile())
        altered_sleepers["nominal_sleeper_length_mm"] = 33.0
        invalid.append(selected_record(altered_sleepers))
        extra_geometry = selected_record()
        extra_geometry["intent"]["rail_ends"] = {}
        invalid.append(extra_geometry)
        for candidate in invalid:
            with self.subTest(intent=candidate["intent"]):
                with self.assertRaises(state.ReaTrackworkStateError):
                    state.rea_trackwork_intent_from_json(encoded(candidate))


class B8RailEndEditorTests(unittest.TestCase):
    def setUp(self):
        self.editor = EditorTests()
        self.editor.setUp()
        self.addCleanup(self.editor.doCleanups)
        self.doc = self.editor.doc
        self.fixture = self.editor.fixture
        self.store = self.fixture.store

    def select_normal(self, panel):
        combo = panel.rail_end_profile_combo
        index = combo.findData(PROFILE_ID)
        self.assertGreaterEqual(index, 0)
        combo.setCurrentIndex(index)
        self.assertEqual(combo.currentText(), "Normal B8")

    def assert_source_endpoints(self, obj):
        raw = SOURCE_FIXTURE.read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),
                         SOURCE_FIXTURE_SHA256)
        expected = source_endpoints(json.loads(raw))["endpoints"]
        intent = adapter.read_rea_trackwork_object(obj)
        lines = {line.visual_id: line
                 for line in self.store.view_for(obj).scene.lines}
        self.assertEqual(len(expected), 8)
        for name, (x, y) in expected.items():
            with self.subTest(rail=name):
                line = lines[f"{intent.entity_id}:to:rail:{name}"]
                self.assertEqual(line.layer_id, "rails")
                end = line.points[-1]
                self.assertAlmostEqual(
                    end[0], intent.reference_chainage_mm + x, places=8,
                )
                self.assertAlmostEqual(end[1], y, places=8)
                self.assertEqual(end[2], 0.0)

    def restore_properties(self, obj):
        """Simulate document reload with a fresh stub and stored fields."""
        self.store.detach_view(obj)
        restored = type(obj)(self.doc, obj.Name)
        restored.Label = obj.Label
        for name in obj.PropertiesList:
            restored.addProperty(obj.getTypeIdOfProperty(name), name, "", "")
            setattr(restored, name, getattr(obj, name))
        self.doc.Objects[self.doc.Objects.index(obj)] = restored
        return restored

    def test_create_reload_rebuild_and_switch_back(self):
        panel = self.editor.panel()
        combo = panel.rail_end_profile_combo
        self.assertEqual(combo.object_name, "TrackTemplateReaRailEndProfile")
        self.assertIsNone(combo.currentData())
        self.assertEqual(combo.currentText(), "Inherited")
        self.editor.fill(panel)
        panel.exit_profile_combo.setCurrentIndex(1)
        panel.create_button.clicked.emit(False)
        self.assertIsNone(panel.last_error)
        obj = panel.last_result
        obj.Label = "Operator's B8"
        old_payload = getattr(obj, state.REA_INTENT_JSON_PROPERTY)
        self.assertEqual(json.loads(old_payload)["schema_version"], 2)
        old_scene = self.store.view_for(obj).scene
        self.assertEqual(
            sum(":timber:E" in line.visual_id for line in old_scene.lines), 2,
        )

        panel.edit_button.clicked.emit(False)
        self.select_normal(panel)
        panel.apply_button.clicked.emit(False)
        self.assertIsNone(panel.last_error)
        chosen_payload = getattr(obj, state.REA_INTENT_JSON_PROPERTY)
        chosen_record = json.loads(chosen_payload)
        self.assertEqual(chosen_record["schema_version"], 3)
        self.assertEqual(chosen_record["intent"]["rail_end_profile"],
                         PROFILE_ID)
        self.assertEqual(chosen_record["intent"]["exit_sleeper_profile"],
                         expected_profile())
        chosen_scene = self.store.view_for(obj).scene
        chosen_signature = self.store.view_for(obj).signature
        self.assertEqual([line.visual_id for line in chosen_scene.lines],
                         [line.visual_id for line in old_scene.lines])
        self.assertNotEqual(chosen_scene, old_scene)
        self.assert_source_endpoints(obj)

        history = self.doc.opens, self.doc.commits
        controller = self.editor.controller
        sleepers = controller.editing_intent.exit_sleeper_profile
        self.assertIs(controller.apply_changes(**self.editor.changes(
            exit_sleeper_profile=sleepers,
        )), obj)
        self.assertEqual(getattr(obj, state.REA_INTENT_JSON_PROPERTY),
                         chosen_payload)
        self.assertEqual((self.doc.opens, self.doc.commits), history)

        restored = self.restore_properties(obj)
        panel = self.editor.panel()
        self.assertIsNone(self.store.view_for(restored))
        history = self.doc.opens, self.doc.commits
        panel.rebuild_button.clicked.emit(False)
        self.assertIsNone(panel.last_error)
        self.assertIs(panel.last_result, restored)
        self.assertEqual((self.doc.opens, self.doc.commits), history)
        self.assertEqual(getattr(restored, state.REA_INTENT_JSON_PROPERTY),
                         chosen_payload)
        self.assertEqual(self.store.view_for(restored).scene, chosen_scene)
        self.assertEqual(self.store.view_for(restored).signature,
                         chosen_signature)
        self.assert_source_endpoints(restored)

        panel.edit_button.clicked.emit(False)
        combo = panel.rail_end_profile_combo
        self.assertEqual(combo.currentData(), PROFILE_ID)
        combo.setCurrentIndex(combo.findData(None))
        panel.apply_button.clicked.emit(False)
        self.assertIsNone(panel.last_error)
        self.assertIs(panel.last_result, restored)
        self.assertEqual(getattr(restored, state.REA_INTENT_JSON_PROPERTY),
                         old_payload)
        self.assertEqual(restored.Label, "Operator's B8")
        self.assertEqual(self.store.view_for(restored).scene, old_scene)

    def test_incompatible_requests_never_open_a_transaction(self):
        controller = self.editor.controller
        for extra in (
            {"switch_size": "C"}, {"crossing_ratio": 7.99},
            {"entity_kind": "crossover", "host_names": ("HostA", "HostB"),
             "orientation": None, "handing": "Automatic handing",
             "arrangement": "Facing crossover", "minimum_radius_mm": 600.0},
            {"rail_end_profile": True},
        ):
            options = {"rail_end_profile": PROFILE_ID} | extra
            with self.subTest(options=options), self.assertRaises(ValueError):
                controller.create(**self.editor.values(**options))
        self.fixture.hosts[0].alignment = host(
            self.fixture.module, curvature=1 / 3000,
        ).alignment
        with self.assertRaisesRegex(ValueError, "requires a straight host"):
            controller.create(**self.editor.values(rail_end_profile=PROFILE_ID))
        self.assertEqual(self.doc.opens, 0)
        self.assertEqual(self.doc.commits, 0)
        self.assertEqual(controller.records, ())

    def test_failed_edit_rolls_back_intent_and_display(self):
        panel = self.editor.panel()
        self.editor.fill(panel)
        self.select_normal(panel)
        panel.create_button.clicked.emit(False)
        self.assertIsNone(panel.last_error)
        obj = panel.last_result
        old_payload = getattr(obj, state.REA_INTENT_JSON_PROPERTY)
        saved = json.loads(old_payload)
        self.assertEqual(saved["schema_version"], 3)
        self.assertEqual(saved["intent"]["rail_end_profile"], PROFILE_ID)
        self.assertIsNone(saved["intent"]["exit_sleeper_profile"])
        view = self.store.view_for(obj)
        previous = view.snapshot()
        panel.edit_button.clicked.emit(False)
        combo = panel.rail_end_profile_combo
        self.assertEqual(combo.currentData(), PROFILE_ID)
        combo.setCurrentIndex(combo.findData(None))
        self.doc.fail_commit = True
        panel.apply_button.clicked.emit(False)
        self.assertIsNotNone(panel.last_error)
        self.assertIn("injected commit failure", panel.status_label.text())
        self.assertEqual(self.doc.commits, 1)
        self.assertEqual(getattr(obj, state.REA_INTENT_JSON_PROPERTY),
                         old_payload)
        self.assertEqual(view.snapshot(), previous)
        self.assertIsNone(combo.currentData())
        self.assertEqual(self.editor.controller.editing_intent.rail_end_profile,
                         PROFILE_ID)
        panel.cancel_button.clicked.emit(False)
        panel.edit_button.clicked.emit(False)
        self.assertEqual(combo.currentData(), PROFILE_ID)


if __name__ == "__main__":
    loader = unittest.defaultTestLoader
    suite = unittest.TestSuite(
        loader.loadTestsFromTestCase(case)
        for case in (B8RailEndIntentTests, B8RailEndEditorTests)
    )
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if result.wasSuccessful() and result.testsRun == 5 and not result.skipped:
        print("REA Normal B8 rail-end editor standalone validation passed")
    raise SystemExit(not result.wasSuccessful())
