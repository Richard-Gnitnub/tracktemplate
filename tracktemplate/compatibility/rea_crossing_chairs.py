"""Bind two crossing supports across the 1:10.01 wing reach change.

Source-informed selection from Templot 556b math_unit.pas:24245–24275,
26648–26695, 29958–30045 and 31201–31326, GPL-3.0-or-later. See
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


def _chair_selection(dimensions, station, companion, separation):
    main = _wing_region(dimensions, "main", station)
    turnout = _wing_region(dimensions, "turnout", companion)
    if main == turnout == "rail":
        return "AB", 25, "ABSEAT", "rail"
    if main == turnout == "flare":
        seat = dimensions["crossing_seat"]
        if seat == "ABSEAT":
            return "BB", 26, seat, "flare"
        if seat == "BCSEAT":
            return "BC", 26, seat, "flare"
    if main is None and turnout is None and 0 < separation < 7.5 * dimensions["inch"]:
        return "CD", 27, "ZYSEAT", None
    raise ValueError("The crossing support is outside the reviewed wing cases.")


def _face(road, name):
    matches = [guide for guide in road["rails"] if guide["name"] == name]
    if len(matches) != 1:
        raise ValueError(f"The crossing position requires one {name}.")
    return matches[0]


def _verify_guides(module, road, host, timber, left, right, wing_segment):
    dimensions = road["dimensions"]
    for rail in ("vee point rail", "vee splice rail"):
        for profile in ("gauge", "outer"):
            face = _face(road, f"{rail} {profile} face")
            nose = dimensions["blunt_nose_outer_x"]
            if profile == "outer" and right < nose:
                stations, _ = _face_stations(face)
                # At X5-B the outer face starts beyond the timber by design.
                if not math.isclose(stations[0], nose, rel_tol=0.0,
                                    abs_tol=GEOMETRY_TOLERANCE):
                    raise ValueError("The vee outer face differs from the nose.")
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
    """Return the two named placements on the current straight turnout."""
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

    placements = []
    for label, offset in (("X5-B", 30), ("X6-C", 60)):
        records = [row for row in road["timbers"] if row["identifier"] == label]
        if len(records) != 1 or records[0]["crossing_suffix"] != label[-1]:
            raise ValueError(f"The crossing position requires one {label} timber.")
        timber = records[0]
        station = timber["x"]
        nominal = dimensions["a_timber_x"] + offset * dimensions["inch"]
        left, right = _verify_crossing_timber(module, road, host, timber, nominal)
        companion, separation = _companion_station(module, dimensions, station)
        family, code, seat, segment = _chair_selection(
            dimensions, station, companion, separation,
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
