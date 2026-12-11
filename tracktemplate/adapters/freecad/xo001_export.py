"""Publish the prepared XO-001 selection through the existing export set."""

from datetime import datetime
from hashlib import sha1
import os
from pathlib import Path
from types import MappingProxyType

from tracktemplate.adapters.export.core_layout_set import (
    CoreLayoutExportSetFiles,
)
from tracktemplate.adapters.freecad.core_export_document import (
    CoreExportDocument,
)
from tracktemplate.adapters.freecad.core_generated_export import (
    CORE_EXPORTER_MODULES,
    write_core_export_csv,
    write_core_generated_export,
)
from tracktemplate.application.selected_export_set import (
    prepare_selected_export_plan,
    run_atomic_selected_production_export,
)


_SET_ID = "SET-001"
_PAYLOAD_STEM = (
    "Straight_Integrated_managed_crossover_Set_001_"
    "Integrated_Crossover_Template_01"
)
_SKIP = "No selected export format is compatible with this production record."


def _plan(records, config, set_id, scope):
    """Keep the inherited member names for this unsectioned pair."""
    if set_id != _SET_ID:
        raise ValueError("Selected Export requires XO-001 in SET-001.")
    fmt = config["format"]
    categories = {record["category"]: record for record in records}
    if len(records) != 2 or set(categories) != {"CuttingProfile", "Solid"}:
        raise ValueError("The XO-001 cutting and solid records are required.")
    category = "Solid" if fmt in ("stl", "step") else "CuttingProfile"
    mate_category = "CuttingProfile" if category == "Solid" else "Solid"
    selected, skipped = categories[category], categories[mate_category]

    directory = Path(config["output_directory"])
    task = MappingProxyType({
        "format": fmt, "path": str(directory / f"{_PAYLOAD_STEM}.{fmt}"),
        "records": (selected,), "category": category, "combined": False,
    })
    manifest = ""
    if config["create_manifest"]:
        # B15 uses the settled pair of highlighted record IDs for this token.
        identities = "|".join(scope["highlighted_record_ids"])
        token = sha1(identities.encode("utf-8")).hexdigest()[:8]
        name = f"Curve_Set_001_Selected_Objects_{token}_Export_Manifest.csv"
        manifest = str(directory / name)
    return {
        "tasks": (task,),
        "skipped": (MappingProxyType({
            "record": skipped, "format": "", "reason": _SKIP,
        }),),
        "manifest_path": manifest,
        "selected_scope": scope,
    }


def _prepare(source, config, *, output_directory=None):
    records = tuple(
        MappingProxyType(dict(record)) for record in source.records
    )
    scope = MappingProxyType({
        "scope_type": "Selected FreeCAD objects",
        "route_id": "XO-001",
        "highlighted_record_ids": tuple(sorted(
            record["record_id"] for record in records
        )),
    })
    return MappingProxyType(prepare_selected_export_plan(
        records, config, _SET_ID, scope, plan_export=_plan,
        output_directory=output_directory,
    ))


def prepare_xo001_export(source, fmt, directory, *, include_csv):
    """Plan the confirmed paths for one format without creating any files."""
    if fmt not in dict(CORE_EXPORTER_MODULES) or type(include_csv) is not bool:
        raise ValueError("Choose exactly one XO-001 export format.")
    if not isinstance(directory, str) or not Path(directory).is_absolute():
        raise ValueError("Select an existing output directory.")
    directory = os.path.abspath(directory)
    if not Path(directory).is_dir():
        raise ValueError("Select an existing output directory.")
    source.verify_current()
    config = MappingProxyType({
        "format": fmt, "output_directory": directory,
        "create_manifest": include_csv, "overwrite_existing": False,
    })
    return _prepare(source, config), config


def _csv_rows(results, skipped, set_id, *_unused_configurations):
    timestamp = datetime.now().astimezone().isoformat(timespec="seconds")

    def row(record, fmt, path, status, error):
        length = record["section_length"]
        return {
            "Macro version": record["source_version"],
            "Export date and time": timestamp,
            "Template-set identifier": set_id,
            "Generated object name": record["source_name"],
            "Generated object role": record["role"],
            "Section length": f"{length:.3f}" if length else "",
            "Export format": fmt.upper(),
            "Export filename": Path(path).name if path else "",
            "Full export path": path,
            "Export status": status,
            "Error message": error,
        }

    rows = [
        row(record, result["task"]["format"], result["task"]["path"],
            "Success" if result["success"] else "Failure", result["error"])
        for result in results for record in result["task"]["records"]
    ]
    rows.extend(
        row(item["record"], item["format"], "", "Skipped", item["reason"])
        for item in skipped
    )
    return rows


def _report_failed(item):
    message = f"{Path(item['task']['path']).name}: {item['error']}"
    return message, message


def _report_skipped(item):
    message = f"{item['record']['source_label']}: {item['reason']}"
    return message, message


def publish_xo001_export(document, source, plan, config, *, verify_context):
    """Write one confirmed set while the same source and selection hold."""
    def verify_request():
        verify_context()
        source.verify_current()
        current = _prepare(
            source, config, output_directory=plan["output_directory"],
        )
        if current != plan:
            raise RuntimeError("The confirmed XO-001 export plan changed.")

    verify_request()
    dispatch_in_isolation = CoreExportDocument(write_core_generated_export)

    def dispatch(editable_doc, task, destination):
        verify_request()
        dispatch_in_isolation(editable_doc, task, destination)

    class CheckedExportFiles(CoreLayoutExportSetFiles):
        def publish(self):
            verify_request()
            super().publish()

    return run_atomic_selected_production_export(
        document, plan, config, _SET_ID, {}, {}, {}, {},
        dispatch_export_task=dispatch, build_manifest_rows=_csv_rows,
        write_export_manifest=write_core_export_csv,
        failed_export_report=_report_failed,
        skipped_export_report=_report_skipped,
        export_files_factory=CheckedExportFiles,
    )
