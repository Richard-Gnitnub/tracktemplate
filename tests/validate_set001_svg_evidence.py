#!/usr/bin/env python3
"""Check SET-001 SVG evidence with literal test files and no export call."""

from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from check_set001_svg_evidence import check_svg_evidence  # noqa: E402


_PAGES = {
    "Curve_Set_001_Track_Template_Compound.svg": [28, 16],
    "Curve_Set_001_Track_01_Centreline.svg": [25, 12],
    "Curve_Set_001_Track_02_Centreline.svg": [27, 15],
    "Curve_Set_001_Combined_Cutting_Profiles.svg": [28, 16],
    "Curve_Set_001_Combined_Engraving.svg": [27, 15],
}
_CENTRELINE = "Curve_Set_001_Track_01_Centreline.svg"
_COMBINED = "Curve_Set_001_Combined_Engraving.svg"
_MANIFEST = "Core_Dependency_Manifest.json"
_DRAWING = '<g><path d="M 1 1 L 4 8"/></g>'


def _svg(width, height, groups=1):
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{width}mm" height="{height}mm" '
        f'viewBox="0 0 {width} {height}">'
        + _DRAWING * groups + '</svg>'
    ).encode("ascii")


def _digest(path):
    return sha256(path.read_bytes()).hexdigest()


class CheckSvgEvidence(unittest.TestCase):
    """Build a disposable publication receipt and challenge each assertion."""

    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.parent = Path(scratch.name)
        self.stage = self.parent / ".tracktemplate_core_export_set_test"
        self.destination = self.parent / "Core_Export_test"
        self.stage.mkdir()
        for name, (width, height) in _PAGES.items():
            (self.stage / name).write_bytes(
                _svg(width, height, groups=2 if name == _COMBINED else 1),
            )
        self.write_manifest(self.stage)
        info = self.stage.stat()
        self.publication = {
            "stage": self.stage.name,
            "destination": self.destination.name,
            "inode": info.st_ino,
            "device": info.st_dev,
            "staged": self.file_digests(self.stage),
            "published": True,
        }
        # Promote literal files only. The native driver observes its own
        # no-replace rename and supplies that separate observation.
        self.stage.rename(self.destination)

    @staticmethod
    def file_digests(folder):
        return {path.name: _digest(path) for path in folder.iterdir()}

    @staticmethod
    def write_manifest(folder):
        items = [
            {"path": name, "format": "svg", "sha256": _digest(folder / name)}
            for name in _PAGES
        ]
        payload = json.dumps({"subject": {"artifacts": items}})
        (folder / _MANIFEST).write_text(payload, encoding="utf-8")

    def accept(self, claims=_PAGES):
        return check_svg_evidence(self.parent, self.publication, claims)

    def update_page(self, name, content):
        (self.destination / name).write_bytes(content)
        self.write_manifest(self.destination)
        self.publication["staged"] = self.file_digests(self.destination)

    def test_complete_bundle(self):
        evidence = self.accept()
        self.assertEqual(evidence.keys(), _PAGES.keys())
        for name, (width, height) in _PAGES.items():
            self.assertEqual(evidence[name]["view_box"], [0, 0, width, height])
            self.assertEqual(evidence[name]["geometry_groups"],
                             2 if name == _COMBINED else 1)
            self.assertEqual(evidence[name]["sha256"],
                             self.publication["staged"][name])
        self.assertEqual(self.file_digests(self.destination),
                         self.publication["staged"])
        self.assertFalse({"FreeCAD", "Part", "importSVG", "tracktemplate"}
                         & sys.modules.keys())

    def test_dimensions_and_scale(self):
        source = _svg(25, 12)
        for data, reason in (
            (b"<svg", "Invalid SVG XML"),
            (source.replace(b"25mm", b"25px"), "millimetre"),
            (source.replace(b"0 0 25 12", b"1 0 25 12"), "zero-origin"),
            (source.replace(b"0 0 25 12", b"0 0 25.01 12"), "1:1"),
            (source.replace(b"0 0 25 12", b"0 0 NaN 12"), "page frame"),
            (source.replace(b"0 0 25 12", b"0 0 2_5 12"), "page frame"),
            (_svg(0, 12), "page frame"),
            (_svg(25.051, 12), "dimensions differ"),
        ):
            with self.subTest(reason=reason):
                self.update_page(_CENTRELINE, data)
                with self.assertRaisesRegex(ValueError, reason):
                    self.accept()
        self.update_page(_CENTRELINE, _svg(25.05, 11.95))
        self.assertEqual(self.accept()[_CENTRELINE]["width_mm"], 25.05)

    def test_drawing_groups(self):
        self.update_page(_COMBINED, _svg(27, 15))
        with self.assertRaisesRegex(ValueError, "drawing groups"):
            self.accept()
        self.update_page(_COMBINED, _svg(27, 15, groups=2))
        self.update_page(_CENTRELINE, _svg(25, 12).replace(b" L 4 8", b""))
        with self.assertRaisesRegex(ValueError, "drawing groups"):
            self.accept()

    def test_exact_inventory(self):
        extra = self.destination / "inventory.csv"
        extra.write_bytes(b"unrequested\n")
        with self.assertRaisesRegex(ValueError, "exactly five SVGs"):
            self.accept()
        extra.unlink()
        (self.destination / _COMBINED).unlink()
        with self.assertRaisesRegex(ValueError, "exactly five SVGs"):
            self.accept()

    def test_manifest_binds_each_artifact(self):
        path = self.destination / _MANIFEST
        original = json.loads(path.read_bytes())
        entries = original["subject"]["artifacts"]
        for invalid in (
            [entries[0], *entries[:-1]],
            [{**entries[0], "format": "dxf"}, *entries[1:]],
            [{**entries[0], "sha256": "0" * 64}, *entries[1:]],
        ):
            with self.subTest(first_artifact=invalid[0]):
                payload = json.dumps({"subject": {"artifacts": invalid}})
                path.write_text(payload, encoding="utf-8")
                self.publication["staged"] = self.file_digests(
                    self.destination,
                )
                with self.assertRaisesRegex(ValueError, "files differ"):
                    self.accept()

    def test_publication_receipt(self):
        original = self.publication.copy()
        inode = self.destination.stat().st_ino
        for changes, reason in (
            ({"published": False}, "not observed"),
            ({"inode": inode + 1}, "staged directory"),
            ({"staged": {}}, "staged files"),
            ({"destination": "Core_Export_test/other"}, "destination"),
        ):
            with self.subTest(reason=reason):
                self.publication = original | changes
                with self.assertRaisesRegex(ValueError, reason):
                    self.accept()
        self.publication = original
        self.stage.symlink_to(self.parent / "missing-stage")
        with self.assertRaisesRegex(ValueError, "staging directory remains"):
            self.accept()

    def test_indirect_payload_is_rejected(self):
        item = self.destination / _CENTRELINE
        other = item.rename(self.parent / "page.svg")
        item.symlink_to(other)
        with self.assertRaisesRegex(ValueError, "indirect"):
            self.accept()


if __name__ == "__main__":
    unittest.main()
