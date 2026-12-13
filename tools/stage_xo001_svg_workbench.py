"""Stage the reviewed XO-001 SVG Workbench check without launching it."""

import argparse
from contextlib import ExitStack
from hashlib import sha256
from itertools import islice
import json
import os
from os.path import samestat
from pathlib import Path
import re
from runpy import run_path
import shutil
from stat import S_ISREG
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools import build_development_addon as addon_builder  # noqa: E402


SOURCE_COMMIT = "099ed60fee78e414e29bd290f97ce47a95e08b45"
FIXTURE_IDENTITY = {
    "bytes": 13629516,
    "sha256": "151c2f7d96cce74b5c3dad30d48e360075e87be5246e0928175d0d1ca280a061",
}
REFERENCE_IDENTITY = {
    "bytes": 13661,
    "sha256": "ac39426eaf8e4672cb9e42d6b667ffcf6f349ac684d2ff73b53403b5040b9d06",
}
SVG_REFERENCE_SHA256 = "2f59b8124b7331da6a3ad64d7220421551832e50f083613969c616ee2fa1f26e"
TEST_CONTRACT_IDENTITY = {
    "bytes": 1281,
    "sha256": "7f0851ee5fc6098ca4e99cb9df70b68fcece10168f5be270356bcd4b364c16bc",
}
DRIVER_IDENTITY = {
    "bytes": 25221,
    "sha256": "1d4b609ba097885c72e1d6ebbeaf2072549eff2398a3075ae18d06cde87c2873",
}
STOCK_MANIFEST_SHA256 = "ae0d3715f4c0fc0224a86d4cb7ac16e10db9dabb50cd944b7b40538458d76ae7"
INSTALLED_MANIFEST_SHA256 = "c2eff0c23496162f5121807ec6868eba6e56da711d06eb476e0701fd0a55f7b0"
DRIVER_SOURCE = "tests/freecad_validate_xo001_svg_workbench.py"
DRIVER = "validate_xo001_svg_workbench.py"
ADDON_ROOT = Path("profile/user-data/Mod/tracktemplate_dev")
CONTRACT = "reference/contracts/phase1-compatibility.json"
STAGE_MANIFEST = "stage-manifest.json"
STAGE_MANIFEST_MAX_BYTES = 16 * 1024
TRANSFER_FILES = {Path("input.FCStd"), ADDON_ROOT / CONTRACT, Path(STAGE_MANIFEST)}
WORKBENCH_HELPER = "freecad_validate_development_workbench.py"
HELPER_SOURCES = (
    "tools/check_xo001_svg_evidence.py",
    "tools/freecad_model_tree_selection.py",
    f"tests/{WORKBENCH_HELPER}",
    "tests/freecad_gui_validate_development_transition_editor.py",
)
PRIOR_WITNESS = "exports/Selected_Export_previous/previous.txt"
PROFILE_DIRS = (
    "cwd", "user-home", "user-data", "user-data/Mod", "temp", "xdg-config", "xdg-data",
    "xdg-cache", "python-cache",
)
PROFILE_ID = "phase10-xo001-svg-single-local-gui"
RUNTIME = {
    "app_commit": "b7e0947f142c4e263d2cf950a7decb5a96f7243b0bf5adc9fda60d8e8d1eb811",
    "platform_commit": "2c059c881e5059ea801dc963cc970b83d775de03b98e9f570b31790e1f92ab5d",
}
SVG_WRITER_SHA256 = "7124f8b47f664a07a9ab37dd40832ac34d2fc4f3cbdbef6f0ea35a08de9e99b6"
SENTINEL = "TRACKTEMPLATE_XO001_SVG_WORKBENCH_PASSED"


def _identity(payload):
    return {"bytes": len(payload), "sha256": sha256(payload).hexdigest()}


def _json_bytes(record):
    return (json.dumps(record, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def _read_verified(path, expected, label):
    path = Path(path).absolute()
    if path.resolve(strict=True) != path or not path.is_file():
        raise ValueError(f"Expected a direct regular file for {label}")
    with path.open("rb") as stream:
        payload = stream.read(expected["bytes"] + 1)
    if _identity(payload) != expected:
        raise ValueError(f"{label} differs from the reviewed input")
    return payload


def _write_new(path, payload):
    with path.open("xb") as stream:
        stream.write(payload)


def _verify_transfer_layout(transfer):
    folders = {parent for member in TRANSFER_FILES for parent in member.parents}
    for parent in sorted(folders, key=lambda path: len(path.parts)):
        directory = transfer / parent
        if directory.is_symlink() or not directory.is_dir():
            raise ValueError("Transfer requires direct directories")
        expected = {path.name for path in TRANSFER_FILES | folders
                    if path != parent and path.parent == parent}
        actual = {path.name for path in islice(directory.iterdir(), len(expected) + 1)}
        if actual != expected:
            raise ValueError("Transfer membership differs")


def _read_transfer_file(path, maximum_bytes):
    if path.resolve(strict=True) != path:
        raise ValueError("Transfer requires direct files")
    expected = path.lstat()
    if not S_ISREG(expected.st_mode) or expected.st_nlink != 1:
        raise ValueError("Transfer requires ordinary files")
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    with os.fdopen(os.open(path, flags), "rb") as stream:
        info = os.fstat(stream.fileno())
        if not samestat(info, expected) or info.st_nlink != 1:
            raise ValueError("Transfer requires ordinary files")
        payload = stream.read(maximum_bytes + 1)
    if len(payload) > maximum_bytes:
        raise ValueError("Transfer file exceeds its size limit")
    return payload


def _discard_stage(destination, created):
    if not samestat(destination.lstat(), created):
        raise RuntimeError("Staging directory identity changed during rollback")
    for path in destination.rglob("*"):
        if path.is_dir() and not path.is_symlink():
            path.chmod(0o700)
    shutil.rmtree(destination)


def _stage_addon(repository, destination, test_contract, inputs):
    addon = destination / ADDON_ROOT
    manifest = addon_builder.build_addon(repository, SOURCE_COMMIT, addon, package=True)
    manifest_path = addon / addon_builder.MANIFEST_NAME
    stock = manifest_path.read_bytes()
    if sha256(stock).hexdigest() != STOCK_MANIFEST_SHA256:
        raise ValueError("Stock Addon manifest differs from the reviewed build")

    # Reproduce the single test-only amendment to the copied Addon.
    manifest["files"][CONTRACT].update(_identity(test_contract))
    installed = _json_bytes(manifest)
    if sha256(installed).hexdigest() != INSTALLED_MANIFEST_SHA256:
        raise ValueError("Installed Addon manifest differs from the reviewed build")

    (addon / CONTRACT).write_bytes(test_contract)
    manifest_path.write_bytes(installed)
    verify_addon = run_path(str(destination / WORKBENCH_HELPER))["_verify_addon"]
    files = verify_addon(addon, SOURCE_COMMIT, INSTALLED_MANIFEST_SHA256)
    for path in (addon, *addon.rglob("*")):
        path.chmod(0o500 if path.is_dir() else 0o400)
    _write_new(destination / "git-addon-manifest.json", stock)
    inputs["git-addon-manifest.json"] = _identity(stock)
    inputs[manifest_path.relative_to(destination).as_posix()] = _identity(installed)
    inputs[(ADDON_ROOT / CONTRACT).as_posix()] = _identity(test_contract)
    return len(files)


def stage(repository, destination, *, fixture, reference, test_contract):
    """Reproduce the reviewed inputs in a new private directory."""
    fixture_bytes = _read_verified(fixture, FIXTURE_IDENTITY, "Fixture")
    reference_bytes = _read_verified(reference, REFERENCE_IDENTITY, "SVG reference")
    contract_bytes = _read_verified(test_contract, TEST_CONTRACT_IDENTITY, "Test-only contract")
    page = json.loads(reference_bytes)["xo_svg_reference"]
    svg_reference = {key: page[key] for key in ("closed_paths", "svg_size_mm")}
    return _stage(repository, destination, fixture_bytes, svg_reference, contract_bytes)


def rebind(repository, destination, *, transfer, stage_manifest_sha256):
    """Rebuild the offline stage from exactly three frozen transfer members."""
    if (not isinstance(stage_manifest_sha256, str)
            or not re.fullmatch(r"[0-9a-f]{64}", stage_manifest_sha256)):
        raise ValueError("Supply the frozen stage manifest SHA-256")
    transfer = Path(transfer).absolute()
    if transfer.resolve(strict=True) != transfer:
        raise ValueError("Use a transfer directory without symlinks")
    if Path(destination).absolute().is_relative_to(transfer):
        raise ValueError("Use a destination outside the transfer directory")
    _verify_transfer_layout(transfer)

    manifest = _read_transfer_file(transfer / STAGE_MANIFEST, STAGE_MANIFEST_MAX_BYTES)
    if sha256(manifest).hexdigest() != stage_manifest_sha256:
        raise ValueError("Transfer stage manifest differs from its frozen identity")
    try:
        svg_reference = json.loads(manifest)["xo_svg_reference"]
        projection_sha256 = sha256(_json_bytes(svg_reference)).hexdigest()
    except (KeyError, TypeError, RecursionError) as error:
        raise ValueError("Invalid transfer SVG reference projection") from error
    if projection_sha256 != SVG_REFERENCE_SHA256:
        raise ValueError("Transfer SVG reference differs from the reviewed input")

    fixture = _read_transfer_file(transfer / "input.FCStd", FIXTURE_IDENTITY["bytes"])
    if _identity(fixture) != FIXTURE_IDENTITY:
        raise ValueError("Transfer fixture differs from the reviewed input")
    contract = _read_transfer_file(transfer / ADDON_ROOT / CONTRACT, TEST_CONTRACT_IDENTITY["bytes"])
    if _identity(contract) != TEST_CONTRACT_IDENTITY:
        raise ValueError("Transfer test-only contract differs from the reviewed input")
    return _stage(repository, destination, fixture, svg_reference, contract,
                  expected_manifest=manifest)


def _stage(repository, destination, fixture_bytes, svg_reference, contract_bytes,
           *, expected_manifest=None):
    repository = Path(repository).resolve(strict=True)
    destination = Path(destination).absolute()
    if destination.parent.resolve(strict=True) != destination.parent:
        raise ValueError("Use an existing staging parent without symlinks")
    driver_bytes = _read_verified(repository / DRIVER_SOURCE, DRIVER_IDENTITY, "SVG driver")
    staged_files = {
        "input.FCStd": fixture_bytes,
        DRIVER: driver_bytes,
        PRIOR_WITNESS: b"Prior export witness\n",
        **{
            Path(path).name: addon_builder._git(repository, "show", f"{SOURCE_COMMIT}:{path}")
            for path in HELPER_SOURCES
        },
    }

    with ExitStack() as rollback:
        destination.mkdir(mode=0o700)
        rollback.callback(_discard_stage, destination, destination.lstat())
        (destination / "profile").mkdir(mode=0o700)
        for directory in PROFILE_DIRS:
            (destination / "profile" / directory).mkdir(mode=0o700)
        (destination / "exports").mkdir(mode=0o700)
        (destination / PRIOR_WITNESS).parent.mkdir(mode=0o700)
        for name, payload in staged_files.items():
            _write_new(destination / name, payload)
        inputs = {name: _identity(payload) for name, payload in staged_files.items()}
        installed_count = _stage_addon(repository, destination, contract_bytes, inputs)

        record = {
            "schema_version": 1,
            "kind": "offline-staging",
            "execution_authorised": False,
            "test_entry": "xo001_svg",
            "format": "SVG",
            "csv": True,
            "source_commit": SOURCE_COMMIT,
            "fixture": FIXTURE_IDENTITY,
            "inputs": inputs,
            "installed_manifest_sha256": INSTALLED_MANIFEST_SHA256,
            "installed_file_count": installed_count,
            "profile_id": PROFILE_ID,
            "runtime": RUNTIME,
            "svg_writer_sha256": SVG_WRITER_SHA256,
            "xo_svg_reference": svg_reference,
            "sentinel": SENTINEL,
        }
        manifest = _json_bytes(record)
        if expected_manifest is not None and manifest != expected_manifest:
            raise ValueError("Rebuilt stage manifest differs from the transfer")
        _write_new(destination / STAGE_MANIFEST, manifest)
        rollback.pop_all()
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="new private staging directory")
    parser.add_argument("--fixture", type=Path, help="retained XO-001 FCStd copy")
    parser.add_argument("--reference", type=Path, help="retained SVG reference JSON")
    parser.add_argument("--test-contract", type=Path,
                        help="retained test-only compatibility contract")
    parser.add_argument("--transfer", type=Path, help="directory with exactly three transfer members")
    parser.add_argument("--stage-manifest-sha256", help="independently frozen transfer manifest SHA-256")
    args = parser.parse_args()
    local_inputs = (args.fixture, args.reference, args.test_contract)
    try:
        if args.transfer is None:
            if not all(local_inputs) or args.stage_manifest_sha256 is not None:
                parser.error("Local staging requires --fixture, --reference and --test-contract")
            stage(ROOT, args.destination, fixture=args.fixture, reference=args.reference,
                  test_contract=args.test_contract)
        else:
            if any(local_inputs) or args.stage_manifest_sha256 is None:
                parser.error("Transfer rebinding requires --stage-manifest-sha256 and no local inputs")
            rebind(ROOT, args.destination, transfer=args.transfer,
                   stage_manifest_sha256=args.stage_manifest_sha256)
    except (OSError, RuntimeError, ValueError, subprocess.CalledProcessError) as error:
        parser.error(str(error))
    print(args.destination / STAGE_MANIFEST)


if __name__ == "__main__":
    main()
