#!/usr/bin/env python3
"""Check the scoped Core writer without importing FreeCAD or the B15 host."""

import ast
import csv
import os
from pathlib import Path
import re
import sys
import tempfile
from types import SimpleNamespace
from unittest.mock import patch
import uuid
from xml.etree import ElementTree


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tracktemplate.adapters.freecad import (  # noqa: E402
    core_generated_export as writer,
)


_EXPORTER_NAMES = {
    "dxf": "importDXF", "svg": "importSVG", "stl": "Mesh", "step": "Part",
}
_DXF = ("0\r\nSECTION\r\n2\r\nHEADER\r\n9\r\n$INSUNITS\r\n70\r\n0\r\n"
        "0\r\nENDSEC\r\n0\r\nSECTION\r\n2\r\nENTITIES\r\n"
        "0\r\nLINE\r\n10\r\n0\r\n20\r\n0\r\n11\r\n25\r\n21\r\n8\r\n"
        "0\r\nENDSEC\r\n0\r\nEOF\r\n").encode("ascii")
_SVG = (b'<svg xmlns="http://www.w3.org/2000/svg" width="25mm" '
        b'height="0mm" viewBox="0 0 25 0"><path d="M0 0 L25 0"/></svg>')
_NORMAL_SVG = (b'<svg xmlns="http://www.w3.org/2000/svg" width="25mm" '
               b'height="8mm" viewBox="0 0 25 8"><path d="M0 0 L25 8"/>'
               b'</svg>')
_PAYLOADS = {"dxf": _DXF, "svg": _SVG, "stl": b"solid sample\n",
             "step": b"ISO-10303-21;\n"}


def _b15_format_oracle():
    """Use only the frozen pure file functions as offline comparison code."""
    source = ROOT / (
        "model_railway_curve_template_multitrack_v10_2a8a7b15_"
        "chair_performance_and_representation.FCMacro"
    )
    constants = {
        "GEOMETRY_TOLERANCE", "SVG_MINIMUM_VIEWBOX_SPAN",
        "EXPORT_MANIFEST_FIELDS",
    }
    functions = {
        "ensure_dxf_millimetre_units", "validate_dxf_export_bounds",
        "_format_svg_number", "repair_svg_degenerate_viewbox",
        "validate_svg_millimetre_scale", "validate_svg_export_bounds",
        "_temporary_export_path", "write_export_manifest",
    }
    tree = ast.parse(source.read_bytes(), filename=str(source))
    selected = [node for node in tree.body if (
        isinstance(node, ast.FunctionDef) and node.name in functions
        or isinstance(node, ast.Assign) and len(node.targets) == 1
        and isinstance(node.targets[0], ast.Name)
        and node.targets[0].id in constants
    )]
    assert len(selected) == len(constants) + len(functions)
    namespace = {
        "re": re, "ET": ElementTree, "os": os, "csv": csv, "uuid": uuid,
    }
    exec(compile(ast.Module(selected, []), str(source), "exec"), namespace)
    return SimpleNamespace(**namespace)


class Shape:
    """Represent only the copied-geometry and topology operations in scope."""

    def __init__(self, heights, *, closed=False, solid=False, spans=(25.0, 8.0)):
        self.Vertexes = [SimpleNamespace(Point=SimpleNamespace(z=z))
                         for z in heights]
        self.Edges = [SimpleNamespace(isClosed=lambda: closed)]
        self.Wires = self.Edges if closed else []
        self.Solids = [object()] if solid else []
        self.BoundBox = SimpleNamespace(XLength=spans[0], YLength=spans[1])

    def isNull(self):
        return False

    def copy(self):
        return Shape(self.heights(), closed=bool(self.Wires),
                     solid=bool(self.Solids),
                     spans=(self.BoundBox.XLength, self.BoundBox.YLength))

    def translate(self, vector):
        assert vector[:2] == (0.0, 0.0)
        for vertex in self.Vertexes:
            vertex.Point.z += vector[2]

    def heights(self):
        return [vertex.Point.z for vertex in self.Vertexes]


class TemporaryDocument:
    Temporary = True

    def __init__(self):
        self.objects = {}
        self.recomputes = 0

    def getObject(self, name):
        return self.objects.get(name)

    def addObject(self, type_id, name):
        assert type_id == "Part::Feature"
        assert name not in self.objects
        obj = SimpleNamespace(Name=name)
        self.objects[name] = obj
        return obj

    def recompute(self):
        self.recomputes += 1
        return True


def _record(name, *, category="Engraving", heights=(2.02, 2.02), spans=(25.0, 8.0)):
    return {
        "shape": Shape(heights, closed=category == "CuttingProfile",
                       solid=category == "Solid", spans=spans),
        "category": category, "source_name": name,
        "source_label": f"Label for {name}",
    }


def _write(format_key, destination, records, *, payload=None, document=None):
    document = document if document is not None else TemporaryDocument()
    original = [record["shape"].heights() for record in records]
    seen = []

    def module(name):
        def native_export(objects, path):
            assert name == _EXPORTER_NAMES[format_key]
            assert path == str(destination) and document.recomputes == 1
            assert len(objects) == len(records)
            for index, (obj, record) in enumerate(
                zip(objects, records, strict=True),
            ):
                assert document.getObject(obj.Name) is obj
                assert re.fullmatch(
                    rf"TemporaryProductionExport_[0-9a-f]{{8}}_{index}",
                    obj.Name,
                )
                assert obj.Label == record["source_label"]
                assert obj.Shape is not record["shape"]
                expected = original[index]
                if format_key in {"dxf", "svg"}:
                    expected = [0.0] * len(expected)
                assert obj.Shape.heights() == expected
            seen.append(name)
            content = _PAYLOADS[format_key] if payload is None else payload
            Path(path).write_bytes(content)

        return SimpleNamespace(export=native_export)

    modules = {name: module(name) for name in _EXPORTER_NAMES.values()}
    modules["FreeCAD"] = SimpleNamespace(Vector=lambda *values: values)
    with patch.dict(sys.modules, modules):
        writer.write_core_generated_export(document, {
            "format": format_key, "records": records,
        }, destination)
    assert seen == [_EXPORTER_NAMES[format_key]]
    assert [record["shape"].heights() for record in records] == original


def _refuse(operation, error_type, diagnostic):
    try:
        operation()
    except error_type as error:
        assert diagnostic in str(error), error
    else:
        raise AssertionError(f"Expected refusal: {diagnostic}")


def validate():
    oracle = _b15_format_oracle()
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        for format_key, payload in _PAYLOADS.items():
            category = ("Solid" if format_key in {"stl", "step"}
                        else "CuttingProfile")
            records = [_record("first", category=category),
                       _record("second", category=category)]
            output = root / ("staged." + format_key)
            _write(format_key, output, records)
            expected = root / ("oracle." + format_key)
            expected.write_bytes(payload)
            if format_key == "dxf":
                oracle.ensure_dxf_millimetre_units(expected)
                assert oracle.validate_dxf_export_bounds(output) == {
                    "x_span": 25.0, "y_span": 8.0, "maximum_radius": 0.0,
                }
            elif format_key == "svg":
                assert oracle.repair_svg_degenerate_viewbox(expected)
                assert oracle.validate_svg_export_bounds(output) == {
                    "x_span": 25.0, "y_span": 1.0,
                }
            assert output.read_bytes() == expected.read_bytes(), format_key

        shape = _record("centreline")
        svg = root / "ordinary.svg"
        _write("svg", svg, [shape], payload=_NORMAL_SVG)
        assert svg.read_bytes() == _NORMAL_SVG
        _refuse(lambda: _write("dxf", root / "broken.dxf", [shape],
                              payload=b"AutoCAD Binary DXF\x00"),
                ValueError, "binary DXF")
        _refuse(lambda: _write("dxf", root / "empty.dxf", [shape],
                              payload=b"0\nEOF\n"),
                ValueError, "no geometry entities")
        _refuse(lambda: _write("svg", root / "unitless.svg", [shape],
                              payload=_NORMAL_SVG.replace(b"mm", b"")),
                ValueError, "millimetre page dimensions")
        nonplanar = _record("sloped", heights=(0.0, 2.0))
        refused = root / "sloped.svg"
        _refuse(lambda: _write("svg", refused, [nonplanar]),
                ValueError, "not planar in XY")
        assert not refused.exists()
        assert nonplanar["shape"].heights() == [0.0, 2.0]
        # A positive SVG page can be repaired even when the source has no
        # projected geometry. Refuse such a source before any writer runs.
        refused = root / "no-xy-extent.svg"
        for spans in ((0.0, 0.0), (float("nan"), 8.0), (25.0, float("inf"))):
            record = _record("No usable extent", spans=spans)
            _refuse(lambda: _write("svg", refused, [record]),
                    ValueError, "no usable X or Y extent")
            assert not refused.exists()
        horizontal = _record("Horizontal centreline", spans=(25.0, 0.0))
        _write("svg", root / "horizontal.svg", [horizontal])
        editable = TemporaryDocument()
        editable.Temporary = False
        _refuse(lambda: _write("dxf", root / "editable.dxf", [shape],
                              document=editable),
                ValueError, "requires a temporary document")
        assert not editable.objects and not editable.recomputes

        rows = [{"Generated object name": "Shape, café",
                 "Export status": "Success"}]
        staged_csv = root / "manifest.csv"
        expected_csv = root / "oracle.csv"
        writer.write_core_export_csv(staged_csv, rows)
        oracle.write_export_manifest(expected_csv, rows)
        original = staged_csv.read_bytes()
        assert original == expected_csv.read_bytes()
        assert original.startswith(b"\xef\xbb\xbf")
        _refuse(lambda: writer.write_core_export_csv(staged_csv, []),
                FileExistsError, "manifest.csv")
        assert staged_csv.read_bytes() == original
    print("Core generated export writer validation passed")


if __name__ == "__main__":
    validate()
