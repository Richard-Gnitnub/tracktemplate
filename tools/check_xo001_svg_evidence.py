"""Read one XO-001 SVG publication and its optional production CSV."""

from collections.abc import Mapping
import csv
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from io import StringIO
from pathlib import Path
import re
from xml.etree import ElementTree


SVG_BASENAME = (
    "Straight_Integrated_managed_crossover_Set_001_Integrated_Crossover_Template_01.svg"
)
CSV_BASENAME = "Curve_Set_001_Selected_Objects_1652b8ca_Export_Manifest.csv"
CSV_FIELDS = (
    "Macro version", "Export date and time", "Template-set identifier",
    "Generated object name", "Generated object role", "Track number",
    "Platform number", "Platform name", "Section number", "Travel-order number",
    "Export format", "Export filename", "Full export path", "Section length",
    "Template thickness", "Platform thickness", "Formation-board thickness",
    "Joint type", "Fixing-hole diameter", "Export status", "Error message",
)
_SVG = "{http://www.w3.org/2000/svg}"
_NUMBER = r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?"
_COORDINATE = re.compile(_NUMBER)
_DIMENSION = re.compile(rf"({_NUMBER})mm")
_PROFILE_FRAME = re.compile(rf"translate\({_NUMBER},{_NUMBER}\) scale\(1,-1\)")
_TOLERANCE_MM = Decimal("0.05")
_SOURCE_VERSION = "10.2A8A7B15 CHAIR PERFORMANCE AND REPRESENTATION"
_SKIPPED_REASON = "No selected export format is compatible with this production record."


def _reference_size(reference):
    size = reference.get("svg_size_mm") if isinstance(reference, Mapping) else None
    if not isinstance(size, (list, tuple)) or len(size) != 2:
        raise ValueError("Missing XO-001 SVG reference dimensions")
    try:
        dimensions = tuple(Decimal(str(value)) for value in size)
    except InvalidOperation as error:
        raise ValueError("Invalid XO-001 SVG reference dimensions") from error
    if not all(value.is_finite() and value > 0 for value in dimensions):
        raise ValueError("Invalid XO-001 SVG reference dimensions")
    return dimensions


def _is_closed_polyline(path):
    tokens = path.get("d", "").split()
    explicitly_closed = bool(tokens and tokens[-1] == "Z")
    if explicitly_closed:
        tokens.pop()
    if len(tokens) < 9 or len(tokens) % 3 or tokens[0] != "M":
        return False
    if any(command != "L" for command in tokens[3::3]):
        return False
    if not all(map(_COORDINATE.fullmatch, tokens[1::3] + tokens[2::3])):
        return False
    points = tuple(zip(map(Decimal, tokens[1::3]), map(Decimal, tokens[2::3])))
    if not explicitly_closed and points[0] != points[-1]:
        return False
    if len(set(points)) < 3:
        return False
    edges = zip(points, points[1:] + points[:1])
    return sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in edges) != 0


def _svg_evidence(content, reference):
    target = _reference_size(reference)
    expected_paths = reference.get("closed_paths")
    if type(expected_paths) is not int or expected_paths != 5:
        raise ValueError("Invalid XO-001 SVG cutting-profile reference")
    try:
        root = ElementTree.fromstring(content)
    except ElementTree.ParseError as error:
        raise ValueError("Invalid XO-001 SVG XML") from error
    if root.tag != _SVG + "svg" or root.get("version") != "1.1":
        raise ValueError("Invalid XO-001 SVG root")
    measurements = [_DIMENSION.fullmatch(root.get(axis, ""))
                    for axis in ("width", "height")]
    if not all(measurements):
        raise ValueError("Missing XO-001 SVG millimetre page dimensions")
    size = tuple(Decimal(match[1]) for match in measurements)
    frame_fields = root.get("viewBox", "").split()
    if len(frame_fields) != 4 or not all(map(_COORDINATE.fullmatch, frame_fields)):
        raise ValueError("Invalid XO-001 SVG viewBox")
    frame = tuple(map(Decimal, frame_fields))
    if frame != (0, 0, *size) or min(size) <= 0:
        raise ValueError("XO-001 SVG must have a zero-origin 1:1 page frame")
    if any(abs(value - expected) > _TOLERANCE_MM
           for value, expected in zip(size, target, strict=True)):
        raise ValueError("XO-001 SVG page dimensions differ from the reference")

    if (len(root) != 1 or root[0].tag != _SVG + "g"
            or not _PROFILE_FRAME.fullmatch(root[0].get("transform", ""))):
        raise ValueError("Invalid XO-001 SVG cutting group or frame")
    group = root[0]
    paths = group.findall(_SVG + "path")
    if (len(paths) != expected_paths or len(group) != expected_paths + 1
            or group[-1].tag != _SVG + "title"
            or any(len(path) or "transform" in path.attrib
                   or not _is_closed_polyline(path) for path in paths)):
        raise ValueError("XO-001 SVG must contain five nonempty closed M/L cuts")
    return {"svg_size_mm": [float(value) for value in size],
            "view_box": [float(value) for value in frame],
            "closed_paths": len(paths)}


def _csv_evidence(content, final_svg):
    if not content.startswith(b"\xef\xbb\xbf"):
        raise ValueError("XO-001 CSV requires a UTF-8 BOM")
    try:
        stream = StringIO(content.decode("utf-8-sig"), newline="")
        rows = list(csv.reader(stream, strict=True))
    except (UnicodeError, csv.Error) as error:
        raise ValueError("Invalid XO-001 CSV encoding or records") from error
    if (len(rows) != 3 or tuple(rows[0]) != CSV_FIELDS
            or any(len(row) != len(CSV_FIELDS) for row in rows[1:])):
        raise ValueError("XO-001 CSV requires its exact header and two data rows")

    expected_rows = [
        {"Generated object name": "RailwayCrossoverIntegratedOutline_XO_001",
         "Generated object role": "CrossoverIntegratedHostOutline",
         "Export format": "SVG", "Export filename": SVG_BASENAME,
         "Full export path": str(final_svg), "Export status": "Success"},
        {"Generated object name": "RailwayCrossoverIntegratedTemplate_XO_001",
         "Generated object role": "CrossoverIntegratedHostTemplate",
         "Export status": "Skipped", "Error message": _SKIPPED_REASON},
    ]
    for row, expected in zip(rows[1:], expected_rows, strict=True):
        shared = {"Macro version": _SOURCE_VERSION, "Template-set identifier": "SET-001",
                  "Section length": "816.123"}
        identity = shared | expected
        if any(value != identity.get(field, "")
               for field, value in zip(CSV_FIELDS, row, strict=True)
               if field != "Export date and time"):
            raise ValueError(f"XO-001 CSV {expected['Export status']} row differs")
    return {"rows": len(expected_rows)}


def check_xo001_svg_files(folder, reference, *, include_csv, published_folder=None):
    """Return evidence for exact regular files in one published output folder."""
    folder = Path(folder).absolute()
    if not folder.is_dir() or folder.is_symlink() or type(include_csv) is not bool:
        raise ValueError("Invalid XO-001 SVG publication directory or CSV mode")
    expected = {SVG_BASENAME, CSV_BASENAME} if include_csv else {SVG_BASENAME}
    files = {path.name: path for path in folder.iterdir()}
    if files.keys() != expected:
        raise ValueError("XO-001 SVG publication has an unexpected file inventory")
    if any(path.is_symlink() or not path.is_file() for path in files.values()):
        raise ValueError("XO-001 SVG publication includes an indirect or nonregular file")

    contents = {name: path.read_bytes() for name, path in files.items()}
    evidence = {SVG_BASENAME: _svg_evidence(contents[SVG_BASENAME], reference)}
    if include_csv:
        csv_folder = folder if published_folder is None else Path(published_folder)
        if not csv_folder.is_absolute() or csv_folder.name != folder.name:
            raise ValueError("Invalid XO-001 CSV publication path")
        evidence[CSV_BASENAME] = _csv_evidence(
            contents[CSV_BASENAME], csv_folder / SVG_BASENAME,
        )
    for name, data in contents.items():
        evidence[name].update(bytes=len(data), sha256=sha256(data).hexdigest())
    return evidence
