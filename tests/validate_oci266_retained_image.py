"""Check retained OCI identity, import and rollback without starting Docker or FreeCAD."""

import gzip
import io
import json
from pathlib import Path
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tests.validate_oci266_archive import _add, _digest, _json  # noqa: E402
from tools.oci390 import build, oci_archive, retained_image as retained  # noqa: E402


_RUN_ID = "123"
_OTHER_ID = "sha256:" + "0" * 64
_TAG = build._names(_RUN_ID)[3]
_LAYER = "application/vnd.oci.image.layer.v1.tar+gzip"
_CONFIG = "application/vnd.oci.image.config.v1+json"
_MANIFEST = "application/vnd.oci.image.manifest.v1+json"


def _synthetic_oci(path):
    """Use matching config and ordered DiffIDs for three small gzip layers."""
    payloads = {}
    with tarfile.open(path, "x") as archive:
        def blob(media_type, content):
            digest = _digest(content)
            name = "blobs/sha256/" + digest.split(":", 1)[1]
            _add(archive, name, content)
            payloads[name] = content
            return {"digest": digest, "mediaType": media_type, "size": len(content)}

        layers, diff_ids = [], []
        for number in range(3):
            tar_bytes = io.BytesIO()
            with tarfile.open(fileobj=tar_bytes, mode="w") as layer:
                _add(layer, f"content{number}", bytes([number]))
            layer = tar_bytes.getvalue()
            diff_ids.append(_digest(layer))
            layers.append(blob(_LAYER, gzip.compress(layer, mtime=0)))
        config = blob(_CONFIG, _json({
            "os": "linux", "architecture": "amd64",
            "rootfs": {"type": "layers", "diff_ids": diff_ids},
        }))
        manifest = blob(_MANIFEST, _json({
            "schemaVersion": 2, "mediaType": _MANIFEST, "config": config, "layers": layers,
        }))
        _add(archive, "oci-layout", _json({"imageLayoutVersion": "1.0.0"}))
        _add(archive, "index.json", _json({"schemaVersion": 2, "manifests": [manifest]}))
    path.chmod(0o600)
    return payloads


class RetainedImage(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.work = root / f"oci390-{_RUN_ID}"
        self.work.mkdir(mode=0o700)
        self.private = self.work / "private"
        self.private.mkdir(mode=0o700)
        self.archive = self.private / "image.oci.tar"
        self.payloads = _synthetic_oci(self.archive)
        self.identity = oci_archive.verify_archive(self.archive)
        self.config = self.identity["config_digest"]
        self.enterContext(patch.object(retained, "ARCHIVE_IDENTITY", self.identity))
        self.base = {_OTHER_ID}
        self.images = dict.fromkeys(self.base, [])
        self.calls = []
        self.tag_owner = None
        self.load_fails = False
        self.show_architecture = "amd64"
        self.enterContext(patch.object(build, "_docker", side_effect=self._docker))

    def _assert_wrapper(self, path):
        path = Path(path)
        self.assertEqual(path.parent.parent, self.private)
        with tarfile.open(path, mode="r:") as wrapped:
            with wrapped.extractfile("manifest.json") as stream:
                descriptor, = json.load(stream)
            config_name = "blobs/sha256/" + self.config.split(":", 1)[1]
            self.assertEqual(descriptor["Config"], config_name)
            self.assertEqual(descriptor["RepoTags"], [_TAG])
            with tarfile.open(self.archive, mode="r:") as original:
                manifest_name = "blobs/sha256/" + self.identity["manifest_digest"].split(":", 1)[1]
                with original.extractfile(manifest_name) as stream:
                    original_manifest = json.load(stream)
            layers = ["blobs/sha256/" + layer["digest"].split(":", 1)[1]
                      for layer in original_manifest["layers"]]
            self.assertEqual(descriptor["Layers"], layers)
            self.assertEqual(wrapped.getnames(), ["manifest.json", config_name, *layers])
            for name in [config_name, *layers]:
                with wrapped.extractfile(name) as stream:
                    self.assertEqual(stream.read(), self.payloads[name])

    def _docker(self, work, deadline, stage, *arguments, **_kwargs):
        self.assertEqual(work, self.work)
        self.calls.append((deadline, stage, arguments))
        verb, tail = arguments[1], arguments[2:]
        if verb == "ls":
            if tail[-1] == _TAG:
                return self.tag_owner or ""
            return "\n".join(self.images)
        if verb == "load":
            self.assertTrue((self.private / retained._OWNER).is_file())
            self._assert_wrapper(tail[-1])
            if self.load_fails:
                self.images[self.config] = []
                raise build.BuildError(stage)
            self.tag_owner = self.config
            self.images[self.config] = [_TAG]
            return ""
        if verb == "inspect":
            identity = self.tag_owner if tail[-1] == _TAG else tail[-1]
            return json.dumps({
                "Id": identity, "Os": "linux", "Architecture": self.show_architecture,
                "RepoTags": self.images[identity], "RepoDigests": [],
            })
        if verb == "rm":
            if tail[-1] == _TAG:
                del self.images[self.tag_owner]
                self.tag_owner = None
            else:
                del self.images[tail[-1]]
            return ""
        self.fail(f"Unexpected Docker call: {arguments}")

    def _prepare(self):
        return retained.prepare(self.work, _RUN_ID, self.archive, started=retained.time.monotonic())

    def test_loads_exact_image_and_restores_baseline(self):
        report = self._prepare()
        retained.validate_report(report, _RUN_ID)
        self.assertEqual(report["platform"], "linux/amd64")
        self.assertEqual(report["image_id"], self.config)
        self.assertEqual(report["manifest_digest"], self.identity["manifest_digest"])
        self.assertEqual(report["image_tag"], _TAG)
        self.assertEqual(set(self.private.iterdir()), {
            self.archive, self.private / retained._OWNER, self.private / retained._READY,
        })
        self.assertEqual(set(self.images), self.base | {self.config})
        self.assertTrue(all(retained.cleanup(self.work, _RUN_ID).values()))
        self.assertEqual(set(self.images), self.base)

    def test_mismatched_archive_never_touches_docker(self):
        with patch.dict(self.identity, {"archive_sha256": "0" * 64}):
            with self.assertRaisesRegex(build.BuildError, "import-archive"):
                self._prepare()
        self.assertEqual(self.calls, [])
        self.assertEqual(list(self.private.iterdir()), [self.archive])

    def test_preexisting_id_or_tag_is_never_removed(self):
        for preexisting_tag in (False, True):
            with self.subTest(tag=preexisting_tag):
                self.images = {_OTHER_ID: [_TAG]} if preexisting_tag else {self.config: []}
                self.tag_owner = _OTHER_ID if preexisting_tag else None
                before = self.images.copy()
                with self.assertRaisesRegex(build.BuildError, "import-baseline"):
                    self._prepare()
                self.assertTrue(all(retained.cleanup(self.work, _RUN_ID).values()))
                self.assertEqual(self.images, before)
        self.assertNotIn("rm", [arguments[1] for _, _, arguments in self.calls])

    def test_incomplete_load_cleans_untagged_config_within_initial_budget(self):
        self.load_fails = True
        started = retained.time.monotonic()
        with self.assertRaisesRegex(build.BuildError, "import-load"):
            retained.prepare(self.work, _RUN_ID, self.archive, started=started)
        self.assertEqual(set(self.images), self.base)
        self.assertIn(self.config, [arguments[-1] for _, _, arguments in self.calls if arguments[1] == "rm"])
        self.assertLessEqual(max(deadline for deadline, _, _ in self.calls), started + 570)

    def test_cleanup_refuses_unexpected_tag_owner(self):
        self._prepare()
        self.tag_owner = _OTHER_ID
        self.images[_OTHER_ID] = [_TAG]
        with self.assertRaisesRegex(build.BuildError, "import-cleanup"):
            retained.cleanup(self.work, _RUN_ID)
        self.assertEqual(set(self.images), self.base | {self.config})
        self.assertNotIn("rm", [arguments[1] for _, _, arguments in self.calls])

    def test_id_inspection_rejects_wrong_platform_before_report(self):
        self.show_architecture = "arm64"
        with self.assertRaisesRegex(build.BuildError, "import-image"):
            self._prepare()
        self.assertFalse((self.private / retained._READY).exists())

    def test_report_rejects_wrong_identity_or_elapsed_bound(self):
        report = self._prepare()
        for key, value in (("image_id", _OTHER_ID), ("elapsed_seconds", 546),
                           ("elapsed_seconds", True), ("manifest_digest", _OTHER_ID)):
            with self.subTest(field=key), self.assertRaisesRegex(build.BuildError, "import-report"):
                retained.validate_report({**report, key: value}, _RUN_ID)

    def test_expired_preparation_never_touches_docker(self):
        with patch.object(retained.time, "monotonic", return_value=600):
            with self.assertRaisesRegex(build.BuildError, "import-deadline"):
                retained.prepare(self.work, _RUN_ID, self.archive, started=1)
        self.assertEqual(self.calls, [])
        self.assertEqual(list(self.private.iterdir()), [self.archive])


if __name__ == "__main__":
    unittest.main()
