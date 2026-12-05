"""Read the reviewed switch-front fit for the exact through-X9 B8."""

from hashlib import sha256
import math
from pathlib import Path

from tracktemplate.application.b8_checkpoint_source import THROUGH_X9_SHA256
from tracktemplate.application.b8_crossing_tail_source import _within_fit_limit
from tracktemplate.application.b8_heel_source import MODEL_SHA256
from tracktemplate.application.chair_catalogue import _json, _read


FRONT_ROWS = (
    ("J1/rail-1", "S1", 17),
    ("J1/rail-4", "S1", 17),
    ("J2/rail-1", "S1J", 22),
    ("J2/rail-4", "S1J", 22),
)
CHAIR_LAYERS = (
    ("B8SwitchFrontChair01", "J1 — S1 rail 1", 17),
    ("B8SwitchFrontChair02", "J1 — S1 rail 4", 17),
    ("B8SwitchFrontChair03", "J2 — S1J rail 1", 22),
    ("B8SwitchFrontChair04", "J2 — S1J rail 4", 22),
)
SOLID_COUNT = 78
FIT_EVIDENCE_SHA256 = (
    "25cefe61312451bab330fa3353bf50879a59262471681a6ba60eb3cbf7a4866f"
)


def _fit_bytes(directory):
    data = _read(Path(directory).absolute() / "switch-front-fit.json")
    if len(data) != 20_246 or sha256(data).hexdigest() != FIT_EVIDENCE_SHA256:
        raise ValueError("The reviewed B8 switch-front fit has changed.")
    return data


def verify_b8_switch_front(directory):
    """Recheck the reviewed fit without reading its geometry records."""
    _fit_bytes(directory)


def read_b8_switch_front(directory):
    """Return the four pinned chair poses after checking their fit records."""
    fit = _json(_fit_bytes(directory))
    if (fit["status"] != "PASS_OFFLINE_B8_SWITCH_FRONT_DONOR_FIT"
            or fit["checkpoint_sha256"] != THROUGH_X9_SHA256
            or fit["inputs_sha256"][
                "b8-heel-closure-native/inputs/Straight-B8-Normal-20-chairs.FCStd"
            ] != MODEL_SHA256
            or fit["recorded_fit_limit_mm_exclusive"] != 0.05
            or not math.isfinite(fit["J1_to_S1_x_separation_mm"])
            or fit["J1_to_S1_x_separation_mm"] <= 0
            or set(fit["rows"]) != {row[0] for row in FRONT_ROWS}):
        raise ValueError("The B8 switch front must use the verified guides and fit.")
    poses = {}
    for owner, family, solids in FRONT_ROWS:
        timber, rail = owner.split("/")
        row = fit["rows"][owner]
        pose = row["pose"]
        if (pose["family"] != family or pose["timber"] != timber
                or pose["rail_code"] != int(rail[-1])
                or len(pose["fixings"]) != 3 or row["solid_count"] != solids
                or not math.isfinite(row["minimum_base_timber_edge_gap_mm"])
                or row["minimum_base_timber_edge_gap_mm"] <= 0
                or not _within_fit_limit(row["upper_depth_by_component_mm"])
                or not row["bearing"] or any(
                    not math.isfinite(seat["finite_area_mm2"])
                    or seat["finite_area_mm2"] <= 0 for seat in row["bearing"].values()
                )):
            raise ValueError(f"The reviewed B8 switch-front fit differs at {owner}.")
        poses[owner] = pose
    return poses
