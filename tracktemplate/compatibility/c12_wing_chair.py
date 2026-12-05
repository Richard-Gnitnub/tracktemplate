"""Bind the third wing-supported chair to one stored C12 turnout.

Source-informed selection from Templot 556b math_unit.pas:4287–4288,
4343–4344, 24245–24275, 26648–26695, 28764–28766, 29831–29837,
29990–30023 and 31246–31283, GPL-3.0-or-later. See NOTICE.md and
reference/PROVENANCE.md. The result identifies an analytical position.
"""

from bisect import bisect_right
from dataclasses import asdict
import math

from tracktemplate.compatibility.chair_single_rail_placement import _source_pose
from tracktemplate.compatibility.rea_turnout import _require_straight_rail_end_host
from tracktemplate.domain.alignment import GEOMETRY_TOLERANCE
from tracktemplate.domain.rea_turnout import ReaTurnoutSpecification


_WING_RAILS = ("main-side wing flare", "turnout-side wing flare")
_VEE_RAILS = ("vee point rail", "vee splice rail")
_COMPANION_STEPS = (50, 51)


def _verify_mapped_guide(module, road, host, guide):
    points = guide["points"]
    mapped = module._turnout_map_polyline(
        host, road["toe_chainage"], road["orientation"], road["handing"],
        guide["local_points"],
    )
    if len(points) != len(mapped) or not all(
        abs(actual.z) <= GEOMETRY_TOLERANCE
        and math.dist((actual.x, actual.y, actual.z),
                      (expected.x, expected.y, expected.z))
        <= GEOMETRY_TOLERANCE
        for actual, expected in zip(points, mapped)
    ):
        raise ValueError("A crossing guide differs from the flat source path.")


def _face_stations(face):
    points = face["local_points"]
    if len(points) < 2 or not all(
        math.isfinite(x) and math.isfinite(y) for x, y in points
    ):
        raise ValueError("The crossing rail face requires finite points.")
    stations, ordinates = zip(*points)
    if not all(a < b for a, b in zip(stations, stations[1:])):
        raise ValueError("The crossing rail face stations must increase.")
    return stations, ordinates


def _verify_face_support(face, timber, left, right):
    stations, ordinates = _face_stations(face)
    if not stations[0] < left < right < stations[-1]:
        raise ValueError(
            f"The rail face must span the complete {timber['identifier']} timber."
        )
    inside = [y for x, y in zip(stations, ordinates) if left < x < right]
    for edge in (left, right):
        index = bisect_right(stations, edge)
        x0, x1 = stations[index - 1], stations[index]
        y0, y1 = ordinates[index - 1], ordinates[index]
        inside.append(y0 + (edge - x0) / (x1 - x0) * (y1 - y0))
    if not all(timber["near_y"] < y < timber["far_y"] for y in inside):
        raise ValueError("The crossing rail face passes outside the timber.")


def _verify_crossing_timber(module, road, host, timber, nominal):
    station = timber["x"]
    width = timber["width"]
    left, right = station - width / 2, station + width / 2
    toe = road["toe_chainage"]
    if not (timber["section"] == "crossing vee"
            and timber["angle_radians"] == 0.0
            and width == 12 * road["dimensions"]["inch"]
            and math.isclose(station, nominal, rel_tol=0.0,
                             abs_tol=GEOMETRY_TOLERANCE)
            and all(math.isfinite(timber[key]) for key in ("near_y", "far_y"))
            and timber["near_y"] < timber["far_y"]
            and 0.0 < toe + left < toe + right < host["total"]
            and timber["local_points"]
            == module._turnout_timber_outline_local_points(timber)):
        raise ValueError("The crossing position requires its square-on finite timber.")
    _verify_mapped_guide(module, road, host, timber)
    return left, right


def _companion_station(module, dimensions, station):
    """Check both sides of the reviewed rail 2 half-step at X7-C."""
    if station <= dimensions["fine_point_x"]:
        raise ValueError("The C12 companion must follow the crossing point.")
    increment = dimensions["inch"] / 200
    ratios = []
    for steps in _COMPANION_STEPS:
        shift = steps * increment
        _, ordinate, branch = _source_pose(module, dimensions, station - shift, 2)
        gap = ordinate - dimensions["gauge"]
        if branch != "turnoutst_main" or not math.isfinite(gap) or gap <= 0:
            raise ValueError("The C12 companion rail branch differs.")
        ratios.append(shift / gap)
    if not ratios[0] <= math.tan(dimensions["k3"] / 2) < ratios[1]:
        raise ValueError("The C12 companion station exceeds its source bracket.")
    return station - sum(_COMPANION_STEPS) / 2 * increment


def prepare_c12_wing_chair(module, road, intent, host_alignment):
    """Resolve the BC support at X7-C from finite current guides in mm."""
    dimensions = road["dimensions"]
    specification = ReaTurnoutSpecification("C", 12.0)
    if not (
        intent.entity_kind == "turnout"
        and intent.source_specification == specification
        and intent.handing == road["handing"] == module.TURNOUT_HAND_LEFT
        and intent.orientation == road["orientation"]
        == module.TURNOUT_ORIENTATION_FACING
        and intent.reference_chainage_mm == road["toe_chainage"]
        and intent.rail_end_profile is None
        and road.get("rail_end_profile") is None
        and intent.exit_sleeper_profile is not None
        and road.get("exit_sleeper_profile")
        == intent.exit_sleeper_profile.to_record()
        and road["source_specification"] == asdict(specification)
        and dimensions["source_specification"] == specification.to_record()
    ):
        raise ValueError("The C12 guide source differs from the saved record.")
    try:
        _require_straight_rail_end_host(host_alignment["points"])
    except ValueError as error:
        raise ValueError("The C12 BC position requires a straight host.") from error

    # The span changes above 10. The longer reach and BC seat start at 10.01.
    span = dimensions["wing_chair_span"]
    ratio = specification.crossing_ratio
    inch = dimensions["inch"]
    if not (ratio > 10.0 and span == 3 and dimensions["wing_front_count"] == 4):
        raise ValueError("The C12 third wing-chair span differs.")
    if not (ratio >= 10.01 and dimensions["crossing_seat"] == "BCSEAT"
            and dimensions["wing_reach"] == 78 * inch):
        raise ValueError("The C12 wing reach or BC seat differs.")
    timbers = [row for row in road["timbers"] if row["identifier"] == "X7-C"]
    if len(timbers) != 1:
        raise ValueError("C12 requires one X7-C crossing timber.")
    timber, = timbers
    station = timber["x"]
    nominal = dimensions["a_timber_x"] + (span - 1) * 30 * inch
    toe = road["toe_chainage"]
    if timber["crossing_suffix"] != "C":
        raise ValueError("X7-C requires its C suffix.")
    left, right = _verify_crossing_timber(
        module, road, host_alignment, timber, nominal,
    )
    companion = _companion_station(module, dimensions, station)
    # Chairing requires four prototype inches past both skewed centres.
    if not (
        dimensions["wing_flare_main_x"] < station
        <= dimensions["wing_end_main_x"] - 4 * inch
        and dimensions["wing_flare_turnout_x"] < companion
        <= dimensions["wing_end_turnout_x"] - 4 * inch
    ):
        raise ValueError("The C12 BC must meet both finite wing flares.")

    names = {rail + face for rail in _WING_RAILS + _VEE_RAILS
             for face in (" gauge face", " outer face")}
    faces = [row for row in road["rails"] if row["name"] in names]
    if len(faces) != len(names) or {row["name"] for row in faces} != names:
        raise ValueError("The C12 wing flare and vee rail faces are required.")
    for face in faces:
        _verify_face_support(face, timber, left, right)
        _verify_mapped_guide(module, road, host_alignment, face)

    point, _ = module.interpolate_alignment_station(host_alignment, toe + station)
    entity_id = intent.entity_id
    return {
        "position_id": f"{entity_id}:chair:x7-c:vee-point-rail",
        "timber_id": f"{entity_id}:timber:X7-C",
        "owner_rail_code": 3,
        "companion_rail_code": 2,
        "chair_code": 26,
        "family": "BC",
        "seat": "BCSEAT",
        "timber_station_mm": station,
        "companion_station_mm": companion,
        "host_anchor_mm": (point.x, point.y, point.z),
        "wing_rails": _WING_RAILS,
    }
