"""Bind one T4 S1 chair to the live straight C9.25 turnout.

Selection uses Templot 556b math_unit.pas:29502–29586 and 30128–30172.
The S1 footprint uses chairs_unit.pas:920–930. GPL-3.0-or-later.
See NOTICE.md and reference/PROVENANCE.md.
"""

import math

from tracktemplate.compatibility.chair_single_rail_placement import _source_pose
from tracktemplate.compatibility.rea_turnout import _require_straight_rail_end_host
from tracktemplate.domain.alignment import GEOMETRY_TOLERANCE
from tracktemplate.domain.rea_turnout import ReaTurnoutSpecification
from tracktemplate.domain.single_rail_placement import place_left_hand_single_rail


C925_SWITCH_AND_RATIO = ("C", 9.25)
_RAIL = "main-side stock rail"


def _require_current_guide(module, road, host, guide):
    local, points = guide["local_points"], guide["points"]
    mapped = module._turnout_map_polyline(
        host, road["toe_chainage"], road["orientation"], road["handing"], local,
    )
    if len(points) != len(mapped) or not all(
        abs(actual.z) <= GEOMETRY_TOLERANCE
        and math.dist((actual.x, actual.y, actual.z), (point.x, point.y, point.z))
        <= GEOMETRY_TOLERANCE
        for actual, point in zip(points, mapped)
    ):
        raise ValueError("A C9.25 guide differs from the flat source path.")


def prepare_c925_s1_placement(module, road, intent, host):
    """Place the ordinary S1 on T4, rail 1, from current guides in mm."""
    dimensions = road["dimensions"]
    specification = ReaTurnoutSpecification(*C925_SWITCH_AND_RATIO)
    if (dimensions["source_specification"] != specification.to_record()
            or road["toe_chainage"] != intent.reference_chainage_mm
            or road["handing"] != intent.handing
            or road["orientation"] != intent.orientation):
        raise ValueError("The C9.25 guide source differs from the saved record.")
    try:
        _require_straight_rail_end_host(host["points"])
    except ValueError as error:
        raise ValueError("The C9.25 S1 preview requires a straight host.") from error
    timbers = [row for row in road["timbers"] if row["identifier"] == "T4"]
    rails = [row for row in road["rails"]
             if row["name"] == _RAIL + " gauge face"]
    if len(timbers) != 1 or len(rails) != 1:
        raise ValueError("C9.25 requires one T4 timber and its stock-rail guide.")
    timber, = timbers
    rail, = rails
    station = timber["x"]
    inch = dimensions["inch"]
    half_chair = 4.0 * inch
    left, right = station - half_chair, station + half_chair
    if not (timber["section"] == "closure"
            and timber["angle_radians"] == 0.0
            and dimensions["heel_lead"] < left
            and right < dimensions["check_main_start_x"]):
        raise ValueError("C9.25 T4 is outside the ordinary S1 source region.")
    _, stock_y, branch = _source_pose(module, dimensions, left, 4)
    gauge = dimensions["gauge"]
    if branch != "radcurve" or stock_y - gauge <= (9.25 + 5.25 + 0.5) * inch:
        raise ValueError("C9.25 T4 stock clearance no longer selects S1.")

    gauge_y = -gauge / 2
    rail_points = rail["local_points"]
    if not (len(rail_points) >= 2
            and rail_points[0][0] < left < right < rail_points[-1][0]
            and all(y == gauge_y for _, y in rail_points)):
        raise ValueError("The C9.25 stock gauge face must span T4.")
    outline = module._turnout_timber_outline_local_points(timber)
    if not (timber["local_points"] == outline
            and timber["width"] / 2 > half_chair
            and timber["near_y"] < gauge_y - 9.25 * inch
            and gauge_y + 5.25 * inch < timber["far_y"]):
        raise ValueError("The C9.25 T4 timber does not support the S1 footprint.")
    for guide in (rail, timber):
        _require_current_guide(module, road, host, guide)

    point, heading = module.interpolate_alignment_station(
        host, road["toe_chainage"] + station,
    )
    owner = intent.entity_id
    rail_id = _RAIL.replace(" ", "-")
    return place_left_hand_single_rail(
        f"{owner}:chair:t4:{rail_id}", f"{owner}:rail:{rail_id}",
        f"{owner}:timber:T4", (point.x, point.y), heading, 0.0,
        family="S1", source_rail_code=1, source_angle_rad=0.0,
        source_gauge_y_mm=0.0,
    )
