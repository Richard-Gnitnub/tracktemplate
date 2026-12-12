"""Inspect the bounded XO-001 STL payload without loading the CAD host."""

from hashlib import sha256
from math import isfinite
from pathlib import Path
from struct import Struct


XO001_STL_BASENAME = (
    "Straight_Integrated_managed_crossover_Set_001_"
    "Integrated_Crossover_Template_01.stl"
)
_FACET_COUNT = 9320
_TOLERANCE_MM = 0.05
_COUNT = Struct("<I")
_FACET = Struct("<12fH")
_HEADER_BYTES = 80 + _COUNT.size
_FILE_BYTES = _HEADER_BYTES + _FACET_COUNT * _FACET.size


def read_stl_reference(path):
    """Read one complete binary STL and measure the XO-001 mesh."""
    path = Path(path)
    if (path.name != XO001_STL_BASENAME or path.is_symlink()
            or not path.is_file()):
        raise ValueError("Expected the regular XO-001 STL file")
    with path.open("rb") as stream:
        data = stream.read(_FILE_BYTES + 1)
    if len(data) != _FILE_BYTES:
        raise ValueError("The XO-001 STL binary length differs")
    if _COUNT.unpack_from(data, 80)[0] != _FACET_COUNT:
        raise ValueError(f"Expected {_FACET_COUNT} XO-001 STL facets")

    vertices = set()
    for facet in _FACET.iter_unpack(data[_HEADER_BYTES:]):
        if not all(map(isfinite, facet[:12])):
            raise ValueError("The XO-001 STL has a non-finite vector")
        first, second, third = facet[3:6], facet[6:9], facet[9:12]
        ux, uy, uz = (b - a for a, b in zip(first, second, strict=True))
        vx, vy, vz = (c - a for a, c in zip(first, third, strict=True))
        cross = (uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx)
        if not any(cross):
            raise ValueError("The XO-001 STL has a degenerate facet")
        vertices.update((first, second, third))

    bounds = [[min(axis), max(axis)] for axis in zip(*vertices, strict=True)]
    if any(lower >= upper for lower, upper in bounds):
        raise ValueError("The XO-001 STL has empty three-dimensional bounds")
    return {
        "encoding": "binary",
        "facets": _FACET_COUNT,
        "bounds_mm": bounds,
        "bytes": len(data),
        "sha256": sha256(data).hexdigest(),
        "exact_unique_vertices": len(vertices),
    }


def _reference_bounds(reference):
    if (not isinstance(reference, dict)
            or reference.get("encoding") != "binary"
            or type(reference.get("facets")) is not int
            or reference["facets"] != _FACET_COUNT):
        raise ValueError("Invalid XO-001 STL reference metadata")
    bounds = reference.get("bounds_mm")
    if not isinstance(bounds, (list, tuple)) or len(bounds) != 3:
        raise ValueError("Invalid XO-001 STL reference bounds")
    try:
        for axis in bounds:
            if (not isinstance(axis, (list, tuple)) or len(axis) != 2
                    or not all(type(value) in (int, float) and isfinite(value)
                               for value in axis)
                    or axis[0] >= axis[1]):
                raise ValueError("Invalid XO-001 STL reference bounds")
    except OverflowError as error:
        raise ValueError("Invalid XO-001 STL reference bounds") from error
    return bounds


def check_xo001_stl_files(directory, reference):
    """Check the single STL output against retained facet count and bounds."""
    directory = Path(directory)
    if (directory.is_symlink() or not directory.is_dir()
            or {path.name for path in directory.iterdir()}
            != {XO001_STL_BASENAME}):
        raise ValueError("Expected one XO-001 STL file and no other output")
    metrics = read_stl_reference(directory / XO001_STL_BASENAME)
    bounds = metrics["bounds_mm"]
    expected = _reference_bounds(reference)
    max_delta = max(
        abs(value - target)
        for actual, retained in zip(bounds, expected, strict=True)
        for value, target in zip(actual, retained, strict=True)
    )
    if max_delta > _TOLERANCE_MM:
        raise ValueError("The XO-001 STL bounds differ from the reference")
    return {**metrics, "max_bound_delta_mm": max_delta}
