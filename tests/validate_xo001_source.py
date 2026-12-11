#!/usr/bin/env python3
"""Verify the reviewed XO-001 source boundary without a FreeCAD import."""

import json
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest import TestCase, main
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tracktemplate.adapters.freecad.xo001_source import (  # noqa: E402
    can_read_xo001_source,
    read_xo001_source,
)
from tracktemplate.application.rea_turnout_state import REA_RECORD_TYPE_PROPERTY  # noqa: E402
from validate_set001_source import Document, Object, Shape, VERSION  # noqa: E402


BASE_VERSION = "10.2A8A7B14 WHOLE WORKFLOW BENCHMARK AND TEMPLOT STYLE 2D CHAIRS"
B4_STATUS = "Automatic timbering resolved — no production conflicts detected"
B4_SIGNATURE = "9ae269b05624df83a3b789986b10c301f7423f3ff92f2adf9b11c65d9927f51d"
INTEGRATION_STATUS = "Integrated with host templates — chair validation outstanding"
# Exact signature calculated by the frozen B15 pure functions on these synthetic samples.
INTEGRATION_SIGNATURE = "5607f3f7faaf815161a24910603d98f662db2e733c9831efcfbdfe8500a2ecdb"
ROUTE = "Integrated managed crossover"
LENGTH = 816.1229618356451
SUBTYPE = "TrackTemplateCrossoverIntegrated"
HOSTS = ("RailwayTrackCentreline_00", "RailwayTrackCentreline_01")
HOST_POINTS = (
    ((0.0, 0.0), (500.0, 0.0), (900.0, 40.0), (1600.0, 40.0)),
    ((0.0, -50.0), (600.0, -50.0), (1300.0, 20.0), (1700.0, 20.0)),
)
SOURCE_RECORD_IDS = (
    "SET-001|CURVE|Template|TrackTemplateCompound|CuttingProfile|T00|P00|S000|F000|track_template_compound_2d",
    "SET-001|CURVE|Template|TrackTemplateCompound|Solid|T00|P00|S000|F000|track_template_compound_3d",
    "SET-001|XO-001|CrossoverPlanOutline|TrackTemplateCrossover|CuttingProfile|T00|P00|S000|F001|track_template_compound_2d",
    "SET-001|XO-001|CrossoverTemplate|TrackTemplateCrossover|Solid|T00|P00|S000|F001|track_template_compound_3d",
)
CROSSOVER_VISIBILITY_MEMBERS = (
    ("CrossoverB4Timbering_XO_001", "CrossoverHybridResolvedTimberGeometry"),
    ("RailwayCrossoverPlanOutline_XO_001", "CrossoverPlanOutline"),
    ("RailwayCrossoverTemplate_XO_001", "CrossoverTemplate"),
)
PREFIX = "RailwayCrossover"
SUFFIX = "_XO_001"
SOLID = PREFIX + "IntegratedTemplate" + SUFFIX
OUTLINE = PREFIX + "IntegratedOutline" + SUFFIX
MEMBERS = (
    ("HostIntegration", "CrossoverHostIntegrationGroup", "App::DocumentObjectGroup"),
    ("HostIntegrationSettings", "CrossoverHostIntegrationSettings", "Part::Feature"),
    ("IntegratedDisplay", "CrossoverIntegratedHostDisplay", "Part::Feature"),
    ("IntegratedTemplate", "CrossoverIntegratedHostTemplate", "Part::Feature"),
    ("IntegratedOutline", "CrossoverIntegratedHostOutline", "Part::Feature"),
    ("IntegratedTimbering", "CrossoverIntegratedResolvedTimberGeometry", "Part::Feature"),
)
LAYOUT = (
    (SOLID, "Solid", "3d", "Integrated Crossover Template", ["stl", "step"]),
    (OUTLINE, "CuttingProfile", "2d", "Integrated Cutting Profile", ["dxf", "svg"]),
)


class HostWire:
    def __init__(self, points):
        self.points = list(points)

    def discretize(self, *, Distance):
        assert Distance == 2.0
        return [SimpleNamespace(x=x, y=y) for x, y in self.points]


def _integration_properties():
    resolution = dict(timber_resolution_complete=True, unresolved_count=0,
                      remaining_production_conflicts=0, remaining_production_critical_conflicts=0)
    integration = dict(
        schema_version=1, macro_version="10.2A8A7B15", signature=INTEGRATION_SIGNATURE,
        b4_signature=B4_SIGNATURE, sectioned=False, crossover_id="XO-001",
        template_set_id="SET-001", status=INTEGRATION_STATUS, section_number=0,
        integration_object_names=[PREFIX + stem + SUFFIX for stem, _, _ in MEMBERS],
        source_record_ids=list(SOURCE_RECORD_IDS), source_visibility={"RailwayCurveTemplate": None},
        crossover_visibility=dict.fromkeys(name for name, _ in CROSSOVER_VISIBILITY_MEMBERS),
    )
    configuration = dict(
        schema_version=1, macro_version="10.2A8A7B15", crossover_id="XO-001",
        template_set_id="SET-001", size="REA C10 natural", output_mode="A8A6A geometry module",
        arrangement="Facing crossover", handing="Right-hand", host_a_object=HOSTS[0],
        host_b_object=HOSTS[1], b4_status=B4_STATUS, b4_signature=B4_SIGNATURE,
        integration_schema_version=1, integration_active=True, integration_status=INTEGRATION_STATUS,
        integration_signature=INTEGRATION_SIGNATURE, production_ready=False,
        host_integration_allowed=True, toe_chainage_a=746.298, track_gauge=16.5, flangeway=1.0,
        host_a_station_interval=[724.6313333333334, 1107.6975671038813],
        host_b_station_interval=[1228.6685165240383, 1611.7347502945863],
        template_thickness=1.0, overall_crossover_length=LENGTH, b4_summary=resolution,
        b4_result=dict(resolution, applied=True, status=B4_STATUS, resolution_signature=B4_SIGNATURE),
        integration_result=integration,
    )
    return {
        "CrossoverID": "XO-001", "CrossoverHostA": HOSTS[0], "CrossoverHostB": HOSTS[1],
        "CrossoverB4Status": B4_STATUS, "CrossoverB4Signature": B4_SIGNATURE,
        "CrossoverB4UnresolvedCount": 0, "CrossoverHostIntegrationStatus": INTEGRATION_STATUS,
        "CrossoverHostIntegrationSignature": INTEGRATION_SIGNATURE,
        "CrossoverHostIntegrationActive": True, "CrossoverProductionReady": False,
        "CrossoverIntegratedObjectCount": 6,
        "CrossoverReferenceChainage": ("App::PropertyLength", 746.298),
        "CrossoverConfigurationJSON": json.dumps(configuration),
        "CrossoverHostIntegrationJSON": json.dumps(integration),
    }


def make_fixture():
    """Supply typed saved objects and shape doubles without model bytes."""
    doc = Document()
    settings = Object(doc, "Settings", "Part::Feature", "Settings", GeneratorVersion=BASE_VERSION)
    for number, name in enumerate(HOSTS, 1):
        host = Object(doc, name, "Part::Feature", "Centreline", GeneratorVersion=BASE_VERSION,
                      TrackName=("Main Track", "Track 2")[number - 1], TrackNumber=number)
        host.Shape = Shape(name)
        host.Shape.Wires = [HostWire(HOST_POINTS[number - 1])]
    Object(doc, "RailwayCurveTemplate", "Part::Feature", "Template", GeneratorVersion=BASE_VERSION)
    for name, role in CROSSOVER_VISIBILITY_MEMBERS:
        Object(doc, name, "Part::Feature", role, CrossoverID="XO-001")
    integration = _integration_properties()
    Object(doc, PREFIX + "Settings" + SUFFIX, "Part::Feature", "CrossoverSettings", **integration)
    for stem, role, kind in MEMBERS:
        Object(doc, PREFIX + stem + SUFFIX, kind, role, **integration)
    records = [{"record_id": f"unselected-{number}"} for number in range(5)]
    for name, category, dimension, label, formats in LAYOUT:
        obj = doc.getObject(name)
        obj.Label = "XO-001 " + label
        obj.Shape = Shape(name)
        role = obj.GeneratedRole
        selection = "track_template_compound_" + dimension
        identity = f"SET-001|XO-001|{role}|{SUBTYPE}|{category}|T00|P00|S000|F001|{selection}"
        for field, value in {
            "RouteID": "XO-001", "RouteName": ROUTE, "ExportSubtype": SUBTYPE,
            "ExportCategory": category, "ProductionRecordID": identity,
            "ProductionRecordIDsJSON": json.dumps([identity]),
            "TrackName": "Integrated crossover assembly", "TrackNumber": 0,
            "PlatformNumber": 0, "PlatformName": "", "SectionNumber": 0,
            "TravelOrderNumber": 0, "FeatureNumber": 1,
            "SectionLength": ("App::PropertyLength", LENGTH),
        }.items():
            obj.set_property(field, value)
        records.append(dict(
            record_id=identity, template_set_id="SET-001", route_id="XO-001", route_name=ROUTE,
            role=role, subtype=SUBTYPE, category=category, selection_key=selection,
            source_binding_type="direct", source_name=name, source_label=obj.Label, track_number=0,
            platform_number=0, section_number=0, travel_order_number=0, feature_number=1,
            geometry_valid=True, supported_formats=formats, track_name=obj.TrackName,
            assembly_label_derived=False, template_thickness=1.0, section_length=LENGTH,
        ))
    settings.set_property("ProductionRecordIndexJSON", json.dumps({
        "schema_version": 2, "template_set_id": "SET-001", "macro_version": VERSION, "records": records,
    }))
    return doc, doc.getObject(OUTLINE), doc.getObject(SOLID), settings


class Xo001SourceProof(TestCase):
    def setUp(self):
        self.enterContext(patch(
            "tracktemplate.adapters.freecad.xo001_source._INTEGRATION_SIGNATURE",
            INTEGRATION_SIGNATURE,
        ))
        self.doc, self.outline, self.solid, self.settings = make_fixture()

    def read(self):
        return read_xo001_source(self.doc, self.outline)

    def test_exact_pair_uses_detached_shapes(self):
        self.assertTrue(can_read_xo001_source(self.doc, self.outline))
        source = self.read()
        source.verify_current()
        self.assertEqual(
            [(record["source_name"], record["category"], record["supported_formats"])
             for record in source.records],
            [(SOLID, "Solid", ["stl", "step"]), (OUTLINE, "CuttingProfile", ["dxf", "svg"])],
        )
        for record in source.records:
            shape = self.doc.getObject(record["source_name"]).Shape
            self.assertIsNot(record["shape"], shape)
            self.assertFalse(shape.explicit_root)
            self.assertEqual(record["shape"].content, shape.content)

    def test_wrong_or_foreign_selection_is_ineligible(self):
        other_doc, other_outline, _, _ = make_fixture()
        for selected in (self.solid, other_outline, None):
            with self.subTest(selected=selected):
                self.assertFalse(can_read_xo001_source(self.doc, selected))
                with self.assertRaises(ValueError):
                    read_xo001_source(self.doc, selected)
        self.assertTrue(can_read_xo001_source(other_doc, other_outline))

    def test_foreign_solid_and_conflicting_second_index_refuse(self):
        other_doc, _, _, _ = make_fixture()
        self.solid.Document = other_doc
        with self.assertRaisesRegex(ValueError, "ambiguous source objects"):
            self.read()
        self.solid.Document = self.doc

        index = json.loads(self.settings.ProductionRecordIndexJSON)
        index["records"][0]["source_name"] = SOLID
        self.settings.ProductionRecordIndexJSON = json.dumps(index)
        with self.assertRaisesRegex(ValueError, "ambiguous integrated production bindings"):
            self.read()

    def test_changed_integration_and_rea_source_refuse(self):
        self.solid.CrossoverHostIntegrationActive = False
        with self.assertRaisesRegex(ValueError, "CrossoverHostIntegrationActive"):
            self.read()
        self.solid.CrossoverHostIntegrationActive = True
        Object(self.doc, "UnrelatedChair", "Part::Feature", "Template",
               **{REA_RECORD_TYPE_PROPERTY: "turnout"})
        with self.assertRaisesRegex(ValueError, "REA source records"):
            self.read()

    def test_after_review_attached_shape_change_refuses(self):
        source = self.read()
        self.solid.Shape.content = "Replaced source shape"
        with self.assertRaisesRegex(ValueError, "prepared source changed"):
            source.verify_current()

    def test_after_review_detached_shape_change_refuses(self):
        source = self.read()
        source.records[1]["shape"].content = "Replaced detached shape"
        with self.assertRaisesRegex(ValueError, "detached export geometry changed"):
            source.verify_current()
        self.assertEqual(self.outline.Shape.content, OUTLINE)

    def test_after_review_detached_metadata_change_refuses(self):
        source = self.read()
        source.records[0]["template_thickness"] = 2.0
        with self.assertRaisesRegex(ValueError, "detached export metadata changed"):
            source.verify_current()

    def test_stale_host_alignment_refuses_before_read(self):
        wire, = self.doc.getObject(HOSTS[0]).Shape.Wires
        wire.points[2] = (900.0, 41.0)
        with self.assertRaisesRegex(ValueError, "alignment"):
            self.read()

    def test_missing_original_visibility_member_refuses_before_read(self):
        for name in ("RailwayCurveTemplate", "CrossoverB4Timbering_XO_001"):
            with self.subTest(name=name):
                document, outline, *_ = make_fixture()
                document.Objects.remove(document.getObject(name))
                with self.assertRaisesRegex(ValueError, "source object is absent or replaced"):
                    read_xo001_source(document, outline)


if __name__ == "__main__":
    main(verbosity=2)
