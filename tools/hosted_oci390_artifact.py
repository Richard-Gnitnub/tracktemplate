"""Confirm GitHub can read the exact artifact uploaded by this OCI job."""

from http.client import HTTPException
import json
import os
from pathlib import Path
import re
import sys
from time import sleep
from urllib.error import HTTPError
from urllib.request import Request, build_opener

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools import hosted_l1_private_validation as github  # noqa: E402


VISIBILITY_DELAYS = (0, 2, 4, 8)
METADATA_LIMIT = 16 * 1024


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

    request = Request(
        f"{github.INPUT_REPOSITORY_API}/actions/artifacts/{artifact_id}",
        headers={
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    request.add_unredirected_header("Authorization", f"Bearer {token}")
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
        return
    raise ValueError("OCI artifact did not become visible")


def main():
    """Check visibility without emitting raw response data or credentials."""
    try:
        wait_for_artifact(os.environ)
    except ValueError as error:
        raise SystemExit(str(error)) from None
    print("TRACKTEMPLATE_OCI390_ARTIFACT_VISIBLE")


if __name__ == "__main__":
    main()
