"""Save and reopen a shared B8 preview in an authorised host."""

from hashlib import sha256
import math
from pathlib import Path

from tracktemplate.adapters.freecad.core_export_document import (
    _active_document,
    _cleanup,
    _preselection_snapshot,
    _same_registry,
    _selection_snapshot,
)
from tracktemplate.application import b8_crossing_source, b8_switch_source
from tracktemplate.application.rea_turnout_state import REA_INTENT_JSON_PROPERTY


GUIDES = ("ReferenceRails", "ReferenceTimbers")
CHAIRS_BY_GROUP = {"L1Heel": 8, "S1": 32, "L1": 2, "S1J": 2}
SOLID_COUNT = 818
READBACK_TOLERANCE = 1e-8
ARCHIVE_SOURCES = {"crossing": b8_crossing_source, "switch": b8_switch_source}


def _require(condition, message):
    if not condition:
        raise AssertionError(message)


def _inventory(document, receipt, archive_sources):
    orders = receipt["position_order"]
    layers = receipt["component_layers"]
    expected_groups = dict(CHAIRS_BY_GROUP)
    expected_solids = SOLID_COUNT
    contract = "tracktemplate.b8-heel-and-closure-preview.v1"
    if "crossing" in archive_sources:
        contract = "tracktemplate.b8-through-x5-preview.v1"
    if "switch" in archive_sources:
        contract = "tracktemplate.b8-switch-through-x5-preview.v1"
    for family, source in archive_sources.items():
        expected_groups[family.capitalize()] = len(source.CHAIR_LAYERS)
        expected_solids += source.SOLID_COUNT
    positions = [position for group in orders.values() for position in group]
    placed = [row["position_id"] for row in receipt["placements"]]
    _require(
        receipt["contract_id"] == contract
        and {name: len(order) for name, order in orders.items()}
        == expected_groups
        and set(layers) == set(CHAIRS_BY_GROUP)
        and set(receipt).intersection(ARCHIVE_SOURCES) == set(archive_sources)
        and receipt["chair_count"] == len(positions) == len(set(positions))
        and placed == positions
        and receipt["solid_count"] == expected_solids
        and tuple(receipt["guide_layers"]) == GUIDES,
        "Unexpected combined B8 receipt.",
    )
    occurrences = {
        name: count
        for group, count in CHAIRS_BY_GROUP.items()
        for name in layers[group].values()
    }
    archive_layers = {}
    for family, source in archive_sources.items():
        group = _archive_layers(receipt, family, source)
        _require(archive_layers.keys().isdisjoint(group),
                 "Duplicate B8 archive layers.")
        archive_layers.update((name, (family, row))
                              for name, row in group.items())
    objects = {obj.Name: obj for obj in document.Objects}
    _require(
        len(occurrences) == sum(len(group) for group in layers.values())
        and len(objects) == len(document.Objects)
        and len(objects) == len(GUIDES) + len(occurrences) + len(archive_layers)
        and set(objects) == {*GUIDES, *occurrences, *archive_layers},
        "Unexpected combined B8 document inventory.",
    )
    for name, obj in objects.items():
        shape = obj.Shape
        _require(
            obj.TypeId == "Part::Feature" and not shape.isNull()
            and shape.isValid(),
            f"Invalid B8 shape at {name}.",
        )
        if name in GUIDES:
            _require(shape.Edges and not (shape.Faces or shape.Solids),
                     f"Expected only guide edges at {name}.")
        elif name in archive_layers:
            family, layer = archive_layers[name]
            label = "B8 reference - " + layer["archive_label"]
            _require(
                shape.ShapeType == "Compound"
                and len(shape.Solids) == layer["solid_count"]
                and obj.Label == label
                and shape.Orientation == layer["orientation"]
                and _placement_error(layer["placement_matrix"],
                                     obj.Placement.toMatrix().A)
                <= READBACK_TOLERANCE,
                f"Unexpected {family} chair at {name}.",
            )
        else:
            children = shape.childShapes()
            _require(
                shape.ShapeType == "Compound"
                and len(children) == occurrences[name]
                and all(child.Solids for child in children),
                f"Unexpected chair occurrences at {name}.",
            )
    _require(sum(len(obj.Shape.Solids) for obj in objects.values())
             == expected_solids, "Unexpected B8 solid inventory.")
    return objects


def _archive_layers(receipt, family, source):
    manifest = receipt[family]
    layers = manifest["layers"]
    gap = manifest["minimum_longitudinal_gap_mm"]
    _require(manifest["model_sha256"] == source.MODEL_SHA256
             and manifest["fit_evidence_sha256"] == source.FIT_EVIDENCE_SHA256
             and tuple(layers) == tuple(name for name, _, _ in source.CHAIR_LAYERS)
             and math.isfinite(gap) and gap > 0.0,
             f"Unexpected B8 {family} source, layers or clearance.")
    positions = receipt["position_order"][family.capitalize()]
    for (name, label, count), position in zip(
        source.CHAIR_LAYERS, positions, strict=True,
    ):
        layer = layers[name]
        _require(layer["position_id"] == position
                 and layer["archive_label"] == label
                 and layer["solid_count"] == count
                 and _placement_error(layer["placement_matrix"],
                                      source.SOURCE_PLACEMENT_MATRIX)
                 <= READBACK_TOLERANCE,
                 f"Unexpected B8 {family} manifest at {name}.")
    return layers


def _placement_error(original_matrix, restored_matrix):
    return max(
        abs(a - b) if math.isfinite(a) and math.isfinite(b) else math.inf
        for a, b in zip(original_matrix, restored_matrix, strict=True)
    )


def _points(shape):
    return tuple(tuple(vertex.Point) for vertex in shape.Vertexes)


def _geometry_error(original, restored, name, *, guide=False):
    placement = _placement_error(
        original.Placement.toMatrix().A, restored.Placement.toMatrix().A,
    )
    _require(
        original.Orientation == restored.Orientation
        and original.ShapeType == restored.ShapeType
        and placement <= READBACK_TOLERANCE,
        f"B8 shape placement or type changed at {name}.",
    )
    if original.exportBrepToString() == restored.exportBrepToString():
        return 0.0

    # Deserialised shapes have new native identities. Check their geometry
    # and locations when the serialised B-rep representations differ.
    if guide:
        _require(len(original.Edges) == len(restored.Edges),
                 f"Guide edge count changed at {name}.")
        errors = []
        for left, right in zip(original.Edges, restored.Edges, strict=True):
            a, b = _points(left), _points(right)
            _require(len(a) == len(b) == 2,
                     f"Expected a guide segment at {name}.")
            errors.append(min(
                max(math.dist(p, q) for p, q in zip(a, order, strict=True))
                for order in (b, b[::-1])
            ))
        error = max(errors)
    elif original.ShapeType == "Compound":
        pairs = zip(original.childShapes(), restored.childShapes(),
                    strict=True)
        error = max(
            (_geometry_error(left, right, name) for left, right in pairs),
            default=0.0,
        )
    else:
        _require(original.ShapeType == "Solid" and restored.isClosed()
                 and restored.Volume > 0, f"Invalid solid at {name}.")
        for members, measure in (
            ("Solids", "Volume"), ("Faces", "Area"), ("Edges", "Length"),
        ):
            left = sorted(getattr(item, measure)
                          for item in getattr(original, members))
            right = sorted(getattr(item, measure)
                           for item in getattr(restored, members))
            _require(
                len(left) == len(right)
                and all(abs(a - b) <= READBACK_TOLERANCE
                        for a, b in zip(left, right, strict=True)),
                f"B8 solid geometry changed at {name}/{members}.",
            )
        a, b = _points(original), _points(restored)
        _require(a and len(a) == len(b), f"Vertex inventory changed at {name}.")
        error = max(
            max(min(math.dist(p, q) for q in other) for p in points)
            for points, other in ((a, b), (b, a))
        )
    _require(error <= READBACK_TOLERANCE, f"B8 geometry moved at {name}.")
    return error


def _new_target(path):
    _require(path.suffix.casefold() == ".fcstd" and path.parent.is_dir()
             and not path.exists() and not path.is_symlink(),
             "Choose a new FCStd file in the authorised evidence directory.")


def _digest(path):
    return sha256(path.read_bytes()).hexdigest()


def build_and_verify_b8_heel_and_closure(
    app, controller, entity_id, folder, destination, *, crossing_model=None,
    switch_model=None,
):
    """Build once, verify saved layers and restore the prior host state."""
    _require(switch_model is None or crossing_model is not None,
             "The B8 switch source requires the crossing source.")
    models = {"crossing": crossing_model, "switch": switch_model}
    archive_sources = {
        family: source for family, source in ARCHIVE_SOURCES.items()
        if models[family] is not None
    }
    options = {f"{family}_model": models[family] for family in archive_sources}
    path = Path(destination).absolute()
    _new_target(path)
    previous = dict(app.listDocuments())
    _require(all(not doc.FileName
                 or Path(doc.FileName).resolve() != path.resolve()
                 for doc in previous.values()),
             "The output path belongs to an open document.")
    active = _active_document(app)
    gui = None
    if app.GuiUp:
        import FreeCADGui as gui
    selection = _selection_snapshot(app, gui)
    preselection = _preselection_snapshot(app, gui)
    source = controller.document
    record, intent = controller._record(entity_id)
    payload = getattr(record, REA_INTENT_JSON_PROPERTY)
    signature = controller.workflow._snapshot(source, intent)[3]
    owned = None
    failure = None
    try:
        receipt = controller.preview_b8_heel_and_closure_chairs(
            entity_id, folder, **options,
        )
        name = receipt["document_name"]
        observed = dict(app.listDocuments())
        preview = observed.get(name)
        _require(name not in previous and preview is not None
                 and not preview.FileName, "The B8 preview is not owned.")
        owned = name, preview
        _require(_same_registry(observed, {**previous, name: preview}),
                 "The builder changed an unrelated document.")
        snapshots = {
            name: (obj.Label, tuple(obj.Placement.toMatrix().A),
                   obj.Shape.copy())
            for name, obj in _inventory(preview, receipt, archive_sources).items()
        }
        _new_target(path)
        preview.Label = path.stem
        preview.saveAs(str(path))
        _require(path.is_file() and path.stat().st_size > 0
                 and preview.Label == path.stem
                 and Path(preview.FileName).resolve() == path.resolve(),
                 "The B8 save did not produce the requested file.")
        digest = _digest(path)
        _require(app.listDocuments().get(name) is preview,
                 "The B8 preview ownership changed before close.")
        app.closeDocument(name)
        owned = None
        _require(_same_registry(dict(app.listDocuments()), previous),
                 "Closing the preview changed an unrelated document.")

        restored = app.openDocument(str(path))
        observed = dict(app.listDocuments())
        _require(restored is not None and restored.Name not in previous
                 and observed.get(restored.Name) is restored,
                 "The reopened B8 preview is not owned.")
        owned = restored.Name, restored
        _require(_same_registry(observed, {**previous, restored.Name: restored})
                 and restored.Label == path.stem
                 and Path(restored.FileName).resolve() == path.resolve(),
                 "Reopening the preview changed the host, path or label.")
        errors = {}
        restored_objects = _inventory(restored, receipt, archive_sources)
        for name, obj in restored_objects.items():
            label, pose, shape = snapshots[name]
            pose_error = _placement_error(pose, obj.Placement.toMatrix().A)
            _require(obj.Label == label and pose_error <= READBACK_TOLERANCE,
                     f"B8 object identity or pose changed at {name}.")
            errors[name] = _geometry_error(
                shape, obj.Shape, name, guide=name in GUIDES,
            )
    except BaseException as error:
        failure = error
        raise
    finally:
        messages, interruption = _cleanup(
            app, gui, owned, previous, active, selection, preselection,
        )
        if failure is not None and messages:
            failure.add_note("B8 readback cleanup: " + "; ".join(messages))
        elif failure is None:
            if interruption is not None:
                raise interruption
            _require(not messages, "B8 readback cleanup: " + "; ".join(messages))

    current, current_intent = controller._record(entity_id)
    _require(current is record and current_intent == intent
             and getattr(current, REA_INTENT_JSON_PROPERTY) == payload
             and controller.workflow._snapshot(source, intent)[3] == signature,
             "The selected B8 source or host changed during readback.")
    _require(path.is_file() and _digest(path) == digest,
             "Readback changed the saved file.")
    result = {
        "file": path.name,
        "sha256": digest,
        "bytes": path.stat().st_size,
        "chair_count": receipt["chair_count"],
        "solid_count": receipt["solid_count"],
        "guide_count": len(GUIDES),
        "object_count": len(snapshots),
        "source_model_sha256": receipt["source_model_sha256"],
        "source_signature": signature,
        "maximum_readback_error_mm": max(errors.values()),
        "readback_errors_mm": errors,
    }
    result.update((family, receipt[family]) for family in archive_sources)
    return result
