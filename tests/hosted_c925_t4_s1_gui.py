"""One C9.25 T4 S1 editor journey with a safe hosted result projection."""

import hashlib
import importlib
import json
import math
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch


PREFIX = "TRACKTEMPLATE_C925_T4_S1="
SENTINEL = "C9.25 T4 S1 hosted GUI validation passed"
MODEL_SHA256 = (
    "a3c8c99a67d9f18b0ee5668400a8bf94f9f39fa641a22da7477141b74cc120eb"
)
MODEL_BYTES = 150_989
FOUNDATION_HASHES = {
    "TrackTemplate.FCMacro":
        "05249eb8c1164186021bfe4f22e825d64ee7c5387fb8b7cac7f5e6a6ca57b7be",
    "reference/contracts/phase1-compatibility.json":
        "6539ff066b8abcd81cb111c3127124580e6bca44eb19c09ea8ae93175de7113f",
}
B15_MACRO = (
    "model_railway_curve_template_multitrack_v10_2a8a7b15_"
    "chair_performance_and_representation.FCMacro"
)
CHECKS = (
    "source_origins", "runtime", "llvmpipe", "saved_reopened",
    "preview", "coordinates", "unchanged", "cleanup",
)
ERROR_CLASSES = (
    AssertionError, ImportError, KeyError, OSError, RuntimeError, TypeError,
    ValueError,
)
GUIDES = ("ReferenceRails", "ReferenceTimbers")
BODY = tuple(f"Part_{index:02d}" for index in range(5))
FIXINGS = ("SourceFixing",) + tuple(
    f"SourceFixing{index:03d}" for index in range(1, 12)
)
ORIGIN_MM = (1654.5140763252, -8.70, 0.0)
AXES = (-1.0, 0.0, 0.0, -1.0)
POSITION_TOLERANCE_MM = 1e-7


def _digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _verify_model(path):
    assert path.is_absolute() and path.is_file() and path.resolve() == path
    assert path.stat().st_size == MODEL_BYTES and _digest(path) == MODEL_SHA256


def _bind_module(module, expected):
    assert Path(module.__file__).resolve() == expected
    return module


def _verify_origins(root):
    for name, module in tuple(sys.modules.items()):
        package = name.split(".", 1)[0]
        if package == "tracktemplate" or name.startswith("tools."):
            assert Path(module.__file__).resolve().is_relative_to(root / package)


def _error_class(error):
    return next((kind.__name__ for kind in ERROR_CLASSES
                 if isinstance(error, kind)), "OtherError")


class _SafeResult(unittest.TestResult):
    def _exc_info_to_string(self, error, _test):
        return _error_class(error[1])


def _ready(test, root, rea, images, control, receipt):
    import FreeCAD as app
    import FreeCADGui as gui
    from PySide6 import QtCore, QtGui, QtTest, QtWidgets
    from shiboken6 import isValid
    from tracktemplate import bootstrap

    test.app, test.gui = app, gui
    test.qt = SimpleNamespace(QtCore=QtCore, QtGui=QtGui, QtTest=QtTest,
                              QtWidgets=QtWidgets, isValid=isValid)
    assert sys.flags.optimize == 0 and app.GuiUp
    assert gui.getMainWindow().isVisible() and not app.listDocuments()
    assert app.ActiveDocument is None
    test.owns_registry = True
    assert QtGui.QGuiApplication.platformName() == "xcb"
    _verify_origins(root)
    control.validate_b8_runtime_instance(rea._b8_flatpak_instance())
    test.qualification, test.launcher, observation = rea._load_b8_foundation(
        bootstrap, control, FOUNDATION_HASHES,
    )
    control.validate_b8_runtime_observation(observation)
    profile_id = control.rea_runtime_profile(control.REA_B8_WORKLOAD)
    assert test.launcher["FOUNDATION_RESULT"]["matched_profile_id"] == profile_id
    assert Path(test.launcher["__file__"]).resolve() == root / "TrackTemplate.FCMacro"
    api, loader = test.launcher["_load_foundation"](root)
    test.session, _routing = test.launcher["_load_modular_transition_workflow"](
        root, api, loader,
    )
    test.module = _bind_module(test.session.module, root / B15_MACRO)
    _verify_origins(root)
    assert not app.listDocuments()
    receipt["checks"]["source_origins"] = True
    receipt["checks"]["runtime"] = True
    receipt["checkpoint"] = "renderer"
    probe = test.new_document("C925Renderer", fixture=False)
    images._gl_record(app, gui, QtGui, QtWidgets)
    assert not probe.Objects
    app.closeDocument(probe.Name)
    test.settle()
    assert not app.listDocuments()
    receipt["checks"]["llvmpipe"] = True


def _create_c925(test, profile_id):
    document = test.new_document("C925Turnout")

    def create(panel, _dialog):
        test.combo(panel.kind_combo, "turnout")
        test.combo(panel.size_combo, "C")
        test.combo(panel.host_a_combo, "HostA")
        test.combo(panel.handing_combo, "Left-hand", text=True)
        test.combo(panel.direction_combo, "Facing in host travel direction",
                   text=True)
        test.edit(panel.ratio_edit, "9.25")
        test.edit(panel.chainage_edit, "1500.0")
        test.combo(panel.exit_profile_combo, profile_id)
        test.click(panel.create_button)
        assert panel.last_error is None and panel.last_result is not None
        return panel.last_result

    created = []
    test.panel(lambda panel, dialog: created.append(create(panel, dialog)))
    obj, = created
    assert obj.Document is document
    intent = test.assert_record(obj, "C", 9.25, selected=True)
    assert intent.reference_chainage_mm == 1500.0 and intent.handing == "Left-hand"
    assert intent.orientation == "Facing in host travel direction"
    assert intent.rail_end_profile is None
    return obj


def _coords(vector):
    return vector.x, vector.y, vector.z


def _turnout_state(obj, rea):
    document = obj.Document
    hosts = (document.getObject("HostA"), document.getObject("HostB"))
    geometry = tuple(
        (tuple(_coords(item.Point) for item in host.Shape.Vertexes),
         tuple(edge.Length for edge in host.Shape.Edges))
        for host in hosts
    )
    return (
        tuple((item.Name, item.TypeId, item.Label) for item in document.Objects),
        obj.TrackTemplateReaIntentJSON, geometry, rea._scene(obj.ViewObject.Proxy),
    )


def _reopen(test, obj, path, rea):
    before = _turnout_state(obj, rea)
    name, document, proxy = obj.Name, obj.Document, obj.ViewObject.Proxy
    document.saveAs(str(path))
    assert path.is_file() and path.stat().st_size > 0
    saved_hash = _digest(path)
    test.app.closeDocument(document.Name)
    test.settle()
    assert proxy._observer_app is None and not test.app.listDocuments()
    restored = test.app.openDocument(str(path))
    restored.UndoMode = 1
    test.owned_documents.append(restored.Name)
    found = restored.getObject(name)
    assert found is not None and found.TrackTemplateReaIntentJSON == before[1]
    test.assert_document_inventory(found)
    assert found.ViewObject.Proxy.scene is None
    test.rebuild(found)
    test.assert_record(found, "C", 9.25, selected=True)
    assert _turnout_state(found, rea) == before
    return found, saved_hash


def _click_preview(test, obj, model_path):
    results = []
    saved_document = obj.Document

    def preview(panel, dialog):
        test.combo(panel.records_combo, test.read(obj).entity_id)
        button = panel.preview_c925_s1_button
        assert button.objectName() == "TrackTemplateReaPreviewC925S1"
        panel.scroll_area.ensureWidgetVisible(button)
        with patch.object(
            test.qt.QtWidgets.QFileDialog, "getOpenFileName",
            return_value=(str(model_path), "FreeCAD documents (*.FCStd)"),
        ) as choose:
            test.click(button)
        choose.assert_called_once_with(
            dialog, "Select the reviewed S1 chair model", "",
            "FreeCAD documents (*.FCStd)",
        )
        assert panel.last_error is None and isinstance(panel.last_result, dict)
        result = panel.last_result
        registry = test.app.listDocuments()
        preview_document = registry[result["document_name"]]
        assert preview_document is not saved_document
        assert registry == {saved_document.Name: saved_document,
                            preview_document.Name: preview_document}
        assert test.app.ActiveDocument is preview_document
        assert not preview_document.FileName
        assert all(layer.ViewObject.Visibility for layer in preview_document.Objects)
        test.owned_documents.append(preview_document.Name)
        results.append((preview_document, result))

    test.panel(preview)
    result, = results
    return result


def _close(values, expected):
    assert len(values) == len(expected)
    assert all(math.isclose(actual, wanted, rel_tol=0.0,
                            abs_tol=POSITION_TOLERANCE_MM)
               for actual, wanted in zip(values, expected))


def _world_matrix(local):
    # Apply the independently fixed 180-degree planar frame to the
    # retained component's local pose; the native child is read separately.
    assert len(local) == 16
    x, y, z = ORIGIN_MM
    return tuple(-local[i] + x * local[i + 12] for i in range(4)) + tuple(
        -local[i + 4] + y * local[i + 12] for i in range(4)
    ) + tuple(local[i + 8] + z * local[i + 12] for i in range(4)) + tuple(
        local[12:16],
    )


def _verify_preview(document, result, entity_id, receipt):
    assert result["label"] == "S1" and result["placement_count"] == 1
    assert result["component_count"] == 17 and result["layer_count"] == 19
    assert result["solid_count"] == 17
    assert result["source_model_sha256"] == MODEL_SHA256
    assert result["project_status"] == "reference-only"
    assert result["production_geometry_authorized"] is False
    assert result["geometry_rebuilt"] is False
    assert tuple(layer.Name for layer in document.Objects) == GUIDES + BODY + FIXINGS
    guides = tuple(document.getObject(name).Shape for name in GUIDES)
    assert all(shape.isValid() and shape.Edges and not shape.Solids
               for shape in guides)
    rail, timber = (tuple(_coords(item.Point) for item in shape.Vertexes)
                    for shape in guides)
    assert all(abs(y + 8.25) <= POSITION_TOLERANCE_MM for _, y, _ in rail)
    assert all(abs(z) <= POSITION_TOLERANCE_MM for _, _, z in rail + timber)
    assert min(x for x, _, _ in rail) < ORIGIN_MM[0] < max(x for x, _, _ in rail)
    _close((min(x for x, _, _ in timber), max(x for x, _, _ in timber)),
           (ORIGIN_MM[0] - 2.0, ORIGIN_MM[0] + 2.0))
    receipt["guide_layers"] = len(guides)

    frame, = result["placements"]
    assert frame["position_id"] == f"{entity_id}:chair:t4:main-side-stock-rail"
    assert frame["rail_id"] == f"{entity_id}:rail:main-side-stock-rail"
    assert frame["timber_id"] == f"{entity_id}:timber:T4"
    _close(frame["origin_mm"], ORIGIN_MM)
    _close((*frame["x_axis"], *frame["y_axis"]), AXES)
    placed = tuple(frame["components"])
    originals = tuple(result["components"])
    names = BODY + FIXINGS
    assert tuple(row["source_name"] for row in placed) == names
    assert tuple(row["source_name"] for row in originals) == names
    counts = {}
    for name, measured, prototype in zip(names, placed, originals, strict=True):
        layer = document.getObject(name).Shape
        child, = layer.childShapes()
        solid, = child.Solids
        assert child.isValid() and solid.isValid() and solid.isClosed()
        assert math.isfinite(solid.Volume) and solid.Volume > 0
        assert child.Orientation == prototype["orientation"]
        assert tuple(measured["source_identity"]) == (MODEL_SHA256, name)
        assert tuple(measured["placement_identity"]) == (
            frame["position_id"], MODEL_SHA256, name,
        )
        _close(measured["origin_mm"], ORIGIN_MM)
        _close((*measured["x_axis"], *measured["y_axis"]), AXES)
        actual = tuple(child.Placement.toMatrix().A)
        _close(actual, _world_matrix(prototype["placement_matrix"]))
        _close(actual, measured["placement_matrix"])
        counts[name] = len(layer.Solids)
    assert set(counts.values()) == {1}
    receipt["chair_solids"] = sum(counts.values())
    receipt["fixing_group_sizes"] = [
        sum(counts[name] for name in FIXINGS[index:index + 4])
        for index in range(0, len(FIXINGS), 4)
    ]
    assert receipt["fixing_group_sizes"] == [4, 4, 4]
    receipt["frame_origin_mm"] = [round(value, 9) for value in frame["origin_mm"]]


def _clean(test, rea, receipt):
    if not test.owns_registry:
        return
    errors = 0
    for window in reversed(test.owned_windows):
        try:
            if test.qt.isValid(window) and window.isVisible():
                window.reject()
                assert not window.isVisible()
        except BaseException:
            errors += 1
    for document in reversed(tuple(test.app.listDocuments().values())):
        try:
            proxies = rea._observer_proxies(document)
            test.app.closeDocument(document.Name)
            test.settle()
            assert all(proxy._observer_app is None for proxy in proxies)
        except BaseException:
            errors += 1
    receipt["documents_remaining"] = len(test.app.listDocuments())
    assert not errors and receipt["documents_remaining"] == 0
    assert test.app.ActiveDocument is None
    assert test.qt.QtWidgets.QApplication.activeModalWidget() is None


def _run_case(test, root, model_path, work, rea, images, control, receipt):
    test.owns_registry = False
    test.owned_documents, test.owned_windows = [], []
    # The shared harness records diagnostics for its own runs. Keep those
    # private and project only the fixed counters and values in receipt.
    test.receipt = {
        "checks": dict.fromkeys((
            "fresh_documents", "explicit_rebuilds",
        ), 0),
        "geometry_builds": 0, "states": [],
    }
    failure = None
    try:
        receipt["checkpoint"] = "runtime"
        _ready(test, root, rea, images, control, receipt)
        receipt["checkpoint"] = "create"
        obj = _create_c925(test, rea.PROFILE_ID)
        receipt["checkpoint"] = "reopen"
        saved = work / "turnout.FCStd"
        obj, saved_hash = _reopen(test, obj, saved, rea)
        receipt["checks"]["saved_reopened"] = True
        before = _turnout_state(obj, rea)
        inventory = tuple(obj.Document.Objects)
        history = rea._history(obj.Document)
        receipt["checkpoint"] = "preview"
        document, result = _click_preview(test, obj, model_path)
        _bind_module(
            sys.modules["tracktemplate.adapters.freecad.c925_s1_preview"],
            root / "tracktemplate/adapters/freecad/c925_s1_preview.py",
        )
        _verify_origins(root)
        receipt["checks"]["preview"] = True
        receipt["checkpoint"] = "measure"
        _verify_preview(document, result, test.read(obj).entity_id, receipt)
        receipt["checks"]["coordinates"] = True
        receipt["checkpoint"] = "preserve"
        assert _turnout_state(obj, rea) == before
        assert tuple(obj.Document.Objects) == inventory
        assert rea._history(obj.Document) == history
        _verify_model(model_path)
        assert _digest(saved) == saved_hash
        receipt["checks"]["unchanged"] = True
    except BaseException as error:
        failure = (receipt["checkpoint"], error)
    receipt["checkpoint"] = "cleanup"
    try:
        _clean(test, rea, receipt)
        _verify_model(model_path)
        if failure is None:
            assert _digest(saved) == saved_hash
            receipt["checks"]["cleanup"] = True
    except BaseException as error:
        if failure is None:
            failure = ("cleanup", error)
    if failure is not None:
        receipt["checkpoint"], error = failure
        raise error


def _sample(root, model_path, output_path, receipt):
    assert os.environ.get("GITHUB_ACTIONS") == "true"
    assert os.environ.get("GITHUB_RUN_ATTEMPT") == "1"
    assert root.is_absolute() and root.is_dir() and root.resolve() == root
    assert output_path.is_absolute() and output_path.parent.is_dir()
    assert output_path.resolve() == output_path and not output_path.exists()
    _verify_model(model_path)
    sys.dont_write_bytecode = True
    sys.path[:0] = [str(root), str(root / "tests")]
    rea = _bind_module(importlib.import_module("hosted_rea_trackwork_gui_suite"),
                       root / "tests/hosted_rea_trackwork_gui_suite.py")
    images = _bind_module(importlib.import_module("hosted_l1_gui_suite"),
                          root / "tests/hosted_l1_gui_suite.py")
    control = _bind_module(
        importlib.import_module("tools.hosted_l1_gui_validation"),
        root / "tools/hosted_l1_gui_validation.py",
    )
    _bind_module(importlib.import_module("freecad_validate_rea_trackwork"),
                 root / "tests/freecad_validate_rea_trackwork.py")
    assert rea.ROOT == root
    _verify_origins(root)

    class C925T4S1Gui(rea.ReaGui):
        def test_c925_t4_s1(self):
            with tempfile.TemporaryDirectory(
                prefix="c925-t4-", dir=output_path.parent,
            ) as scratch:
                _run_case(self, root, model_path, Path(scratch), rea,
                          images, control, receipt)

    result = _SafeResult()
    unittest.TestSuite([C925T4S1Gui("test_c925_t4_s1")]).run(result)
    receipt.update(tests=result.testsRun, failures=len(result.failures),
                   errors=len(result.errors), skips=len(result.skipped))
    problem = result.failures + result.errors
    if problem:
        receipt["error_class"] = problem[0][1]
        if receipt["checkpoint"] == "cleanup":
            receipt["checks"]["cleanup"] = False
    if (result.wasSuccessful() and result.testsRun == 1 and not result.skipped
            and all(receipt["checks"].values())
            and receipt["documents_remaining"] == 0):
        receipt.update(status="PASS", checkpoint="complete")
    elif receipt["error_class"] is None:
        receipt["error_class"] = "OtherError"


def start(product_root, model_path, receipt_path):
    """Queue one test in the running FreeCAD GUI and emit its safe receipt."""
    from PySide6 import QtCore

    def execute():
        receipt = {
            "schema_version": 1, "status": "FAIL", "checkpoint": "inputs",
            "error_class": None, "tests": 0, "failures": 0, "errors": 0,
            "skips": 0, "checks": dict.fromkeys(CHECKS, False),
            "guide_layers": 0, "chair_solids": 0, "fixing_group_sizes": [],
            "frame_origin_mm": None, "documents_remaining": None,
        }
        output = Path(receipt_path)
        try:
            _sample(Path(product_root), Path(model_path), output, receipt)
        except BaseException as error:
            receipt.update(error_class=_error_class(error), errors=1)
        try:
            payload = json.dumps(receipt, sort_keys=True, allow_nan=False)
            if (output.is_absolute() and output.parent.is_dir()
                    and output.resolve() == output):
                with output.open("x", encoding="utf-8") as stream:
                    stream.write(payload + "\n")
            else:
                raise ValueError("Invalid receipt destination.")
        except BaseException as error:
            receipt.update(status="FAIL", checkpoint="cleanup",
                           error_class=_error_class(error), errors=1)
            payload = json.dumps(receipt, sort_keys=True, allow_nan=False)
        try:
            print("\n" + PREFIX + payload, flush=True)
            if receipt["status"] == "PASS":
                print(SENTINEL, flush=True)
        finally:
            QtCore.QCoreApplication.exit(0 if receipt["status"] == "PASS" else 1)

    QtCore.QTimer.singleShot(0, execute)
