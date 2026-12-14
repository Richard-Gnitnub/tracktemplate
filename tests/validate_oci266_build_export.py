"""Verify the build-only OCI export without running Docker or FreeCAD."""

import hashlib
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import time
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.oci390 import build


class OciBuildExport(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory(prefix="tt-oci266-build-")
        self.addCleanup(temporary.cleanup)
        self.work = Path(temporary.name).resolve() / "oci390-12"
        self.work.mkdir(mode=0o700)
        (self.work / "private").mkdir(mode=0o700)
        self.archive = self.work / "private" / "image.oci.tar"
        self.recipe = build.RECIPE.read_bytes()
        self.recipe_sha256 = hashlib.sha256(self.recipe).hexdigest()
        self.builder, self.node, self.volume, self.tag = build._names("12")
        self.baseline = "sha256:" + "1" * 64
        self.runtime = "sha256:" + "2" * 64
        self.images = {self.baseline}
        self.registered = False
        self.running = False
        self.has_runtime = False
        self.cgroups = "systemd 2"
        self.failure = None
        self.precreate_archive = False
        self.build_count = 0
        self.calls = []

        docker = patch.object(build, "_docker", side_effect=self._docker)
        acquire = patch.object(build, "_acquire_appimage")
        monotonic = patch.object(build.time, "monotonic", return_value=100)
        for mock in (docker, acquire):
            mock.start()
            self.addCleanup(mock.stop)
        self.clock = monotonic.start()
        self.addCleanup(monotonic.stop)

    def _docker(self, work, deadline, stage, *args, **kwargs):
        self.assertEqual(work, self.work)
        self.calls.append(args)
        expected_deadline = 645 if "cleanup" not in stage else 670
        self.assertEqual(deadline, expected_deadline)
        if args[0] == "info":
            return self.cgroups + "\n"
        if args[:3] == ("image", "ls", "-a"):
            return "\n".join(sorted(self.images))
        if args[:2] == ("image", "ls"):
            self.assertEqual(args[-1], self.tag)
            return self.runtime if self.has_runtime else ""
        if args[:2] == ("image", "inspect"):
            return json.dumps({
                "Id": self.runtime, "Os": "linux", "Architecture": "amd64",
                "Config": {"Labels": {build.RUN_LABEL: "12"}},
                "RepoTags": [self.tag],
            })
        if args[:2] == ("container", "ls"):
            return self.node if self.running else ""
        if args[:2] == ("volume", "ls"):
            return self.volume if self.running else ""
        if args[:2] == ("buildx", "create"):
            self.assertIn(f"image={build.BUILDKIT_IMAGE}", args)
            self.registered = True
            (work / "buildx-config").mkdir()
            if self.precreate_archive:
                self.archive.write_bytes(b"preserve")
            return ""
        if args[:2] == ("buildx", "build"):
            self.build_count += 1
            self.running = True
            self.images.add(build.BUILDKIT_ID)
            context = work / "build-context"
            self.assertEqual(args[-1], str(context))
            self.assertEqual((context / "Dockerfile").read_bytes(), self.recipe)
            self.assertEqual(args[args.index("--platform") + 1], "linux/amd64")
            if "--load" in args:
                self.assertNotIn("--output", args)
                self.assertEqual(args[args.index("--tag") + 1], self.tag)
                self.has_runtime = True
                self.images.add(self.runtime)
            else:
                self.assertNotIn("--tag", args)
                self.assertNotIn("--label", args)
                self.assertIn("--provenance=false", args)
                self.assertIn("--sbom=false", args)
                self.assertEqual(
                    args[args.index("--output") + 1], "type=oci,dest=-",
                )
                os.write(kwargs["output_file"].fileno(), b"OCI\x00\xff")
            if self.failure == "image-build":
                raise build.BuildError(self.failure)
            return ""
        if args[:2] == ("container", "inspect"):
            self.assertEqual(args[-1], self.node)
            return build.BUILDKIT_ID
        if args[:2] == ("buildx", "ls"):
            return self.builder if self.registered else ""
        if args[:2] == ("buildx", "rm"):
            self.assertEqual(args[-1], self.builder)
            self.registered = False
            self.running = False
            return ""
        if args[:2] == ("image", "rm"):
            self.assertEqual(args[-1], build.BUILDKIT_ID)
            self.images.remove(build.BUILDKIT_ID)
            if self.failure == "image-cleanup":
                self.images.add("sha256:" + "3" * 64)
            return ""
        self.fail(f"Unexpected command {args!r}")

    def _export(self, archive=None, recipe_sha256=None):
        return build.export_oci(
            self.work, "12", archive if archive is not None else self.archive,
            recipe_sha256=recipe_sha256 or self.recipe_sha256, started=100,
        )

    def test_failure_cleanup_does_not_restart_expired_preparation_budget(self):
        (self.work / "build-owner.json").write_text(json.dumps({
            "run_id": "12", "previous_images": [self.baseline],
        }))
        self.clock.return_value = 670
        with patch.object(build, "_remove_builder") as remove:
            with self.assertRaisesRegex(build.BuildError, "builder-cleanup"):
                build.cleanup(self.work, "12", deadline=670)
            remove.assert_not_called()

    def _assert_build_resources_retired(self):
        self.assertFalse(self.registered)
        self.assertFalse(self.running)
        self.assertFalse((self.work / "build-context").exists())
        self.assertFalse((self.work / "buildx-config").exists())
        self.assertEqual(
            json.loads((self.work / "build-owner.json").read_text()),
            {"run_id": "12", "previous_images": [self.baseline]},
        )

    def test_export_stages_exact_pins_and_restores_baseline(self):
        report = self._export()
        self.assertEqual(self.build_count, 1)
        self.assertEqual({
            "platform": "linux/amd64",
            "base_image": build.BASE_IMAGE,
            "buildkit_image": build.BUILDKIT_IMAGE,
            "appimage_asset_id": build.APPIMAGE_ASSET_ID,
            "appimage_bytes": build.APPIMAGE_BYTES,
            "appimage_sha256": build.APPIMAGE_SHA256,
            "source_sha": build.FREECAD_SOURCE,
            "snapshot": build.SNAPSHOT,
            "recipe_sha256": self.recipe_sha256,
            "elapsed_seconds": 0,
        }, report)
        self.assertEqual(self.archive.read_bytes(), b"OCI\x00\xff")
        self.assertEqual(self.archive.stat().st_mode & 0o777, 0o600)
        self._assert_build_resources_retired()
        self.assertEqual(self.images, {self.baseline})

    def test_recipe_path_and_existing_output_reject_before_docker(self):
        with self.assertRaisesRegex(build.BuildError, "^build-recipe-identity$"):
            self._export(recipe_sha256="0" * 64)
        with self.assertRaisesRegex(build.BuildError, "^oci-export-path$"):
            self._export(archive=self.work / "image.oci.tar")
        self.archive.write_bytes(b"preserve")
        with self.assertRaisesRegex(build.BuildError, "^oci-export-path$"):
            self._export()
        self.assertEqual(self.archive.read_bytes(), b"preserve")
        self.assertEqual(self.calls, [])

    def test_output_created_during_preparation_is_not_overwritten(self):
        self.precreate_archive = True
        with self.assertRaisesRegex(build.BuildError, "^oci-export-path$"):
            self._export()
        self.assertEqual(self.archive.read_bytes(), b"preserve")
        self.assertEqual(self.build_count, 0)
        self._assert_build_resources_retired()

    def test_docker_preflight_rejects_before_builder_creation(self):
        self.cgroups = "cgroupfs 1"
        with self.assertRaisesRegex(build.BuildError, "^docker-preflight$"):
            self._export()
        self.assertEqual(self.calls, [
            ("info", "--format", "{{.CgroupDriver}} {{.CgroupVersion}}"),
        ])

    def test_builder_failure_keeps_original_stage_and_retires_resources(self):
        self.failure = "image-build"
        with self.assertRaisesRegex(build.BuildError, "^image-build$"):
            self._export()
        self.assertEqual(self.build_count, 1)
        self._assert_build_resources_retired()
        self.assertEqual(self.images, {self.baseline})

    def test_context_failure_has_fixed_stage_and_retires_resources(self):
        with patch.object(Path, "write_bytes", side_effect=OSError("raw path")):
            with self.assertRaisesRegex(build.BuildError,
                                        "^build-export-context$"):
                self._export()
        self.assertEqual(self.build_count, 0)
        self._assert_build_resources_retired()

    def test_changed_docker_image_baseline_fails_export(self):
        self.failure = "image-cleanup"
        with self.assertRaisesRegex(build.BuildError, "^image-cleanup$"):
            self._export()
        self._assert_build_resources_retired()

    def test_report_cannot_round_overrun_down_to_deadline(self):
        self.clock.return_value = 670.0001
        with self.assertRaisesRegex(build.BuildError, "^build-report$"):
            self._export()
        self._assert_build_resources_retired()

    def test_job_local_prepare_has_same_runtime_report(self):
        report = build.prepare(self.work, "12")
        self.assertEqual(report, {
            **build._pins(self.tag), "image_id": self.runtime,
            "elapsed_seconds": 0,
        })
        self.assertFalse(self.archive.exists())
        self._assert_build_resources_retired()
        self.assertEqual(self.images, {self.baseline, self.runtime})


class OciArchiveOutput(unittest.TestCase):
    def test_command_streams_binary_only_to_owned_descriptor(self):
        with TemporaryDirectory(prefix="tt-oci266-output-") as directory:
            archive = Path(directory) / "output.tar"
            arguments = [sys.executable, "-B", "-c",
                         "import os; os.write(1, bytes((0, 255)))"]
            with archive.open("xb") as destination:
                result = build._command(
                    time.monotonic() + 5, "image-build", arguments,
                    output_file=destination,
                )
            self.assertEqual(result, "")
            self.assertEqual(archive.read_bytes(), b"\x00\xff")


if __name__ == "__main__":
    unittest.main()
