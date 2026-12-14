"""Produce one checked, recipient-encrypted OCI archive without starting FreeCAD."""

import json
import os
from pathlib import Path
import re
import sys
from time import monotonic

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools import hosted_c12_bc_validation as files  # noqa: E402
from tools import hosted_transition_performance as shared  # noqa: E402
from tools.oci390 import build, oci_archive  # noqa: E402


REF = "refs/heads/agent/oci266-image-export"
WORKFLOW = ".github/workflows/oci390-docker-smoke.yml"
JOB = "image-export"
RECIPE_SHA256 = "c54556b4813d765be8160c70f1e5f9d294b18b9976ba8779dba94fef115bdd78"
ARCHIVE = "image.oci.tar"
CIPHERTEXT = "image.oci.tar.gpg"
REPORT = "result.json"
EXPORT_SENTINEL = "TRACKTEMPLATE_OCI266_EXPORT_PASSED"
ENCRYPTION_SECONDS = 240
require = files.require


def _dispatch(environ):
    expected = dict(
        shared.HOST_IDENTITY, GITHUB_REF=REF, GITHUB_JOB=JOB,
        GITHUB_WORKFLOW_REF=f"{shared.REPOSITORY}/{WORKFLOW}@{REF}",
    )
    require(
        os.getuid() != 0 and os.uname().machine == "x86_64"
        and all(environ.get(key) == value for key, value in expected.items())
        and not any(environ.get(key, "").lower() in ("1", "true") for key in (
            "RUNNER_DEBUG", "ACTIONS_STEP_DEBUG", "ACTIONS_RUNNER_DEBUG",
        )), "Expected reviewed first-attempt image export",
    )
    release = Path("/etc/os-release").read_text(encoding="utf-8")
    require(re.search(r"^ID=ubuntu$", release, re.MULTILINE)
            and re.search(r'^VERSION_ID="24\.04"$', release, re.MULTILINE),
            "Expected Ubuntu 24.04")
    event = files._read(Path(environ["GITHUB_EVENT_PATH"]))
    inputs = event["inputs"]
    source = environ["GITHUB_SHA"]
    fingerprint = inputs.get("recipient_fingerprint")
    public_key = inputs.get("recipient_key")
    require(
        shared._sha(source, 40) and inputs.get("commit") == source
        and inputs.get("operation") == "build-export"
        and event["repository"]["full_name"] == shared.REPOSITORY
        and event["repository"]["private"] is False,
        "Image export scope differs",
    )
    require(
        ROOT == files._directory(Path(environ["GITHUB_WORKSPACE"]))
        and files._git(ROOT, "rev-parse", "HEAD") == source
        and not files._git(ROOT, "status", "--porcelain=v1", "--untracked-files=all"),
        "Expected exact clean checkout",
    )
    run_id = environ["GITHUB_RUN_ID"]
    require(shared._id(run_id), "Invalid run identity")
    prefix = files._directory(Path(environ["RUNNER_TEMP"]))
    work = prefix / f"oci390-{run_id}"
    return work, run_id, source, fingerprint, public_key


def _write_receipt(path, receipt):
    with path.open("x", encoding="utf-8") as output:
        json.dump(receipt, output, allow_nan=False, sort_keys=True)
        output.write("\n")


def run(environ):
    work, run_id, source, fingerprint, public_key = _dispatch(environ)
    work.mkdir(mode=0o700)
    private = work / "private"
    outbox = work / "outbox"
    private.mkdir(mode=0o700)
    outbox.mkdir(mode=0o700)
    archive = private / ARCHIVE
    ciphertext = private / CIPHERTEXT
    recipient_path = None
    receipt = {"schema_version": 1, "status": "FAIL", "stage": "recipient",
               "run_id": run_id, "dispatch_sha": source, "attempt": 1, "cleanup": False}
    try:
        recipient_path = oci_archive.prepare_recipient(public_key, fingerprint, private)
        receipt["recipient_fingerprint"] = fingerprint
        receipt["stage"] = "build"
        build_started = monotonic()
        receipt["build"] = build.export_oci(
            work, run_id, archive, recipe_sha256=RECIPE_SHA256, started=build_started,
        )
        receipt["stage"] = "archive-verification"
        receipt["image"] = oci_archive.verify_archive(archive)
        receipt["stage"] = "encryption"
        oci_archive.encrypt_archive(
            archive, ciphertext, recipient_path, timeout=ENCRYPTION_SECONDS,
        )
        receipt["ciphertext"] = oci_archive.file_identity(
            ciphertext, max_bytes=oci_archive.MAX_CIPHERTEXT_BYTES,
        )
    except build.BuildError as error:
        receipt["build_error"] = (
            error.stage if error.stage in build.EXPORT_ERROR_STAGES else "build-report"
        )
        try:
            cleanup = build.cleanup(
                work, run_id, deadline=build_started + build.PREPARATION_SECONDS,
            )
            receipt["build_cleanup"] = bool(cleanup["clean"])
        except (build.BuildError, OSError):
            receipt["build_cleanup"] = False
    except (OSError, TypeError, ValueError):
        pass
    finally:
        try:
            archive.unlink(missing_ok=True)
            if recipient_path is not None:
                recipient_path.unlink()
            if "ciphertext" in receipt:
                ciphertext.replace(outbox / CIPHERTEXT)
            else:
                ciphertext.unlink(missing_ok=True)
            private.rmdir()
            if receipt.get("build_cleanup", True):
                (work / "build-owner.json").unlink(missing_ok=True)
                if set(work.iterdir()) != {outbox}:
                    raise OSError("Unexpected export scratch remains")
        except OSError:
            (outbox / CIPHERTEXT).unlink(missing_ok=True)
            receipt["stage"] = "scratch-cleanup"
        else:
            receipt["cleanup"] = receipt.get("build_cleanup", True)
            if "ciphertext" in receipt and receipt["cleanup"]:
                receipt.update(status="PASS", stage="complete")
        _write_receipt(outbox / REPORT, receipt)
    return receipt["status"] == "PASS"


def main():
    """Give Actions only a fixed success or failure marker."""
    try:
        passed = run(os.environ)
    except (OSError, KeyError, TypeError, ValueError):
        passed = False
    if not passed:
        print("TRACKTEMPLATE_OCI266_EXPORT_FAILED")
        return 1
    print(EXPORT_SENTINEL)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
