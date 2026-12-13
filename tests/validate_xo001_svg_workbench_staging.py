"""Check the retained XO-001 SVG staging contract without opening FreeCAD."""

from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

from validate_development_addon_build import git


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools import build_development_addon as builder  # noqa: E402
from tools import stage_xo001_svg_workbench as staging  # noqa: E402


ADDON = Path("profile/user-data/Mod/tracktemplate_dev")
CONTRACT = "reference/contracts/phase1-compatibility.json"
HELPERS = {
    "freecad_model_tree_selection.py": "tools/freecad_model_tree_selection.py",
    "freecad_validate_development_workbench.py": "tests/freecad_validate_development_workbench.py",
    "freecad_gui_validate_development_transition_editor.py": (
        "tests/freecad_gui_validate_development_transition_editor.py"
    ),
    "check_xo001_svg_evidence.py": "tools/check_xo001_svg_evidence.py",
}


def identity(data):
    return {"bytes": len(data), "sha256": sha256(data).hexdigest()}


def expect_rejection(destination, inputs, error_type, *, operation=staging.stage):
    try:
        operation(ROOT, destination, **inputs)
    except error_type:
        return
    raise AssertionError(f"Unexpectedly staged {destination.name}")


def verify_packet(destination, record, fixture, reference, stock, installed_manifest, contract):
    assert json.loads((destination / "stage-manifest.json").read_bytes()) == record
    assert record["execution_authorised"] is False
    assert record["source_commit"] == staging.SOURCE_COMMIT
    assert record["test_entry"] == "xo001_svg"
    assert record["format"] == "SVG" and record["csv"] is True
    assert record["xo_svg_reference"] == reference
    assert record["installed_manifest_sha256"] == sha256(installed_manifest).hexdigest()

    checked_files = {
        "input.FCStd": fixture,
        "validate_xo001_svg_workbench.py": (
            ROOT / "tests/freecad_validate_xo001_svg_workbench.py"
        ).read_bytes(),
        "git-addon-manifest.json": (stock / builder.MANIFEST_NAME).read_bytes(),
        (ADDON / builder.MANIFEST_NAME).as_posix(): installed_manifest,
    }
    for alias, source in HELPERS.items():
        checked_files[alias] = git(ROOT, "show", f"{staging.SOURCE_COMMIT}:{source}")
    for name, expected in checked_files.items():
        assert (destination / name).read_bytes() == expected, name
        assert record["inputs"][name] == identity(expected), name

    files = json.loads(installed_manifest)["files"]
    assert record["installed_file_count"] == len(files)
    assert {
        path.relative_to(destination / ADDON).as_posix()
        for path in (destination / ADDON).rglob("*")
        if path.is_file()
    } == {*files, builder.MANIFEST_NAME}
    for name, binding in files.items():
        expected = contract if name == CONTRACT else (stock / name).read_bytes()
        assert (destination / ADDON / name).read_bytes() == expected, name
        assert {key: binding[key] for key in ("bytes", "sha256")} == identity(expected)

    witness = destination / "exports/Selected_Export_previous/previous.txt"
    assert witness.read_bytes() == b"Prior export witness\n"
    assert not list(destination.rglob("*.FCMacro"))
    for name in ("launch-scope.json", "claim.json", "result.json", "guard"):
        assert not (destination / name).exists(), name


def verify_rebind(root, staged, record):
    transfer = root / "transfer"
    rebound = root / "rebound"
    rejected = root / "rebind-rejected"
    names = ("input.FCStd", (ADDON / CONTRACT).as_posix(), "stage-manifest.json")
    inputs = {name: (staged / name).read_bytes() for name in names}
    for name, payload in inputs.items():
        target = transfer / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(payload)
    manifest = transfer / "stage-manifest.json"
    assert b"private_note" not in inputs[manifest.name]
    digest = sha256(inputs[manifest.name]).hexdigest()

    assert staging.rebind(ROOT, rebound, transfer=transfer,
                          stage_manifest_sha256=digest) == record
    assert all((transfer / name).read_bytes() == payload for name, payload in inputs.items())
    assert {path.relative_to(rebound) for path in rebound.rglob("*")} == {
        path.relative_to(staged) for path in staged.rglob("*")
    }
    for expected in staged.rglob("*"):
        actual = rebound / expected.relative_to(staged)
        assert not actual.is_symlink()
        if expected.is_file():
            assert actual.read_bytes() == expected.read_bytes()
        else:
            assert actual.is_dir()

    def reject(expected_digest=digest):
        expect_rejection(
            rejected, {"transfer": transfer, "stage_manifest_sha256": expected_digest},
            ValueError, operation=staging.rebind,
        )
        assert not rejected.exists()

    reject("0" * 64)
    extra = transfer / "raw-reference.json"
    extra.write_bytes(b"Raw reference must stay local.\n")
    reject()
    extra.unlink()
    for name in names[:2]:
        target = transfer / name
        original = inputs[name]
        target.write_bytes(bytes([original[0] ^ 1]) + original[1:])
        reject()
        target.write_bytes(original)
    fixture = transfer / "input.FCStd"
    fixture.unlink()
    fixture.symlink_to(staged / fixture.name)
    reject()
    fixture.unlink()
    fixture.write_bytes(inputs[fixture.name])
    for change in (
        {"xo_svg_reference": {"closed_paths": 5, "svg_size_mm": [101.25, 103.5]}},
        {"execution_authorised": True},
    ):
        altered = (json.dumps({**record, **change}, indent=2, sort_keys=True) + "\n").encode()
        manifest.write_bytes(altered)
        reject(sha256(altered).hexdigest())


def validate():
    fixture = b"Literal fixture for the offline check.\n"
    reference = {"closed_paths": 5, "svg_size_mm": [101.25, 102.5]}
    reference_bytes = json.dumps({
        "xo_svg_reference": reference,
        "private_note": "Raw reference must stay local.",
    }).encode()
    contract = b'{"test_only":true}\n'
    payloads = {"fixture": fixture, "reference": reference_bytes, "test_contract": contract}

    with TemporaryDirectory(prefix="tracktemplate-xo001-svg-staging-") as temporary:
        root = Path(temporary).resolve()
        inputs = {name: root / name for name in payloads}
        for name, path in inputs.items():
            path.write_bytes(payloads[name])

        stock = root / "stock"
        builder.build_addon(ROOT, staging.SOURCE_COMMIT, stock, package=True)
        stock_bytes = (stock / builder.MANIFEST_NAME).read_bytes()
        assert sha256(stock_bytes).hexdigest() == staging.STOCK_MANIFEST_SHA256
        expected = json.loads(stock_bytes)
        expected["files"][CONTRACT].update(identity(contract))
        installed = (json.dumps(expected, indent=2, sort_keys=True) + "\n").encode()

        with patch.multiple(
            staging,
            FIXTURE_IDENTITY=identity(fixture),
            REFERENCE_IDENTITY=identity(reference_bytes),
            TEST_CONTRACT_IDENTITY=identity(contract),
            INSTALLED_MANIFEST_SHA256=sha256(installed).hexdigest(),
            SVG_REFERENCE_SHA256=sha256(
                (json.dumps(reference, indent=2, sort_keys=True) + "\n").encode()
            ).hexdigest(),
        ):
            destination = root / "staged"
            record = staging.stage(ROOT, destination, **inputs)
            verify_packet(destination, record, fixture, reference, stock, installed, contract)
            verify_rebind(root, destination, record)
            expect_rejection(destination, inputs, FileExistsError)
            assert (destination / "input.FCStd").read_bytes() == fixture

            absent = root / "rejected"
            wrong = root / "wrong"
            for name, payload in payloads.items():
                wrong.write_bytes(bytes([payload[0] ^ 1]) + payload[1:])
                expect_rejection(absent, {**inputs, name: wrong}, ValueError)
                assert not absent.exists()
            indirect = root / "indirect"
            indirect.symlink_to(inputs["fixture"])
            expect_rejection(absent, {**inputs, "fixture": indirect}, ValueError)
            assert not absent.exists()
            for name in ("STOCK_MANIFEST_SHA256", "INSTALLED_MANIFEST_SHA256"):
                with patch.object(staging, name, "0" * 64):
                    expect_rejection(absent, inputs, ValueError)
                    assert not absent.exists()

        for name, path in inputs.items():
            assert path.read_bytes() == payloads[name]
    assert {"FreeCAD", "FreeCADGui", "PySide6"}.isdisjoint(sys.modules)
    print("PASS XO-001 SVG exact staging and offline mismatch rejection")


if __name__ == "__main__":
    validate()
