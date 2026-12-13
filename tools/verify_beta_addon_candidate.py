"""Verify the proposed beta Addon in a temporary directory without FreeCAD."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

from tools import build_development_addon as builder
from tracktemplate.adapters.freecad.set001_export import _addon_sources
from tracktemplate.bootstrap import evaluate_runtime


ROOT = Path(__file__).resolve().parents[1]
CONTRACT = "reference/contracts/phase1-compatibility.json"
GUIDE = "reference/OPERATOR_GUIDE.md"
PIN = ROOT / "tools/development_addon/beta_candidate.json"


def git(repository, *args, payload=None, identity=None):
    """Limit Git to local objects and use the retained fixture identity."""
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_ALLOW_PROTOCOL="")
    if identity is not None:
        for role in ("AUTHOR", "COMMITTER"):
            for field in ("name", "email", "date"):
                env[f"GIT_{role}_{field.upper()}"] = identity[field]
    return subprocess.run(
        ["git", "--no-replace-objects", "-C", str(repository), *args],
        check=True, stdout=subprocess.PIPE, input=payload, env=env,
    ).stdout


def recreate_fixture(repository, pin, contract):
    """Recreate the tested one-file delta outside the repository."""
    base = pin["protected_source_commit"]
    objects = os.fsdecode(
        git(ROOT, "rev-parse", "--path-format=absolute", "--git-path", "objects").strip()
    )
    repository.mkdir()
    git(repository, "init", "--quiet", "--bare", "--template=", "--object-format=sha1")
    (repository / "objects/info/alternates").write_bytes(os.fsencode(objects) + b"\n")
    git(repository, "read-tree", base)
    blob = git(repository, "hash-object", "-w", "--stdin", payload=contract).decode().strip()
    git(repository, "update-index", "--cacheinfo", "100644", blob, CONTRACT)
    tree = git(repository, "write-tree").decode().strip()
    identity = pin["fixture_identity"]
    fixture = git(
        repository, "commit-tree", tree, "-p", base, identity=identity,
        payload=(identity["message"] + "\n").encode(),
    ).decode().strip()
    assert fixture == pin["fixture_commit"], "Fixture commit differs from the tested commit"
    delta = git(repository, "diff-tree", "--no-commit-id", "-r", "--name-only", base, fixture)
    assert delta.decode().splitlines() == [CONTRACT], "Fixture changed other source files"
    return fixture


def verify_runtime(path, pin, shared, embedded):
    """Replay the reviewed runtime record through the two real contracts."""
    payload = path.read_bytes()
    assert sha256(payload).hexdigest() == pin["first_start_result_sha256"]
    result = json.loads(payload)
    assert result["status"] == "PASS"
    assert result["manifest_sha256"] == pin["manifest_sha256"]
    assert result["source_commit"] == pin["fixture_commit"]
    runtime = result["qualification"]["runtime"]
    accepted = evaluate_runtime(runtime, embedded)
    assert accepted["status"] == "qualified"
    assert accepted["matched_profile_id"] == pin["proposed_profile"]["profile_id"]
    shared_status = evaluate_runtime(runtime, shared)["status"]
    assert shared_status == "unqualified"
    return {"embedded_match": accepted["matched_profile_id"], "shared_status": shared_status}


def verify_candidate(first_start_result):
    """Check the tested package identity, source equivalence and manifest consumer."""
    pin = json.loads(PIN.read_bytes())
    profile = pin["proposed_profile"]
    assert pin["status"] == profile["status"] == "proposal-only"
    base = pin["protected_source_commit"]
    original = git(ROOT, "show", f"{base}:{CONTRACT}")
    assert sha256(original).hexdigest() == pin["shared_contract_sha256"]
    embedded = json.loads(original)
    profiles = embedded["runtime_baseline"]["qualified_profiles"]
    assert len(profiles) == 5 and profile["profile_id"] not in {
        item["profile_id"] for item in profiles
    }
    profiles.append(profile)
    candidate_contract = (json.dumps(embedded, indent=2) + "\n").encode()
    assert sha256(candidate_contract).hexdigest() == pin["embedded_contract_sha256"]

    builder_path = "tools/build_development_addon.py"
    assert (ROOT / builder_path).read_bytes() == git(ROOT, "show", f"{base}:{builder_path}")
    compared = pin["compared_protected_commit"]
    guide = git(ROOT, "show", f"{compared}:{GUIDE}")
    assert sha256(guide).hexdigest() == pin["operator_guide_sha256"]
    with TemporaryDirectory(prefix="tracktemplate-beta-proof-") as temp:
        directory = Path(temp)
        fixture_repo = directory / "fixture.git"
        fixture = recreate_fixture(fixture_repo, pin, candidate_contract)
        target = directory / "tracktemplate_dev"
        manifest = builder.build_addon(fixture_repo, fixture, target, package=True)
        manifest_sha = sha256((target / builder.MANIFEST_NAME).read_bytes()).hexdigest()
        assert manifest_sha == pin["manifest_sha256"], "Addon manifest differs from first start"
        assert (target / CONTRACT).read_bytes() == candidate_contract
        assert len(manifest["files"]) == pin["payload_count"]
        assert len(_addon_sources(target)) == pin["payload_count"] + 1
        version = ElementTree.parse(target / "package.xml").findtext("{*}version")
        assert version == pin["package_version"]
        sources = [record["source"] for record in manifest["files"].values()]
        for revision in (pin["feature_freeze_commit"], compared):
            git(ROOT, "diff", "--quiet", base, revision, "--", builder_path, *sources)

    report = {
        "status": "PASS",
        "scope": pin["status"],
        "protected_source_commit": base,
        "compared_protected_commit": compared,
        "fixture_commit": fixture,
        "package_version": version,
        "manifest_sha256": manifest_sha,
        "payload_count": len(sources),
    }
    if first_start_result is not None:
        report["runtime"] = verify_runtime(
            first_start_result, pin, json.loads(original), embedded,
        )
    return report


def main():
    """Print the offline package verification result as JSON."""
    if not __debug__:
        raise RuntimeError("Run this verifier without Python optimization.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--first-start-result", type=Path,
        help="Also verify the exact retained runtime observation against both contracts.",
    )
    options = parser.parse_args()
    print(json.dumps(verify_candidate(options.first_start_result), sort_keys=True))


if __name__ == "__main__":
    main()
