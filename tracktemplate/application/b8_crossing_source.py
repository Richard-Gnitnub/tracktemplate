"""Read retained B8 crossing reference shapes from the reviewed archive."""

from tracktemplate.application.b8_heel_source import (
    GUIDE_NAMES as _GUIDE_NAMES,
    _read_reviewed_brep_members,
)


MODEL_BYTES = 7_232_052
MODEL_SHA256 = (
    "d5c927f12e4aef2601f06ed519a15e6c36f25c2c2ffa1187e1b3ea8a675f227d"
)
FIT_EVIDENCE_SHA256 = (
    "a32b5a20d82eef05d3c1000addaffd965a834077f2258e33f0063c385d247fe7"
)
GUIDE_NAMES = _GUIDE_NAMES
GUIDE_SHA256 = {
    "B8RailGuides": (
        "6f6980ebe806336601d1bdb83a2e2ebfdb85b0e3744ab0775430caf7f8e1c020"
    ),
    "B8TimberGuides": (
        "7fe829fa34b9795e59352e320c96743846bace864edb1dd0f557b8951f4ea6fa"
    ),
}

# The archived objects have identity outer placements. Their BReps contain
# the verified world geometry, including each constituent's position.
SOURCE_PLACEMENT_MATRIX = (
    1.0, 0.0, 0.0, 0.0,
    0.0, 1.0, 0.0, 0.0,
    0.0, 0.0, 1.0, 0.0,
    0.0, 0.0, 0.0, 1.0,
)

# Object name, archived label and solid count from the independent readback.
CHAIR_LAYERS = (
    ("B8WingChair01", "X1-Z — main-CCL", 33),
    ("B8WingChair02", "X1-Z — rail-2", 23),
    ("B8WingChair03", "X1-Z — rail-3", 22),
    ("B8WingChair04", "X1-Z — turnout-CCR", 33),
    ("B8WingChair05", "X2-Y — main-CC", 33),
    ("B8WingChair06", "X2-Y — paired", 33),
    ("B8WingChair07", "X2-Y — turnout-CC", 33),
    ("B8WingChair08", "X3-X — main-CC", 33),
    ("B8WingChair09", "X3-X — paired", 33),
    ("B8WingChair10", "X3-X — turnout-CC", 33),
    ("B8VeeChair01", "X4-A — paired", 42),
    ("B8VeeChair02", "X5-B — paired", 43),
    ("B8VeeChair03", "X4-A — main-CC", 33),
    ("B8VeeChair04", "X4-A — turnout-CC", 33),
    ("B8VeeChair05", "X5-B — main-CCR", 33),
    ("B8VeeChair06", "X5-B — turnout-CCL", 33),
)
CHAIR_NAMES = tuple(name for name, _, _ in CHAIR_LAYERS)
SOLID_COUNT = 526


def read_b8_crossing_model(model_path) -> dict[str, str]:
    """Return the two guides and 16 chair BReps in their reviewed order."""
    return _read_reviewed_brep_members(
        model_path, MODEL_BYTES, MODEL_SHA256, (*GUIDE_NAMES, *CHAIR_NAMES),
        "16-assembly B8 FreeCAD file",
    )
