#!/usr/bin/env python3
"""Check XO-001 DXF evidence with synthetic geometry and no CAD runtime."""

from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from check_xo001_dxf_evidence import (  # noqa: E402
    XO001_DXF_BASENAME,
    check_xo001_dxf_files,
    read_xo001_dxf_reference,
)


def _line(index, *, start_x=None):
    y = index % 7
    return (
        f"0\nLINE\n5\n{index + 1:X}\n330\nAB01\n100\nAcDbEntity\n"
        "8\nTemporaryProductionExport_0123abcd_0\n100\nAcDbLine\n"
        f"10\n{index if start_x is None else start_x}\n20\n{y}\n30\n0\n"
        f"11\n{index}.25\n21\n{y}.125\n31\n0\n"
    )


def _section(name, content=""):
    return f"0\nSECTION\n2\n{name}\n{content}0\nENDSEC\n"


def _payload(lines):
    header = "9\n$ACADVER\n1\nAC1014\n9\n$INSUNITS\n70\n4\n9\n$MEASUREMENT\n70\n1\n"
    return "".join((
        "999\nInert DXF fixture\n",
        _section("HEADER", header),
        _section("CLASSES"),
        _section("TABLES"),
        _section("BLOCKS", "0\nBLOCK\n0\nENDBLK\n0\nBLOCK\n0\nENDBLK\n"),
        _section("ENTITIES", "".join(lines)),
        _section("OBJECTS"),
        "0\nEOF\n",
    )).encode("ascii")


LINES = tuple(_line(index) for index in range(2331))
PAYLOAD = _payload(LINES)


class CheckXo001DxfEvidence(unittest.TestCase):
    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.folder = Path(scratch.name)
        self.output = self.folder / XO001_DXF_BASENAME
        self.output.write_bytes(PAYLOAD)
        self.reference = read_xo001_dxf_reference(self.output)

    def _check(self, content, *, reference=None):
        self.output.write_bytes(content)
        return check_xo001_dxf_files(
            self.folder, self.reference if reference is None else reference,
        )

    def test_checks_exact_file_and_ordered_geometry(self):
        self.assertEqual(self.reference["ordered_lines_mm"][0], ["0", "0", "0", "0.25", "0.125", "0"])
        alternate = PAYLOAD.replace(b"0123abcd", b"fedc4321").replace(b"\n", b"\r\n")
        self.assertEqual(self._check(alternate), {
            "line_count": 2331,
            "units": 4,
            "measurement": 1,
            "acadver": "AC1014",
            "bounds_mm": [["0", "2330.25"], ["0", "6.125"]],
            "bytes": len(alternate),
            "sha256": sha256(alternate).hexdigest(),
            "max_endpoint_delta_mm": "0",
            "max_bound_delta_mm": "0",
        })
        self.assertFalse({"FreeCAD", "Part", "importDXF", "PySide6"} & sys.modules.keys())

    def test_accepts_exact_tolerance_at_an_interior_endpoint(self):
        changed = _line(1000, start_x="1000.05")
        evidence = self._check(PAYLOAD.replace(LINES[1000].encode(), changed.encode()))
        self.assertEqual(Decimal(evidence["max_endpoint_delta_mm"]), Decimal("0.05"))
        self.assertEqual(Decimal(evidence["max_bound_delta_mm"]), Decimal(0))

    def test_accepts_z_noise_within_tolerance(self):
        payload = PAYLOAD.replace(b"30\n0\n", b"30\n0.01\n", 1)
        evidence = self._check(payload)
        self.assertEqual(Decimal(evidence["max_endpoint_delta_mm"]), Decimal("0.01"))
        self.assertEqual(Decimal(evidence["max_bound_delta_mm"]), Decimal(0))

    def test_rejects_endpoint_drift_and_reordering_with_same_bounds(self):
        changed = _line(1000, start_x="1000.050000001")
        for payload in (
            PAYLOAD.replace(LINES[1000].encode(), changed.encode()),
            _payload((LINES[1], LINES[0], *LINES[2:])),
        ):
            with self.subTest(payload_length=len(payload)):
                with self.assertRaisesRegex(ValueError, "ordered LINE geometry"):
                    self._check(payload)

    def test_rejects_wrong_duplicate_or_misplaced_units(self):
        units = b"9\n$INSUNITS\n70\n4\n"
        for payload, diagnostic in (
            (PAYLOAD.replace(units, units.replace(b"\n4\n", b"\n1\n")), "INSUNITS"),
            (PAYLOAD.replace(units, units * 2), "INSUNITS"),
            (PAYLOAD.replace(units, b"").replace(b"2\nOBJECTS\n", b"2\nOBJECTS\n" + units), "INSUNITS"),
            (PAYLOAD.replace(b"AC1014", b"AC1015"), "ACADVER"),
            (PAYLOAD.replace(b"70\n1\n", b"70\n0\n", 1), "MEASUREMENT"),
        ):
            with self.subTest(diagnostic=diagnostic):
                with self.assertRaisesRegex(ValueError, diagnostic):
                    self._check(payload)

    def test_rejects_wrong_entities_descriptors_and_data(self):
        for payload, diagnostic in (
            (_payload(LINES[:-1]), "2331 complete"),
            (PAYLOAD.replace(b"0\nLINE\n", b"0\nARC\n", 1), "descriptor"),
            (PAYLOAD.replace(b"5\n2\n", b"5\n1\n", 1), "descriptor"),
            (PAYLOAD.replace(b"8\nTemporaryProductionExport_0123abcd_0\n",
                             b"8\nTemporaryProductionExport_1234abcd_0\n", 1), "one layer"),
            (PAYLOAD.replace(b"10\n0\n", b"11\n0\n", 1), "descriptor"),
            (PAYLOAD.replace(b"0\nBLOCK\n", b"0\nBLOCK\n0\nLINE\n", 1), "BLOCKS geometry"),
        ):
            with self.subTest(diagnostic=diagnostic):
                with self.assertRaisesRegex(ValueError, diagnostic):
                    self._check(payload)

    def test_rejects_nonfinite_out_of_tolerance_and_degenerate_lines(self):
        for payload, diagnostic in (
            (PAYLOAD.replace(b"10\n0\n", b"10\nNaN\n", 1), "finite decimal"),
            (PAYLOAD.replace(b"10\n0\n", b"10\n1_000\n", 1), "finite decimal"),
            (PAYLOAD.replace(b"30\n0\n", b"30\n0.051\n", 1), "ordered LINE geometry"),
            (PAYLOAD.replace(b"11\n0.25\n21\n0.125\n31\n0\n",
                             b"11\n0\n21\n0\n31\n0.01\n", 1), "distinct XY"),
        ):
            with self.subTest(diagnostic=diagnostic):
                with self.assertRaisesRegex(ValueError, diagnostic):
                    self._check(payload)

    def test_rejects_incomplete_or_nested_sections(self):
        for payload, diagnostic in (
            (PAYLOAD[:-6], "file boundary"),
            (PAYLOAD + b"unexpected\n", "incomplete text groups"),
            (PAYLOAD.replace(b"0\nENDSEC\n", b"", 1), "nested or incomplete section"),
            (PAYLOAD.replace(b"2\nENTITIES\n", b"2\nOBJECTS\n", 1), "unexpected or incomplete sections"),
            (PAYLOAD.replace(b"999\n", b"9_99\n", 1), "invalid group code"),
        ):
            with self.subTest(diagnostic=diagnostic):
                with self.assertRaisesRegex(ValueError, diagnostic):
                    self._check(payload)

    def test_rejects_unexpected_files_and_indirect_input(self):
        csv = self.folder / "inventory.csv"
        csv.write_text("Unexpected inventory\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "and no other output"):
            check_xo001_dxf_files(self.folder, self.reference)
        csv.unlink()
        with TemporaryDirectory() as source:
            target = Path(source) / "other.dxf"
            self.output.rename(target)
            self.output.symlink_to(target)
            with self.assertRaisesRegex(ValueError, "regular XO-001 DXF"):
                check_xo001_dxf_files(self.folder, self.reference)

    def test_rejects_reference_without_complete_consistent_geometry(self):
        nonplanar = ["0", "0", "0.01", "0.25", "0.125", "0"]
        for reference, diagnostic in (
            ({}, "every ordered LINE"),
            ({**self.reference, "line_count": 2331.0}, "metadata differs"),
            ({**self.reference, "bounds_mm": [["0", "10"], ["0", "6.125"]]}, "metadata differs"),
            ({**self.reference, "ordered_lines_mm": [
                nonplanar, *self.reference["ordered_lines_mm"][1:],
            ]}, "zero-Z plane"),
        ):
            with self.subTest(diagnostic=diagnostic):
                with self.assertRaisesRegex(ValueError, diagnostic):
                    self._check(PAYLOAD, reference=reference)


if __name__ == "__main__":
    unittest.main()
