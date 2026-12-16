#!/usr/bin/env python3
"""Exercise SET-001 and XO-001 STEP evidence with literals and inert shapes."""

from hashlib import sha256
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from check_set001_step_evidence import (  # noqa: E402
    XO001_STEP_BASENAME,
    check_step_file,
    check_step_shape,
    check_xo001_step_files,
    check_xo001_step_shape,
    compare_b14_overwrite,
    compare_step_records,
)


_INDIVIDUAL = "Curve_Set_001_Track_Template_Compound.step"
_COMBINED = "Curve_Set_001_Combined_Solid_Assembly.step"
_REFERENCE = {
    "solids": 2,
    "bounds_mm": [[0, 988.296355], [-66, 922.295255], [0, 1]],
}
_FIRST_SOLID = b"#1=MANIFOLD_SOLID_BREP('first',#3);"
_SECOND_SOLID = b"#2=MANIFOLD_SOLID_BREP('second',#4);"
_STEP = (
    b"ISO-10303-21;\nHEADER;\nFILE_SCHEMA(('EXAMPLE'));\nENDSEC;\nDATA;\n"
    + _FIRST_SOLID + b"\n" + _SECOND_SOLID + b"\n"
    b"#3=CLOSED_SHELL('',());\n#4=CLOSED_SHELL('',());\n"
    b"ENDSEC;\nEND-ISO-10303-21;\n"
)
_THIRD_SOLID = b"#5=MANIFOLD_SOLID_BREP('third',#6);\n#6=CLOSED_SHELL('',());\n"
_XO_STEP = _STEP.replace(b"#3=CLOSED_SHELL", _THIRD_SOLID + b"#3=CLOSED_SHELL")
_RECORDS = _STEP.replace(
    b"FILE_SCHEMA",
    b"FILE_NAME('Open CASCADE Shape Model','2026-09-27T12:16:51',('FreeCAD'),(\n"
    b"    'FreeCAD'),'processor','FreeCAD','Unknown');\nFILE_SCHEMA",
).replace(
    b"ENDSEC;\nEND-ISO",
    b"#5 = CARTESIAN_POINT('',(0.,1.,0.));\n"
    b"#6 = DIRECTION('',(1.,6.249996075684E-06,0.));\nENDSEC;\nEND-ISO",
)
_PRODUCT = (
    b"#7 = PRODUCT('Open CASCADE STEP translator 7.8 1',\n"
    b"  'Open CASCADE STEP translator 7.8 1','',(#8));\n"
    b"#8 = PRODUCT_CONTEXT('',#9,'mechanical');\n"
    b"#9 = APPLICATION_CONTEXT('design');\n"
)
_GENERATE = _RECORDS.replace(
    b"ENDSEC;\nEND-ISO", _PRODUCT + b"ENDSEC;\nEND-ISO",
)
_OVERWRITE = _GENERATE.replace(b"7.8 1", b"7.8 5")
_XO_REFERENCE = {
    "solids": 3,
    "bounds_mm": [[0, 988.296323], [-66, 922.295255], [0, 1]],
}


def _inert_shape(*, bounds=None, solids=2, valid=True, empty=False):
    axes = _REFERENCE["bounds_mm"] if bounds is None else bounds
    box = SimpleNamespace(**{
        name: coordinate
        for names, limits in zip(
            (("XMin", "XMax"), ("YMin", "YMax"), ("ZMin", "ZMax")), axes,
            strict=True,
        )
        for name, coordinate in zip(names, limits, strict=True)
    })
    return SimpleNamespace(
        isNull=lambda: empty, isValid=lambda: valid,
        Solids=[object() for _ in range(solids)], BoundBox=box,
    )


class CheckStepEvidence(unittest.TestCase):
    """Keep output inspection independent from the native writer and reader."""

    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.folder = Path(scratch.name)

    def _inspect(self, payload, name=_INDIVIDUAL):
        path = self.folder / name
        path.write_bytes(payload)
        return check_step_file(path)

    def test_both_filenames_and_content_identity(self):
        for name in (_INDIVIDUAL, _COMBINED):
            with self.subTest(name=name):
                self.assertEqual(self._inspect(_STEP, name), {
                    "bytes": len(_STEP),
                    "sha256": sha256(_STEP).hexdigest(),
                    "solid_entities": 2,
                })
        self.assertFalse(
            {"FreeCAD", "Part", "Mesh", "PySide6", "tracktemplate"}
            & sys.modules.keys()
        )

    def test_exact_regular_files(self):
        target = self.folder / "different.step"
        target.write_bytes(_STEP)
        with self.assertRaisesRegex(ValueError, "regular SET-001 STEP file"):
            check_step_file(target)
        linked = self.folder / _INDIVIDUAL
        linked.symlink_to(target)
        with self.assertRaisesRegex(ValueError, "regular SET-001 STEP file"):
            check_step_file(linked)

    def _pair(self, original, observed, reference_name, name):
        reference = self.folder / reference_name
        reference.write_bytes(original)
        directory = self.folder / "output"
        directory.mkdir(exist_ok=True)
        output = directory / name
        output.write_bytes(observed)
        return reference, output

    def _compare(self, observed, *, original=_RECORDS, name=_INDIVIDUAL):
        pair = self._pair(original, observed, _INDIVIDUAL, name)
        return compare_step_records(*pair)

    def test_b14_overwrite_reports_counters_and_direction_changes(self):
        for name, original, selected, counters in (
            (_INDIVIDUAL, _GENERATE, _OVERWRITE, [1, 5]),
            (_COMBINED, _GENERATE.replace(b"7.8 1", b"7.8 2"),
             _OVERWRITE.replace(b"7.8 5", b"7.8 6"), [2, 6]),
        ):
            with self.subTest(name=name):
                pair = self._pair(original, selected, name, name)
                with self.assertRaisesRegex(ValueError, "DATA record 7"):
                    compare_step_records(*pair)
                self.assertEqual(compare_b14_overwrite(*pair)["changes"], [])
                later = selected.replace(b"12:16:51", b"21:12:32")
                later = later.replace(b"075684E", b"07568E")
                pair = self._pair(original, later, name, name)
                report = compare_b14_overwrite(*pair)
                self.assertEqual(report["product_counters"], counters)
                self.assertTrue(report["timestamp_changed"])
                self.assertEqual(
                    report["reference_sha256"], sha256(original).hexdigest(),
                )
                self.assertEqual(
                    report["observed_sha256"], sha256(later).hexdigest(),
                )
                self.assertEqual(report["changes"], [{
                    "entity": "#6", "axis": "Y",
                    "before": "6.249996075684E-06",
                    "after": "6.24999607568E-06", "absolute_delta": "4E-18",
                }])

    def test_b14_overwrite_rejects_other_record_changes(self):
        cases = (
            (_GENERATE, _GENERATE),
            (_GENERATE, _OVERWRITE.replace(b"7.8 5", b"7.8 3")),
            (_GENERATE, _OVERWRITE.replace(b"7.8 5", b"7.8 6", 1)),
            (_GENERATE.replace(b"7.8 1", b"7.8 2"), _OVERWRITE),
            (_GENERATE, _OVERWRITE.replace(b"7.8 5", b"7.9 5")),
            (_GENERATE, _OVERWRITE.replace(b"(#8)", b"(#9)")),
            (_GENERATE, _OVERWRITE.replace(b"#7 =", b"#10 =")),
            (_GENERATE, _OVERWRITE.replace(b"0.,1.,0.", b"0.,2.,0.")),
            (_GENERATE, _OVERWRITE.replace(b"#8 =", b"#10=OTHER();\n#8 =")),
            (_GENERATE, _OVERWRITE.replace(
                b"#9 = APPLICATION_CONTEXT('design');\n", b"",
            )),
            (_RECORDS, _RECORDS),
        )
        for index, (original, selected) in enumerate(cases):
            with self.subTest(case=index), self.assertRaises(ValueError):
                compare_b14_overwrite(
                    *self._pair(original, selected, _INDIVIDUAL, _INDIVIDUAL)
                )
        with self.assertRaises(ValueError):
            compare_b14_overwrite(
                *self._pair(_GENERATE, _OVERWRITE, _INDIVIDUAL, _COMBINED)
            )

    def test_direction_changes_have_no_acceptance_threshold(self):
        later = _RECORDS.replace(b"12:16:51", b"15:30:10")
        for payload in (_RECORDS, later):
            report = self._compare(payload)
            self.assertEqual(report["changes"], [])
            self.assertEqual(report["timestamp_changed"], payload != _RECORDS)
        changed = later.replace(b"075684E", b"07568E").replace(b"(1.,6.", b"(-1.,6.")
        self.assertEqual(self._compare(changed), {
            "reference_sha256": sha256(_RECORDS).hexdigest(),
            "observed_sha256": sha256(changed).hexdigest(),
            "timestamp_changed": True,
            "changes": [
                {"entity": "#6", "axis": "X", "before": "1.", "after": "-1.",
                 "absolute_delta": "2"},
                {"entity": "#6", "axis": "Y", "before": "6.249996075684E-06",
                 "after": "6.24999607568E-06", "absolute_delta": "4E-18"},
            ],
        })

    def test_comparison_rejects_unrelated_differences(self):
        with self.assertRaises(ValueError):
            self._compare(_RECORDS, name=_COMBINED)
        for before, after in (
            (b"processor", b"other"), (b"12:16:51", b"missing"),
            (b"0.,1.,0.", b"0.,1.001,0."),
            (b"'first',#3", b"'first',#4"), (b"#6 =", b"#7 ="),
            (b"075684E", b"075684E+X"), (b"END-ISO-10303-21;\n", b"END-ISO-10303-21;"),
            (b"#6 =", b"#7=OTHER();\n#6 ="),
        ):
            with self.subTest(before=before), self.assertRaises(ValueError):
                self._compare(_RECORDS.replace(before, after))

    def test_direction_text_inside_a_comment_is_not_a_record(self):
        comment = _RECORDS.replace(b"\n#6 =", b"/*\n#6 =").replace(
            b"\nENDSEC;\nEND-ISO", b"\n*/\nENDSEC;\nEND-ISO",
        )
        with self.assertRaises(ValueError):
            self._compare(comment.replace(b"075684E", b"07568E"), original=comment)

    def test_incomplete_envelope_or_record(self):
        for payload, diagnostic in (
            (b"arbitrary bytes", "Part 21 envelope"),
            (_STEP.replace(b"END-ISO-10303-21;", b""), "Part 21 envelope"),
            (_STEP + b"unexpected data", "Part 21 envelope"),
            (_STEP.replace(b"DATA;", b""), "HEADER and DATA"),
            (_STEP.replace(b"ENDSEC;\nDATA;", b"DATA;"), "HEADER and DATA"),
            (_STEP.replace(b"FILE_SCHEMA", b"OTHER_HEADER"), "HEADER and DATA"),
            (_STEP.replace(b"#3=CLOSED_SHELL", b"CLOSED_SHELL"), "record"),
            (_STEP.replace(b"'first'", b"'broken"), "unfinished"),
            (_STEP.replace(b"DATA;", b"DATA; /* unfinished"), "unfinished"),
        ):
            with self.subTest(diagnostic=diagnostic):
                with self.assertRaisesRegex(ValueError, diagnostic):
                    self._inspect(payload)

    def test_only_actual_solid_declarations(self):
        fake = (
            b"#2=PRODUCT('''; #9=MANIFOLD_SOLID_BREP('',#4);',());"
            b" /* #8=MANIFOLD_SOLID_BREP('',#5); */"
        )
        self.assertEqual(
            self._inspect(_STEP.replace(b"DATA;", b"DATA;" + fake.replace(
                b"#2=PRODUCT", b"#5=PRODUCT",
            )))["solid_entities"],
            2,
        )
        for data in (
            _STEP.replace(_SECOND_SOLID, fake),
            _STEP.replace(_SECOND_SOLID, b"#2=MANIFOLD_SOLID_BREP();"),
            _STEP.replace(_SECOND_SOLID, b""),
            _STEP.replace(_SECOND_SOLID, _SECOND_SOLID + _SECOND_SOLID),
            _STEP.replace(
                _SECOND_SOLID,
                _SECOND_SOLID + b"#5=MANIFOLD_SOLID_BREP('',#4);",
            ),
        ):
            with self.subTest():
                with self.assertRaisesRegex(ValueError, "solid"):
                    self._inspect(data)

    def test_readback_shape_and_tolerance(self):
        self.assertEqual(check_step_shape(_inert_shape(), _REFERENCE),
                         _REFERENCE)
        within_tolerance = [[-0.05, 988.346355], [-66, 922.295255], [0, 1]]
        result = check_step_shape(_inert_shape(bounds=within_tolerance),
                                  _REFERENCE)
        self.assertEqual(result["bounds_mm"], within_tolerance)
        outside_tolerance = [[-0.05000001, 988.296355],
                             [-66, 922.295255], [0, 1]]
        with self.assertRaisesRegex(ValueError, "bounds differ"):
            check_step_shape(_inert_shape(bounds=outside_tolerance), _REFERENCE)

    def test_invalid_readback_and_reference(self):
        for shape, diagnostic in (
            (_inert_shape(empty=True), "empty or invalid"),
            (_inert_shape(valid=False), "empty or invalid"),
            (_inert_shape(solids=1), "contain two solids"),
            (_inert_shape(bounds=[[0, 0], [0, 2], [0, 1]]), "nonempty"),
            (_inert_shape(bounds=[[0, float("nan")], [0, 2], [0, 1]]), "finite"),
        ):
            with self.subTest(diagnostic=diagnostic):
                with self.assertRaisesRegex(ValueError, diagnostic):
                    check_step_shape(shape, _REFERENCE)
        with self.assertRaisesRegex(ValueError, "three STEP bounding axes"):
            check_step_shape(_inert_shape(), {"solids": 2, "bounds_mm": []})
        with self.assertRaisesRegex(ValueError, "reference must describe two"):
            check_step_shape(_inert_shape(), {**_REFERENCE, "solids": 2.0})

    def test_xo001_one_exact_step_and_no_csv(self):
        self.assertEqual(XO001_STEP_BASENAME,
                         "Straight_Integrated_managed_crossover_Set_001_"
                         "Integrated_Crossover_Template_01.step")
        with self.assertRaisesRegex(ValueError, "one XO-001 STEP file"):
            check_xo001_step_files(self.folder)
        path = self.folder / XO001_STEP_BASENAME
        path.write_bytes(_XO_STEP)
        self.assertEqual(check_xo001_step_files(self.folder), {
            "bytes": len(_XO_STEP),
            "sha256": sha256(_XO_STEP).hexdigest(),
            "solid_entities": 3,
        })
        (self.folder / "unexpected_manifest.csv").write_text("unexpected\n")
        with self.assertRaisesRegex(ValueError, "one XO-001 STEP file"):
            check_xo001_step_files(self.folder)

    def test_xo001_only_accepts_regular_step_with_three_declarations(self):
        folder = self.folder / "publication"
        folder.mkdir()
        path = folder / XO001_STEP_BASENAME
        target = self.folder / "target.step"
        target.write_bytes(_XO_STEP)
        path.symlink_to(target)
        with self.assertRaisesRegex(ValueError, "regular XO-001 STEP file"):
            check_xo001_step_files(folder)
        path.unlink()
        for data, diagnostic in (
            (_STEP, "three XO-001 STEP solid declarations"),
            (_XO_STEP.replace(b"END-ISO-10303-21;", b""), "Part 21 envelope"),
        ):
            with self.subTest(diagnostic=diagnostic):
                path.write_bytes(data)
                with self.assertRaisesRegex(ValueError, diagnostic):
                    check_xo001_step_files(folder)

    def test_xo001_readback_matches_retained_and_linked_bounds(self):
        source_bounds = _XO_REFERENCE["bounds_mm"]
        source = _inert_shape(bounds=source_bounds, solids=3)
        tolerance_bounds = [[-0.05, 988.296323], *source_bounds[1:]]
        readback = _inert_shape(bounds=tolerance_bounds, solids=3)
        self.assertEqual(check_xo001_step_shape(readback, source, _XO_REFERENCE), {
            "source": _XO_REFERENCE,
            "readback": {"solids": 3, "bounds_mm": tolerance_bounds},
        })
        outside = [[-0.05000001, 988.296323], *source_bounds[1:]]
        with self.assertRaisesRegex(ValueError, "readback bounds differ"):
            check_xo001_step_shape(
                _inert_shape(bounds=outside, solids=3), source, _XO_REFERENCE,
            )
        opposite = [[0.05, 988.296323], *source_bounds[1:]]
        with self.assertRaisesRegex(ValueError, "against the linked solid"):
            check_xo001_step_shape(
                readback, _inert_shape(bounds=opposite, solids=3), _XO_REFERENCE,
            )

    def test_xo001_rejects_invalid_source_readback_and_reference(self):
        source_bounds = _XO_REFERENCE["bounds_mm"]
        shape = _inert_shape(bounds=source_bounds, solids=3)
        shifted = _inert_shape(bounds=[[0, 989], *source_bounds[1:]], solids=3)
        for readback, source, diagnostic in (
            (shape, _inert_shape(empty=True), "source shape is empty or invalid"),
            (_inert_shape(valid=False), shape, "readback shape is empty or invalid"),
            (shape, _inert_shape(), "source must contain three solids"),
            (_inert_shape(solids=0), shape, "readback must contain three solids"),
            (shape, shifted, "source bounds differ"),
        ):
            with self.subTest(diagnostic=diagnostic):
                with self.assertRaisesRegex(ValueError, diagnostic):
                    check_xo001_step_shape(readback, source, _XO_REFERENCE)
        with self.assertRaisesRegex(ValueError, "reference must describe three"):
            check_xo001_step_shape(shape, shape, {**_XO_REFERENCE, "solids": 3.0})


if __name__ == "__main__":
    unittest.main()
