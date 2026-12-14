"""Build and retire the one job-local Linux amd64 readiness image."""

import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import time


BASE_IMAGE = "docker.io/library/ubuntu@sha256:b7521181b30c566b297c6b60a0a59124213353c05552c67c76285ffef2866486"
BUILDKIT_IMAGE = "docker.io/moby/buildkit@sha256:8733a13224e377fe2559853a728b8fe73f07aa810a159bfd8120b0e83750c483"
BUILDKIT_ID = "sha256:8f17a666aa5457a275573a11207bd7501790b4d73360029c16a7ea499976236e"
APPIMAGE_URL = (
    "https://github.com/FreeCAD/FreeCAD/releases/download/1.1.4/"
    "FreeCAD_1.1.4-Linux-x86_64-py311.AppImage"
)
APPIMAGE_ASSET_ID = 595913165
APPIMAGE_BYTES = 820_812_280
APPIMAGE_SHA256 = "f6dc6ba676e5ac96a565ebc8d657232f94c6158e85b4352141bd1a46f6b43434"
FREECAD_SOURCE = "4fd3bf320d9566a27e60069fc8387448aaa3a094"
SNAPSHOT = "20261214T090000Z"
PLATFORM = "linux/amd64"
PREPARATION_SECONDS = 570
CLEANUP_SECONDS = 25
RECIPE = Path(__file__).with_name("Dockerfile")
RUN_LABEL = "org.tracktemplate.oci390.run"
IMAGE_ID = re.compile(r"sha256:[0-9a-f]{64}")

ERROR_STAGES = {
    "build-run-identity", "docker-baseline", "build-owner-record", "appimage-acquisition",
    "appimage-identity", "builder-create", "image-build", "image-identity", "builder-identity",
    "builder-cleanup", "image-cleanup", "build-scratch-cleanup", "build-cleanup-identity",
    "build-report",
}


class BuildError(ValueError):
    """A fixed, safe build-stage diagnostic."""

    def __init__(self, stage):
        super().__init__(stage)
        self.stage = stage


def _names(run_id):
    if not isinstance(run_id, str) or not re.fullmatch(r"[1-9][0-9]{0,18}", run_id):
        raise BuildError("build-run-identity")
    builder = f"tracktemplate-oci390-{run_id}"
    node = f"buildx_buildkit_{builder}0"
    return builder, node, f"{node}_state", f"tracktemplate-oci390:run-{run_id}"


def _docker(work, deadline, stage, *arguments, output=True):
    environment = dict(os.environ, BUILDX_CONFIG=str(work / "buildx-config"))
    return _command(deadline, stage, ["docker", *arguments], output=output, env=environment)


def _command(deadline, stage, arguments, *, output=False, env=None):
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise BuildError(stage)
    try:
        with subprocess.Popen(
            arguments, env=env, start_new_session=True, text=True,
            stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            stdout=subprocess.PIPE if output else subprocess.DEVNULL,
        ) as process:
            try:
                stdout, _ = process.communicate(timeout=remaining)
            except subprocess.TimeoutExpired:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.communicate()
                raise BuildError(stage) from None
            if process.returncode != 0:
                raise BuildError(stage)
    except (OSError, UnicodeError) as exc:
        raise BuildError(stage) from exc
    return stdout or ""


def _resources(work, deadline, stage, node, volume):
    containers = _docker(work, deadline, stage, "container", "ls", "-a",
                         "--no-trunc", "--format", "{{.Names}}")
    volumes = _docker(work, deadline, stage, "volume", "ls", "--quiet")
    return node in containers.splitlines(), volume in volumes.splitlines()


def _images(work, deadline, stage):
    output = _docker(work, deadline, stage, "image", "ls", "-a", "--no-trunc",
                     "--quiet")
    image_ids = set(output.splitlines())
    if not all(IMAGE_ID.fullmatch(image) for image in image_ids):
        raise BuildError(stage)
    return image_ids


def _tag_id(work, deadline, stage, tag):
    output = _docker(work, deadline, stage, "image", "ls", "--no-trunc",
                     "--quiet", tag)
    values = output.splitlines()
    if not values:
        return None
    if len(values) != 1 or not IMAGE_ID.fullmatch(values[0]):
        raise BuildError(stage)
    return values[0]


def _verified_image(work, deadline, stage, tag, run_id, before):
    image_id = _tag_id(work, deadline, stage, tag)
    if image_id is None:
        return None
    detail = _docker(work, deadline, stage, "image", "inspect", "--format",
                     "{{json .}}", tag)
    try:
        inspected = json.loads(detail)
        if (inspected["Id"] != image_id or image_id in before
                or [inspected["Os"], inspected["Architecture"]] != PLATFORM.split("/")
                or inspected["Config"]["Labels"][RUN_LABEL] != run_id
                or inspected["RepoTags"] != [tag]):
            raise BuildError(stage)
    except (ValueError, KeyError, TypeError) as exc:
        raise BuildError(stage) from exc
    return image_id


def _builder_registered(work, deadline, builder):
    output = _docker(work, deadline, "builder-cleanup", "buildx", "ls",
                     "--timeout", "4s", "--format", "{{.Name}}")
    return builder in {name.removesuffix("*") for name in output.splitlines()}


def _discard_directory(path):
    if path.is_symlink() or (path.exists() and not path.is_dir()):
        raise BuildError("build-scratch-cleanup")
    try:
        if path.exists():
            shutil.rmtree(path)
    except OSError as exc:
        raise BuildError("build-scratch-cleanup") from exc
    return not path.exists()


def _remove_builder(work, deadline, builder, node, volume, before):
    stage = "builder-cleanup"
    running, _ = _resources(work, deadline, stage, node, volume)
    if running:
        reported = _docker(work, deadline, stage, "container", "inspect",
                           "--format", "{{.Image}}", node).strip()
        if reported != BUILDKIT_ID:
            raise BuildError(stage)
    if _builder_registered(work, deadline, builder):
        _docker(work, deadline, stage, "buildx", "rm", "--timeout", "6s", builder, output=False)
    container, cache = _resources(work, deadline, stage, node, volume)
    if container or cache or _builder_registered(work, deadline, builder):
        raise BuildError(stage)
    if BUILDKIT_ID not in before and BUILDKIT_ID in _images(work, deadline, stage):
        _docker(work, deadline, stage, "image", "rm", BUILDKIT_ID, output=False)
    if BUILDKIT_ID not in before and BUILDKIT_ID in _images(work, deadline, stage):
        raise BuildError(stage)
    return True


def _work_path(work):
    work = Path(work)
    if work.resolve() != work or not work.is_dir() or work.stat().st_uid != os.getuid():
        raise BuildError("build-cleanup-identity")
    return work


def cleanup(work, run_id):
    """Remove only resources created after validating the empty run scope."""
    work = _work_path(work)
    builder, node, volume, tag = _names(run_id)
    owner = work / "build-owner.json"
    empty = {key: True for key in ("clean", "builder", "cache", "image", "scratch")}
    if owner.is_symlink():
        raise BuildError("build-cleanup-identity")
    if not owner.is_file():
        return empty
    try:
        intent = json.loads(owner.read_text(encoding="utf-8"))
        before = set(intent["previous_images"])
        if intent.get("run_id") != run_id or not all(IMAGE_ID.fullmatch(item) for item in before):
            raise BuildError("build-cleanup-identity")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise BuildError("build-cleanup-identity") from exc
    deadline = time.monotonic() + CLEANUP_SECONDS
    try:
        _remove_builder(work, deadline, builder, node, volume, before)
    finally:
        try:
            image_id = _verified_image(work, deadline, "image-cleanup", tag, run_id, before)
            if image_id is not None:
                _docker(work, deadline, "image-cleanup", "image", "rm", tag, output=False)
            if _images(work, deadline, "image-cleanup") != before:
                raise BuildError("image-cleanup")
        finally:
            _discard_directory(work / "build-context")
    _discard_directory(work / "buildx-config")
    return empty


def _acquire_appimage(work, deadline):
    path = work / "build-context" / "FreeCAD.AppImage"
    _command(deadline, "appimage-acquisition", [
        "curl", "--fail", "--silent", "--location", "--max-redirs", "5",
        "--proto", "=https", "--proto-redir", "=https", "--retry", "0",
        "--connect-timeout", "15", "--max-filesize", str(APPIMAGE_BYTES),
        "--output", str(path), APPIMAGE_URL,
    ])
    try:
        if path.stat().st_size != APPIMAGE_BYTES:
            raise BuildError("appimage-identity")
        checksum = _command(deadline, "appimage-identity", ["sha256sum", str(path)], output=True)
        if checksum != f"{APPIMAGE_SHA256}  {path}\n":
            raise BuildError("appimage-identity")
        path.chmod(0o555)
    except OSError as exc:
        raise BuildError("appimage-identity") from exc


def _pins(tag):
    return {
        "image_tag": tag, "platform": PLATFORM, "base_image": BASE_IMAGE,
        "buildkit_image": BUILDKIT_IMAGE, "appimage_asset_id": APPIMAGE_ASSET_ID,
        "appimage_bytes": APPIMAGE_BYTES, "appimage_sha256": APPIMAGE_SHA256,
        "source_sha": FREECAD_SOURCE, "snapshot": SNAPSHOT,
        "recipe_sha256": hashlib.sha256(RECIPE.read_bytes()).hexdigest(),
    }


def validate_report(report, run_id):
    """Require the exact pins and the observed immutable image config ID."""
    _, _, _, tag = _names(run_id)
    pins = _pins(tag)
    if (not isinstance(report, dict) or set(report) != set(pins) | {"image_id", "elapsed_seconds"}
            or any(report[key] != value for key, value in pins.items())
            or not isinstance(report["image_id"], str) or not IMAGE_ID.fullmatch(report["image_id"])
            or type(report["elapsed_seconds"]) not in (int, float)
            or not 0 <= report["elapsed_seconds"] <= PREPARATION_SECONDS):
        raise BuildError("build-report")


def prepare(work, run_id):
    """Build to a verified image ID within the existing preparation bound."""
    work = _work_path(work)
    builder, node, volume, tag = _names(run_id)
    started = time.monotonic()
    deadline = started + PREPARATION_SECONDS
    build_deadline = deadline - CLEANUP_SECONDS
    before = _images(work, build_deadline, "docker-baseline")
    if (any(_resources(work, build_deadline, "docker-baseline", node, volume))
            or _tag_id(work, build_deadline, "docker-baseline", tag) is not None
            or (work / "build-context").exists() or (work / "buildx-config").exists()):
        raise BuildError("docker-baseline")
    owner = work / "build-owner.json"
    try:
        with owner.open("x", encoding="utf-8") as stream:
            json.dump({"run_id": run_id, "previous_images": sorted(before)}, stream)
    except OSError as exc:
        raise BuildError("build-owner-record") from exc
    context = work / "build-context"
    failure = None
    try:
        context.mkdir(mode=0o700)
        shutil.copyfile(RECIPE, context / "Dockerfile")
        _acquire_appimage(work, build_deadline)
        _docker(
            work, build_deadline, "builder-create", "buildx", "create",
            "--name", builder, "--node", f"{builder}0", "--driver", "docker-container",
            "--driver-opt", f"image={BUILDKIT_IMAGE}", "--driver-opt", "restart-policy=no",
            output=False,
        )
        _docker(
            work, build_deadline, "image-build", "buildx", "build", "--builder", builder,
            "--platform", PLATFORM, "--pull", "--no-cache", "--load", "--provenance=false",
            "--secret", "id=ubuntu_ca,src=/etc/ssl/certs/ca-certificates.crt",
            "--tag", tag, "--label", f"{RUN_LABEL}={run_id}", str(context), output=False,
        )
        image_id = _verified_image(work, build_deadline, "image-identity", tag, run_id, before)
        if image_id is None:
            raise BuildError("image-identity")
        if BUILDKIT_ID not in _images(work, build_deadline, "builder-identity"):
            raise BuildError("builder-identity")
    except (BuildError, OSError) as exc:
        failure = exc
    try:
        try:
            _remove_builder(work, deadline, builder, node, volume, before)
            _discard_directory(work / "buildx-config")
        finally:
            _discard_directory(context)
    except BuildError:
        if failure is None:
            raise
    if failure is not None:
        raise failure
    report = {
        **_pins(tag), "image_id": image_id, "elapsed_seconds": round(time.monotonic() - started, 3),
    }
    validate_report(report, run_id)
    return report
