"""Read the exact reviewed compiler record from its Actions artifact."""

import hashlib
from http.client import HTTPException
import io
import re
import tarfile
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import Request, build_opener
import zipfile

from tools import hosted_l1_private_validation as coordinator


READINESS_ARTIFACT_ID = 15283268276
COMPILER_RECORD = {
    "bytes": 221459,
    "sha256": (
        "402997c0026a1b0cefaa6612eafcb531fc6fbdeceed2e02f47392369b6a49f66"
    ),
}
_READINESS_ZIP = {
    "bytes": 46958,
    "sha256": (
        "cf092c528040f8e5dcbea880da5a0ef30adff91428f1c3042fc66f162dcb6d13"
    ),
}
_READINESS_TAR = {
    "bytes": 327680,
    "sha256": (
        "fb3ba1356392c18f9c58b07792311290f83625e990d3cb9737a6686423303306"
    ),
}
_STORAGE_HOST = "productionresultssa0.blob.core.windows.net"
_COMPILER_MEMBER = "evidence/compiler-readiness.json"


def _identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def _compiler_bytes(raw):
    if _identity(raw) != _READINESS_ZIP:
        raise ValueError("Reviewed readiness artifact ZIP differs")
    with zipfile.ZipFile(io.BytesIO(raw)) as wrapped:
        entries = wrapped.infolist()
        if (
            len(entries) != 1
            or entries[0].filename != "evidence.tar"
            or entries[0].file_size != _READINESS_TAR["bytes"]
        ):
            raise ValueError("Reviewed readiness artifact members differ")
        with wrapped.open(entries[0]) as stream:
            archive_bytes = stream.read(_READINESS_TAR["bytes"] + 1)
    if _identity(archive_bytes) != _READINESS_TAR:
        raise ValueError("Reviewed readiness diagnostic archive differs")
    with tarfile.open(fileobj=io.BytesIO(archive_bytes), mode="r:") as archive:
        matches = [row for row in archive if row.name == _COMPILER_MEMBER]
        if (
            len(matches) != 1
            or matches[0].type not in (tarfile.REGTYPE, tarfile.AREGTYPE)
            or matches[0].size != COMPILER_RECORD["bytes"]
        ):
            raise ValueError("Reviewed compiler record member differs")
        with archive.extractfile(matches[0]) as stream:
            compiler_raw = stream.read(COMPILER_RECORD["bytes"] + 1)
    if _identity(compiler_raw) != COMPILER_RECORD:
        raise ValueError("Reviewed compiler record bytes differ")
    return compiler_raw


def _storage_request(location):
    # Reject ambiguous URLs before urllib can put them into an error message.
    if type(location) is not str or not re.fullmatch(r"[!-~]{1,8192}", location):
        raise ValueError("Unexpected compiler artifact storage redirect")
    parsed = urlsplit(location)
    if (
        parsed.scheme != "https"
        or parsed.netloc != _STORAGE_HOST
        or not parsed.path
        or not parsed.query
        or parsed.fragment
    ):
        raise ValueError("Unexpected compiler artifact storage redirect")
    # Do not forward the repository token to signed blob storage.
    return Request(location)


def fetch_compiler_record(token):
    """Return the pinned compiler bytes using one GET per approved endpoint."""
    if type(token) is not str or not re.fullmatch(r"[A-Za-z0-9._~+/-]+=*", token):
        raise ValueError("Invalid GitHub compiler artifact token")
    request = Request(
        f"{coordinator.INPUT_REPOSITORY_API}/actions/artifacts/"
        f"{READINESS_ARTIFACT_ID}/zip",
        headers={
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    request.add_unredirected_header("Authorization", f"Bearer {token}")
    opener = build_opener(coordinator.NoRedirect)
    try:
        with opener.open(request, timeout=30):
            raise ValueError("Expected compiler artifact storage redirect")
    except HTTPError as error:
        try:
            if error.code != 302:
                raise coordinator._github_api_failure(
                    error, "compiler artifact"
                ) from None
            location = error.headers.get("Location") if error.headers else None
        finally:
            error.close()
    except (OSError, HTTPException) as error:
        raise coordinator._github_api_failure(error, "compiler artifact") from None
    try:
        storage = _storage_request(location)
    except ValueError:
        raise ValueError("Unexpected compiler artifact storage redirect") from None
    try:
        with opener.open(storage, timeout=30) as response:
            if response.status != 200:
                raise ValueError("Compiler artifact storage response differs")
            raw = response.read(_READINESS_ZIP["bytes"] + 1)
    except (OSError, HTTPException):
        raise ValueError("Compiler artifact storage transport failed") from None
    return _compiler_bytes(raw)
