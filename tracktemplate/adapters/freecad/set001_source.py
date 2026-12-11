"""Read the bounded prepared SET-001 plain-line production sources."""

from dataclasses import dataclass, field
import hashlib
import json
import math

from tracktemplate.application.core_dependency_manifest import canonical_json
from tracktemplate.application.rea_turnout_state import (
    REA_HOSTS_PROPERTY,
    REA_INTENT_JSON_PROPERTY,
    REA_RECORD_TYPE_PROPERTY,
)


SET_ID = "SET-001"
_GENERATOR = "ModelRailwayCurveTemplate.IndependentEasements"
_ORIGIN = "10.2A8A7B15 CHAIR PERFORMANCE AND REPRESENTATION"
_STRING = "App::PropertyString"
_INTEGER = "App::PropertyInteger"
_LENGTH = "App::PropertyLength"
_AUXILIARY_ROLES = (
    ("Group", "App::DocumentObjectGroup"),
    ("ProductionSourceGroup", "App::DocumentObjectGroup"),
    ("ProductionSchedule", "Spreadsheet::Sheet"),
    ("MaterialLengthReport", "Spreadsheet::Sheet"),
)
_SPECIAL_TRACKWORK_FIELDS = (
    REA_HOSTS_PROPERTY, REA_INTENT_JSON_PROPERTY, REA_RECORD_TYPE_PROPERTY,
    "TurnoutID", "CrossoverID", "TurnoutConfigurationJSON",
    "CrossoverConfigurationJSON", "TurnoutHostIntegrationJSON",
    "CrossoverHostIntegrationJSON",
)
_JSON_FIELDS = (
    ("tracks", "TrackConfigurationJSON"),
    ("straight_routes", "StraightTrackConfigurationsJSON"),
    ("platforms", "PlatformConfigurationsJSON"),
    ("formation_board", "FormationConfigurationJSON"),
    ("sectioning", "SectionConfigurationJSON"),
    ("registration", "RegistrationConfigurationJSON"),
    ("template_joints", "TrackTemplateAssemblyConfigurationJSON"),
    ("assembly_labels", "AssemblyLabelConfigurationJSON"),
    ("production_export", "ProductionExportConfigurationJSON"),
    ("material_report", "MaterialReportConfigurationJSON"),
)
_CURVE_FIELDS = (
    ("transition", "TransitionLength", _LENGTH, 600.0),
    ("radius", "CurveRadius", _LENGTH, 600.0),
    ("angle", "TotalTurnAngle", "App::PropertyAngle", 90.0),
    ("main_width", "MainTemplateWidth", _LENGTH, 32.0),
)
_TRACK = (
    ("name", "Track 2"),
    ("side", "Outside"),
    ("alignment_mode", "Euler - match spacings"),
    ("start_spacing", 50.0),
    ("curve_spacing", 55.0),
    ("finish_spacing", 50.0),
    ("entry_transition_length", 559.410254727028),
    ("exit_transition_length", 559.410254727028),
    ("width", 32.0),
    ("create_template", True),
    ("show_centreline", True),
)
_EXPORT_FLAGS = (
    "enabled", "include_set_identifier", "include_object_role",
    "include_track_number", "include_section_number", "export_each_section",
    "create_combined_files", "overwrite_existing", "create_manifest",
    "open_output_directory", "current_template_set_only",
)
_EXPORT_FORMATS = ("dxf", "svg", "stl", "step")
_EXPORT_SELECTIONS = (
    "track_template_compound_2d", "track_template_sections_2d",
    "track_template_fixing_holes", "track_template_joints",
    "platform_plan_outline", "platform_sections_2d", "formation_perimeter",
    "formation_sections_2d", "registration_holes", "formation_matching_holes",
    "registration_joints", "track_centrelines", "platform_edges",
    "section_numbers", "other_engraving", "assembly_labels",
    "track_template_compound_3d", "track_template_sections_3d",
    "platform_body", "platform_sections_3d", "formation_body",
    "formation_sections_3d",
)
_MATERIAL_RANGES = (
    ("sheet_width", 1.0, 100000.0),
    ("sheet_length", 1.0, 100000.0),
    ("usable_edge_margin", 0.0, 10000.0),
    ("kerf_allowance", 0.0, 1000.0),
    ("material_thickness", 0.0, 1000.0),
    ("part_spacing", 0.0, 10000.0),
)
_TRACK_NAMES = ("Main Track", "Track 2")
_RECORD_LAYOUT = (
    ("Template", "TrackTemplateCompound", "CuttingProfile",
     "track_template_compound_2d", 0, "ProductionSource"),
    ("Template", "TrackTemplateCompound", "Solid",
     "track_template_compound_3d", 0, "Template"),
    ("Centreline", "TrackCentreline", "Engraving",
     "track_centrelines", 1, "Centreline"),
    ("Centreline", "TrackCentreline", "Engraving",
     "track_centrelines", 2, "Centreline"),
)


def _refuse(reason):
    raise ValueError(f"SET-001 Core Generate refused: {reason}.")


def _property(obj, name, kind):
    if name not in obj.PropertiesList or obj.getTypeIdOfProperty(name) != kind:
        _refuse(f"missing or invalid {name}")
    return getattr(obj, name)


def _text(obj, name):
    value = _property(obj, name, _STRING)
    if type(value) is not str or not value.strip() or "\x00" in value:
        _refuse(f"invalid text in {name}")
    return value


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            _refuse(f"duplicate JSON key {key}")
        result[key] = value
    return result


def _nonfinite(value):
    _refuse(f"invalid JSON number {value}")


def _json(obj, name):
    raw = _text(obj, name)
    try:
        data = json.loads(raw, object_pairs_hook=_pairs,
                          parse_constant=_nonfinite)
        canonical_json(data)
    except (ValueError, RecursionError) as error:
        raise ValueError(f"Invalid SET-001 {name}: {error}") from error
    return data


def _owned(document, obj):
    return (obj.Document is document
            and document.getObject(obj.Name) is obj)


def _settings(document):
    matching = tuple(
        obj for obj in document.Objects
        if getattr(obj, "TemplateSetID", None) == SET_ID
        and getattr(obj, "GeneratedRole", None) == "Settings"
    )
    if len(matching) != 1:
        _refuse("expected exactly one same-set Settings object")
    settings, = matching
    if (not _owned(document, settings) or settings.TypeId != "Part::Feature"
            or _text(settings, "TemplateSetID") != SET_ID
            or _text(settings, "GeneratedRole") != "Settings"
            or _text(settings, "GeneratedBy") != _GENERATOR
            or _text(settings, "GeneratorVersion") != _ORIGIN):
        _refuse("Settings provenance differs from the prepared source")
    return settings


def can_read_set001_source(document):
    """Check eligibility from one owned Settings envelope, without shapes."""
    try:
        _settings(document)
    except (AttributeError, RuntimeError, TypeError, ValueError):
        return False
    return True


def _number(value):
    if type(value) not in (int, float):
        _refuse("expected a finite numeric value")
    try:
        finite = math.isfinite(value)
    except OverflowError:
        finite = False
    if not finite:
        _refuse("expected a finite numeric value")
    return float(value)


def _fields(values, fields, name):
    if type(values) is not dict or values.keys() != fields:
        _refuse(f"incomplete or unsupported {name} fields")


def _fixture_configuration():
    """Return the accepted fixture validation anchors from frozen B15."""
    return {
        "platforms": {
            "defaults_version": 3,
            "outside_platform_preset_version": 2,
            "enabled": False,
            "name": "Platform 1",
            "arrangement": "Between two tracks",
            "track_a_index": 0,
            "track_b_index": 1,
            "outside_side": "Left of travel",
            "clearance_a": 25.0,
            "clearance_b": 25.0,
            "coverage": "Both transitions and constant curve",
            "platform_length": 500.0,
            "centre_offset": 0.0,
            "start_inset": 0.0,
            "finish_inset": 0.0,
            "entry_end_style": "Tapered",
            "exit_end_style": "Tapered",
            "match_end_profiles": True,
            "entry_taper_length": 100.0,
            "exit_taper_length": 100.0,
            "vertical_end_ramps": True,
            "entry_ramp_length": 100.0,
            "exit_ramp_length": 100.0,
            "ramp_end_height": 1.0,
            "platform_width": 100.0,
            "required_clearance": 20.0,
            "check_clearance": True,
            "create_edges": True,
            "show_edges": True,
            "body_output": "3D platform solid",
            "platform_height": 15.0,
            "show_body": True,
            "export_stl": False,
        },
        "formation_board": {
            "enabled": False,
            "include_track_templates": True,
            "include_platform": True,
            "outer_margin": 10.0,
            "minimum_neck_width": 20.0,
            "fill_enclosed_gaps": True,
            "smooth_outline": False,
            "smoothing_tolerance": 0.25,
            "output_type": "2D outline and 3D solid",
            "board_thickness": 12.0,
            "show_outline": True,
            "show_solid": True,
            "create_track_engraving": True,
            "create_platform_engraving": True,
        },
        "sectioning": {
            "enabled": False,
            "maximum_section_length": 0.0,
            "balance_lengths": True,
            "minimum_section_length": 100.0,
            "section_track_templates": True,
            "section_platform": True,
            "section_formation": True,
            "preserve_unsplit": True,
            "number_in_travel_order": True,
        },
        "registration": {
            "joint_type": "Plain joints",
            "joint_depth": 12.0,
            "joint_width": 16.0,
            "fit_clearance": 0.20,
            "alignment_hole_diameter": 4.0,
            "alignment_hole_offset": 15.0,
        },
        "template_joints": {
            "enabled": False,
            "joint_type": "Tongue-and-socket joints",
            "joint_depth": 8.0,
            "joint_width": 10.0,
            "fit_clearance": 0.20,
            "fixing_holes_enabled": True,
            "holes_per_section": 2,
            "hole_diameter": 2.0,
            "minimum_end_clearance": 25.0,
            "matching_formation_holes": False,
            "show_hole_geometry": True,
        },
        "assembly_labels": {
            "schema_version": 1,
            "enabled": False,
            "label_format": "Automatic compact",
            "custom_format": "{SET} / {IDENTITY} / {SECTION}",
            "text_height": 3.0,
            "stroke_width": 0.30,
            "engraving_depth": 0.20,
            "edge_margin": 2.0,
            "preferred_placement": "Automatic - underside preferred",
            "include_template_set_id": True,
            "include_track_number": True,
            "include_track_name": False,
            "include_section_number": True,
            "include_travel_order_number": False,
            "include_platform_identity": True,
            "include_formation_identity": True,
        },
    }


def _fixture_values(values, expected, name):
    _fields(values, expected.keys(), name)
    for key, value in expected.items():
        observed = values[key]
        if type(value) is float:
            matches = _number(observed) == value
        else:
            matches = type(observed) is type(value) and observed == value
        if not matches:
            _refuse(f"{name}.{key} differs from the prepared fixture")


def _valid_saved_path(value):
    return (type(value) is str and len(value) <= 4096
            and not any(character in value for character in "\x00\n\r"))


def _boolean_values(values, keys, name):
    _fields(values, set(keys), name)
    if any(type(value) is not bool for value in values.values()):
        _refuse(f"invalid boolean value in {name}")


def _utility_configuration(values):
    production = values["production_export"]
    export_fields = {
        *_EXPORT_FLAGS, "formats", "selections", "output_directory",
    }
    _fields(production, export_fields, "production_export")
    output_directory = production["output_directory"]
    if (any(type(production[key]) is not bool for key in _EXPORT_FLAGS)
            or not _valid_saved_path(output_directory)
            or (production["enabled"] and not output_directory.strip())
            or not production["include_set_identifier"]
            or not production["current_template_set_only"]):
        _refuse("invalid persisted production export configuration")
    _boolean_values(production["formats"], _EXPORT_FORMATS, "export formats")
    _boolean_values(
        production["selections"], _EXPORT_SELECTIONS, "export selections",
    )
    material = values["material_report"]
    material_fields = {key for key, _, _ in _MATERIAL_RANGES}
    material_fields.add("allow_rotation")
    _fields(material, material_fields, "material_report")
    if (type(material["allow_rotation"]) is not bool or any(
        not minimum <= _number(material[key]) <= maximum
        for key, minimum, maximum in _MATERIAL_RANGES
    )):
        _refuse("invalid persisted material report configuration")
    if 2 * material["usable_edge_margin"] >= min(
        material["sheet_width"], material["sheet_length"],
    ):
        _refuse("invalid persisted material report edge margin")


def _configuration(settings):
    values = {key: _json(settings, name) for key, name in _JSON_FIELDS}
    curve = {
        key: _number(_property(settings, name, kind).Value)
        for key, name, kind, _expected in _CURVE_FIELDS
    }
    if (curve != {key: expected for key, _, _, expected in _CURVE_FIELDS}
            or _number(_property(settings, "TemplateThickness", _LENGTH).Value)
            != 1.0 or _text(settings, "TurnDirection") != "Left"):
        _refuse("curve inputs differ from the reviewed fixture")
    output_mode = _text(settings, "OutputBehaviour")
    if output_mode != "Replace all existing generated templates":
        _refuse("the recorded generation mode differs from the fixture")

    tracks = values["tracks"]
    if (type(tracks) is not list or len(tracks) != 1
            or type(tracks[0]) is not dict
            or tracks[0].keys() != {name for name, _ in _TRACK}):
        _refuse("expected the complete reviewed Track 2 configuration")
    for name, expected in _TRACK:
        actual = tracks[0][name]
        if isinstance(expected, float):
            # The accepted readback rounds these values to 12 places.
            matches = round(_number(actual), 12) == expected
        else:
            matches = type(actual) is type(expected) and actual == expected
        if not matches:
            _refuse(f"Track 2 {name} differs from the reviewed fixture")
    if values["straight_routes"] != []:
        _refuse("straight routes are outside the prepared source")
    platforms = values["platforms"]
    if (type(platforms) is not list or len(platforms) != 1
            or type(platforms[0]) is not dict):
        _refuse("expected one disabled platform configuration")
    signature = canonical_json((curve, values, output_mode))
    platform_id = platforms[0].pop("manager_id", None)
    stl_directory = platforms[0].pop("stl_directory", None)
    if (type(platform_id) is not str or not platform_id.strip()
            or len(platform_id) > 128 or not _valid_saved_path(stl_directory)):
        _refuse("missing or invalid disabled platform identity or path")
    fixture = _fixture_configuration()
    _fixture_values(platforms[0], fixture["platforms"], "platforms")
    for key in ("formation_board", "sectioning", "registration",
                "template_joints", "assembly_labels"):
        _fixture_values(values[key], fixture[key], key)
    _utility_configuration(values)
    values.pop("production_export")
    values.pop("material_report")
    return dict(values, curve=curve), signature


def _inventory(document, settings):
    sources = {}
    seen = set()
    source_roles = {layout[-1] for layout in _RECORD_LAYOUT}
    auxiliary_roles = dict(_AUXILIARY_ROLES)
    special_fields = set(_SPECIAL_TRACKWORK_FIELDS)
    members = sorted(document.Objects, key=lambda item: item.Name)
    for obj in members:
        if not special_fields.isdisjoint(obj.PropertiesList):
            _refuse("special trackwork is outside the prepared source")
        if (obj.Name in seen or not _owned(document, obj)
                or _text(obj, "TemplateSetID") != SET_ID
                or _text(obj, "GeneratedBy") != _GENERATOR
                or _text(obj, "GeneratorVersion") != _ORIGIN):
            _refuse("unexpected document member or generation origin")
        seen.add(obj.Name)
        if obj is settings:
            continue
        role = _text(obj, "GeneratedRole")
        if role in source_roles and obj.TypeId == "Part::Feature":
            sources[obj.Name] = obj
        elif auxiliary_roles.get(role) != obj.TypeId:
            _refuse(f"unsupported generated role {role}")
    if len(sources) != len(_RECORD_LAYOUT):
        _refuse("expected four distinct prepared production sources")
    return sources, tuple(members)


def _shape_signature(shape):
    if shape.isNull() or not shape.isValid():
        _refuse("missing or invalid production shape")
    placement = tuple(_number(value) for value in shape.Placement.toMatrix().A)
    if len(placement) != 16:
        _refuse("missing production shape placement")
    # Match the retained BRep check's normalization of the root placement.
    normalized = shape.copy()
    normalized.Placement = shape.Placement
    payload = normalized.copy().exportBrepToString()
    if not isinstance(payload, str) or not payload:
        _refuse("unreadable production shape")
    return placement, hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _bound_record(record, layout, sources):
    role, subtype, category, selection, track, source_role = layout
    record_id = (f"{SET_ID}|CURVE|{role}|{subtype}|{category}"
                 f"|T{track:02d}|P00|S000|F000|{selection}")
    expected = {
        "record_id": record_id, "template_set_id": SET_ID, "role": role,
        "subtype": subtype, "category": category, "selection_key": selection,
        "track_number": track, "route_id": "", "platform_number": 0,
        "section_number": 0, "feature_number": 0, "travel_order_number": 0,
        "assembly_label_derived": False, "geometry_valid": True,
        "source_binding_type": (
            "hidden-production-source" if source_role == "ProductionSource"
            else "direct"
        ),
    }
    if (type(record) is not dict or any(
        type(record.get(name)) is not type(value) or record[name] != value
        for name, value in expected.items()
    ) or _number(record.get("template_thickness")) != 1.0):
        _refuse(f"unsupported production record for {category} track {track}")
    if track and record.get("track_name") != _TRACK_NAMES[track - 1]:
        _refuse(f"missing or conflicting indexed track name for track {track}")
    source_name = record.get("source_name")
    obj = sources.pop(source_name, None) if type(source_name) is str else None
    if (obj is None or record.get("source_label") != obj.Label
            or type(obj.Label) is not str or not obj.Label.strip()):
        _refuse(f"missing, replaced or relabelled binding for {category}")
    if (_text(obj, "GeneratedRole") != source_role
            or _text(obj, "ExportSubtype") != subtype
            or _text(obj, "ExportCategory") != category
            or _text(obj, "ProductionRecordID") != record_id
            or _json(obj, "ProductionRecordIDsJSON") != [record_id]
            or getattr(obj, "RouteID", "") != ""):
        _refuse(f"generated binding differs for {category} track {track}")
    if track and _text(obj, "TrackName") != record["track_name"]:
        _refuse(f"generated track name differs for track {track}")
    for name, number in (
        ("TrackNumber", track), ("PlatformNumber", 0),
        ("SectionNumber", 0), ("FeatureNumber", 0),
    ):
        actual = _property(obj, name, _INTEGER)
        if type(actual) is not int or actual != number:
            _refuse(f"generated {name} differs for {category} track {track}")
    if (source_role == "ProductionSource"
            and (_text(obj, "SourceGeneratedRole") != role
                 or _text(obj, "SourceSelectionKey") != selection
                 or _property(obj, "AssemblyLabelDerived", "App::PropertyBool")
                 is not False)):
        _refuse("the cutting profile lacks its bound hidden production source")

    shape = obj.Shape
    signature = _shape_signature(shape)
    copied = shape.copy()
    if copied is shape or _shape_signature(copied) != signature:
        _refuse("copied production geometry differs from its recorded source")
    return dict(record, shape=copied, source_version=_ORIGIN), signature


@dataclass(frozen=True)
class Set001Source:
    """One read-only prepared source with detached shapes and stored origin."""

    records: tuple[dict, ...]
    configuration: dict
    generation_origin: str
    _document: object = field(repr=False)
    _members: tuple = field(repr=False)
    _signature: tuple = field(repr=False)

    def verify_current(self):
        """Refuse changes to the bound document and original source data."""
        current = read_set001_source(self._document)
        if (current._signature != self._signature
                or len(current._members) != len(self._members)
                or any(before is not after for before, after
                       in zip(self._members, current._members))):
            _refuse("the prepared document changed during export")


def read_set001_source(document):
    """Read the reviewed prepared plain-line source without changing it."""
    settings = _settings(document)
    configuration, signature = _configuration(settings)
    sources, members = _inventory(document, settings)
    index = _json(settings, "ProductionRecordIndexJSON")
    if (type(index) is not dict or index.get("schema_version") != 2
            or type(index["schema_version"]) is not int
            or index.get("template_set_id") != SET_ID
            or index.get("macro_version") != _ORIGIN
            or type(index.get("records")) is not list
            or len(index["records"]) != len(_RECORD_LAYOUT)):
        _refuse("incomplete prepared production record index")
    bindings = zip(index["records"], _RECORD_LAYOUT, strict=True)
    records, shapes = zip(*(
        _bound_record(record, layout, sources) for record, layout in bindings
    ), strict=True)
    return Set001Source(
        records=records,
        configuration=configuration,
        generation_origin=(
            f"Persisted generation origin: {_ORIGIN}. Stored settings and "
            "indexed shape bindings identify the prepared input. They do "
            "not attest the bytes that generated the document."
        ),
        _document=document,
        _members=members,
        _signature=(signature, canonical_json(index), shapes),
    )
