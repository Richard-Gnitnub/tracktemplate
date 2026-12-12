#!/usr/bin/env python3
"""Check XO-001 STL evidence with synthetic binary meshes."""

from hashlib import sha256
from pathlib import Path
from struct import pack
import sys
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from check_xo001_stl_evidence import (  # noqa: E402
    XO001_STL_BASENAME,
    check_xo001_stl_files,
    read_stl_reference,
)


def _facet(normal=(0, 0, 1), first=(0, 0, 0),
           second=(2, 1, 0), third=(0, 3, 1)):
    return pack("<12fH", *normal, *first, *second, *third, 0)


# A binary STL may have a header that begins with the ASCII solid keyword.
HEADER = b"solid synthetic binary fixture".ljust(80, b"\0")
COUNT = 9320
FACET = _facet()
PAYLOAD = HEADER + pack("<I", COUNT) + COUNT * FACET


def _moved_bound(dimension, select, shift):
    points = ((0, 0, 0), (2, 1, 0), (0, 3, 1))
    bound = select(point[dimension] for point in points)
    moved = []
    for point in points:
        vertex = list(point)
        if vertex[dimension] == bound:
            vertex[dimension] += shift
        moved.append(vertex)
    return PAYLOAD[:84] + COUNT * _facet((0, 0, 1), *moved)


class CheckXo001StlEvidence(unittest.TestCase):
    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.directory = Path(scratch.name)
        self.output = self.directory / XO001_STL_BASENAME
        self.output.write_bytes(PAYLOAD)
        self.reference = read_stl_reference(self.output)

    def _check(self, payload):
        self.output.write_bytes(payload)
        return check_xo001_stl_files(self.directory, self.reference)

    def test_measures_binary_stl_and_records_provenance(self):
        self.assertEqual(self.reference, {
            "encoding": "binary",
            "facets": 9320,
            "bounds_mm": [[0, 2], [0, 3], [0, 1]],
            "bytes": 466084,
            "sha256": sha256(PAYLOAD).hexdigest(),
            "exact_unique_vertices": 3,
        })
        changed_facet = _facet(first=(0.125, 0.125, 0.125))
        alternate = PAYLOAD[:84] + changed_facet + PAYLOAD[84 + len(FACET):]
        self.assertEqual(self._check(alternate), {
            **self.reference,
            "sha256": sha256(alternate).hexdigest(),
            "exact_unique_vertices": 4,
            "max_bound_delta_mm": 0,
        })
        self.assertFalse({"FreeCAD", "Part", "Mesh", "PySide6"}
                         & sys.modules.keys())

    def test_rejects_bad_binary_length_and_count(self):
        for payload in (b"solid ascii\nendsolid ascii\n", PAYLOAD[:-1],
                        PAYLOAD + b"\0", PAYLOAD[:82]):
            with self.subTest(size=len(payload)):
                with self.assertRaisesRegex(ValueError, "binary length"):
                    self._check(payload)
        wrong_count = PAYLOAD[:80] + pack("<I", COUNT - 1) + PAYLOAD[84:]
        with self.assertRaisesRegex(ValueError, "9320 XO-001 STL facets"):
            self._check(wrong_count)

    def test_rejects_nonfinite_normal_or_vertex(self):
        for facet in (_facet(normal=(float("nan"), 0, 1)),
                      _facet(second=(2, float("inf"), 0))):
            payload = PAYLOAD[:84] + facet + PAYLOAD[84 + len(FACET):]
            with self.assertRaisesRegex(ValueError, "non-finite vector"):
                self._check(payload)

    def test_rejects_collinear_or_repeated_vertices(self):
        for third in ((0, 0, 0), (4, 2, 0)):
            with self.subTest(third=third):
                facet = _facet(third=third)
                payload = PAYLOAD[:84] + facet + PAYLOAD[84 + len(FACET):]
                with self.assertRaisesRegex(ValueError, "degenerate facet"):
                    self._check(payload)

    def test_rejects_empty_three_dimensional_bounds(self):
        planar = PAYLOAD[:84] + COUNT * _facet(third=(0, 3, 0))
        with self.assertRaisesRegex(ValueError, "empty three-dimensional"):
            self._check(planar)

    def test_compares_all_six_bounds_within_tolerance(self):
        for dimension in range(3):
            for side, sign in ((min, -1), (max, 1)):
                with self.subTest(dimension=dimension, side=side.__name__):
                    evidence = self._check(
                        _moved_bound(dimension, side, sign * 0.03125),
                    )
                    self.assertEqual(evidence["max_bound_delta_mm"], 0.03125)
                    with self.assertRaisesRegex(ValueError, "bounds differ"):
                        self._check(
                            _moved_bound(dimension, side, sign * 0.0625),
                        )

    def test_rejects_malformed_reference(self):
        for invalid in (
            {"facets": 9319}, {"facets": 9320.0}, {"encoding": "ascii"},
            {"bounds_mm": [[0, 2], [0, 3]]},
            {"bounds_mm": [[0, 2], [True, 3], [0, 1]]},
            {"bounds_mm": [[0, 2], [0, float("nan")], [0, 1]]},
            {"bounds_mm": [[0, 2], [0, 3], [1, 0]]},
        ):
            with self.subTest(invalid=invalid):
                with self.assertRaisesRegex(ValueError, "reference"):
                    check_xo001_stl_files(
                        self.directory, {**self.reference, **invalid},
                    )

    def test_rejects_extra_files_or_indirect_payload(self):
        csv = self.directory / "inventory.csv"
        csv.write_text("Format,Status\n")
        with self.assertRaisesRegex(ValueError, "one XO-001 STL file"):
            check_xo001_stl_files(self.directory, self.reference)
        csv.unlink()
        with TemporaryDirectory() as other:
            target = Path(other) / self.output.name
            self.output.rename(target)
            self.output.symlink_to(target)
            with self.assertRaisesRegex(ValueError, "regular XO-001 STL file"):
                check_xo001_stl_files(self.directory, self.reference)


if __name__ == "__main__":
    unittest.main()
