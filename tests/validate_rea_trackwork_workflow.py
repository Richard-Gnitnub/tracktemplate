#!/usr/bin/env python3
"""Exercise source TO/XO commands with real analytical host calculations."""

from dataclasses import replace
from decimal import Decimal, localcontext
from functools import lru_cache
import ast
import hashlib
import importlib
import json
import math
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

import validate_phase9b_rea_bc_consumers as consumers
from validate_phase9b_rea_bc_consumers import host
from validate_rea_trackwork_document import FakeDocument, FakeView
from tracktemplate.adapters.freecad.rea_turnout_state import (
    FreeCADReaTrackworkStore,
)
from tracktemplate.application.rea_turnout_state import (
    REA_INTENT_JSON_PROPERTY,
    ReaTrackworkIntent,
)
from tracktemplate.domain.rea_turnout import (
    B8_NORMAL_RAIL_END_PROFILE,
    ReaExitSleeperProfile,
    ReaTurnoutSpecification,
)
from tracktemplate.presentation.rea_trackwork import (
    ReaTrackworkLine,
    ReaTrackworkScene,
)
from validate_phase9b_rea_bc_source import FIXTURE, FIXTURE_SHA256


SENTINEL = "REA shared source workflow checks passed"


def scene_factory(entity_id, lines):
    return ReaTrackworkScene(entity_id, tuple(
        ReaTrackworkLine(*line) for line in lines
    ))


def complete_railway_module():
    """Add unchanged connector helpers to the existing bounded fixture."""
    path, source = consumers.checked_b15_source()
    railway, connector = _workflow_code(path, source)
    module = consumers.build_railway_module(railway)
    exec(connector, module.__dict__)
    return module


@lru_cache(maxsize=1)
def _workflow_code(path, source):
    """Compile both helper sets from the same checked B15 bytes."""
    tree = ast.parse(source.decode("utf-8"))
    railway = consumers.compile_railway(path, tree)
    # Resolve dependencies against the actual host bindings on a miss.
    module = consumers.build_railway_module(railway)
    functions = {node.name: node for node in tree.body
                 if isinstance(node, ast.FunctionDef)}
    selected = set()
    pending = ["_crossover_offset_polyline"]
    while pending:
        name = pending.pop()
        if name in selected or name in module.__dict__ or name not in functions:
            continue
        selected.add(name)
        pending.extend(node.id for node in ast.walk(functions[name])
                       if isinstance(node, ast.Name))
    connector = compile(ast.Module(
        body=[node for node in tree.body if isinstance(node, ast.FunctionDef)
              and node.name in selected], type_ignores=[],
    ), str(path), "exec")
    return railway, connector


def validate_fixture_reuse():
    """Check the two binding scopes and reject stale fixture code."""
    source = (
        b"raise AssertionError('Unselected statement executed')\n"
        b"TRACKS = [[1]]\n"
        b"class _CrossoverCandidateFailure(Exception): pass\n"
        b"def turnout_mapping_metrics(): return TRACKS[0][0]\n"
        b"def _crossover_offset_polyline(): return turnout_mapping_metrics()\n"
    )
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        contract = root / "reference/contracts/phase1-transition-pilot.json"
        contract.parent.mkdir(parents=True)

        def install(data, name="sample.FCMacro"):
            (root / name).write_bytes(data)
            identity = {"path": name,
                        "sha256": hashlib.sha256(data).hexdigest()}
            contract.write_text(json.dumps({
                "source_state": {"b15": identity},
            }))

        with patch.object(consumers, "ROOT", root):
            install(source)
            first = complete_railway_module()
            first.TRACKS[0][0] = 9
            second = complete_railway_module()
            base = second.turnout_mapping_metrics
            connector = second._crossover_offset_polyline
            assert base.__code__ is first.turnout_mapping_metrics.__code__
            original = first._crossover_offset_polyline
            assert connector.__code__ is original.__code__
            assert base.__globals__ is not second.__dict__
            assert connector.__globals__ is second.__dict__
            failure = first._CrossoverCandidateFailure
            assert failure is not second._CrossoverCandidateFailure
            assert original() == 9
            assert connector() == 1

            changed = source.replace(b"[[1]]", b"[[2]]")
            (root / "sample.FCMacro").write_bytes(changed)
            with unittest.TestCase().assertRaises(AssertionError):
                complete_railway_module()
            install(changed)
            assert complete_railway_module()._crossover_offset_polyline() == 2
            install(source)
            assert complete_railway_module()._crossover_offset_polyline() == 1
            install(source, "other.FCMacro")
            other = complete_railway_module()
            assert other.turnout_mapping_metrics.__code__.co_filename == str(
                root / "other.FCMacro"
            )


class WorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.subject = importlib.import_module(
            "tracktemplate.compatibility.rea_trackwork"
        )

    def setUp(self):
        self.module = complete_railway_module()
        self.doc = FakeDocument()
        self.doc.turnouts = []
        self.doc.crossovers = []
        self.doc.getObject = lambda name: next(
            (obj for obj in self.doc.Objects if obj.Name == name), None,
        )
        self.hosts = []
        for name, offset in (("HostA", 0.0), ("HostB", 50.0)):
            obj = host(self.module, offset=offset, name=name)
            obj.Document = self.doc
            obj.GeneratedBy = self.module.GENERATOR_ID
            obj.GeneratedRole = "Centreline"
            obj.ExportSubtype = "TrackCentreline"
            obj.TrackNumber = len(self.hosts) + 1
            obj.RouteID = ""
            obj.TrackName = name
            obj.RouteName = ""
            obj.PropertiesList = list(vars(obj))
            self.doc.Objects.append(obj)
            self.hosts.append(obj)
        self.settings = self.doc.addObject("App::FeaturePython", "Settings")
        self.settings.TemplateSetID = "SET-001"
        self.settings.GeneratedRole = "Settings"
        self.settings.TransitionLength = 0.0
        self.settings.CurveRadius = 3000.0
        self.settings.TotalTurnAngle = 90.0
        self.settings.MainTemplateWidth = 32.0
        self.settings.TemplateThickness = 2.0
        self.settings.TrackConfigurationJSON = '[{"width":32.0}]'
        setattr(self.settings, self.module.STRAIGHT_CONFIGS_PROPERTY, "[]")
        self.module.settings_for_template_set = lambda doc, sid: self.settings
        self.module.is_generated_settings = lambda obj: obj is self.settings
        self.module.quantity_value = lambda obj, name, default: getattr(
            obj, name, default,
        )
        self.module._integer_object_property = lambda obj, name, default: (
            getattr(obj, name, default)
        )
        self.previous_app = sys.modules.get("FreeCAD")
        sys.modules["FreeCAD"] = types.SimpleNamespace(
            getDocument=lambda name: self.doc if name == self.doc.Name else None,
            Version=lambda: (1, 1, 4), GuiUp=False,
        )
        self.store = FreeCADReaTrackworkStore({
            "compatibility_evaluation": {
                "status": "qualified", "matched_profile_id": "test-fake",
            },
            "runtime": {"freecad": {
                "available": True, "version_info": [1, 1, 4],
            }},
        }, view_factory=FakeView)
        self.workflow = self.subject.ReaTrackworkWorkflow(
            self.module, self.store, scene_factory,
        )

    def tearDown(self):
        if self.previous_app is None:
            sys.modules.pop("FreeCAD", None)
        else:
            sys.modules["FreeCAD"] = self.previous_app

    def intent(self, **changes):
        values = dict(
            entity_id="Research-TO-1", entity_kind="turnout",
            template_set_id="SET-001", host_names=("HostA",),
            source_specification=ReaTurnoutSpecification("B", 8.0),
            reference_chainage_mm=1500.0, handing="Left-hand",
            orientation=self.module.TURNOUT_ORIENTATION_FACING,
        )
        values.update(changes)
        return ReaTrackworkIntent(**values)

    def legacy_turnout(self, *, identifier="TO-001", host_name="HostA",
                       toe=500.0, orientation=None, handing="Left-hand"):
        module = self.module
        if orientation is None:
            orientation = module.TURNOUT_ORIENTATION_FACING
        dimensions = module.rea_c10_dimensions(16.5, 1.0)
        host_obj = self.doc.getObject(host_name)
        return {
            "schema_version": module.TURNOUT_SCHEMA_VERSION,
            "turnout_id": identifier, "size": module.TURNOUT_SIZE_C10,
            "source": module.TURNOUT_SOURCE_NOTE,
            "host_object": host_name, "template_set_id": "SET-001",
            "route_id": "", "track_number": host_obj.TrackNumber,
            "toe_chainage": toe, "orientation": orientation,
            "handing": handing, "track_gauge": 16.5, "flangeway": 1.0,
            "host_station_interval": list(module.turnout_host_station_interval(
                toe, dimensions, orientation,
            )),
        }

    def install_legacy(self, config, kind="turnout"):
        obj = self.doc.addObject("App::FeaturePython", "Old" + kind)
        obj.GeneratedBy = self.module.GENERATOR_ID
        obj.GeneratedRole = getattr(self.module, kind.upper() + "_SETTINGS_ROLE")
        obj.TemplateSetID = config["template_set_id"]
        setattr(obj, getattr(self.module, kind.upper() + "_CONFIGURATION_PROPERTY"),
                json.dumps(config))
        getattr(self.doc, kind + "s").append(config)
        return obj

    def legacy_crossover(self, minimum_radius=600.0):
        module = self.module
        dimensions = module.rea_c10_dimensions(16.5, 1.0)
        data_a, data_b = (obj.alignment for obj in self.hosts)
        orientation_a = module.TURNOUT_ORIENTATION_FACING
        orientation_b, _, _ = module._crossover_orientation_b(
            data_a, data_b, 500.0, orientation_a,
        )
        handing = module._crossover_automatic_hand(
            data_a, data_b, 500.0, orientation_a,
        )
        solved = module._crossover_solve_toe_b(
            data_a, data_b, 500.0, orientation_a, orientation_b, handing,
            dimensions, minimum_radius,
        )
        config = {
            "schema_version": module.CROSSOVER_SCHEMA_VERSION,
            "crossover_id": "XO-001", "size": module.TURNOUT_SIZE_C10,
            "source": module.CROSSOVER_SOURCE_NOTE,
            "template_set_id": "SET-001", "host_a_object": "HostA",
            "host_b_object": "HostB", "reference_chainage": 500.0,
            "arrangement": module.CROSSOVER_ARRANGEMENT_FACING,
            "handing": handing, "minimum_requested_radius": minimum_radius,
            "track_gauge": 16.5, "flangeway": 1.0,
        }
        for side, host_name, toe, orientation in (
            ("a", "HostA", 500.0, orientation_a),
            ("b", "HostB", solved["toe_b"], orientation_b),
        ):
            child = self.legacy_turnout(
                identifier="XO-001-" + side.upper(), host_name=host_name,
                toe=toe, orientation=orientation, handing=handing,
            )
            config.update({
                "turnout_" + side + "_id": child["turnout_id"],
                "turnout_" + side + "_config": child,
                "toe_chainage_" + side: toe,
                "orientation_" + side: orientation,
                "host_" + side + "_station_interval": (
                    child["host_station_interval"]
                ),
            })
        return config

    def assert_legacy_refused_before_calculation(self, config, kind="turnout"):
        self.install_legacy(config, kind)
        self.workflow._calculate = lambda *_args: self.fail(
            "Invalid legacy record reached the source geometry calculation",
        )
        with self.assertRaises(ValueError):
            self.workflow.create(self.doc, self.intent())
        self.assertEqual(self.doc.commits, 0)

    def test_unknown_legacy_context_is_rejected_before_calculation(self):
        for changes in (
            {"orientation": "Unrecognised"}, {"schema_version": 999},
            {"size": "B8"}, {"source": "unqualified"},
            {"source_specification": {"switch_size": "B"}},
            {"handing": "unknown"}, {"template_set_id": "Another"},
            {"track_number": 2}, {"route_id": "another"},
            {"host_station_interval": [0.0, 1.0]},
        ):
            with self.subTest(changes=changes):
                config = self.legacy_turnout()
                config.update(changes)
                try:
                    self.assert_legacy_refused_before_calculation(config)
                finally:
                    self.doc.Objects.pop()
                    self.doc.turnouts.clear()

    def test_valid_legacy_background_is_preserved(self):
        config = self.legacy_turnout()
        self.install_legacy(config)
        self.workflow.create(self.doc, self.intent())
        self.assertEqual(self.doc.turnouts, [config])
        self.assertEqual(self.doc.commits, 1)

    def test_legacy_crossover_context_and_cached_intervals_are_checked(self):
        original = self.legacy_crossover()
        for location, changes in (
            (None, {"schema_version": 999}),
            (None, {"host_b_station_interval": [0.0, 1.0]}),
            (None, {"turnout_b_id": "Other"}),
            (None, {"toe_chainage_b": original["toe_chainage_b"] + 1.0}),
            (None, {"handing": "Right-hand"}),
            (None, {"minimum_requested_radius": -1.0}),
            (None, {"minimum_requested_radius": 0.0}),
            (None, {"minimum_requested_radius": 1.0}),
            (None, {"minimum_requested_radius": 49.0}),
            ("turnout_a_config", {"track_gauge": 18.0}),
            ("turnout_b_config", {"source": "Other"}),
            ("turnout_b_config", {"template_set_id": "Other"}),
        ):
            with self.subTest(location=location, changes=changes):
                config = json.loads(json.dumps(original))
                target = config if location is None else config[location]
                target.update(changes)
                try:
                    self.assert_legacy_refused_before_calculation(
                        config, "crossover",
                    )
                finally:
                    self.doc.Objects.pop()
                    self.doc.crossovers.clear()

    def test_valid_legacy_crossover_keeps_original_lower_solution(self):
        config = self.legacy_crossover()
        self.install_legacy(config, "crossover")
        original = json.dumps(config, sort_keys=True)
        obj = self.workflow.create(self.doc, self.intent(
            reference_chainage_mm=3000.0,
        ))
        self.assertIsNotNone(obj)
        self.assertEqual(json.dumps(self.doc.crossovers[0], sort_keys=True),
                         original)
        self.assertEqual(self.doc.commits, 1)

    def test_legacy_crossover_preflight_precedes_lower_solver(self):
        original = self.legacy_crossover()
        lower = self.module._crossover_solve_toe_b
        direction = self.module._crossover_orientation_b
        nearest = self.module._crossover_nearest_point_on_alignment
        for case in ("reference", "separation", "direction"):
            with self.subTest(case=case):
                config = json.loads(json.dumps(original))
                if case == "reference":
                    config["reference_chainage"] = -100.0
                elif case == "separation":
                    self.module._crossover_nearest_point_on_alignment = (
                        lambda *args: (*nearest(*args)[:3], 501.0)
                    )
                else:
                    self.module._crossover_orientation_b = lambda *args: (
                        *direction(*args)[:2], math.cos(math.radians(35.0)),
                    )
                self.module._crossover_solve_toe_b = lambda *args: self.fail(
                    "Invalid legacy input reached the lower solver",
                )
                try:
                    with self.assertRaises(ValueError):
                        self.workflow._legacy_intervals(
                            self.doc, "crossover", config,
                        )
                finally:
                    self.module._crossover_solve_toe_b = lower
                    self.module._crossover_orientation_b = direction
                    self.module._crossover_nearest_point_on_alignment = nearest
        self.assertEqual(self.doc.commits, 0)

    def test_legacy_complete_radius_includes_both_turnout_roads(self):
        config = self.legacy_crossover(minimum_radius=4000.0)
        self.assert_legacy_refused_before_calculation(config, "crossover")

    def test_create_edit_change_back_reuses_real_source_geometry(self):
        initial = self.intent()
        obj = self.workflow.create(self.doc, initial)
        view = self.store.view_for(obj)
        first = view.scene
        first_signature = view.signature
        self.assertEqual(len(first.lines), 30 + 32)
        self.assertEqual(first.entity_id, initial.entity_id)
        changed = replace(initial, source_specification=(
            ReaTurnoutSpecification("C", 9.25)
        ))
        self.workflow.update(self.doc, obj, changed)
        self.assertNotEqual(first, view.scene)
        self.assertNotEqual(first_signature, view.signature)
        self.workflow.update(self.doc, obj, initial)
        self.assertEqual(first, view.scene)
        self.assertEqual(first_signature, view.signature)
        self.assertEqual(self.doc.commits, 3)
        self.workflow.update(self.doc, obj, initial)
        self.assertEqual(self.doc.commits, 3)
        self.assertFalse(hasattr(obj, "TurnoutID"))
        self.assertFalse(hasattr(obj, "CrossoverID"))

    def test_source_crossover_has_two_roads_and_four_connector_faces(self):
        initial = self.intent(
            entity_id="Research-XO-1", entity_kind="crossover",
            host_names=("HostA", "HostB"), orientation=None,
            arrangement=self.module.CROSSOVER_ARRANGEMENT_FACING,
            handing=self.module.CROSSOVER_HAND_AUTO, minimum_radius_mm=600.0,
        )
        obj = self.workflow.create(self.doc, initial)
        scene = self.store.view_for(obj).scene
        identifiers = [line.visual_id for line in scene.lines]
        self.assertEqual(len(identifiers), len(set(identifiers)))
        self.assertEqual(sum("connector:" in value for value in identifiers), 4)
        self.assertTrue(any(":a:" in value for value in identifiers))
        self.assertTrue(any(":b:" in value for value in identifiers))
        self.assertEqual(len(self.doc.Objects), 4)

    def test_every_host_state_change_invalidates_before_commit(self):
        initial = self.intent()
        for field, replacement in (
            ("CurveRadius", 3100.0), ("MainTemplateWidth", 33.0),
            ("TrackConfigurationJSON", '[{"width":34}]'),
        ):
            original = getattr(self.settings, field)
            prepared = self.workflow.prepare(self.doc, initial)
            setattr(self.settings, field, replacement)
            with self.assertRaises(ValueError):
                self.workflow.commit(self.doc, prepared)
            setattr(self.settings, field, original)
        prepared = self.workflow.prepare(self.doc, initial)
        self.hosts[0].alignment["points"][3].y += 0.1
        with self.assertRaises(ValueError):
            self.workflow.commit(self.doc, prepared)
        self.assertEqual(self.doc.commits, 0)

    def test_occupied_source_interval_refuses_without_mutation(self):
        self.workflow.create(self.doc, self.intent())
        with self.assertRaisesRegex(ValueError, "overlap"):
            self.workflow.create(self.doc, self.intent(entity_id="Research-TO-2"))
        self.assertEqual(self.doc.commits, 1)
        obj = self.workflow.create(self.doc, self.intent(
            entity_id="Research-TO-2", reference_chainage_mm=3000.0,
        ))
        self.assertIsNotNone(obj)

    def test_legacy_occupancy_and_malformed_settings_never_disappear(self):
        config = self.legacy_turnout(toe=1500.0)
        settings = self.install_legacy(config)
        with self.assertRaisesRegex(ValueError, "overlap"):
            self.workflow.create(self.doc, self.intent())
        setattr(settings, self.module.TURNOUT_CONFIGURATION_PROPERTY, "{")
        self.doc.turnouts.clear()
        with self.assertRaises(ValueError):
            self.workflow.create(self.doc, self.intent())
        self.assertEqual(self.doc.commits, 0)

    def test_bad_hosts_and_unsupported_source_leave_document_intact(self):
        for initial in (
            self.intent(host_names=("Absent",)),
            self.intent(template_set_id="Other"),
            self.intent(source_specification=ReaTurnoutSpecification("B", 3.5)),
        ):
            with self.assertRaises(ValueError):
                self.workflow.create(self.doc, initial)
        self.assertEqual(self.doc.commits, 0)

    def test_preparation_is_private_and_tampering_is_rejected(self):
        prepared = self.workflow.prepare(self.doc, self.intent())
        with self.assertRaises((AttributeError, TypeError)):
            prepared.signature = "sha256:" + "0" * 64
        self.assertEqual(self.doc.commits, 0)
        other_workflow = self.subject.ReaTrackworkWorkflow(
            self.module, self.store, scene_factory,
        )
        with self.assertRaises(ValueError):
            other_workflow.commit(self.doc, prepared)
        with self.assertRaises(ValueError):
            self.workflow.commit(self.doc, replace(prepared, signature=(
                "sha256:" + "0" * 64
            )))

    def test_b8_build_rejects_unreviewed_choice_and_timber_depth(self):
        turnout = self.workflow.create(self.doc, self.intent())
        builder = lambda *_: self.fail("Unreviewed input reached the builder")
        with self.assertRaisesRegex(ValueError, "left-hand facing Normal B8"):
            self.workflow.build_b8_reference_turnout(
                self.doc, turnout, "/reviewed/B8", builder,
            )

        self.workflow.update(self.doc, turnout, self.intent(
            rail_end_profile=B8_NORMAL_RAIL_END_PROFILE,
        ))
        self.module.turnout_host_template_dimensions = (
            lambda doc, host: (32.0, 2.5)
        )
        with self.assertRaisesRegex(ValueError, "timber depth of 2 mm"):
            self.workflow.build_b8_reference_turnout(
                self.doc, turnout, "/reviewed/B8", builder,
            )
        self.assertEqual(self.doc.commits, 2)

    def test_b8_build_verifies_source_again_at_the_builder_boundary(self):
        turnout = self.workflow.create(self.doc, self.intent(
            rail_end_profile=B8_NORMAL_RAIL_END_PROFILE,
        ))
        canonical = getattr(turnout, REA_INTENT_JSON_PROPERTY)
        objects = tuple(self.doc.Objects)

        def change_host(_folder, _road, verify_source):
            self.settings.TemplateThickness = 2.5
            verify_source()
            self.fail("Changed host settings were not rejected")

        with self.assertRaisesRegex(ValueError, "host or its settings changed"):
            self.workflow.build_b8_reference_turnout(
                self.doc, turnout, "/reviewed/B8", change_host,
            )

        self.assertEqual(getattr(turnout, REA_INTENT_JSON_PROPERTY), canonical)
        self.assertEqual(tuple(self.doc.Objects), objects)
        self.assertEqual(self.doc.commits, 1)

    def c925_intent(self):
        return self.intent(
            source_specification=ReaTurnoutSpecification("C", 9.25),
            exit_sleeper_profile=ReaExitSleeperProfile(
                "templot-556b-00-D0GAF-32mm-full-exit",
            ),
        )

    def test_c925_s1_uses_independent_t4_station_and_stock_gauge_face(self):
        data = FIXTURE.read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), FIXTURE_SHA256)
        source, = [row for row in json.loads(data)["cases"]
                   if row["switch"] == "C" and row["crossing_ratio"] == "9.25"]
        timber, = [row for row in source["timbers"] if row["identifier"] == "T4"]
        geometry = source["dimensions"]
        with localcontext() as context:
            context.prec = 60
            station = Decimal(timber["x"])
            radius = Decimal(geometry["curved_stock_radius"])
            probe = station - Decimal(4) / 3
            dx = probe - Decimal(geometry["turnout_origin_x"])
            stock_y = Decimal(geometry["turnout_origin_y"]) - (radius**2 - dx**2).sqrt()
            # 556b math_unit.pas:29502–29586: no short heel-chair override.
            self.assertGreater(stock_y - Decimal(geometry["gauge"]), Decimal(5))
            # math_unit.pas:30128–30172: the check rail is beyond this chair.
            self.assertLess(station + Decimal(4) / 3,
                            Decimal(geometry["check_main_start_x"]))
        intent = self.c925_intent()
        turnout = self.workflow.create(self.doc, intent)
        payload = getattr(turnout, REA_INTENT_JSON_PROPERTY)
        before = tuple(self.doc.Objects), self.doc.commits
        calls = []

        def render(path, road, chair, verify_source):
            verify_source()
            calls.append((path, road, chair))
            return chair

        placement = self.workflow.preview_c925_s1_chair(
            self.doc, turnout, "reviewed-S1.FCStd", render,
        )
        (path, road, actual), = calls
        self.assertEqual(path, "reviewed-S1.FCStd")
        self.assertIs(actual, placement)
        self.assertEqual(actual.family, "S1")
        stable_id = intent.entity_id
        self.assertEqual(actual.timber_id, f"{stable_id}:timber:T4")
        self.assertEqual(actual.rail_id, f"{stable_id}:rail:main-side-stock-rail")
        self.assertEqual(actual.position_id,
                         f"{stable_id}:chair:t4:main-side-stock-rail")
        # The inherited rail guide is centred on the track frame. Use the
        # measured Code 75 half width of .45, not the drawn outer-face width.
        gauge_y = -float(geometry["gauge"]) / 2
        possible, = [row for row in road["timbers"] if row["identifier"] == "T4"]
        self.assertAlmostEqual(possible["x"], float(station), places=8)
        self.assertEqual(possible["width"], float(timber["width"]))
        self.assertLess(possible["near_y"], gauge_y - 9.25 / 3)
        self.assertGreater(possible["far_y"], gauge_y + 5.25 / 3)
        self.assertEqual(len(actual.fixing_frames), 3)
        expected = (intent.reference_chainage_mm + float(station),
                    gauge_y - 0.45, 0.0)
        for frame in (actual, *actual.fixing_frames):
            for observed, value in zip(frame.origin_mm, expected, strict=True):
                self.assertAlmostEqual(observed, value, places=8)
            for observed, value in zip((*frame.x_axis, *frame.y_axis),
                                       (-1.0, 0.0, 0.0, -1.0), strict=True):
                self.assertAlmostEqual(observed, value, places=8)
        self.assertEqual((tuple(self.doc.Objects), self.doc.commits), before)
        self.assertEqual(getattr(turnout, REA_INTENT_JSON_PROPERTY), payload)

    def test_c925_s1_refuses_other_records_before_rendering(self):
        existing = self.workflow.create(self.doc, self.intent())
        with self.assertRaisesRegex(ValueError, "left-hand facing C9.25"):
            self.workflow.preview_c925_s1_chair(
                self.doc, existing, "S1.FCStd",
                lambda *_: self.fail("An out-of-scope record reached rendering"),
            )

    def test_c925_s1_rejects_late_host_change(self):
        turnout = self.workflow.create(self.doc, self.c925_intent())
        history = self.doc.commits

        def check_late_change(_path, _road, _chair, verify_source):
            self.settings.TrackConfigurationJSON = '[{"width":34.0}]'
            verify_source()

        with self.assertRaisesRegex(ValueError, "C9.25 host or its settings"):
            self.workflow.preview_c925_s1_chair(
                self.doc, turnout, "S1.FCStd", check_late_change,
            )
        self.assertEqual(self.doc.commits, history)

    def c12_intent(self):
        return replace(
            self.c925_intent(),
            source_specification=ReaTurnoutSpecification("C", 12.0),
        )

    def test_c12_third_wing_chair_matches_independent_source(self):
        data = FIXTURE.read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), FIXTURE_SHA256)
        source = {row["crossing_ratio"]: row for row in json.loads(data)["cases"]
                  if row["switch"] == "C"}
        c12 = source["12"]
        self.assertEqual(c12["metadata"]["wing_chair_span"], 3)
        self.assertEqual(c12["metadata"]["wing_front_count"], 4)
        self.assertEqual(source["10"]["metadata"]["wing_chair_span"], 2)
        between = source["10.000001"]["metadata"]
        self.assertEqual((between["wing_chair_span"], between["crossing_seat"]),
                         (3, "ABSEAT"))
        self.assertEqual(source["10.01"]["metadata"]["crossing_seat"], "BCSEAT")
        timber, = [row for row in c12["timbers"] if row["identifier"] == "X7-C"]
        geometry = c12["dimensions"]
        with localcontext() as context:
            context.prec = 60
            station = Decimal(timber["x"])
            inch = Decimal(geometry["inch"])
            self.assertAlmostEqual(
                float(station), float(Decimal(geometry["a_timber_x"]) + 60 * inch),
                places=9,
            )
            # Solve the source half-angle intersection, then reproduce its
            # half-step estimate without sampling the product rail paths.
            ratio = Decimal(c12["crossing_ratio"])
            slope = 1 / ratio
            half_slope = 1 / ((ratio**2 + 1).sqrt() + ratio)
            fine_point = Decimal(geometry["fine_point_x"])
            intersection = (station - fine_point) * slope * half_slope
            intersection /= 1 + slope * half_slope
            step = inch / 200
            companion = station - (int(intersection / step) + Decimal("0.5")) * step
            half_width = Decimal(timber["width"]) / 2
            for side in ("main", "turnout"):
                self.assertLess(Decimal(geometry[f"wing_flare_{side}_x"]),
                                station - half_width)
                self.assertLess(station + half_width,
                                Decimal(geometry[f"wing_end_{side}_x"]))
            # Source law uses the nominal station for MS and the equalised
            # station for TS. Its flare-chair reach has a 4-inch end overlap.
            for side, x in (("main", station), ("turnout", companion)):
                self.assertLess(Decimal(geometry[f"wing_flare_{side}_x"]), x)
                self.assertLess(x, Decimal(geometry[f"wing_end_{side}_x"]) - 4 * inch)
        intent = self.c12_intent()
        turnout = self.workflow.create(self.doc, intent)
        payload = getattr(turnout, REA_INTENT_JSON_PROPERTY)
        before = tuple(self.doc.Objects), self.doc.commits
        position = self.workflow.prepare_c12_wing_chair_position(self.doc, turnout)
        self.assertEqual(position["timber_id"], f"{intent.entity_id}:timber:X7-C")
        self.assertEqual(position["position_id"],
                         f"{intent.entity_id}:chair:x7-c:vee-point-rail")
        self.assertEqual((position["family"], position["chair_code"], position["seat"]),
                         ("BC", 26, c12["metadata"]["crossing_seat"]))
        self.assertEqual((position["owner_rail_code"], position["companion_rail_code"]),
                         (3, 2))
        self.assertEqual(set(position["wing_rails"]),
                         {"main-side wing flare", "turnout-side wing flare"})
        self.assertAlmostEqual(position["timber_station_mm"], float(station), places=8)
        self.assertAlmostEqual(position["companion_station_mm"], float(companion), places=8)
        x, y, z = position["host_anchor_mm"]
        self.assertAlmostEqual(x, intent.reference_chainage_mm + float(station), places=8)
        self.assertEqual((y, z), (0.0, 0.0))
        self.assertEqual((tuple(self.doc.Objects), self.doc.commits), before)
        self.assertEqual(getattr(turnout, REA_INTENT_JSON_PROPERTY), payload)

    def test_c12_wing_chair_refuses_incomplete_finite_guide(self):
        turnout = self.workflow.create(self.doc, self.c12_intent())
        calculate = self.workflow._calculate
        history = self.doc.commits
        for name in ("main-side wing flare gauge face", "vee splice rail outer face"):
            def shortened(document, intent):
                road = calculate(document, intent)
                rail, = [row for row in road["rails"] if row["name"] == name]
                rail["local_points"] = rail["local_points"][:2]
                rail["points"] = rail["points"][:2]
                return road

            with (self.subTest(rail=name),
                  patch.object(self.workflow, "_calculate", side_effect=shortened),
                  self.assertRaisesRegex(ValueError, "span the complete X7-C timber")):
                self.workflow.prepare_c12_wing_chair_position(self.doc, turnout)
            self.assertEqual(self.doc.commits, history)

    def test_c12_wing_chair_rejects_a_late_host_change(self):
        turnout = self.workflow.create(self.doc, self.c12_intent())
        original = self.subject.prepare_c12_wing_chair
        history = self.doc.commits

        def changed(*args):
            result = original(*args)
            self.settings.TrackConfigurationJSON = '[{"width":34.0}]'
            return result

        with patch.object(self.subject, "prepare_c12_wing_chair", side_effect=changed):
            with self.assertRaisesRegex(ValueError, "C12 host or its settings changed"):
                self.workflow.prepare_c12_wing_chair_position(self.doc, turnout)
        self.assertEqual(self.doc.commits, history)

    def test_crossing_chair_changes_match_independent_source(self):
        data = FIXTURE.read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), FIXTURE_SHA256)
        source = {(row["switch"], row["crossing_ratio"]): row
                  for row in json.loads(data)["cases"]}
        short = (("BB", 26, "ABSEAT", "flare"),
                 ("CD", 27, "ZYSEAT", None))
        long = (("AB", 25, "ABSEAT", "rail"),
                ("BC", 26, "BCSEAT", "flare"))
        turnout = self.workflow.create(self.doc, self.c12_intent())
        prepare = self.workflow.prepare_rea_crossing_chair_positions
        for switch in ("B", "C"):
            for ratio, expected in (
                ("10", short), ("10.000001", short), ("10.009999", short),
                ("10.01", long), ("10.010001", long), ("10.124999", long),
            ):
                with self.subTest(switch=switch, ratio=ratio):
                    intent = replace(
                        self.c12_intent(), source_specification=
                        ReaTurnoutSpecification(switch, float(ratio)),
                    )
                    self.workflow.update(self.doc, turnout, intent)
                    state = tuple(self.doc.Objects), self.doc.commits
                    payload = getattr(turnout, REA_INTENT_JSON_PROPERTY)
                    positions = prepare(self.doc, turnout)
                    self.assertIsInstance(positions, tuple)
                    self.assertEqual(len(positions), 2)
                    row = source[(switch, ratio)]
                    for identity, position, expectation in zip(
                        ("X5-B", "X6-C"), positions, expected, strict=True,
                    ):
                        self.assert_crossing_chair_source_position(
                            intent, row, identity, position, expectation,
                        )
                    self.assertEqual(
                        (tuple(self.doc.Objects), self.doc.commits), state,
                    )
                    self.assertEqual(
                        getattr(turnout, REA_INTENT_JSON_PROPERTY), payload,
                    )

    def test_reindexed_c_crossing_chairs_match_independent_source(self):
        data = FIXTURE.read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), FIXTURE_SHA256)
        row, = (item for item in json.loads(data)["cases"]
                if (item["switch"], item["crossing_ratio"]) == ("C", "10.125"))
        intent = replace(
            self.c12_intent(), source_specification=
            ReaTurnoutSpecification("C", 10.125),
        )
        turnout = self.workflow.create(self.doc, intent)
        state = tuple(self.doc.Objects), self.doc.commits
        payload = getattr(turnout, REA_INTENT_JSON_PROPERTY)
        positions = self.workflow.prepare_rea_crossing_chair_positions(
            self.doc, turnout,
        )
        expected = (
            ("X5-A", ("AA", 24, "AASEAT", "rail")),
            ("X6-B", ("AB", 25, "ABSEAT", "rail")),
            ("X7-C", ("BC", 26, "BCSEAT", "flare")),
            ("X8-D", ("DD", 27, "DDSEAT", None)),
        )
        self.assertIsInstance(positions, tuple)
        for (identity, support), position in zip(expected, positions,
                                                  strict=True):
            self.assert_crossing_chair_source_position(
                intent, row, identity, position, support,
            )
        self.assertEqual((tuple(self.doc.Objects), self.doc.commits), state)
        self.assertEqual(getattr(turnout, REA_INTENT_JSON_PROPERTY), payload)

    def assert_crossing_chair_source_position(self, intent, row, timber_id,
                                              position, expected):
        family, code, seat, wing_suffix = expected
        self.assertEqual(
            (position["family"], position["chair_code"], position["seat"]),
            (family, code, seat),
        )
        self.assertEqual(
            (position["owner_rail_code"], position["companion_rail_code"]),
            (3, 2),
        )
        self.assertEqual(position["timber_id"],
                         f"{intent.entity_id}:timber:{timber_id}")
        self.assertEqual(position["position_id"], (
            f"{intent.entity_id}:chair:{timber_id.lower()}:vee-point-rail"
        ))
        wing_rails = (() if wing_suffix is None else (
            f"main-side wing {wing_suffix}",
            f"turnout-side wing {wing_suffix}",
        ))
        self.assertEqual(position["wing_rails"], wing_rails)
        timber, = [item for item in row["timbers"]
                   if item["identifier"] == timber_id]
        geometry = row["dimensions"]
        with localcontext() as context:
            context.prec = 60
            station = Decimal(timber["x"])
            # The fixture supplies independent source dimensions. Solve the
            # half-angle intersection and convert it to the source half-step.
            ratio = Decimal(row["crossing_ratio"])
            half_slope = 1 / ((ratio**2 + 1).sqrt() + ratio)
            fine_point = Decimal(geometry["fine_point_x"])
            intersection = (station - fine_point) * half_slope
            intersection /= ratio + half_slope
            inch = Decimal(geometry["inch"])
            step = inch / 200
            companion = station - (int(intersection / step)
                                   + Decimal("0.5")) * step
            for side, anchor in (("main", station), ("turnout", companion)):
                flare = Decimal(geometry[f"wing_flare_{side}_x"])
                end = Decimal(geometry[f"wing_end_{side}_x"]) - 4 * inch
                if wing_suffix == "rail":
                    self.assertLess(anchor, flare)
                elif wing_suffix == "flare":
                    self.assertLess(flare, anchor)
                    self.assertLess(anchor, end)
                else:
                    self.assertGreater(anchor, end)
        self.assertAlmostEqual(position["timber_station_mm"], float(station),
                               places=8)
        self.assertAlmostEqual(position["companion_station_mm"],
                               float(companion), places=8)
        x, y, z = position["host_anchor_mm"]
        host_station = intent.reference_chainage_mm + float(station)
        self.assertAlmostEqual(x, host_station, places=8)
        self.assertEqual((y, z), (0.0, 0.0))

    def test_crossing_chair_changes_refuse_incomplete_finite_guides(self):
        intent = replace(
            self.c12_intent(), source_specification=
            ReaTurnoutSpecification("C", 10.01),
        )
        turnout = self.workflow.create(self.doc, intent)
        prepare = self.workflow.prepare_rea_crossing_chair_positions
        calculate = self.workflow._calculate
        history = self.doc.commits

        def shortened(document, current):
            road = calculate(document, current)
            rail, = [row for row in road["rails"]
                     if row["name"] == "main-side wing rail gauge face"]
            rail["local_points"] = rail["local_points"][:2]
            rail["points"] = rail["points"][:2]
            return road

        def missing(document, current):
            road = calculate(document, current)
            name = "turnout-side wing flare outer face"
            road["rails"] = [row for row in road["rails"] if row["name"] != name]
            return road

        for transform, message in (
            (shortened, "span the complete X5-B timber"),
            (missing, "guide|face"),
        ):
            with (self.subTest(control=transform.__name__),
                  patch.object(self.workflow, "_calculate",
                               side_effect=transform),
                  self.assertRaisesRegex(ValueError, message)):
                prepare(self.doc, turnout)
        self.assertEqual(self.doc.commits, history)

    def test_reindexed_c_crossing_rejects_shifted_aa_nose_start(self):
        intent = replace(
            self.c12_intent(), source_specification=
            ReaTurnoutSpecification("C", 10.125),
        )
        turnout = self.workflow.create(self.doc, intent)
        calculate = self.workflow._calculate
        history = self.doc.commits

        def shifted(document, current):
            road = calculate(document, current)
            rail, = [row for row in road["rails"]
                     if row["name"] == "vee point rail gauge face"]
            rail["local_points"] = rail["local_points"][1:]
            rail["points"] = rail["points"][1:]
            return road

        with (patch.object(self.workflow, "_calculate", side_effect=shifted),
              self.assertRaisesRegex(ValueError, "AA gauge face.*nose")):
            self.workflow.prepare_rea_crossing_chair_positions(
                self.doc, turnout,
            )
        self.assertEqual(self.doc.commits, history)

    def test_crossing_chair_changes_reject_stale_host(self):
        intent = replace(
            self.c12_intent(), source_specification=
            ReaTurnoutSpecification("C", 10.01),
        )
        turnout = self.workflow.create(self.doc, intent)
        prepare_positions = self.workflow.prepare_rea_crossing_chair_positions
        prepare = self.subject.prepare_crossing_chair_transition
        history = self.doc.commits

        def stale(*args):
            positions = prepare(*args)
            self.settings.TrackConfigurationJSON = '[{"width":34.0}]'
            return positions

        with (patch.object(self.subject, "prepare_crossing_chair_transition",
                           side_effect=stale),
              self.assertRaisesRegex(ValueError,
                                     "host or its settings changed")):
            prepare_positions(self.doc, turnout)
        self.assertEqual(self.doc.commits, history)

    def test_crossing_chair_changes_refuse_ratios_with_other_scope(self):
        turnout = self.workflow.create(self.doc, self.c12_intent())
        excluded = (("C", 9.999999), ("B", 10.125), ("C", 10.125001))
        for switch, ratio in excluded:
            with self.subTest(switch=switch, ratio=ratio):
                intent = replace(
                    self.c12_intent(), source_specification=
                    ReaTurnoutSpecification(switch, ratio),
                )
                self.workflow.update(self.doc, turnout, intent)
                history = self.doc.commits
                with (patch.object(self.workflow, "_calculate",
                                   side_effect=AssertionError("out of scope")),
                      self.assertRaises(ValueError)):
                    self.workflow.prepare_rea_crossing_chair_positions(
                        self.doc, turnout,
                    )
                self.assertEqual(self.doc.commits, history)


if __name__ == "__main__":
    validate_fixture_reuse()
    result = unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(WorkflowTests),
    )
    if result.wasSuccessful():
        print(SENTINEL)
    raise SystemExit(not result.wasSuccessful())
