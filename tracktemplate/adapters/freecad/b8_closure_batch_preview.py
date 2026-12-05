"""Show the reviewed B8 chair groups in one reference document."""

from io import BytesIO
import math
from zipfile import ZipFile

import FreeCAD as App
import Part

from tracktemplate.adapters.freecad.b8_crossing_preview import (
    _layer_specs,
    _prepare_crossing_layers,
    _prepare_switch_layers,
)
from tracktemplate.adapters.freecad.b8_heel_closure_preview import (
    _heel_closure_placements,
)
from tracktemplate.adapters.freecad.b8_heel_preview import (
    _guide,
    _require_reviewed_road,
)
from tracktemplate.adapters.freecad.chair_catalogue_placement_preview import (
    _CONTEXT_SPECS,
    _L1_SOURCE_NAMES,
    _S1_SOURCE_NAMES,
    _S1J_SOURCE_NAMES,
    _prepare_catalogue_family,
)
from tracktemplate.adapters.freecad.chair_catalogue_preview import (
    _PLACEMENT_SERIALISATION_ROUNDOFF,
    _import_component,
    _same_presented_shape,
)
from tracktemplate.adapters.freecad.chair_reference_preview import (
    _context_layers,
    _materialise_preview,
)
from tracktemplate.adapters.freecad.chair_seat_exact import (
    NUMERICAL_LENGTH_TOLERANCE_MM,
)
from tracktemplate.application import (
    b8_checkpoint_source,
    b8_crossing_source,
    b8_switch_source,
)
from tracktemplate.application.b8_closure_batch_source import (
    S1_MODEL_SHA256,
    S1J_CONTEXT,
    S1J_MODEL_SHA256,
    S1J_RUN,
    read_b8_closure_batch_models,
)
from tracktemplate.application.b8_crossing_source import read_b8_crossing_model
from tracktemplate.application.b8_l1_source import (
    L1_CONTEXT,
    L1_MODEL_SHA256,
    L1_RUN,
)
from tracktemplate.application.b8_switch_source import (
    read_b8_switch_model,
    verify_b8_switch_model,
)
from tracktemplate.domain.single_rail_placement import (
    SingleRailPlacement,
    prepare_single_rail_placements,
)


_L1_SOURCE = ("L1", L1_MODEL_SHA256, _L1_SOURCE_NAMES, L1_RUN, L1_CONTEXT)
_SOURCES = (
    ("S1", S1_MODEL_SHA256, _S1_SOURCE_NAMES, L1_RUN, L1_CONTEXT),
    _L1_SOURCE,
    ("S1J", S1J_MODEL_SHA256, _S1J_SOURCE_NAMES, S1J_RUN, S1J_CONTEXT),
)
_RAIL_SLUGS = (
    "main-side-stock-rail", "curved-switch-and-closure-rail",
    "straight-switch-and-closure-rail", "turnout-side-stock-rail",
)
# The reviewed continuous bound at the rail-facing key edge is
# 0.008660573859106069 mm across this Normal B8 closure.
_KEY_RELIEF_MM = 0.00867
_MAX_KEY_REMOVAL_MM3 = 0.01821
_KEY_JAW_INTERFACE_Y_MM = 0.8625


def _closure_placements(placements):
    placements = prepare_single_rail_placements(placements)
    entity_id, _, _ = placements[0].timber_id.rpartition(":timber:")
    expected = {}
    for number in range(2, 11):
        for rail, slug in enumerate(_RAIL_SLUGS, 1):
            family = "S1"
            if rail in (2, 3):
                family = {2: "L1", 10: "S1J"}.get(number, "S1")
            identity = (f"{entity_id}:chair:t{number}:{slug}",
                        f"{entity_id}:rail:{slug}",
                        f"{entity_id}:timber:T{number}")
            expected[identity] = family
    actual = {
        (item.position_id, item.rail_id, item.timber_id): item.family
        for item in placements
    }
    if not entity_id or actual != expected:
        raise ValueError("The B8 preview requires the 36 T2–T10 chair positions.")
    if any(frame.origin_mm[2] != 0 for item in placements
           for frame in (item, *item.fixing_frames)):
        raise ValueError("The B8 preview requires flat chair frames.")
    return placements


def _key_cutter(model):
    display_rail, = (component for component in model.components
                     if component.name == "display_rail")
    rail, _metrics = _import_component(display_rail)
    cutter = Part.Shape(rail)
    cutter.translate(App.Vector(0, _KEY_RELIEF_MM, 0))
    return cutter


def _positive_volume(shape):
    volume = 0.0 if shape.isNull() else shape.Volume
    if not math.isfinite(volume) or volume < 0:
        raise ValueError("B8 key relief has an invalid volume.")
    return volume


def _relieve_key(component, source, measured, cutter):
    if component.name not in ("Part_02", "key"):
        return source, None
    before = source.BoundBox
    cut_bounds = cutter.BoundBox
    if not (cut_bounds.XMin < before.XMin < before.XMax < cut_bounds.XMax
            and cut_bounds.YMax < _KEY_JAW_INTERFACE_Y_MM
            and _KEY_JAW_INTERFACE_Y_MM < before.YMax):
        raise ValueError("B8 key relief exceeds the retained key interface.")
    intersection = _positive_volume(source.common(cutter))
    retained = source.cut(cutter)
    if retained.ShapeType != "Solid":
        if not retained.isValid() or len(retained.Solids) != 1:
            raise ValueError("B8 key relief fragmented the key.")
        retained, = retained.Solids
    original_matrix = measured["placement_matrix"]
    observed_matrix = tuple(retained.Placement.toMatrix().A)
    if (retained.Orientation != measured["orientation"]
            or not all(map(math.isfinite, observed_matrix))
            or max(abs(actual - expected) for actual, expected in zip(
                observed_matrix, original_matrix, strict=True,
            )) > _PLACEMENT_SERIALISATION_ROUNDOFF):
        raise ValueError("B8 key relief changed the key frame.")
    original_volume = measured["volume_mm3"]
    retained_volume = _positive_volume(retained)
    removed = original_volume - retained_volume
    budget = measured["area_mm2"] * NUMERICAL_LENGTH_TOLERANCE_MM
    if (not 0 < removed <= _MAX_KEY_REMOVAL_MM3
            or retained_volume <= 0
            or abs(removed - intersection) > budget
            or _positive_volume(retained.common(cutter)) > budget
            or _positive_volume(retained.cut(source)) > budget):
        raise ValueError("B8 key relief differs from the reviewed material cut.")
    return retained, {
        "source_name": component.name,
        "local_outward_relief_mm": _KEY_RELIEF_MM,
        "cutter_model_sha256": S1J_MODEL_SHA256,
        "cutter_component": "display_rail",
        "cutter_maximum_local_y_mm": cut_bounds.YMax,
        "original_volume_mm3": original_volume,
        "retained_volume_mm3": retained_volume,
        "removed_volume_mm3": removed,
        "cutter_intersection_mm3": intersection,
        "removed_volume_limit_mm3": _MAX_KEY_REMOVAL_MM3,
    }


def create_b8_closure_batch_preview(
    model_directory, road, placements, verify_source,
):
    """Place the exact retained S1, L1 and S1J models in one preview."""
    return _create_b8_closure_preview(
        model_directory, road, placements, verify_source,
    )


def create_b8_heel_and_closure_preview(
    model_directory, road, heel_placements, closure_placements, verify_source,
    *, crossing_model=None, switch_model=None,
):
    """Place the heel and closure groups, with optional crossing and switch."""
    if not callable(verify_source):
        raise TypeError(
            "B8 closure preview requires live source verification."
        )
    return _create_b8_closure_preview(
        model_directory, road, closure_placements, verify_source,
        heel_placements=_heel_closure_placements(heel_placements),
        crossing_model=crossing_model, switch_model=switch_model,
    )


def create_b8_crossing_tail_preview(checkpoint_model, tail_directory,
                                   model_directory):
    """Extend the verified B8 checkpoint with the reviewed crossing tail."""
    from tracktemplate.adapters.freecad.b8_crossing_tail_preview import (
        prepare_b8_crossing_tail,
    )
    from tracktemplate.application.b8_crossing_tail_source import (
        chair_layers, read_b8_crossing_tail, verify_b8_crossing_tail,
    )

    archive, checkpoint_specs = b8_checkpoint_source.read_b8_checkpoint(
        checkpoint_model,
    )
    tail = read_b8_crossing_tail(tail_directory)
    models = read_b8_closure_batch_models(model_directory)
    guide_names = tuple(name for name, _count in b8_checkpoint_source.GUIDE_EDGES)
    tail_specs = _layer_specs(chair_layers())
    if not {name for name, _, _ in checkpoint_specs}.isdisjoint(
        name for name, _, _ in tail_specs
    ):
        raise ValueError("B8 crossing layers duplicate checkpoint layers.")

    def prepare():
        checkpoint_shapes = _checkpoint_shapes(archive, checkpoint_specs)
        extra, positions, manifest, verify_tail = prepare_b8_crossing_tail(
            tail, models, "B8",
        )
        if len(positions) != 14 or len(extra) != len(tail_specs):
            raise ValueError("The crossing tail must contain 14 chair positions.")
        shapes, gap, verify_layers = _combine_checkpoint_layers(
            checkpoint_specs, checkpoint_shapes, extra, verify_tail,
        )
        if sum(len(shape.Solids) for shape in shapes) != 2178:
            raise ValueError("The extended B8 must contain 2178 solids.")

        return shapes, {
            "contract_id": "tracktemplate.b8-through-x9-preview.v1",
            "chair_count": b8_checkpoint_source.CHAIR_COUNT + len(positions),
            "solid_count": 2178,
            "guide_layers": guide_names,
            "checkpoint_model_sha256": b8_checkpoint_source.MODEL_SHA256,
            "minimum_longitudinal_gap_mm": gap,
            "tail": manifest,
            "project_status": "reference-only",
            "production_geometry_authorized": False,
        }, verify_layers

    def verify_inputs():
        b8_checkpoint_source.verify_b8_checkpoint(checkpoint_model)
        verify_b8_crossing_tail(tail_directory)
        if read_b8_closure_batch_models(model_directory) != models:
            raise ValueError("The reviewed B8 chair catalogue inputs changed.")

    return _materialise_preview(
        "B8ThroughX9", {"coverage_summary": "S1–S11, T1–T10 and X1–X9"},
        checkpoint_specs + tail_specs, prepare, verify_inputs,
        title_suffix="chair preview", label_prefix="B8",
    )


def create_b8_switch_front_preview(checkpoint_model, fit_directory,
                                   model_directory):
    """Add both switch-front stock-rail pairs to the exact through-X9 B8."""
    from tracktemplate.adapters.freecad.b8_crossing_tail_preview import (
        prepare_b8_switch_front,
    )
    from tracktemplate.application import b8_switch_front_source as front_source

    archive, checkpoint_specs = b8_checkpoint_source.read_b8_through_x9_checkpoint(
        checkpoint_model,
    )
    poses = front_source.read_b8_switch_front(fit_directory)
    models = read_b8_closure_batch_models(model_directory)
    guide_names = tuple(name for name, _count in b8_checkpoint_source.GUIDE_EDGES)
    specifications = _layer_specs(front_source.CHAIR_LAYERS)
    if not {name for name, _, _ in checkpoint_specs}.isdisjoint(
        name for name, _, _ in specifications
    ):
        raise ValueError("B8 switch-front layers duplicate checkpoint layers.")

    def prepare():
        checkpoint_shapes = _checkpoint_shapes(
            archive, checkpoint_specs, b8_checkpoint_source.THROUGH_X9_SOLID_COUNT,
        )
        extra, positions, manifest, verify_front = prepare_b8_switch_front(poses, models)
        if len(positions) != len(specifications) or len(extra) != len(specifications):
            raise ValueError("The B8 switch front must contain four chair positions.")
        shapes, gap, verify_layers = _combine_checkpoint_layers(
            checkpoint_specs, checkpoint_shapes, extra, verify_front, at_front=True,
        )
        solid_count = (b8_checkpoint_source.THROUGH_X9_SOLID_COUNT
                       + front_source.SOLID_COUNT)
        if sum(len(shape.Solids) for shape in shapes) != solid_count:
            raise ValueError("The full B8 chair preview solid count changed.")
        return shapes, {
            "contract_id": "tracktemplate.b8-switch-front-preview.v1",
            "chair_count": b8_checkpoint_source.THROUGH_X9_CHAIR_COUNT + len(positions),
            "solid_count": solid_count,
            "guide_layers": guide_names,
            "checkpoint_model_sha256": b8_checkpoint_source.THROUGH_X9_SHA256,
            "minimum_longitudinal_gap_mm": gap,
            "switch_front": manifest,
            "project_status": "reference-only",
            "production_geometry_authorized": False,
        }, verify_layers

    def verify_inputs():
        b8_checkpoint_source.verify_b8_through_x9_checkpoint(checkpoint_model)
        front_source.verify_b8_switch_front(fit_directory)
        if read_b8_closure_batch_models(model_directory) != models:
            raise ValueError("The reviewed B8 chair catalogue inputs changed.")

    return _materialise_preview(
        "B8SwitchFrontThroughX9", {"coverage_summary": "J1, J2, S1–S11, T1–T10 and X1–X9"},
        checkpoint_specs + specifications, prepare, verify_inputs,
        title_suffix="chair preview", label_prefix="B8",
    )


def _combine_checkpoint_layers(specs, checkpoint, extra, verify_extra, *, at_front=False):
    guide_edges = dict(b8_checkpoint_source.GUIDE_EDGES)
    chairs = tuple(shape for spec, shape in zip(specs, checkpoint, strict=True)
                   if spec[0] not in guide_edges)
    upstream, downstream = (extra, chairs) if at_front else (chairs, extra)
    gap = _longitudinal_gap(
        upstream, downstream, "B8 checkpoint and switch front overlap." if at_front
        else "B8 checkpoint and crossing tail overlap.",
    )
    shapes = checkpoint + extra

    def verify(stored):
        if (len(stored) != len(shapes)
                or any(not _same_presented_shape(a, b) for a, b in zip(
                    stored[:len(checkpoint)], checkpoint, strict=True,
                ))):
            raise ValueError("A copied B8 checkpoint shape or pose changed.")
        verify_extra(stored[len(checkpoint):])

    return shapes, gap, verify


def _checkpoint_shapes(archive, specs, solid_count=b8_checkpoint_source.SOLID_COUNT):
    """Load each checkpoint BRep once before the shared document transaction."""
    guide_edges = dict(b8_checkpoint_source.GUIDE_EDGES)
    shapes = []
    with ZipFile(BytesIO(archive)) as source:
        for name, _label, _colour in specs:
            shape = Part.Shape()
            shape.importBrepFromString(source.read(f"{name}.Shape.brp").decode("ascii"))
            if shape.isNull() or shape.ShapeType != "Compound":
                raise ValueError(f"Invalid B8 checkpoint shape at {name}.")
            if name in guide_edges and (
                len(shape.Edges) != guide_edges[name]
                or shape.Faces or shape.Solids
            ):
                raise ValueError(f"Invalid B8 checkpoint guide at {name}.")
            shapes.append(shape)
    if sum(len(shape.Solids) for shape in shapes) != solid_count:
        raise ValueError("The B8 checkpoint solid count changed.")
    return tuple(shapes)


def _create_b8_closure_preview(
    model_directory, road, placements, verify_source, *, heel_placements=None,
    crossing_model=None, switch_model=None,
):
    if not callable(verify_source):
        raise TypeError("B8 closure preview requires live source verification.")
    if switch_model is not None and crossing_model is None:
        raise ValueError("The B8 switch preview requires the crossing chairs.")
    placements = _closure_placements(placements)
    if heel_placements is None:
        receipt = {"coverage_summary": "T2–T10"}
        family_name = "B8ClosureBatch"
        contract_id = "tracktemplate.b8-closure-batch-preview.v1"
        expected_solids = 634
    else:
        heel_entity = heel_placements[0].timber_id.rpartition(":timber:")[0]
        closure_entity = placements[0].timber_id.rpartition(":timber:")[0]
        if heel_entity != closure_entity:
            raise ValueError("B8 chair groups must share one turnout.")
        receipt = {"coverage_summary": "S11 and T1–T10"}
        family_name = "B8HeelAndClosure"
        contract_id = "tracktemplate.b8-heel-and-closure-preview.v1"
        expected_solids = 818
    crossing_members = None
    if crossing_model is not None:
        if heel_placements is None:
            raise ValueError("The crossing preview requires the heel chairs.")
        _require_reviewed_road(road)
        verify_source()
        crossing_members = read_b8_crossing_model(crossing_model)
        receipt = {"coverage_summary": "S11, T1–T10 and X1–X5"}
        family_name = "B8ThroughX5"
        contract_id = "tracktemplate.b8-through-x5-preview.v1"
        expected_solids = 1344
    switch_members = None
    if switch_model is not None:
        switch_members = read_b8_switch_model(switch_model)
        receipt = {"coverage_summary": "S1–S11, T1–T10 and X1–X5"}
        family_name = "B8SwitchThroughX5"
        contract_id = "tracktemplate.b8-switch-through-x5-preview.v1"
        expected_solids = 1876
    models = read_b8_closure_batch_models(model_directory)
    context = (_guide(road["rails"]), _guide(road["timbers"]))
    cutter = _key_cutter(models[-1])
    layer_specs = list(_CONTEXT_SPECS)
    component_layers = {}
    selections = []

    def derive_key(component, shape, measured):
        return _relieve_key(component, shape, measured, cutter)

    def add_group(group_id, group, model, source, derive_component):
        family, digest, names, run, source_context = source
        has_relief = derive_component is not None
        _, specs, prepare = _prepare_catalogue_family(
            model.catalogue_path, group, None, receipt,
            family=family, placement_type=SingleRailPlacement,
            model_sha256=digest, source_names=names, run=run,
            source_context=source_context, prepared_selection=model,
            source_handing="LH", verify_rigid_reuse=has_relief,
            derive_component=derive_component,
        )
        layer_ids = {name: f"{group_id}_{name}" for name, _, _ in specs}
        layer_specs.extend((layer_ids[name], title, colour)
                           for name, title, colour in specs)
        component_layers[group_id] = layer_ids
        selections.append((group_id, family, prepare, has_relief))

    if heel_placements is not None:
        add_group("L1Heel", heel_placements, models[1], _L1_SOURCE, None)
    for model, source in zip(models, _SOURCES, strict=True):
        family = source[0]
        group = tuple(item for item in placements if item.family == family)
        add_group(family, group, model, source, derive_key)
    if crossing_members is not None:
        layer_specs.extend(_layer_specs(b8_crossing_source.CHAIR_LAYERS))
    if switch_members is not None:
        layer_specs.extend(_layer_specs(b8_switch_source.CHAIR_LAYERS))

    def prepare_preview():
        guides = _context_layers(context)
        crossing = None
        if crossing_members is not None:
            crossing = _prepare_crossing_layers(
                crossing_members, guides, closure_entity,
            )
        layers = list(guides)
        verifiers = []
        placed_rows = []
        position_order = {}
        key_relief = {}
        solid_count = 0
        for group_id, family, prepare, has_relief in selections:
            shapes, result, verify = prepare()
            first = len(layers)
            layers.extend(shapes)
            verifiers.append((slice(first, len(layers)), verify))
            rows = result["placements"]
            placed_rows.extend(dict(row, family=family) for row in rows)
            position_order[group_id] = tuple(
                row["position_id"] for row in rows
            )
            if has_relief:
                key = "key" if family == "S1J" else "Part_02"
                if set(result["derived_components"]) != {key}:
                    raise ValueError(
                        "The B8 relief must change one key per family."
                    )
                key_relief[group_id] = result["derived_components"][key]
            elif (result["solid_count"] != 184
                  or "derived_components" in result):
                raise ValueError(
                    "The B8 heel must retain its 184 uncut solids."
                )
            solid_count += result["solid_count"]
        closure_shapes = layers[len(guides):]
        if crossing is not None:
            shapes, rows, crossing_manifest, verify = crossing
            first = len(layers)
            crossing_manifest["minimum_longitudinal_gap_mm"] = (
                _longitudinal_gap(
                    closure_shapes, shapes,
                    "B8 crossing and closure chair groups overlap.",
                )
            )
            layers.extend(shapes)
            verifiers.append((slice(first, len(layers)), verify))
            placed_rows.extend(rows)
            position_order["Crossing"] = tuple(
                row["position_id"] for row in rows
            )
            solid_count += sum(
                row["solid_count"]
                for row in crossing_manifest["layers"].values()
            )
            if len(placed_rows) != 60:
                raise ValueError("The B8 preview must contain 60 positions.")
        if switch_members is not None:
            shapes, rows, switch_manifest, verify = _prepare_switch_layers(
                switch_members, crossing_members, closure_entity,
            )
            switch_manifest["minimum_longitudinal_gap_mm"] = _longitudinal_gap(
                shapes, closure_shapes,
                "B8 switch and closure chair groups overlap.",
            )
            first = len(layers)
            layers.extend(shapes)
            verifiers.append((slice(first, len(layers)), verify))
            placed_rows.extend(rows)
            position_order["Switch"] = tuple(row["position_id"] for row in rows)
            solid_count += sum(
                row["solid_count"] for row in switch_manifest["layers"].values()
            )
            if len(placed_rows) != 80:
                raise ValueError("The B8 preview must contain 80 positions.")
        if solid_count != expected_solids:
            raise ValueError(
                f"The B8 closure must contain {expected_solids} chair solids."
            )

        def verify_layers(stored):
            if (len(stored) != len(layers)
                    or any(not _same_presented_shape(a, b)
                           for a, b in zip(stored[:2], guides, strict=True))):
                raise ValueError("The copied B8 guide layers changed.")
            for indices, verify in verifiers:
                verify(stored[indices])

        result = {
            "contract_id": contract_id,
            "chair_count": len(placed_rows),
            "solid_count": solid_count,
            "component_layers": component_layers,
            "guide_layers": tuple(name for name, _, _ in _CONTEXT_SPECS),
            "position_order": position_order,
            "placements": placed_rows,
            "key_relief": key_relief,
            "source_model_sha256": {
                model.label: model.model_sha256 for model in models
            },
            "project_status": "reference-only",
            "production_geometry_authorized": False,
        }
        if crossing is not None:
            result["crossing"] = crossing_manifest
        if switch_members is not None:
            result["switch"] = switch_manifest
        return tuple(layers), result, verify_layers

    def verify_inputs():
        verify_source()
        if read_b8_closure_batch_models(model_directory) != models:
            raise ValueError("The reviewed B8 models changed during preview.")
        if (crossing_members is not None
                and read_b8_crossing_model(crossing_model) != crossing_members):
            raise ValueError("The reviewed B8 crossing model changed.")
        if switch_members is not None:
            verify_b8_switch_model(switch_model)

    return _materialise_preview(
        family_name, receipt, tuple(layer_specs), prepare_preview,
        verify_inputs, title_suffix="chair preview", label_prefix="B8",
    )


def _longitudinal_gap(upstream, downstream, overlap_message):
    ends = [shape.BoundBox.XMax for shape in upstream]
    starts = [shape.BoundBox.XMin for shape in downstream]
    if not all(map(math.isfinite, (*ends, *starts))):
        raise ValueError("B8 chair group bounds must be finite.")
    gap = min(starts) - max(ends)
    if not math.isfinite(gap) or gap <= 0:
        raise ValueError(overlap_message)
    return gap
