#!/usr/bin/env python3
"""Check the Core whole-set application and its bounded UI policy."""

import copy
import csv
import hashlib
import inspect
import json
from pathlib import Path
import sys
import tempfile
from types import ModuleType
from types import SimpleNamespace


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tracktemplate import api  # noqa: E402
from tracktemplate.application.core_export_set import (
    prepare_core_export_plan,
)  # noqa: E402
from tracktemplate.adapters.export.core_layout_set import (
    CoreLayoutExportSetFiles,
)  # noqa: E402
from tracktemplate.compatibility.core_export_policy import (
    CoreExportConfiguration,
    CoreExportPolicy,
)  # noqa: E402
from tracktemplate.compatibility.crossover_dependent_recalculation import (
    CrossoverDependentRecalculationAdapter,
    HOOK_NAMES,
)  # noqa: E402
import validate_core_export_staging as staging  # noqa: E402


SENTINEL = "Core atomic export application validation passed"
FORMATS = ("dxf", "svg", "stl", "step")


def inputs(root, *, manifest=True):
    plan, config = staging.inputs(root, existing=True)
    child = root / "Core_Export_test"
    for task in plan["tasks"]:
        task["path"] = str(child / Path(task["path"]).name)
    plan["manifest_path"] = str(child / "core.csv") if manifest else ""
    plan["output_directory"] = str(child)
    return plan, config


def run_case(root, *, manifest=True, fault=None, adapter=None,
             interruption=None, dependency=False, dependency_fault=None):
    plan, config = inputs(root, manifest=manifest)
    if dependency:
        plan["dependency_manifest_path"] = str(
            Path(plan["output_directory"]) / "Core_Dependency_Manifest.json"
        )
    before = staging.file_witness(root)
    saved_plan, saved_config = copy.deepcopy(plan), copy.deepcopy(config)
    document = object()
    class Collaborators(staging.Collaborators):
        def assert_finals_unchanged(self):
            observed = staging.file_witness(self.root)
            assert all(observed[name] == witness
                       for name, witness in self.before.items())
            assert not Path(self.plan["output_directory"]).exists()

    collaborators = Collaborators(
        document, plan, root, fault, interruption,
    )
    keywords = collaborators.keywords()
    if dependency and dependency_fault != "missing-builder":
        def prepare(document_input, plan_input, config_input, set_id):
            assert document_input is document and plan_input is plan
            assert config_input is config and set_id == "SET-STAGING"
            assert staging.file_witness(root) == before
            if dependency_fault == "missing-inventory":
                raise ValueError("Dependency inventory not yet supported")

            def build(artifacts):
                if dependency_fault == "build":
                    raise ValueError("Incomplete dependency classifications")
                # Synthetic payload tests only the publication boundary.
                # The provenance suite validates the actual schema and fields.
                return {"artifacts": artifacts, "value": (
                    float("nan") if dependency_fault == "non-finite" else 1
                )}

            return build

        keywords["prepare_dependency_manifest"] = prepare
    if fault == ("skipped-report", None):
        def broken_report(_item):
            raise RuntimeError("controlled skipped-report failure")
        keywords["skipped_export_report"] = broken_report
    if not manifest:
        def forbidden(*_args):
            raise AssertionError("Unrequested CSV was constructed")
        keywords.update(build_manifest_rows=forbidden,
                        write_export_manifest=forbidden)
    result = api.run_atomic_core_layout_export(
        document, plan, config, "SET-STAGING", {}, {}, {}, {},
        export_files_factory=adapter or CoreLayoutExportSetFiles,
        **keywords,
    )
    assert plan == saved_plan and config == saved_config
    for item, task in zip(result["results"], plan["tasks"]):
        assert item["task"] is task
    after = staging.file_witness(root)
    assert all(after[name] == witness for name, witness in before.items())
    assert not any(name.startswith(".tracktemplate") for name in after)
    return result, plan, collaborators


def validate_application():
    cases = 0
    temporary_root = ROOT / "tmp"
    temporary_root.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(
        prefix="tt-atomic-application-", dir=temporary_root,
    ) as area:
        base = Path(area)
        for manifest in (True, False):
            root = base / ("csv" if manifest else "no-csv")
            root.mkdir()
            result, plan, _ = run_case(root, manifest=manifest)
            assert result["publication_state"] == "published"
            assert result["successful_files"] == 4 + int(manifest)
            assert result["failed_files"] == 0
            assert result["output_directory"] == plan["output_directory"]
            child = Path(result["output_directory"])
            expected = {"core." + name for name in staging.FORMATS}
            if manifest:
                expected.add("core.csv")
                with open(result["manifest_path"], newline="") as handle:
                    rows = list(csv.DictReader(handle))
                assert [row["path"] for row in rows] == [
                    task["path"] for task in plan["tasks"]
                ]
            else:
                assert result["manifest_path"] == ""
            assert {path.name for path in child.iterdir()} == expected
            for task in plan["tasks"]:
                assert Path(task["path"]).read_bytes() == staging.payload(task)
            cases += 1

        faults = [("generation", index) for index in range(4)] + [
            ("manifest-build", None), ("manifest-write", None),
            ("skipped-report", None),
        ]
        for index, fault in enumerate(faults):
            root = base / ("fault-" + str(index))
            root.mkdir()
            result, plan, _ = run_case(root, fault=fault)
            assert result["successful_files"] == 0
            assert result["publication_state"] == "not-published"
            assert result["failed_files"] >= 4
            assert result["output_directory"] == str(root)
            assert not Path(plan["output_directory"]).exists()
            cases += 1

        class BeforePublication(CoreLayoutExportSetFiles):
            def publish(self):
                raise OSError("controlled publication failure")

        class AfterPublication(CoreLayoutExportSetFiles):
            def publish(self):
                super().publish()
                raise OSError("controlled error after publication")

        class AfterCleanup(CoreLayoutExportSetFiles):
            def cleanup(self):
                return super().cleanup() + ["controlled cleanup diagnostic"]

        for adapter, published in (
            (BeforePublication, False), (AfterPublication, True),
            (AfterCleanup, True),
        ):
            root = base / adapter.__name__
            root.mkdir()
            result, plan, _ = run_case(root, adapter=adapter)
            assert result["successful_files"] == (5 if published else 0)
            assert result["publication_state"] == (
                "published" if published else "not-published"
            )
            assert result["failed_files"] > 0
            assert bool(result["manifest_path"]) is published
            assert Path(plan["output_directory"]).exists() is published
            cases += 1

        for after in (False, True):
            interruption = staging.ControlledInterruption("explicit boundary")

            class Interrupted(CoreLayoutExportSetFiles):
                def publish(self):
                    if after:
                        super().publish()
                    raise interruption

            root = base / ("interrupt-after" if after else "interrupt-before")
            root.mkdir()
            try:
                run_case(root, adapter=Interrupted)
            except staging.ControlledInterruption as error:
                assert error is interruption
                state = "published" if after else "not-published"
                assert any("state: " + state in note
                           for note in error.__notes__)
                assert (root / "Core_Export_test").exists() is after
            else:
                raise AssertionError("Interruption was swallowed")
            cases += 1
    return cases


def validate_dependency_members():
    cases = 0
    temporary_root = ROOT / "tmp"
    temporary_root.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(
        prefix="tt-core-dependencies-", dir=temporary_root,
    ) as area:
        base = Path(area)
        for csv_on in (True, False):
            root = base / str(csv_on)
            root.mkdir()
            result, plan, _ = run_case(root, manifest=csv_on, dependency=True)
            assert result["publication_state"] == "published"
            assert result["successful_files"] == 5 + int(csv_on)
            path = Path(result["dependency_manifest_path"])
            assert str(path) == plan["dependency_manifest_path"]
            payload = json.loads(path.read_text())
            expected = [Path(task["path"]) for task in plan["tasks"]]
            if csv_on:
                expected.append(Path(plan["manifest_path"]))
            assert payload["artifacts"] == [
                {"path": member.name, "format": member.suffix[1:],
                 "sha256": hashlib.sha256(member.read_bytes()).hexdigest()}
                for member in expected
            ]
            assert {item.name for item in path.parent.iterdir()} == (
                {item.name for item in expected} | {path.name}
            )
            for task in plan["tasks"]:
                assert Path(task["path"]).read_bytes() == staging.payload(task)
            cases += 1

        for fault in ("missing-builder", "missing-inventory", "build", "non-finite"):
            root = base / fault
            root.mkdir()
            result, plan, _ = run_case(root, dependency=True, dependency_fault=fault)
            assert result["publication_state"] == "not-published"
            assert result["successful_files"] == 0
            assert result["dependency_manifest_path"] == ""
            assert result["failures"] and not Path(plan["output_directory"]).exists()
            cases += 1

        class ChangedAfterHash(CoreLayoutExportSetFiles):
            def stage_dependency_manifest(self, payload):
                super().stage_dependency_manifest(payload)
                stage = next(root.glob(".tracktemplate_core_export_set_*"))
                (stage / payload["artifacts"][0]["path"]).write_bytes(b"changed\n")

        class FailedJSON(CoreLayoutExportSetFiles):
            def stage_dependency_manifest(self, payload):
                raise OSError("Controlled JSON write failure")

        class AfterPublication(CoreLayoutExportSetFiles):
            def publish(self):
                super().publish()
                raise OSError("Controlled postpublication diagnostic")

        for adapter, published in ((ChangedAfterHash, False), (FailedJSON, False),
                                   (AfterPublication, True)):
            root = base / adapter.__name__
            root.mkdir()
            result, plan, _ = run_case(root, dependency=True, adapter=adapter)
            assert result["successful_files"] == (6 if published else 0)
            assert bool(result["dependency_manifest_path"]) is published
            assert Path(plan["output_directory"]).exists() is published
            assert result["failed_files"] > 0
            cases += 1
    return cases


class Signal:
    """Supply the Qt checkbox signals used by the policy."""

    def __init__(self):
        self.callbacks = []

    def connect(self, callback):
        self.callbacks.append(callback)

    def emit(self, value):
        for callback in self.callbacks:
            callback(value)


class Control:
    """Model checked state, availability and click versus programmatic load."""

    def __init__(self, checked=False, parent=None):
        self.checked = checked
        self.enabled = True
        self.parent = parent
        self.clicked = Signal()
        self.toggled = Signal()

    def isChecked(self):
        return self.checked

    def setChecked(self, checked):
        if checked != self.checked:
            self.checked = checked
            self.toggled.emit(checked)

    def isEnabled(self):
        return self.enabled

    def setEnabled(self, enabled):
        self.enabled = enabled

    def click(self):
        if self.enabled:
            self.setChecked(not self.checked)
            self.clicked.emit(self.checked)

    def parentWidget(self):
        return self.parent

    def setTitle(self, title):
        self.title = title

    def setText(self, text):
        self.text = text

    def setToolTip(self, tooltip):
        self.tooltip = tooltip


def format_config(*selected):
    return {key: key in selected for key in FORMATS}


def assert_format_controls(dialog, *, checked=(), enabled=()):
    assert dialog._production_export_values()["formats"] == (
        format_config(*checked)
    )
    assert tuple(key for key, box in dialog.production_format_boxes.items()
                 if box.isEnabled()) == enabled


def validate_format_controls(dialog_type):
    fresh = dialog_type()
    assert_format_controls(fresh)
    fresh.production_export_enabled_box.click()
    assert_format_controls(fresh, enabled=("dxf", "svg", "step"))

    boxes = fresh.production_format_boxes
    boxes["stl"].click()
    assert_format_controls(fresh, enabled=("dxf", "svg", "step"))
    boxes["svg"].click()
    assert_format_controls(fresh, checked=("svg",), enabled=("svg",))
    boxes["step"].click()
    assert_format_controls(fresh, checked=("svg",), enabled=("svg",))
    boxes["svg"].click()
    assert_format_controls(fresh, enabled=("dxf", "svg", "step"))

    boxes["dxf"].click()
    fresh.production_export_enabled_box.click()
    assert_format_controls(fresh, checked=("dxf",))
    assert fresh._production_export_values()["enabled"] is False
    fresh.production_export_enabled_box.click()
    assert_format_controls(fresh, checked=("dxf",), enabled=("dxf",))

    # Old saved settings request more than one even when only one is usable.
    saved = dialog_type(format_config("dxf", "stl"), enabled=True)
    assert_format_controls(saved, enabled=("dxf", "svg", "step"))
    saved = dialog_type(format_config("stl"), enabled=True)
    assert_format_controls(saved, enabled=("dxf", "svg", "step"))
    saved = dialog_type(format_config("step"), enabled=True)
    assert_format_controls(saved, checked=("step",), enabled=("step",))

    saved.apply_configuration_payload({
        "enabled": True, "formats": format_config("dxf", "svg"),
    })
    assert_format_controls(saved, enabled=("dxf", "svg", "step"))
    saved.apply_configuration_payload({
        "enabled": False, "formats": format_config("svg"),
    })
    assert_format_controls(saved, checked=("svg",))
    saved.production_export_enabled_box.click()
    assert_format_controls(saved, checked=("svg",), enabled=("svg",))


def validate_format_requests(namespace):
    dialog = namespace["CurveInputDialog"]()
    validate = namespace["validate_production_export_request"]
    capabilities = dialog._exporter_capabilities
    observed = namespace["observed"]

    assert validate(dialog._production_export_values(), capabilities) == ""
    dialog.production_export_enabled_box.click()
    try:
        validate(dialog._production_export_values(), capabilities)
    except ValueError as error:
        assert "at least one available production export format" in str(error)
    else:
        raise AssertionError("Enabled Core export accepted no format")

    dialog.production_format_boxes["svg"].click()
    single = dialog._production_export_values()
    assert validate(config=single, capabilities=capabilities) == "/parent"
    assert observed[-1] == ("request", single, capabilities)
    dialog.production_export_enabled_box.click()
    assert validate(dialog._production_export_values(), capabilities) == ""
    assert_format_controls(dialog, checked=("svg",))

    invalid = CoreExportConfiguration(single, formats=format_config("dxf", "svg"))
    before = len(observed)
    try:
        validate(invalid, capabilities)
    except ValueError as error:
        assert "Select only one production export format" in str(error)
    else:
        raise AssertionError("Enabled Core export accepted multiple formats")
    assert len(observed) == before

    disabled = CoreExportConfiguration(invalid, enabled=False)
    assert validate(disabled, capabilities) == ""
    assert observed[-1][1] is disabled

    legacy = dict(invalid)
    assert validate(legacy, capabilities) == "/parent"
    assert observed[-1][1] is legacy


def validate_policy():
    module = ModuleType("core_policy_fixture")
    namespace = vars(module)
    namespace.update({
        "Control": Control,
        "FORMATS": FORMATS, "QtWidgets": SimpleNamespace(QLabel=object),
    })
    exec("""
def plan_production_export(records, config, set_id):
    observed.append(('plan', config, records))
    return {'tasks': [{'path': config['output_directory'] + '/member.dxf',
                      'records': records}], 'manifest_path': '', 'skipped': []}
def run_production_preflight(doc, catalogue_records, export_records, config,
                             set_id, *args, plan=None, **kwargs):
    observed.append(('preflight', config, plan))
    return ['unchanged checks']
def validate_production_export_request(config, capabilities):
    observed.append(('request', config, capabilities))
    if not config['enabled']:
        return ''
    if not any(config['formats'].values()):
        raise ValueError('Select at least one available production export format.')
    return config['output_directory']
def show_production_export_summary(summary):
    observed.append(('summary', summary))
class CurveInputDialog:
    def __init__(self, formats=None, *, enabled=False):
        if formats is None:
            formats = dict.fromkeys(FORMATS, True)
        self._production_export_initial = {'formats': dict(formats)}
        self._exporter_capabilities = {
            key: {'available': key != 'stl'} for key in FORMATS
        }
        self.production_export_enabled_box = Control(enabled)
        self.production_export_directory_box = Control()
        self.production_overwrite_box = Control(True)
        self.production_manifest_box = Control(True)
        group = Control()
        self.production_format_boxes = {
            key: Control(formats[key] and key != 'stl', parent=group)
            for key in FORMATS
        }
        self.production_export_enabled_box.toggled.connect(
            self._update_production_export_controls
        )
        self._update_production_export_controls()
    def _update_production_export_controls(self, *args):
        self.production_overwrite_box.setEnabled(True)
        enabled = self.production_export_enabled_box.isChecked()
        for key, box in self.production_format_boxes.items():
            box.setEnabled(enabled and self._exporter_capabilities[key]['available'])
    def _production_export_values(self):
        return {
            'enabled': self.production_export_enabled_box.isChecked(),
            'output_directory': '/parent', 'overwrite_existing': True,
            'formats': {key: box.isChecked()
                        for key, box in self.production_format_boxes.items()},
        }
    def apply_configuration_payload(self, payload):
        self.production_export_enabled_box.setChecked(payload['enabled'])
        for key, box in self.production_format_boxes.items():
            box.setChecked(payload['formats'][key])
        self._update_production_export_controls()
    def findChildren(self, _kind):
        return []
""", namespace)
    namespace["observed"] = []
    for name in HOOK_NAMES:
        if name not in namespace:
            exec(f"def {name}():\n"
                 "    raise AssertionError('Unexpected dependent Generate hook')\n",
                 namespace)
    caller_body = "".join(f"    {name}()\n" for name in HOOK_NAMES)
    exec("def run_macro():\n" + caller_body, namespace)
    dependent = CrossoverDependentRecalculationAdapter(module, module.run_macro)
    namespace.update(dependent.bindings)
    validator = dependent.bindings["validate_production_export_request"]
    dependent.validate_binding()

    policy = CoreExportPolicy(namespace)
    previous = policy.snapshot()
    policy.bind()
    policy.validate()
    assert namespace["validate_production_export_request"] is validator
    dependent.validate_binding()
    validate_format_controls(namespace["CurveInputDialog"])
    validate_format_requests(namespace)
    records = [object()]
    config = {"output_directory": "/parent", "overwrite_existing": True,
              "enabled": True, "formats": format_config(*FORMATS)}
    plain_plan = namespace["plan_production_export"](records, config, "SET")
    assert "output_directory" not in plain_plan
    assert "dependency_manifest_path" not in plain_plan
    assert namespace["observed"][-1][1] is config
    summary = {"manifest_path": "", "manifest_requested": False,
               "dependency_manifest_path": "/parent/child/dependencies.json"}
    previous_summary = dict(summary)
    namespace["show_production_export_summary"](summary)
    assert summary == previous_summary
    displayed = namespace["observed"][-1][1]
    assert "CSV: Not requested" in displayed["manifest_path"]
    assert "Dependency JSON: /parent/child/dependencies.json" in displayed["manifest_path"]
    plain_summary = {"manifest_path": "/selected/manifest.csv"}
    namespace["show_production_export_summary"](plain_summary)
    assert namespace["observed"][-1][1] is plain_summary
    dialog = namespace["CurveInputDialog"]()
    marked = dialog._production_export_values()
    assert isinstance(marked, CoreExportConfiguration)
    assert marked["overwrite_existing"] is False
    assert json.loads(json.dumps(marked)) == dict(marked)
    first = namespace["plan_production_export"](records, marked, "SET")
    second = namespace["plan_production_export"](records, marked, "SET")
    assert first["output_directory"] != second["output_directory"]
    assert Path(first["output_directory"]).parent == Path("/parent")
    assert first["tasks"][0]["records"] is records
    assert first["dependency_manifest_path"] == str(
        Path(first["output_directory"]) / "Core_Dependency_Manifest.json"
    )
    before = dict(marked)
    assert namespace["run_production_preflight"](
        None, records, records, marked, "SET", plan=first,
    ) == ["unchanged checks"]
    assert namespace["observed"][-1][1]["output_directory"] == (
        first["output_directory"]
    )
    assert marked == before
    namespace["run_production_preflight"](
        None, records, records, config, "SET", plan=plain_plan,
    )
    assert namespace["observed"][-1][1] is config
    namespace["plan_production_export"] = object()
    try:
        policy.validate()
    except RuntimeError:
        pass
    else:
        raise AssertionError("Mixed policy accepted")
    policy.restore(previous)
    assert policy.snapshot() == previous
    assert namespace["validate_production_export_request"] is validator
    dependent.validate_binding()


def main():
    assert "run_atomic_core_layout_export" in api.__all__
    signature = inspect.signature(api.run_atomic_core_layout_export)
    assert signature.parameters["prepare_dependency_manifest"].default is None
    assert signature.replace(parameters=[
        value for name, value in signature.parameters.items()
        if name != "prepare_dependency_manifest"
    ]) == (
        inspect.signature(api.run_staged_core_layout_export)
    )
    validate_policy()
    cases = validate_application()
    cases += validate_dependency_members()
    print(SENTINEL + ": {} application cases; isolated policy checks".format(cases))


if __name__ == "__main__":
    main()
