"""Exercise the OCI guard's Docker settings with a fixed shell probe."""

import argparse
from contextlib import suppress
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools import hosted_oci390_guard as guard
from tools import hosted_oci390_readiness as readiness
from tools.oci390 import build


REPORT = "smoke.json"
SENTINEL = "TRACKTEMPLATE_OCI390_DOCKER_SMOKE_PASSED"
ENTRY = (
    'test "$(cat /control/witness)" = tracktemplate\n'
    'if touch /control/writable 2>/dev/null; then exit 1; fi\n'
    'test "$PWD" = /profile\n'
    'printf "%s\\n" tracktemplate > /profile/witness\n'
    f'printf "%s\\n" {SENTINEL} > /evidence/sentinel\n'
    'cat /evidence/sentinel\n'
)
SMOKE_ERRORS = (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError)


def _dispatch(environ):
    commit, run_id = environ["GITHUB_SHA"], environ["GITHUB_RUN_ID"]
    guard._require(
        environ.get("GITHUB_ACTIONS") == "true"
        and environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch"
        and environ.get("GITHUB_REPOSITORY") == "Richard-Gnitnub/tracktemplate"
        and environ.get("GITHUB_REF") == "refs/heads/main"
        and environ.get("GITHUB_RUN_ATTEMPT") == "1"
        and re.fullmatch(r"[0-9a-f]{40}", commit)
        and commit == environ.get("OCI390_SMOKE_SHA")
        and re.fullmatch(r"[1-9][0-9]{0,19}", run_id),
        "smoke-dispatch",
    )
    root = readiness.files._directory(Path(environ["RUNNER_TEMP"]))
    return root / f"oci390-smoke-{run_id}", {"commit": commit, "run_id": run_id}


def _base_image():
    try:
        entry = guard._text(
            guard.DOCKER, "image", "inspect", build.BASE_IMAGE,
            "--format", "{{.Id}} {{.Os}}/{{.Architecture}}",
        )
    except subprocess.CalledProcessError as error:
        if error.returncode == 1 and b"No such image:" in (error.stderr or b""):
            return None
        raise
    image, platform = entry.split()
    guard._require(
        build.IMAGE_ID.fullmatch(image) and platform == build.PLATFORM,
        "smoke-base-identity",
    )
    return image


def _probe(scratch, owner, result):
    mounts = {}
    for name in ("control", "profile", "evidence"):
        source = scratch / name
        source.mkdir(mode=0o700)
        mounts[f"/{name}"] = (source, name != "control")
    (scratch / "control/witness").write_text("tracktemplate\n", encoding="ascii")
    result["operation"] = "container-baseline"
    guard._require(guard._container(owner) is None, "smoke-existing-container")
    try:
        result["operation"] = "container-create"
        identifier = guard._create_container(
            owner, {"LANG": "C.UTF-8"}, mounts, workdir="/profile", entry=ENTRY,
        )
        guard._require(re.fullmatch(r"[0-9a-f]{64}", identifier), "smoke-container-id")
        owner["id"] = identifier
        result["operation"] = "container-start"
        guard._text(guard.DOCKER, "container", "start", identifier)
        result["operation"] = "container-configuration"
        guard._verify_container_configuration(guard._container(owner), mounts)
        result["operation"] = "container-exit"
        guard._require(
            guard._text(guard.DOCKER, "container", "wait", identifier) == "0",
            "smoke-container-exit",
        )
        result["operation"] = "sentinel"
        guard._require(
            guard._text(guard.DOCKER, "container", "logs", identifier) == SENTINEL
            and readiness._read_bounded(scratch / "evidence/sentinel", 128)
            == f"{SENTINEL}\n".encode("ascii")
            and readiness._read_bounded(scratch / "profile/witness", 64) == b"tracktemplate\n",
            "smoke-sentinel",
        )
        result["operation"] = "complete"
    finally:
        with suppress(*SMOKE_ERRORS):
            result["cleanup"]["container"] = guard._remove_owned_container(owner)


def _run(work, identity):
    work.mkdir(mode=0o700)
    result = {
        "schema_version": 1, "execution": identity, "base": build.BASE_IMAGE,
        "operation": "docker-preflight", "status": "FAIL",
        "cleanup": {"container": False, "base": False, "scratch": False},
    }
    own_base = False
    scratch = None
    try:
        guard._require(
            os.getuid() != 0 and guard._text(
                guard.DOCKER, "info", "--format", "{{.CgroupDriver}} {{.CgroupVersion}}",
            ) == "systemd 2",
            "smoke-docker-preflight",
        )
        result["operation"] = "base-image"
        image = _base_image()
        if image is None:
            own_base = True
            guard._text(
                guard.DOCKER, "image", "pull", "--platform", build.PLATFORM,
                build.BASE_IMAGE, timeout=50,
            )
            image = _base_image()
            guard._require(image is not None, "smoke-base-acquisition")
        with TemporaryDirectory(prefix="probe-", dir=work) as directory:
            scratch = Path(directory)
            owner = {"name": f"tracktemplate-oci390-smoke-{identity['run_id']}", "image": image}
            _probe(scratch, owner, result)
    except SMOKE_ERRORS:
        pass  # Publish the fixed operation, never the subprocess output or paths.
    finally:
        with suppress(*SMOKE_ERRORS):
            if own_base and _base_image() is not None:
                guard._text(guard.DOCKER, "image", "rm", build.BASE_IMAGE)
            result["cleanup"]["base"] = not own_base or _base_image() is None
        result["cleanup"]["scratch"] = scratch is None or not scratch.exists()
        if result["operation"] == "complete" and all(result["cleanup"].values()):
            result["status"] = "PASS"
        with (work / REPORT).open("x", encoding="ascii") as output:
            json.dump(result, output, sort_keys=True)
            output.write("\n")
    return result["status"] == "PASS"


def _verify(work, identity):
    evidence = readiness._read_bounded(work / REPORT, 2048)
    readback = readiness.files._directory(work / "readback")
    guard._require(
        {path.name for path in readback.iterdir()} == {REPORT},
        "smoke-readback-members",
    )
    guard._require(
        readiness._read_bounded(readback / REPORT, 2048) == evidence,
        "smoke-readback-bytes",
    )
    guard._require(
        json.loads(evidence) == {
            "schema_version": 1, "execution": identity, "base": build.BASE_IMAGE,
            "operation": "complete", "status": "PASS",
            "cleanup": {"container": True, "base": True, "scratch": True},
        },
        "smoke-result",
    )


def main():
    """Run or verify the separately dispatched smoke check."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("run", "verify"))
    args = parser.parse_args()
    os.umask(0o077)
    try:
        work, identity = _dispatch(os.environ)
        if args.command == "run":
            return 0 if _run(work, identity) else 1
        _verify(work, identity)
    except SMOKE_ERRORS:
        print("TRACKTEMPLATE_OCI390_SMOKE_CHECK_FAILED", file=sys.stderr)
        return 1
    print(SENTINEL)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
