"""Verify a Docker Buildx OCI tar and encrypt it for an explicit recipient."""

from __future__ import annotations

import base64
import binascii
import hashlib
import json
import math
import os
from pathlib import Path
import re
import stat
import subprocess
import tarfile
import tempfile
from typing import BinaryIO


MAX_ARCHIVE_BYTES = 2 * 1024**3
MAX_CIPHERTEXT_BYTES = MAX_ARCHIVE_BYTES + 32 * 1024**2
_MAX_JSON_BYTES = 1024**2
_MAX_PUBLIC_KEY_BYTES = 16 * 1024
_MAX_MEMBERS = 1024
_CHUNK_SIZE = 1024**2
_BLOCK_SIZE = 512
_MANIFEST_MEDIA_TYPE = "application/vnd.oci.image.manifest.v1+json"
_CONFIG_MEDIA_TYPE = "application/vnd.oci.image.config.v1+json"
_LAYER_MEDIA_TYPES = {
    "application/vnd.oci.image.layer.v1.tar",
    "application/vnd.oci.image.layer.v1.tar+gzip",
    "application/vnd.oci.image.layer.v1.tar+zstd",
}
_DIGEST = re.compile(r"sha256:([a-f0-9]{64})")
_BLOB_NAME = re.compile(r"blobs/sha256/[a-f0-9]{64}")
_FINGERPRINT = re.compile(r"[a-fA-F0-9]{40}")
_BEGIN_PUBLIC_KEY = b"-----BEGIN PGP PUBLIC KEY BLOCK-----"
_END_PUBLIC_KEY = b"-----END PGP PUBLIC KEY BLOCK-----"


class ArchiveError(ValueError):
    """A fixed error message suitable for reporting without exposing inputs."""


def _open_regular(path: Path) -> BinaryIO:
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    if not stat.S_ISREG(os.fstat(descriptor).st_mode):
        os.close(descriptor)
        raise ArchiveError("OCI archive is not a regular file")
    return os.fdopen(descriptor, "rb")


def _identity(raw: BinaryIO, before: os.stat_result) -> dict:
    raw.seek(0)
    digest = hashlib.file_digest(raw, "sha256").hexdigest()
    after = os.fstat(raw.fileno())
    if (before.st_size, before.st_mtime_ns, before.st_ctime_ns) != (
        after.st_size, after.st_mtime_ns, after.st_ctime_ns
    ):
        raise ArchiveError("OCI file changed during verification")
    return {"bytes": before.st_size, "sha256": digest}


def file_identity(path: str | Path, *, max_bytes: int) -> dict:
    """Hash a regular file without following a symlink or exceeding its bound."""
    try:
        with _open_regular(Path(path)) as raw:
            before = os.fstat(raw.fileno())
            if not 0 < before.st_size <= max_bytes:
                raise ArchiveError("OCI file size is outside its limit")
            return _identity(raw, before)
    except OSError:
        raise ArchiveError("OCI file cannot be read") from None


def _object(pairs: list[tuple[str, object]]) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ArchiveError("OCI JSON contains a duplicate field")
        result[key] = value
    return result


def _document(archive: tarfile.TarFile, member: tarfile.TarInfo) -> dict:
    if not 0 < member.size <= _MAX_JSON_BYTES:
        raise ArchiveError("OCI JSON exceeds its size limit")
    with archive.extractfile(member) as stream:
        data = json.load(stream, object_pairs_hook=_object)
    if not isinstance(data, dict):
        raise ArchiveError("OCI JSON is not an object")
    return data


def _members(archive: tarfile.TarFile, raw: BinaryIO) -> dict[str, tarfile.TarInfo]:
    files = {}
    names = set()
    next_header = 0
    for member in archive:
        if len(names) >= _MAX_MEMBERS:
            raise ArchiveError("OCI archive has too many members")
        name = member.name.removeprefix("./").rstrip("/") if member.isdir() else (
            member.name.removeprefix("./")
        )
        if name in names:
            raise ArchiveError("OCI archive contains a duplicate member")
        names.add(name)
        if member.isdir() and name in {"", ".", "blobs", "blobs/sha256"}:
            relative_path = member.name.removeprefix("./")
            if relative_path.startswith("/") or member.size != 0:
                raise ArchiveError("OCI archive contains an invalid directory")
        elif member.type in {tarfile.REGTYPE, tarfile.AREGTYPE} and not member.issparse() and (
            name in {"oci-layout", "index.json"} or _BLOB_NAME.fullmatch(name)
        ):
            files[name] = member
        else:
            raise ArchiveError("OCI archive contains an unexpected member")
        next_header = member.offset_data + (member.size + _BLOCK_SIZE - 1) // _BLOCK_SIZE * _BLOCK_SIZE

    # tarfile accepts missing end markers and ignores nonzero data after them.
    raw.seek(next_header)
    end = raw.read(2 * _BLOCK_SIZE)
    if end != b"\0" * (2 * _BLOCK_SIZE):
        raise ArchiveError("OCI archive is truncated or has an invalid end marker")
    while padding := raw.read(_CHUNK_SIZE):
        if padding.count(0) != len(padding):
            raise ArchiveError("OCI archive contains data after its end marker")
    return files


def _blob(
    archive: tarfile.TarFile,
    members: dict[str, tarfile.TarInfo],
    descriptor: object,
    accepted_types: set[str],
    verified: set[str],
) -> tuple[str, tarfile.TarInfo]:
    if not isinstance(descriptor, dict) or descriptor.get("mediaType") not in accepted_types:
        raise ArchiveError("OCI descriptor has an unexpected media type")
    digest = descriptor.get("digest")
    size = descriptor.get("size")
    if not isinstance(digest, str) or not (match := _DIGEST.fullmatch(digest)):
        raise ArchiveError("OCI descriptor does not specify a SHA-256 digest")
    if type(size) is not int or size <= 0 or "urls" in descriptor or "data" in descriptor:
        raise ArchiveError("OCI descriptor does not identify a local blob")
    name = f"blobs/sha256/{match[1]}"
    member = members.get(name)
    if member is None or member.size != size:
        raise ArchiveError("OCI blob is missing or its size differs from the descriptor")
    if name not in verified:
        with archive.extractfile(member) as stream:
            actual = hashlib.file_digest(stream, "sha256").hexdigest()
        if actual != match[1]:
            raise ArchiveError("OCI blob hash differs from the descriptor")
        verified.add(name)
    return digest, member


def _image(archive: tarfile.TarFile, members: dict[str, tarfile.TarInfo]) -> dict:
    if not {"oci-layout", "index.json"} <= members.keys():
        raise ArchiveError("OCI archive is missing its layout or index")
    layout = _document(archive, members["oci-layout"])
    index = _document(archive, members["index.json"])
    descriptors = index.get("manifests")
    if layout.get("imageLayoutVersion") != "1.0.0" or index.get("schemaVersion") != 2:
        raise ArchiveError("OCI image layout or index version differs")
    if not isinstance(descriptors, list) or len(descriptors) != 1:
        raise ArchiveError("OCI index must reference exactly one image manifest")

    verified = set()
    descriptor = descriptors[0]
    manifest_digest, manifest_member = _blob(
        archive, members, descriptor, {_MANIFEST_MEDIA_TYPE}, verified
    )
    if "platform" in descriptor and not _linux_amd64(descriptor["platform"]):
        raise ArchiveError("OCI manifest platform is not Linux amd64")
    manifest = _document(archive, manifest_member)
    layers = manifest.get("layers")
    if manifest.get("schemaVersion") != 2 or not isinstance(layers, list) or not layers:
        raise ArchiveError("OCI image manifest version or layers differ")
    config_digest, config_member = _blob(
        archive, members, manifest.get("config"), {_CONFIG_MEDIA_TYPE}, verified
    )
    if not _linux_amd64(_document(archive, config_member)):
        raise ArchiveError("OCI image config is not Linux amd64")
    for layer in layers:
        _blob(archive, members, layer, _LAYER_MEDIA_TYPES, verified)
    if members.keys() - {"oci-layout", "index.json"} != verified:
        raise ArchiveError("OCI archive contains an unreferenced blob")
    return {
        "manifest_digest": manifest_digest,
        "config_digest": config_digest,
        "layer_count": len(layers),
    }


def _linux_amd64(platform: object) -> bool:
    return (
        isinstance(platform, dict)
        and platform.get("os") == "linux"
        and platform.get("architecture") == "amd64"
    )


def verify_archive(path: str | Path) -> dict:
    """Fingerprint one complete OCI tar without extracting any member."""
    try:
        with _open_regular(Path(path)) as raw:
            before = os.fstat(raw.fileno())
            if not 0 < before.st_size <= MAX_ARCHIVE_BYTES or before.st_size % _BLOCK_SIZE:
                raise ArchiveError("OCI archive size is outside its limit or alignment")
            with tarfile.open(fileobj=raw, mode="r:") as archive:
                image = _image(archive, _members(archive, raw))
            identity = _identity(raw, before)
    except (OSError, tarfile.TarError, UnicodeError, TypeError, json.JSONDecodeError, RecursionError):
        raise ArchiveError("OCI archive cannot be read or parsed") from None
    return {"archive_bytes": identity["bytes"], "archive_sha256": identity["sha256"], **image}


def _gpg(home: str) -> list[str]:
    return [
        "/usr/bin/gpg", "--no-options", "--homedir", home, "--batch", "--no-tty",
        "--no-autostart",
    ]


def prepare_recipient(public_key_b64: str, fingerprint: str, directory: str | Path) -> Path:
    """Accept one pinned ASCII-armored public certificate and stage it locally."""
    if not _FINGERPRINT.fullmatch(fingerprint):
        raise ArchiveError("OCI transport fingerprint is invalid")
    if len(public_key_b64) > ((_MAX_PUBLIC_KEY_BYTES + 2) // 3) * 4:
        raise ArchiveError("OCI transport public key exceeds its size limit")
    try:
        public_key = base64.b64decode(public_key_b64, validate=True)
    except (binascii.Error, ValueError):
        raise ArchiveError("OCI transport public key is not valid base64") from None
    lines = public_key.rstrip(b"\r\n").splitlines()
    if (
        not 0 < len(public_key) <= _MAX_PUBLIC_KEY_BYTES
        or base64.b64encode(public_key).decode("ascii") != public_key_b64
        or not lines
        or lines[0] != _BEGIN_PUBLIC_KEY
        or lines[-1] != _END_PUBLIC_KEY
        or sum(line.startswith(b"-----") for line in lines) != 2
    ):
        raise ArchiveError("OCI transport requires one armored public key")

    target = Path(directory) / "recipient.asc"
    created = False
    try:
        with tempfile.TemporaryDirectory(prefix="oci-transport-gpg-") as home:
            candidate = Path(home) / "candidate.asc"
            candidate.write_bytes(public_key)
            checked = subprocess.run(
                [*_gpg(home), "--with-colons", "--show-keys", str(candidate)],
                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                timeout=15, check=True,
            )
            records = [line.split(b":") for line in checked.stdout.splitlines()]
            tags = [record[0] for record in records]
            if tags.count(b"pub") != 1 or b"sec" in tags or b"ssb" in tags:
                raise ArchiveError("OCI transport requires one public key and no secret key")
            primary = records[tags.index(b"pub") + 1]
            if len(primary) < 10 or primary[0] != b"fpr" or primary[9] != fingerprint.upper().encode():
                raise ArchiveError("OCI transport public key fingerprint does not match")
        fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        created = True
        with os.fdopen(fd, "wb") as stream:
            stream.write(public_key)
    except (OSError, subprocess.SubprocessError, IndexError):
        if created:
            target.unlink(missing_ok=True)
        raise ArchiveError("OCI transport public key could not be verified or staged") from None
    return target


def encrypt_archive(
    archive: str | Path,
    target: str | Path,
    recipient: str | Path,
    *,
    timeout: float = 300,
) -> Path:
    """Encrypt OCI bytes to the staged public key without storing plaintext externally."""
    if not 0 < timeout < math.inf:
        raise ArchiveError("OCI transport timeout must be positive and finite")
    target = Path(target)
    created = False
    try:
        with tempfile.TemporaryDirectory(prefix="oci-transport-gpg-") as home:
            with _open_regular(Path(archive)) as plaintext:
                if not 0 < os.fstat(plaintext.fileno()).st_size <= MAX_ARCHIVE_BYTES:
                    raise ArchiveError("OCI archive size is outside its limit")
                descriptor = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
                created = True
                with os.fdopen(descriptor, "wb") as ciphertext:
                    subprocess.run(
                        [
                            *_gpg(home), "--compress-algo", "none", "--cipher-algo", "AES256",
                            "--recipient-file", str(Path(recipient).resolve()),
                            "--output", "-", "--encrypt",
                        ],
                        stdin=plaintext, stdout=ciphertext, stderr=subprocess.DEVNULL,
                        timeout=timeout, check=True,
                    )
                    if not 0 < os.fstat(ciphertext.fileno()).st_size <= MAX_CIPHERTEXT_BYTES:
                        raise ArchiveError("OCI ciphertext size is outside its limit")
    except (ArchiveError, OSError, subprocess.SubprocessError):
        if created:
            target.unlink(missing_ok=True)
        raise ArchiveError("OCI archive encryption did not complete") from None
    return target
