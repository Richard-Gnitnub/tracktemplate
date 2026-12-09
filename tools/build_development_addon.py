"""Stage the TrackTemplate Addon from one exact local Git commit."""

import argparse
from contextlib import ExitStack
from hashlib import sha256
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess


ROOT = Path(__file__).resolve().parents[1]
ENTRY_ROOT = "tools/development_addon"
ENTRY_FILES = (
    "freecad/tracktemplate_dev/__init__.py",
    "freecad/tracktemplate_dev/init_gui.py",
)
REQUIRED_FILES = {
    "LICENSE": "LICENSE",
    "reference/contracts/phase1-compatibility.json":
        "reference/contracts/phase1-compatibility.json",
    **{f"{ENTRY_ROOT}/{name}": name for name in ENTRY_FILES},
}
PACKAGE_FILES = {
    f"{ENTRY_ROOT}/package.xml": "package.xml",
    f"{ENTRY_ROOT}/TrackTemplate.svg": "TrackTemplate.svg",
    "NOTICE.md": "NOTICE.md",
}
MANIFEST_NAME = "development-addon-manifest.json"


def _git(repository, *arguments):
    return subprocess.run(
        ["git", "--no-replace-objects", "-C", str(repository), *arguments],
        env={**os.environ, "GIT_ALLOW_PROTOCOL": ""},
        capture_output=True,
        check=True,
    ).stdout


def _source_files(repository, commit, required_files):
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("Use the full lowercase Git commit ID.")
    if _git(repository, "cat-file", "-t", commit) != b"commit\n":
        raise ValueError("The specified Git object is not a commit.")
    entries = _git(
        repository,
        "ls-tree", "--full-tree", "-r", "-z", commit, "--",
        "tracktemplate", *required_files,
    )
    selected = {}
    for entry in entries.split(b"\0"):
        if not entry:
            continue
        info, raw_source = entry.split(b"\t", 1)
        mode, kind, object_id = info.decode("ascii").split()
        source = raw_source.decode("utf-8")
        if mode not in ("100644", "100755") or kind != "blob":
            raise ValueError(f"Addon source must be a regular file: {source}")
        path = PurePosixPath(source)
        if (
            not path.parts
            or path.is_absolute()
            or ".." in path.parts
            or path.as_posix() != source
            or "\\" in source
        ):
            raise ValueError(f"The Addon source path is invalid: {source}")
        if source in required_files:
            name = required_files[source]
        elif path.parts[0] == "tracktemplate" and path.suffix == ".py":
            name = source
        else:
            raise ValueError(f"Source path is outside Addon scope: {source}")
        selected[name] = (source, object_id)
    required = {*required_files.values(), "tracktemplate/__init__.py",
                "tracktemplate/bootstrap.py"}
    missing = sorted(required - selected.keys())
    if missing:
        raise ValueError("Missing Git Addon files: " + ", ".join(missing))
    return selected


def _write_new(path, payload, rollback):
    with path.open("xb") as stream:
        rollback.callback(path.unlink)
        stream.write(payload)


def build_addon(repository, commit, destination, *, package=False):
    """Create a new Addon directory and return its file manifest."""
    destination = Path(destination).absolute()
    if destination.parent.resolve(strict=True) != destination.parent:
        raise ValueError("Use an existing Addon parent without symlinks.")
    required_files = {**REQUIRED_FILES, **PACKAGE_FILES} if package else REQUIRED_FILES
    selected = _source_files(repository, commit, required_files)
    payloads = {}
    manifest = {"schema_version": 1, "source_commit": commit, "files": {}}
    directories = set()
    for name, (source, object_id) in sorted(selected.items()):
        payload = _git(repository, "cat-file", "blob", object_id)
        payloads[name] = payload
        manifest["files"][name] = {
            "source": source,
            "bytes": len(payload),
            "sha256": sha256(payload).hexdigest(),
        }
        directories.update(Path(name).parents)
    with ExitStack() as rollback:
        destination.mkdir(mode=0o700)
        rollback.callback(destination.rmdir)
        for relative in sorted(directories - {Path(".")}, key=lambda path: (
            len(path.parts), path,
        )):
            directory = destination / relative
            directory.mkdir()
            rollback.callback(directory.rmdir)
        for name, payload in payloads.items():
            _write_new(destination / name, payload, rollback)
        _write_new(
            destination / MANIFEST_NAME,
            (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode(),
            rollback,
        )
        rollback.pop_all()
    return manifest


def main():
    """Build from a full commit ID without reading the working-tree files."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("commit")
    parser.add_argument("destination", type=Path)
    parser.add_argument("--package", action="store_true",
                        help="include versioned FreeCAD metadata and notices")
    args = parser.parse_args()
    try:
        build_addon(ROOT, args.commit, args.destination, package=args.package)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.error(str(error))
    print(args.destination / MANIFEST_NAME)


if __name__ == "__main__":
    main()
