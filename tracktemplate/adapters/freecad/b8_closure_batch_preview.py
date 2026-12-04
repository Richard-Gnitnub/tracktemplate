"""Show the B8 closure chairs from T2 through T10 in one document."""

import math

import FreeCAD as App
import Part

from tracktemplate.adapters.freecad.b8_heel_preview import _guide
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
from tracktemplate.application.b8_closure_batch_source import (
    S1_MODEL_SHA256,
    S1J_CONTEXT,
    S1J_MODEL_SHA256,
    S1J_RUN,
    read_b8_closure_batch_models,
)
from tracktemplate.application.b8_l1_source import (
    L1_CONTEXT,
    L1_MODEL_SHA256,
    L1_RUN,
)
from tracktemplate.domain.single_rail_placement import (
    SingleRailPlacement,
    prepare_single_rail_placements,
)


_SOURCES = (
    ("S1", S1_MODEL_SHA256, _S1_SOURCE_NAMES, L1_RUN, L1_CONTEXT),
    ("L1", L1_MODEL_SHA256, _L1_SOURCE_NAMES, L1_RUN, L1_CONTEXT),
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
    if not callable(verify_source):
        raise TypeError("B8 closure preview requires live source verification.")
    placements = _closure_placements(placements)
    models = read_b8_closure_batch_models(model_directory)
    context = (_guide(road["rails"]), _guide(road["timbers"]))
    cutter = _key_cutter(models[-1])
    receipt = {"coverage_summary": "T2–T10"}
    layer_specs = list(_CONTEXT_SPECS)
    component_layers = {}
    selections = []

    def derive_key(component, shape, measured):
        return _relieve_key(component, shape, measured, cutter)

    for model, source in zip(models, _SOURCES, strict=True):
        family, digest, names, run, source_context = source
        group = tuple(item for item in placements if item.family == family)
        _, specs, prepare = _prepare_catalogue_family(
            model.catalogue_path, group, None, receipt,
            family=family, placement_type=SingleRailPlacement,
            model_sha256=digest, source_names=names, run=run,
            source_context=source_context, prepared_selection=model,
            source_handing="LH", verify_rigid_reuse=True,
            derive_component=derive_key,
        )
        layer_ids = {name: f"{family}_{name}" for name, _, _ in specs}
        layer_specs.extend((layer_ids[name], title, colour)
                           for name, title, colour in specs)
        component_layers[family] = layer_ids
        selections.append((family, prepare))

    def prepare_preview():
        guides = _context_layers(context)
        layers = list(guides)
        verifiers = []
        placed_rows = []
        position_order = {}
        key_relief = {}
        solid_count = 0
        for family, prepare in selections:
            shapes, result, verify = prepare()
            first = len(layers)
            layers.extend(shapes)
            verifiers.append((slice(first, len(layers)), verify))
            rows = result["placements"]
            placed_rows.extend(dict(row, family=family) for row in rows)
            position_order[family] = tuple(row["position_id"] for row in rows)
            key = "key" if family == "S1J" else "Part_02"
            if set(result["derived_components"]) != {key}:
                raise ValueError("The B8 relief must change one key per family.")
            key_relief[family] = result["derived_components"][key]
            solid_count += result["solid_count"]
        if solid_count != 634:
            raise ValueError("The B8 closure must contain 634 chair solids.")

        def verify_layers(stored):
            if (len(stored) != len(layers)
                    or any(not _same_presented_shape(a, b)
                           for a, b in zip(stored[:2], guides, strict=True))):
                raise ValueError("The copied B8 guide layers changed.")
            for indices, verify in verifiers:
                verify(stored[indices])

        result = {
            "contract_id": "tracktemplate.b8-closure-batch-preview.v1",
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
        return tuple(layers), result, verify_layers

    def verify_inputs():
        verify_source()
        if read_b8_closure_batch_models(model_directory) != models:
            raise ValueError("The reviewed B8 models changed during preview.")

    return _materialise_preview(
        "B8ClosureBatch", receipt, tuple(layer_specs), prepare_preview,
        verify_inputs, title_suffix="chair preview", label_prefix="B8",
    )
