"""Materialise the reviewed X6–X9 chairs within the saved B8 guide frame."""

import math

import FreeCAD as App
import Part

from tracktemplate.adapters.freecad.b8_crossing_preview import _chair_measurements
from tracktemplate.adapters.freecad.chair_catalogue_placement_preview import (
    _L1_SOURCE_NAMES,
    _S1_SOURCE_NAMES,
    _S1J_SOURCE_NAMES,
)
from tracktemplate.adapters.freecad.chair_catalogue_preview import (
    _PLACEMENT_SERIALISATION_ROUNDOFF,
    _import_component,
    _same_presented_shape,
)
from tracktemplate.adapters.freecad.chair_reference_preview import _host_placement
from tracktemplate.application import b8_crossing_tail_source as tail_source
from tracktemplate.application.b8_closure_batch_source import (
    S1J_MODEL_SHA256,
    S1_MODEL_SHA256,
)
from tracktemplate.application.b8_l1_source import L1_MODEL_SHA256
from tracktemplate.application.b8_switch_source import SOURCE_PLACEMENT_MATRIX
from tracktemplate.domain.chair_placement import S1Placement


_MODELS = (
    ("S1", S1_MODEL_SHA256, _S1_SOURCE_NAMES),
    ("L1", L1_MODEL_SHA256, _L1_SOURCE_NAMES),
    ("S1J", S1J_MODEL_SHA256, _S1J_SOURCE_NAMES),
)
# These are the existing faceted-reference identity and comparison bounds.
# They do not increase kernel tolerance or change railway fit acceptance.
_SOURCE_IDENTITY_MM = 1e-12
_SOURCE_COMPARISON_MM = 1e-7


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _source_models(models):
    prototypes = {}
    for model, (family, digest, names) in zip(models, _MODELS, strict=True):
        _require(model.label == family and model.model_sha256 == digest
                 and tuple(component.name for component in model.components)
                 == names, f"The reviewed tail donor differs for {family}.")
        components = []
        for component in model.components:
            if component.name == "display_rail":
                continue
            shape, _metrics = _import_component(component)
            components.append((component.name, shape))
        prototypes[family] = components
    return prototypes


def _frame(data, position, rail, timber):
    placement = S1Placement(
        position, rail, timber, data["origin_mm"], data["x_axis"], data["y_axis"],
    )
    _require(placement.origin_mm[2] == 0.0, "A B8 tail mount plane moved.")
    return _host_placement(placement)


def _placed_component(source, frame, name):
    shape = Part.Shape(source)
    expected = frame.multiply(source.Placement)
    shape.Placement = expected
    actual_matrix = shape.Placement.toMatrix().A
    expected_matrix = expected.toMatrix().A
    _require(shape.isPartner(source) and shape.Orientation == source.Orientation
             and all(map(math.isfinite, (*actual_matrix, *expected_matrix)))
             and max(abs(a - b) for a, b in zip(actual_matrix, expected_matrix,
                                               strict=True))
             <= _PLACEMENT_SERIALISATION_ROUNDOFF,
             f"The rigid B8 tail donor differs at {name}.")
    return shape


def _donor_parts(components, pose, position):
    timber, rail = position.rsplit(":", 2)[-2:]
    body = _frame(pose["body"], position, rail, timber)
    fixings = [_frame(data, position, rail, timber) for data in pose["fixings"]]
    fixing_names = ("SourceFixing",) + tuple(f"SourceFixing{index:03d}"
                                             for index in range(1, 4 * len(fixings)))
    fixing_frames = dict(zip(fixing_names,
                             (frame for frame in fixings for _ in range(4)),
                             strict=True))
    return [
        _placed_component(shape, fixing_frames.get(name, body), f"{position}/{name}")
        for name, shape in components
    ]


def _native_face(points, name):
    vectors = [App.Vector(*point) for point in points]
    polygons = [vectors]
    if len(vectors) == 4:
        normal = (vectors[1] - vectors[0]).cross(vectors[2] - vectors[0])
        _require(normal.Length > 0, f"Collinear B8 tail face at {name}.")
        residual = abs((vectors[3] - vectors[0]).dot(normal)) / normal.Length
        if residual > _SOURCE_IDENTITY_MM:
            polygons = [[vectors[0], vectors[1], vectors[2]],
                        [vectors[0], vectors[2], vectors[3]]]
    faces = [Part.Face(Part.makePolygon(loop + loop[:1])) for loop in polygons]
    _require(all(face.isValid() and face.Area > 0 for face in faces),
             f"Invalid B8 tail face at {name}.")
    return faces


def _source_vertices_agree(points, shape, name):
    actual = {(vertex.Point.x, vertex.Point.y, vertex.Point.z)
              for vertex in shape.Vertexes}
    _require(bool(actual) and all(math.isfinite(value)
                                  for point in actual for value in point),
             f"Invalid native B8 tail vertex at {name}.")
    if actual != points:
        deviation = max(
            max(min(math.dist(a, b) for b in right) for a in left)
            for left, right in ((points, actual), (actual, points))
        )
        _require(deviation <= _SOURCE_COMPARISON_MM,
                 f"Native B8 tail vertices differ at {name}.")


def _paired_component(polygons, label, *, base=False):
    # Match the original faceted native precedent. Equal-coordinate identity
    # only merges arithmetic roundoff. The source polygons remain the geometry.
    identities = {}
    faces = []
    for loop in polygons:
        points = []
        for point in loop:
            source = tuple(point)
            key = tuple(round(value / _SOURCE_IDENTITY_MM) for value in source)
            point = identities.setdefault(key, source)
            _require(math.dist(source, point) <= 2 * _SOURCE_IDENTITY_MM,
                     f"B8 tail source vertices fused at {label}.")
            points.append(point)
        _require((len(points) in (3, 4) or (base and len(points) == 32))
                 and len(set(points)) == len(points),
                 f"Unexpected B8 tail polygon at {label}.")
        faces.extend(_native_face(points, label))
    shell = Part.makeShell(faces)
    _require(shell.isClosed() and shell.isValid(),
             f"The B8 tail shell did not close at {label}.")
    shape = Part.makeSolid(shell)
    if shape.Volume < 0:
        shape.reverse()
    _require(shape.ShapeType == "Solid" and len(shape.Shells) == 1
             and shape.isClosed() and shape.isValid() and math.isfinite(shape.Volume)
             and shape.Volume > 0, f"Invalid native B8 tail solid at {label}.")
    shape.check(True)
    if base:
        _require(abs(shape.BoundBox.ZMin) <= _SOURCE_COMPARISON_MM,
                 f"B8 tail base moved off its timber at {label}.")
    _source_vertices_agree(set(identities.values()), shape, label)
    return shape


def _paired_parts(rows, position):
    return [
        _paired_component(row["faces"], f"{position}/{name}",
                          base=(name == "base-plinth"))
        for name, row in rows.items()
    ]


def _required_separation(shapes):
    bounds = []
    for shape in shapes:
        box = shape.BoundBox
        bounds.append(((box.XMin, box.XMax), (box.YMin, box.YMax),
                       (box.ZMin, box.ZMax)))
    distance = min(
        max(max(a[0] - b[1], b[0] - a[1])
            for a, b in zip(left, right, strict=True))
        for index, left in enumerate(bounds) for right in bounds[index + 1:]
    )
    _require(math.isfinite(distance) and distance > 0,
             "The B8 tail chair compounds lack positive box separation.")
    return distance


def prepare_b8_crossing_tail(tail, models, entity_id):
    """Return closed chair layers for the caller's verified B8 guide frame.

    The caller binds the exact live or retained guides before materialisation.
    These shapes carry the reviewed offline fit, with no extra placement,
    reflected geometry, relief or physical-fit acceptance.
    """
    poses, paired = tail
    return _prepare_chair_layers(
        tail_source.TAIL_ROWS, tail_source.chair_layers(), poses, paired, models,
        f"{entity_id}:chair:crossing-tail", tail_source.FIT_EVIDENCE_SHA256,
    )


def prepare_b8_switch_front(poses, models):
    """Return four unmodified donor chair layers at their reviewed poses."""
    from tracktemplate.application import b8_switch_front_source as front_source

    return _prepare_chair_layers(
        front_source.FRONT_ROWS, front_source.CHAIR_LAYERS, poses, {}, models,
        "B8:chair:switch-front", front_source.FIT_EVIDENCE_SHA256,
    )


def _prepare_chair_layers(rows, specifications, poses, paired, models,
                          position_prefix, evidence_sha256):
    prototypes = _source_models(models)
    shapes, placements, layers = [], [], {}
    for (owner, family, count), (name, label, _count) in zip(
        rows, specifications, strict=True,
    ):
        timber, rail = owner.split("/")
        position = f"{position_prefix}:{timber}:{rail}"
        if owner in paired:
            parts = _paired_parts(paired[owner], position)
        else:
            parts = _donor_parts(prototypes[family], poses[owner], position)
        shape = Part.makeCompound(parts)
        orientation, pose = _chair_measurements(
            shape, name, count, SOURCE_PLACEMENT_MATRIX,
        )
        shapes.append(shape)
        layers[name] = {"position_id": position, "archive_label": label,
                        "solid_count": count, "orientation": orientation,
                        "placement_matrix": pose}
        placements.append({"position_id": position, "family": family,
                           "layer_id": name})

    def verify(stored):
        _require(len(stored) == len(shapes)
                 and all(_same_presented_shape(a, b) for a, b in zip(
                     stored, shapes, strict=True,
                 )), "A stored B8 donor shape or pose changed.")

    return tuple(shapes), placements, {
        "fit_evidence_sha256": evidence_sha256,
        "guide_model_sha256": tail_source.MODEL_SHA256,
        "minimum_axis_separation_mm": _required_separation(shapes),
        "layers": layers,
    }, verify
