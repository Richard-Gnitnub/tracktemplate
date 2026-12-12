"""Inspect one XO-001 DXF export without using the native writer."""

from decimal import Decimal, DecimalException
from hashlib import sha256
from itertools import batched
from pathlib import Path
import re


XO001_DXF_BASENAME = (
    "Straight_Integrated_managed_crossover_Set_001_"
    "Integrated_Crossover_Template_01.dxf"
)
_LINE_COUNT = 2331
_TOLERANCE_MM = Decimal("0.05")
_HEADERS = {"$ACADVER": (1, "AC1014"), "$INSUNITS": (70, "4"), "$MEASUREMENT": (70, "1")}
_SECTIONS = ("HEADER", "CLASSES", "TABLES", "BLOCKS", "ENTITIES", "OBJECTS")
_LINE_CODES = (0, 5, 330, 100, 8, 100, 10, 20, 30, 11, 21, 31)
_LAYER = re.compile(r"TemporaryProductionExport_[0-9a-f]{8}_0")
_HANDLE = re.compile(r"[0-9A-F]+")
_NUMBER = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")


def _read_file(path):
    path = Path(path)
    if path.name != XO001_DXF_BASENAME or path.is_symlink() or not path.is_file():
        raise ValueError("Expected the regular XO-001 DXF file")
    return path.read_bytes()


def _sections(data):
    lines = data.splitlines()
    if not lines or len(lines) % 2 or b"\0" in data:
        raise ValueError("The XO-001 DXF has incomplete text groups")
    codes = lines[::2]
    if any(not code.strip().isdigit() for code in codes):
        raise ValueError("The XO-001 DXF has an invalid group code")
    try:
        pairs = [
            (int(code), value.decode("latin-1").strip())
            for code, value in zip(codes, lines[1::2], strict=True)
        ]
    except ValueError as error:
        raise ValueError("The XO-001 DXF has an invalid group code") from error
    sections = {}
    start = int(pairs[0][0] == 999)
    for name in _SECTIONS:
        if pairs[start:start + 2] != [(0, "SECTION"), (2, name)]:
            raise ValueError("The XO-001 DXF has unexpected or incomplete sections")
        try:
            end = pairs.index((0, "ENDSEC"), start + 2)
        except ValueError as error:
            raise ValueError("The XO-001 DXF has an incomplete section") from error
        section = pairs[start + 2:end]
        if any(type_code == 0 and value in {"SECTION", "EOF"} for type_code, value in section):
            raise ValueError("The XO-001 DXF has a nested or incomplete section")
        sections[name] = section
        start = end + 1
    if pairs[start:] != [(0, "EOF")]:
        raise ValueError("The XO-001 DXF has an incomplete file boundary")
    return sections


def _coordinate(value):
    if not isinstance(value, str) or _NUMBER.fullmatch(value) is None:
        raise ValueError("Expected a finite decimal XO-001 DXF coordinate")
    try:
        return Decimal(value)
    except DecimalException as error:
        raise ValueError("Expected a finite decimal XO-001 DXF coordinate") from error


def _line(values):
    if not isinstance(values, (tuple, list)) or len(values) != 6:
        raise ValueError("Expected two XYZ endpoints for the XO-001 DXF LINE")
    coordinates = tuple(_coordinate(value) for value in values)
    if coordinates[:2] == coordinates[3:5]:
        raise ValueError("Expected an XO-001 DXF LINE with distinct XY endpoints")
    return coordinates


def _require_reference_plane(lines):
    if any(line[2] != 0 or line[5] != 0 for line in lines):
        raise ValueError("Expected the retained XO-001 DXF LINEs in the zero-Z plane")


def _line_bounds(lines):
    bounds = []
    for axis in range(2):
        coordinates = [line[index] for line in lines for index in (axis, axis + 3)]
        bounds.append((min(coordinates), max(coordinates)))
    if any(low >= high for low, high in bounds):
        raise ValueError("Expected nonempty XO-001 DXF bounds")
    return bounds


def _read_geometry(data):
    sections = _sections(data)
    header = sections["HEADER"]
    for name, expected in _HEADERS.items():
        values = [header[index + 1:index + 2] for index, pair in enumerate(header)
                  if pair == (9, name)]
        if values != [[expected]]:
            raise ValueError(f"The XO-001 DXF requires {name}={expected[1]}")
    if [value for code, value in sections["BLOCKS"] if code == 0] != [
        "BLOCK", "ENDBLK", "BLOCK", "ENDBLK",
    ]:
        raise ValueError("The XO-001 DXF has unexpected BLOCKS geometry")

    records = sections["ENTITIES"]
    if len(records) != _LINE_COUNT * len(_LINE_CODES):
        raise ValueError(f"Expected {_LINE_COUNT} complete XO-001 DXF LINE records")
    handles = set()
    owners = set()
    layers = set()
    lines = []
    for record in batched(records, len(_LINE_CODES)):
        codes, values = zip(*record, strict=True)
        entity, handle, owner, entity_class, layer, line_class, *coordinates = values
        if (codes != _LINE_CODES or (entity, entity_class, line_class)
                != ("LINE", "AcDbEntity", "AcDbLine")
                or not _HANDLE.fullmatch(handle) or not _HANDLE.fullmatch(owner)
                or not _LAYER.fullmatch(layer) or handle in handles):
            raise ValueError("Unexpected XO-001 DXF LINE descriptor")
        handles.add(handle)
        owners.add(owner)
        layers.add(layer)
        lines.append(_line(coordinates))
    if len(owners) != 1 or len(layers) != 1:
        raise ValueError("The XO-001 DXF cutting lines require one owner and one layer")
    return lines, _line_bounds(lines)


def _geometry_fields(bounds):
    return {
        "line_count": _LINE_COUNT,
        "units": 4,
        "measurement": 1,
        "acadver": "AC1014",
        "bounds_mm": [[str(value) for value in axis] for axis in bounds],
    }


def read_xo001_dxf_reference(path):
    """Return JSON-ready geometry for one retained DXF file."""
    lines, bounds = _read_geometry(_read_file(path))
    _require_reference_plane(lines)
    return {
        **_geometry_fields(bounds),
        "ordered_lines_mm": [[str(value) for value in line] for line in lines],
    }


def _maximum_delta(actual, expected):
    try:
        return max(abs(value - target)
                   for row, reference in zip(actual, expected, strict=True)
                   for value, target in zip(row, reference, strict=True))
    except DecimalException as error:
        raise ValueError("The XO-001 DXF coordinate difference is invalid") from error


def check_xo001_dxf_files(directory, reference):
    """Check the one output file and compare every ordered LINE endpoint."""
    directory = Path(directory)
    if (directory.is_symlink() or not directory.is_dir()
            or {path.name for path in directory.iterdir()} != {XO001_DXF_BASENAME}):
        raise ValueError("Expected one XO-001 DXF file and no other output")
    content = _read_file(directory / XO001_DXF_BASENAME)
    lines, bounds = _read_geometry(content)

    reference_lines = reference.get("ordered_lines_mm") if isinstance(reference, dict) else None
    if not isinstance(reference_lines, list) or len(reference_lines) != _LINE_COUNT:
        raise ValueError("The XO-001 DXF reference must give every ordered LINE")
    reference_lines = [_line(line) for line in reference_lines]
    _require_reference_plane(reference_lines)
    reference_bounds = _line_bounds(reference_lines)
    if any(type(reference.get(key)) is not type(value) or reference[key] != value
           for key, value in _geometry_fields(reference_bounds).items()):
        raise ValueError("The XO-001 DXF reference metadata differs from its geometry")

    endpoint_delta = _maximum_delta(lines, reference_lines)
    bound_delta = _maximum_delta(bounds, reference_bounds)
    if endpoint_delta > _TOLERANCE_MM or bound_delta > _TOLERANCE_MM:
        raise ValueError("The XO-001 DXF ordered LINE geometry differs from the reference")
    return {
        **_geometry_fields(bounds),
        "bytes": len(content),
        "sha256": sha256(content).hexdigest(),
        "max_endpoint_delta_mm": str(endpoint_delta),
        "max_bound_delta_mm": str(bound_delta),
    }
