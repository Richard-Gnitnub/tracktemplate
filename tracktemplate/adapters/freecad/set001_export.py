"""Compose one prepared SET-001 export through the existing atomic command."""

from datetime import datetime
from hashlib import file_digest
from importlib import import_module
import json
from pathlib import Path
import re

from tracktemplate import DEVELOPMENT_CHECKPOINT
from tracktemplate.adapters.export.core_layout_set import CoreLayoutExportSetFiles
from tracktemplate.adapters.freecad.core_export_document import CoreExportDocument
from tracktemplate.adapters.freecad.core_generated_export import (
    CORE_EXPORTER_MODULES,
    write_core_export_csv,
    write_core_generated_export,
)
from tracktemplate.adapters.freecad.set001_source import SET_ID
from tracktemplate.application.core_dependency_manifest import (
    CORE_DEPENDENCY_SCOPE,
    LINEAGE,
    build_core_dependency_manifest,
)
from tracktemplate.application.core_export_set import (
    prepare_core_export_plan,
    run_atomic_core_layout_export,
)
from tracktemplate.bootstrap import runtime_record


_PREFIX = "Curve_Set_001_"
_COMBINED = {
    "CuttingProfile": "Combined_Cutting_Profiles",
    "Engraving": "Combined_Engraving",
    "Solid": "Combined_Solid_Assembly",
}
_COMPANION_FILES = {
    "LICENSE", "NOTICE.md", "package.xml", "TrackTemplate.svg",
    "freecad/tracktemplate_dev/__init__.py", "freecad/tracktemplate_dev/init_gui.py",
    "reference/contracts/phase1-compatibility.json",
}


def available_core_formats():
    """Check the stock writer for each format, without starting an export."""
    available = []
    for fmt, name in CORE_EXPORTER_MODULES.items():
        try:
            module = import_module(name)
        except (ImportError, OSError, RuntimeError):
            continue
        if callable(getattr(module, "export", None)):
            available.append(fmt)
    return tuple(available)


def _plan(records, config, set_id):
    """Keep the reviewed B15 order and filenames for the four record roles."""
    if set_id != SET_ID:
        raise ValueError("Core Generate supports prepared SET-001 only.")
    (fmt,) = (key for key, enabled in config["formats"].items() if enabled)
    parent = Path(config["output_directory"])
    categories = {category: [] for category in _COMBINED}
    tasks, skipped = [], []

    def add(stem, members, *, combined=False):
        tasks.append({
            "format": fmt, "path": str(parent / f"{_PREFIX}{stem}.{fmt}"),
            "records": list(members), "combined": combined,
            "category": members[0]["category"],
        })

    for record in records:
        category = record["category"]
        if (category == "Solid") != (fmt in ("stl", "step")):
            skipped.append({"record": record, "format": "", "reason":
                            "No compatible selected format for this geometry type."})
            continue
        categories[category].append(record)
        stem = (f"Track_{record['track_number']:02d}_Centreline"
                if category == "Engraving" else "Track_Template_Compound")
        add(stem, (record,))
    for category, members in categories.items():
        if members and fmt != "stl":
            add(_COMBINED[category], members, combined=True)

    expected = {"dxf": 5, "svg": 5, "stl": 1, "step": 2}[fmt]
    paths = {task["path"] for task in tasks}
    if len(tasks) != expected or len(paths) != expected:
        raise ValueError("The SET-001 output inventory differs from the reviewed plan.")
    csv_path = str(parent / (_PREFIX + "Export_Manifest.csv")) if config["create_manifest"] else ""
    return {"tasks": tasks, "skipped": skipped, "manifest_path": csv_path,
            "reserved_paths": paths | ({csv_path} if csv_path else set())}


def _csv_rows(results, skipped, set_id, *_disabled_options):
    """Supply the original CSV columns for the supported plain-line records."""
    timestamp = datetime.now().astimezone().isoformat(timespec="seconds")

    def row(record, fmt, path, status, error):
        return {
            # The existing column reports the source's recorded generator.
            "Macro version": record["source_version"],
            "Export date and time": timestamp, "Template-set identifier": set_id,
            "Generated object name": record["source_name"],
            "Generated object role": record["role"],
            "Track number": record["track_number"] or "",
            "Travel-order number": record.get("travel_order_number") or "",
            "Export format": fmt.upper(), "Export filename": Path(path).name,
            "Full export path": path,
            "Template thickness": (f"{record['template_thickness']:.3f}"
                                   if record["role"] == "Template" else ""),
            "Export status": status, "Error message": error,
        }

    rows = [row(record, item["task"]["format"], item["task"]["path"],
                "Success" if item["success"] else "Failure", item["error"])
            for item in results for record in item["task"]["records"]]
    rows.extend(row(item["record"], item["format"], "", "Skipped", item["reason"])
                for item in skipped)
    return rows


def _report_skipped(item):
    message = f"{item['record']['source_label']}: {item['reason']}"
    return message, message


def _report_failed(item):
    message = f"{Path(item['task']['path']).name}: {item['error']}"
    return message, message


def _file_identity(path):
    if path.resolve(strict=True) != path or not path.is_file():
        raise ValueError(f"Missing or indirect exporter source: {path.name}")
    with path.open("rb") as content:
        return {"bytes": path.stat().st_size,
                "sha256": file_digest(content, "sha256").hexdigest()}


def _addon_sources(root):
    manifest_file = root / "development-addon-manifest.json"
    sources = {manifest_file.name: _file_identity(manifest_file)["sha256"]}
    manifest = json.loads(manifest_file.read_bytes())
    if (manifest.get("schema_version") != 1
            or not re.fullmatch(r"[0-9a-f]{40}", manifest.get("source_commit", ""))
            or not isinstance(manifest.get("files"), dict)):
        raise ValueError("The installed Addon manifest is invalid.")
    # Refuse an omitted or extra source instead of trusting a partial manifest.
    members = {p.relative_to(root).as_posix() for p in (root / "tracktemplate").rglob("*.py")}
    members.update(name for name in _COMPANION_FILES if (root / name).exists())
    if (members != manifest["files"].keys() or not {
        "tracktemplate/__init__.py", "tracktemplate/freecad_composition.py",
        "tracktemplate/adapters/freecad/set001_export.py",
        "freecad/tracktemplate_dev/init_gui.py",
    } <= members):
        raise ValueError("Installed Addon sources differ from their manifest.")
    for name, entry in manifest["files"].items():
        actual = _file_identity(root / name)
        if actual != {key: entry.get(key) for key in actual}:
            raise ValueError(f"Installed Addon file differs from its manifest: {name}")
        sources[name] = actual["sha256"]
    return [{"path": name, "sha256": sources[name]} for name in sorted(sources)]


def _host_sources(fmt):
    runtime = runtime_record()
    freecad = runtime.get("freecad", {})
    if (freecad.get("available") is not True or not freecad.get("version_info")
            or any(freecad.get(key) in (None, "", "unknown", "unavailable") for key in (
                "opencascade_version", "qt_binding", "qt_version",
                "pyside_version", "coin_version",
            ))):
        raise ValueError("FreeCAD exporter runtime identity is incomplete.")
    exporters = []
    selected_exporter = CORE_EXPORTER_MODULES[fmt]
    for name in sorted({"FreeCAD", "Part", selected_exporter}):
        module = import_module(name)
        if name == selected_exporter and not callable(getattr(module, "export", None)):
            raise ValueError(f"The {fmt.upper()} exporter is unavailable.")
        filename = getattr(module, "__file__", None)
        if (name == "FreeCAD" and filename is None
                and getattr(getattr(module, "__spec__", None), "origin", None) == "built-in"):
            continue
        if not filename:
            raise ValueError(f"Missing exporter source identity: {name}")
        path = Path(filename).absolute()
        exporters.append({"path": f"{name}:{path.name}", "sha256": _file_identity(path)["sha256"]})
    return runtime, exporters


def export_set001(document, source, fmt, directory, *, include_csv, verify_context):
    """Stage one format and its dependency manifest, then publish both together."""
    if fmt not in CORE_EXPORTER_MODULES or type(include_csv) is not bool:
        raise ValueError("Choose exactly one SET-001 export format.")
    if not isinstance(directory, str) or not Path(directory).is_absolute():
        raise ValueError("Select an existing output directory.")
    verify_context()
    source.verify_current()
    intent = dict(
        enabled=True, include_set_identifier=True, include_object_role=True,
        include_track_number=True, include_section_number=True,
        export_each_section=True, create_combined_files=True,
        current_template_set_only=True, create_manifest=include_csv,
        formats={key: key == fmt for key in CORE_EXPORTER_MODULES},
        selections=dict(track_template_compound_2d=True,
                        track_template_compound_3d=True, track_centrelines=True),
    )
    config = dict(intent, output_directory=directory, overwrite_existing=False,
                  open_output_directory=False)
    plan = prepare_core_export_plan(source.records, config, SET_ID, plan_export=_plan,
                                    dependency_manifest=True)
    expected = [{"path": Path(task["path"]).name, "format": fmt} for task in plan["tasks"]]
    if plan["manifest_path"]:
        expected.append({"path": Path(plan["manifest_path"]).name, "format": "csv"})
    runtime, exporters = _host_sources(fmt)
    inventory = {
        "canonical_input": {
            "scope": CORE_DEPENDENCY_SCOPE, "template_set_id": SET_ID,
            "length_unit": "mm", "angle_unit": "degree",
            "frame": "FreeCAD global XY; positive Z is template thickness",
            "configuration": source.configuration, "production_intent": intent,
            "production_admission_enabled": False,
        },
        "generator_version": DEVELOPMENT_CHECKPOINT,
        "generator_sources": _addon_sources(Path(__file__).resolve().parents[3]),
        "runtime": runtime, "exporters": exporters,
        "lineage": [{"identifier": name, "status": status,
                     "classifications": list(classes)} for name, status, classes in LINEAGE],
        "expected_artifacts": expected, "source_origin": source.generation_origin,
    }

    def build(artifacts):
        verify_context()
        source.verify_current()
        return build_core_dependency_manifest(inventory, artifacts, addon_export=True)

    # Refuse an invalid inventory before the existing command opens the stage.
    build_core_dependency_manifest(
        inventory, [dict(item, sha256="0" * 64) for item in expected], addon_export=True,
    )
    return run_atomic_core_layout_export(
        document, plan, config, SET_ID, {}, {}, {}, {},
        dispatch_export_task=CoreExportDocument(write_core_generated_export),
        build_manifest_rows=_csv_rows, write_export_manifest=write_core_export_csv,
        failed_export_report=_report_failed, skipped_export_report=_report_skipped,
        export_files_factory=CoreLayoutExportSetFiles,
        prepare_dependency_manifest=lambda *_: build,
    )
