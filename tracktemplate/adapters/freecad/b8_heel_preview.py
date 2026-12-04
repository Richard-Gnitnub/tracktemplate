"""Show four reviewed heel chairs alongside matching Normal B8 guides."""

from math import dist, isfinite

import FreeCAD as App
import Part

from tracktemplate.adapters.freecad.chair_catalogue_preview import (
    _measure_shape,
    _same_presented_shape,
)
from tracktemplate.adapters.freecad.chair_reference_preview import (
    _materialise_preview,
)
from tracktemplate.application.b8_heel_source import (
    CHAIR_NAMES,
    GUIDE_NAMES,
    MODEL_SHA256,
    REVIEWED_TOE_CHAINAGE_MM,
    read_b8_heel_model,
)
from tracktemplate.domain.rea_turnout import (
    B8_NORMAL_RAIL_END_PROFILE,
    SOURCE_CONTEXT,
)


# The independently reviewed guide comparison used 1e-8 mm.
GUIDE_READBACK_MM = 1.0e-8
_CHAIR_SOLIDS = 33
_LAYER_SPECS = (
    (GUIDE_NAMES[0], "Rail guides", (0.55, 0.58, 0.62)),
    (GUIDE_NAMES[1], "Timber guides", (0.52, 0.44, 0.32)),
    (CHAIR_NAMES[0], "S9 3P main side", (0.66, 0.71, 0.75)),
    (CHAIR_NAMES[1], "S9 3P turnout side", (0.66, 0.71, 0.75)),
    (CHAIR_NAMES[2], "S10 4P main side", (0.66, 0.71, 0.75)),
    (CHAIR_NAMES[3], "S10 4P turnout side", (0.66, 0.71, 0.75)),
)


def _require_reviewed_road(road):
    profile = road.get("rail_end_profile") or {}
    source = road.get("source_specification") or {}
    dimensions = road.get("dimensions") or {}
    if not (
        profile.get("profile_id") == B8_NORMAL_RAIL_END_PROFILE
        and road.get("handing") == "Left-hand"
        and road.get("orientation") == "Facing in host travel direction"
        and road.get("toe_chainage") == REVIEWED_TOE_CHAINAGE_MM
        and road.get("exit_sleeper_profile") is None
        and source.get("switch_size") == "B"
        and source.get("crossing_ratio") == 8.0
        and source.get("source_context") == SOURCE_CONTEXT
        and dimensions.get("gauge") == 16.5
        and dimensions.get("flangeway") == 1.0
        and dimensions.get("model_scale") == 76.2
    ):
        raise ValueError("Select the reviewed straight left-hand Normal B8.")


def _point(point):
    coordinates = point.x, point.y, point.z
    if not all(isfinite(value) for value in coordinates):
        raise ValueError("B8 guide coordinates must be finite.")
    return coordinates


def _guide(rows):
    return Part.makeCompound([
        Part.makePolygon([
            App.Vector(*_point(point)) for point in row["points"]
        ])
        for row in rows
    ])


def _verify_guide(actual, expected):
    actual_edges, expected_edges = actual.Edges, expected.Edges
    if (actual.isNull() or actual.Faces or actual.Solids or not actual_edges
            or len(actual_edges) != len(expected_edges)):
        raise ValueError(
            "Rail or timber guide geometry differs from the B8 file.",
        )
    for actual_edge, expected_edge in zip(actual_edges, expected_edges):
        actual_points = [_point(item.Point) for item in actual_edge.Vertexes]
        expected_points = [
            _point(item.Point) for item in expected_edge.Vertexes
        ]
        if len(actual_points) != 2 or len(expected_points) != 2:
            raise ValueError("The B8 guide must contain line segments.")
        error = min(
            max(dist(a, b) for a, b in zip(actual_points, order))
            for order in (expected_points, expected_points[::-1])
        )
        if error > GUIDE_READBACK_MM:
            raise ValueError(
                "Rail or timber guide position differs from the B8 file.",
            )


def _verify_chair(shape):
    if _measure_shape(shape, full_check=True)["solid_count"] != _CHAIR_SOLIDS:
        raise ValueError("Each B8 heel chair must retain 33 closed solids.")


def create_b8_heel_preview(model_path, road, verify_source):
    """Make a detached preview after the selected road matches the donor."""
    if not callable(verify_source):
        raise TypeError("B8 heel preview requires live source verification.")
    _require_reviewed_road(road)
    members = read_b8_heel_model(model_path)
    receipt = {"coverage_summary": "S9–S10", "model_sha256": MODEL_SHA256}

    def prepare_layers():
        layers = []
        for name, _label, _colour in _LAYER_SPECS:
            shape = Part.Shape()
            shape.importBrepFromString(members[name])
            layers.append(shape)
        for guide, kind in zip(layers[:2], ("rails", "timbers")):
            _verify_guide(guide, _guide(road[kind]))
        for chair in layers[2:]:
            _verify_chair(chair)
        result = {
            "source_receipt": receipt,
            "project_status": "reference-only",
            "intended_uses": ["private-development"],
            "production_geometry_authorized": False,
            "chair_count": len(CHAIR_NAMES),
            "solid_count": len(CHAIR_NAMES) * _CHAIR_SOLIDS,
            "layer_count": len(layers),
        }

        def verify_layers(stored):
            if len(stored) != len(layers) or any(
                not _same_presented_shape(actual, original)
                for actual, original in zip(stored, layers)
            ):
                raise ValueError(
                    "The preview changed a B8 shape or placement.",
                )
            for guide, original in zip(stored[:2], layers[:2]):
                _verify_guide(guide, original)
            for chair in stored[2:]:
                _verify_chair(chair)

        return layers, result, verify_layers

    return _materialise_preview(
        "B8Heel", receipt, _LAYER_SPECS, prepare_layers, verify_source,
        title_suffix="chair preview", label_prefix="B8",
    )
