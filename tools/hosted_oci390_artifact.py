"""Confirm and, for the OCI comparison, read back the exact uploaded artifact."""

from hashlib import sha256
from http.client import HTTPException
from io import BytesIO
import json
import os
from pathlib import Path
import re
import sys
from time import sleep
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import Request, build_opener
from zipfile import BadZipFile, ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools import hosted_l1_private_validation as github  # noqa: E402
from tools import hosted_xo001_svg_validation as xo001  # noqa: E402


VISIBILITY_DELAYS = (0, 2, 4, 8)
METADATA_LIMIT = 16 * 1024
TAR_LIMIT = xo001.REPORT_LIMIT + len(xo001.EXPORTS) * xo001.EXPORT_LIMIT + 10_240
ZIP_LIMIT = TAR_LIMIT + 64 * 1024


def _artifact_request(artifact_id, token, *, suffix=""):
    request = Request(
        f"{github.INPUT_REPOSITORY_API}/actions/artifacts/{artifact_id}{suffix}",
        headers={
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    request.add_unredirected_header("Authorization", f"Bearer {token}")
    return request


def wait_for_artifact(environ):
    """Accept exact run, ID and digest within the bounded visibility window."""
    artifact_id = environ.get("OCI390_ARTIFACT_ID", "")
    run_id = environ.get("GITHUB_RUN_ID", "")
    digest = environ.get("OCI390_ARTIFACT_DIGEST", "")
    token = environ.get("GH_TOKEN", "")
    if not (
        environ.get("GITHUB_REPOSITORY") == github.INPUT_REPOSITORY
        and re.fullmatch(r"[1-9][0-9]{0,19}", artifact_id)
        and re.fullmatch(r"[1-9][0-9]{0,19}", run_id)
        and re.fullmatch(r"[0-9a-f]{64}", digest)
        and re.fullmatch(r"[A-Za-z0-9._~+/-]+=*", token)
    ):
        raise ValueError("Invalid OCI artifact binding")

    request = _artifact_request(artifact_id, token)
    opener = build_opener(github.NoRedirect)
    for delay in VISIBILITY_DELAYS:
        if delay:
            sleep(delay)
        try:
            with opener.open(request, timeout=5) as response:
                if response.status != 200:
                    raise ValueError("Unexpected OCI artifact metadata status")
                data = response.read(METADATA_LIMIT + 1)
        except HTTPError as error:
            with error:
                if error.code == 404:
                    continue
                raise github._github_api_failure(error, "OCI artifact") from None
        except (OSError, HTTPException) as error:
            raise github._github_api_failure(error, "OCI artifact") from None

        if len(data) > METADATA_LIMIT:
            raise ValueError("Oversized OCI artifact metadata")
        try:
            metadata = json.loads(data)
        except (ValueError, RecursionError):
            raise ValueError("Invalid OCI artifact metadata") from None
        run = metadata.get("workflow_run") if type(metadata) is dict else None
        if not (
            type(run) is dict
            and type(metadata.get("id")) is int
            and metadata["id"] == int(artifact_id)
            and type(run.get("id")) is int
            and run["id"] == int(run_id)
            and metadata.get("expired") is False
            and metadata.get("digest") == f"sha256:{digest}"
        ):
            raise ValueError("OCI artifact identity differs")
        return metadata
    raise ValueError("OCI artifact did not become visible")


def _download_artifact_zip(artifact_id, token, size):
    request = _artifact_request(artifact_id, token, suffix="/zip")
    opener = build_opener(github.NoRedirect)
    for delay in VISIBILITY_DELAYS:
        if delay:
            sleep(delay)
        try:
            with opener.open(request, timeout=5):
                raise ValueError("Expected OCI artifact storage redirect")
        except HTTPError as error:
            with error:
                if error.code == 404:
                    continue
                if error.code != 302:
                    raise github._github_api_failure(error, "OCI artifact download") from None
                location = error.headers.get("Location") if error.headers else None
                break
        except (OSError, HTTPException) as error:
            raise github._github_api_failure(error, "OCI artifact download") from None
    else:
        raise ValueError("OCI artifact ZIP did not become available")

    try:
        if type(location) is not str or not re.fullmatch(r"[!-~]{1,8192}", location):
            raise ValueError
        parsed = urlsplit(location)
        if (
            parsed.scheme != "https"
            or not re.fullmatch(r"productionresultssa[0-9]+\.blob\.core\.windows\.net", parsed.netloc)
            or not parsed.path or not parsed.query or parsed.fragment
        ):
            raise ValueError
        # This request uses the signed storage URL without the repository token.
        storage = Request(location)
        with opener.open(storage, timeout=5) as response:
            if response.status != 200:
                raise ValueError
            return response.read(size + 1)
    except (OSError, HTTPException, ValueError):
        raise ValueError("OCI artifact storage request failed") from None


def read_back_comparison(environ):
    """Write only the bounded publication TAR for the existing final verifier."""
    metadata = wait_for_artifact(environ)
    size = metadata.get("size_in_bytes")
    if type(size) is not int or not 0 < size <= ZIP_LIMIT:
        raise ValueError("OCI artifact ZIP size differs")
    runner = Path(environ.get("RUNNER_TEMP", ""))
    work = runner / f"oci390-{environ['GITHUB_RUN_ID']}"
    if not work.is_absolute() or work.resolve() != work or not work.is_dir():
        raise ValueError("Invalid OCI artifact working directory")
    raw = _download_artifact_zip(environ["OCI390_ARTIFACT_ID"], environ["GH_TOKEN"], size)
    if len(raw) != size or sha256(raw).hexdigest() != environ["OCI390_ARTIFACT_DIGEST"]:
        raise ValueError("OCI artifact ZIP digest or size differs")
    try:
        with ZipFile(BytesIO(raw)) as archive:
            members = archive.infolist()
            if (len(members) != 1 or members[0].filename != xo001.ARCHIVE
                    or not 0 < members[0].file_size <= TAR_LIMIT):
                raise ValueError("OCI artifact ZIP members differ")
            with archive.open(members[0]) as member:
                content = member.read(TAR_LIMIT + 1)
            if len(content) != members[0].file_size:
                raise ValueError("OCI artifact TAR size differs")
    except (BadZipFile, EOFError, RuntimeError, NotImplementedError):
        raise ValueError("Invalid OCI artifact ZIP") from None
    readback = work / "readback"
    readback.mkdir(mode=0o700)
    with (readback / xo001.ARCHIVE).open("xb") as target:
        target.write(content)


def main(arguments=None):
    """Run one bounded operation without emitting response data or credentials."""
    arguments = sys.argv[1:] if arguments is None else arguments
    try:
        if arguments == ["readback-comparison"]:
            read_back_comparison(os.environ)
            print(f"TRACKTEMPLATE_OCI390_ARTIFACT_READBACK={os.environ['OCI390_ARTIFACT_ID']}")
        elif not arguments:
            wait_for_artifact(os.environ)
            print("TRACKTEMPLATE_OCI390_ARTIFACT_VISIBLE")
        else:
            raise ValueError("Invalid OCI artifact operation")
    except ValueError as error:
        raise SystemExit(str(error)) from None


if __name__ == "__main__":
    main()
