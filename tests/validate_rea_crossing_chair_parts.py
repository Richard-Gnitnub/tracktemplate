#!/usr/bin/env python3
"""Exercise the reviewed crossing parts route without FreeCAD."""

from dataclasses import replace
from decimal import Decimal
from hashlib import sha256
from importlib import import_module
import json
import math
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import ModuleType
import unittest
from unittest.mock import Mock, patch

from validate_rea_trackwork_workflow import FIXTURE, FIXTURE_SHA256, WorkflowTests
from tracktemplate.application.rea_turnout_state import REA_INTENT_JSON_PROPERTY
from tracktemplate.domain.rea_turnout import ReaTurnoutSpecification
from tracktemplate.domain.single_rail_placement import (
    SingleRailPlacement,
    place_left_hand_single_rail,
)


class CrossingPartsTests(unittest.TestCase):
    ratio = 10.01
    cases = (("AB", "X5-B"), ("BC", "X6-C"))
    input_pins = "_INPUTS"

    def setUp(self):
        self.fixture = WorkflowTests()
        self.fixture.setUpClass()
        self.addCleanup(self.fixture.doClassCleanups)
        self.addCleanup(self.fixture.doCleanups)
        self.fixture.setUp()
        self.doc = self.fixture.doc
        self.workflow = self.fixture.workflow
        self.intent = replace(self.fixture.c12_intent(), source_specification=
                              ReaTurnoutSpecification("C", self.ratio))
        self.turnout = self.workflow.create(self.doc, self.intent)
        self.positions = self.workflow.prepare_rea_crossing_chair_positions(
            self.doc, self.turnout,
        )
        with patch.dict(sys.modules, {name: ModuleType(name)
                                      for name in ("FreeCAD", "Part")}):
            self.adapter = import_module(
                "tracktemplate.adapters.freecad.rea_crossing_chair_parts",
            )
        self.grips = ("c02-WQ-grip", "c07-VQ-grip")
        self.fixings = tuple(
            f"fixing-{index:02d}-{part}" for index in range(1, 5)
            for part in ("boss", "ferrule", "head", "pan")
        )
        self.folder = Path(self.enterContext(TemporaryDirectory()))
        self.inputs = self.make_inputs()

    def make_inputs(self):
        geometry = {
            "AA": ("c02-WP-grip",),
            "AB": self.grips,
            "BC": ("c02-WR-grip",),
            "DD": ("c02-WG-grip",),
        }
        cases = []
        for index, (position, (family, timber)) in enumerate(zip(
                self.positions, self.cases, strict=True)):
            self.assertEqual(position["family"], family)
            self.assertTrue(position["timber_id"].endswith(f":timber:{timber}"))
            names = ("base-plinth", *geometry[family], *self.fixings)
            parts = {name: {"faces": [[[index, part, 0]]]}
                     for part, name in enumerate(names)}
            if family == "AA":
                # The reviewed input contains the replacement, ready to build.
                parts["c02-WP-grip"]["faces"] = [
                    [[index, 1, 1], [index, 1, 2], [index, 2, 1]],
                ]
            cases.append({"position": position, "timber": timber,
                          "family": family, "parts": parts})
        self.part_faces = tuple({name: row["faces"]
                                 for name, row in case["parts"].items()}
                                for case in cases)
        ab_position = next(p for p in self.positions if p["family"] == "AB")
        self.cutter_origin_mm = ab_position["host_anchor_mm"][0]
        targets = {name: {"world_origin_x_mm": self.cutter_origin_mm,
                          "cutters_local_facets": [[[(1, i, 0)]]],
                          "original_volume_mm3": 1.0,
                          "expected_removed_volume_mm3": [0.01, 0.03]}
                   for i, name in enumerate(self.grips)}
        pins = []
        for name, payload in (("geometry.json", {"cases": cases}),
                              ("relief.json", {"targets": targets})):
            data = json.dumps(payload).encode()
            (self.folder / name).write_bytes(data)
            pins.append((name, len(data), sha256(data).hexdigest()))
        return tuple(pins)

    @staticmethod
    def solid(volume):
        shape = Mock(Volume=volume, Area=1.0, ShapeType="Solid", Shells=(object(),),
                     Orientation="Forward")
        shape.Placement.toMatrix.return_value.A = (1.0, 2.0)
        shape.isValid.return_value = shape.isClosed.return_value = True
        shape.isNull.return_value = False
        shape.Solids = (shape,)
        return shape

    def build(self):
        return self.workflow.prepare_rea_crossing_chair_parts(
            self.doc, self.turnout, self.folder, self.adapter.build_rea_crossing_chair_parts,
        )

    def document_state(self):
        return (tuple(self.doc.Objects), self.doc.commits,
                getattr(self.turnout, REA_INTENT_JSON_PROPERTY))

    def test_exact_route_cuts_only_two_ab_grips_before_returning_detached_parts(self):
        originals = tuple({name: self.solid(1.0) for name in faces}
                          for faces in self.part_faces)
        ab_index = next(i for i, (family, _) in enumerate(self.cases)
                        if family == "AB")
        retained = {name: self.solid(0.98) for name in self.grips}
        cutters = {}
        constructed = []
        for name, result in retained.items():
            wrapper = Mock(ShapeType="Compound", Solids=(result,))
            wrapper.isNull.return_value = False
            wrapper.isValid.return_value = True
            originals[ab_index][name].cut.return_value = wrapper

        def component(faces, name, *, base=False):
            if name.endswith(" cutter 1"):
                cutters[name] = (faces, object())
                return cutters[name][1]
            self.assertEqual(base, name == "base-plinth")
            row = faces[0][0][0]
            self.assertEqual(faces, self.part_faces[row][name])
            constructed.append((row, name))
            return originals[row][name]

        before = self.document_state()
        with (patch.object(self.adapter, self.input_pins, self.inputs),
              patch.object(self.adapter, "_paired_component", side_effect=component)):
            result = self.build()

        expected = list(originals)
        expected[ab_index] = {**originals[ab_index], **retained}
        self.assertEqual(result, tuple(expected))
        self.assertCountEqual(
            constructed,
            [(index, name) for index, parts in enumerate(originals) for name in parts],
        )
        self.assertEqual(tuple(cutters), tuple(f"{name} cutter 1" for name in retained))
        for i, name in enumerate(retained):
            faces, cutter = cutters[f"{name} cutter 1"]
            self.assertEqual(faces, (((self.cutter_origin_mm + 1, i, 0),),))
            originals[ab_index][name].cut.assert_called_once_with((cutter,))
        for index, parts in enumerate(originals):
            for name, shape in parts.items():
                if index != ab_index or name not in retained:
                    shape.cut.assert_not_called()
        self.assertEqual(self.document_state(), before)

    def test_rejects_changed_input_and_rail_path_before_native_construction(self):
        before = self.document_state()
        with (patch.object(self.adapter, self.input_pins, self.inputs),
              patch.object(self.adapter, "_paired_component") as component):
            for filename, source, changed in (
                ("geometry.json", b"fixing-01-head", b"fixing-00-head"),
                ("relief.json", b"[1, 0, 0]", b"[2, 0, 0]"),
            ):
                with self.subTest(input=filename):
                    path = self.folder / filename
                    original = path.read_bytes()
                    self.assertIn(source, original)
                    path.write_bytes(original.replace(source, changed, 1))
                    with self.assertRaisesRegex(ValueError, filename):
                        self.build()
                    path.write_bytes(original)
            road = self.workflow._calculate(self.doc, self.intent)
            first, *other = road["rails"]
            point, *points = first["points"]
            moved = type(point)(x=point.x, y=point.y + 0.01, z=point.z)
            road["rails"] = [{**first, "points": (moved, *points)}, *other]
            with self.assertRaisesRegex(ValueError, "guides differ"):
                self.adapter.build_rea_crossing_chair_parts(self.folder, road, self.positions)
            component.assert_not_called()
        self.assertEqual(self.document_state(), before)


class Crossing10125PartsTests(CrossingPartsTests):
    ratio = 10.125
    cases = (("AA", "X5-A"), ("AB", "X6-B"), ("BC", "X7-C"), ("DD", "X8-D"))
    input_pins = "_INPUTS_10125"


class CrossingEndPartsTests(unittest.TestCase):
    ratio = 10.125
    pin_attribute = "_END_INPUT"
    packet_name = "end-positions.json"
    rail_codes = (1, 2, 3, 4)
    fixing_solids_per_switch = 104
    changed_rail_guide = None
    end_rows = (
        ("X1", (("main-side-stock-rail", "S1"),
                ("curved-switch-and-closure-rail", "L1"),
                ("straight-switch-and-closure-rail", "S1J"),
                ("turnout-side-stock-rail", "S1"))),
        ("X11", (("main-side-stock-rail", "S1J"),
                 ("vee-splice-rail", "L1"), ("vee-point-rail", "S1J"),
                 ("turnout-side-stock-rail", "S1J"))),
    )

    def setUp(self):
        self.fixture = WorkflowTests()
        self.fixture.setUpClass()
        self.addCleanup(self.fixture.doClassCleanups)
        self.addCleanup(self.fixture.doCleanups)
        self.fixture.setUp()
        self.addCleanup(self.fixture.tearDown)
        self.doc = self.fixture.doc
        self.workflow = self.fixture.workflow
        self.intent = replace(
            self.fixture.c12_intent(),
            source_specification=ReaTurnoutSpecification("B", self.ratio),
        )
        self.turnout = self.workflow.create(self.doc, self.intent)
        with patch.dict(sys.modules, {name: ModuleType(name)
                                      for name in ("FreeCAD", "Part")}):
            self.adapter = import_module(
                "tracktemplate.adapters.freecad.rea_crossing_chair_parts",
            )
        self.folder = Path(self.enterContext(TemporaryDirectory()))
        source_bytes = FIXTURE.read_bytes()
        self.assertEqual(sha256(source_bytes).hexdigest(), FIXTURE_SHA256)
        self.source = {row["switch"]: row for row in json.loads(source_bytes)["cases"]
                       if row["crossing_ratio"] == str(self.ratio)}

    @staticmethod
    def frame(placement):
        return {name: getattr(placement, name)
                for name in ("origin_mm", "x_axis", "y_axis")}

    def source_poses(self, source, station):
        dimensions = {name: float(value) for name, value in source["dimensions"].items()}
        module = self.fixture.module
        station = float(station)
        _, inner_y, inner_angle = module._rea_c10_inner_gauge_face(
            dimensions, station,
        )
        _, outer_y, outer_angle = module._rea_c10_turnout_outer_gauge_point_at_x(
            dimensions, station,
        )
        return {1: (0.0, 0.0), 2: (inner_angle, inner_y), 3: (0.0, 16.5),
                4: (outer_angle, outer_y + 8.25)}

    def expected_positions(self, switch):
        source = self.source[switch]
        entity = self.intent.entity_id
        expected = []
        for timber, assignments in self.end_rows:
            row, = (row for row in source["timbers"] if row["identifier"] == timber)
            station = float(row["x"])
            source_poses = self.source_poses(source, row["x"])
            for code, (role, family) in zip(
                    self.rail_codes, assignments, strict=True):
                angle, gauge_y = source_poses[code]
                # S1 and S1J share frames. The public helper only admits S1J
                # on rails 1 and 3, so use the S1 frame in this fixture.
                frame_family = "S1" if family == "S1J" else family
                placement = place_left_hand_single_rail(
                    f"{entity}:chair:{timber.lower()}:{role}",
                    f"{entity}:rail:{role}", f"{entity}:timber:{timber}",
                    (1500.0 + station, 0.0), 0.0, 0.0, family=frame_family,
                    source_rail_code=code, source_angle_rad=angle,
                    source_gauge_y_mm=gauge_y,
                )
                expected.append(replace(placement, family=family))
        return tuple(expected)

    def packet(self, switch, road, positions):
        timbers = tuple(timber for timber, _assignments in self.end_rows)
        return {"schema_version": 1, "switches": {switch: {
            "guide_sha256": self.adapter._guide_digest(road, timbers),
            "positions": [{
                "timber": position.timber_id.rsplit(":", 1)[-1],
                "rail": position.rail_id.rsplit(":", 1)[-1],
                "family": position.family, "body": self.frame(position),
                "fixings": [self.frame(frame) for frame in position.fixing_frames],
            } for position in positions],
        }}}

    def pin(self, packet):
        data = json.dumps(packet).encode()
        (self.folder / self.packet_name).write_bytes(data)
        return self.packet_name, len(data), sha256(data).hexdigest()

    def state(self):
        return (tuple(self.doc.Objects), self.doc.commits,
                getattr(self.turnout, REA_INTENT_JSON_PROPERTY))

    def build(self, builder=None, *, end_chairs=True):
        return self.workflow.prepare_rea_crossing_chair_parts(
            self.doc, self.turnout, self.folder,
            builder or self.adapter.build_rea_crossing_chair_parts,
            end_chairs=end_chairs,
        )

    def assert_frame(self, actual, expected):
        for field, values in expected.items():
            for value, target in zip(actual[field], values, strict=True):
                self.assertAlmostEqual(value, target, delta=1e-7)

    def test_both_switches_route_all_chairs_and_indexed_fixings(self):
        models = (object(), object(), object())
        prototypes = {
            family: (("base", object()), ("SourceFixing", object())) + tuple(
                (f"SourceFixing{index:03d}", object()) for index in range(1, count)
            ) for family, count in (("S1", 12), ("L1", 16), ("S1J", 12))
        }
        for switch in ("B", "C"):
            with self.subTest(switch=switch):
                self.intent = replace(
                    self.intent,
                    source_specification=ReaTurnoutSpecification(switch, self.ratio),
                )
                self.workflow.update(self.doc, self.turnout, self.intent)
                expected = self.expected_positions(switch)
                road = self.workflow._calculate(self.doc, self.intent)
                pins = self.pin(self.packet(switch, road, expected))
                before = self.state()
                built = []

                def rigid_parts(components, pose, position_id):
                    position = expected[len(built)]
                    self.assertEqual(position_id, position.position_id)
                    self.assertIs(components, prototypes[position.family])
                    self.assert_frame(pose["body"], self.frame(position))
                    for actual, frame in zip(pose["fixings"],
                                             position.fixing_frames, strict=True):
                        self.assert_frame(actual, self.frame(frame))
                    parts = {name: object() for name, _shape in components}
                    built.append(parts)
                    return list(parts.values())

                def adapter(folder, live_road, positions):
                    self.assertEqual(type(positions), tuple)
                    for actual, wanted in zip(positions, expected, strict=True):
                        self.assertIs(type(actual), SingleRailPlacement)
                        keys = ("position_id", "rail_id", "timber_id", "family")
                        self.assertEqual(tuple(getattr(actual, key) for key in keys),
                                         tuple(getattr(wanted, key) for key in keys))
                    return self.adapter.build_rea_crossing_chair_parts(
                        folder, live_road, positions,
                    )

                with (patch.object(self.adapter, self.pin_attribute, pins),
                      patch.object(self.adapter, "read_b8_closure_batch_models",
                                   return_value=models) as read,
                      patch.object(self.adapter, "_source_models",
                                   return_value=prototypes) as load,
                      patch.object(self.adapter, "_donor_parts", side_effect=rigid_parts),
                      patch.object(self.adapter, "_paired_component") as paired):
                    result = self.build(adapter)

                self.assertEqual(result, tuple(built))
                self.assertEqual(
                    len(result), sum(len(rows) for _, rows in self.end_rows),
                )
                self.assertEqual(
                    sum(len(parts) - 1 for parts in result),
                    self.fixing_solids_per_switch,
                )
                read.assert_called_once_with(self.folder)
                load.assert_called_once_with(models)
                paired.assert_not_called()
                self.assertEqual(self.state(), before)

    def test_rejects_modified_packet_guides_and_frames_before_reading_donors(self):
        road, positions = self.build(lambda _folder, road, rows: (road, rows))
        packet = self.packet("B", road, self.expected_positions("B"))
        initial = self.pin(packet)
        path = self.folder / initial[0]
        original = path.read_bytes()
        first, *others = positions
        fixing, *other_fixings = first.fixing_frames
        point = first.origin_mm
        frame_point = fixing.origin_mm
        shifted = replace(first, origin_mm=(point[0], point[1] + 0.01, point[2]))
        moved_fixing = replace(fixing, origin_mm=(frame_point[0] + 0.01, *frame_point[1:]))
        altered_fixings = replace(first, fixing_frames=(moved_fixing, *other_fixings))
        angled_index = self.rail_codes.index(2)
        angled = positions[angled_index]
        reversed_fixings = angled.fixing_frames[::-1]
        self.assertNotEqual(reversed_fixings, angled.fixing_frames)
        swapped_frames = (
            *positions[:angled_index],
            replace(angled, fixing_frames=reversed_fixings),
            *positions[angled_index + 1:],
        )
        wrong_identity = {
            "position_id": others[0].position_id,
            "rail_id": others[0].rail_id,
        }
        wrong_owner = replace(
            first, **wrong_identity,
            fixing_frames=tuple(replace(frame, **wrong_identity)
                                for frame in first.fixing_frames),
        )
        before = self.state()

        with (patch.object(self.adapter, self.pin_attribute, initial),
              patch.object(self.adapter, "read_b8_closure_batch_models") as read,
              patch.object(self.adapter, "_donor_parts") as construct):
            path.write_bytes(original + b"\n")
            with self.assertRaisesRegex(ValueError, self.packet_name):
                self.build()
            schema = {**packet, "schema_version": 2}
            with (patch.object(self.adapter, self.pin_attribute, self.pin(schema)),
                  self.assertRaisesRegex(ValueError, "record is unsupported")):
                self.build()
            path.write_bytes(original)
            for changed in (
                (shifted, *others), (altered_fixings, *others),
                swapped_frames, (wrong_owner, *others),
                positions[:-1], positions[::-1],
            ):
                with self.subTest(position=changed[0].position_id):
                    with self.assertRaises(ValueError):
                        self.adapter.build_rea_crossing_chair_parts(self.folder, road, changed)
            rail_index = 0 if self.changed_rail_guide is None else next(
                i for i, row in enumerate(road["rails"])
                if row["name"] == self.changed_rail_guide
            )
            timber_index = next(
                i for i, row in enumerate(road["timbers"])
                if row["identifier"] == self.end_rows[-1][0]
            )
            for kind, index in (("rails", rail_index), ("timbers", timber_index)):
                with self.subTest(guide=kind):
                    rows = list(road[kind])
                    point, *rest = rows[index]["points"]
                    moved = type(point)(x=point.x, y=point.y + 0.01, z=point.z)
                    rows[index] = {**rows[index], "points": (moved, *rest)}
                    with self.assertRaises(ValueError):
                        self.adapter.build_rea_crossing_chair_parts(
                            self.folder, {**road, kind: rows}, positions,
                        )
            read.assert_not_called()
            construct.assert_not_called()
        self.assertEqual(self.state(), before)

    def test_unsupported_source_is_rejected_before_the_builder(self):
        builder = Mock()
        before = self.state()
        with self.assertRaises(ValueError):
            self.build(builder, end_chairs=False)
        self.assertEqual(self.state(), before)
        for change in (
            {"source_specification": ReaTurnoutSpecification(
                "B", round(self.ratio - 0.000001, 6),
            )},
            {"source_specification": ReaTurnoutSpecification(
                "B", round(self.ratio + 0.000001, 6),
            )},
            {"handing": "Right-hand"},
            {"reference_chainage_mm": 1501.0},
            {"exit_sleeper_profile": None},
        ):
            with self.subTest(change=change):
                changed_intent = replace(self.intent, **change)
                self.workflow.update(self.doc, self.turnout, changed_intent)
                before = self.state()
                with self.assertRaises(ValueError):
                    self.build(builder)
                self.assertEqual(self.state(), before)
        builder.assert_not_called()

    def test_end_route_refuses_a_source_change_during_build(self):
        before = self.state()

        def source_change(_folder, _road, _positions):
            self.fixture.settings.TrackConfigurationJSON = '[{"width":34.0}]'
            return (object(),)

        with self.assertRaisesRegex(ValueError, "changed during preview"):
            self.build(source_change)
        self.assertEqual(self.state(), before)


class Crossing6875EndPartsTests(CrossingEndPartsTests):
    ratio = 6.875
    pin_attribute = "_END_INPUT_6875"
    packet_name = "tail-positions-6875.json"
    rail_codes = (2, 3)
    fixing_solids_per_switch = 52
    changed_rail_guide = "vee splice rail gauge face"
    end_rows = (
        ("X8", (("vee-splice-rail", "L1"), ("vee-point-rail", "S1"))),
        ("X9", (("vee-splice-rail", "S1J"), ("vee-point-rail", "S1J"))),
    )

    def source_poses(self, source, station):
        dimensions = source["dimensions"]
        ratio = Decimal(source["crossing_ratio"])
        beyond_closure = (
            Decimal(station) - Decimal(dimensions["switch_curve_end_x"])
        )
        self.assertGreater(beyond_closure, 0)
        # The insertion uses the source tangent, not the saved splice guide.
        splice_gauge = (
            Decimal(dimensions["curve_end_offset"]) + beyond_closure / ratio
        )
        return {2: (math.atan(1 / float(ratio)), float(splice_gauge)),
                3: (0.0, 16.5)}


if __name__ == "__main__":
    result = unittest.TextTestRunner(verbosity=2).run(
        unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromTestCase(test)
                           for test in (CrossingPartsTests, Crossing10125PartsTests,
                                        CrossingEndPartsTests, Crossing6875EndPartsTests)),
    )
    if result.wasSuccessful():
        print("REA crossing chair parts offline checks passed")
    raise SystemExit(not result.wasSuccessful())
