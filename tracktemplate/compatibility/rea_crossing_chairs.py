"""Bind reviewed crossing supports on the current straight turnout.

Source-informed selection from Templot 556b math_unit.pas:24245–24275,
26648–26695, 29752–30047 and 30975–31329, GPL-3.0-or-later. See
NOTICE.md and reference/PROVENANCE.md. The results are analytical positions.
"""

from dataclasses import asdict
import math

from tracktemplate.compatibility.c12_wing_chair import (
    _face_stations,
    _verify_crossing_timber,
    _verify_face_support,
    _verify_mapped_guide,
)
from tracktemplate.compatibility.chair_single_rail_placement import _source_pose
from tracktemplate.compatibility.rea_turnout import _require_straight_rail_end_host
from tracktemplate.domain.alignment import GEOMETRY_TOLERANCE
from tracktemplate.domain.rea_turnout import ReaTurnoutSpecification


_PRIOR_TIMBERS = (("X5-B", 30, None), ("X6-C", 60, None))
_REINDEXED_TIMBERS = (
    ("X5-A", 0, "AA"),
    ("X6-B", 30, "AB"),
    ("X7-C", 60, "BC"),
    ("X8-D", 90, "DD"),
)


def _is_reindexed_crossing(specification):
    return specification == ReaTurnoutSpecification("C", 10.125)


def _companion_station(module, dimensions, station):
    # Start on the straight vee branch. The source keeps the midpoint of
    # the first step that passes the half-angle intersection.
    increment = dimensions["inch"] / 200
    half_angle = dimensions["k3"] / 2
    slope = math.tan(half_angle)
    available = station - dimensions["fine_point_x"]
    for steps in range(1, math.ceil(available / increment)):
        shift = steps * increment
        _, y, branch = _source_pose(module, dimensions, station - shift, 2)
        gap = y - dimensions["gauge"]
        if branch != "turnoutst_main" or gap <= 0:
            break
        if shift / gap > slope:
            companion = station - (steps - 0.5) * increment
            _, y, _ = _source_pose(module, dimensions, companion, 2)
            return companion, (y - dimensions["gauge"]) / math.cos(half_angle)
    raise ValueError("The companion does not meet the straight vee branch.")


def _wing_region(dimensions, side, station):
    if station <= dimensions[f"wing_flare_{side}_x"]:
        return "rail"
    if station <= dimensions[f"wing_end_{side}_x"] - 4 * dimensions["inch"]:
        return "flare"
    return None


def _chair_selection(dimensions, station, companion, separation, *, reindexed):
    main = _wing_region(dimensions, "main", station)
    turnout = _wing_region(dimensions, "turnout", companion)
    inch = dimensions["inch"]
    if main == turnout == "rail":
        if reindexed and station < dimensions["a_timber_x"] + 15 * inch:
            return "AA", 24, "AASEAT", "rail"
        return "AB", 25, "ABSEAT", "rail"
    if main == turnout == "flare":
        seat = dimensions["crossing_seat"]
        if seat == "ABSEAT":
            return "BB", 26, seat, "flare"
        if seat == "BCSEAT":
            return "BC", 26, seat, "flare"
    if main is None and turnout is None and separation > 0:
        if separation < 7.5 * inch:
            return "CD", 27, "ZYSEAT", None
        if reindexed:
            return "DD", 27, "DDSEAT", None
    raise ValueError("The crossing support is outside the reviewed wing cases.")


def _face(road, name):
    matches = [guide for guide in road["rails"] if guide["name"] == name]
    if len(matches) != 1:
        raise ValueError(f"The crossing position requires one {name}.")
    return matches[0]


def _verify_guides(module, road, host, timber, left, right, wing_segment):
    dimensions = road["dimensions"]
    for rail, nose_station in (
        ("vee point rail", "blunt_nose_x"),
        ("vee splice rail", "blunt_nose_splice_x"),
    ):
        for profile in ("gauge", "outer"):
            face = _face(road, f"{rail} {profile} face")
            nose = dimensions["blunt_nose_outer_x"]
            if profile == "outer" and right < nose:
                stations, _ = _face_stations(face)
                # The outer faces follow the shared tapered nose.
                if not math.isclose(stations[0], nose, rel_tol=0.0,
                                    abs_tol=GEOMETRY_TOLERANCE):
                    raise ValueError("The vee outer face differs from the nose.")
            elif profile == "gauge" and timber["crossing_suffix"] == "A":
                # Each gauge face starts within the first timber at its nose.
                stations, ordinates = _face_stations(face)
                start = stations[0]
                if not (left < start < timber["x"] and math.isclose(
                        start, dimensions[nose_station], rel_tol=0.0,
                        abs_tol=GEOMETRY_TOLERANCE)
                        and timber["near_y"] < ordinates[0] < timber["far_y"]):
                    raise ValueError("The AA gauge face differs from the nose.")
                first_interior = math.nextafter(start, right)
                _verify_face_support(face, timber, first_interior, right)
            else:
                _verify_face_support(face, timber, left, right)
            _verify_mapped_guide(module, road, host, face)

    for side in ("main", "turnout"):
        for profile in ("gauge", "outer"):
            segment = wing_segment or "flare"
            face = _face(road, f"{side}-side wing {segment} {profile} face")
            if wing_segment is None:
                stations, _ = _face_stations(face)
                end = f"wing_end_{side}{'_outer' if profile == 'outer' else ''}_x"
                if not (stations[-1] < left and math.isclose(
                        stations[-1], dimensions[end], rel_tol=0.0,
                        abs_tol=GEOMETRY_TOLERANCE)):
                    raise ValueError("The short wing must end before the timber.")
            else:
                _verify_face_support(face, timber, left, right)
            _verify_mapped_guide(module, road, host, face)


def prepare_crossing_chair_transition(module, road, intent, host):
    """Return the reviewed placements on the current straight turnout."""
    dimensions = road["dimensions"]
    specification = intent.source_specification
    if not (road["source_specification"] == asdict(specification)
            and dimensions["source_specification"] == specification.to_record()
            and road["handing"] == intent.handing
            and road["orientation"] == intent.orientation
            and road["toe_chainage"] == intent.reference_chainage_mm
            and road.get("rail_end_profile") is None
            and road.get("exit_sleeper_profile")
            == intent.exit_sleeper_profile.to_record()):
        raise ValueError("The crossing guides differ from the saved record.")
    _require_straight_rail_end_host(host["points"])

    reindexed = _is_reindexed_crossing(specification)
    named_timbers = _REINDEXED_TIMBERS if reindexed else _PRIOR_TIMBERS
    placements = []
    for label, offset, expected_family in named_timbers:
        records = [row for row in road["timbers"] if row["identifier"] == label]
        if len(records) != 1 or records[0]["crossing_suffix"] != label[-1]:
            raise ValueError(f"The crossing position requires one {label} timber.")
        timber = records[0]
        station = timber["x"]
        nominal = dimensions["a_timber_x"] + offset * dimensions["inch"]
        left, right = _verify_crossing_timber(module, road, host, timber, nominal)
        companion, separation = _companion_station(module, dimensions, station)
        family, code, seat, segment = _chair_selection(
            dimensions, station, companion, separation, reindexed=reindexed,
        )
        if expected_family is not None and family != expected_family:
            raise ValueError(
                f"The reviewed {label} chair must be {expected_family}."
            )
        _verify_guides(module, road, host, timber, left, right, segment)
        point, _ = module.interpolate_alignment_station(
            host, road["toe_chainage"] + station,
        )
        entity = intent.entity_id
        placements.append({
            "position_id": f"{entity}:chair:{label.lower()}:vee-point-rail",
            "timber_id": f"{entity}:timber:{label}",
            "owner_rail_code": 3,
            "companion_rail_code": 2,
            "chair_code": code,
            "family": family,
            "seat": seat,
            "timber_station_mm": station,
            "companion_station_mm": companion,
            "host_anchor_mm": (point.x, point.y, point.z),
            "wing_rails": tuple(f"{side}-side wing {segment}"
                                for side in ("main", "turnout")) if segment else (),
        })
    return tuple(placements)
