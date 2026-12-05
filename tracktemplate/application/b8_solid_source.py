"""Read a reviewed rail and timber plan for the saved 98-chair B8."""

from hashlib import sha256
from math import cos, dist, isfinite, radians, sin
from pathlib import Path

from tracktemplate.application.b8_heel_source import _read_reviewed_model_bytes
from tracktemplate.application.chair_catalogue import _json, _read


CHECKPOINT_BYTES = 17_230_682
CHECKPOINT_SHA256 = (
    "e78d8107097dd134c4acd16adb6afba0f602f51c46d85c05e4e1485f9bb3f8d8"
)
CHECKPOINT_OBJECT_COUNT = 136
CHECKPOINT_CHAIR_COUNT = 98
_RAIL_ROLES = (
    "main-side stock rail", "turnout-side stock rail",
    "straight switch and closure rail", "curved switch and closure rail",
    "main-side wing rail", "turnout-side wing rail",
    "main-side check rail", "turnout-side check rail", "vee point rail",
    "vee splice rail",
)
_SECTION_MATCH_MM = 1e-8


def verify_b8_solid_checkpoint(path):
    """Require the exact independently verified model before editing a copy."""
    _read_reviewed_model_bytes(
        path, CHECKPOINT_BYTES, CHECKPOINT_SHA256, "98-chair B8 checkpoint",
    )


def _finite(value):
    return type(value) in (float, int) and isfinite(value)


def _point(values, length):
    return (isinstance(values, list) and len(values) == length
            and all(_finite(value) for value in values))


def _ring(points):
    return (isinstance(points, list) and len(points) >= 3
            and all(_point(point, 3) for point in points)
            and len({tuple(point) for point in points}) == len(points))


def _same_ring(left, right):
    return len(left) == len(right) and all(
        dist(a, b) <= _SECTION_MATCH_MM for a, b in zip(left, right, strict=True)
    )


def _valid_faceted_span(span, rings):
    vertices, faces = span["vertices_mm"], span["faces"]
    if (len(rings) != 2 or not isinstance(rings[0], list)
            or not all(_point(point, 3) for point in rings[0])
            or not _ring(rings[1]) or len(rings[0]) != len(rings[1])
            or not _ring(vertices) or not isinstance(faces, list) or len(faces) < 4):
        return False
    available = {tuple(point) for point in vertices}
    if any(tuple(point) not in available for ring in rings for point in ring):
        return False
    return all(isinstance(face, list) and len(face) == 3
               and all(type(index) is int and 0 <= index < len(vertices) for index in face)
               and len(set(face)) == 3 for face in faces)


def _valid_span(span):
    rings = span["sections_mm"]
    kind = span["kind"]
    if not isinstance(rings, list) or len(rings) < 2:
        return False
    if kind == "faceted":
        return _valid_faceted_span(span, rings)
    if not all(_ring(ring) and len(ring) == len(rings[0]) for ring in rings):
        return False
    if kind == "ruled":
        return True
    if len(rings) != 2:
        return False
    if kind == "arc":
        angle = span["angle_degrees"]
        centre = span["center_mm"]
        if not _point(centre, 3) or not _finite(angle) or not 0 < abs(angle) < 180:
            return False
        centre_x, centre_y, _ = centre
        cosine, sine = cos(radians(angle)), sin(radians(angle))
        rotated = [
            (centre_x + (x - centre_x) * cosine - (y - centre_y) * sine,
             centre_y + (x - centre_x) * sine + (y - centre_y) * cosine, z)
            for x, y, z in rings[0]
        ]
        return _same_ring(rotated, rings[1])
    if kind == "line":
        start, finish = rings
        offset = tuple(b - a for a, b in zip(start[0], finish[0], strict=True))
        shifted = [tuple(a + b for a, b in zip(point, offset, strict=True))
                   for point in start]
        return dist(offset, (0, 0, 0)) > _SECTION_MATCH_MM and _same_ring(shifted, finish)
    return False


def _check_rail(rail):
    spans = rail["spans"]
    if not isinstance(spans, list) or not spans or not all(map(_valid_span, spans)):
        raise ValueError(f"Invalid B8 rail spans at {rail['id']}.")
    for previous, following in zip(spans, spans[1:]):
        if not _same_ring(previous["sections_mm"][-1], following["sections_mm"][0]):
            raise ValueError(f"B8 rail spans do not share a section at {rail['id']}.")


def _check_timber(timber):
    points = timber["outline_world_mm"]
    volume = timber["expected_volume_mm3"]
    if (not isinstance(points, list) or len(points) != 19
            or not all(_point(point, 2) for point in points)
            or points[0] != points[-1]
            or len({tuple(point) for point in points[:-1]}) != 18
            or timber["top_z_mm"] != 0 or timber["bottom_z_mm"] != -2
            or not _finite(volume) or volume <= 0):
        raise ValueError(f"Invalid B8 timber outline at {timber['timber_id']}.")


def read_b8_solid_plan(path, reviewed_sha256):
    """Keep the exact reviewed plan and reject stale or incomplete inputs."""
    data = _read(Path(path).absolute())
    if sha256(data).hexdigest() != reviewed_sha256:
        raise ValueError("The reviewed B8 solid fit plan has changed.")
    plan = _json(data)
    if (plan["status"] != "PASS_OFFLINE_B8_SOLID_FIT"
            or plan["checkpoint_sha256"] != CHECKPOINT_SHA256):
        raise ValueError("The B8 solid fit plan is incomplete or has a different baseline.")
    rails = plan["rail_pieces"]
    timbers = plan["timbers"]
    if ({rail["role"] for rail in rails} != set(_RAIL_ROLES)
            or len({rail["id"] for rail in rails}) != len(rails)
            or len(timbers) != 32 or len({row["timber_id"] for row in timbers}) != 32):
        raise ValueError("The B8 plan lacks the reviewed rails and timbers.")
    for rail in rails:
        volume = rail["expected_volume_mm3"]
        if not _finite(volume) or volume <= 0:
            raise ValueError(f"Invalid B8 planned rail volume at {rail['id']}.")
        _check_rail(rail)
    for timber in timbers:
        _check_timber(timber)
    return rails, timbers
