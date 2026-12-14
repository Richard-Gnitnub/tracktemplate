"""Exercise OCI artifact visibility and same-run readback wiring offline."""

from contextlib import redirect_stdout
from http.client import IncompleteRead
import io
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools import hosted_oci390_artifact as artifact  # noqa: E402


DIGEST = "f" * 64
URL = "https://api.github.com/repos/Richard-Gnitnub/tracktemplate/actions/artifacts/17"
ENV = {
    "GITHUB_REPOSITORY": "Richard-Gnitnub/tracktemplate",
    "GITHUB_RUN_ID": "29",
    "GH_TOKEN": "offline-token",
    "OCI390_ARTIFACT_ID": "17",
    "OCI390_ARTIFACT_DIGEST": DIGEST,
}
METADATA = {
    "id": 17,
    "workflow_run": {"id": 29},
    "digest": f"sha256:{DIGEST}",
    "expired": False,
}


def _response(data):
    response = io.BytesIO(data)
    response.status = 200
    return response


def _http_error(code):
    return HTTPError(URL, code, "UNTRUSTED RESPONSE", {}, io.BytesIO())


class ArtifactVisibilityTests(unittest.TestCase):
    def setUp(self):
        self.opener = self.enterContext(patch.object(artifact, "build_opener"))
        self.request = self.opener.return_value.open
        self.sleep = self.enterContext(patch.object(artifact, "sleep"))

    def test_delayed_visibility_uses_exact_rest_request_then_marks_ready(self):
        self.request.side_effect = [
            _http_error(404),
            _response(json.dumps(METADATA).encode()),
        ]
        output = io.StringIO()
        with patch.dict(artifact.os.environ, ENV, clear=True):
            with redirect_stdout(output):
                artifact.main()
        self.assertEqual(output.getvalue(),
                         "TRACKTEMPLATE_OCI390_ARTIFACT_VISIBLE\n")
        self.assertEqual(self.request.call_count, 2)
        for call in self.request.call_args_list:
            request, = call.args
            self.assertEqual(request.full_url, URL)
            self.assertEqual(request.get_method(), "GET")
            self.assertEqual(request.unredirected_hdrs["Authorization"],
                             "Bearer offline-token")
            self.assertEqual(call.kwargs, {"timeout": 5})
        self.opener.assert_called_once_with(artifact.github.NoRedirect)
        self.sleep.assert_called_once_with(2)

    def test_visibility_window_is_bounded(self):
        self.request.side_effect = [_http_error(404) for _ in range(4)]
        with self.assertRaisesRegex(ValueError, "did not become visible"):
            artifact.wait_for_artifact(ENV)
        self.assertEqual(self.request.call_count, 4)
        self.assertEqual([call.args for call in self.sleep.call_args_list],
                         [(2,), (4,), (8,)])

    def test_other_http_and_transport_errors_fail_without_retry(self):
        for error in (_http_error(302), _http_error(403), _http_error(500),
                      URLError("UNTRUSTED RESPONSE"),
                      IncompleteRead(b"UNTRUSTED RESPONSE")):
            with self.subTest(error=type(error).__name__):
                self.request.reset_mock()
                self.request.side_effect = error
                with self.assertRaisesRegex(ValueError, "OCI artifact") as seen:
                    artifact.wait_for_artifact(ENV)
                self.assertNotIn("UNTRUSTED RESPONSE", str(seen.exception))
                self.request.assert_called_once()
                self.sleep.assert_not_called()

    def test_wrong_identity_or_expiration_fails_without_retry(self):
        for override in ({"id": 18}, {"workflow_run": {"id": 30}},
                         {"digest": f"sha256:{'e' * 64}"}, {"expired": True}):
            with self.subTest(override=override):
                self.request.reset_mock()
                self.request.return_value = _response(json.dumps(
                    {**METADATA, **override}
                ).encode())
                with self.assertRaisesRegex(ValueError, "identity differs"):
                    artifact.wait_for_artifact(ENV)
                self.request.assert_called_once()
                self.sleep.assert_not_called()

    def test_malformed_or_oversize_metadata_is_rejected(self):
        for data in (b"UNTRUSTED RESPONSE", b"x" * (16 * 1024 + 1)):
            with self.subTest(size=len(data)):
                self.request.reset_mock()
                self.request.return_value = _response(data)
                with self.assertRaisesRegex(ValueError, "artifact metadata"):
                    artifact.wait_for_artifact(ENV)
                self.request.assert_called_once()
                self.sleep.assert_not_called()

    def test_invalid_binding_cannot_start_any_request(self):
        for override in ({"GITHUB_REPOSITORY": "another/repo"},
                         {"OCI390_ARTIFACT_ID": "17,18"},
                         {"OCI390_ARTIFACT_DIGEST": ""},
                         {"GITHUB_RUN_ID": "abc"}, {"GH_TOKEN": ""}):
            with self.subTest(overridden_key=next(iter(override))):
                with self.assertRaisesRegex(ValueError, "artifact binding"):
                    artifact.wait_for_artifact({**ENV, **override})
                self.opener.assert_not_called()
                self.sleep.assert_not_called()


class ComparisonWorkflowTests(unittest.TestCase):
    def test_readback_ties_upload_poll_and_download_to_one_artifact(self):
        workflow = ROOT / ".github/workflows/l1-gui-validation.yml"
        job = workflow.read_text(encoding="utf-8").split(
            "\n  oci390-xo001-comparison:\n", 1
        )[1]
        self.assertIn("    permissions:\n      contents: read\n"
                      "      actions: read\n", job)
        visibility = job.split("        id: oci390_comparison_visibility\n")[1]
        visibility, readback, verify = visibility.split("\n      - name:", 2)
        upload = "steps.oci390_comparison_upload"
        for line in (
            f"if: always() && {upload}.outcome == 'success'",
            "timeout-minutes: 1",
            "GH_TOKEN: ${{ github.token }}",
            f"OCI390_ARTIFACT_ID: ${{{{ {upload}.outputs.artifact-id }}}}",
            f"OCI390_ARTIFACT_DIGEST: ${{{{ {upload}.outputs.artifact-digest }}}}",
            "run: python3 -B tools/hosted_oci390_artifact.py",
        ):
            self.assertIn(line, visibility)
        for line in (
            "if: always() && steps.oci390_comparison_visibility.outcome == 'success'",
            f"artifact-ids: ${{{{ {upload}.outputs.artifact-id }}}}",
            "github-token: ${{ github.token }}",
            "repository: ${{ github.repository }}",
            "run-id: ${{ github.run_id }}",
        ):
            self.assertIn(line, readback)
        self.assertIn("steps.oci390_comparison_readback.outcome", verify)
        self.assertIn("tools/hosted_oci390_xo001_comparison.py verify", verify)


if __name__ == "__main__":
    unittest.main()
