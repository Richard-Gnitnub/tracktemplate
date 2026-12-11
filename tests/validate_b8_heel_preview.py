#!/usr/bin/env python3
"""Exercise the Normal B8 preview through the editor without Qt or CAD."""

from dataclasses import replace
from importlib import import_module
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import ModuleType
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, call, patch


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from tracktemplate.adapters.freecad.rea_turnout_state import (
    read_rea_trackwork_object,
    read_rea_trackwork_objects,
)
from tracktemplate.application import b8_heel_source
from tracktemplate.application.rea_turnout_state import (
    REA_INTENT_JSON_PROPERTY,
    rea_trackwork_intent_to_json,
)
from tracktemplate.ui.rea_trackwork_editor import (
    ReaTrackworkEditorController,
    ReaTrackworkEditorPanel,
)
from validate_rea_b8_rail_ends import PROFILE_ID
from validate_rea_trackwork_editor import EditorTests, qt_widgets


MODEL = Path("synthetic-b8-heel-model.FCStd")
SENTINEL = "B8 private heel-chair preview standalone validation passed"


class B8HeelPreviewTests(unittest.TestCase):
    """Keep the real editor, workflow and document boundaries in the test."""

    def setUp(self):
        self.editor = EditorTests()
        self.editor.setUp()
        self.addCleanup(self.editor.doCleanups)
        self.fixture = self.editor.fixture
        self.doc = self.editor.doc
        self.preview = Mock()
        self.renderer = Mock(side_effect=self.render)
        self.controller = ReaTrackworkEditorController(
            self.doc, self.fixture.workflow,
            read_records=read_rea_trackwork_objects,
            read_hosts=self.editor.host_choices,
            active_document=lambda: self.editor.active,
            new_entity_id=self.editor.allocate_id,
            b8_heel_preview=self.renderer,
        )
        self.controller.refresh()

    def render(self, _path, _road, verify_source):
        verify_source()
        return self.preview

    def create(self, **changes):
        values = {"rail_end_profile": PROFILE_ID, **changes}
        return self.controller.create(**self.editor.values(**values))

    def panel(self, chooser):
        return ReaTrackworkEditorPanel(
            self.controller, qt_widgets(), minimum_radius_mm=600.0,
            choose_b8_heel_model=chooser,
        )

    def snapshot(self, obj):
        return (
            tuple(self.doc.Objects), self.doc.opens, self.doc.commits,
            getattr(obj, REA_INTENT_JSON_PROPERTY),
            self.fixture.store.view_for(obj).snapshot(),
        )

    def test_button_reads_current_b8_and_keeps_document_and_view(self):
        obj = self.create()
        intent = read_rea_trackwork_object(obj)
        chooser = Mock(return_value=MODEL)
        panel = self.panel(chooser)
        panel.records_combo.setCurrentIndex(
            panel.records_combo.findData(intent.entity_id),
        )
        before = self.snapshot(obj)

        self.assertTrue(panel.preview_b8_heel_button.enabled)
        panel.preview_b8_heel_button.clicked.emit(False)

        self.assertIsNone(panel.last_error)
        self.assertIs(panel.last_result, self.preview)
        chooser.assert_called_once()
        self.renderer.assert_called_once()
        path, road, verify_source = self.renderer.call_args.args
        self.assertEqual(Path(path), MODEL)
        self.assertEqual(
            road, self.fixture.workflow._calculate(self.doc, intent),
        )
        self.assertTrue(callable(verify_source))
        self.assertEqual(self.snapshot(obj), before)

    def test_cancel_file_selection_keeps_document_and_view(self):
        obj = self.create()
        chooser = Mock(return_value=None)
        panel = self.panel(chooser)
        before = self.snapshot(obj)

        panel.preview_b8_heel_button.clicked.emit(False)

        chooser.assert_called_once()
        self.renderer.assert_not_called()
        self.assertEqual(self.snapshot(obj), before)

    def test_wrong_handing_refuses_before_renderer(self):
        obj = self.create(handing="Right-hand")
        before = self.snapshot(obj)
        with self.assertRaises((ValueError, RuntimeError)):
            self.controller.preview_b8_heel_chairs(
                read_rea_trackwork_object(obj).entity_id, MODEL,
            )
        self.renderer.assert_not_called()
        self.assertEqual(self.snapshot(obj), before)

    def test_inherited_rail_ends_refuse_before_renderer(self):
        obj = self.create(rail_end_profile=None)
        before = self.snapshot(obj)
        with self.assertRaises((ValueError, RuntimeError)):
            self.controller.preview_b8_heel_chairs(
                read_rea_trackwork_object(obj).entity_id, MODEL,
            )
        self.renderer.assert_not_called()
        self.assertEqual(self.snapshot(obj), before)

    def test_native_adapter_checks_actual_road_before_reading_donor(self):
        obj = self.create()
        intent = read_rea_trackwork_object(obj)
        road = self.fixture.workflow._calculate(self.doc, intent)
        wrong_gauge = dict(road, dimensions=dict(road["dimensions"], gauge=17))
        verify_source = Mock()
        with patch.dict(sys.modules, {"Part": ModuleType("Part")}):
            native = import_module(
                "tracktemplate.adapters.freecad.b8_heel_preview",
            )
            with (
                patch.object(native, "read_b8_heel_model") as read_donor,
                patch.object(native, "_materialise_preview",
                             return_value=self.preview) as materialise,
            ):
                self.assertIs(native.create_b8_heel_preview(
                    MODEL, road, verify_source,
                ), self.preview)
                with self.assertRaisesRegex(ValueError, "reviewed straight"):
                    native.create_b8_heel_preview(
                        MODEL, wrong_gauge, verify_source,
                    )
                read_donor.assert_called_once_with(MODEL)
                materialise.assert_called_once()

    def test_solid_build_rejects_changed_live_guides_before_construction(self):
        obj = self.create()
        intent = read_rea_trackwork_object(obj)
        road = self.fixture.workflow._calculate(self.doc, intent)

        def guide(end_x):
            vertices = [
                SimpleNamespace(Point=SimpleNamespace(x=x, y=0.0, z=0.0))
                for x in (0.0, end_x)
            ]
            return SimpleNamespace(
                Faces=(), Solids=(), isNull=lambda: False,
                Edges=(SimpleNamespace(Vertexes=vertices),),
            )

        archived = (guide(1.0), guide(1.0))
        specs = (
            ("ReferenceRails", "rails", (0.0, 0.0, 0.0)),
            ("ReferenceTimbers", "timbers", (0.0, 0.0, 0.0)),
        )

        def prepare_before_open(_family, _receipt, _specs, prepare, _verify,
                                **_options):
            prepare()
            self.fail("Changed guide reached document construction")

        modules = {name: ModuleType(name) for name in ("FreeCAD", "Part")}
        with patch.dict(sys.modules, modules):
            native = import_module(
                "tracktemplate.adapters.freecad.b8_solid_preview",
            )
            for changed_index in (0, 1):
                with self.subTest(guide=("rails", "timbers")[changed_index]):
                    live = [guide(1.0), guide(1.0)]
                    live[changed_index] = guide(1.01)
                    with (
                        patch.object(native, "read_b8_reference_inputs",
                                     return_value=(b"", specs, ((), ()))),
                        patch.object(native, "_checkpoint_shapes",
                                     return_value=archived),
                        patch.object(native, "_guide", side_effect=live),
                        patch.object(native, "_solid_layers") as solid_layers,
                        patch.object(native, "_materialise_preview",
                                     side_effect=prepare_before_open),
                    ):
                        with self.assertRaisesRegex(ValueError, "guide position"):
                            native.build_b8_reference_turnout(
                                Path("synthetic-inputs"), road, Mock(),
                            )
                        solid_layers.assert_not_called()

    def test_replaced_host_refuses_before_renderer(self):
        obj = self.create()
        entity_id = read_rea_trackwork_object(obj).entity_id
        old_host = self.fixture.hosts[0]
        replacement = SimpleNamespace(**vars(old_host))
        self.doc.Objects[self.doc.Objects.index(old_host)] = replacement
        self.fixture.hosts[0] = replacement
        before = self.snapshot(obj)
        with self.assertRaises((ValueError, RuntimeError)):
            self.controller.preview_b8_heel_chairs(entity_id, MODEL)
        self.renderer.assert_not_called()
        self.assertEqual(self.snapshot(obj), before)

    def test_verifier_refuses_payload_changed_during_read(self):
        obj = self.create()
        intent = read_rea_trackwork_object(obj)
        initial = getattr(obj, REA_INTENT_JSON_PROPERTY)
        changed = rea_trackwork_intent_to_json(replace(
            intent, reference_chainage_mm=intent.reference_chainage_mm + 1.0,
        ))
        self.assertNotEqual(initial, changed)

        def render(_path, _road, verify_source):
            setattr(obj, REA_INTENT_JSON_PROPERTY, changed)
            try:
                verify_source()
            finally:
                setattr(obj, REA_INTENT_JSON_PROPERTY, initial)
            self.fail("The renderer accepted changed turnout intent")

        self.renderer.side_effect = render
        before = self.snapshot(obj)
        with self.assertRaises((ValueError, RuntimeError)):
            self.controller.preview_b8_heel_chairs(intent.entity_id, MODEL)
        self.renderer.assert_called_once()
        self.assertEqual(self.snapshot(obj), before)

    def test_verifier_refuses_host_settings_changed_during_read(self):
        obj = self.create()
        intent = read_rea_trackwork_object(obj)
        settings = self.fixture.settings
        initial = settings.MainTemplateWidth

        def render(_path, _road, verify_source):
            settings.MainTemplateWidth = initial + 1.0
            try:
                verify_source()
            finally:
                settings.MainTemplateWidth = initial
            self.fail("The renderer accepted changed host settings")

        self.renderer.side_effect = render
        before = self.snapshot(obj)
        with self.assertRaises((ValueError, RuntimeError)):
            self.controller.preview_b8_heel_chairs(intent.entity_id, MODEL)
        self.renderer.assert_called_once()
        self.assertEqual(self.snapshot(obj), before)


class B8SelectedHostBuildTests(unittest.TestCase):
    """Exercise the direct builder without running the inherited workflow."""

    def test_source_is_required_before_reading_reference_folder(self):
        modules = {name: ModuleType(name) for name in ("FreeCAD", "Part")}
        with patch.dict(sys.modules, modules):
            native = import_module(
                "tracktemplate.adapters.freecad.b8_solid_preview",
            )
            with patch.object(native, "read_b8_reference_inputs") as read:
                with self.assertRaisesRegex(
                    TypeError, "live source verification",
                ):
                    native.build_b8_reference_turnout_for_selected_host(
                        Path("reviewed-inputs"), None,
                    )
                read.assert_not_called()

    def test_uses_saved_guides_and_rechecks_inputs_before_publication(self):
        folder = Path("reviewed-inputs")
        specs = (
            ("ReferenceRails", "rails", (0.0, 0.0, 0.0)),
            ("ReferenceTimbers", "timbers", (0.0, 0.0, 0.0)),
        )
        guides = (Mock(), Mock())
        solid_layers = tuple(
            SimpleNamespace(Solids=(object(),)) for _ in specs
        )
        plan = (("rail",), ("timber",))
        modules = {name: ModuleType(name) for name in ("FreeCAD", "Part")}

        with patch.dict(sys.modules, modules):
            native = import_module(
                "tracktemplate.adapters.freecad.b8_solid_preview",
            )
            build = native.build_b8_reference_turnout_for_selected_host

            def materialise(
                _family, _receipt, layers, prepare, verify, **_options,
            ):
                shapes, result, verify_layers = prepare()
                self.assertEqual(layers, specs + native._LAYER_SPECS)
                self.assertEqual(shapes, guides + solid_layers)
                self.assertEqual(result["project_status"], "reference-only")
                self.assertFalse(result["production_geometry_authorized"])
                self.assertEqual(result["guide_count"], 2)
                verify_layers(shapes)
                verify()
                return result

            for cause in (None, "source changed", "reviewed files changed"):
                with self.subTest(cause=cause):
                    steps = Mock()
                    steps.read.return_value = (b"checkpoint", specs, plan)
                    if cause == "source changed":
                        steps.source.side_effect = (
                            None, None, ValueError(cause),
                        )
                    if cause == "reviewed files changed":
                        steps.files.side_effect = ValueError(cause)
                    with (
                        patch.object(
                            native, "read_b8_reference_inputs", steps.read,
                        ),
                        patch.object(native, "_checkpoint_shapes",
                                     return_value=guides) as load_checkpoint,
                        patch.object(
                            native, "_solid_layers", return_value=solid_layers,
                        ) as build_solids,
                        patch.object(native, "_same_presented_shape",
                                     return_value=True),
                        patch.object(native, "_guide") as regenerate_guides,
                        patch.object(
                            native, "verify_b8_reference_inputs", steps.files,
                        ),
                        patch.object(
                            native, "_materialise_preview", materialise,
                        ),
                    ):
                        if cause is None:
                            result = build(folder, steps.source)
                            self.assertEqual(result["chair_count"], 98)
                        else:
                            with self.assertRaisesRegex(ValueError, cause):
                                build(folder, steps.source)
                    expected = [
                        call.source(), call.read(folder),
                        call.source(), call.files(folder),
                    ]
                    if cause != "reviewed files changed":
                        expected.append(call.source())
                    self.assertEqual(steps.mock_calls, expected)
                    load_checkpoint.assert_called_once_with(
                        b"checkpoint", specs, native.CHECKPOINT_SOLID_COUNT,
                    )
                    build_solids.assert_called_once_with(*plan)
                    regenerate_guides.assert_not_called()


class B8HeelSourceTests(unittest.TestCase):
    """Reject unreviewed bytes before opening an archive."""

    def test_wrong_source_never_reaches_archive_parser(self):
        data = b"synthetic unreviewed file"
        with TemporaryDirectory() as temporary:
            path = Path(temporary) / MODEL
            path.write_bytes(data)
            with patch.object(b8_heel_source, "ZipFile") as open_archive:
                with self.assertRaises(ValueError):
                    b8_heel_source.read_b8_heel_model(path)
                with patch.object(b8_heel_source, "MODEL_BYTES", len(data)):
                    with self.assertRaisesRegex(ValueError, "differs"):
                        b8_heel_source.read_b8_heel_model(path)
                open_archive.assert_not_called()


if __name__ == "__main__":
    loader = unittest.defaultTestLoader
    suite = unittest.TestSuite(
        loader.loadTestsFromTestCase(case)
        for case in (B8HeelPreviewTests, B8SelectedHostBuildTests,
                     B8HeelSourceTests)
    )
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    passed = (
        result.wasSuccessful() and result.testsRun == 12 and not result.skipped
    )
    if passed:
        print(SENTINEL)
    raise SystemExit(not passed)
