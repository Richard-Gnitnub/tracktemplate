"""Verify a detached C12 X7-C BC reference preview in hosted FreeCAD."""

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


PREFIX = "TRACKTEMPLATE_C12_BC_X7C="
SENTINEL = "C12 BC X7-C hosted GUI validation passed"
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
    "source_origins", "runtime", "llvmpipe", "turnout_saved_reopened",
    "preview", "coordinates", "preview_saved_reopened", "unchanged", "cleanup",
)
ERROR_CLASSES = (
    AssertionError, ImportError, KeyError, OSError, RuntimeError, TypeError,
    ValueError,
)
FACES = tuple(
    f"{rail} {face} face"
    for rail in ("main-side wing flare", "turnout-side wing flare",
                 "vee point rail", "vee splice rail")
    for face in ("gauge", "outer")
)
STATION_MM = 326.1462028054844
COMPANION_STATION_MM = 326.0620361388177
TOE_MM = 1500.0
FRAME_ORIGIN_MM = (TOE_MM + STATION_MM, 0.0, 0.0)
GEOMETRY_SHA256 = (
    "eb6c1048b70207712b66d5f3076c74858b7265675f0a837bb67bcd45462cba1c"
)
TOLERANCE_MM = 1e-7
SOLID_COUNT = 43
LAYER_SPECS = (
    ("ReferenceRails", "X7-C rail guides", (0.55, 0.58, 0.62)),
    ("ReferenceTimber", "X7-C timber guide", (0.52, 0.44, 0.32)),
    ("BCChair", "BC chair with central keys", (0.66, 0.71, 0.75)),
    *((f"BCFixing{i}", f"BC fixing {i}", (0.36, 0.39, 0.42))
      for i in range(1, 5)),
)


def _digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _bind_module(module, path):
    assert Path(module.__file__).resolve() == path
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


def _close(actual, expected):
    assert len(actual) == len(expected)
    assert all(math.isclose(a, b, rel_tol=0, abs_tol=TOLERANCE_MM)
               for a, b in zip(actual, expected, strict=True))


def _read_geometry(path):
    assert path.is_absolute() and path.is_file() and path.resolve() == path
    data = path.read_bytes()
    assert hashlib.sha256(data).hexdigest() == GEOMETRY_SHA256
    value = json.loads(data)
    assert (value["schema"], value["family"], value["chair_code"],
            value["timber"]) == (1, "BC", 26, "X7-C")
    assert value["counts"]["solids"] == SOLID_COUNT
    assert value["counts"]["fixing_groups"] == 4
    _close(value["anchor_mm"], FRAME_ORIGIN_MM)
    _close(value["source_anchor_mm"], (FRAME_ORIGIN_MM[0], 8.25, 149 / 60))
    _verify_position_fields(value["position"])
    assert len(value["parts"]) == SOLID_COUNT
    return value


def _ready(test, root, rea, images, control, receipt):
    import FreeCAD as app
    import FreeCADGui as gui
    from PySide6 import QtCore, QtGui, QtTest, QtWidgets
    from shiboken6 import isValid

    from tracktemplate import bootstrap

    test.app, test.gui = app, gui
    test.qt = SimpleNamespace(QtCore=QtCore, QtGui=QtGui, QtTest=QtTest,
                              QtWidgets=QtWidgets, isValid=isValid)
    assert app.GuiUp and gui.getMainWindow().isVisible()
    assert not app.listDocuments() and app.ActiveDocument is None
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
    assert (Path(test.launcher["__file__"]).resolve()
            == root / "TrackTemplate.FCMacro")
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
    probe = test.new_document("C12Renderer", fixture=False)
    images._gl_record(app, gui, QtGui, QtWidgets)
    assert not probe.Objects
    app.closeDocument(probe.Name)
    test.settle()
    assert not app.listDocuments()
    receipt["checks"]["llvmpipe"] = True


def _create_c12(test, profile_id):
    document = test.new_document("C12Turnout")
    created = []

    def create(panel, _dialog):
        test.combo(panel.kind_combo, "turnout")
        test.combo(panel.size_combo, "C")
        test.combo(panel.host_a_combo, "HostA")
        test.combo(panel.handing_combo, "Left-hand", text=True)
        test.combo(panel.direction_combo, "Facing in host travel direction",
                   text=True)
        test.edit(panel.ratio_edit, "12")
        test.edit(panel.chainage_edit, "1500.0")
        test.combo(panel.exit_profile_combo, profile_id)
        test.click(panel.create_button)
        assert panel.last_error is None and panel.last_result is not None
        created.append(panel.last_result)

    test.panel(create)
    obj, = created
    assert obj.Document is document
    intent = test.assert_record(obj, "C", 12.0, selected=True)
    assert intent.reference_chainage_mm == TOE_MM
    assert intent.handing == "Left-hand" and intent.rail_end_profile is None
    assert intent.orientation == "Facing in host travel direction"
    return obj


def _coordinates(point):
    return point.x, point.y, point.z


def _turnout_state(test, obj, rea):
    document = obj.Document
    settings = document.getObject("Settings")
    hosts = (document.getObject("HostA"), document.getObject("HostB"))
    geometry = tuple(
        tuple(_coordinates(vertex.Point) for vertex in host.Shape.Vertexes)
        for host in hosts
    )
    return (
        tuple((item.Name, item.TypeId, item.Label) for item in document.Objects),
        obj.TrackTemplateReaIntentJSON,
        geometry, settings.TrackConfigurationJSON,
        getattr(settings, test.module.STRAIGHT_CONFIGS_PROPERTY),
        rea._scene(obj.ViewObject.Proxy),
    )


def _save(document, path):
    assert not path.exists()
    document.saveAs(str(path))
    assert path.is_file() and path.stat().st_size > 0
    return _digest(path)


def _reopen_turnout(test, obj, path, rea):
    before = _turnout_state(test, obj, rea)
    name, document, proxy = obj.Name, obj.Document, obj.ViewObject.Proxy
    saved_hash = _save(document, path)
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
    test.assert_record(found, "C", 12.0, selected=True)
    assert _turnout_state(test, found, rea) == before
    return found, saved_hash


def _verify_position_fields(position):
    assert (position["family"], position["seat"], position["chair_code"],
            position["owner_rail_code"], position["companion_rail_code"]) == (
                "BC", "BCSEAT", 26, 3, 2,
            )
    assert tuple(position["wing_rails"]) == (
        "main-side wing flare", "turnout-side wing flare",
    )
    _close((position["timber_station_mm"], position["companion_station_mm"]),
           (STATION_MM, COMPANION_STATION_MM))
    _close(position["host_anchor_mm"], FRAME_ORIGIN_MM)


def _verify_position(position, entity_id):
    assert position["position_id"] == f"{entity_id}:chair:x7-c:vee-point-rail"
    assert position["timber_id"] == f"{entity_id}:timber:X7-C"
    _verify_position_fields(position)


def _guide_layers(road, position, app):
    from tracktemplate.adapters.freecad.b8_heel_preview import _guide

    timber, = [row for row in road["timbers"] if row["identifier"] == "X7-C"]
    points = timber["points"]
    start, finish = min(p.x for p in points), max(p.x for p in points)
    _close((start, finish), (position["host_anchor_mm"][0] - 2.0,
                             position["host_anchor_mm"][0] + 2.0))
    assert all(abs(p.z) <= TOLERANCE_MM for p in points)
    selected = {row["name"]: row["points"] for row in road["rails"]
                if row["name"] in FACES}
    assert set(selected) == set(FACES)
    clipped = []
    for name in FACES:
        points = selected[name]
        assert points[0].x < start < finish < points[-1].x
        pairs = tuple(zip(points, points[1:]))
        assert all(left.x < right.x for left, right in pairs)

        def boundary(x):
            left, right = next((p, q) for p, q in pairs if p.x <= x < q.x)
            return app.Vector(x, left.y + (right.y - left.y)
                              * (x - left.x) / (right.x - left.x), 0)

        samples = [p for p in points if start < p.x < finish]
        assert all(abs(p.z) <= TOLERANCE_MM for p in points)
        clipped.append({"points": [boundary(start), *samples, boundary(finish)]})
    return _guide(clipped), _guide((timber,))


def _component_groups(parts):
    groups = [tuple(name for name in parts if not name.startswith("fixing-"))]
    groups.extend(
        tuple(name for name in parts if name.startswith(f"fixing-{i:02d}-"))
        for i in range(1, 5)
    )
    assert set().union(*groups) == parts.keys()
    assert len(groups[0]) == 27 and "base-plinth" in groups[0]
    for i, group in enumerate(groups[1:], 1):
        assert set(group) == {f"fixing-{i:02d}-{name}"
                              for name in ("boss", "ferrule", "head", "pan")}
    return groups


def _measure_layers(layers, guides, groups, parts):
    from tracktemplate.adapters.freecad.b8_crossing_tail_preview import (
        _source_vertices_agree,
    )
    from tracktemplate.adapters.freecad.b8_heel_preview import _verify_guide
    from tracktemplate.adapters.freecad.chair_catalogue_preview import _measure_shape

    for current, expected in zip(layers[:2], guides, strict=True):
        assert current.isValid() and not current.Solids
        _verify_guide(current, expected)
    measured = []
    for layer, group in zip(layers[2:], groups, strict=True):
        assert layer.ShapeType == "Compound" and layer.isValid()
        assert len(layer.Solids) == len(group)
        for solid, name in zip(layer.childShapes(), group, strict=True):
            points = {tuple(point) for polygon in parts[name]["faces"]
                      for point in polygon}
            _source_vertices_agree(points, solid, name)
            observation = _measure_shape(solid)
            assert observation["shape_type"] == "Solid"
            if name == "base-plinth":
                assert abs(solid.BoundBox.ZMin) <= TOLERANCE_MM
            measured.append(observation)
    assert len(measured) == SOLID_COUNT
    return measured


def _verify_measures(actual, previous):
    for current, baseline in zip(actual, previous, strict=True):
        for field, value in baseline.items():
            if isinstance(value, tuple):
                _close(current[field], value)
            elif type(value) is float:
                _close((current[field],), (value,))
            else:
                assert current[field] == value


def _preview(test, obj, workflow, position, geometry, guards):
    import Part

    from tracktemplate.adapters.freecad.b8_crossing_tail_preview import (
        _paired_component,
    )
    from tracktemplate.adapters.freecad.chair_reference_preview import (
        _materialise_preview,
    )

    document = obj.Document
    intent = test.read(obj)
    road = workflow._calculate(document, intent)
    guides = _guide_layers(road, position, test.app)
    parts = geometry["parts"]
    groups = _component_groups(parts)

    def verify_source():
        assert workflow.prepare_c12_wing_chair_position(document, obj) == position
        guards()

    def prepare_layers():
        prepared = tuple(Part.makeCompound([
            _paired_component(parts[name]["faces"], name,
                              base=(name == "base-plinth"))
            for name in group
        ]) for group in groups)
        layers = guides + prepared
        measurements = _measure_layers(layers, guides, groups, parts)

        def verify_layers(stored):
            actual = _measure_layers(stored, guides, groups, parts)
            _verify_measures(actual, measurements)

        return layers, {}, verify_layers

    # This test binds the shared placement to the existing detached renderer.
    # It does not add or exercise a product C12 preview button.
    result = _materialise_preview(
        "C12BC", {"coverage_summary": "X7-C"}, LAYER_SPECS,
        prepare_layers, verify_source, title_suffix="chair preview",
        label_prefix="C12 BC",
    )
    preview = test.app.listDocuments()[result["document_name"]]
    assert preview is not document and not preview.FileName
    assert test.app.listDocuments() == {document.Name: document,
                                        preview.Name: preview}
    test.owned_documents.append(preview.Name)
    return preview, guides, groups


def _visible_layers(test, document):
    test.settle()
    assert test.app.ActiveDocument is document
    test._gl_widget()
    assert tuple(obj.Name for obj in document.Objects) == tuple(
        row[0] for row in LAYER_SPECS
    )
    assert all(obj.ViewObject.Visibility for obj in document.Objects)
    return tuple(obj.Shape for obj in document.Objects)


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


def _run_case(test, root, geometry, geometry_path, work, rea, images, control,
              receipt):
    test.owns_registry = False
    test.owned_documents, test.owned_windows = [], []
    test.receipt = {"checks": dict.fromkeys(("fresh_documents",
                                            "explicit_rebuilds"), 0),
                    "geometry_builds": 0, "states": []}
    failure = None
    try:
        receipt["checkpoint"] = "runtime"
        _ready(test, root, rea, images, control, receipt)
        receipt["checkpoint"] = "create"
        obj = _create_c12(test, rea.PROFILE_ID)
        receipt["checkpoint"] = "turnout_reopen"
        saved = work / "turnout.FCStd"
        obj, saved_hash = _reopen_turnout(test, obj, saved, rea)
        receipt["checks"]["turnout_saved_reopened"] = True
        document = obj.Document
        before = _turnout_state(test, obj, rea)
        inventory = tuple(document.Objects)
        history = rea._history(document)

        def guards():
            assert _turnout_state(test, obj, rea) == before
            assert tuple(document.Objects) == inventory
            assert rea._history(document) == history

        receipt["checkpoint"] = "preview"
        workflow = test.active_panel.controller.workflow
        position = workflow.prepare_c12_wing_chair_position(document, obj)
        _verify_position(position, test.read(obj).entity_id)
        _close(position["host_anchor_mm"], geometry["anchor_mm"])
        preview, guides, groups = _preview(test, obj, workflow, position,
                                           geometry, guards)
        _verify_origins(root)
        layers = _visible_layers(test, preview)
        receipt["checks"]["preview"] = True
        receipt["checkpoint"] = "measure"
        observed = _measure_layers(layers, guides, groups, geometry["parts"])
        receipt["guide_layers"] = len(guides)
        receipt["chair_solids"] = len(observed)
        receipt["fixing_group_sizes"] = [len(layer.Solids)
                                         for layer in layers[3:]]
        receipt["frame_origin_mm"] = [round(v, 9)
                                      for v in position["host_anchor_mm"]]
        receipt["checks"]["coordinates"] = True
        receipt["checkpoint"] = "preview_reopen"
        preview_path = work / "preview.FCStd"
        preview_hash = _save(preview, preview_path)
        test.app.closeDocument(preview.Name)
        test.settle()
        assert test.app.listDocuments() == {document.Name: document}
        restored = test.app.openDocument(str(preview_path))
        test.owned_documents.append(restored.Name)
        assert restored is not document and len(test.app.listDocuments()) == 2
        test.app.setActiveDocument(restored.Name)
        layers = _visible_layers(test, restored)
        readback = _measure_layers(layers, guides, groups, geometry["parts"])
        _verify_measures(readback, observed)
        assert _digest(preview_path) == preview_hash
        receipt["checks"]["preview_saved_reopened"] = True
        receipt["checkpoint"] = "preserve"
        guards()
        assert _digest(saved) == saved_hash
        assert _digest(geometry_path) == GEOMETRY_SHA256
        receipt["checks"]["unchanged"] = True
    except BaseException as error:
        failure = (receipt["checkpoint"], error)
    receipt["checkpoint"] = "cleanup"
    try:
        _clean(test, rea, receipt)
        assert _digest(geometry_path) == GEOMETRY_SHA256
        if failure is None:
            assert _digest(saved) == saved_hash
            assert _digest(preview_path) == preview_hash
        receipt["checks"]["cleanup"] = test.owns_registry
    except BaseException as error:
        if failure is None:
            failure = ("cleanup", error)
    if failure is not None:
        receipt["checkpoint"], error = failure
        raise error


def _sample(root, geometry_path, output, receipt):
    if sys.flags.optimize != 0:
        raise RuntimeError("C12 proof requires Python assertions.")
    assert os.environ.get("GITHUB_ACTIONS") == "true"
    assert os.environ.get("GITHUB_RUN_ATTEMPT") == "1"
    assert root.is_absolute() and root.is_dir() and root.resolve() == root
    assert output.is_absolute() and output.parent.is_dir()
    assert output.resolve() == output and not output.exists()
    geometry = _read_geometry(geometry_path)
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

    class C12BCGui(rea.ReaGui):
        def test_c12_bc(self):
            with tempfile.TemporaryDirectory(
                prefix="c12-bc-", dir=output.parent,
            ) as scratch:
                _run_case(self, root, geometry, geometry_path, Path(scratch),
                          rea, images, control, receipt)

    result = _SafeResult()
    unittest.TestSuite([C12BCGui("test_c12_bc")]).run(result)
    receipt.update(tests=result.testsRun, failures=len(result.failures),
                   errors=len(result.errors), skips=len(result.skipped))
    problem = result.failures + result.errors
    if problem:
        receipt["error_class"] = problem[0][1]
    if (result.wasSuccessful() and result.testsRun == 1 and not result.skipped
            and all(receipt["checks"].values())
            and receipt["documents_remaining"] == 0):
        receipt.update(status="PASS", checkpoint="complete")
    elif receipt["error_class"] is None:
        receipt["error_class"] = "OtherError"


def start(product_root, geometry_path, receipt_path):
    """Queue one GUI test and publish only its fixed result projection."""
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
            _sample(Path(product_root), Path(geometry_path), output, receipt)
        except BaseException as error:
            receipt.update(error_class=_error_class(error), errors=1)
        try:
            payload = json.dumps(receipt, sort_keys=True, allow_nan=False)
            if not (output.is_absolute() and output.parent.is_dir()
                    and output.resolve() == output):
                raise ValueError("Invalid receipt destination.")
            with output.open("x", encoding="utf-8") as stream:
                stream.write(payload + "\n")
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
