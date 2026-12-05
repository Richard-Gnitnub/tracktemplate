#!/usr/bin/env python3
"""Verify B8 S11/T1 chair selection through the editor without FreeCAD."""

import cmath
from dataclasses import replace
import hashlib
import json
import math
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, patch


ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

from tracktemplate.adapters.freecad.rea_turnout_state import (
    read_rea_trackwork_object,
    read_rea_trackwork_objects,
)
from tracktemplate.application.rea_turnout_state import (
    REA_INTENT_JSON_PROPERTY,
    rea_trackwork_intent_to_json,
)
from tracktemplate.compatibility.b8_heel_closure import (
    prepare_b8_heel_closure_placements,
)
from tracktemplate.domain.single_rail_placement import place_left_hand_single_rail
from tracktemplate.ui.rea_trackwork_editor import (
    ReaTrackworkEditorController,
    ReaTrackworkEditorPanel,
)
from validate_phase9b_turnout_heel_l1_frames import CENTRES
from validate_rea_b8_rail_ends import (
    PROFILE_ID,
    SOURCE_FIXTURE,
    SOURCE_FIXTURE_SHA256,
)
from validate_rea_trackwork_editor import EditorTests, qt_widgets
from single_rail_source_oracle import dimensions as source_chair_dimensions


MODEL = Path("synthetic-b8-l1.FCStd")
SENTINEL = "B8 private heel-closure preview standalone validation passed"
RAIL_SLUGS = (
    "main-side-stock-rail",
    "curved-switch-and-closure-rail",
    "straight-switch-and-closure-rail",
    "turnout-side-stock-rail",
)


def source_face(dimensions, station, rail):
    """Read the straight ordinate or solve the pinned source circle."""
    gauge = dimensions["gauge"]
    if rail in (1, 3):
        return (0 if rail == 1 else gauge), 1 + 0j
    radius = dimensions["turnout_radius" if rail == 2 else "curved_stock_radius"]
    horizontal = station - dimensions["turnout_origin_x"]
    vertical = math.sqrt((radius - horizontal) * (radius + horizontal))
    return (dimensions["turnout_origin_y"] - vertical,
            complex(vertical, horizontal) / radius)


class B8HeelClosureTests(unittest.TestCase):
    def setUp(self):
        self.editor = EditorTests()
        self.editor.setUp()
        self.addCleanup(self.editor.doCleanups)
        self.fixture = self.editor.fixture
        self.doc = self.editor.doc
        self.preview = object()
        self.renderer = Mock(side_effect=self.render)
        self.batch_renderer = Mock(side_effect=self.render)
        self.combined_renderer = Mock(side_effect=self.render_combined)
        self.controller = ReaTrackworkEditorController(
            self.doc, self.fixture.workflow,
            read_records=read_rea_trackwork_objects,
            read_hosts=self.editor.host_choices,
            active_document=lambda: self.editor.active,
            new_entity_id=self.editor.allocate_id,
            b8_heel_closure_preview=self.renderer,
            b8_closure_batch_preview=self.batch_renderer,
            b8_heel_and_closure_preview=self.combined_renderer,
        )
        self.controller.refresh()

    def render(self, _path, _road, _placements, verify_source):
        verify_source()
        return self.preview

    def render_combined(
        self, _path, _road, _heel, _closure, verify_source,
        *, crossing_model=None, switch_model=None,
    ):
        verify_source()
        return self.preview

    def create(self, **changes):
        return self.controller.create(**self.editor.values(**{
            "rail_end_profile": PROFILE_ID, **changes,
        }))

    def snapshot(self, obj):
        return (
            tuple(self.doc.Objects), self.doc.opens, self.doc.commits,
            getattr(obj, REA_INTENT_JSON_PROPERTY),
            self.fixture.store.view_for(obj).snapshot(),
        )

    def panel(self, intent, chooser):
        panel = ReaTrackworkEditorPanel(
            self.controller, qt_widgets(), minimum_radius_mm=600.0,
            choose_b8_heel_closure_model=chooser,
        )
        panel.records_combo.setCurrentIndex(
            panel.records_combo.findData(intent.entity_id),
        )
        return panel

    def near(self, actual, expected):
        self.assertEqual(len(actual), len(expected))
        for left, right in zip(actual, expected):
            self.assertAlmostEqual(left, right, places=9)

    def test_editor_passes_eight_source_l1_placements_without_edits(self):
        obj = self.create()
        intent = read_rea_trackwork_object(obj)
        road_before = self.fixture.workflow._calculate(self.doc, intent)
        chooser = Mock(return_value=MODEL)
        panel = self.panel(intent, chooser)
        before = self.snapshot(obj)

        self.assertTrue(panel.preview_b8_heel_closure_button.enabled)
        panel.preview_b8_heel_closure_button.clicked.emit(False)

        self.assertIsNone(panel.last_error)
        self.assertIs(panel.last_result, self.preview)
        chooser.assert_called_once()
        self.renderer.assert_called_once()
        path, road, placements, verify_source = self.renderer.call_args.args
        self.assertEqual(Path(path), MODEL)
        self.assertEqual(road, road_before)
        self.assertTrue(callable(verify_source))
        self.assertEqual(self.snapshot(obj), before)

        source_bytes = SOURCE_FIXTURE.read_bytes()
        self.assertEqual(hashlib.sha256(source_bytes).hexdigest(),
                         SOURCE_FIXTURE_SHA256)
        case = next(row for row in json.loads(source_bytes)["cases"]
                    if row["switch"] == "B" and row["crossing_ratio"] == "8")
        dimensions = {key: float(value)
                      for key, value in case["dimensions"].items()}
        stations = {row["identifier"]: float(row["x"])
                    for row in case["timbers"] if row["identifier"] in ("S11", "T1")}
        self.assertEqual(tuple(stations), ("S11", "T1"))
        expected_ids = {
            f"{intent.entity_id}:chair:{timber.lower()}:{slug}"
            for timber in stations for slug in RAIL_SLUGS
        }
        self.assertIsInstance(placements, tuple)
        self.assertEqual(len(placements), 8)
        by_id = {frame.position_id: frame for frame in placements}
        self.assertEqual(set(by_id), expected_ids)
        for timber, station in stations.items():
            stock_gap = source_face(dimensions, station - 4 / 3, 4)[0] - 16.5
            self.assertLess(43 / 12, stock_gap)
            self.assertLess(stock_gap, 53 / 12)
            if timber == "T1":
                crossing_y = source_face(dimensions, station + 4 / 3, 2)[0]
                self.assertLess(11 / 3, 16.5 - crossing_y)
            for code, slug in enumerate(RAIL_SLUGS, 1):
                with self.subTest(timber=timber, rail=slug):
                    frame = by_id[f"{intent.entity_id}:chair:{timber.lower()}:{slug}"]
                    self.assertEqual(frame.family, "L1")
                    self.assertEqual(frame.rail_id, f"{intent.entity_id}:rail:{slug}")
                    self.assertEqual(frame.timber_id, f"{intent.entity_id}:timber:{timber}")
                    self.check_source_marks(frame, station, code, dimensions)

    def check_source_marks(self, frame, station, code, dimensions):
        # Use the source-indexed C10 mark check on B8 circles at the same
        # nominal station for the body and all four fixings.
        gauge_y, tangent = source_face(dimensions, station, code)
        direction = -1 if code in (3, 4) else 1
        shift = -direction * (7 / 12) * tangent.imag
        world = complex(1500.0 + station, gauge_y - 8.25)
        body = world + (shift + direction * complex(0.7, -1.3)) * tangent
        self.near(frame.transform_point((-0.7, 0.85, 0.2)),
                  (body.real, body.imag, 0.2))
        self.near(frame.x_axis, (-direction * tangent.real,
                                 -direction * tangent.imag))
        self.assertEqual(len(frame.fixing_frames), 4)
        for fixing, (source_x, source_y) in zip(frame.fixing_frames, CENTRES):
            x, y = float(source_x), float(source_y)
            target = world + complex(x + shift, direction * y) * tangent
            self.near(fixing.transform_point((-x, -y - 0.45, 0.2)),
                      (target.real, target.imag, 0.2))
            self.near(fixing.x_axis, (-1.0, 0.0))
        for component in (frame, *frame.fixing_frames):
            self.near(component.y_axis,
                      (-component.x_axis[1], component.x_axis[0]))

    def test_editor_places_the_closure_batch_and_keeps_curved_s1j_scoped(self):
        obj = self.create()
        intent = read_rea_trackwork_object(obj)
        folder = Path("synthetic-b8-chair-models")
        panel = ReaTrackworkEditorPanel(
            self.controller, qt_widgets(), minimum_radius_mm=600.0,
            choose_b8_closure_folder=lambda: folder,
        )
        panel.records_combo.setCurrentIndex(
            panel.records_combo.findData(intent.entity_id),
        )
        before = self.snapshot(obj)
        self.assertTrue(panel.preview_b8_closure_batch_button.enabled)
        panel.preview_b8_closure_batch_button.clicked.emit(False)
        self.assertIsNone(panel.last_error)
        self.assertIs(panel.last_result, self.preview)
        self.assertEqual(self.snapshot(obj), before)
        self.renderer.assert_not_called()
        self.batch_renderer.assert_called_once()
        selected, road, placements, verify_source = self.batch_renderer.call_args.args
        self.assertEqual(selected, folder)
        self.assertTrue(callable(verify_source))
        self.assertEqual(len(placements), 36)
        data = SOURCE_FIXTURE.read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), SOURCE_FIXTURE_SHA256)
        case = next(row for row in json.loads(data)["cases"]
                    if row["switch"] == "B" and row["crossing_ratio"] == "8")
        dims = {key: float(value) for key, value in case["dimensions"].items()}
        stations = {row["identifier"]: float(row["x"]) for row in case["timbers"]}
        by_id = {frame.position_id: frame for frame in placements}
        for number in range(2, 11):
            timber = f"T{number}"
            families = ("S1", "L1", "L1", "S1") if number == 2 else ("S1",) * 4
            if number == 10:
                families = ("S1", "S1J", "S1J", "S1")
            for code, (slug, family) in enumerate(zip(RAIL_SLUGS, families), 1):
                with self.subTest(timber=timber, rail=code):
                    frame = by_id[f"{intent.entity_id}:chair:{timber.lower()}:{slug}"]
                    self.assertEqual(frame.family, family)
                    self.assertEqual(frame.timber_id, f"{intent.entity_id}:timber:{timber}")
                    self.assertEqual(frame.rail_id, f"{intent.entity_id}:rail:{slug}")
                    station = stations[timber]
                    gauge_y, tangent = source_face(dims, station, code)
                    direction = -1 if code in (3, 4) else 1
                    chair_dims = source_chair_dimensions(family)
                    shift = -direction * chair_dims["midpoint_mm"] * tangent.imag
                    origin = complex(road["toe_chainage"] + station, gauge_y - 8.25)
                    body = origin + (shift - 0.45j * direction) * tangent
                    self.near(frame.origin_mm, (body.real, body.imag, 0))
                    self.near(frame.x_axis, (-direction * tangent.real,
                                             -direction * tangent.imag))
                    centres = chair_dims["fixing_centres_mm"]
                    self.assertEqual(len(frame.fixing_frames), len(centres))
                    for fixing, (x, y) in zip(frame.fixing_frames, centres, strict=True):
                        fitting = origin + complex(x + shift, direction * y) * tangent
                        self.near(fixing.transform_point((-x, -y - 0.45, 0)),
                                  (fitting.real, fitting.imag, 0))
                    if family == "S1J" and code == 2:
                        with self.assertRaises(ValueError):
                            place_left_hand_single_rail(
                                frame.position_id, frame.rail_id, frame.timber_id,
                                (origin.real, 0.0), 0.0, 0.0, family=family,
                                source_rail_code=code, source_gauge_y_mm=gauge_y,
                                source_angle_rad=cmath.phase(tangent),
                            )

    def test_combined_builder_reuses_both_placements_on_one_current_road(self):
        obj = self.create()
        intent = read_rea_trackwork_object(obj)
        folder = MODEL.parent
        self.controller.preview_b8_heel_closure_chairs(intent.entity_id, MODEL)
        self.controller.preview_b8_closure_batch_chairs(intent.entity_id, folder)
        expected_heel = self.renderer.call_args.args[2]
        expected_closure = self.batch_renderer.call_args.args[2]
        expected_road = self.batch_renderer.call_args.args[1]
        before = self.snapshot(obj)
        workflow = self.fixture.workflow
        with patch.object(workflow, "_calculate",
                          wraps=workflow._calculate) as calculate:
            result = self.controller.preview_b8_heel_and_closure_chairs(
                intent.entity_id, folder,
            )

        calculate.assert_called_once_with(self.doc, intent)
        self.assertIs(result, self.preview)
        self.combined_renderer.assert_called_once()
        path, road, heel, closure, verify = self.combined_renderer.call_args.args
        self.assertEqual((path, road), (folder, expected_road))
        self.assertEqual((heel, closure), (expected_heel, expected_closure))
        self.assertEqual(len({row.position_id for row in heel + closure}), 44)
        self.assertEqual(self.combined_renderer.call_args.kwargs, {})
        self.assertTrue(callable(verify))
        self.assertEqual(self.snapshot(obj), before)

    def test_crossing_archive_requires_the_reviewed_toe(self):
        archive = Path("synthetic-b8-crossing.FCStd")
        intent = read_rea_trackwork_object(self.create())
        self.assertIs(self.controller.preview_b8_heel_and_closure_chairs(
            intent.entity_id, MODEL.parent, crossing_model=archive,
        ), self.preview)
        self.assertEqual(self.combined_renderer.call_args.kwargs,
                         {"crossing_model": archive})
        self.combined_renderer.reset_mock()
        moved = read_rea_trackwork_object(
            self.create(reference_chainage_mm=2200.0),
        )
        with self.assertRaisesRegex(ValueError, "reviewed.*1500 mm"):
            self.controller.preview_b8_heel_and_closure_chairs(
                moved.entity_id, MODEL.parent, crossing_model=archive,
            )
        self.combined_renderer.assert_not_called()

    def test_switch_archive_is_added_to_the_reviewed_crossing_build(self):
        switch = Path("synthetic-b8-switch.FCStd")
        crossing = Path("synthetic-b8-crossing.FCStd")
        intent = read_rea_trackwork_object(self.create())
        with self.assertRaisesRegex(ValueError, "requires the crossing source"):
            self.controller.preview_b8_heel_and_closure_chairs(
                intent.entity_id, MODEL.parent, switch_model=switch,
            )
        self.combined_renderer.assert_not_called()
        self.assertIs(self.controller.preview_b8_heel_and_closure_chairs(
            intent.entity_id, MODEL.parent,
            crossing_model=crossing, switch_model=switch,
        ), self.preview)
        self.assertEqual(self.combined_renderer.call_args.kwargs,
                         {"crossing_model": crossing, "switch_model": switch})

    def test_combined_builder_refuses_a_stale_source_before_materialising(self):
        obj = self.create()
        intent = read_rea_trackwork_object(obj)
        settings = self.fixture.settings
        original_width = settings.MainTemplateWidth
        before = self.snapshot(obj)
        workflow = self.fixture.workflow
        calculate = workflow._calculate

        def changed_road(document, requested_intent):
            road = calculate(document, requested_intent)
            settings.MainTemplateWidth = original_width + 1
            return road

        try:
            with patch.object(workflow, "_calculate", changed_road):
                with self.assertRaisesRegex(ValueError, "B8 host"):
                    self.controller.preview_b8_heel_and_closure_chairs(
                        intent.entity_id, MODEL.parent,
                    )
        finally:
            settings.MainTemplateWidth = original_width
        self.combined_renderer.assert_not_called()
        self.assertEqual(self.snapshot(obj), before)

    def test_moved_toe_and_rotated_straight_host_move_all_frames(self):
        module = self.fixture.module
        alignment = self.fixture.hosts[1].alignment
        point_at_station = module.interpolate_alignment_station
        rotation, translation = cmath.rect(1, 0.4), complex(17.0, 42.0)

        def place_station(data, station):
            if data is alignment:
                xy = translation + rotation * station
                return module.vector_xy(xy.real, xy.imag), 0.4
            return point_at_station(data, station)

        samples = [place_station(alignment, x) for x in alignment["stations"]]
        alignment["points"], alignment["headings"] = map(list, zip(*samples))

        def preview(obj):
            intent = read_rea_trackwork_object(obj)
            before = self.snapshot(obj)
            self.controller.preview_b8_heel_closure_chairs(intent.entity_id, MODEL)
            self.assertEqual(self.snapshot(obj), before)
            return self.renderer.call_args.args[2]

        with patch.object(module, "interpolate_alignment_station", place_station):
            original = preview(self.create())
            moved = preview(self.create(host_names=("HostB",),
                                        reference_chainage_mm=1800.0))

        self.assertEqual(len(original), len(moved))
        for before, after in zip(original, moved):
            self.assertEqual(before.position_id.split(":chair:")[1],
                             after.position_id.split(":chair:")[1])
            for old, new in zip((before, *before.fixing_frames),
                                (after, *after.fixing_frames)):
                xy = translation + rotation * (complex(*old.origin_mm[:2]) + 300)
                self.assertAlmostEqual(new.origin_mm[0], xy.real, delta=1e-10)
                self.assertAlmostEqual(new.origin_mm[1], xy.imag, delta=1e-10)
                self.assertEqual(old.origin_mm[2], new.origin_mm[2])
                self.assertLessEqual(abs(complex(*new.x_axis)
                                         - rotation * complex(*old.x_axis)), 1e-12)
                self.assertLessEqual(abs(complex(*new.y_axis)
                                         - rotation * complex(*old.y_axis)), 1e-12)

    def test_cancellation_does_not_read_a_model(self):
        obj = self.create()
        chooser = Mock(return_value=None)
        panel = self.panel(read_rea_trackwork_object(obj), chooser)
        before = self.snapshot(obj)

        panel.preview_b8_heel_closure_button.clicked.emit(False)

        chooser.assert_called_once()
        self.renderer.assert_not_called()
        self.assertEqual(self.snapshot(obj), before)

    def test_unsupported_intent_refuses_before_renderer(self):
        for changes in ({"rail_end_profile": None},
                        {"handing": "Right-hand", "reference_chainage_mm": 2200.0}):
            with self.subTest(changes=changes):
                obj = self.create(**changes)
                before = self.snapshot(obj)
                with self.assertRaises((ValueError, RuntimeError)):
                    self.controller.preview_b8_heel_closure_chairs(
                        read_rea_trackwork_object(obj).entity_id, MODEL,
                    )
                self.renderer.assert_not_called()
                self.assertEqual(self.snapshot(obj), before)

    def test_missing_rail_or_changed_source_clearance_refuses_planning(self):
        obj = self.create()
        intent = read_rea_trackwork_object(obj)
        road = self.fixture.workflow._calculate(self.doc, intent)
        alignment = self.fixture.hosts[0].alignment
        absent = dict(road, rails=[rail for rail in road["rails"]
                                  if rail["name"] != "turnout-side stock rail gauge face"])
        changed = dict(road, dimensions=dict(road["dimensions"]))
        changed["dimensions"]["turnout_origin_y"] += 1.0
        for candidate in (absent, changed):
            with self.assertRaises(ValueError):
                prepare_b8_heel_closure_placements(
                    self.fixture.module, candidate, intent, alignment,
                )

    def test_late_verifier_refuses_changed_payload_or_host(self):
        obj = self.create()
        intent = read_rea_trackwork_object(obj)
        settings = self.fixture.settings
        changes = (
            (obj, REA_INTENT_JSON_PROPERTY, rea_trackwork_intent_to_json(
                replace(intent, reference_chainage_mm=1501.0),
            )),
            (settings, "MainTemplateWidth", settings.MainTemplateWidth + 1.0),
        )
        for target, key, changed in changes:
            with self.subTest(key=key):
                original = getattr(target, key)

                def render(_path, _road, _placements, verify_source):
                    setattr(target, key, changed)
                    try:
                        verify_source()
                    finally:
                        setattr(target, key, original)
                    self.fail("Preview accepted a changed B8 source")

                self.renderer.side_effect = render
                before = self.snapshot(obj)
                with self.assertRaises((ValueError, RuntimeError)):
                    self.controller.preview_b8_heel_closure_chairs(intent.entity_id, MODEL)
                self.assertEqual(self.snapshot(obj), before)
        self.assertEqual(self.renderer.call_count, 2)


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(B8HeelClosureTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    passed = (result.wasSuccessful() and result.testsRun == 11
              and not result.skipped)
    if passed:
        print(SENTINEL)
    raise SystemExit(not passed)
