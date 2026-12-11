"""Serialize prepared production records from an isolated document."""

import csv
import importlib
from math import isfinite
from pathlib import Path
import re
import uuid
from xml.etree import ElementTree


CORE_EXPORTER_MODULES = (
    ("dxf", "importDXF"), ("svg", "importSVG"), ("stl", "Mesh"), ("step", "Part"),
)
_PLANAR_TOLERANCE_MM = 0.001
_GEOMETRY_TOLERANCE_MM = 1.0e-8
_SVG_ZERO_SPAN = 1.0e-12
_SVG_MINIMUM_VIEWBOX_SPAN = 1.0
_PHYSICAL_MM = r"([+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+))mm"
_CSV_FIELDS = (
    "Macro version",
    "Export date and time",
    "Template-set identifier",
    "Generated object name",
    "Generated object role",
    "Track number",
    "Platform number",
    "Platform name",
    "Section number",
    "Travel-order number",
    "Export format",
    "Export filename",
    "Full export path",
    "Section length",
    "Template thickness",
    "Platform thickness",
    "Formation-board thickness",
    "Joint type",
    "Fixing-hole diameter",
    "Export status",
    "Error message",
)


def available_core_formats():
    """Check the stock writer for each format without starting an export."""
    available = []
    for fmt, name in CORE_EXPORTER_MODULES:
        try:
            module = importlib.import_module(name)
        except (ImportError, OSError, RuntimeError):
            continue
        if callable(getattr(module, "export", None)):
            available.append(fmt)
    return tuple(available)


def _shape_copy(record, format_key):
    # Preserve B15 validate_export_record and flatten_shape_to_xy for the
    # three admitted Core record categories.
    source = record["shape"]
    category = record["category"]
    if source.isNull():
        raise ValueError("The Core export record has no shape.")
    if format_key in {"stl", "step"}:
        if category != "Solid" or not source.Solids:
            raise ValueError("STL and STEP require solid geometry.")
        return source.copy()
    if category not in {"CuttingProfile", "Engraving"} or not source.Edges:
        raise ValueError("DXF and SVG require planar profile geometry.")
    if category == "CuttingProfile" and not all(
        item.isClosed() for item in (source.Wires or source.Edges)
    ):
        raise ValueError("The cutting profile contains an open wire.")
    heights = [float(vertex.Point.z) for vertex in source.Vertexes]
    if (not heights or not all(map(isfinite, heights))
            or max(heights) - min(heights) > _PLANAR_TOLERANCE_MM):
        raise ValueError("The Core export profile is not planar in XY.")
    # Preserve B15 preflight_metadata_and_geometry's EMPTY_2D_BOUNDS check
    # before SVG repair can make a degenerate output page appear usable.
    bounds = source.BoundBox
    spans = (float(bounds.XLength), float(bounds.YLength))
    if not all(map(isfinite, spans)) or max(spans) <= _GEOMETRY_TOLERANCE_MM:
        raise ValueError("The planar output has no usable X or Y extent.")
    shape = source.copy()
    height = float(shape.Vertexes[0].Point.z)
    if abs(height) > _GEOMETRY_TOLERANCE_MM:
        from FreeCAD import Vector

        shape.translate(Vector(0.0, 0.0, -height))
    return shape


def _export_objects(document, records, format_key):
    # B15 _create_temporary_export_objects supplies the original labels and
    # name pattern. CoreExportDocument owns and closes the complete document.
    objects = []
    for index, record in enumerate(records):
        shape = _shape_copy(record, format_key)
        base = f"TemporaryProductionExport_{uuid.uuid4().hex[:8]}_{index}"
        name = base
        suffix = 1
        while document.getObject(name) is not None:
            name = f"{base}_{suffix:03d}"
            suffix += 1
        obj = document.addObject("Part::Feature", name)
        if document.getObject(name) is not obj:
            raise RuntimeError("The Core export object was not registered.")
        obj.Label = str(record.get("source_label") or record["source_name"])
        obj.Shape = shape
        objects.append(obj)
    if document.recompute() is False:
        raise RuntimeError("The temporary Core export recompute failed.")
    return objects


def _dxf_pairs(path):
    raw = path.read_bytes()
    if raw.startswith(b"AutoCAD Binary DXF"):
        raise ValueError("Core export cannot verify a binary DXF file.")
    try:
        text = raw.decode("utf-8")
        encoding = "utf-8"
    except UnicodeDecodeError:
        text = raw.decode("latin-1")
        encoding = "latin-1"
    lines = text.splitlines()
    if not lines or len(lines) % 2:
        raise ValueError("The DXF exporter produced incomplete group data.")
    pairs = [lines[i:i + 2] for i in range(0, len(lines), 2)]
    newline = "\r\n" if "\r\n" in text else "\n"
    return pairs, encoding, newline


def _set_dxf_millimetres(pairs):
    # B15 ensure_dxf_millimetre_units edits header values without touching
    # geometry. Preserve the same group order for an existing header.
    units = {"$INSUNITS": "4", "$MEASUREMENT": "1"}
    header_end = None
    in_header = False
    for index, (code, value) in enumerate(pairs):
        code, value = code.strip(), value.strip()
        if code == "0" and value.upper() == "SECTION":
            in_header = (
                index + 1 < len(pairs)
                and pairs[index + 1][0].strip() == "2"
                and pairs[index + 1][1].strip().upper() == "HEADER"
            )
        elif code == "0" and value.upper() == "ENDSEC" and in_header:
            header_end = index
            break
        elif in_header and code == "9" and value in units:
            if index + 1 == len(pairs) or pairs[index + 1][0].strip() != "70":
                raise ValueError(
                    f"The DXF header value for {value} is invalid."
                )
            pairs[index + 1][1] = units.pop(value)
    if in_header and header_end is None:
        raise ValueError("The DXF exporter produced an incomplete header.")
    additions = [pair for key, value in units.items()
                 for pair in (["9", key], ["70", value])]
    if header_end is None:
        pairs[:0] = [["0", "SECTION"], ["2", "HEADER"],
                     *additions, ["0", "ENDSEC"]]
    else:
        pairs[header_end:header_end] = additions


def _validate_dxf_bounds(pairs):
    # B15 validate_dxf_export_bounds checks measurable DXF entities. Apply
    # it to the staged payload, before the complete set can be published.
    in_entities = False
    entities = 0
    x_values, y_values, radii = [], [], []
    for index, (code, value) in enumerate(pairs):
        code, value = int(code.strip()), value.strip().upper()
        if code == 0 and value == "SECTION":
            in_entities = (
                index + 1 < len(pairs)
                and pairs[index + 1][0].strip() == "2"
                and pairs[index + 1][1].strip().upper() == "ENTITIES"
            )
        elif code == 0 and value == "ENDSEC":
            in_entities = False
        elif in_entities:
            if code == 0 and value != "SEQEND":
                entities += 1
            if 10 <= code <= 18 or 20 <= code <= 28 or code == 40:
                number = float(value)
                if not isfinite(number):
                    raise ValueError("The DXF geometry has non-finite bounds.")
                if code < 20:
                    x_values.append(number)
                elif code < 40:
                    y_values.append(number)
                else:
                    radii.append(abs(number))
    if not entities:
        raise ValueError("The DXF file contains no geometry entities.")
    x_span = max(x_values) - min(x_values) if x_values else 0.0
    y_span = max(y_values) - min(y_values) if y_values else 0.0
    if max(x_span, y_span, max(radii, default=0.0)) <= _GEOMETRY_TOLERANCE_MM:
        raise ValueError("The DXF geometry has empty bounds.")


def _prepare_dxf(path):
    pairs, encoding, newline = _dxf_pairs(path)
    _set_dxf_millimetres(pairs)
    _validate_dxf_bounds(pairs)
    with path.open("w", encoding=encoding, newline="") as stream:
        stream.write(newline.join(value for pair in pairs for value in pair))
        stream.write(newline)


def _svg_number(value):
    text = f"{value:.9f}".rstrip("0").rstrip(".")
    return "0" if text in {"", "-0"} else text


def _prepare_svg(path):
    # B15 repair_svg_degenerate_viewbox and validate_svg_export_bounds:
    # preserve scale when opening a zero-span page around line geometry.
    tree = ElementTree.parse(path)
    root = tree.getroot()
    dimensions = [re.fullmatch(_PHYSICAL_MM, root.get(axis, "").strip(), re.I)
                  for axis in ("width", "height")]
    if not all(dimensions):
        raise ValueError("The SVG file has no millimetre page dimensions.")
    physical = [float(match[1]) for match in dimensions]
    viewbox = root.get("viewBox", root.get("viewbox", "")).strip()
    fields = re.split(r"[ ,]+", viewbox)
    if len(fields) != 4:
        raise ValueError("The SVG file has no four-value viewBox.")
    values = [float(value) for value in fields]
    spans = values[2:]
    if (not all(map(isfinite, physical + values))
            or min(spans) < -_SVG_ZERO_SPAN):
        raise ValueError("The SVG viewBox has invalid bounds.")
    repair = [index for index, span in enumerate(spans)
              if span <= _SVG_ZERO_SPAN]
    if repair:
        scale = next((physical_mm / span for physical_mm, span in
                      zip(physical, spans, strict=True)
                      if span > _SVG_ZERO_SPAN
                      and physical_mm > _SVG_ZERO_SPAN), 1.0)
        for index in repair:
            values[index] -= 0.5 * _SVG_MINIMUM_VIEWBOX_SPAN
            values[index + 2] = _SVG_MINIMUM_VIEWBOX_SPAN
            physical[index] = _SVG_MINIMUM_VIEWBOX_SPAN * scale
    if min(*physical, *values[2:]) <= 0.0:
        raise ValueError("The SVG output page has empty bounds.")
    if repair:
        root.set("width", _svg_number(physical[0]) + "mm")
        root.set("height", _svg_number(physical[1]) + "mm")
        root.set("viewBox", " ".join(map(_svg_number, values)))
        root.attrib.pop("viewbox", None)
        if root.tag.startswith("{"):
            namespace = root.tag[1:].split("}", 1)[0]
            ElementTree.register_namespace("", namespace)
        tree.write(path, encoding="utf-8", xml_declaration=True)


def write_core_generated_export(document, task, path):
    """Write one task to staging, using only the owned temporary document."""
    if document.Temporary is not True:
        raise ValueError("The Core serializer requires a temporary document.")
    format_key = task["format"]
    path = Path(path)
    exporter_name = dict(CORE_EXPORTER_MODULES).get(format_key)
    if not exporter_name or path.suffix != "." + format_key:
        raise ValueError("The Core task has an unsupported format or path.")
    records = task["records"]
    if not records:
        raise ValueError("The Core task contains no export records.")
    # B15 dispatch_freecad_export selects the stock FreeCAD writer by format.
    exporter = importlib.import_module(exporter_name)
    objects = _export_objects(document, records, format_key)
    exporter.export(objects, str(path))
    if format_key == "dxf":
        _prepare_dxf(path)
    elif format_key == "svg":
        _prepare_svg(path)


def write_core_export_csv(path, rows):
    """Write the established Core CSV schema to an unoccupied staging path."""
    # B15 write_export_manifest sets the BOM, columns and LF endings. The
    # atomic file adapter already owns the private staging path.
    with open(path, "x", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=_CSV_FIELDS,
                                extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
