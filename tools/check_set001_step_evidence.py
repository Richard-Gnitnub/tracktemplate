"""Check STEP containers and readback evidence for SET-001 and XO-001."""

from collections.abc import Mapping
from decimal import Decimal
from hashlib import sha256
from math import isfinite
from pathlib import Path
import re


# Phase 1 B14 Generate and final selected-export overwrite, respectively.
_B14_PRODUCT_COUNTERS = {
    "Curve_Set_001_Combined_Solid_Assembly.step": (2, 6),
    "Curve_Set_001_Track_Template_Compound.step": (1, 5),
}
STEP_FILES = frozenset(_B14_PRODUCT_COUNTERS)
XO001_STEP_BASENAME = (
    "Straight_Integrated_managed_crossover_Set_001_"
    "Integrated_Crossover_Template_01.step"
)
_EXPECTED_SOLIDS = 2
_XO001_SOLIDS = 3
_REFERENCE_TOLERANCE_MM = Decimal("0.05")
_TEXT = re.compile(rb"/\*.*?\*/|'(?:[^']|'')*'", re.DOTALL)
_ENTITY = re.compile(rb"#([0-9]+)\s*=\s*(.+)", re.DOTALL)
_SOLID = re.compile(
    rb"MANIFOLD_SOLID_BREP\s*\(\s*''\s*,\s*#[0-9]+\s*\)",
)
_FILE_TIME = re.compile(
    rb"^FILE_NAME\('Open CASCADE Shape Model','(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)',"
    rb"\('FreeCAD'\),\($", re.MULTILINE,
)
_REAL = rb"([+-]?\d+\.\d*(?:E[+-]?\d+)?)"
_DIRECTION = re.compile(
    rb"\n(#\d+) = DIRECTION\('',\(" + b",".join([_REAL] * 3) + rb"\)\)",
)


def check_step_file(path):
    """Return the evidence for a complete, regular SET-001 Part 21 file."""
    return _read_set001_step(path)[1]


def _read_set001_step(path):
    path = Path(path)
    if path.name not in STEP_FILES or path.is_symlink() or not path.is_file():
        raise ValueError("Expected a regular SET-001 STEP file")
    content = path.read_bytes()
    evidence = _step_file_evidence(content)
    if evidence["solid_entities"] != _EXPECTED_SOLIDS:
        raise ValueError("Expected two STEP solid declarations")
    return content, evidence


def _comparison_records(path):
    # Only the retained writer's layout is supported. Never split a comment
    # or quoted DATA value into apparent entity records.
    content, evidence = _read_set001_step(path)
    header, data = content.split(b"\nDATA;\n")
    if b"/*" in content or any(b";" in text[0] for text in _TEXT.finditer(data)):
        raise ValueError("Unsupported STEP record layout")
    times = _FILE_TIME.findall(header)
    if len(times) != 1:
        raise ValueError("Expected one FreeCAD FILE_NAME timestamp")
    return evidence["sha256"], _FILE_TIME.sub(b"FILE_NAME", header), times[0], data.split(b";")


def compare_step_records(reference, observed):
    """Report changed direction components without judging shape equivalence."""
    return _compare_step_records(reference, observed, b14_overwrite=False)


def compare_b14_overwrite(reference, overwrite):
    """Compare a final B14 selected export and report both PRODUCT counters."""
    return _compare_step_records(reference, overwrite, b14_overwrite=True)


def _check_product(records, counter):
    # Check the whole seventh DATA record, including both copies of
    # the counter, the translator version and the context reference.
    label = f"Open CASCADE STEP translator 7.8 {counter}".encode("ascii")
    expected = b"\n#7 = PRODUCT('%s',\n  '%s','',(#8))" % (label, label)
    if len(records) < 7 or records[6] != expected:
        raise ValueError("Unexpected STEP PRODUCT at DATA record 7")


def _compare_step_records(reference, observed, *, b14_overwrite):
    if Path(reference).name != Path(observed).name:
        raise ValueError("Expected matching SET-001 STEP filenames")
    old_hash, old_header, old_time, original = _comparison_records(reference)
    new_hash, new_header, new_time, output = _comparison_records(observed)
    if old_header != new_header:
        raise ValueError("STEP header differs outside the FILE_NAME timestamp")
    report = {
        "reference_sha256": old_hash, "observed_sha256": new_hash,
        "timestamp_changed": old_time != new_time,
    }
    if b14_overwrite:
        counters = _B14_PRODUCT_COUNTERS[Path(reference).name]
        _check_product(original, counters[0])
        _check_product(output, counters[1])
        report["product_counters"] = list(counters)
    changes = []
    for index, (left, right) in enumerate(zip(original, output, strict=True), 1):
        if left == right or (b14_overwrite and index == 7):
            continue
        before = _DIRECTION.fullmatch(left)
        after = _DIRECTION.fullmatch(right)
        if before is None or after is None or before[1] != after[1]:
            raise ValueError(f"Unexpected STEP difference at DATA record {index}")
        for component, axis in enumerate("XYZ", 2):
            if before[component] != after[component]:
                old = before[component].decode("ascii")
                new = after[component].decode("ascii")
                changes.append({
                    "entity": before[1].decode("ascii"), "axis": axis,
                    "before": old, "after": new,
                    "absolute_delta": str(abs(Decimal(new) - Decimal(old))),
                })
    report["changes"] = changes
    return report


def check_xo001_step_files(directory):
    """Check the one regular STEP file in a publication with CSV disabled."""
    directory = Path(directory)
    if (directory.is_symlink() or not directory.is_dir()
            or {entry.name for entry in directory.iterdir()}
            != {XO001_STEP_BASENAME}):
        raise ValueError("Expected one XO-001 STEP file and no other output")
    path = directory / XO001_STEP_BASENAME
    if path.is_symlink() or not path.is_file():
        raise ValueError("Expected a regular XO-001 STEP file")
    evidence = _step_file_evidence(path.read_bytes())
    if evidence["solid_entities"] != _XO001_SOLIDS:
        raise ValueError("Expected three XO-001 STEP solid declarations")
    return evidence


def _step_file_evidence(content):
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


def _shape_bounds(shape):
    box = shape.BoundBox
    return [
        [float(box.XMin), float(box.XMax)],
        [float(box.YMin), float(box.YMax)],
        [float(box.ZMin), float(box.ZMax)],
    ]


def _check_bounds(actual_bounds, reference, subject):
    for actual_axis, expected_axis in zip(
        _decimal_bounds(actual_bounds), reference, strict=True,
    ):
        if any(
            abs(actual - target) > _REFERENCE_TOLERANCE_MM
            for actual, target in zip(actual_axis, expected_axis, strict=True)
        ):
            raise ValueError(f"{subject} bounds differ from the reference")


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
    bounds = _shape_bounds(shape)
    _check_bounds(bounds, reference, "STEP readback")
    return {"solids": solids, "bounds_mm": bounds}


def check_xo001_step_shape(readback, source, expected):
    """Compare the linked solid and STEP readback to the retained reference."""
    if (not isinstance(expected, Mapping)
            or type(expected.get("solids")) is not int
            or expected["solids"] != _XO001_SOLIDS):
        raise ValueError("The XO-001 STEP reference must describe three solids")
    reference = _decimal_bounds(expected.get("bounds_mm"))
    evidence = {}
    for role, shape in (("source", source), ("readback", readback)):
        subject = f"XO-001 STEP {role}"
        if shape.isNull() or not shape.isValid():
            raise ValueError(f"The {subject} shape is empty or invalid")
        solids = len(shape.Solids)
        if solids != _XO001_SOLIDS:
            raise ValueError(f"The {subject} must contain three solids")
        bounds = _shape_bounds(shape)
        _check_bounds(bounds, reference, subject)
        evidence[role] = {"solids": solids, "bounds_mm": bounds}
    _check_bounds(
        evidence["readback"]["bounds_mm"],
        _decimal_bounds(evidence["source"]["bounds_mm"]),
        "XO-001 STEP readback against the linked solid",
    )
    return evidence
