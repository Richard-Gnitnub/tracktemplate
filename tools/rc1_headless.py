"""Bind the four Phase 4 checks to installed RC1. No launch authority here."""

from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import runpy
import sys


ADDON = Path("user-data/Mod/tracktemplate_dev")
MANIFEST = "development-addon-manifest.json"
RC1 = "2351fb3fd9b49963108650e5ac66569c40d662a7b1719309c742536de66926eb"
PROFILE = "linux-x86_64-flatpak-freecad-1.1.4-py3.13.16-qt6.11.3-coin4.0.10"
FIXTURE = Path("benchmark-output/freecad-bridge/fixtures/b14-default-base-regenerated.FCStd")
B14 = "0a655275f30aa75c6c5de61e99ca675a832870fe705bfa3b8b448ef38002ab8c"
# Original driver bytes at ee1fc8a. Do not adapt an unreviewed replacement.
CASES = {
    "detection": (
        "freecad_validate_phase4_legacy_document_detection.py",
        "2a62b0ed533c1d1ee1940fc3a0ff173883b43a344123d1e2f1f5545f1bb3d0d9",
        "Phase 4 legacy document FreeCAD detection validation passed",
    ),
    "assessment": (
        "freecad_validate_phase4_plain_line_transition_assessment.py",
        "d6441b7061b6b36d0e706a6f49d11859ecff8106ca1d971f35ed3bb3ca03d9f5",
        "Phase 4 plain-line transition FreeCAD assessment passed",
    ),
    "migration": (
        "freecad_validate_phase4_plain_line_transition_migration.py",
        "53ab880706f17276aa923dc9cb98550c5e2dc1f167384c60a47cfdf7cf7238fc",
        "Phase 4 copied-target transition migration fixture passed",
    ),
    "persistence": (
        "freecad_validate_phase4_transition_persistence.py",
        "3a1e5b1369edf293392692e23e8e8d058ab4657bcfbbd776f916218474537aa7",
        "Phase 4 transition FreeCAD persistence validation passed",
    ),
}


def _checked(path, digest):
    if path.resolve(strict=True) != path or not path.is_file():
        raise ValueError(f"Expected a direct file: {path.name}")
    payload = path.read_bytes()
    if sha256(payload).hexdigest() != digest:
        raise ValueError(f"Input changed: {path.name}")
    return payload


def _addon_files(addon):
    manifest = _checked(addon / MANIFEST, RC1)
    files = json.loads(manifest)["files"]
    payloads = {MANIFEST: manifest}
    for name, pin in files.items():
        payloads[name] = _checked(addon / name, pin["sha256"])
    for path in addon.rglob("*"):
        if path.is_symlink() or (
            not path.is_dir() and path.relative_to(addon).as_posix() not in payloads
        ):
            raise ValueError(f"Unexpected Addon member: {path.name}")
    return payloads


def _bind(case, tests):
    name, digest, _ = CASES[case]
    source = _checked(tests / name, digest).decode()
    root = "pathlib.Path(__file__).resolve().parents[1]"
    source = source.replace(
        f"ROOT = {root}", f'PROFILE_ROOT = {root}\nROOT = PROFILE_ROOT / "{ADDON}"'
    )
    source = source.replace(
        '    ROOT\n    / "benchmark-output"', '    PROFILE_ROOT\n    / "benchmark-output"'
    )
    if case == "migration":
        # copy2 would propagate the sealed fixture's read-only mode to target.save().
        source = source.replace(
            "shutil.copy2(B14_FIXTURE_PATH, b14_source)",
            "shutil.copyfile(B14_FIXTURE_PATH, b14_source)",
        )
    if case == "persistence":
        key = 'assert qualification["compatibility_evaluation"]["matched_profile_id"]'
        before, rest = source.split(key + " in {")
        _, after = rest.split("\n}", 1)
        source = f'{before}{key} == "{PROFILE}"{after}'
    compile(source, name, "exec")
    return source.encode()


def stage(addon, fixture, destination):
    """Copy verified inputs into a new isolated profile without starting FreeCAD."""
    tests = Path(__file__).resolve().parents[1] / "tests"
    inputs = {FIXTURE: _checked(fixture, B14)}
    inputs.update({ADDON / name: data for name, data in _addon_files(addon).items()})
    for case, (name, _, _) in CASES.items():
        inputs[Path("tests") / name] = _bind(case, tests)
    if destination.resolve() != destination:
        raise ValueError("The new profile needs a direct path")
    destination.mkdir(mode=0o700)
    for relative, payload in inputs.items():
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(payload)
        target.chmod(0o400)
    for folder in (ADDON, Path("benchmark-output"), Path("tests")):
        base = destination / folder
        for directory in [*base.rglob("*"), base]:
            if directory.is_dir():
                directory.chmod(0o500)


def _check_modules(addon, members):
    for name, module in tuple(sys.modules.items()):
        if name == "tracktemplate" or name.startswith("tracktemplate."):
            origin = Path(module.__file__).resolve(strict=True)
            if (
                not origin.is_relative_to(addon)
                or origin.relative_to(addon).as_posix() not in members
            ):
                raise RuntimeError(f"Unexpected module origin: {name}")


def _run_case(path, sentinel):
    previous = sys.path[:]
    output = StringIO()
    try:
        with redirect_stdout(output):
            result = runpy.run_path(str(path))
    finally:
        sys.path[:] = previous
        print(output.getvalue(), end="", flush=True)
    if output.getvalue().splitlines().count(sentinel) != 1:
        raise RuntimeError(f"Missing or duplicate success marker: {path.name}")
    return result


def run_checks(profile, app, qualification):
    """Called only by the guarded entry after verification of all sealed inputs."""
    if not __debug__ or app.GuiUp or app.listDocuments():
        raise RuntimeError("Expected an empty headless host with assertions enabled")
    evaluation = qualification["compatibility_evaluation"]
    if evaluation["status"] != "qualified" or evaluation["matched_profile_id"] != PROFILE:
        raise RuntimeError("Expected the RC1 Addon host")
    addon = profile / ADDON
    members = _addon_files(addon)
    _checked(profile / FIXTURE, B14)
    _check_modules(addon, members)
    from tracktemplate import api, bootstrap
    from tracktemplate.adapters.freecad import transition_state as adapter

    _check_modules(addon, members)
    writer = adapter._write_transition_payload
    passed = []
    for case, (name, _, sentinel) in CASES.items():
        print(f"RC1_HEADLESS_BEGIN={case}", flush=True)
        result = _run_case(profile / "tests" / name, sentinel)
        if app.listDocuments() or adapter._write_transition_payload is not writer:
            raise RuntimeError(f"Document or writer leaked after {case}")
        if result["ROOT"] != addon or result["App"] is not app:
            raise RuntimeError(f"Wrong Addon or host for {case}")
        _check_modules(addon, members)
        _checked(profile / FIXTURE, B14)
        if case == "persistence" and not (
            result["api"] is api
            and result["bootstrap"] is bootstrap
            and result["qualification"] == qualification
            and result["store"].qualified_profile_id == PROFILE
        ):
            raise RuntimeError("Persistence used a different API or host")
        passed.append(case)
        print(f"RC1_HEADLESS_PASS={case}", flush=True)
    _addon_files(addon)
    return passed
