#!/usr/bin/env python3
"""Exercise the reviewed crossing parts route without FreeCAD."""

from dataclasses import replace
from hashlib import sha256
from importlib import import_module
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import ModuleType
import unittest
from unittest.mock import Mock, patch

from validate_rea_trackwork_workflow import WorkflowTests
from tracktemplate.application.rea_turnout_state import REA_INTENT_JSON_PROPERTY
from tracktemplate.domain.rea_turnout import ReaTurnoutSpecification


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


if __name__ == "__main__":
    result = unittest.TextTestRunner(verbosity=2).run(
        unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromTestCase(test)
                           for test in (CrossingPartsTests, Crossing10125PartsTests)),
    )
    if result.wasSuccessful():
        print("REA crossing chair parts offline checks passed")
    raise SystemExit(not result.wasSuccessful())
