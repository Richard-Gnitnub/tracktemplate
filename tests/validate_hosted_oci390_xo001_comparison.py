"""Prove comparison dispatch, readback and guest publication checks offline."""

import contextlib
import io
import json
from pathlib import Path
import shutil
import sys
import tarfile
import tempfile
from threading import Lock
import traceback
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tests import validate_xo001_svg_evidence as svg_test  # noqa: E402
from tools import check_xo001_svg_evidence as checker  # noqa: E402
from tools import hosted_oci390_xo001_comparison as comparison  # noqa: E402


class OciComparisonControls(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory(prefix="tt-oci-xo001-controls-")
        self.addCleanup(scratch.cleanup)
        self.work = Path(scratch.name).resolve() / "oci390-1"
        self.identity = {
            "scope": comparison.SCOPE, "run_id": "1", "attempt": 1,
            "dispatch_sha": "a" * 40,
        }
        comparison.host._prepare(self.work)

    def test_csv_must_name_exact_guest_publication_during_host_readback(self):
        name = "Selected_Export_" + "a" * 32
        mounted = self.work / name
        mounted.mkdir()
        (mounted / checker.SVG_BASENAME).write_text(svg_test.SVG, encoding="utf-8")
        guest = Path("/evidence/exports") / name
        svg_test.write_manifest(mounted / checker.CSV_BASENAME, svg_test.manifest_rows(guest))
        result = checker.check_xo001_svg_files(
            mounted, svg_test.REFERENCE, include_csv=True, published_folder=guest,
        )
        self.assertEqual(result[checker.CSV_BASENAME]["rows"], 2)
        with self.assertRaises(ValueError):
            checker.check_xo001_svg_files(mounted, svg_test.REFERENCE, include_csv=True)
        with self.assertRaises(ValueError):
            checker.check_xo001_svg_files(
                mounted, svg_test.REFERENCE, include_csv=True,
                published_folder=Path("/unrelated") / name,
            )

    def test_export_proof_checks_the_manifest_bound_to_the_runtime(self):
        xo001 = comparison.xo001
        stage = comparison.original_staging
        staging = comparison.staging
        sealed = self.work / "private" / "stage"
        destination = "Selected_Export_" + "a" * 32
        folder = sealed / "exports" / destination
        folder.mkdir(parents=True)
        export_root = Path("/evidence/exports")
        export_folder = export_root / destination
        (folder / checker.SVG_BASENAME).write_text(svg_test.SVG, encoding="utf-8")
        svg_test.write_manifest(folder / checker.CSV_BASENAME,
                                svg_test.manifest_rows(export_folder))
        evidence = checker.check_xo001_svg_files(
            folder, svg_test.REFERENCE, include_csv=True,
            published_folder=export_folder,
        )
        files = {name: (folder / name).read_bytes() for name in evidence}
        fixture = b"synthetic fixture"
        (sealed / "input.FCStd").write_bytes(fixture)
        fixture_identity = xo001._identity(fixture)
        binding = sealed / stage.STAGE_MANIFEST
        comparison.files._record(binding, {"xo_svg_reference": svg_test.REFERENCE})
        comparison.files._record(sealed / "result.json", {
            "status": "PASS", "stage": "complete", "sentinel": stage.SENTINEL,
            "source_commit": stage.SOURCE_COMMIT, "input_sha256": fixture_identity["sha256"],
            "remaining_documents": [], "action_triggers": 1,
            "previous_output_preserved": True, "source_preserved": True,
            "selection": {"object": "RailwayCrossoverIntegratedOutline_XO_001", "subelements": []},
            "publication": [{
                "published": True, "stage": "scratch", "destination": destination,
                "staged": {name: record["sha256"] for name, record in evidence.items()},
            }],
            "writer_calls": [{"returned": True, "writer": "importSVG.export", "stage": "scratch",
                              "file": checker.SVG_BASENAME, "objects": 1}],
            "format_dialog": {"format": "SVG", "csv": True}, "exports": evidence,
        })
        manifest = sealed / stage.ADDON_ROOT / stage.addon_builder.MANIFEST_NAME
        with (patch.object(stage, "FIXTURE_IDENTITY", fixture_identity),
              patch.object(staging, "OCI_STAGE_SHA256", xo001._identity(binding.read_bytes())["sha256"]),
              patch.object(xo001.gui, "digest", return_value=staging.OCI_INSTALLED_SHA256) as digest):
            proof, exports = comparison._prove_outputs(self.work)
            digest.assert_called_once_with(manifest)
            self.assertEqual(proof["installed_manifest_sha256"], staging.OCI_INSTALLED_SHA256)
            self.assertEqual(exports, files)
            for wrong in (stage.INSTALLED_MANIFEST_SHA256, "0" * 64):
                digest.return_value = wrong
                with self.subTest(wrong=wrong), self.assertRaisesRegex(
                    ValueError, "Hosted outputs or fixture readback differ",
                ):
                    comparison._prove_outputs(self.work)

            digest.return_value = stage.INSTALLED_MANIFEST_SHA256
            flatpak = xo001._proof(sealed, xo001.RESULT_SENTINEL,
                                  publication_root=export_root)
            self.assertEqual(flatpak["installed_manifest_sha256"], stage.INSTALLED_MANIFEST_SHA256)

    def test_failed_acquisition_seals_only_bounded_report(self):
        self._finish("skipped")
        with tarfile.open(self.work / comparison.ARCHIVE, "r:") as archive:
            self.assertEqual(archive.getnames(), [comparison.REPORT])
            with archive.extractfile(comparison.REPORT) as stream:
                report = json.load(stream)
        self.assertEqual(report["status"], "FAIL")
        self.assertIsNone(report["proof"])
        self.assertEqual(self._readback(), 1)

    def test_driver_reports_distinct_source_failures(self):
        stage = self._stage_driver()
        checks = (
            (368, OSError, "open-document", "OSError"),
            (379, RuntimeError, "select-outline", "RuntimeError"),
            (383, AssertionError, "activate-menu", "AssertionError"),
            (383, RuntimeError, "activate-menu", "RuntimeError"),
            (394, ModuleNotFoundError, "load-svg-writer", "ImportError"),
            (397, ValueError, "check-svg-style", "ValueError"),
        )
        for line, error, operation, category in checks:
            with self.subTest(operation=operation):
                try:
                    self._driver_exception(line, error)
                except error:
                    self._record_driver_trace(stage, traceback.format_exc())
                expected = {"operation": operation, "error_class": category}
                if operation == "activate-menu" and category == "RuntimeError":
                    expected["menu_check"] = {"capture": "helper-frame-unavailable"}
                self.assertEqual(comparison._driver_diagnostic(stage), (
                    "open-reviewed-source", expected,
                ))

    def test_failed_source_report_keeps_original_error_and_no_raw_text(self):
        stage = self._stage_driver()
        try:
            try:
                self._driver_exception(379, RuntimeError)
            finally:
                self._driver_exception(449, OSError)
        except OSError:
            self._record_driver_trace(stage, traceback.format_exc())
        self._record_success(sentinels=False)
        with patch.object(comparison, "_prove_outputs") as prove:
            self._finish("failure")
        prove.assert_not_called()
        with tarfile.open(self.work / comparison.ARCHIVE, "r:") as archive:
            self.assertEqual(archive.getnames(), [comparison.REPORT])
            with archive.extractfile(comparison.REPORT) as stream:
                raw = stream.read()
        for private_text in (b"/path/private.FCStd", b"/evidence/", b"Traceback"):
            self.assertNotIn(private_text, raw)
        report = json.loads(raw)
        self.assertEqual(report["driver_error"], {
            "operation": "select-outline", "error_class": "RuntimeError",
        })
        self.assertTrue(all(report["cleanup"].values()))
        self.assertEqual(self._readback(), 1)

    def test_driver_ignores_trace_without_pinned_frame_or_file(self):
        stage = self._stage_driver()
        try:
            self._driver_exception(368, OSError, "/foreign")
        except OSError:
            self._record_driver_trace(stage, traceback.format_exc())
        self.assertEqual(comparison._driver_diagnostic(stage), (
            "open-reviewed-source", None,
        ))
        try:
            self._driver_exception(368, OSError)
        except OSError:
            self._record_driver_trace(stage, traceback.format_exc())
        (stage / comparison.original_staging.DRIVER).write_text("different driver")
        self.assertEqual(comparison._driver_diagnostic(stage), (
            "open-reviewed-source", None,
        ))

    def test_menu_lookup_failures_are_distinct(self):
        stage = self._stage_driver()
        helper, pins = self._stage_menu_helpers(stage)
        title = SimpleNamespace(
            text=lambda: "TrackTemplate",
            menu=lambda: SimpleNamespace(actions=lambda: []),
        )
        for actions, assertion in (
            ([], "workbench-menu-lookup"),
            ([title], "selected-export-action-lookup"),
        ):
            with self.subTest(assertion=assertion):
                window = SimpleNamespace(menuBar=lambda: SimpleNamespace(actions=lambda: actions))
                self._record_menu_failure(stage, helper, window=window)
                with patch.object(comparison.probe, "read_scope", return_value=pins):
                    _, error = comparison._driver_diagnostic(stage)
                self.assertEqual(error["menu_check"], {"assertion": assertion})

    def test_menu_state_failures_are_distinct(self):
        stage = self._stage_driver()
        helper, pins = self._stage_menu_helpers(stage)
        controls = (
            ("app_document_matches", "active-target"),
            ("gui_document_matches", "active-target"),
            ("workbench_matches", "active-target"),
            ("menu_enabled", "action-availability"),
            ("menu_visible", "action-availability"),
            ("command_active", "action-availability"),
            ("refresh_deadline", "action-availability"),
        )
        for failed, assertion in controls:
            with self.subTest(failed=failed):
                state = self._menu_state()
                if failed == "menu_enabled":
                    samples = (0.0, 0.9996, 0.9997)
                else:
                    samples = (0.0, 1.01 if failed == "refresh_deadline" else 0.07)
                if failed != "refresh_deadline":
                    state[failed] = False
                helper["monotonic"] = iter(samples).__next__
                helper["_menu_state"] = lambda *args, **kwargs: (object(), state)
                self._record_menu_failure(stage, helper)
                with patch.object(comparison.probe, "read_scope", return_value=pins):
                    _, error = comparison._driver_diagnostic(stage)
                self.assertEqual(error["menu_check"], {
                    "assertion": assertion, "failed_predicates": [failed],
                })

    def test_menu_gui_exceptions_preserve_the_failed_call(self):
        stage = self._stage_driver()
        helper, pins = self._stage_menu_helpers(stage)
        document = SimpleNamespace(Name="PrivateDocument")
        command = SimpleNamespace(isActive=lambda: True)
        action = SimpleNamespace(
            text=lambda: "Selected Export XO-001",
            isEnabled=lambda: False,
            isVisible=lambda: True,
        )
        menu = SimpleNamespace(actions=lambda: [action])
        title = SimpleNamespace(text=lambda: "TrackTemplate", menu=lambda: menu)
        window = SimpleNamespace(menuBar=lambda: SimpleNamespace(actions=lambda: [title]))
        app = SimpleNamespace(ActiveDocument=document)
        gui = SimpleNamespace(
            activeDocument=lambda: SimpleNamespace(Document=document),
            activeWorkbench=lambda: None,
            Command=SimpleNamespace(get=lambda name: command),
        )
        qt_test = SimpleNamespace(QTest=SimpleNamespace(qWait=lambda milliseconds: None))
        fail_native = Lock().release

        def fail_wait(milliseconds):
            raise RuntimeError("private Qt detail for /private/route.FCStd")

        cases = (
            (title, "text", fail_native, "read-workbench-menu"),
            (action, "text", fail_native, "read-selected-export-action"),
            (gui, "activeDocument", fail_native, "read-active-gui-document"),
            (command, "isActive", fail_native, "read-command-active"),
            (action, "isEnabled", fail_native, "read-action-enabled"),
            (action, "isVisible", fail_native, "read-action-visible"),
            (qt_test.QTest, "qWait", fail_wait, "wait-for-gui-events"),
        )
        for target, member, failure, call in cases:
            with self.subTest(call=call):
                helper["monotonic"] = iter((0.0, 0.07)).__next__
                with patch.object(target, member, failure):
                    self._record_menu_failure(
                        stage, helper, window=window, app=app, gui=gui,
                        qt_test=qt_test, document=document,
                    )
                with patch.object(comparison.probe, "read_scope", return_value=pins):
                    checkpoint, error = comparison._driver_diagnostic(stage)
                self.assertEqual(checkpoint, "open-reviewed-source")
                self.assertEqual(error, {
                    "operation": "activate-menu", "error_class": "RuntimeError",
                    "menu_check": {"call": call},
                })

        self._record_success(sentinels=False)
        with (
            patch.object(comparison.probe, "read_scope", return_value=pins),
            patch.object(comparison, "_prove_outputs") as prove,
        ):
            self._finish("failure")
        prove.assert_not_called()
        with tarfile.open(self.work / comparison.ARCHIVE, "r:") as archive:
            self.assertEqual(archive.getnames(), [comparison.REPORT])
            with archive.extractfile(comparison.REPORT) as stream:
                report = stream.read()
        self.assertEqual(json.loads(report)["driver_error"]["menu_check"], {
            "call": "wait-for-gui-events",
        })
        for raw in (b"private Qt detail", b"/private/route.FCStd", b"PrivateDocument", b"Traceback"):
            self.assertNotIn(raw, report)
        self.assertEqual(self._readback(), 1)

    def test_menu_comprehension_and_unknown_frames_are_distinguished(self):
        stage = self._stage_driver()
        _, pins = self._stage_menu_helpers(stage)
        helper = f'  File "/evidence/{comparison.MENU_HELPER}", line '
        # The pinned guest is Python 3.11, which emits a <listcomp> frame.
        with patch.object(comparison.probe, "read_scope", return_value=pins):
            self.assertEqual(comparison._menu_diagnostic(stage, {}, [
                helper + "41, in _menu_action", helper + "42, in <listcomp>",
            ]), {"call": "read-workbench-menu"})
            self.assertEqual(comparison._menu_diagnostic(stage, {}, [
                helper + "45, in _menu_action", helper + "46, in <listcomp>",
            ]), {"call": "read-selected-export-action"})
            self.assertEqual(comparison._menu_diagnostic(stage, {}, [
                helper + "73, in _wait_for_menu_action",
            ]), {"capture": "unrecognized-helper-frame"})

    def test_menu_failure_seal_contains_only_fixed_labels(self):
        stage = self._stage_driver()
        helper, pins = self._stage_menu_helpers(stage)
        state = self._menu_state(command_active=False)
        helper["monotonic"] = iter((0.0, 0.07)).__next__
        helper["_menu_state"] = lambda *args, **kwargs: (object(), state)
        self._record_menu_failure(stage, helper)
        self._record_success(sentinels=False)
        with (
            patch.object(comparison.probe, "read_scope", return_value=pins),
            patch.object(comparison, "_prove_outputs") as prove,
        ):
            self._finish("failure")
        prove.assert_not_called()
        with tarfile.open(self.work / comparison.ARCHIVE, "r:") as archive:
            self.assertEqual(archive.getnames(), [comparison.REPORT])
            with archive.extractfile(comparison.REPORT) as stream:
                raw = stream.read()
        for private in (b"PrivateDocument", b"Traceback", b"/evidence/",
                        b"did not become available within one second"):
            self.assertNotIn(private, raw)
        self.assertEqual(json.loads(raw)["driver_error"], {
            "operation": "activate-menu", "error_class": "RuntimeError",
            "menu_check": {
                "assertion": "action-availability",
                "failed_predicates": ["command_active"],
            },
        })
        self.assertEqual(self._readback(), 1)

    def test_menu_check_requires_pinned_helper_and_valid_final_state(self):
        stage = self._stage_driver()
        helper, pins = self._stage_menu_helpers(stage)
        state = self._menu_state(command_active=False)
        helper["monotonic"] = iter((0.0, 0.07)).__next__
        helper["_menu_state"] = lambda *args, **kwargs: (object(), state)
        self._record_menu_failure(stage, helper)
        report_path = stage / comparison.REPORT
        private = json.loads(report_path.read_bytes())
        private["menu_action_refresh"]["after"]["command_active"] = 0
        report_path.write_text(json.dumps(private), encoding="utf-8")
        with patch.object(comparison.probe, "read_scope", return_value=pins):
            _, error = comparison._driver_diagnostic(stage)
            self.assertEqual(error["menu_check"], {"assertion": "action-availability"})
            helper_path = stage / comparison.MENU_HELPER
            original = helper_path.read_bytes()
            altered = original.replace(b"Prove", b"Check", 1)
            self.assertNotEqual(altered, original)
            helper_path.write_bytes(altered)
            _, error = comparison._driver_diagnostic(stage)
        self.assertEqual(error, {
            "operation": "activate-menu", "error_class": "RuntimeError",
            "menu_check": {"capture": "helper-identity-unverified"},
        })

    def test_missing_either_sentinel_prevents_publication(self):
        self._record_success(sentinels=False)
        with patch.object(comparison, "_prove_outputs") as prove:
            self._finish("success")
        prove.assert_not_called()
        with tarfile.open(self.work / comparison.ARCHIVE, "r:") as archive:
            self.assertEqual(archive.getnames(), [comparison.REPORT])
        self.assertEqual(self._readback(), 1)

    def test_successful_export_is_read_back_with_only_approved_files(self):
        self._record_success()
        exports = {name: name.encode() for name in comparison.xo001.EXPORTS}
        proof = {"files": {name: comparison.xo001._identity(data) for name, data in exports.items()}}
        with patch.object(comparison, "_prove_outputs", return_value=(proof, exports)):
            self._finish("success")
        with tarfile.open(self.work / comparison.ARCHIVE, "r:") as archive:
            self.assertEqual(set(archive.getnames()), {comparison.REPORT, *exports})
        self.assertEqual(self._readback(), 0)

    def test_success_report_with_failed_cleanup_cannot_publish_exports(self):
        self._record_success()
        exports = {name: b"content" for name in comparison.xo001.EXPORTS}
        with patch.object(comparison, "_prove_outputs", return_value=({"proof": True}, exports)):
            self._finish("success", scratch_clean=False)
        with tarfile.open(self.work / comparison.ARCHIVE, "r:") as archive:
            self.assertEqual(archive.getnames(), [comparison.REPORT])
        self.assertEqual(self._readback(), 1)

    def test_export_entry_uses_typed_menu_lookup_during_deferred_wait(self):
        control = comparison._stage_control(self.work / "private")
        menu_path = "tools/hosted_oci390_xo001_menu.py"
        self.assertEqual((control / menu_path).read_bytes(),
                         (ROOT / menu_path).read_bytes())
        self.assertEqual((control / "XO001.FCMacro").read_text(), comparison.MACRO)

        stage = self._stage_driver()
        helper, _ = self._stage_menu_helpers(stage)
        wait = helper["_wait_for_menu_action"]
        original_lookup = helper["_menu_action"]
        workbench = object()
        document = SimpleNamespace(Name="XO001")
        action = SimpleNamespace(
            text=lambda: "Selected Export XO-001",
            isEnabled=lambda: True,
            isVisible=Mock(return_value=True),
        )
        title = SimpleNamespace(
            text=lambda: "TrackTemplate",
            menu=Mock(side_effect=RuntimeError("Invalid native wrapper")),
        )
        menu_in_action = Mock(return_value=SimpleNamespace(actions=lambda: [action]))
        qt = SimpleNamespace(QtWidgets=SimpleNamespace(
            QMenu=SimpleNamespace(menuInAction=menu_in_action),
        ))
        command = SimpleNamespace(isActive=lambda: True)
        gui = SimpleNamespace(
            activeDocument=lambda: SimpleNamespace(Document=document),
            activeWorkbench=lambda: workbench,
            Command=SimpleNamespace(get=lambda name: command),
        )
        driver = {"_wait_for_menu_action": wait, "_require": helper["_require"]}
        exec(
            "def start(stage, scope):\n"
            "    def deferred(*args, **kwargs):\n"
            "        return _wait_for_menu_action(*args, **kwargs)\n"
            "    scope.append((stage, deferred))\n",
            driver,
        )
        host_sources = Mock()
        callbacks = []
        probe = comparison.probe
        run_path = probe.run_path
        with (patch.dict(sys.modules, {"PySide6": qt}),
              patch.object(sys, "path", sys.path[:]),
              patch.object(probe, "run_path", side_effect=(
                  run_path(str(control / menu_path)), driver,
              )) as load):
            probe._load_driver(stage, callbacks, host_sources)

        probe_control = Path(probe.__file__).with_name(Path(menu_path).name)
        self.assertEqual([call.args for call in load.call_args_list],
                         [(str(probe_control),), (str(stage / probe.DRIVER),)])
        self.assertIs(driver["host_sources"], host_sources)
        self.assertIs(helper["_menu_action"], original_lookup)
        menu_in_action.assert_not_called()

        self.assertEqual(len(callbacks), 1)
        opened_stage, deferred = callbacks[0]
        self.assertEqual(opened_stage, stage)
        window = SimpleNamespace(menuBar=lambda: SimpleNamespace(actions=lambda: [title]))
        app = SimpleNamespace(ActiveDocument=document)
        args = app, gui, None, window, document, workbench, {}
        target = ("TrackTemplate_SelectedExportXo001", "Selected Export XO-001")
        self.assertIs(deferred(*args, command=target), action)
        menu_in_action.assert_called_once_with(title)
        self.assertIs(helper["_menu_action"], original_lookup)
        self.assertTrue(args[-1]["menu_action_refresh"]["after"]["menu_visible"])

        action.isVisible.return_value = False
        with self.assertRaisesRegex(RuntimeError, "did not become available"):
            deferred(*args, command=target)
        self.assertIs(helper["_menu_action"], original_lookup)
        title.menu.assert_not_called()

    def test_menu_pass_uses_own_start_file_and_seals_only_report(self):
        self.identity["scope"] = comparison.MENU_SCOPE
        control = comparison._stage_control(self.work / "private", menu_only=True)
        native_entry = control / "tools/hosted_oci390_xo001_menu.py"
        self.assertTrue(native_entry.is_file())
        self.assertIn("['start'](menu_only=True)", (control / "XO001.FCMacro").read_text())
        expected = self._stage_menu_receipt()
        self._record_success()
        with (
            patch.object(comparison, "_driver_diagnostic") as export_driver,
            patch.object(comparison, "_prove_outputs") as export_proof,
        ):
            self._finish("success")
        export_driver.assert_not_called()
        export_proof.assert_not_called()
        report = self._menu_archive()
        self.assertEqual(report["status"], "PASS")
        self.assertEqual(report["menu_diagnostic"], expected)
        self.assertIsNone(report["proof"])
        self.assertEqual(self._readback(), 0)

    def test_menu_preserves_failed_call_labels_without_export(self):
        self.identity["scope"] = comparison.MENU_SCOPE
        expected = self._stage_menu_receipt(status="FAIL", stage="read-action-text",
                                            error_class="RuntimeError", action_match_count=None)
        self._record_success(sentinels=False)
        self._finish("failure")
        report = self._menu_archive()
        self.assertEqual(report["status"], "FAIL")
        self.assertEqual(report["menu_diagnostic"], expected)
        self.assertIsNone(report["proof"])
        self.assertEqual(self._readback(), 1)

    def test_menu_receipt_cannot_override_absent_mode_sentinel(self):
        self.identity["scope"] = comparison.MENU_SCOPE
        self._stage_menu_receipt()
        self._record_success(sentinels=False)
        self._finish("success")
        self.assertEqual(self._menu_archive()["status"], "FAIL")
        self.assertEqual(self._readback(), 1)

    def test_menu_receipt_cannot_override_unexpected_output(self):
        self.identity["scope"] = comparison.MENU_SCOPE
        self._stage_menu_receipt()
        sealed = self.work / "private" / "stage"
        (sealed / "exports" / "unexpected.svg").write_text("synthetic")
        self._record_success()
        self._finish("success")
        self.assertEqual(self._menu_archive()["status"], "FAIL")
        self.assertEqual(self._readback(), 1)

    def _stage_menu_receipt(self, **changes):
        sealed = self.work / "private" / "stage"
        witness = sealed / comparison.original_staging.PRIOR_WITNESS
        witness.parent.mkdir(parents=True)
        witness.write_bytes(b"Prior export witness\n")
        record = {
            "schema_version": 1,
            "status": "PASS",
            "stage": "complete",
            "error_class": None,
            "fixture_sha256": comparison.original_staging.FIXTURE_IDENTITY["sha256"],
            "outline_selected": True,
            "action_match_count": 1,
            "cleanup": {
                "document_closed": True, "selection_cleared": True,
                "fixture_unchanged": True, "output_unchanged": True,
            },
        }
        record.update(changes)
        comparison.files._record(sealed / comparison.menu.REPORT, record)
        return record

    def _menu_archive(self):
        with tarfile.open(self.work / comparison.ARCHIVE, "r:") as archive:
            self.assertEqual(archive.getnames(), [comparison.REPORT])
            with archive.extractfile(comparison.REPORT) as stream:
                return json.load(stream)

    def test_workflow_selects_one_comparison_path(self):
        workflow = (ROOT / comparison.host.WORKFLOW).read_text()
        shared, job = workflow.split("\n  oci390-xo001-comparison:\n", 1)
        self.assertIn("group: issue230-native-geometry\n  cancel-in-progress: false", shared)
        for condition in (
            "inputs.workload == 'xo001-svg'",
            "inputs.stage == 'gui'",
            "inputs.lifecycle_diagnostic == false", "inputs.xo001_dispatch_sha == github.sha",
            "github.ref == 'refs/heads/main' && github.ref_protected",
            "github.run_attempt == 1", "runs-on: ubuntu-24.04", "timeout-minutes: 30",
            "retention-days: 30", "path: ${{ runner.temp }}/oci390-${{ github.run_id }}/publication.tar",
        ):
            self.assertIn(condition, job)

        for forbidden in ("environment:", "OCI266_REVIEWED_HEAD", "oci266_qualification",
                          "OCI266_IMAGE_SESSION_KEY", "OCI266_READ_TOKEN", "cache-to",
                          "docker push", "docker save", "retained_image"):
            self.assertNotIn(forbidden, job)
        self.assertIn("        id: oci390_comparison_run\n        timeout-minutes: 19\n"
                      "        run: python3 -B tools/hosted_oci390_xo001_comparison.py run", job)

    def test_routine_dispatch_requires_exact_protected_main_and_owner_admission(self):
        source = self.identity["dispatch_sha"]
        env = dict(
            comparison.shared.HOST_IDENTITY, GITHUB_REF=comparison.MAIN_REF,
            GITHUB_REF_PROTECTED="true", GITHUB_JOB=comparison.JOB,
            GITHUB_WORKFLOW_REF=f"{comparison.shared.REPOSITORY}/{comparison.host.WORKFLOW}"
            f"@{comparison.MAIN_REF}", GITHUB_SHA=source, OCI390_DISPATCH_SHA=source,
            RUNNER_TEMP=str(self.work.parent),
            GITHUB_WORKSPACE=str(ROOT), GITHUB_EVENT_PATH="event.json", GITHUB_RUN_ID="1",
        )
        options = {"workload": "xo001-svg", "stage": "gui", "lifecycle_diagnostic": "false",
                   "xo001_dispatch_sha": source}
        event = {"inputs": options,
                 "repository": {"full_name": comparison.shared.REPOSITORY, "private": False}}
        read_text = Path.read_text

        def read(path, *args, **kwargs):
            if path == Path("/etc/os-release"):
                return 'ID=ubuntu\nVERSION_ID="24.04"\n'
            return read_text(path, *args, **kwargs)

        with (
            patch.object(comparison.os, "uname", return_value=SimpleNamespace(machine="x86_64")),
            patch.object(comparison.os, "getuid", return_value=1001),
            patch.object(Path, "read_text", read),
            patch.object(comparison.files, "_read", return_value=event),
            patch.object(comparison.files, "_directory", side_effect=lambda path: path),
            patch.object(comparison.files, "_git", side_effect=lambda _, action, *args:
                         source if action == "rev-parse" else ""),
            patch.object(comparison, "_routine_admission", return_value="D-GOV-033") as admission,
        ):
            work, identity = comparison._dispatch(env)
            self.assertEqual(work, self.work)
            self.assertEqual(identity, dict(self.identity, scope=comparison.ROUTINE_SCOPE,
                                           decision="D-GOV-033"))
            admission.assert_called_once()
            for change in (
                {"GITHUB_REF_PROTECTED": "false"}, {"OCI390_DISPATCH_SHA": "b" * 40},
                {"GITHUB_RUN_ATTEMPT": "2"}, {"RUNNER_DEBUG": "1"},
            ):
                with self.subTest(change=change), self.assertRaises(ValueError):
                    comparison._dispatch(dict(env, **change))
            with patch.dict(options, workload="xo001-menu"), self.assertRaisesRegex(
                ValueError, "Protected-main OCI regression",
            ):
                comparison._dispatch(env)
            admission.side_effect = ValueError("Routine OCI use lacks accepted admission")
            with self.assertRaisesRegex(ValueError, "lacks accepted admission"):
                comparison._dispatch(env)

    def test_routine_admission_requires_the_separate_accepted_panel(self):
        accepted = {
            "id": "D-GOV-033",
            "status": "Accepted",
            "panel_required_under_current_policy": True,
            "panel_record": comparison.ROUTINE_ADMISSION_PANEL,
        }
        prior = dict(accepted, id="D-GOV-031",
                     panel_record="reference/current/PHASE_EVIDENCE.md#oci-in-job-qualification-panel")
        for records in (
            [],
            [prior],
            [dict(accepted, status="Proposed")],
            [dict(accepted, panel_required_under_current_policy=False)],
            [accepted, dict(accepted, id="D-GOV-034")],
        ):
            with self.subTest(records=records):
                with patch.object(comparison.files, "_read", return_value={"decisions": records}):
                    with self.assertRaisesRegex(ValueError, "lacks accepted admission"):
                        comparison._routine_admission()
        with patch.object(comparison.files, "_read", return_value={"decisions": [prior, accepted]}):
            self.assertEqual(comparison._routine_admission(), "D-GOV-033")

    def test_regression_stops_before_launch_when_the_build_fails(self):
        self.identity["scope"] = comparison.ROUTINE_SCOPE
        comparison.files._record(self.work / "evidence" / "acquire.json", {"status": "PASS"})
        with (
            patch.object(comparison, "_stage_pin"),
            patch.object(comparison.host, "_reserve"),
            patch.object(comparison.build, "prepare",
                         side_effect=comparison.build.BuildError("image-build")) as prepare,
            patch.object(comparison.guard, "run_xo001") as launch,
        ):
            self.assertEqual(comparison._run(self.work, self.identity), 1)
            prepare.assert_called_once_with(self.work, "1")
            launch.assert_not_called()
        journal = comparison.files._read(self.work / "evidence" / "journal.json")
        self.assertEqual(journal["build_error"], "image-build")

    def test_regression_passes_the_same_job_build_identity_to_the_guard(self):
        self.identity["scope"] = comparison.ROUTINE_SCOPE
        comparison.files._record(self.work / "evidence" / "acquire.json", {"status": "PASS"})
        runtime = self._build_report()
        control = self.work / "private" / "control"
        with (
            patch.object(comparison, "_stage_pin"),
            patch.object(comparison, "_stage_control", return_value=control),
            patch.object(comparison.host, "_reserve"),
            patch.object(comparison.build, "prepare", return_value=runtime) as prepare,
            patch.object(comparison.guard, "run_xo001") as launch,
        ):
            self.assertEqual(comparison._run(self.work, self.identity), 0)
            prepare.assert_called_once_with(self.work, "1")
            launch.assert_called_once_with(self.work, runtime["image_id"], control, {},
                                           menu_only=False)
        journal = comparison.files._read(self.work / "evidence" / "journal.json")
        self.assertEqual(journal["build"], runtime)

    def _stage_driver(self):
        stage = self.work / "private" / "stage"
        stage.mkdir()
        binding = comparison.original_staging
        shutil.copyfile(ROOT / binding.DRIVER_SOURCE, stage / binding.DRIVER)
        return stage

    def _stage_menu_helpers(self, stage):
        binding = comparison.original_staging
        helper = {}
        pins = {}
        with patch.object(sys, "path", [str(ROOT / "tests"), *sys.path]):
            for name in (binding.WORKBENCH_HELPER, comparison.MENU_HELPER):
                payload = binding.addon_builder._git(
                    ROOT, "show", f"{binding.SOURCE_COMMIT}:tests/{name}",
                )
                (stage / name).write_bytes(payload)
                pins[name] = binding._identity(payload)
                scope = {"__name__": name.removesuffix(".py")}
                exec(compile(payload, f"/evidence/{name}", "exec"), scope)
                helper[name] = scope
        menu = helper[comparison.MENU_HELPER]
        menu["_require"] = helper[binding.WORKBENCH_HELPER]["_require"]
        self.assertEqual(menu["ACTION_REFRESH_LIMIT_SECONDS"], comparison.MENU_REFRESH_SECONDS)
        return menu, {"inputs": pins}

    def _menu_state(self, **changes):
        return dict({
            "app_document": "PrivateDocument",
            "app_document_matches": True, "gui_document_matches": True,
            "workbench_matches": True, "menu_enabled": True,
            "menu_visible": True, "command_active": True,
        }, **changes)

    def _record_menu_failure(self, stage, helper, *, window=None, app=None,
                             gui=None, qt_test=None, document=None):
        observations = {}

        def wait():
            helper["_wait_for_menu_action"](
                app, gui, qt_test, window,
                document if document is not None else SimpleNamespace(Name="PrivateDocument"),
                None, observations, command=("TrackTemplate_SelectedExportXo001",
                                             "Selected Export XO-001"),
            )

        driver = comparison.original_staging.DRIVER
        script = "def exercise():\n" + "\n" * 381 + "    wait()\nexercise()\n"
        try:
            exec(compile(script, f"/evidence/{driver}", "exec"), {"wait": wait})
        except RuntimeError:
            self._record_driver_trace(stage, traceback.format_exc(), **observations)
        else:
            self.fail("Expected the frozen menu check to fail")

    def _driver_exception(self, line, error, prefix="/evidence"):
        driver = comparison.original_staging.DRIVER
        script = ("def exercise():\n" + "\n" * (line - 2)
                  + "    raise failure\nexercise()\n")
        failure = error("synthetic error for /path/private.FCStd")
        exec(compile(script, f"{prefix}/{driver}", "exec"), {"failure": failure})

    def _record_driver_trace(self, stage, trace, **observations):
        (stage / comparison.REPORT).write_text(json.dumps({
            "stage": "open-reviewed-source", "status": "FAIL",
            "diagnostic": trace, **observations,
        }), encoding="utf-8")

    def _build_report(self):
        _, _, _, tag = comparison.build._names(self.identity["run_id"])
        return dict(comparison.build._pins(tag), image_id="sha256:" + "1" * 64,
                    elapsed_seconds=30)

    def _record_success(self, *, sentinels=True):
        journal = self.work / "evidence" / "journal.json"
        comparison.files._record(self.work / "evidence" / "acquire.json", {"status": "PASS"})
        comparison.files._record(journal, {
            "phase": "complete", "build": self._build_report(),
            "assessment": {
                "guard_stage": "complete", "guard": {}, "xo001_sentinels": sentinels,
            },
        })

    def _finish(self, outcome, *, scratch_clean=True):
        with (
            patch.object(comparison.build, "validate_report"),
            patch.object(comparison.guard, "validate_guard_report"),
            patch.object(comparison, "_read_live_readiness", return_value={"status": "PASS"}),
            patch.object(comparison, "_cleanup", return_value={
                "container": True, "deadline": True, "display": True, "builder": True,
                "build_cache": True, "images": True, "scratch": scratch_clean,
            }),
        ):
            comparison._finish(self.work, self.identity, outcome)

    def _readback(self):
        directory = self.work / "readback"
        directory.mkdir()
        shutil.copyfile(self.work / comparison.ARCHIVE, directory / comparison.ARCHIVE)
        environ = {"OCI390_UPLOAD": "success", "OCI390_READBACK": "success",
                   "OCI390_ARTIFACT_ID": "1"}
        with contextlib.redirect_stdout(io.StringIO()) as output:
            result = comparison._verify(self.work, self.identity, environ)
        self.assertIn("TRACKTEMPLATE_OCI390_XO001_PRESERVED_SHA256=", output.getvalue())
        return result


if __name__ == "__main__":
    unittest.main()
