"""Check STEP containers and readback evidence for the two SET-001 files."""

from collections.abc import Mapping
from decimal import Decimal
from hashlib import sha256
from math import isfinite
from pathlib import Path
import re


STEP_FILES = frozenset({
    "Curve_Set_001_Combined_Solid_Assembly.step",
    "Curve_Set_001_Track_Template_Compound.step",
})
_EXPECTED_SOLIDS = 2
_REFERENCE_TOLERANCE_MM = Decimal("0.05")
_TEXT = re.compile(rb"/\*.*?\*/|'(?:[^']|'')*'", re.DOTALL)
_ENTITY = re.compile(rb"#([0-9]+)\s*=\s*(.+)", re.DOTALL)
_SOLID = re.compile(
    rb"MANIFOLD_SOLID_BREP\s*\(\s*''\s*,\s*#[0-9]+\s*\)",
)


def check_step_file(path):
    """Return the evidence for a complete, regular SET-001 Part 21 file."""
    path = Path(path)
    if path.name not in STEP_FILES or path.is_symlink() or not path.is_file():
        raise ValueError("Expected a regular SET-001 STEP file")
    content = path.read_bytes()
    # Remove text and comments before looking for section or entity names.
    # An entity name inside a header string is not a solid declaration.
    code = _TEXT.sub(
        lambda match: b"''" if match[0].startswith(b"'") else b" ",
        content,
    ).upper()
    unquoted = code.replace(b"''", b"")
    if any(marker in unquoted for marker in (b"'", b"/*", b"*/")):
        raise ValueError("The STEP file has unfinished text or a comment")
    records = [record.strip() for record in code.split(b";")]
    if (records[:2] != [b"ISO-10303-21", b"HEADER"]
            or records[-3:] != [b"ENDSEC", b"END-ISO-10303-21", b""]):
        raise ValueError("The STEP file has an incomplete Part 21 envelope")
    try:
        header_end = records.index(b"ENDSEC", 2)
    except ValueError as error:
        raise ValueError("The STEP file has an incomplete header") from error
    if (records[header_end:header_end + 2] != [b"ENDSEC", b"DATA"]
            or not any(re.match(rb"FILE_SCHEMA\s*\(", record)
                       for record in records[2:header_end])):
        raise ValueError("The STEP file lacks complete HEADER and DATA sections")
    solid_ids = set()
    for record in records[header_end + 2:-3]:
        entity = _ENTITY.fullmatch(record)
        if entity is None:
            raise ValueError("The STEP DATA section has an incomplete record")
        if _SOLID.fullmatch(entity[2]):
            entity_id = int(entity[1])
            if entity_id in solid_ids:
                raise ValueError("The STEP DATA section repeats a solid record")
            solid_ids.add(entity_id)
    if len(solid_ids) != _EXPECTED_SOLIDS:
        raise ValueError("Expected two STEP solid declarations")
    return {
        "bytes": len(content), "sha256": sha256(content).hexdigest(),
        "solid_entities": len(solid_ids),
    }


def _decimal_bounds(bounds):
    if not isinstance(bounds, (tuple, list)) or len(bounds) != 3:
        raise ValueError("Expected three STEP bounding axes")
    result = []
    for axis in bounds:
        if (not isinstance(axis, (tuple, list)) or len(axis) != 2
                or not all(type(value) in (int, float) and isfinite(value)
                           for value in axis) or axis[0] >= axis[1]):
            raise ValueError("Expected finite, nonempty STEP bounds")
        result.append(tuple(Decimal(str(value)) for value in axis))
    return result


def check_step_shape(shape, expected):
    """Check valid two-solid readback and its bounds in millimetres."""
    if (not isinstance(expected, Mapping)
            or type(expected.get("solids")) is not int
            or expected["solids"] != _EXPECTED_SOLIDS):
        raise ValueError("The STEP reference must describe two solids")
    reference = _decimal_bounds(expected.get("bounds_mm"))
    if shape.isNull() or not shape.isValid():
        raise ValueError("The STEP readback shape is empty or invalid")
    solids = len(shape.Solids)
    if solids != _EXPECTED_SOLIDS:
        raise ValueError("The STEP readback must contain two solids")
    box = shape.BoundBox
    bounds = [
        [float(box.XMin), float(box.XMax)],
        [float(box.YMin), float(box.YMax)],
        [float(box.ZMin), float(box.ZMax)],
    ]
    for actual_axis, expected_axis in zip(
        _decimal_bounds(bounds), reference, strict=True,
    ):
        if any(
            abs(actual - target) > _REFERENCE_TOLERANCE_MM
            for actual, target in zip(actual_axis, expected_axis, strict=True)
        ):
            raise ValueError("STEP readback bounds differ from the reference")
    return {"solids": solids, "bounds_mm": bounds}
