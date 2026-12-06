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
from tracktemplate.domain.rea_turnout import ReaTurnoutSpecification


class CrossingPartsTests(unittest.TestCase):
    def setUp(self):
        self.fixture = WorkflowTests()
        self.fixture.setUpClass()
        self.addCleanup(self.fixture.doClassCleanups)
        self.addCleanup(self.fixture.doCleanups)
        self.fixture.setUp()
        self.doc = self.fixture.doc
        self.workflow = self.fixture.workflow
        self.intent = replace(self.fixture.c12_intent(), source_specification=
                              ReaTurnoutSpecification("C", 10.01))
        self.turnout = self.workflow.create(self.doc, self.intent)
        self.positions = self.workflow.prepare_rea_crossing_chair_positions(
            self.doc, self.turnout,
        )
        with patch.dict(sys.modules, {name: ModuleType(name)
                                      for name in ("FreeCAD", "Part")}):
            self.adapter = import_module(
                "tracktemplate.adapters.freecad.rea_crossing_chair_parts",
            )
        self.names = ("base-plinth", "c02-WQ-grip", "c07-VQ-grip", "fixing-01-head")
        self.folder = Path(self.enterContext(TemporaryDirectory()))
        self.inputs = self.make_inputs()

    def make_inputs(self):
        cases = [{"position": position, "timber": timber, "family": position["family"],
                  "parts": {name: {"faces": [[(i, j, 0)]]}
                            for j, name in enumerate(self.names)}}
                 for i, (position, timber) in enumerate(zip(
                     self.positions, ("X5-B", "X6-C"), strict=True))]
        targets = {name: {"world_origin_x_mm": 1500,
                          "cutters_local_facets": [[[(1, i, 0)]]],
                          "original_volume_mm3": 1.0,
                          "expected_removed_volume_mm3": [0.01, 0.03]}
                   for i, name in enumerate(self.names[1:3])}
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

    def test_exact_route_cuts_only_two_ab_grips_before_returning_detached_parts(self):
        originals = ({name: self.solid(1.0) for name in self.names},
                     {name: self.solid(1.0) for name in self.names})
        retained = {name: self.solid(0.98) for name in self.names[1:3]}
        cutters = {}
        for name, result in retained.items():
            wrapper = Mock(ShapeType="Compound", Solids=(result,))
            wrapper.isNull.return_value = False
            wrapper.isValid.return_value = True
            originals[0][name].cut.return_value = wrapper

        def component(faces, name, *, base=False):
            if name in self.names:
                self.assertEqual(base, name == "base-plinth")
                row = faces[0][0][0]
                return originals[row][name]
            cutters[name] = (faces, object())
            return cutters[name][1]

        before = tuple(self.doc.Objects), self.doc.commits
        with (patch.object(self.adapter, "_INPUTS", self.inputs),
              patch.object(self.adapter, "_paired_component", side_effect=component)):
            ab, bc = self.build()

        self.assertEqual((ab, bc), ({**originals[0], **retained}, originals[1]))
        self.assertEqual(tuple(cutters), tuple(f"{name} cutter 1" for name in retained))
        for i, name in enumerate(retained):
            faces, cutter = cutters[f"{name} cutter 1"]
            self.assertEqual(faces, (((1501, i, 0),),))
            originals[0][name].cut.assert_called_once_with((cutter,))
        for shape in (*bc.values(), ab["base-plinth"], ab["fixing-01-head"]):
            shape.cut.assert_not_called()
        self.assertEqual((tuple(self.doc.Objects), self.doc.commits), before)

    def test_rejects_changed_input_and_rail_path_before_native_construction(self):
        with (patch.object(self.adapter, "_INPUTS", self.inputs),
              patch.object(self.adapter, "_paired_component") as component):
            (self.folder / "relief.json").write_bytes(b"{}")
            with self.assertRaisesRegex(ValueError, "relief.json"):
                self.build()
            road = self.workflow._calculate(self.doc, self.intent)
            first, *other = road["rails"]
            point, *points = first["points"]
            moved = type(point)(x=point.x, y=point.y + 0.01, z=point.z)
            road["rails"] = [{**first, "points": (moved, *points)}, *other]
            with self.assertRaisesRegex(ValueError, "guides differ"):
                self.adapter.build_rea_crossing_chair_parts(self.folder, road, self.positions)
            component.assert_not_called()


if __name__ == "__main__":
    result = unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(CrossingPartsTests),
    )
    if result.wasSuccessful():
        print("REA crossing chair parts offline checks passed")
    raise SystemExit(not result.wasSuccessful())
