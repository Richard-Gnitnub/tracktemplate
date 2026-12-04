"""Plan the Normal B8 S11/T1 single-rail chair frames from live guides.

Source-informed selection from Templot 556b math_unit.pas:29551-29640,
chairs_unit.pas:920-966 and switch_select.pas:1778-1796, GPL-3.0-or-later.
See NOTICE.md and reference/PROVENANCE.md.
"""

from dataclasses import asdict
import math

from tracktemplate.compatibility.chair_single_rail_placement import _source_pose
from tracktemplate.compatibility.rea_turnout import (
    _require_straight_rail_end_host,
)
from tracktemplate.domain.alignment import GEOMETRY_TOLERANCE
from tracktemplate.domain.rea_turnout import (
    B8_NORMAL_RAIL_END_PROFILE,
    ReaTurnoutSpecification,
)
from tracktemplate.domain.single_rail_placement import (
    place_left_hand_single_rail,
)


_TIMBERS = ("S11", "T1")
_RAILS = (
    "main-side stock rail",
    "curved switch and closure rail",
    "straight switch and closure rail",
    "turnout-side stock rail",
)


def _require_all_l1(module, dimensions, timber, station):
    """Admit the exact eight one-rail chairs selected at this B8 heel."""
    inch = dimensions["inch"]
    gauge = dimensions["gauge"]
    # S1 half-width defines the longitudinal probes for chair selection.
    stock_probe = station - 4.0 * inch
    crossing_probe = station + 4.0 * inch
    if not (dimensions["heel_lead"] < stock_probe
            and crossing_probe < dimensions["switch_curve_end_x"]
            - gauge * math.sin(dimensions["k3"])):
        raise ValueError("The B8 chair probes must lie on the closure curve.")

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


def prepare_b8_heel_closure_placements(module, road, intent, host_alignment):
    """Return eight L1 body and fixing placements in source timber/rail order."""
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
    timbers = [row for row in road["timbers"] if row["identifier"] in _TIMBERS]
    if tuple(row["identifier"] for row in timbers) != _TIMBERS:
        raise ValueError("The B8 S11 and T1 timber guides are required.")

    placements = []
    for timber in timbers:
        name = timber["identifier"]
        station = timber["x"]
        host_station = road["toe_chainage"] + station
        if not (timber["angle_radians"] == 0.0
                and 0.0 <= host_station <= host_alignment["total"]):
            raise ValueError(f"The B8 {name} station or orientation changed.")
        _require_all_l1(module, dimensions, name, station)
        point, heading = module.interpolate_alignment_station(
            host_alignment, host_station,
        )
        timber_id = f"{intent.entity_id}:timber:{name}"
        for code, rail in enumerate(_RAILS, 1):
            angle, gauge_y, _ = _source_pose(module, dimensions, station, code)
            slug = rail.replace(" ", "-")
            position_id = f"{intent.entity_id}:chair:{name.lower()}:{slug}"
            placements.append(place_left_hand_single_rail(
                position_id,
                f"{intent.entity_id}:rail:{slug}", timber_id,
                (point.x, point.y), heading, 0.0,
                family="L1", source_rail_code=code, source_angle_rad=angle,
                source_gauge_y_mm=gauge_y,
            ))
    return tuple(placements)
