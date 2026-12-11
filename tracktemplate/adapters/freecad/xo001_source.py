"""Read the reviewed legacy XO-001 outline and solid from one document."""

from dataclasses import dataclass, field
from hashlib import sha256
import json
from math import atan2, hypot, isfinite, pi

from tracktemplate.application.rea_turnout_state import (
    REA_HOSTS_PROPERTY,
    REA_INTENT_JSON_PROPERTY,
    REA_RECORD_TYPE_PROPERTY,
)
from tracktemplate.domain.alignment import (
    alignment_station_data,
    interpolate_alignment_station,
)


SET_ID = "SET-001"
CROSSOVER_ID = "XO-001"
_SUBTYPE = "TrackTemplateCrossoverIntegrated"
_ROUTE = "Integrated managed crossover"
_GENERATOR = "ModelRailwayCurveTemplate.IndependentEasements"
_BASE_VERSION = "10.2A8A7B14 WHOLE WORKFLOW BENCHMARK AND TEMPLOT STYLE 2D CHAIRS"
_VERSION_NUMBER = "10.2A8A7B15"
_SOURCE_VERSION = _VERSION_NUMBER + " CHAIR PERFORMANCE AND REPRESENTATION"
_CHAINAGE = 746.298
_SECTION_LENGTH = 816.1229618356451
# Both retained PR #174 native and GUI copies have these integration identities.
_B4_SIGNATURE = "9ae269b05624df83a3b789986b10c301f7423f3ff92f2adf9b11c65d9927f51d"
_INTEGRATION_SIGNATURE = "ef4ef4677898ba956382baaefcbbbcb77b941750af91124afb22c00be575b0d6"
_B4_STATUS = "Automatic timbering resolved — no production conflicts detected"
_INTEGRATION_STATUS = "Integrated with host templates — chair validation outstanding"
_OUTLINE = "CrossoverIntegratedHostOutline"
_SOLID = "CrossoverIntegratedHostTemplate"
_MEMBERS = (
    ("RailwayCrossoverHostIntegration_XO_001", "CrossoverHostIntegrationGroup",
     "App::DocumentObjectGroup"),
    ("RailwayCrossoverHostIntegrationSettings_XO_001",
     "CrossoverHostIntegrationSettings", "Part::Feature"),
    ("RailwayCrossoverIntegratedDisplay_XO_001", "CrossoverIntegratedHostDisplay",
     "Part::Feature"),
    ("RailwayCrossoverIntegratedTemplate_XO_001", _SOLID, "Part::Feature"),
    ("RailwayCrossoverIntegratedOutline_XO_001", _OUTLINE, "Part::Feature"),
    ("RailwayCrossoverIntegratedTimbering_XO_001",
     "CrossoverIntegratedResolvedTimberGeometry", "Part::Feature"),
)
_RECORDS = (
    (_SOLID, "Solid", "track_template_compound_3d", ("stl", "step")),
    (_OUTLINE, "CuttingProfile", "track_template_compound_2d", ("dxf", "svg")),
)
_HOSTS = (
    ("RailwayTrackCentreline_00", 1, "Main Track"),
    ("RailwayTrackCentreline_01", 2, "Track 2"),
)
_REPLACED_RECORD_IDS = (
    "SET-001|CURVE|Template|TrackTemplateCompound|CuttingProfile|T00|P00|S000|F000|"
    "track_template_compound_2d",
    "SET-001|CURVE|Template|TrackTemplateCompound|Solid|T00|P00|S000|F000|"
    "track_template_compound_3d",
    "SET-001|XO-001|CrossoverPlanOutline|TrackTemplateCrossover|CuttingProfile|"
    "T00|P00|S000|F001|track_template_compound_2d",
    "SET-001|XO-001|CrossoverTemplate|TrackTemplateCrossover|Solid|T00|P00|S000|F001|"
    "track_template_compound_3d",
)
_VISIBILITY_MEMBERS = (
    ("source_visibility", (("RailwayCurveTemplate", "Template"),), _BASE_VERSION),
    ("crossover_visibility", (
        ("CrossoverB4Timbering_XO_001", "CrossoverHybridResolvedTimberGeometry"),
        ("RailwayCrossoverPlanOutline_XO_001", "CrossoverPlanOutline"),
        ("RailwayCrossoverTemplate_XO_001", "CrossoverTemplate"),
    ), _SOURCE_VERSION),
)
_REA_FIELDS = (REA_RECORD_TYPE_PROPERTY, REA_INTENT_JSON_PROPERTY, REA_HOSTS_PROPERTY)


def _refuse(reason):
    raise ValueError(f"XO-001 Selected Export refused: {reason}.")


def _property(obj, name, kind):
    if name not in obj.PropertiesList or obj.getTypeIdOfProperty(name) != kind:
        _refuse(f"missing or invalid {name}")
    return getattr(obj, name)


def _properties(obj, **expected):
    kinds = {str: "String", int: "Integer", bool: "Bool"}
    for name, value in expected.items():
        actual = _property(obj, name, "App::Property" + kinds[type(value)])
        if type(actual) is not type(value) or actual != value:
            _refuse(f"unexpected {name}")
    return obj


def _number(value):
    if type(value) not in (int, float):
        _refuse("expected a finite number")
    try:
        finite = isfinite(value)
    except OverflowError:
        finite = False
    if not finite:
        _refuse("expected a finite number")
    return float(value)


def _canonical(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _unique_keys(pairs):
    values = {}
    for key, value in pairs:
        if key in values:
            _refuse(f"duplicate JSON key {key}")
        values[key] = value
    return values


def _decode(raw, name):
    if type(raw) is not str:
        _refuse(f"invalid {name}")
    try:
        data = json.loads(raw, object_pairs_hook=_unique_keys)
        _canonical(data)
    except (ValueError, RecursionError) as error:
        raise ValueError(f"Invalid XO-001 {name}: {error}") from error
    return data


def _json(obj, name):
    return _decode(_property(obj, name, "App::PropertyString"), name)


def _fields(data, **expected):
    if type(data) is not dict:
        _refuse("invalid persisted configuration or production record")
    for key, value in expected.items():
        actual = data.get(key)
        if type(actual) is not type(value) or actual != value:
            _refuse(f"unexpected persisted {key}")
    return data


def _owned(document, obj, kind):
    if (obj is None or obj.Document is not document
            or document.getObject(obj.Name) is not obj or obj.TypeId != kind):
        _refuse("the expected source object is absent or replaced")
    return obj


def _generated(document, obj, role, kind="Part::Feature", version=_SOURCE_VERSION):
    return _properties(
        _owned(document, obj, kind), TemplateSetID=SET_ID, GeneratedRole=role,
        GeneratedBy=_GENERATOR, GeneratorVersion=version,
    )


def _outline(document, obj):
    _generated(document, obj, _OUTLINE)
    return _properties(
        obj, CrossoverID=CROSSOVER_ID, RouteID=CROSSOVER_ID, RouteName=_ROUTE,
        ExportSubtype=_SUBTYPE, ExportCategory="CuttingProfile",
        CrossoverHostIntegrationActive=True, CrossoverProductionReady=False,
    )


def can_read_xo001_source(document, selected_object):
    """Check the selected object envelope without reading shapes or JSON."""
    try:
        _outline(document, selected_object)
    except (AttributeError, RuntimeError, TypeError, ValueError):
        return False
    return True


def _shape_signature(shape):
    if shape.isNull() or not shape.isValid():
        _refuse("missing or invalid production shape")
    pose = tuple(_number(value) for value in shape.Placement.toMatrix().A)
    if len(pose) != 16:
        _refuse("missing production shape placement")
    # Match retained BRep comparison by normalising the root placement on a copy.
    copy = shape.copy()
    if copy is shape:
        _refuse("the production shape could not be detached")
    copy.Placement = shape.Placement
    payload = copy.copy().exportBrepToString()
    if type(payload) is not str or not payload:
        _refuse("unreadable production shape")
    return pose, sha256(payload.encode("utf-8")).hexdigest()


def _unwrap(angle, reference):
    """Preserve the B15 heading branch on either side of pi."""
    while angle - reference > pi:
        angle -= 2.0 * pi
    while angle - reference < -pi:
        angle += 2.0 * pi
    return angle


def _host_station_data(shape):
    """Use the preferred B15 wire sampling for the two prepared centrelines."""
    wires = shape.Wires
    if len(wires) != 1:
        _refuse("expected one wire for the prepared host centreline")
    points = []
    for point in wires[0].discretize(Distance=2.0):
        x, y = _number(point.x), _number(point.y)
        if not points or hypot(x - points[-1][0], y - points[-1][1]) > 1.0e-7:
            points.append((x, y))
    if len(points) < 2:
        _refuse("the prepared host centreline has too few distinct points")

    # Cleaning removes all spans below the B15 heading tolerance.
    segments = []
    for before, after in zip(points, points[1:]):
        angle = atan2(after[1] - before[1], after[0] - before[0])
        if segments:
            angle = _unwrap(angle, segments[-1])
        segments.append(angle)
    headings = [segments[0]]
    headings.extend(0.5 * (before + _unwrap(after, before))
                    for before, after in zip(segments, segments[1:]))
    headings.append(segments[-1])
    return alignment_station_data({"points": points, "headings": headings})


def _integration_digest(document, config, integration):
    """Recompute the B15 host-integration identity from the live host wires."""
    alignment = []
    for side in ("a", "b"):
        name = config[f"host_{side}_object"]
        data = _host_station_data(document.getObject(name).Shape)
        interval = config.get(f"host_{side}_station_interval")
        if type(interval) is not list or len(interval) != 2:
            _refuse("missing prepared host replacement interval")
        first, last = map(_number, interval)
        samples = []
        for station in (first, 0.5 * (first + last), last):
            result = interpolate_alignment_station(data, station)
            x, y = result.point
            samples.append([round(x, 6), round(y, 6), round(result.heading, 9)])
        alignment.append({
            "side": side, "host": name, "total": round(_number(data["total"]), 6),
            "interval": [round(first, 6), round(last, 6)], "samples": samples,
        })
    payload = {
        "schema_version": integration["schema_version"],
        "crossover_id": config["crossover_id"],
        "b4_signature": config["b4_result"]["resolution_signature"],
        "alignment_signature": sha256(_canonical(alignment).encode("utf-8")).hexdigest(),
        "source_record_ids": sorted(integration["source_record_ids"]),
        "section_number": integration["section_number"],
    }
    return sha256(_canonical(payload).encode("utf-8")).hexdigest()


def _check_visibility_members(document, integration):
    """Keep the saved references to replaced objects required for integration."""
    for key, members, version in _VISIBILITY_MEMBERS:
        visibility = integration.get(key)
        if type(visibility) is not dict or visibility.keys() != {name for name, _ in members}:
            _refuse(f"missing or conflicting {key} references")
        for name, role in members:
            if visibility[name] is not None and type(visibility[name]) is not bool:
                _refuse(f"invalid {key} value")
            obj = _generated(document, document.getObject(name), role, version=version)
            if key == "crossover_visibility":
                _properties(obj, CrossoverID=CROSSOVER_ID)


def _integration_envelope(obj, config):
    _properties(
        obj, CrossoverID=CROSSOVER_ID, CrossoverHostA=_HOSTS[0][0],
        CrossoverHostB=_HOSTS[1][0], CrossoverB4Status=_B4_STATUS,
        CrossoverB4Signature=_B4_SIGNATURE, CrossoverB4UnresolvedCount=0,
        CrossoverHostIntegrationStatus=_INTEGRATION_STATUS,
        CrossoverHostIntegrationSignature=_INTEGRATION_SIGNATURE,
        CrossoverHostIntegrationActive=True, CrossoverProductionReady=False,
        CrossoverIntegratedObjectCount=len(_MEMBERS),
    )
    if (_number(_property(obj, "CrossoverReferenceChainage", "App::PropertyLength").Value)
            != _CHAINAGE
            or _property(obj, "CrossoverConfigurationJSON", "App::PropertyString") != config):
        _refuse("the persisted crossover configuration does not agree")


def _configuration(settings):
    name = "CrossoverConfigurationJSON"
    stored = _property(settings, name, "App::PropertyString")
    config = _fields(
        _decode(stored, name), schema_version=1,
        macro_version=_VERSION_NUMBER, crossover_id=CROSSOVER_ID,
        template_set_id=SET_ID, size="REA C10 natural",
        output_mode="A8A6A geometry module", arrangement="Facing crossover",
        handing="Right-hand", host_a_object=_HOSTS[0][0], host_b_object=_HOSTS[1][0],
        b4_status=_B4_STATUS, b4_signature=_B4_SIGNATURE,
        integration_schema_version=1, integration_active=True,
        integration_status=_INTEGRATION_STATUS, integration_signature=_INTEGRATION_SIGNATURE,
        production_ready=False, host_integration_allowed=True,
    )
    for key, expected in (
        ("toe_chainage_a", _CHAINAGE), ("track_gauge", 16.5),
        ("flangeway", 1.0), ("template_thickness", 1.0),
        ("overall_crossover_length", _SECTION_LENGTH),
    ):
        if _number(config.get(key)) != expected:
            _refuse(f"the reviewed crossover {key} differs")
    _fields(
        config.get("b4_result"), applied=True, timber_resolution_complete=True,
        status=_B4_STATUS, resolution_signature=_B4_SIGNATURE,
        unresolved_count=0, remaining_production_conflicts=0,
        remaining_production_critical_conflicts=0,
    )
    _fields(
        config.get("b4_summary"), timber_resolution_complete=True, unresolved_count=0,
        remaining_production_conflicts=0, remaining_production_critical_conflicts=0,
    )
    integration = _fields(
        config.get("integration_result"), schema_version=1, macro_version=_VERSION_NUMBER,
        signature=_INTEGRATION_SIGNATURE, b4_signature=_B4_SIGNATURE, sectioned=False,
        crossover_id=CROSSOVER_ID, template_set_id=SET_ID, status=_INTEGRATION_STATUS,
        section_number=0, integration_object_names=[name for name, _, _ in _MEMBERS],
        source_record_ids=list(_REPLACED_RECORD_IDS),
    )
    return stored, config, integration


def _one(members, role):
    candidates = [obj for obj in members if getattr(obj, "GeneratedRole", None) == role]
    if len(candidates) != 1:
        _refuse(f"expected one {role} object")
    return candidates[0]


def _check_members(document, members, selected_object):
    settings = _generated(document, _one(members, "Settings"), "Settings",
                          version=_BASE_VERSION)
    crossover = _generated(document, _one(members, "CrossoverSettings"), "CrossoverSettings")
    stored_config, config, integration = _configuration(crossover)
    _integration_envelope(crossover, stored_config)
    integration_identity = _canonical(integration)
    sources = {}
    stored_integration = None
    for name, role, kind in _MEMBERS:
        obj = _generated(document, _one(members, role), role, kind=kind)
        _integration_envelope(obj, stored_config)
        integration_property = "CrossoverHostIntegrationJSON"
        stored = _property(obj, integration_property, "App::PropertyString")
        if stored_integration is None:
            if _canonical(_decode(stored, integration_property)) != integration_identity:
                _refuse("the persisted host integration does not agree")
            stored_integration = stored
        if obj.Name != name or stored != stored_integration:
            _refuse(f"the {role} integration identity does not agree")
        sources[role] = obj
    if sources[_OUTLINE] is not selected_object:
        _refuse("select the reviewed XO-001 cutting outline")
    hosts = []
    for name, number, label in _HOSTS:
        host = _generated(document, document.getObject(name), "Centreline", version=_BASE_VERSION)
        _properties(host, TrackNumber=number, TrackName=label)
        hosts.append(_shape_signature(host.Shape))
    _check_visibility_members(document, integration)
    if _integration_digest(document, config, integration) != integration["signature"]:
        _refuse("the live host alignment differs from the prepared integration")
    return settings, sources, (stored_config, integration_identity, tuple(hosts))


def _source_objects(document, selected_object):
    _outline(document, selected_object)
    members = tuple(sorted(document.Objects, key=lambda obj: obj.Name))
    if len({obj.Name for obj in members}) != len(members) or any(
        obj.Document is not document or document.getObject(obj.Name) is not obj
        for obj in members
    ):
        _refuse("the document contains ambiguous source objects")
    if any(not set(_REA_FIELDS).isdisjoint(obj.PropertiesList) for obj in members):
        _refuse("REA source records are outside the reviewed export")
    if any(getattr(obj, "CrossoverID", "") not in ("", CROSSOVER_ID) for obj in members):
        _refuse("other crossover identities are outside the reviewed export")
    return members


def _bound_record(record, obj, layout):
    role, category, selection, formats = layout
    identity = f"{SET_ID}|{CROSSOVER_ID}|{role}|{_SUBTYPE}|{category}|T00|P00|S000|F001|{selection}"
    _fields(
        record, record_id=identity, template_set_id=SET_ID, route_id=CROSSOVER_ID,
        route_name=_ROUTE, role=role, subtype=_SUBTYPE, category=category,
        selection_key=selection, source_binding_type="direct", source_name=obj.Name,
        source_label=obj.Label, track_number=0, platform_number=0, section_number=0,
        travel_order_number=0, feature_number=1, geometry_valid=True,
        supported_formats=list(formats), track_name="Integrated crossover assembly",
        assembly_label_derived=False,
    )
    if (type(obj.Label) is not str or not obj.Label.strip()
            or _number(record.get("template_thickness")) != 1.0
            or _number(record.get("section_length")) != _SECTION_LENGTH):
        _refuse(f"invalid production data for {role}")
    _properties(
        obj, RouteID=CROSSOVER_ID, RouteName=_ROUTE, ExportSubtype=_SUBTYPE,
        ExportCategory=category, ProductionRecordID=identity,
        TrackName="Integrated crossover assembly", TrackNumber=0, PlatformNumber=0,
        PlatformName="", SectionNumber=0, TravelOrderNumber=0, FeatureNumber=1,
    )
    if (_json(obj, "ProductionRecordIDsJSON") != [identity]
            or _number(_property(obj, "SectionLength", "App::PropertyLength").Value)
            != _SECTION_LENGTH):
        _refuse(f"conflicting stored binding for {role}")
    shape = obj.Shape
    signature = _shape_signature(shape)
    copied = shape.copy()
    if copied is shape or _shape_signature(copied) != signature:
        _refuse(f"copied production geometry differs for {role}")
    return dict(record, shape=copied, source_version=_SOURCE_VERSION), signature


@dataclass(frozen=True)
class Xo001Source:
    """One prepared pair of detached shapes and an operation source snapshot."""

    records: tuple[dict, ...]
    _document: object = field(repr=False)
    _selected: object = field(repr=False)
    _members: tuple = field(repr=False)
    _signature: tuple = field(repr=False)

    def verify_current(self):
        """Refuse changes to the original document, indexed data or geometry."""
        current = read_xo001_source(self._document, self._selected)
        if (current._signature != self._signature
                or len(current._members) != len(self._members)
                or any(old is not new for old, new in zip(self._members, current._members))):
            _refuse("the prepared source changed during export")
        for confirmed, live in zip(self.records, current.records, strict=True):
            metadata = {key: value for key, value in confirmed.items() if key != "shape"}
            readback = {key: value for key, value in live.items() if key != "shape"}
            if _canonical(metadata) != _canonical(readback):
                _refuse("the detached export metadata changed")
        if tuple(_shape_signature(record["shape"]) for record in self.records) != self._signature[-1]:
            _refuse("the detached export geometry changed")


def read_xo001_source(document, selected_object):
    """Bind the selected integrated profile to its indexed same-crossover solid."""
    members = _source_objects(document, selected_object)
    settings, sources, config = _check_members(document, members, selected_object)
    index = _fields(
        _json(settings, "ProductionRecordIndexJSON"), schema_version=2,
        macro_version=_SOURCE_VERSION, template_set_id=SET_ID,
    )
    raw = index.get("records")
    if type(raw) is not list or len(raw) != 7 or any(type(item) is not dict for item in raw):
        _refuse("incomplete prepared production index")
    pair = [
        item for item in raw
        if item.get("subtype") == _SUBTYPE or item.get("role") in (_SOLID, _OUTLINE)
    ]
    if len(pair) != 2:
        _refuse("expected one indexed cutting profile and one indexed solid")
    records, shapes = zip(*(
        _bound_record(record, sources[layout[0]], layout)
        for record, layout in zip(pair, _RECORDS, strict=True)
    ), strict=True)
    names = {record["source_name"] for record in records}
    identities = {record["record_id"] for record in records}
    if any(item.get("source_name") in names or item.get("record_id") in identities
           for item in raw if not any(item is member for member in pair)):
        _refuse("ambiguous integrated production bindings")
    return Xo001Source(
        records, document, selected_object, members, (*config, _canonical(index), shapes),
    )
