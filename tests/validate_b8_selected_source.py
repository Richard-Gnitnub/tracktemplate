"""Check Normal B8 source creation and readback without FreeCAD or B15."""

from dataclasses import replace
import json
from math import dist
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from validate_rea_trackwork_document import FakeDocument, intent
from tracktemplate.adapters.freecad.b8_selected_source import (
    can_select_b8_creation_host,
    prepare_b8_creation,
    read_selected_b8_intent,
    snapshot_b8_creation,
    snapshot_b8_source,
)
from tracktemplate.application.rea_turnout_state import (
    REA_HOSTS_PROPERTY,
    REA_INTENT_JSON_PROPERTY,
    REA_RECORD_TYPE_PROPERTY,
    REA_TRACKWORK_SCHEMA_ID,
    rea_trackwork_intent_to_json,
)
from tracktemplate.domain.rea_turnout import B8_NORMAL_RAIL_END_PROFILE


GENERATOR = "ModelRailwayCurveTemplate.IndependentEasements"
IDENTITY = (
    1., 0., 0., 0., 0., 1., 0., 0.,
    0., 0., 1., 0., 0., 0., 0., 1.,
)


class _Line:
    pass


def wire(points=((0., 0., 0.), (2500., 0., 0.), (5000., 0., 0.))):
    vertices = tuple(SimpleNamespace(Point=SimpleNamespace(
        x=x, y=y, z=z,
    )) for x, y, z in points)
    edges = tuple(
        SimpleNamespace(
            Curve=_Line(), Vertexes=(start, end), Length=dist(p, q),
        )
        for start, end, p, q in zip(
            vertices[:-1], vertices[1:], points[:-1], points[1:], strict=True,
        )
    )
    return SimpleNamespace(
        ShapeType="Wire", OrderedVertexes=vertices,
        OrderedEdges=edges, Edges=edges,
        isNull=lambda: False, isValid=lambda: True, isClosed=lambda: False,
    )


def _record(document, name, source, hosts):
    record = document.addObject("App::FeaturePython", name)
    for identifier, property_type, value in (
        (REA_RECORD_TYPE_PROPERTY, "App::PropertyString", REA_TRACKWORK_SCHEMA_ID),
        (REA_HOSTS_PROPERTY, "App::PropertyLinkList", hosts),
        (REA_INTENT_JSON_PROPERTY, "App::PropertyString",
         rea_trackwork_intent_to_json(source)),
    ):
        record.addProperty(property_type, identifier, "", "")
        setattr(record, identifier, value)
    return record


def make_fixture():
    """Provide one direct selected B8 with a generated straight host."""
    document = FakeDocument()
    document.getObject = lambda name: next(
        (obj for obj in document.Objects if obj.Name == name), None,
    )
    host = document.addObject("Part::Feature", "HostA")
    host.TemplateSetID = "set:1"
    host.GeneratedRole = "StraightTrackCentreline"
    host.GeneratedBy = GENERATOR
    host.TrackNumber = 1
    host.RouteID = "straight:1"
    host.Shape = wire()
    host.Placement = SimpleNamespace(toMatrix=lambda: SimpleNamespace(A=IDENTITY))
    host.getGlobalPlacement = lambda: host.Placement

    settings = document.addObject("App::FeaturePython", "Settings")
    settings.TemplateSetID = host.TemplateSetID
    settings.GeneratedRole = "Settings"
    settings.GeneratedBy = GENERATOR
    settings.TransitionLength = 0.
    settings.CurveRadius = 3000.
    settings.TotalTurnAngle = 90.
    # Distinct from the route's effective dimensions.
    settings.MainTemplateWidth = 34.
    settings.TemplateThickness = 1.
    settings.TrackConfigurationJSON = "[]"
    settings.StraightTrackConfigurationsJSON = json.dumps([{
        "manager_id": host.RouteID, "template_width": 32., "template_thickness": 2.,
    }])

    source = intent(reference_chainage_mm=1500.,
                    rail_end_profile=B8_NORMAL_RAIL_END_PROFILE)
    record = _record(document, "B8", source, [host])
    app = SimpleNamespace(
        getDocument=lambda name: document if name == document.Name else None,
        ActiveDocument=document,
    )
    part = SimpleNamespace(Line=_Line)
    return SimpleNamespace(
        document=document, host=host, settings=settings, record=record,
        intent=source, app=app, part=part,
    )


class B8SelectedSourceTests(unittest.TestCase):
    def setUp(self):
        self.f = make_fixture()
        patched = patch.dict(sys.modules, {"FreeCAD": self.f.app, "Part": self.f.part})
        patched.start()
        self.addCleanup(patched.stop)

    def read(self):
        return snapshot_b8_source(self.f.document, self.f.record)

    def test_reads_route_dimensions_and_live_signature_without_mutation(self):
        f = self.f
        before = tuple(f.document.Objects)
        state = self.read()
        self.assertEqual(state, self.read())
        self.assertEqual(state.intent, f.intent)
        self.assertEqual((state.width_mm, state.depth_mm, state.host_length_mm),
                         (32., 2., 5000.))
        f.host.Shape = wire(((0., 0., 2.02), (5000., 0., 2.02)))
        self.assertNotEqual(state, self.read())
        self.assertEqual(tuple(f.document.Objects), before)
        self.assertEqual(f.document.opens, 0)

    def test_reads_retained_settings_dimensions_without_route_override(self):
        f = self.f
        f.host.RouteID = ""
        f.settings.MainTemplateWidth = 32.
        f.settings.TemplateThickness = SimpleNamespace(Value=2.)
        source = self.read()
        self.assertEqual((source.width_mm, source.depth_mm), (32., 2.))
        f.host.TrackNumber = 2
        f.settings.TrackConfigurationJSON = '[{"width":32.0}]'
        self.assertNotEqual(source, self.read())

    def test_menu_read_is_cheap_and_checks_selected_intent(self):
        f = self.f
        del f.host.Shape
        self.assertEqual(read_selected_b8_intent(f.document, f.record), f.intent)
        setattr(f.record, REA_INTENT_JSON_PROPERTY,
                rea_trackwork_intent_to_json(replace(f.intent, handing="Right-hand")))
        with self.assertRaisesRegex(ValueError, "left-hand") as caught:
            read_selected_b8_intent(f.document, f.record)
        self.assertIn("toe at 1500 mm", str(caught.exception))

    def test_create_menu_checks_live_host_without_shape(self):
        f = self.f
        del f.host.Shape
        with patch.dict(sys.modules, {"Part": None}):
            self.assertTrue(can_select_b8_creation_host(f.document, f.host))
            self.assertFalse(can_select_b8_creation_host(f.document, f.record))
            self.assertFalse(can_select_b8_creation_host(
                FakeDocument(), f.host,
            ))
            f.app.getDocument = lambda name: None
            self.assertFalse(can_select_b8_creation_host(f.document, f.host))

    def test_creation_snapshot_binds_the_exact_record_to_shared_source(self):
        f = self.f
        f.document.Objects.remove(f.record)
        before = tuple(f.document.Objects)
        state = prepare_b8_creation(f.document, f.host)
        self.assertEqual(tuple(f.document.Objects), before)
        self.assertEqual(f.document.opens, 0)
        self.assertRegex(state.intent.entity_id, r"^REA-[\da-f]{32}$")
        self.assertEqual(
            state.intent, replace(f.intent, entity_id=state.intent.entity_id),
        )
        f.record = _record(f.document, "Created", state.intent, [f.host])
        self.assertEqual(
            state, snapshot_b8_creation(
                f.document, f.host, state.intent, record=f.record,
            ),
        )
        self.assertEqual(self.read().intent, state.intent)
        with self.assertRaisesRegex(ValueError, "other turnout or crossover"):
            snapshot_b8_creation(f.document, f.host, state.intent)
        with self.assertRaisesRegex(ValueError, "created B8 record differs"):
            snapshot_b8_creation(
                f.document, f.host,
                replace(state.intent, entity_id="different-b8"),
                record=f.record,
            )
        f.host.Shape = wire(((0., 0., 2.02), (5000., 0., 2.02)))
        self.assertNotEqual(
            state, snapshot_b8_creation(
                f.document, f.host, state.intent, record=f.record,
            ),
        )

    def test_creation_refuses_occupied_and_unreviewed_hosts(self):
        f = self.f
        with self.assertRaisesRegex(ValueError, "other turnout or crossover"):
            prepare_b8_creation(f.document, f.host)
        f.document.Objects.remove(f.record)
        f.host.Shape = wire(((0., 0., 0.), (5000., 1., 0.)))
        with self.assertRaisesRegex(ValueError, "host origin or frame"):
            prepare_b8_creation(f.document, f.host)
        self.assertEqual(f.document.opens, 0)

    def test_rejects_wrong_host_frame_and_curved_edges(self):
        for points in (
            ((1., 0., 0.), (5000., 0., 0.)),
            ((1e-10, 0., 0.), (5000., 0., 0.)),
            ((0., 0., 0.1), (5000., 0., 0.1)),
            ((0., 0., 0.), (5000., 0., 0.1)),
            ((0., 0., 0.), (5000., 1., 0.)),
            ((0., 0., 0.), (1e-6, 1e-10, 0.), (5000., 0., 0.)),
            ((0., 0., 0.), (-5000., 0., 0.)),
            ((0., 0., 0.), (1500., 0., 0.)),
        ):
            with self.subTest(points=points):
                self.f.host.Shape = wire(points)
                with self.assertRaises(ValueError):
                    self.read()
        self.f.host.Shape = wire()
        self.f.host.Shape.Edges[0].Curve = object()
        with self.assertRaisesRegex(ValueError, "straight host"):
            self.read()
        self.f.host.Shape = wire()
        matrix = (1., 0., 0., 10., *IDENTITY[4:])
        self.f.host.getGlobalPlacement = lambda: SimpleNamespace(
            toMatrix=lambda: SimpleNamespace(A=matrix),
        )
        with self.assertRaisesRegex(ValueError, "untransformed host placement"):
            self.read()

    def test_rejects_conflicting_settings_missing_route_and_wrong_dimensions(self):
        f = self.f
        original = f.settings.StraightTrackConfigurationsJSON
        for rows in (
            [],
            [{"manager_id": f.host.RouteID, "template_width": 32., "template_thickness": 1.}],
            json.loads(original) * 2,
        ):
            with self.subTest(rows=rows):
                f.settings.StraightTrackConfigurationsJSON = json.dumps(rows)
                with self.assertRaisesRegex(ValueError, "route|2 mm depth"):
                    self.read()
        f.settings.StraightTrackConfigurationsJSON = original
        other = f.document.addObject("App::FeaturePython", "OtherSettings")
        other.GeneratedRole = "Settings"
        other.TemplateSetID = f.settings.TemplateSetID
        with self.assertRaisesRegex(ValueError, "unique generated settings"):
            self.read()

    def test_rejects_oversized_route_dimension(self):
        f = self.f
        f.settings.StraightTrackConfigurationsJSON = json.dumps([{
            "manager_id": f.host.RouteID,
            "template_width": 10 ** 399,
            "template_thickness": 2.,
        }])
        with self.assertRaisesRegex(ValueError, "finite numeric values"):
            self.read()

    def test_rejects_changed_host_and_new_same_host_occupancy(self):
        f = self.f
        state = self.read()
        old = f.host
        new = f.document.addObject("Part::Feature", "HostA")
        vars(new).update(vars(old))
        f.document.Objects.remove(old)
        setattr(f.record, REA_HOSTS_PROPERTY, [new])
        self.assertNotEqual(state, self.read())
        other = _record(
            f.document, "Other",
            replace(f.intent, entity_id="other-turnout"), [new],
        )
        with self.assertRaisesRegex(ValueError, "other turnout or crossover"):
            self.read()
        f.document.Objects.remove(other)
        legacy = f.document.addObject("App::FeaturePython", "Legacy")
        legacy.GeneratedRole = "TurnoutSettings"
        legacy.GeneratedBy = GENERATOR
        legacy.TemplateSetID = f.host.TemplateSetID
        legacy.TurnoutConfigurationJSON = json.dumps({
            "host_object": f.host.Name, "template_set_id": f.host.TemplateSetID,
        })
        with self.assertRaisesRegex(ValueError, "legacy turnout or crossover"):
            self.read()

    def test_rejects_ambiguous_legacy_record_and_embedded_turnout(self):
        f = self.f
        legacy = f.document.addObject("App::FeaturePython", "Legacy")
        legacy.GeneratedBy = GENERATOR
        legacy.TemplateSetID = f.host.TemplateSetID
        legacy.TurnoutConfigurationJSON = '{"host_object":"HostA"}'
        with self.assertRaisesRegex(ValueError, "ambiguous legacy occupancy"):
            self.read()
        del legacy.TurnoutConfigurationJSON
        legacy.GeneratedRole = "CrossoverTurnoutASettings"
        legacy.CrossoverInternalTurnoutConfigurationJSON = json.dumps({
            "host_object": f.host.Name, "template_set_id": f.host.TemplateSetID,
        })
        legacy.CrossoverConfigurationJSON = json.dumps({
            "host_a_object": f.host.Name, "host_b_object": "",
        })
        with self.assertRaisesRegex(ValueError, "legacy crossover leg"):
            self.read()


if __name__ == "__main__":
    unittest.main()
