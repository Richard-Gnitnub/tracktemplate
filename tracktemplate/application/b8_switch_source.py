"""Read the fitted S1–S10 B8 shapes from the reviewed reference archive."""

from tracktemplate.application.b8_heel_source import (
    GUIDE_NAMES as GUIDE_NAMES,
    MODEL_BYTES as MODEL_BYTES,
    MODEL_SHA256 as MODEL_SHA256,
    _read_reviewed_brep_members,
    _read_reviewed_model_bytes,
)


FIT_EVIDENCE_SHA256 = (
    "8ff4a9d906bfd880b28d670ed93153277d970ac07b324bec1b61129de91cd25d"
)

# The whole-file hash binds the archived geometry and its outer placement.
SOURCE_PLACEMENT_MATRIX = (
    1.0, 0.0, 0.0, 0.0,
    0.0, 1.0, 0.0, 0.0,
    0.0, 0.0, 1.0, 0.0,
    0.0, 0.0, 0.0, 1.0,
)

# Object name, archive label and independently verified solid count.
CHAIR_LAYERS = (
    ("B8PS1Main", "S1 P chair (main side)", 23),
    ("B8PS1Turnout", "S1 P chair (turnout side)", 23),
    ("B8PS2Main", "S2 P chair (main side)", 23),
    ("B8PS2Turnout", "S2 P chair (turnout side)", 23),
    ("B8PS3Main", "S3 P chair (main side)", 23),
    ("B8PS3Turnout", "S3 P chair (turnout side)", 23),
    ("B8PS4Main", "S4 P chair (main side)", 23),
    ("B8PS4Turnout", "S4 P chair (turnout side)", 23),
    ("B8PS5Main", "S5 P chair (main side)", 23),
    ("B8PS5Turnout", "S5 P chair (turnout side)", 23),
    ("B8PS6Main", "S6 P chair (main side)", 23),
    ("B8PS6Turnout", "S6 P chair (turnout side)", 23),
    ("B8BlockS7Rail1", "S7 1P block slide chair (main side)", 31),
    ("B8BlockS7Rail4", "S7 1P block slide chair (turnout side)", 31),
    ("B8BlockS8Rail1", "S8 2P block slide chair (main side)", 31),
    ("B8BlockS8Rail4", "S8 2P block slide chair (turnout side)", 31),
    ("B8BlockS9Rail1", "S9 3P block heel chair (main side)", 33),
    ("B8BlockS9Rail4", "S9 3P block heel chair (turnout side)", 33),
    ("B8BlockS10Rail1", "S10 4P block heel chair (main side)", 33),
    ("B8BlockS10Rail4", "S10 4P block heel chair (turnout side)", 33),
)
CHAIR_NAMES = tuple(name for name, _label, _count in CHAIR_LAYERS)
SOLID_COUNT = 532


def read_b8_switch_model(model_path) -> dict[str, str]:
    """Return the two guides and 20 detached BReps in timber order."""
    return _read_reviewed_brep_members(
        model_path, MODEL_BYTES, MODEL_SHA256, (*GUIDE_NAMES, *CHAIR_NAMES),
        "20-chair B8 FreeCAD file",
    )


def verify_b8_switch_model(model_path) -> None:
    """Recheck the archive identity without opening ZIP members."""
    _read_reviewed_model_bytes(
        model_path, MODEL_BYTES, MODEL_SHA256, "20-chair B8 FreeCAD file",
    )
