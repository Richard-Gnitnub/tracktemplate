"""Exercise the XO-001 SVG checker using literal files only."""

import ast
import csv
from hashlib import sha256
from pathlib import Path
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.check_xo001_svg_evidence import (  # noqa: E402
    CSV_BASENAME,
    CSV_FIELDS,
    SVG_BASENAME,
    check_xo001_svg_files,
)


REFERENCE = {"svg_size_mm": [1008.0622497588442, 1008.0611817805742],
             "closed_paths": 5}
PROFILE = "<path d='M 0 0 L 1.2e-4 0 L 0 4 L 0 0 '/>"
SVG = (
    "<svg xmlns='http://www.w3.org/2000/svg' version='1.1'"
    " width='1008.0622497588442mm' height='1008.0611817805742mm'"
    " viewBox='0 0 1008.0622497588442 1008.0611817805742'>"
    "<g transform='translate(9.882963,932.178219) scale(1,-1)'>"
    + PROFILE * 5 + "<title>Literal test profile</title></g></svg>"
)
SOURCE_VERSION = "10.2A8A7B15 CHAIR PERFORMANCE AND REPRESENTATION"


def manifest_rows(folder):
    common_fields = [SOURCE_VERSION, "2026-10-15T17:45:03+01:00", "SET-001"]
    return [
        list(CSV_FIELDS),
        common_fields + [
            "RailwayCrossoverIntegratedOutline_XO_001", "CrossoverIntegratedHostOutline",
            "", "", "", "", "", "SVG", SVG_BASENAME, str(folder / SVG_BASENAME),
            "816.123", "", "", "", "", "", "Success", "",
        ],
        common_fields + [
            "RailwayCrossoverIntegratedTemplate_XO_001", "CrossoverIntegratedHostTemplate",
            "", "", "", "", "", "", "", "", "816.123", "", "", "", "", "",
            "Skipped", "No selected export format is compatible with this production record.",
        ],
    ]


def write_manifest(path, rows, encoding="utf-8-sig"):
    with path.open("w", encoding=encoding, newline="") as stream:
        csv.writer(stream, lineterminator="\n").writerows(rows)


def expect_failure(check, message):
    try:
        check()
    except ValueError as error:
        assert message in str(error), str(error)
    else:
        raise AssertionError(f"Expected failure mentioning {message!r}")


def assert_manifest_contract():
    source = ROOT / "tracktemplate/adapters/freecad/core_generated_export.py"
    assignment = next(
        node for node in ast.parse(source.read_text(encoding="utf-8")).body
        if isinstance(node, ast.Assign)
        and any(isinstance(target, ast.Name) and target.id == "_CSV_FIELDS"
                for target in node.targets)
    )
    assert ast.literal_eval(assignment.value) == CSV_FIELDS


def assert_svg_checks(folder):
    path = folder / SVG_BASENAME

    def check():
        return check_xo001_svg_files(folder, REFERENCE, include_csv=False)

    path.write_text(SVG, encoding="utf-8")
    evidence = check()
    assert evidence == {
        SVG_BASENAME: {
            "svg_size_mm": REFERENCE["svg_size_mm"],
            "view_box": [0.0, 0.0, *REFERENCE["svg_size_mm"]],
            "closed_paths": 5,
            "bytes": len(SVG.encode()),
            "sha256": sha256(SVG.encode()).hexdigest(),
        },
    }
    expect_failure(
        lambda: check_xo001_svg_files(folder, REFERENCE, include_csv=True), "inventory",
    )
    expect_failure(
        lambda: check_xo001_svg_files(folder, {**REFERENCE, "closed_paths": 4},
                                       include_csv=False), "profile reference",
    )
    expect_failure(
        lambda: check_xo001_svg_files(folder, {**REFERENCE, "svg_size_mm": [1, "NaN"]},
                                       include_csv=False), "reference dimensions",
    )
    for replacement, message in (
        (SVG.replace("1008.0622497588442", "1008.1122497588443"), "reference"),
        (SVG.replace("1008.0622497588442mm", "0mm"), "1:1"),
        (SVG.replace("1008.0622497588442mm", "1008.0622497588442px"), "millimetre"),
        (SVG.replace("viewBox='0 0", "viewBox='1 0"), "zero-origin"),
        (SVG.replace("viewBox='0 0", "viewBox='NaN 0"), "viewBox"),
        (SVG.replace("scale(1,-1)", "scale(2,-1)"), "cutting group"),
        (SVG.replace(PROFILE, "", 1), "closed M/L cuts"),
        (SVG.replace(PROFILE, PROFILE.replace("L 0 0 ", ""), 1), "closed M/L cuts"),
        (SVG.replace(PROFILE, "<path d='M 0 0 L 1 1 L 2 2 L 0 0'/>", 1), "closed M/L cuts"),
        (SVG.replace(PROFILE, "<path d='M 0 0 L 1 1 L inf 3 Z'/>", 1), "closed M/L cuts"),
        (SVG.replace("<title>", "<rect/><title>"), "closed M/L cuts"),
        (SVG[:-1], "XML"),
    ):
        path.write_text(replacement, encoding="utf-8")
        expect_failure(check, message)
    boundary = SVG.replace("1008.0622497588442", "1008.1122497588442")
    path.write_text(boundary.replace("L 0 0 '/>", "Z'/>"), encoding="utf-8")
    assert check()[SVG_BASENAME]["closed_paths"] == 5
    path.write_text(SVG, encoding="utf-8")


def assert_csv_checks(folder):
    path = folder / CSV_BASENAME

    def check():
        return check_xo001_svg_files(folder, REFERENCE, include_csv=True)

    write_manifest(path, manifest_rows(folder))
    content = path.read_bytes()
    evidence = check()
    assert set(evidence) == {SVG_BASENAME, CSV_BASENAME}
    assert evidence[CSV_BASENAME] == {
        "rows": 2, "bytes": len(content), "sha256": sha256(content).hexdigest(),
    }
    expect_failure(
        lambda: check_xo001_svg_files(folder, REFERENCE, include_csv=False), "inventory",
    )
    for row_index, field, value, message in (
        (0, "Export format", "Format", "exact header"),
        (1, "Generated object name", "other outline", "Success row"),
        (1, "Generated object role", "CrossoverIntegratedHostTemplate", "Success row"),
        (1, "Export format", "STL", "Success row"),
        (1, "Full export path", f"/staged/{SVG_BASENAME}", "Success row"),
        (2, "Export filename", SVG_BASENAME, "Skipped row"),
        (2, "Error message", "wrong reason", "Skipped row"),
    ):
        rows = manifest_rows(folder)
        rows[row_index][CSV_FIELDS.index(field)] = value
        write_manifest(path, rows)
        expect_failure(check, message)
    rows = manifest_rows(folder)
    rows[2].append("extra")
    write_manifest(path, rows)
    expect_failure(check, "two data rows")
    write_manifest(path, manifest_rows(folder), encoding="utf-8")
    expect_failure(check, "UTF-8 BOM")

    path.unlink()
    path.mkdir()
    expect_failure(check, "nonregular file")
    path.rmdir()
    path.symlink_to(folder / SVG_BASENAME)
    expect_failure(check, "indirect")


def main():
    assert_manifest_contract()
    with TemporaryDirectory(prefix="tracktemplate-xo001-svg-check-") as directory:
        folder = Path(directory)
        assert_svg_checks(folder)
        assert_csv_checks(folder)
    print("PASS XO-001 SVG and optional CSV offline evidence checker")


if __name__ == "__main__":
    main()
