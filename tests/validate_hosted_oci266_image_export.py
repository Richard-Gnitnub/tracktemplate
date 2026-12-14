"""Exercise the guarded build-only export entry without Docker or FreeCAD."""

from contextlib import ExitStack
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools import hosted_oci266_image_export as export  # noqa: E402


SOURCE = "a" * 40
FINGERPRINT = "B" * 40


class ImageExport(unittest.TestCase):
    def setUp(self):
        self.scratch = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.work = self.scratch / "oci390-123"
        self.event = self.scratch / "event.json"
        self.environ = dict(
            export.shared.HOST_IDENTITY, GITHUB_REF=export.REF,
            GITHUB_JOB=export.JOB, GITHUB_RUN_ID="123", GITHUB_SHA=SOURCE,
            GITHUB_WORKFLOW_REF=f"{export.shared.REPOSITORY}/{export.WORKFLOW}@{export.REF}",
            GITHUB_WORKSPACE=str(ROOT), RUNNER_TEMP=str(self.scratch),
            GITHUB_EVENT_PATH=str(self.event),
        )
        self.event_body = {
            "inputs": {"commit": SOURCE, "operation": "build-export",
                       "recipient_fingerprint": FINGERPRINT, "recipient_key": "public-key"},
            "repository": {"full_name": export.shared.REPOSITORY, "private": False},
        }

    def _dispatch(self, environ=None):
        self.event.write_text(json.dumps(self.event_body))
        read_text = Path.read_text

        def read(path, *args, **kwargs):
            if path == Path("/etc/os-release"):
                return 'ID=ubuntu\nVERSION_ID="24.04"\n'
            return read_text(path, *args, **kwargs)

        with (patch.object(export.os, "uname", return_value=SimpleNamespace(machine="x86_64")),
              patch.object(export.Path, "read_text", read),
              patch.object(export.files, "_git", side_effect=[SOURCE, ""])):
            return export._dispatch(self.environ if environ is None else environ)

    def test_dispatch_requires_exact_first_attempt_build_export(self):
        self.assertEqual(self._dispatch(),
                         (self.work, "123", SOURCE, FINGERPRINT, "public-key"))
        for changes in (
            {"GITHUB_REF": "refs/heads/main"},
            {"GITHUB_RUN_ATTEMPT": "2"},
            {"GITHUB_SHA": "b" * 40},
            {"GITHUB_EVENT_NAME": "push"},
            {"RUNNER_DEBUG": "1"},
        ):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self._dispatch(dict(self.environ, **changes))
        self.event_body["inputs"]["operation"] = "smoke"
        with self.assertRaisesRegex(ValueError, "export scope"):
            self._dispatch()

    def _exercise(self, *, key_fails=False, build_fails=False, encryption_fails=False):
        def prepare(_key, _fingerprint, private):
            if key_fails:
                raise ValueError("Untrusted secret detail")
            cert = private / "recipient.asc"
            cert.write_text("mock public cert")
            return cert

        def build(_work, _run_id, archive, *, recipe_sha256, started):
            self.assertEqual(recipe_sha256, export.RECIPE_SHA256)
            self.assertEqual(started, 100)
            (archive.parent.parent / "build-owner.json").write_text("ownership record")
            archive.write_bytes(b"mock plaintext")
            if build_fails:
                raise export.build.BuildError("image-build")
            return {"recipe_sha256": recipe_sha256}

        def encrypt(archive, target, recipient, *, timeout):
            self.assertEqual(archive.read_bytes(), b"mock plaintext")
            self.assertTrue(recipient.is_file())
            self.assertEqual(timeout, export.ENCRYPTION_SECONDS)
            target.write_bytes(b"sealed image")
            if encryption_fails:
                raise ValueError("Untrusted secret detail")

        with ExitStack() as stack:
            stack.enter_context(patch.object(export, "_dispatch", return_value=(
                self.work, "123", SOURCE, FINGERPRINT, "public-key",
            )))
            stack.enter_context(patch.object(export.oci_archive, "prepare_recipient", side_effect=prepare))
            builder = stack.enter_context(patch.object(export.build, "export_oci", side_effect=build))
            stack.enter_context(patch.object(export, "monotonic", return_value=100))
            cleanup = stack.enter_context(patch.object(
                export.build, "cleanup", return_value={"clean": True},
            ))
            stack.enter_context(patch.object(export.oci_archive, "verify_archive",
                                             return_value={"manifest_digest": "sha256:" + SOURCE}))
            encryptor = stack.enter_context(patch.object(export.oci_archive, "encrypt_archive",
                                                         side_effect=encrypt))
            passed = export.run({})
            if build_fails:
                cleanup.assert_called_once_with(self.work, "123", deadline=670)
            else:
                cleanup.assert_not_called()
        outbox = self.work / "outbox"
        result = json.loads((outbox / export.REPORT).read_text())
        self.assertNotIn("Untrusted secret detail", str(result))
        self.assertEqual(set(self.work.iterdir()), {outbox})
        return passed, outbox, result, builder, encryptor

    def test_success_preserves_only_checked_ciphertext_and_receipt(self):
        passed, outbox, receipt, builder, encryptor = self._exercise()
        self.assertTrue(passed)
        self.assertEqual({path.name for path in outbox.iterdir()}, {export.CIPHERTEXT, export.REPORT})
        self.assertEqual((outbox / export.CIPHERTEXT).read_bytes(), b"sealed image")
        self.assertEqual((receipt["status"], receipt["stage"]), ("PASS", "complete"))
        builder.assert_called_once()
        encryptor.assert_called_once()

    def test_bad_recipient_blocks_the_build(self):
        passed, outbox, receipt, builder, encryptor = self._exercise(key_fails=True)
        self.assertFalse(passed)
        self.assertEqual(receipt["stage"], "recipient")
        self.assertEqual({path.name for path in outbox.iterdir()}, {export.REPORT})
        builder.assert_not_called()
        encryptor.assert_not_called()

    def test_build_failure_retains_only_the_safe_receipt(self):
        passed, outbox, receipt, _, encryptor = self._exercise(build_fails=True)
        self.assertFalse(passed)
        self.assertEqual(receipt["build_error"], "image-build")
        self.assertTrue(receipt["cleanup"])
        self.assertEqual({path.name for path in outbox.iterdir()}, {export.REPORT})
        encryptor.assert_not_called()

    def test_encryption_failure_removes_plaintext_and_partial_ciphertext(self):
        passed, outbox, receipt, _, encryptor = self._exercise(encryption_fails=True)
        self.assertFalse(passed)
        self.assertEqual(receipt["stage"], "encryption")
        self.assertEqual({path.name for path in outbox.iterdir()}, {export.REPORT})
        encryptor.assert_called_once()

    def test_workflow_limits_transfer_to_ciphertext_and_receipt(self):
        workflow = (ROOT / export.WORKFLOW).read_text()
        smoke, image = workflow.split("\n  image-export:\n", 1)
        self.assertIn("inputs.operation == 'smoke'", smoke)
        for rule in (
            "inputs.operation == 'build-export'", f"github.ref == '{export.REF}'",
            "github.run_attempt == 1", "inputs.commit == github.sha",
            "runs-on: ubuntu-24.04", "timeout-minutes: 30", "persist-credentials: false",
            "/outbox/image.oci.tar.gpg", "/outbox/result.json", "compression-level: 0",
            "steps.upload_export.outcome == 'failure'",
            "steps.visible_export.outcome == 'failure'",
        ):
            self.assertIn(rule, image)
        self.assertNotIn("/private/", image)
        self.assertNotIn("apt-get", image)
        self.assertNotIn("docker push", image)


if __name__ == "__main__":
    unittest.main()
