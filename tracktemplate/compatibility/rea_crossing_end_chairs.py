"""Resolve the reviewed X1 and X11 chairs at the 1:10.125 boundary.

Source-informed assignments from Templot 556b math_unit.pas:22741–22838,
29518–30140 and chairs_unit.pas:920–953, GPL-3.0-or-later. See NOTICE.md,
reference/PROVENANCE.md and the 1:10.125 fit record in PHASE_EVIDENCE.md.
"""

from dataclasses import asdict
import math

from tracktemplate.compatibility.c12_wing_chair import _verify_mapped_guide
from tracktemplate.compatibility.chair_single_rail_placement import (
    _source_pose,
)
from tracktemplate.compatibility.rea_turnout import (
    _require_straight_rail_end_host,
)
from tracktemplate.domain.alignment import GEOMETRY_TOLERANCE
from tracktemplate.domain.rea_turnout import ReaTurnoutSpecification
from tracktemplate.domain.single_rail_placement import (
    _place_left_hand_single_rail,
)


_TOE_CHAINAGE_MM = 1500.0
_FRONT_RAILS = (
    ("main-side-stock-rail", "S1"),
    ("curved-switch-and-closure-rail", "L1"),
    ("straight-switch-and-closure-rail", "S1J"),
    ("turnout-side-stock-rail", "S1"),
)
_TAIL_RAILS = (
    ("main-side-stock-rail", "S1J"),
    ("vee-splice-rail", "L1"),
    ("vee-point-rail", "S1J"),
    ("turnout-side-stock-rail", "S1J"),
)
_TIMBERS = (
    ("X1", "crossing wing front", -120.0, 46.0, _FRONT_RAILS),
    ("X11", "crossing vee", 180.0, 56.0, _TAIL_RAILS),
)
CROSSING_END_SCOPE_ERROR = (
    "Select the reviewed straight left-hand facing B or C 1:10.125 "
    "turnout with the full exit profile at 1500 mm."
)


def can_prepare_crossing_end_chairs(module, intent):
    """Admit only the stored turnout options from the end-chair proof."""
    specification = intent.source_specification
    return (
        intent.entity_kind == "turnout"
        and specification.switch_size in ("B", "C")
        and specification == ReaTurnoutSpecification(
            specification.switch_size, 10.125,
        )
        and intent.handing == module.TURNOUT_HAND_LEFT
        and intent.orientation == module.TURNOUT_ORIENTATION_FACING
        and intent.rail_end_profile is None
        and intent.exit_sleeper_profile is not None
        and intent.reference_chainage_mm == _TOE_CHAINAGE_MM
    )


def _reviewed_dimensions(module, road, intent, host):
    if not can_prepare_crossing_end_chairs(module, intent):
        raise ValueError(CROSSING_END_SCOPE_ERROR)
    specification = intent.source_specification
    dimensions = road["dimensions"]
    if not (
        road["source_specification"] == asdict(specification)
        and dimensions["source_specification"] == specification.to_record()
        and road["handing"] == intent.handing
        and road["orientation"] == intent.orientation
        and road["toe_chainage"] == intent.reference_chainage_mm
        and road.get("rail_end_profile") is None
        and road.get("exit_sleeper_profile")
        == intent.exit_sleeper_profile.to_record()
        and dimensions["gauge"] == 16.5
        and dimensions["flangeway"] == 1.0
        and dimensions["model_scale"] == 76.2
        and dimensions["rail_head_width"] == 11 / 12
        and dimensions["wing_front_count"] == 4
        and dimensions["vee_timber_count"] == 7
    ):
        raise ValueError("The crossing end guides differ from the saved road.")
    try:
        _require_straight_rail_end_host(host["points"])
    except ValueError as error:
        raise ValueError(CROSSING_END_SCOPE_ERROR) from error
    return dimensions


def _timber_anchor(module, road, host, label, section, station, length):
    rows = [row for row in road["timbers"] if row["identifier"] == label]
    if len(rows) != 1:
        raise ValueError(f"The crossing ends require one {label} timber.")
    timber, = rows
    host_station = road["toe_chainage"] + timber["x"]
    if not (
        timber["section"] == section
        and timber["crossing_suffix"] == ""
        and timber["angle_radians"] == 0.0
        and timber["width"] == 4.0
        and timber["length"] == length
        and 0.0 < host_station - 2.0 < host_station + 2.0 < host["total"]
        and math.isclose(timber["x"], station, abs_tol=GEOMETRY_TOLERANCE,
                         rel_tol=0.0)
        and timber["local_points"]
        == module._turnout_timber_outline_local_points(timber)
    ):
        raise ValueError(f"The crossing end timber {label} differs from its fit.")
    _verify_mapped_guide(module, road, host, timber)
    point, heading = module.interpolate_alignment_station(host, host_station)
    return timber["x"], (point.x, point.y), heading


def prepare_crossing_end_chair_positions(module, road, intent, host):
    """Return eight fixed body and indexed fixing frames in source order."""
    dimensions = _reviewed_dimensions(module, road, intent, host)
    placements = []
    entity = intent.entity_id
    for label, section, offset, length, rails in _TIMBERS:
        station = dimensions["a_timber_x"] + offset * dimensions["inch"]
        station, point, heading = _timber_anchor(
            module, road, host, label, section, station, length,
        )
        for code, (rail, family) in enumerate(rails, 1):
            # Frames use the nominal source pose. The fit witness measures
            # the X11 splice against its separate finite gauge guide.
            angle, gauge_y, _ = _source_pose(module, dimensions, station, code)
            placements.append(_place_left_hand_single_rail(
                f"{entity}:chair:{label.lower()}:{rail}",
                f"{entity}:rail:{rail}", f"{entity}:timber:{label}",
                point, heading, 0.0, family=family, source_rail_code=code,
                source_angle_rad=angle, source_gauge_y_mm=gauge_y,
            ))
    return tuple(placements)
