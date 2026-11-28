"""Run two exact ZY source derivatives in the dedicated construction host."""

from hashlib import sha256
from importlib import import_module
from pathlib import Path
import sys

from tools import l1_private_payload as payload


# These identities come from the approved input archive and manifest.
FIXING_SOURCE_SHA256 = (
    "8eb28bc4c8ca6e863ececfe228c73d8194a82bee89854f293c4e5cee8cbe9dd9"
)
BOOTSTRAP_SHA256 = (
    "1a1adef5dcab8bf121f43960f9652ac06acee0d835ca2089e5908de32d04a910"
)
CONTRACT_SHA256 = (
    "6539ff066b8abcd81cb111c3127124580e6bca44eb19c09ea8ae93175de7113f"
)
ENTRY_DERIVATIVE_SHA256 = (
    "ed5a99bb50b19881f2c9097072c9d17bf8871fde4a940a4c9b1d98501748c6bb"
)
FIXING_DERIVATIVE_SHA256 = (
    "1d09fb332bfc6cdbdce9e21695eaa4d88b6c7cb3a7b6681ced822b3c1baa49b6"
)
DERIVATIVES = {
    "entry_derivative_sha256": ENTRY_DERIVATIVE_SHA256,
    "fixing_derivative_sha256": FIXING_DERIVATIVE_SHA256,
}
FIXING_MEMBER = Path("final_adapter/fixing_adapter.py")
CONTRACT_MEMBER = Path("runtime/reference/contracts/phase1-compatibility.json")
STAGING_DIRECTORY = ".zy-native-adapter"

# Exact replacements preserve the archived source and all geometry checks.
_ENTRY_RUNTIME_BEFORE = b"""    runtime = bootstrap.require_qualified_runtime(
        work / "runtime/reference/contracts/phase1-compatibility.json")
    if runtime["compatibility_evaluation"]["matched_profile_id"] != (
            settings["native_profile_id"]):
        raise ValueError("Native profile differs from selected profile")
"""
_ENTRY_RUNTIME_AFTER = b"""    from tools import hosted_zy_native_entry
    runtime = hosted_zy_native_entry.verify_native_runtime(
        bootstrap, work / "runtime/reference/contracts/phase1-compatibility.json",
        family="ZY")
    hosted_zy_native_entry.load_staged_fixing(work)
"""
_ENTRY_EVIDENCE_BEFORE = (
    b'        "runtime_profile_id": settings["native_profile_id"],\n'
)
_ENTRY_EVIDENCE_AFTER = (
    b'        "runtime_profile_id": runtime["construction"]["profile_id"],\n'
    b'        "runtime_construction": runtime["construction"],\n'
)
_FIXING_RUNTIME_BEFORE = b"""    bootstrap.require_qualified_runtime(
        ROOT / "reference/contracts/phase1-compatibility.json")
"""
_FIXING_RUNTIME_AFTER = b"""    from tools.hosted_zy_native_entry import verify_native_runtime
    verify_native_runtime(
        bootstrap, ROOT / "reference/contracts/phase1-compatibility.json",
        family=family)
"""


def _source_bytes(path, expected_sha256):
    data = payload._regular(path).read_bytes()
    if sha256(data).hexdigest() != expected_sha256:
        raise ValueError("ZY construction source identity differs")
    return data


def _derive(data, replacements, expected_sha256):
    for before, after in replacements:
        if data.count(before) != 1:
            raise ValueError("ZY construction source replacement differs")
        data = data.replace(before, after, 1)
    if sha256(data).hexdigest() != expected_sha256:
        raise ValueError("ZY construction derivative identity differs")
    return data


def verify_native_runtime(bootstrap, contract, *, family):
    """Check the archived guard and exact live tuple for a ZY caller."""
    from tools import hosted_to_zy_generation as generation

    if family != "ZY" or tuple(contract.parts[-4:]) != CONTRACT_MEMBER.parts:
        raise ValueError("Scoped runtime check requires ZY construction")
    expected_bootstrap = contract.parents[2] / "tracktemplate/bootstrap.py"
    if Path(bootstrap.__file__) != expected_bootstrap:
        raise ValueError("ZY construction bootstrap did not come from archive")
    _source_bytes(expected_bootstrap, BOOTSTRAP_SHA256)
    _source_bytes(contract, CONTRACT_SHA256)
    observed = bootstrap.runtime_record()
    evaluation = bootstrap.evaluate_runtime(
        observed, bootstrap.load_contract(contract)
    )
    return {
        "runtime": observed,
        "construction": generation.verify_readiness_runtime(
            observed, evaluation
        ),
    }


def load_staged_fixing(work):
    """Load the reviewed fixing derivative before the retained context build."""
    if "fixing_adapter" in sys.modules or "fixing_geometry" in sys.modules:
        raise ValueError("ZY fixing modules must start unloaded")
    staging = work / STAGING_DIRECTORY
    staged_fixing = staging / FIXING_MEMBER.name
    _source_bytes(staged_fixing, FIXING_DERIVATIVE_SHA256)
    sys.path.insert(0, str(staging))
    fixing = import_module("fixing_adapter")
    geometry = sys.modules["fixing_geometry"]
    if (Path(fixing.__file__) != staged_fixing or fixing.LOCAL != work or
            Path(geometry.__file__) != work / "final_adapter/fixing_geometry.py"):
        raise ValueError("ZY fixing module provenance differs")


def construct(approved, generated, decision_sha256):
    """Execute only authorised native derivatives with archived inputs."""
    from tools import hosted_to_zy_generation as generation

    if decision_sha256 != generation.CONSTRUCTION_DECISION_SHA256:
        raise ValueError("Exact ZY construction decision missing")
    if (generated != approved.with_name("generated") or
            not generated.is_absolute() or not generated.is_dir() or
            any(path.is_symlink() for path in (generated, *generated.parents))):
        raise ValueError("ZY construction staging path differs")
    entry = approved / "x2/build_x2_zy.py"
    entry_source = _source_bytes(entry, generation.ENTRY_SHA256)
    _source_bytes(approved / "source" / FIXING_MEMBER, FIXING_SOURCE_SHA256)
    fixing_source = _source_bytes(
        generated / FIXING_MEMBER, FIXING_SOURCE_SHA256
    )
    entry_derivative = _derive(
        entry_source,
        ((_ENTRY_RUNTIME_BEFORE, _ENTRY_RUNTIME_AFTER),
         (_ENTRY_EVIDENCE_BEFORE, _ENTRY_EVIDENCE_AFTER)),
        ENTRY_DERIVATIVE_SHA256,
    )
    fixing_derivative = _derive(
        fixing_source, ((_FIXING_RUNTIME_BEFORE, _FIXING_RUNTIME_AFTER),),
        FIXING_DERIVATIVE_SHA256,
    )
    staging = generated / STAGING_DIRECTORY
    staging.mkdir(mode=0o700)
    staged_fixing = staging / FIXING_MEMBER.name
    staged_entry = staging / entry.name
    for path, data in ((staged_fixing, fixing_derivative),
                       (staged_entry, entry_derivative)):
        with payload._private_output(path) as stream:
            stream.write(data)
    namespace = {"__name__": "_hosted_zy_native_entry", "__file__": str(entry)}
    exec(compile(entry_derivative, str(staged_entry), "exec"), namespace)
    namespace["native"](approved / "source", generated)
    return dict(DERIVATIVES)
