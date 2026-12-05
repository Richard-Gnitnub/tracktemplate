"""Read the reviewed local fit records for the Normal B8 crossing tail."""

from hashlib import sha256
import math
from pathlib import Path

from tracktemplate.application.b8_heel_source import MODEL_SHA256
from tracktemplate.application.chair_catalogue import _json, _read


# (archived owner, family, native solid occurrences). The Normal B8 source
# names the final two crossing timbers X8 and X9.
TAIL_ROWS = (
    ("X6-C/rail-1", "S1", 17), ("X6-C/paired", "DD", 33),
    ("X6-C/rail-4", "S1", 17), ("X7-D/rail-1", "S1", 17),
    ("X7-D/paired", "EF", 33), ("X7-D/rail-4", "S1", 17),
    ("X8/rail-1", "S1", 17), ("X8/rail-2", "L1", 23),
    ("X8/rail-3", "L1", 23), ("X8/rail-4", "S1", 17),
    ("X9/rail-1", "S1J", 22), ("X9/rail-2", "S1J", 22),
    ("X9/rail-3", "S1J", 22), ("X9/rail-4", "S1J", 22),
)
CHAIR_LAYERS = tuple(
    (f"B8TailChair{index:02d}",
     f"{row.split('/')[0]} — {family} {row.split('/')[1].replace('-', ' ')}",
     solids)
    for index, (row, family, solids) in enumerate(TAIL_ROWS, 1)
)
CHAIR_NAMES = tuple(name for name, _label, _solids in CHAIR_LAYERS)
SOLID_COUNT = sum(row[2] for row in TAIL_ROWS)
FIT_EVIDENCE_SHA256 = (
    "3e7c0342daeeb7b5125bde359eefba79774ea63a7ad95ff34c827b630a3ce70b"
)
_INPUTS = (
    ("donor-fit-offline.json", 76295,
     "cfe1f7948879f6f8c719e146dd7e11b80cfecd678c47e35c2bdbc3a2c4b0c281"),
    ("paired-vee-framed-faces.json", 4713394,
     "bed58fbbfe65d58772df62e5ab1b465d6173105c895cff8303867f4b915bd23d"),
    ("paired-fit-interfaces.json", 38193,
     "96df92a10b5a15111aef939f9393b60939d027806b3ec5c8edfa2bb93a8d3937"),
)
_FIT_LIMIT_MM = 0.05


def _check(condition, message):
    if not condition:
        raise ValueError(message)


def _pinned_inputs(directory):
    folder = Path(directory).absolute()
    _check(folder.is_dir() and folder.resolve() == folder,
           "The B8 tail input folder must be a directory without links.")
    for name, size, digest in _INPUTS:
        data = _read(folder / name)
        _check(len(data) == size and sha256(data).hexdigest() == digest,
               f"The reviewed B8 tail input has changed: {name}.")
        yield data


def verify_b8_crossing_tail(directory):
    """Confirm the exact fit inputs again without parsing their geometry."""
    for _data in _pinned_inputs(directory):
        pass


def _within_fit_limit(bounds):
    return bool(bounds) and all(
        math.isfinite(value) and value < _FIT_LIMIT_MM
        for parts in bounds.values() for value in parts.values()
    )


def read_b8_crossing_tail(directory):
    """Return the fixed donor poses and paired components, with no CAD work."""
    donors, faces, trial = map(_json, _pinned_inputs(directory))
    _check(
        donors["source_archive"]["sha256"] == trial["archive"]["sha256"]
        == MODEL_SHA256
        and donors["recorded_fit_limit_mm_exclusive"] == _FIT_LIMIT_MM
        and trial["gate"]["positive_overlap_limit_mm_exclusive"] == _FIT_LIMIT_MM,
        "The tail fit must use the verified B8 guide datum and fit limit.",
    )
    poses, paired = {}, {}
    for owner, family, solids in TAIL_ROWS:
        timber, role = owner.split("/")
        if role == "paired":
            row = trial["rows"][timber]
            _check(
                row["family"] == family
                and row["paired_component_count"] == len(faces[timber]) == solids
                and row["base_margin_mm"] > 0
                and not row["missing_neutral_boundaries"]
                and _within_fit_limit(row["unintended_overlap_depth_bound_mm"])
                and all(area > 0 for contacts in row["foot_contact_mm2"].values()
                        for area in contacts.values())
                and all(value > 0 for value in
                        row["retained_donor_xy_or_z_separation_mm"].values()),
                f"The reviewed B8 paired tail fit differs at {timber}.",
            )
            paired[owner] = faces[timber]
        else:
            row = donors["rows"][owner]
            pose = row["pose"]
            _check(
                pose["family"] == family and pose["timber"] == timber
                and pose["rail_code"] == int(role[-1])
                and len(pose["fixings"]) == (4 if family == "L1" else 3)
                and row["minimum_base_timber_edge_gap_mm"] > 0
                and _within_fit_limit(row["upper_depth_by_component_mm"])
                and all(seat["finite_area_mm2"] > 0
                        for seat in row["bearing"].values()),
                f"The reviewed B8 donor tail fit differs at {owner}.",
            )
            poses[owner] = pose
    return poses, paired
