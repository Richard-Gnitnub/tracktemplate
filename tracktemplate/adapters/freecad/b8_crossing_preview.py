"""Keep reviewed B8 chair compounds in their saved positions."""

import math

import Part

from tracktemplate.adapters.freecad.b8_heel_preview import _verify_guide
from tracktemplate.adapters.freecad.chair_catalogue_preview import (
    _measure_shape,
    _PLACEMENT_SERIALISATION_ROUNDOFF,
    _same_presented_shape,
)
from tracktemplate.application import b8_crossing_source, b8_switch_source


def _layer_specs(source):
    return tuple((name, label, (0.66, 0.71, 0.75))
                 for name, label, _count in source.CHAIR_LAYERS)


CROSSING_LAYER_SPECS = _layer_specs(b8_crossing_source)
SWITCH_LAYER_SPECS = _layer_specs(b8_switch_source)


def _import_shape(source):
    shape = Part.Shape()
    shape.importBrepFromString(source)
    return shape


def _chair_measurements(shape, name, count, reference_pose):
    if shape.ShapeType != "Compound":
        raise ValueError(f"Expected the reviewed B8 compound at {name}.")
    measured = _measure_shape(shape)
    placement = measured["placement_matrix"]
    if (measured["solid_count"] != count or not all(map(math.isfinite, placement))
            or max(abs(a - b) for a, b in zip(
                placement, reference_pose, strict=True,
            )) > _PLACEMENT_SERIALISATION_ROUNDOFF):
        raise ValueError(f"Reviewed B8 solid count or pose differs at {name}.")
    return measured["orientation"], placement


def _prepare_crossing_layers(members, live_guides, entity_id):
    """Bind saved fit to the live guide shapes before loading chair solids."""
    guide_names = b8_crossing_source.GUIDE_NAMES
    for name, live in zip(guide_names, live_guides, strict=True):
        _verify_guide(_import_shape(members[name]), live)
    return _prepare_saved_layers(
        members, entity_id, b8_crossing_source, "Crossing",
    )


def _prepare_switch_layers(members, crossing_members, entity_id):
    """Keep the verified S1–S10 compounds in the matching guide frame."""
    # The crossing archive's identical guide members already match the road.
    if any(members[name] != crossing_members[name]
           for name in b8_switch_source.GUIDE_NAMES):
        raise ValueError("The saved B8 switch and crossing guides differ.")
    return _prepare_saved_layers(
        members, entity_id, b8_switch_source, "Switch",
        expected_orientation="Forward",
    )


def _prepare_saved_layers(
    members, entity_id, source, family, *, expected_orientation=None,
):
    shapes = []
    layers = {}
    placements = []
    for name, label, count in source.CHAIR_LAYERS:
        shape = _import_shape(members[name])
        orientation, pose = _chair_measurements(
            shape, name, count, source.SOURCE_PLACEMENT_MATRIX,
        )
        if (expected_orientation is not None
                and orientation != expected_orientation):
            raise ValueError(
                f"Reviewed B8 compound orientation differs at {name}."
            )
        position = f"{entity_id}:chair:{family.lower()}:{name}"
        shapes.append(shape)
        layers[name] = {
            "position_id": position,
            "archive_label": label,
            "solid_count": count,
            "orientation": orientation,
            "placement_matrix": pose,
        }
        placements.append({
            "position_id": position,
            "family": family,
            "layer_id": name,
        })

    def verify(stored):
        if len(stored) != len(shapes) or any(
            not _same_presented_shape(a, b)
            for a, b in zip(stored, shapes, strict=True)
        ):
            raise ValueError(
                f"The stored B8 {family.lower()} shape or pose changed."
            )

    return tuple(shapes), placements, {
        "model_sha256": source.MODEL_SHA256,
        "fit_evidence_sha256": source.FIT_EVIDENCE_SHA256,
        "layers": layers,
    }, verify
