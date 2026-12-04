"""Plan the Normal B8 heel and closure chair frames from live guides.

Source-informed selection from Templot 556b math_unit.pas:21602-21633,
29518-29640, 30128-30174, 31371-31563 and 31616-31635,
chairs_unit.pas:920-966 and switch_select.pas:1778-1796, GPL-3.0-or-later.
See NOTICE.md and reference/PROVENANCE.md.
"""

from dataclasses import asdict
import math

from tracktemplate.compatibility.chair_single_rail_placement import _source_pose
from tracktemplate.compatibility.rea_turnout import (
    _require_straight_rail_end_host,
)
from tracktemplate.compatibility.rea_turnout_rails import (
    clip_rea_rail_ends,
    rea_turnout_rail_polylines,
)
from tracktemplate.domain.alignment import GEOMETRY_TOLERANCE
from tracktemplate.domain.rea_turnout import (
    B8_NORMAL_RAIL_END_PROFILE,
    ReaTurnoutSpecification,
    rea_b8_normal_rail_end_profile,
    rea_turnout_dimensions,
    rea_turnout_timber_stations,
)
from tracktemplate.domain.single_rail_placement import (
    _place_left_hand_single_rail,
    place_left_hand_single_rail,
)


_TIMBERS = ("S11", "T1")
_CLOSURE_TIMBERS = ("T2", "T3", "T4", "T5", "T6", "T7", "T8", "T9", "T10")
_RAILS = (
    "main-side stock rail",
    "curved switch and closure rail",
    "straight switch and closure rail",
    "turnout-side stock rail",
)


def _closure_probes(dimensions, station):
    inch = dimensions["inch"]
    gauge = dimensions["gauge"]
    # S1 half-width defines the longitudinal probes for chair selection.
    stock_probe = station - 4.0 * inch
    crossing_probe = station + 4.0 * inch
    if not (dimensions["heel_lead"] < stock_probe
            and crossing_probe < dimensions["switch_curve_end_x"]
            - gauge * math.sin(dimensions["k3"])):
        raise ValueError("The B8 chair probes must lie on the closure curve.")
    return stock_probe, crossing_probe


def _require_all_l1(module, dimensions, timber, station):
    """Admit the exact eight one-rail chairs selected at this B8 heel."""
    inch, gauge = dimensions["inch"], dimensions["gauge"]
    stock_probe, crossing_probe = _closure_probes(dimensions, station)
    _, stock_y, _ = _source_pose(module, dimensions, stock_probe, 4)
    stock_gap = stock_y - gauge
    # Below the L1 pair threshold the source chooses PLR3. Beyond the
    # mixed S1/L1 threshold it keeps the two stock chairs as S1.
    if not ((7.0 + 3.5 + 0.25) * inch <= stock_gap
            < (9.25 + 3.5 + 0.5) * inch):
        raise ValueError(f"The B8 stock clearance at {timber} needs review.")
    if timber == "T1":
        _, crossing_y, _ = _source_pose(module, dimensions, crossing_probe, 2)
        # Keep the heel selection only in the no-override closure branch.
        if gauge - crossing_y < (2.0 * 5.25 + 0.5) * inch:
            raise ValueError("The B8 crossing clearance at T1 needs review.")


def _b8_dimensions(module, road, intent, host_alignment):
    b8_source = ReaTurnoutSpecification("B", 8.0)
    dimensions = road["dimensions"]
    profile = road.get("rail_end_profile") or {}
    if not (
        intent.entity_kind == "turnout"
        and intent.source_specification == b8_source
        and intent.rail_end_profile == B8_NORMAL_RAIL_END_PROFILE
        and intent.exit_sleeper_profile is None
        and intent.handing == road["handing"] == module.TURNOUT_HAND_LEFT
        and intent.orientation == module.TURNOUT_ORIENTATION_FACING
        and road["orientation"] == intent.orientation
        and intent.reference_chainage_mm == road["toe_chainage"]
        and profile.get("profile_id") == B8_NORMAL_RAIL_END_PROFILE
        and road.get("exit_sleeper_profile") is None
        and road["source_specification"] == asdict(b8_source)
        and dimensions["gauge"] == 16.5
        and dimensions["flangeway"] == 1.0
        and dimensions["model_scale"] == 76.2
    ):
        raise ValueError("Select a left-hand facing Normal B8 turnout.")
    _require_straight_rail_end_host(host_alignment["points"])
    if not all(
        abs(point.z) <= GEOMETRY_TOLERANCE
        for guide in (*road["rails"], *road["timbers"])
        for point in guide["points"]
    ):
        raise ValueError("B8 heel chairs require flat guides at Z=0.")

    rail_faces = {rail["name"] for rail in road["rails"]}
    if not {f"{rail} gauge face" for rail in _RAILS} <= rail_faces:
        raise ValueError("The four B8 heel rail guides are required.")
    return dimensions


def _place_rows(module, road, intent, host_alignment, rows):
    placements = []
    for timber, families in rows:
        name = timber["identifier"]
        station = timber["x"]
        host_station = road["toe_chainage"] + station
        if not (timber["angle_radians"] == 0.0
                and 0.0 <= host_station <= host_alignment["total"]):
            raise ValueError(f"The B8 {name} station or orientation changed.")
        point, heading = module.interpolate_alignment_station(
            host_alignment, host_station,
        )
        timber_id = f"{intent.entity_id}:timber:{name}"
        for code, (rail, family) in enumerate(zip(_RAILS, families, strict=True), 1):
            angle, gauge_y, _ = _source_pose(
                module, road["dimensions"], station, code,
            )
            slug = rail.replace(" ", "-")
            position_id = f"{intent.entity_id}:chair:{name.lower()}:{slug}"
            # Only the qualified T10 wing-joint route admits curved S1J.
            place = (_place_left_hand_single_rail if (name, code, family)
                     == ("T10", 2, "S1J") else place_left_hand_single_rail)
            placements.append(place(
                position_id,
                f"{intent.entity_id}:rail:{slug}", timber_id,
                (point.x, point.y), heading, 0.0,
                family=family, source_rail_code=code, source_angle_rad=angle,
                source_gauge_y_mm=gauge_y,
            ))
    return tuple(placements)


def prepare_b8_heel_closure_placements(module, road, intent, host_alignment):
    """Return eight L1 body and fixing placements in source timber/rail order."""
    dimensions = _b8_dimensions(module, road, intent, host_alignment)
    timbers = [row for row in road["timbers"] if row["identifier"] in _TIMBERS]
    if tuple(row["identifier"] for row in timbers) != _TIMBERS:
        raise ValueError("The B8 S11 and T1 timber guides are required.")
    for timber in timbers:
        _require_all_l1(module, dimensions, timber["identifier"], timber["x"])
    return _place_rows(
        module, road, intent, host_alignment,
        ((timber, ("L1",) * 4) for timber in timbers),
    )


def _require_current_guide(module, road, host_alignment, local, world):
    mapped = module._turnout_map_polyline(
        host_alignment, road["toe_chainage"], road["orientation"],
        road["handing"], local,
    )
    if len(mapped) != len(world) or not all(
        math.dist((a.x, a.y, a.z), (b.x, b.y, b.z)) <= GEOMETRY_TOLERANCE
        for a, b in zip(mapped, world)
    ):
        raise ValueError("A current B8 guide differs from the source path.")


def _batch_timbers(module, road, intent, host_alignment, dimensions):
    spec = intent.source_specification
    profile = rea_b8_normal_rail_end_profile(
        spec, dimensions, B8_NORMAL_RAIL_END_PROFILE,
    )
    if dimensions != rea_turnout_dimensions(spec) or profile != road["rail_end_profile"]:
        raise ValueError("The B8 source dimensions or rail ends changed.")
    expected_rails = clip_rea_rail_ends(
        rea_turnout_rail_polylines(module, dimensions), profile["face_end_x_mm"],
    )
    if tuple((row["name"], row["local_points"]) for row in road["rails"]) != tuple(expected_rails):
        raise ValueError("The B8 local rail paths changed.")
    for row in road["rails"]:
        _require_current_guide(
            module, road, host_alignment, row["local_points"], row["points"],
        )

    names = (*_CLOSURE_TIMBERS, "X1-Z")
    expected = tuple(row for row in rea_turnout_timber_stations(spec)
                     if row["identifier"] in names)
    timbers = tuple(row for row in road["timbers"] if row["identifier"] in names)
    if tuple(row["identifier"] for row in timbers) != names or any(
        any(row.get(key) != value for key, value in source.items())
        for row, source in zip(timbers, expected, strict=True)
    ):
        raise ValueError("The B8 closure or wing timber stations changed.")
    for row in timbers:
        local = module._turnout_timber_outline_local_points(row)
        if local != row["local_points"]:
            raise ValueError("The B8 closure or wing timber outline changed.")
        _require_current_guide(module, road, host_alignment, local, row["points"])
    return timbers[:-1], timbers[-1]


def _closure_families(module, dimensions, timber, joint_start, joint_end):
    name, station = timber["identifier"], timber["x"]
    inch, gauge = dimensions["inch"], dimensions["gauge"]
    stock_probe, crossing_probe = _closure_probes(dimensions, station)
    _, stock_y, _ = _source_pose(module, dimensions, stock_probe, 4)
    _, crossing_y, _ = _source_pose(module, dimensions, crossing_probe, 2)
    check_start = min(
        dimensions["check_main_start_x"], dimensions["check_turnout_start_x"],
    )
    if not (station < check_start + 4 * inch
            and gauge - crossing_y >= (2 * 5.25 + 0.5) * inch):
        raise ValueError(f"The B8 check or crossing clearance at {name} changed.")
    stock_gap = stock_y - gauge
    if stock_gap < (9.25 + 3.5 + 0.5) * inch:
        raise ValueError(f"The B8 stock clearance at {name} changed.")
    mixed_heel = stock_gap < (9.25 + 5.25 + 0.5) * inch
    wing_joint = joint_start < station < joint_end
    if mixed_heel != (name == "T2") or wing_joint != (name == "T10"):
        raise ValueError(f"The B8 closure chair pattern at {name} changed.")
    inner = "L1" if mixed_heel else "S1J" if wing_joint else "S1"
    return "S1", inner, inner, "S1"


def prepare_b8_closure_batch_placements(module, road, intent, host_alignment):
    """Return the 36 placements for the reviewed Normal B8 closure batch."""
    dimensions = _b8_dimensions(module, road, intent, host_alignment)
    timbers, first_wing = _batch_timbers(
        module, road, intent, host_alignment, dimensions,
    )
    last_x, wing_x = timbers[-1]["x"], first_wing["x"]
    inch = dimensions["inch"]
    if abs(wing_x - last_x - 25 * inch) > GEOMETRY_TOLERANCE:
        raise ValueError("The B8 T10 wing-joint interval changed.")
    # The source places rail 3's joint at the timber midpoint. Rail 2's
    # mark projects from the fine point onto the turnout-side rail.
    straight_joint = (last_x + wing_x) / 2
    fine_point = dimensions["fine_point_x"]
    curved_joint = fine_point - (fine_point - straight_joint) * math.cos(
        dimensions["k3"],
    )
    if not last_x < straight_joint < curved_joint < wing_x:
        raise ValueError("The B8 closure wing joints changed.")
    joint_start, joint_end = last_x - 6 * inch, wing_x + 6 * inch
    rows = tuple((timber, _closure_families(
        module, dimensions, timber, joint_start, joint_end,
    )) for timber in timbers)
    return _place_rows(module, road, intent, host_alignment, rows)
