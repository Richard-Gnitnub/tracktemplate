"""Resolve chairs at the reviewed 1:6.875, 1:10.125 and 1:15.125 crossings.

Source-informed assignments from Templot 556b math_unit.pas:22741–22838,
29518–30140 and chairs_unit.pas:920–953, GPL-3.0-or-later. See NOTICE.md,
reference/PROVENANCE.md and the fit records in PHASE_EVIDENCE.md.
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
from tracktemplate.domain.chair_placement import place_paired_chair
from tracktemplate.domain.rea_turnout import (
    ReaExitSleeperProfile,
    ReaTurnoutSpecification,
)
from tracktemplate.domain.single_rail_placement import (
    _place_left_hand_single_rail,
)


_TOE_CHAINAGE_MM = 1500.0
_EXIT_PROFILE_ID = "templot-556b-00-D0GAF-32mm-full-exit"
_FRONT_RAILS = (
    (1, "main-side-stock-rail", "S1"),
    (2, "curved-switch-and-closure-rail", "L1"),
    (3, "straight-switch-and-closure-rail", "S1J"),
    (4, "turnout-side-stock-rail", "S1"),
)
_TAIL_RAILS = (
    (1, "main-side-stock-rail", "S1J"),
    (2, "vee-splice-rail", "L1"),
    (3, "vee-point-rail", "S1J"),
    (4, "turnout-side-stock-rail", "S1J"),
)
# Each case fixes the wing and vee timber counts and the chair positions.
# Timber offsets are prototype inches from the A timber. Lengths are mm.
_END_CASES = (
    (6.875, (3, 6, (
        ("X8", "crossing vee", 120.0, 56.0, (
            (2, "vee-splice-rail", "L1"), (3, "vee-point-rail", "S1"),
        )),
        ("X9", "crossing vee", 150.0, 56.0, (
            (2, "vee-splice-rail", "S1J"), (3, "vee-point-rail", "S1J"),
        )),
    ))),
    (10.125, (4, 7, (
        ("X1", "crossing wing front", -120.0, 46.0, _FRONT_RAILS),
        ("X11", "crossing vee", 180.0, 56.0, _TAIL_RAILS),
    ))),
    (15.125, (5, 8, (
        ("X12", "crossing vee", 180.0, 54.0, (
            (3, "vee-point-rail", "EF"),
        )),
        ("X13", "crossing vee", 210.0, 54.0, (
            (2, "vee-splice-rail", "L1"), (3, "vee-point-rail", "L1"),
        )),
    ))),
)
CROSSING_END_SCOPE_ERROR = (
    "Select a reviewed straight left-hand facing B or C turnout at "
    "1:6.875, 1:10.125 or 1:15.125 with the full exit profile at 1500 mm."
)


def _end_case(ratio):
    return next((case for reviewed, case in _END_CASES if ratio == reviewed),
                None)


def can_prepare_crossing_end_chairs(module, intent):
    """Admit only the stored turnout options from the end-chair proofs."""
    specification = intent.source_specification
    ratio = specification.crossing_ratio
    return (
        intent.entity_kind == "turnout"
        and specification.switch_size in ("B", "C")
        and _end_case(ratio) is not None
        and specification == ReaTurnoutSpecification(
            specification.switch_size, ratio,
        )
        and intent.handing == module.TURNOUT_HAND_LEFT
        and intent.orientation == module.TURNOUT_ORIENTATION_FACING
        and intent.rail_end_profile is None
        and intent.exit_sleeper_profile == ReaExitSleeperProfile(_EXIT_PROFILE_ID)
        and intent.reference_chainage_mm == _TOE_CHAINAGE_MM
    )


def _reviewed_dimensions(module, road, intent, host):
    if not can_prepare_crossing_end_chairs(module, intent):
        raise ValueError(CROSSING_END_SCOPE_ERROR)
    specification = intent.source_specification
    dimensions = road["dimensions"]
    wing_count, vee_count, timbers = _end_case(specification.crossing_ratio)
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
        and dimensions["wing_front_count"] == wing_count
        and dimensions["vee_timber_count"] == vee_count
    ):
        raise ValueError("The crossing end guides differ from the saved road.")
    try:
        _require_straight_rail_end_host(host["points"])
    except ValueError as error:
        raise ValueError(CROSSING_END_SCOPE_ERROR) from error
    return dimensions, timbers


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
    """Return the reviewed paired and single-rail frames in source order."""
    dimensions, timbers = _reviewed_dimensions(module, road, intent, host)
    placements = []
    entity = intent.entity_id
    for label, section, offset, length, rails in timbers:
        station = dimensions["a_timber_x"] + offset * dimensions["inch"]
        station, point, heading = _timber_anchor(
            module, road, host, label, section, station, length,
        )
        for code, rail, family in rails:
            position_id = f"{entity}:chair:{label.lower()}:{rail}"
            rail_id = f"{entity}:rail:{rail}"
            timber_id = f"{entity}:timber:{label}"
            if family == "EF":
                # The reviewed EF geometry already binds both vee rails.
                placements.append(place_paired_chair(
                    position_id, rail_id, timber_id, point, heading, 0.0,
                    dimensions["gauge"] / 2, 0.45,
                ))
                continue
            # Use the nominal source pose. Clearance is checked against
            # the separate finite gauge guide in the fit proof.
            angle, gauge_y, _ = _source_pose(module, dimensions, station, code)
            placements.append(_place_left_hand_single_rail(
                position_id, rail_id, timber_id,
                point, heading, 0.0, family=family, source_rail_code=code,
                source_angle_rad=angle, source_gauge_y_mm=gauge_y,
            ))
    return tuple(placements)
