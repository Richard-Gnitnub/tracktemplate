"""Verify OCI image identity and recipient-only transport offline."""

import base64
import gzip
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.oci390 import oci_archive as oci  # noqa: E402


def _json(value):
    return json.dumps(value, separators=(",", ":")).encode()


def _digest(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()


def _add(archive, name, data):
    member = tarfile.TarInfo(name)
    member.size = len(data)
    archive.addfile(member, io.BytesIO(data))


class OCIArchive(unittest.TestCase):
    def setUp(self):
        self.directory = Path(self.enterContext(tempfile.TemporaryDirectory()))

    def _image(self, *, arch="amd64", platform=None, damage_layer=False, extra=None):
        path = self.directory / "image.tar"
        with tarfile.open(path, "w") as archive:
            for name in ("./", "blobs/", "blobs/sha256/"):
                member = tarfile.TarInfo(name)
                member.type = tarfile.DIRTYPE
                archive.addfile(member)
            _add(archive, "./oci-layout", _json({"imageLayoutVersion": "1.0.0"}))

            def blob(media_type, data, stored=None):
                digest = _digest(data)
                _add(archive, "blobs/sha256/" + digest.split(":")[1], data if stored is None else stored)
                return {"mediaType": media_type, "digest": digest, "size": len(data)}

            layer_tar = io.BytesIO()
            with tarfile.open(fileobj=layer_tar, mode="w") as filesystem:
                _add(filesystem, "test-layer", b"exact OCI fixture")
            layer_data = gzip.compress(layer_tar.getvalue(), mtime=0)
            layer = blob("application/vnd.oci.image.layer.v1.tar+gzip", layer_data,
                         b"?" + layer_data[1:] if damage_layer else None)
            config = blob("application/vnd.oci.image.config.v1+json", _json({
                "os": "linux", "architecture": arch,
                "rootfs": {"type": "layers", "diff_ids": [_digest(layer_tar.getvalue())]},
            }))
            media_type = "application/vnd.oci.image.manifest.v1+json"
            manifest = blob(media_type, _json({
                "schemaVersion": 2, "mediaType": media_type,
                "config": config, "layers": [layer],
            }))
            if platform is not None:
                manifest["platform"] = {"os": "linux", "architecture": platform}
            _add(archive, "index.json", _json({"schemaVersion": 2, "manifests": [manifest]}))
            if extra is not None:
                extra(archive)
        return path, manifest["digest"], config["digest"]

    def test_verifies_one_complete_linux_amd64_image(self):
        for platform in (None, "amd64"):
            with self.subTest(platform=platform):
                path, manifest, config = self._image(platform=platform)
                archive = path.read_bytes()
                self.assertEqual(oci.verify_archive(path), {
                    "archive_bytes": len(archive), "archive_sha256": _digest(archive).split(":")[1],
                    "manifest_digest": manifest, "config_digest": config, "layer_count": 1,
                })
                self.assertEqual(oci.file_identity(path, max_bytes=len(archive)), {
                    "bytes": len(archive), "sha256": _digest(archive).split(":")[1],
                })
                with self.assertRaisesRegex(oci.ArchiveError, "size"):
                    oci.file_identity(path, max_bytes=len(archive) - 1)

    def test_rejects_wrong_architecture_and_damaged_layer(self):
        for options, message in (
            ({"arch": "arm64"}, "config is not Linux amd64"),
            ({"platform": "arm64"}, "platform is not Linux amd64"),
            ({"damage_layer": True}, "blob hash differs"),
        ):
            with self.subTest(options=options), self.assertRaisesRegex(oci.ArchiveError, message):
                oci.verify_archive(self._image(**options)[0])

    def test_requires_complete_tar_and_no_trailing_data(self):
        path, _, _ = self._image()
        original = path.read_bytes()
        with tarfile.open(path, "r:") as archive:
            last = archive.getmember("index.json")
        end = last.offset_data + (last.size + 511) // 512 * 512
        for data in (original[:end + 512], original + b"junk".ljust(512, b"\0")):
            path.write_bytes(data)
            with self.assertRaises(oci.ArchiveError):
                oci.verify_archive(path)

    def test_rejects_duplicate_foreign_and_link_members(self):
        def link(archive):
            member = tarfile.TarInfo("blobs/sha256/" + "a" * 64)
            member.type = tarfile.SYMTYPE
            member.linkname = "../../payload"
            archive.addfile(member)

        for extra in (
            lambda archive: _add(archive, "./index.json", b"{}"),
            lambda archive: _add(archive, "../../index.json", b"{}"),
            lambda archive: _add(archive, "blobs/sha256/" + "9" * 64, b"orphan"),
            link,
        ):
            with self.assertRaises(oci.ArchiveError):
                oci.verify_archive(self._image(extra=extra)[0])

    def test_recipient_round_trip_rejects_wrong_or_secret_key(self):
        home = self.directory / "owner"
        home.mkdir(mode=0o700)
        recipient_dir = self.directory / "recipient"
        recipient_dir.mkdir(mode=0o700)
        uid = "Synthetic OCI fixture <fixture@example.invalid>"

        def gpg(*args):
            return subprocess.run(
                ["/usr/bin/gpg", "--no-options", "--homedir", str(home), "--batch",
                 "--pinentry-mode", "loopback", "--passphrase", "", *args],
                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                timeout=15, check=True,
            ).stdout

        self.addCleanup(
            subprocess.run, ["/usr/bin/gpgconf", "--homedir", str(home), "--kill", "gpg-agent"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=15, check=False,
        )
        gpg("--quick-generate-key", uid, "ed25519", "cert", "1d")
        records = gpg("--with-colons", "--list-keys", uid).splitlines()
        fingerprint = next(line.split(b":")[9].decode() for line in records if line.startswith(b"fpr:"))
        gpg("--quick-add-key", fingerprint, "cv25519", "encr", "1d")
        public = gpg("--armor", "--export", fingerprint)
        secret = gpg("--armor", "--export-secret-keys", fingerprint)
        encoded = base64.b64encode(public).decode("ascii")

        for data, claimed in (
            (encoded, "0" * 40),
            (encoded + "\n", fingerprint),
            (base64.b64encode(secret).decode("ascii"), fingerprint),
            (base64.b64encode(secret.replace(b"PRIVATE KEY BLOCK", b"PUBLIC KEY BLOCK")).decode("ascii"),
             fingerprint),
        ):
            with self.subTest(key_length=len(data), claimed=claimed), self.assertRaises(oci.ArchiveError):
                oci.prepare_recipient(data, claimed, recipient_dir)
            self.assertEqual(list(recipient_dir.iterdir()), [])

        recipient = oci.prepare_recipient(encoded, fingerprint, recipient_dir)
        path, _, _ = self._image()
        target = self.directory / "image.tar.gpg"
        self.assertEqual(oci.encrypt_archive(path, target, recipient), target)
        self.assertNotIn(path.read_bytes(), target.read_bytes())
        self.assertEqual(gpg("--decrypt", str(target)), path.read_bytes())
        with self.assertRaises(oci.ArchiveError):
            oci.encrypt_archive(path, target, recipient)
        self.assertEqual(gpg("--decrypt", str(target)), path.read_bytes())
        with self.assertRaises(oci.ArchiveError):
            oci.encrypt_archive(path, self.directory / "failed.gpg", recipient_dir / "missing")
        self.assertFalse((self.directory / "failed.gpg").exists())


if __name__ == "__main__":
    unittest.main()
