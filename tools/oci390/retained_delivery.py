"""Receive the one approved retained OCI archive with a one-message key."""

from contextlib import contextmanager
from hashlib import sha256
from http.client import HTTPException
import json
import math
import os
from pathlib import Path
import re
import signal
import stat
import subprocess
import tempfile
from time import monotonic
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import Request, build_opener
from zipfile import BadZipFile, ZIP_DEFLATED, ZIP_STORED, ZipFile

from tools import hosted_oci390_artifact as artifacts
from tools.oci390 import build, oci_archive


# Independently verified result from the one authorised build and export.
ARTIFACT_ID = "16775053967"
EXPORT_RUN_ID = 49329094416
EXPORT_SHA = "439423702c3686d4635728bc510c14c60bcaec00"
ARTIFACT_BYTES = 1_059_874_840
ARTIFACT_SHA256 = "bc7a14a92e914c65dce4bcf9a840e8c8444e815734761db66ea5cbd35a2d060e"
CIPHERTEXT_BYTES = 1_059_873_267
CIPHERTEXT_SHA256 = "74fec5087cbaa14eab05e89e27ee8dce370385d3cdc7380f63dc359092f76b4b"
RECEIPT_BYTES = 1_311
RECEIPT_SHA256 = "a383f04b96cfcde5424448b94cacd4b830930dadf04077b0b612f48f4991e3bf"
ARCHIVE_BYTES = 1_059_739_136
ARCHIVE_SHA256 = "f0e02c9ab7984f957ed9c0e100ad4d5d091337ee21b81cbae39bdc4e9c53494b"
ARCHIVE = "oci266-image.tar"

ERROR_STAGES = {
    "retained-delivery-input", "retained-delivery-timeout",
    "retained-delivery-metadata", "retained-delivery-download",
    "retained-delivery-zip", "retained-delivery-decrypt",
    "retained-delivery-archive", "retained-delivery-cleanup",
}

_STREAM_BLOCK = 1024**2
_SECRET = re.compile(r"9(?:\.[0-9]{1,2})?:[0-9A-Fa-f]{64}")
_TOKEN = re.compile(r"[A-Za-z0-9._~+/-]+=*")
_STORAGE_HOST = re.compile(r"productionresultssa[0-9]+\.blob\.core\.windows\.net")


def _require(condition, stage):
    if not condition:
        raise build.BuildError(stage)


def _remaining(deadline):
    remaining = deadline - monotonic()
    _require(0 < remaining < math.inf, "retained-delivery-timeout")
    return remaining


@contextmanager
def _time_limit(deadline):
    def timeout(_signum, _frame):
        raise build.BuildError("retained-delivery-timeout")

    # Acquisition is a dedicated workflow step and owns its timer.
    _require(signal.getitimer(signal.ITIMER_REAL) == (0, 0), "retained-delivery-timeout")
    previous = signal.signal(signal.SIGALRM, timeout)
    try:
        signal.setitimer(signal.ITIMER_REAL, _remaining(deadline))
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)


def _verified_metadata(opener, token, deadline):
    stage = "retained-delivery-metadata"
    request = artifacts._artifact_request(ARTIFACT_ID, token)
    try:
        with opener.open(request, timeout=min(15, _remaining(deadline))) as response:
            _require(response.status == 200, stage)
            data = response.read(artifacts.METADATA_LIMIT + 1)
        _require(len(data) <= artifacts.METADATA_LIMIT, stage)
        metadata = json.loads(data)
    except (OSError, HTTPException, json.JSONDecodeError, UnicodeError, RecursionError):
        raise build.BuildError(stage) from None
    _require(isinstance(metadata, dict), stage)
    source = metadata.get("workflow_run")
    _require(
        metadata.get("id") == int(ARTIFACT_ID)
        and metadata.get("name") == f"oci266-image-export-{EXPORT_RUN_ID}"
        and metadata.get("size_in_bytes") == ARTIFACT_BYTES
        and metadata.get("digest") == f"sha256:{ARTIFACT_SHA256}"
        and metadata.get("expired") is False
        and isinstance(source, dict)
        and source.get("id") == EXPORT_RUN_ID and source.get("head_sha") == EXPORT_SHA,
        stage,
    )


def _storage_location(opener, token, deadline):
    stage = "retained-delivery-download"
    request = artifacts._artifact_request(ARTIFACT_ID, token, suffix="/zip")
    try:
        with opener.open(request, timeout=min(15, _remaining(deadline))):
            raise build.BuildError(stage)
    except HTTPError as error:
        with error:
            _require(error.code == 302, stage)
            location = error.headers.get("Location")
    except (OSError, HTTPException):
        raise build.BuildError(stage) from None
    _require(isinstance(location, str) and re.fullmatch(r"[!-~]{1,8192}", location), stage)
    try:
        parsed = urlsplit(location)
    except ValueError:
        raise build.BuildError(stage) from None
    _require(
        parsed.scheme == "https" and _STORAGE_HOST.fullmatch(parsed.netloc)
        and parsed.path and parsed.query and not parsed.fragment,
        stage,
    )
    return location


def _stream_exact(source, target, expected_size, expected_sha256, deadline, stage):
    remaining = expected_size
    checksum = sha256()
    while remaining:
        _remaining(deadline)
        block = source.read(min(_STREAM_BLOCK, remaining))
        _require(bool(block) and len(block) <= remaining, stage)
        checksum.update(block)
        target.write(block)
        remaining -= len(block)
    _remaining(deadline)
    _require(not source.read(1) and checksum.hexdigest() == expected_sha256, stage)


def _download(target, token, deadline):
    """Stream the exact ZIP with no repository token on the blob request."""
    stage = "retained-delivery-download"
    opener = build_opener(artifacts.github.NoRedirect)
    _verified_metadata(opener, token, deadline)
    try:
        storage = Request(_storage_location(opener, token, deadline))
        with opener.open(storage, timeout=min(30, _remaining(deadline))) as response:
            _require(
                response.status == 200 and response.headers.get("Content-Length") == str(ARTIFACT_BYTES),
                stage,
            )
            with target.open("xb") as output:
                _stream_exact(response, output, ARTIFACT_BYTES, ARTIFACT_SHA256, deadline, stage)
    except (OSError, HTTPException):
        raise build.BuildError(stage) from None


def _extract(archive_path, ciphertext, deadline):
    stage = "retained-delivery-zip"
    try:
        with ZipFile(archive_path) as archive:
            entries = archive.infolist()
            _require(
                len(entries) == 2 and {item.filename for item in entries}
                == {"image.oci.tar.gpg", "result.json"},
                stage,
            )
            for item in entries:
                file_type = stat.S_IFMT(item.external_attr >> 16)
                _require(
                    not item.is_dir() and file_type in (0, stat.S_IFREG)
                    and item.compress_type in (ZIP_STORED, ZIP_DEFLATED)
                    and item.flag_bits & 1 == 0,
                    stage,
                )
            receipt = archive.getinfo("result.json")
            image = archive.getinfo("image.oci.tar.gpg")
            _require(receipt.file_size == RECEIPT_BYTES and image.file_size == CIPHERTEXT_BYTES, stage)
            _require(sha256(archive.read(receipt)).hexdigest() == RECEIPT_SHA256, stage)
            with archive.open(image) as source, ciphertext.open("xb") as output:
                _stream_exact(source, output, CIPHERTEXT_BYTES, CIPHERTEXT_SHA256, deadline, stage)
    except (OSError, BadZipFile, RuntimeError, NotImplementedError):
        raise build.BuildError(stage) from None


def _decrypt(ciphertext, output, key, directory, deadline):
    stage = "retained-delivery-decrypt"
    try:
        subprocess.run(
            [
                "/usr/bin/gpg", "--no-options", "--homedir", str(directory), "--batch",
                "--no-tty", "--no-keyring", "--no-autostart",
                "--override-session-key-fd", "0", "--output", "-", "--decrypt", str(ciphertext),
            ],
            input=(key + "\n").encode("ascii"),
            stdout=output,
            stderr=subprocess.DEVNULL,
            env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"},
            timeout=_remaining(deadline),
            check=True,
        )
    except (OSError, subprocess.SubprocessError):
        raise build.BuildError(stage) from None


def acquire(work, *, artifact_token, session_key, deadline) -> Path:
    """Restore the exact archive in job-private scratch and remove the transfer."""
    stage = "retained-delivery-input"
    _require(isinstance(artifact_token, str) and _TOKEN.fullmatch(artifact_token), stage)
    _require(isinstance(session_key, str) and _SECRET.fullmatch(session_key), stage)
    private = Path(work) / "private"
    try:
        metadata = private.stat(follow_symlinks=False)
    except OSError:
        raise build.BuildError(stage) from None
    _require(
        stat.S_ISDIR(metadata.st_mode) and private.resolve() == private
        and stat.S_IMODE(metadata.st_mode) == 0o700 and metadata.st_uid == os.getuid(),
        stage,
    )

    archive = private / ARCHIVE
    _require(not archive.exists() and not archive.is_symlink(), stage)
    created = False
    passed = False
    try:
        try:
            with tempfile.TemporaryDirectory(prefix="oci266-transfer-", dir=private) as staging_name:
                staging = Path(staging_name)
                zip_path, ciphertext = staging / "transfer.zip", staging / "image.oci.tar.gpg"
                with _time_limit(deadline):
                    _download(zip_path, artifact_token, deadline)
                    _extract(zip_path, ciphertext, deadline)
                    fd = os.open(archive, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
                    created = True
                    with os.fdopen(fd, "wb") as plaintext:
                        _decrypt(ciphertext, plaintext, session_key, staging, deadline)
                    try:
                        identity = oci_archive.file_identity(archive, max_bytes=ARCHIVE_BYTES)
                    except oci_archive.ArchiveError:
                        raise build.BuildError("retained-delivery-archive") from None
                    _require(
                        identity == {"bytes": ARCHIVE_BYTES, "sha256": ARCHIVE_SHA256},
                        "retained-delivery-archive",
                    )
        except OSError:
            raise build.BuildError("retained-delivery-cleanup") from None
        _remaining(deadline)
        passed = True
    finally:
        if created and not passed:
            try:
                archive.unlink()
            except OSError:
                raise build.BuildError("retained-delivery-cleanup") from None
    return archive
