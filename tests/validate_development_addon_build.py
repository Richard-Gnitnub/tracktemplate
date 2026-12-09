"""Check Addon staging and metadata against the pinned Git tree."""

from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch
from xml.etree import ElementTree


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import build_development_addon as builder  # noqa: E402


def git(repository, *arguments):
    return subprocess.check_output(
        [
            "git", "-C", str(repository), "-c", "core.hooksPath=/dev/null",
            "-c", "user.name=TrackTemplate validation",
            "-c", "user.email=validation@example.invalid",
            "-c", "commit.gpgsign=false", *arguments,
        ],
        env={key: value for key, value in os.environ.items()
             if not key.startswith("GIT_")},
        stderr=subprocess.PIPE,
    )


def reject(repository, commit, target, error_type):
    try:
        builder.build_addon(repository, commit, target)
    except error_type:
        return
    raise AssertionError(f"Build unexpectedly succeeded for {target}")


def validate_package(repository, commit, root, development_manifest):
    """Check versioned payload scope, layout, and compatibility metadata."""
    destination = root / "package"
    manifest = builder.build_addon(repository, commit, destination, package=True)
    actual_sources = {name: entry["source"] for name, entry in manifest["files"].items()}
    expected_sources = {
        **{name: entry["source"] for name, entry in development_manifest["files"].items()},
        **{name: source for source, name in builder.PACKAGE_FILES.items()},
    }
    assert actual_sources == expected_sources
    for name, entry in development_manifest["files"].items():
        assert manifest["files"][name] == entry
    for source, name in builder.PACKAGE_FILES.items():
        payload = (ROOT / source).read_bytes()
        assert (destination / name).read_bytes() == payload
        assert manifest["files"][name]["sha256"] == sha256(payload).hexdigest()

    namespace = {"": "https://wiki.freecad.org/Package_Metadata"}
    metadata = ElementTree.parse(destination / "package.xml").getroot()
    assert metadata.tag == f"{{{namespace['']}}}package"
    assert metadata.attrib == {"format": "1"}
    for tag in ("name", "version", "date", "description", "maintainer"):
        assert metadata.findtext(tag, namespaces=namespace).strip()
    assert metadata.findtext("license", namespaces=namespace) == "GPL-3.0-or-later"
    assert metadata.find("license", namespace).get("file") == "LICENSE"
    icon_name = metadata.findtext("icon", namespaces=namespace)
    assert (destination / icon_name).is_file()
    assert metadata.findtext("content/workbench/icon", namespaces=namespace) == icon_name

    contract_source = ROOT / "reference/contracts/phase1-compatibility.json"
    profiles = json.loads(contract_source.read_text())["runtime_baseline"]["qualified_profiles"]
    target = next(profile for profile in profiles if profile["profile_id"] == (
        "linux-x86_64-flatpak-freecad-1.1.4-py3.13.15-qt6.11.2-coin4.0.10"
    ))["exact_match"]
    assert metadata.findtext("freecadmin", namespaces=namespace) == ".".join(
        map(str, target["freecad.version_info"])
    )
    # FreeCAD compares its build revision as well as the release number.
    assert metadata.find("freecadmax", namespace) is None
    assert metadata.findtext("pythonmin", namespaces=namespace) == ".".join(
        map(str, target["python.version_info"][:2])
    )
    loader = ROOT / builder.ENTRY_ROOT / "freecad/tracktemplate_dev/init_gui.py"
    class_name = metadata.findtext("content/workbench/classname", namespaces=namespace)
    assert f"FreeCADGui.addWorkbench({class_name}())" in loader.read_text()


def validate():
    """Check copied bytes, manifest scope and fail-closed staging."""
    with TemporaryDirectory() as workspace:
        root = Path(workspace).resolve()
        repository = root / "source"
        repository.mkdir()
        git(repository, "init", "-q", "--template=", "--object-format=sha1")
        payloads = {
            **{path: path.encode() for path in builder.REQUIRED_FILES},
            **{path: (ROOT / path).read_bytes() for path in builder.PACKAGE_FILES},
            "tracktemplate/__init__.py": b'"""Fixture package."""\n',
            "tracktemplate/bootstrap.py": b"VERSION = 1\n",
            "test-only.FCMacro": b"outside the Addon",
        }
        for name, payload in payloads.items():
            path = repository / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(payload)
        git(repository, "add", "--all")
        git(repository, "commit", "-qm", "Addon fixture")
        commit = git(repository, "rev-parse", "HEAD").decode().strip()
        changed_file = repository / "tracktemplate/bootstrap.py"
        changed_file.write_text("VERSION = 99\n")
        (repository / "tracktemplate/untracked.py").touch()

        target = root / "addon"
        manifest = builder.build_addon(repository, commit, target)
        written_manifest = target / builder.MANIFEST_NAME
        assert json.loads(written_manifest.read_text()) == manifest
        assert manifest["source_commit"] == commit
        expected_map = {
            **builder.REQUIRED_FILES,
            "tracktemplate/__init__.py": "tracktemplate/__init__.py",
            "tracktemplate/bootstrap.py": "tracktemplate/bootstrap.py",
        }
        written_paths = {
            path.relative_to(target).as_posix()
            for path in target.rglob("*") if path.is_file()
        }
        assert written_paths == {*expected_map.values(), builder.MANIFEST_NAME}
        assert set(manifest["files"]) == set(expected_map.values())
        for name, relative in expected_map.items():
            payload = payloads[name]
            assert (target / relative).read_bytes() == payload
            assert manifest["files"][relative] == {
                "source": name,
                "bytes": len(payload),
                "sha256": sha256(payload).hexdigest(),
            }
        validate_package(repository, commit, root, manifest)
        reject(repository, commit, target, FileExistsError)
        staged_bootstrap = target / "tracktemplate/bootstrap.py"
        assert staged_bootstrap.read_bytes() == b"VERSION = 1\n"

        absent = root / "absent"
        reject(repository, "HEAD", absent, ValueError)
        blob = git(repository, "rev-parse", "HEAD:LICENSE").decode().strip()
        reject(repository, blob, absent, ValueError)
        assert not absent.exists()

        alias = root / "alias"
        alias.symlink_to(target, target_is_directory=True)
        reject(repository, commit, alias / "new", ValueError)
        assert not (target / "new").exists()

        def reject_manifest(path, payload, rollback):
            if path.name == builder.MANIFEST_NAME:
                raise OSError("injected manifest write failure")
            write_new(path, payload, rollback)

        write_new = builder._write_new
        with patch.object(builder, "_write_new", side_effect=reject_manifest):
            reject(repository, commit, absent, OSError)
        assert not absent.exists()

        tracked_link = repository / "tracktemplate/link.py"
        tracked_link.symlink_to("bootstrap.py")
        git(repository, "add", "--", "tracktemplate/link.py")
        git(repository, "commit", "-qm", "Reject Git symlink")
        link_commit = git(repository, "rev-parse", "HEAD").decode().strip()
        reject(repository, link_commit, absent, ValueError)
        assert not absent.exists()
    print("Addon exact Git source, staging and package metadata checks passed")


if __name__ == "__main__":
    validate()
