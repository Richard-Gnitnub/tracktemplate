"""Exercise exact restricted OCI delivery offline with a synthetic archive."""

from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.oci390 import build, retained_delivery as delivery  # noqa: E402


def digest(data):
    return sha256(data).hexdigest()


def gpg(home, *arguments, data=None):
    return subprocess.run(
        ["/usr/bin/gpg", "--no-options", "--homedir", str(home), "--batch", "--no-tty", *arguments],
        input=data,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        check=True,
    ).stdout


class Response(BytesIO):
    status = 200

    def __init__(self, data):
        super().__init__(data)
        self.headers = {"Content-Length": str(len(data))}


class Storage:
    location = "https://productionresultssa1.blob.core.windows.net/artifacts/file?one-time-url"

    def __init__(self, metadata, blob):
        self.metadata = metadata
        self.blob = blob
        self.requests = []

    def open(self, request, *, timeout):
        self.requests.append(request)
        remote = request.full_url
        if remote.endswith(f"/artifacts/{delivery.ARTIFACT_ID}"):
            return Response(json.dumps(self.metadata).encode())
        if remote.endswith(f"/artifacts/{delivery.ARTIFACT_ID}/zip"):
            raise HTTPError(remote, 302, "", {"Location": self.location}, BytesIO())
        if remote == self.location:
            return Response(self.blob)
        raise AssertionError("Unexpected request")


class RetainedDeliveryTests(unittest.TestCase):
    plain = b"synthetic image archive bytes, never a FreeCAD input"
    receipt = b'{"synthetic":"independent proof"}\n'

    @classmethod
    def setUpClass(cls):
        with TemporaryDirectory() as directory:
            work = Path(directory)
            sender, recipient = work / "sender", work / "recipient"
            sender.mkdir(mode=0o700)
            recipient.mkdir(mode=0o700)
            gpg(recipient, "--pinentry-mode", "loopback", "--passphrase", "",
                "--quick-generate-key", "Offline delivery test", "rsa2048", "encr", "1d")
            key_file = work / "recipient.asc"
            key_file.write_bytes(gpg(recipient, "--armor", "--export", "Offline delivery test"))
            cipher_path = work / "cipher"
            cls.cipher = gpg(
                sender, "--compress-algo", "none", "--cipher-algo", "AES256",
                "--recipient-file", str(key_file), "--output", "-", "--encrypt",
                data=cls.plain,
            )
            cipher_path.write_bytes(cls.cipher)
            statuses = gpg(
                recipient, "--show-session-key", "--status-fd", "1", "--output",
                os.devnull, "--yes", "--decrypt", str(cipher_path),
            )
            keys = re.findall(rb"^\[GNUPG:\] SESSION_KEY (9(?:\.[0-9]{1,2})?:[0-9A-Fa-f]{64})$",
                              statuses, re.MULTILINE)
            if len(keys) != 1:
                raise AssertionError("GPG did not give one usable session key")
            # The recipient home and its private key are removed before acquire.
            cls.session_key = keys[0].decode("ascii")

    def setUp(self):
        self.work = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.private = self.work / "private"
        self.private.mkdir(mode=0o700)
        self.archive = self.private / delivery.ARCHIVE
        self.token = "synthetic-actions-read-token"

    def _zip(self, *, extra=False, receipt=None):
        output = BytesIO()
        with ZipFile(output, "w") as archive:
            archive.writestr("image.oci.tar.gpg", self.cipher)
            archive.writestr("result.json", self.receipt if receipt is None else receipt)
            if extra:
                archive.writestr("../escape", b"must not be extracted")
        return output.getvalue()

    def _fetch(self, *, blob=None, metadata_changes=None, location=None, expected=None, **pins):
        blob = self._zip() if blob is None else blob
        expected = blob if expected is None else expected
        metadata = {
            "id": int(delivery.ARTIFACT_ID),
            "name": f"oci266-image-export-{delivery.EXPORT_RUN_ID}",
            "size_in_bytes": len(expected),
            "digest": f"sha256:{digest(expected)}",
            "expired": False,
            "workflow_run": {"id": delivery.EXPORT_RUN_ID, "head_sha": delivery.EXPORT_SHA},
        }
        metadata.update(metadata_changes or {})
        storage = Storage(metadata, blob)
        if location is not None:
            storage.location = location
        identities = {
            "ARTIFACT_BYTES": len(expected), "ARTIFACT_SHA256": digest(expected),
            "CIPHERTEXT_BYTES": len(self.cipher), "CIPHERTEXT_SHA256": digest(self.cipher),
            "RECEIPT_BYTES": len(self.receipt), "RECEIPT_SHA256": digest(self.receipt),
            "ARCHIVE_BYTES": len(self.plain), "ARCHIVE_SHA256": digest(self.plain),
        }
        identities.update(pins)
        self.enterContext(patch.multiple(delivery, **identities))
        self.enterContext(patch.object(delivery, "build_opener", return_value=storage))
        return storage

    def _acquire(self, **arguments):
        inputs = {
            "artifact_token": self.token, "session_key": self.session_key,
            "deadline": monotonic() + 10,
        }
        inputs.update(arguments)
        return delivery.acquire(self.work, **inputs)

    def _fails(self, stage, **arguments):
        with self.assertRaises(build.BuildError) as error:
            self._acquire(**arguments)
        self.assertEqual(error.exception.stage, stage)
        self.assertEqual(list(self.private.iterdir()), [])

    def test_exact_transport_decrypts_without_a_recipient_keyring(self):
        storage = self._fetch()
        self.assertEqual(self._acquire(), self.archive)
        self.assertEqual(self.archive.read_bytes(), self.plain)
        self.assertEqual(self.archive.stat().st_mode & 0o777, 0o600)
        self.assertEqual(list(self.private.iterdir()), [self.archive])
        self.assertEqual(len(storage.requests), 3)
        self.assertTrue(all(
            request.get_header("Authorization") == f"Bearer {self.token}"
            for request in storage.requests[:2]
        ))
        self.assertIsNone(storage.requests[2].get_header("Authorization"))
        self.assertTrue(all(self.session_key not in request.full_url for request in storage.requests))

    def test_missing_or_malformed_session_key_stops_before_network(self):
        storage = self._fetch()
        self._fails("retained-delivery-input", session_key="9:untrusted")
        self.assertEqual(storage.requests, [])

    def test_expired_artifact_stops_before_download(self):
        storage = self._fetch(metadata_changes={"expired": True})
        self._fails("retained-delivery-metadata")
        self.assertEqual(len(storage.requests), 1)

    def test_redirect_to_a_different_host_is_rejected(self):
        storage = self._fetch(location="https://artifact.example.invalid/path?signature=wrong")
        self._fails("retained-delivery-download")
        self.assertEqual(len(storage.requests), 2)

    def test_zip_size_and_digest_must_match(self):
        expected = self._zip()
        altered = expected[:-1] + bytes([expected[-1] ^ 1])
        self._fetch(blob=altered, expected=expected)
        self._fails("retained-delivery-download")

    def test_unexpected_zip_member_is_rejected(self):
        self._fetch(blob=self._zip(extra=True))
        self._fails("retained-delivery-zip")

    def test_receipt_identity_is_rejected_before_decryption(self):
        bad_receipt = self.receipt.replace(b"synthetic", b"wrongdata")
        self._fetch(blob=self._zip(receipt=bad_receipt))
        with patch.object(delivery, "_decrypt") as decrypt:
            self._fails("retained-delivery-zip")
        decrypt.assert_not_called()

    def test_ciphertext_identity_is_rejected_before_decryption(self):
        self._fetch(CIPHERTEXT_SHA256="0" * 64)
        with patch.object(delivery, "_decrypt") as decrypt:
            self._fails("retained-delivery-zip")
        decrypt.assert_not_called()

    def test_wrong_session_key_removes_partial_plaintext(self):
        self._fetch()
        self._fails("retained-delivery-decrypt", session_key="9:" + "0" * 64)

    def test_incorrect_raw_archive_hash_removes_plaintext(self):
        self._fetch(ARCHIVE_SHA256="0" * 64)
        self._fails("retained-delivery-archive")

    def test_expired_deadline_cannot_start_network_or_keep_scratch(self):
        storage = self._fetch()
        self._fails("retained-delivery-timeout", deadline=monotonic() - 1)
        self.assertEqual(storage.requests, [])

    def test_existing_archive_is_never_replaced_or_removed(self):
        self._fetch()
        self.archive.write_bytes(b"existing file")
        with self.assertRaises(build.BuildError):
            self._acquire()
        self.assertEqual(self.archive.read_bytes(), b"existing file")
        self.assertEqual(list(self.private.iterdir()), [self.archive])


if __name__ == "__main__":
    unittest.main()
