#!/usr/bin/env python3
"""Verify the prepared SET-001 source adapter without FreeCAD or B15."""

from copy import deepcopy
import json
from pathlib import Path
import sys
from types import SimpleNamespace


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.freecad_bridge.ordinary_track_recipe import (  # noqa: E402
    EXPECTED_PRODUCTION_RECORDS,
    EXPECTED_TRACK_CONFIGURATION,
)
from tracktemplate.adapters.freecad.set001_source import (  # noqa: E402
    _EXPORT_FLAGS,
    _EXPORT_FORMATS,
    _EXPORT_SELECTIONS,
    _fixture_configuration,
    can_read_set001_source,
    read_set001_source,
)


SET = "SET-001"
GENERATOR = "ModelRailwayCurveTemplate.IndependentEasements"
VERSION = "10.2A8A7B15 CHAIR PERFORMANCE AND REPRESENTATION"


class Document:
    Name = "PreparedSet001"

    def __init__(self):
        self.Objects = []

    def getObject(self, name):
        return next((obj for obj in self.Objects if obj.Name == name), None)


class Object:
    def __init__(self, document, name, type_id, role, **properties):
        self.Document = document
        self.Name = name
        self.TypeId = type_id
        self.Label = name
        self.properties = {}
        for field, value in {
            "GeneratedBy": GENERATOR, "GeneratedRole": role,
            "TemplateSetID": SET, "GeneratorVersion": VERSION, **properties,
        }.items():
            self.set_property(field, value)
        document.Objects.append(self)

    def set_property(self, field, value):
        if isinstance(value, tuple):
            kind, number = value
            value = SimpleNamespace(Value=number)
        else:
            kind = {
                str: "App::PropertyString",
                int: "App::PropertyInteger",
                bool: "App::PropertyBool",
            }[type(value)]
        self.properties[field] = kind
        setattr(self, field, value)

    @property
    def PropertiesList(self):
        return list(self.properties)

    def getTypeIdOfProperty(self, field):
        return self.properties[field]


class Shape:
    def __init__(self, name, *, null=False):
        self.content = name
        self.null = null
        self.explicit_root = False
        self._placement = SimpleNamespace(toMatrix=lambda: SimpleNamespace(
            A=(1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1),
        ))

    def isNull(self):
        return self.null

    def isValid(self):
        return not self.null

    @property
    def Placement(self):
        return self._placement

    @Placement.setter
    def Placement(self, value):
        self._placement = value
        self.explicit_root = True

    def copy(self):
        other = Shape(self.content, null=self.null)
        other._placement = self._placement
        other.explicit_root = self.explicit_root
        return other

    def exportBrepToString(self):
        return f"{self.content}\n{self.explicit_root}"


def make_fixture():
    """Mirror the accepted curved plain-line layout with disposable objects."""
    doc = Document()
    fixture = _fixture_configuration()
    platform = dict(
        fixture["platforms"],
        manager_id="disabled-placeholder", stl_directory="/placeholder",
    )
    production = dict.fromkeys(_EXPORT_FLAGS, True)
    production.update(
        output_directory="/recorded-preference",
        create_manifest=False, overwrite_existing=False,
        open_output_directory=False,
        formats={name: name == "dxf" for name in _EXPORT_FORMATS},
        selections={name: name != "other_engraving"
                    for name in _EXPORT_SELECTIONS},
    )
    material = {
        "sheet_width": 1220.0, "sheet_length": 610.0,
        "usable_edge_margin": 10.0, "kerf_allowance": 0.0,
        "material_thickness": 0.0, "allow_rotation": True, "part_spacing": 5.0,
    }
    settings = Object(doc, "Settings", "Part::Feature", "Settings", **{
        "TransitionLength": ("App::PropertyLength", 600.0),
        "CurveRadius": ("App::PropertyLength", 600.0),
        "TotalTurnAngle": ("App::PropertyAngle", 90.0),
        "MainTemplateWidth": ("App::PropertyLength", 32.0),
        "TemplateThickness": ("App::PropertyLength", 1.0),
        "TurnDirection": "Left",
        "OutputBehaviour": "Replace all existing generated templates",
        "TrackConfigurationJSON": json.dumps(EXPECTED_TRACK_CONFIGURATION),
        "StraightTrackConfigurationsJSON": "[]",
        "PlatformConfigurationsJSON": json.dumps([platform]),
        "FormationConfigurationJSON": json.dumps(fixture["formation_board"]),
        "SectionConfigurationJSON": json.dumps(fixture["sectioning"]),
        "RegistrationConfigurationJSON": json.dumps(fixture["registration"]),
        "TrackTemplateAssemblyConfigurationJSON": json.dumps(
            fixture["template_joints"],
        ),
        "AssemblyLabelConfigurationJSON": json.dumps(
            fixture["assembly_labels"],
        ),
        "ProductionExportConfigurationJSON": json.dumps(production),
        "MaterialReportConfigurationJSON": json.dumps(material),
    })
    for role, kind in (
        ("Group", "App::DocumentObjectGroup"),
        ("ProductionSchedule", "Spreadsheet::Sheet"),
        ("MaterialLengthReport", "Spreadsheet::Sheet"),
        ("ProductionSourceGroup", "App::DocumentObjectGroup"),
    ):
        Object(doc, role, kind, role)

    records = []
    for (identity, role, subtype, category, selection, binding,
         _formats, track) in EXPECTED_PRODUCTION_RECORDS:
        hidden = binding == "hidden-production-source"
        source_name = category + str(track)
        track_name = {0: "", 1: "Main Track", 2: "Track 2"}[track]
        obj = Object(
            doc, source_name, "Part::Feature",
            "ProductionSource" if hidden else role,
            ExportSubtype=subtype, ExportCategory=category,
            TrackNumber=track, PlatformNumber=0, SectionNumber=0,
            FeatureNumber=0, ProductionRecordID=identity,
            ProductionRecordIDsJSON=json.dumps([identity]),
            TrackName=track_name,
        )
        obj.Shape = Shape(source_name)
        if hidden:
            obj.set_property("SourceGeneratedRole", role)
            obj.set_property("SourceSelectionKey", selection)
            obj.set_property("AssemblyLabelDerived", False)
        records.append({
            "record_id": identity, "template_set_id": SET, "role": role,
            "subtype": subtype, "category": category,
            "selection_key": selection,
            "track_number": track, "track_name": track_name,
            "route_id": "", "platform_number": 0,
            "section_number": 0, "feature_number": 0, "travel_order_number": 0,
            "source_name": obj.Name,
            "source_label": obj.Label, "source_binding_type": binding,
            "geometry_valid": True, "assembly_label_derived": False,
            "template_thickness": 1.0,
        })
    settings.set_property("ProductionRecordIndexJSON", json.dumps({
        "schema_version": 2, "template_set_id": SET, "macro_version": VERSION,
        "records": records,
    }))
    return doc


def _refuses(action, expected):
    try:
        action()
    except ValueError as error:
        assert expected in str(error), str(error)
    else:
        raise AssertionError(f"Expected refusal: {expected}")


def _fixture_unchanged(doc, source):
    assert tuple(record["record_id"] for record in source.records) == tuple(
        row[0] for row in EXPECTED_PRODUCTION_RECORDS
    )
    for record in source.records:
        original = doc.getObject(record["source_name"]).Shape
        assert record["source_version"] == VERSION
        assert record["shape"] is not original and not original.explicit_root
    assert source.configuration["curve"] == {
        "transition": 600.0, "radius": 600.0, "angle": 90.0,
        "main_width": 32.0,
    }
    assert source.configuration["platforms"] == [
        _fixture_configuration()["platforms"],
    ]
    assert {"production_export", "material_report"}.isdisjoint(
        source.configuration,
    )
    assert VERSION in source.generation_origin
    source.verify_current()


def _check_centreline_placement():
    """Check both snapshots as the T01 centreline moves and returns."""
    doc = make_fixture()
    shape = doc.getObject("Engraving1").Shape

    def placement(x_mm):
        return SimpleNamespace(toMatrix=lambda: SimpleNamespace(
            A=(1, 0, 0, x_mm, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1),
        ))

    # Set the root explicitly in every state so the BRep bytes stay equal.
    shape.Placement = placement(0)
    brep = shape.exportBrepToString()
    original = read_set001_source(doc)
    original.verify_current()
    doc.getObject("ProductionSchedule").Label = "Schedule for review"
    original.verify_current()

    shape.Placement = placement(1)
    assert shape.exportBrepToString() == brep
    _refuses(original.verify_current, "document changed during export")
    moved = read_set001_source(doc)
    moved.verify_current()

    shape.Placement = placement(0)
    assert shape.exportBrepToString() == brep
    original.verify_current()
    _refuses(moved.verify_current, "document changed during export")


def main():
    _check_centreline_placement()
    doc = make_fixture()
    assert can_read_set001_source(doc)
    assert not can_read_set001_source(None)
    _fixture_unchanged(doc, read_set001_source(doc))
    del doc.getObject("Solid0").Shape
    assert can_read_set001_source(doc)

    candidates = (
        ("GeneratorVersion", "10.2A8A7B14", "provenance differs"),
        ("TemplateSetID", "SET-002", "same-set Settings"),
        ("FormationConfigurationJSON", '{"enabled":true}', "formation_board"),
        ("TrackConfigurationJSON", "[{}]", "complete reviewed Track 2"),
        ("TrackConfigurationJSON", '{"x":1,"x":2}', "duplicate JSON key"),
        ("SectionConfigurationJSON", '{"enabled":false,"spacing":1e309}',
         "JSON"),
        ("ProductionRecordIndexJSON", '{"schema_version":3}', "record index"),
    )
    for field, value, diagnostic in candidates:
        doc = make_fixture()
        setattr(doc.getObject("Settings"), field, value)
        _refuses(lambda: read_set001_source(doc), diagnostic)

    missing_fields = (
        ("FormationConfigurationJSON", "minimum_neck_width",
         "formation_board"),
        ("SectionConfigurationJSON", "maximum_section_length", "sectioning"),
        ("RegistrationConfigurationJSON", "fit_clearance", "registration"),
        ("TrackTemplateAssemblyConfigurationJSON", "fit_clearance",
         "template_joints"),
        ("AssemblyLabelConfigurationJSON", "stroke_width", "assembly_labels"),
        ("ProductionExportConfigurationJSON", "formats", "production_export"),
        ("MaterialReportConfigurationJSON", "usable_edge_margin",
         "material_report"),
    )
    for property_name, field, diagnostic in missing_fields:
        doc = make_fixture()
        owner = doc.getObject("Settings")
        payload = json.loads(getattr(owner, property_name))
        del payload[field]
        setattr(owner, property_name, json.dumps(payload))
        _refuses(lambda: read_set001_source(doc), diagnostic)
    doc = make_fixture()
    owner = doc.getObject("Settings")
    payload = json.loads(owner.PlatformConfigurationsJSON)
    del payload[0]["clearance_b"]
    owner.PlatformConfigurationsJSON = json.dumps(payload)
    _refuses(lambda: read_set001_source(doc), "platforms fields")

    doc = make_fixture()
    owner = doc.getObject("Settings")
    index = json.loads(owner.ProductionRecordIndexJSON)
    del index["records"][2]["track_name"]
    owner.ProductionRecordIndexJSON = json.dumps(index)
    _refuses(lambda: read_set001_source(doc), "indexed track name")
    doc = make_fixture()
    doc.getObject("Engraving2").TrackName = "Another track"
    _refuses(lambda: read_set001_source(doc), "generated track name")

    doc = make_fixture()
    Object(doc, "Duplicate", "Part::Feature", "Settings")
    assert not can_read_set001_source(doc)
    _refuses(lambda: read_set001_source(doc), "same-set Settings")

    for property_name in ("TrackTemplateReaRecordType", "TurnoutID"):
        doc = make_fixture()
        Object(doc, "Other", "App::FeaturePython", "Foreign",
               **{property_name: "special-trackwork"})
        _refuses(lambda: read_set001_source(doc), "special trackwork")

    doc = make_fixture()
    doc.getObject("CuttingProfile0").SourceSelectionKey = "track_centrelines"
    _refuses(lambda: read_set001_source(doc), "hidden production source")
    doc = make_fixture()
    doc.getObject("Solid0").Shape.null = True
    _refuses(lambda: read_set001_source(doc), "invalid production shape")

    doc = make_fixture()
    reader = read_set001_source(doc)
    doc.getObject("Solid0").Shape.content += "-altered"
    _refuses(reader.verify_current, "document changed")
    doc = make_fixture()
    reader = read_set001_source(doc)
    sibling = make_fixture()
    replacement = deepcopy(sibling.getObject("Solid0"))
    replacement.Document = doc
    doc.Objects[doc.Objects.index(doc.getObject("Solid0"))] = replacement
    _refuses(reader.verify_current, "document changed")

    print("SET-001 prepared source checks passed")


if __name__ == "__main__":
    main()
