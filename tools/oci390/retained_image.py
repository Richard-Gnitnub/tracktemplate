"""Load the retained Issue 266 OCI image into the isolated Docker runner."""

from contextlib import contextmanager
import io
import json
import math
import os
from pathlib import Path
import signal
import stat
import tarfile
import tempfile
import time

from tools.oci390 import build, oci_archive


ARCHIVE_IDENTITY = {
    "archive_bytes": 1_059_739_136,
    "archive_sha256": "f0e02c9ab7984f957ed9c0e100ad4d5d091337ee21b81cbae39bdc4e9c53494b",
    "manifest_digest": "sha256:d19f8297d15a718b76a34376a500e2b22bc66359933752914383413414746a35",
    "config_digest": "sha256:17d7de307b7b0a715f3b762aa7acd070f2a72c114dbc3e0bfcc172be3aa693a2",
    "layer_count": 3,
}
ERROR_STAGES = {
    "import-path", "import-deadline", "import-archive", "import-wrapper", "import-baseline",
    "import-owner", "import-load", "import-image", "import-cleanup", "import-report",
}
_OWNER = "retained-image-owner.json"
_READY = "retained-image-ready"


def _work_scope(work, run_id):
    _, _, _, tag = build._names(run_id)
    work = build._work_path(work)
    private = work / "private"
    try:
        info = private.lstat()
        if (work.name != f"oci390-{run_id}" or not stat.S_ISDIR(info.st_mode)
                or info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) != 0o700):
            raise build.BuildError("import-path")
    except OSError:
        raise build.BuildError("import-path") from None
    return work, private, tag


def _archive_stat(path):
    value = path.lstat()
    if (not stat.S_ISREG(value.st_mode) or value.st_uid != os.getuid()
            or stat.S_IMODE(value.st_mode) & 0o077):
        raise build.BuildError("import-path")
    return value


def _file_state(info):
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


@contextmanager
def _file_deadline(deadline):
    """Bound local parsing, hashing and tar writing by the import deadline."""
    remaining = deadline - time.monotonic()
    if remaining <= 0 or signal.getitimer(signal.ITIMER_REAL) != (0, 0):
        raise build.BuildError("import-deadline")

    def expired(_signum, _frame):
        raise build.BuildError("import-deadline")

    previous = signal.signal(signal.SIGALRM, expired)
    try:
        signal.setitimer(signal.ITIMER_REAL, remaining)
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)


def _blob_path(digest):
    if not isinstance(digest, str) or not build.IMAGE_ID.fullmatch(digest):
        raise build.BuildError("import-wrapper")
    return f"blobs/sha256/{digest.split(':', 1)[1]}"


def _docker_archive(archive, wrapper, tag, fingerprint):
    """Add Docker's tag manifest while copying only verified OCI payload bytes."""
    try:
        with oci_archive._open_regular(archive) as raw:
            if _file_state(os.fstat(raw.fileno())) != fingerprint:
                raise build.BuildError("import-archive")
            with tarfile.open(fileobj=raw, mode="r:") as source:
                members = oci_archive._members(source, raw)
                manifest = oci_archive._document(
                    source, members[_blob_path(ARCHIVE_IDENTITY["manifest_digest"])],
                )
                config = _blob_path(manifest["config"]["digest"])
                layers = [_blob_path(layer["digest"]) for layer in manifest["layers"]]
                descriptor = json.dumps(
                    [{"Config": config, "Layers": layers, "RepoTags": [tag]}],
                    separators=(",", ":"),
                ).encode()
                with tarfile.open(wrapper, "x", format=tarfile.USTAR_FORMAT) as target:
                    header = tarfile.TarInfo("manifest.json")
                    header.size = len(descriptor)
                    target.addfile(header, io.BytesIO(descriptor))
                    for name in dict.fromkeys([config, *layers]):
                        header = tarfile.TarInfo(name)
                        header.size = members[name].size
                        with source.extractfile(members[name]) as data:
                            target.addfile(header, data)
            if _file_state(os.fstat(raw.fileno())) != fingerprint:
                raise build.BuildError("import-archive")
    except (tarfile.TarError, oci_archive.ArchiveError, OSError, KeyError, TypeError):
        raise build.BuildError("import-wrapper") from None


def _intent(path, run_id, started, before):
    with path.open("x", encoding="ascii") as stream:
        os.fchmod(stream.fileno(), 0o600)
        json.dump({
            "run_id": run_id, "deadline": started + build.PREPARATION_SECONDS,
            "previous_images": sorted(before),
        }, stream)


def _number(value):
    return type(value) is int or (type(value) is float and math.isfinite(value))


def _read_intent(path, run_id):
    try:
        if _archive_stat(path).st_size > 128 * 1024:
            raise build.BuildError("import-owner")
        value = json.loads(path.read_text(encoding="ascii"))
        before, deadline = value["previous_images"], value["deadline"]
        if (set(value) != {"run_id", "previous_images", "deadline"} or value["run_id"] != run_id
                or not isinstance(before, list) or not _number(deadline)
                or not all(isinstance(item, str) and build.IMAGE_ID.fullmatch(item) for item in before)
                or ARCHIVE_IDENTITY["config_digest"] in before):
            raise build.BuildError("import-owner")
        return set(before), deadline
    except (OSError, ValueError, TypeError, KeyError):
        raise build.BuildError("import-owner") from None


def _inspect(work, deadline, name, tags, stage):
    try:
        detail = json.loads(build._docker(
            work, deadline, stage, "image", "inspect", "--format", "{{json .}}", name,
        ))
        if (detail["Id"] != ARCHIVE_IDENTITY["config_digest"]
                or [detail["Os"], detail["Architecture"]] != build.PLATFORM.split("/")
                or (detail["RepoTags"] or []) != tags or detail["RepoDigests"]):
            raise build.BuildError(stage)
    except (ValueError, TypeError, KeyError):
        raise build.BuildError(stage) from None


def prepare(work, run_id, archive, *, started):
    """Verify and load the retained OCI archive within the existing import bound."""
    work, private, tag = _work_scope(work, run_id)
    archive = Path(archive)
    if archive.parent != private:
        raise build.BuildError("import-path")
    now = time.monotonic()
    if not _number(started) or not 0 < started <= now:
        raise build.BuildError("import-deadline")
    deadline = started + build.PREPARATION_SECONDS - build.CLEANUP_SECONDS
    intent = private / _OWNER
    ready = private / _READY
    recorded = False
    try:
        owner_before = _archive_stat(archive)
        with tempfile.TemporaryDirectory(prefix="docker-load-", dir=private) as temp:
            wrapper = Path(temp) / "image.tar"
            with _file_deadline(deadline):
                try:
                    verified = oci_archive.verify_archive(archive)
                except oci_archive.ArchiveError:
                    raise build.BuildError("import-archive") from None
                if verified != ARCHIVE_IDENTITY:
                    raise build.BuildError("import-archive")
                _docker_archive(archive, wrapper, tag, _file_state(owner_before))

            before = build._images(work, deadline, "import-baseline")
            if (verified["config_digest"] in before
                    or build._tag_id(work, deadline, "import-baseline", tag) is not None
                    or os.path.lexists(ready)):
                raise build.BuildError("import-baseline")
            try:
                _intent(intent, run_id, started, before)
            except OSError:
                raise build.BuildError("import-owner") from None
            recorded = True
            build._docker(
                work, deadline, "import-load", "image", "load", "--quiet", "--input", str(wrapper),
            )
            _inspect(work, deadline, tag, [tag], "import-image")
            if build._images(work, deadline, "import-image") != before | {verified["config_digest"]}:
                raise build.BuildError("import-image")

        elapsed = time.monotonic() - started
        report = {**verified, "image_tag": tag, "image_id": verified["config_digest"],
                  "platform": build.PLATFORM, "elapsed_seconds": elapsed}
        validate_report(report, run_id)
        ready.touch(mode=0o600, exist_ok=False)
        return report
    except BaseException as error:
        if recorded:
            try:
                cleanup(work, run_id)
            except build.BuildError:
                pass  # The comparison finalizer checks owned cleanup again.
        if isinstance(error, OSError):
            raise build.BuildError("import-wrapper") from None
        raise


def validate_report(report, run_id):
    """Require evidence for the exact verified archive and imported identity."""
    _, _, _, tag = build._names(run_id)
    expected = {
        **ARCHIVE_IDENTITY, "image_tag": tag, "image_id": ARCHIVE_IDENTITY["config_digest"],
        "platform": build.PLATFORM,
    }
    if (not isinstance(report, dict) or set(report) != set(expected) | {"elapsed_seconds"}
            or any(report[key] != value for key, value in expected.items())
            or type(report["archive_bytes"]) is not int or type(report["layer_count"]) is not int
            or not _number(report["elapsed_seconds"])
            or not 0 <= report["elapsed_seconds"] <= build.PREPARATION_SECONDS - build.CLEANUP_SECONDS):
        raise build.BuildError("import-report")


def cleanup(work, run_id):
    """Remove only the image introduced by this run and verify its Docker baseline."""
    work, private, tag = _work_scope(work, run_id)
    result = {key: True for key in ("clean", "builder", "cache", "image", "scratch")}
    intent = private / _OWNER
    if not os.path.lexists(intent):
        return result

    before, preparation_deadline = _read_intent(intent, run_id)
    deadline = time.monotonic() + build.CLEANUP_SECONDS
    ready = private / _READY
    try:
        if not os.path.lexists(ready):
            deadline = min(deadline, preparation_deadline)
        elif _archive_stat(ready).st_size:
            raise build.BuildError("import-cleanup")
        image_id = ARCHIVE_IDENTITY["config_digest"]
        live = build._images(work, deadline, "import-cleanup")
        tag_id = build._tag_id(work, deadline, "import-cleanup", tag)
        if tag_id is not None:
            if tag_id != image_id or image_id not in live:
                raise build.BuildError("import-cleanup")
            _inspect(work, deadline, tag, [tag], "import-cleanup")
            build._docker(work, deadline, "import-cleanup", "image", "rm", tag, output=False)
        elif image_id in live:
            _inspect(work, deadline, image_id, [], "import-cleanup")
            build._docker(work, deadline, "import-cleanup", "image", "rm", image_id, output=False)
        if (build._images(work, deadline, "import-cleanup") != before
                or build._tag_id(work, deadline, "import-cleanup", tag) is not None):
            raise build.BuildError("import-cleanup")
    except OSError:
        raise build.BuildError("import-cleanup") from None
    return result
