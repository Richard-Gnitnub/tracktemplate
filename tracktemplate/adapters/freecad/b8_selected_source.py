"""Read the live source of the reviewed straight Normal B8 reference."""

from dataclasses import dataclass, field
import json
from math import isclose, isfinite

from tracktemplate.adapters.freecad.rea_turnout_state import (
    read_rea_trackwork_object,
    read_rea_trackwork_objects,
)
from tracktemplate.application.b8_heel_source import REVIEWED_TOE_CHAINAGE_MM
from tracktemplate.application.b8_solid_source import B8_SOLID_TIMBER_DEPTH_MM
from tracktemplate.application.rea_turnout_state import (
    REA_HOSTS_PROPERTY,
    REA_INTENT_JSON_PROPERTY,
    ReaTrackworkIntent,
)
from tracktemplate.domain.rea_turnout import (
    B8_NORMAL_RAIL_END_PROFILE,
    ReaTurnoutSpecification,
    rea_turnout_dimensions,
)
from tracktemplate.domain.turnout import turnout_valid_toe_range


# These tags identify existing generated objects in saved documents.
_GENERATOR = "ModelRailwayCurveTemplate.IndependentEasements"
_HOST_ROLES = ("Centreline", "StraightTrackCentreline")
_CONFIGURATIONS = ("TrackConfigurationJSON", "StraightTrackConfigurationsJSON")
_LEGACY_FIELDS = (
    ("TurnoutSettings", "TurnoutConfigurationJSON", ("host_object",)),
    ("CrossoverSettings", "CrossoverConfigurationJSON",
     ("host_a_object", "host_b_object")),
)
_INTERNAL_TURNOUT_ROLES = (
    "CrossoverTurnoutASettings", "CrossoverTurnoutBSettings",
)
_INTEGRATION_ROLES = (
    "TurnoutHostIntegrationSettings", "CrossoverHostIntegrationSettings",
)
_FACING = "Facing in host travel direction"
_WIDTH_MM = 32.0
_CENTRELINE_LIFT_MM = 0.02
_POSE_TOLERANCE_MM = 1e-8
_IDENTITY_PLACEMENT = (
    1.0, 0.0, 0.0, 0.0,
    0.0, 1.0, 0.0, 0.0,
    0.0, 0.0, 1.0, 0.0,
    0.0, 0.0, 0.0, 1.0,
)


@dataclass(frozen=True)
class B8SourceSnapshot:
    """Immutable observation for comparing the same source before commit."""

    intent: ReaTrackworkIntent
    width_mm: float
    depth_mm: float
    host_length_mm: float
    host_points: tuple
    _identity: tuple
    # Keep wrappers alive so a replacement cannot reuse their Python IDs.
    _objects: tuple = field(compare=False, repr=False)


def read_selected_b8_intent(document, obj):
    """Read the one supported canonical intent without accessing geometry."""
    if (document is None or getattr(obj, "Document", None) is not document
            or document.getObject(obj.Name) is not obj):
        raise ValueError("Select a current B8 record in the source document.")
    intent = read_rea_trackwork_object(obj)
    if (
        intent.entity_kind != "turnout"
        or intent.source_specification != ReaTurnoutSpecification("B", 8.0)
        or intent.rail_end_profile != B8_NORMAL_RAIL_END_PROFILE
        or intent.exit_sleeper_profile is not None
        or intent.handing != "Left-hand"
        or intent.orientation != _FACING
        or intent.reference_chainage_mm != REVIEWED_TOE_CHAINAGE_MM
    ):
        raise ValueError(
            "Select a left-hand facing Normal B8 at the reviewed 1500 mm toe."
        )
    if any(hasattr(obj, name) for name in ("TurnoutID", "CrossoverID")):
        raise ValueError("The selected B8 has conflicting legacy identity.")
    return intent


def _number(value):
    value = getattr(value, "Value", value)
    if type(value) not in (int, float):
        raise ValueError("The B8 source requires finite numeric values.")
    try:
        result = float(value)
    except OverflowError as error:
        raise ValueError(
            "The B8 source requires finite numeric values."
        ) from error
    if not isfinite(result):
        raise ValueError("The B8 source requires finite numeric values.")
    return result


def _pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError(f"Duplicate B8 source field: {key}.")
        result[key] = value
    return result


def _invalid_constant(value):
    raise ValueError(f"Invalid B8 source constant: {value}.")


def _decode(text):
    if not isinstance(text, str):
        raise ValueError("B8 source settings require JSON text.")
    return json.loads(
        text, object_pairs_hook=_pairs, parse_constant=_invalid_constant,
    )


def _host_settings(document, host, intent):
    route_id = getattr(host, "RouteID", "")
    track = getattr(host, "TrackNumber", None)
    if (not isinstance(route_id, str) or type(track) is not int or track < 1
            or host.TypeId != "Part::Feature"
            or getattr(host, "GeneratedBy", None) != _GENERATOR
            or getattr(host, "GeneratedRole", None) not in _HOST_ROLES
            or document.getObject(host.Name) is not host):
        raise ValueError("Select the reviewed generated B8 centreline.")
    settings = tuple(
        candidate for candidate in document.Objects
        if getattr(candidate, "GeneratedRole", None) == "Settings"
        and getattr(candidate, "TemplateSetID", None) == intent.template_set_id
    )
    if (len(settings) != 1
            or getattr(settings[0], "GeneratedBy", None) != _GENERATOR
            or settings[0].Document is not document
            or document.getObject(settings[0].Name) is not settings[0]):
        raise ValueError("B8 requires unique generated settings for its host.")
    settings, = settings
    raw_configs = tuple(
        getattr(settings, name, None) for name in _CONFIGURATIONS
    )
    tracks, routes = map(_decode, raw_configs)
    if any(
        type(rows) is not list or any(type(row) is not dict for row in rows)
        for rows in (tracks, routes)
    ):
        raise ValueError("The B8 host configuration lists are invalid.")
    numbers = tuple(
        _number(getattr(settings, name, None)) for name in (
            "TransitionLength", "CurveRadius", "TotalTurnAngle",
            "MainTemplateWidth", "TemplateThickness",
        )
    )
    width, depth = numbers[-2:]
    if min(width, depth) <= 0.0:
        raise ValueError("The host settings require positive width and depth.")
    if route_id:
        matching = [row for row in routes if row.get("manager_id") == route_id]
        if len(matching) != 1:
            raise ValueError(
                "The B8 host's straight route is missing or ambiguous."
            )
        width = _number(matching[0].get("template_width"))
        depth = _number(matching[0].get("template_thickness"))
    elif track > 1:
        if track - 2 >= len(tracks):
            raise ValueError("The B8 host track configuration is missing.")
        width = _number(tracks[track - 2].get("width"))
    if (width, depth) != (_WIDTH_MM, B8_SOLID_TIMBER_DEPTH_MM):
        raise ValueError("B8 requires the reviewed 32 mm width and 2 mm depth.")
    return settings, width, depth, (route_id, track, raw_configs, numbers)


def _point(point):
    return tuple(_number(value) for value in (point.x, point.y, point.z))


def _close_mm(left, right):
    return isclose(left, right, rel_tol=0.0, abs_tol=_POSE_TOLERANCE_MM)


def _host_points(host, depth):
    import Part

    poses = (host.Placement, host.getGlobalPlacement())
    if any(tuple(pose.toMatrix().A) != _IDENTITY_PLACEMENT for pose in poses):
        raise ValueError("B8 requires an untransformed host placement.")
    wire = host.Shape
    if (wire.ShapeType != "Wire" or wire.isNull() or not wire.isValid()
            or wire.isClosed()):
        raise ValueError("B8 requires one open straight centreline wire.")
    points = tuple(_point(vertex.Point) for vertex in wire.OrderedVertexes)
    if len(points) < 2:
        raise ValueError("The B8 host requires at least two ordered vertices.")
    x, y, z = points[0]
    if (
        x != 0.0 or y != 0.0
        or not any(_close_mm(z, plane) for plane in
                   (0.0, depth + _CENTRELINE_LIFT_MM))
        or any(y != 0.0 or height != z for _, y, height in points)
    ):
        raise ValueError("The B8 host origin or frame differs from review.")
    edges = tuple(wire.OrderedEdges)
    if len(edges) != len(points) - 1 or len(wire.Edges) != len(edges):
        raise ValueError("The B8 host wire has an unexpected edge inventory.")
    for edge, first, last in zip(edges, points[:-1], points[1:], strict=True):
        ends = tuple(_point(vertex.Point) for vertex in edge.Vertexes)
        if (
            not isinstance(edge.Curve, Part.Line)
            or ends not in ((first, last), (last, first))
            or last[0] - first[0] <= _POSE_TOLERANCE_MM
            or not _close_mm(_number(edge.Length), last[0] - first[0])
        ):
            raise ValueError("B8 requires a continuous straight host along +X.")
    return points


def _legacy_hosts(document, obj, property_name, fields):
    data = _decode(getattr(obj, property_name, None))
    set_id = getattr(obj, "TemplateSetID", None)
    if (
        type(data) is not dict
        or getattr(obj, "GeneratedBy", None) != _GENERATOR
        or type(set_id) is not str or not set_id
        or data.get("template_set_id") != set_id
        or document.getObject(obj.Name) is not obj
        or any(
            not isinstance(data.get(name), str) or not data[name]
            for name in fields
        )
    ):
        raise ValueError("The B8 source has ambiguous legacy occupancy.")
    names = tuple(data[name] for name in fields)
    for name in names:
        host = document.getObject(name)
        if (
            host is None or host.Document is not document
            or getattr(host, "GeneratedBy", None) != _GENERATOR
            or getattr(host, "GeneratedRole", None) not in _HOST_ROLES
            or getattr(host, "TemplateSetID", None) != set_id
        ):
            raise ValueError("Ambiguous legacy host ownership in B8 source.")
    return names


def _check_occupancy(document, selected, intent):
    host_name, = intent.host_names
    for obj, other in read_rea_trackwork_objects(document):
        if obj is not selected and host_name in other.host_names:
            raise ValueError("B8 host has other turnout or crossover records.")
    for obj in document.Objects:
        role = getattr(obj, "GeneratedRole", None)
        if role in _INTEGRATION_ROLES:
            set_id = getattr(obj, "TemplateSetID", None)
            if (not isinstance(set_id, str) or not set_id
                    or getattr(obj, "GeneratedBy", None) != _GENERATOR
                    or set_id == intent.template_set_id):
                raise ValueError("B8 host has an unsupported legacy integration.")
        if role in _INTERNAL_TURNOUT_ROLES:
            internal = "CrossoverInternalTurnoutConfigurationJSON"
            names = _legacy_hosts(document, obj, internal, ("host_object",))
            outer = _decode(getattr(obj, "CrossoverConfigurationJSON", None))
            side = "a" if role == _INTERNAL_TURNOUT_ROLES[0] else "b"
            other = "b" if side == "a" else "a"
            if (
                type(outer) is not dict
                or outer.get(f"host_{side}_object") != names[0]
                or outer.get(f"host_{other}_object") != ""
            ):
                raise ValueError("Ambiguous B8 legacy crossover leg.")
            if host_name in names:
                raise ValueError("The B8 host has a legacy crossover leg.")
            continue
        for legacy_role, property_name, fields in _LEGACY_FIELDS:
            if role != legacy_role and not hasattr(obj, property_name):
                continue
            names = _legacy_hosts(document, obj, property_name, fields)
            if host_name in names:
                raise ValueError("B8 host has a legacy turnout or crossover.")


def snapshot_b8_source(document, obj):
    """Verify the live source against the fixed, reviewed reference inputs."""
    intent = read_selected_b8_intent(document, obj)
    host, = getattr(obj, REA_HOSTS_PROPERTY)
    settings, width, depth, configurations = _host_settings(
        document, host, intent,
    )
    points = _host_points(host, depth)
    length = points[-1][0] - points[0][0]
    dimensions = rea_turnout_dimensions(intent.source_specification)
    lower, upper = turnout_valid_toe_range(
        length, dimensions, intent.orientation,
    )
    if not lower <= intent.reference_chainage_mm <= upper:
        raise ValueError("The B8 host is too short for the reviewed turnout.")
    _check_occupancy(document, obj, intent)
    owners = (document, obj, host, settings)
    identity = (
        tuple(id(owner) for owner in owners),
        getattr(obj, REA_INTENT_JSON_PROPERTY),
        host.Name, host.GeneratedRole, settings.Name, configurations,
    )
    return B8SourceSnapshot(
        intent, width, depth, length, points, identity, owners,
    )
