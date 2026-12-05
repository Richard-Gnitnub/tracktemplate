"""Add reviewed rail and timber solids to an owned copy of the 98-chair B8."""

from math import dist, hypot, isclose, isfinite

import FreeCAD as App
import Part

from tracktemplate.adapters.freecad.b8_crossing_tail_preview import _paired_component
from tracktemplate.application.b8_solid_source import (
    CHECKPOINT_OBJECT_COUNT,
    verify_b8_solid_checkpoint,
)


LAYER_NAMES = ("B8ReferenceRailSolids", "B8ReferenceTimberSolids")
_NUMERICAL_VOLUME_MM3 = 1e-7
_CAP_POINT_TOLERANCE_MM = 1e-7
_CAP_AREA_TOLERANCE_MM2 = 1e-7


def _wire(points):
    vertices = [App.Vector(*point) for point in points]
    return Part.makePolygon(vertices + vertices[:1])


def _rail_span(span):
    sections = span["sections_mm"]
    kind = span["kind"]
    if kind == "faceted":
        vertices = span["vertices_mm"]
        polygons = ([vertices[index] for index in face] for face in span["faces"])
        return _paired_component(polygons, "B8 switch toe")
    if kind == "ruled":
        return Part.makeLoft([_wire(ring) for ring in sections], True, True)
    face = Part.Face(_wire(sections[0]))
    if kind == "arc":
        angle = span["angle_degrees"]
        axis = App.Vector(0, 0, 1 if angle > 0 else -1)
        return face.revolve(App.Vector(*span["center_mm"]), axis, abs(angle))
    first = App.Vector(*sections[0][0])
    last = App.Vector(*sections[-1][0])
    return face.extrude(last - first)


def _valid_solid(shape, identity):
    solids = shape.Solids
    if shape.isNull() or not shape.isValid() or len(solids) != 1:
        raise ValueError(f"Expected one valid B8 solid at {identity}.")
    solid = solids[0]
    if not solid.isClosed() or not isfinite(solid.Volume) or solid.Volume <= 0:
        raise ValueError(f"Invalid closed B8 volume at {identity}.")
    return solid


def _vertex_points(shape):
    return [(item.Point.x, item.Point.y, item.Point.z) for item in shape.Vertexes]


def _subtract(left, right):
    return tuple(a - b for a, b in zip(left, right, strict=True))


def _cap_plane(points):
    origin = points[0]
    rays = [_subtract(point, origin) for point in points[1:]]
    cross_products = [
        (ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx)
        for (ax, ay, az), (bx, by, bz) in zip(rays, rays[1:])
    ]
    area_vector = tuple(sum(values) for values in zip(*cross_products, strict=True))
    length = hypot(*area_vector)
    if length <= _CAP_AREA_TOLERANCE_MM2:
        return origin, None, 0.0  # The planed switch toe ends at a collapsed line.
    return origin, tuple(value / length for value in area_vector), length / 2


def _cap_boundary(solid, points, identity):
    origin, normal, area = _cap_plane(points)
    if normal is None:
        return (solid.Shells[0],)

    def on_plane(point):
        return abs(sum(a * b for a, b in zip(_subtract(point, origin), normal,
                                            strict=True))) <= _CAP_POINT_TOLERANCE_MM

    faces = tuple(face for face in solid.Faces if isinstance(face.Surface, Part.Plane)
                  and all(on_plane(point) for point in _vertex_points(face)))
    if not faces or not isclose(sum(face.Area for face in faces), area,
                                rel_tol=1e-6, abs_tol=_CAP_AREA_TOLERANCE_MM2):
        raise ValueError(f"B8 rail end face differs from its plan at {identity}.")
    return faces


def _verify_caps(solid, start, finish, identity):
    for points in (start, finish):
        boundary = _cap_boundary(solid, points, identity)
        vertices = [point for shape in boundary for point in _vertex_points(shape)]
        for point in points:
            if not any(dist(point, vertex) <= _CAP_POINT_TOLERANCE_MM for vertex in vertices):
                # Fusion can omit a collinear vertex while keeping the cap edge.
                probe = Part.Vertex(App.Vector(*point))
                distance = min(probe.distToShape(shape)[0] for shape in boundary)
                if distance > _CAP_POINT_TOLERANCE_MM:
                    raise ValueError(f"B8 rail end section differs at {identity}.")


def verify_b8_rail_piece(solid, row):
    """Compare a rail on the document against independently planned geometry."""
    spans = row["spans"]
    _verify_caps(solid, spans[0]["sections_mm"][0], spans[-1]["sections_mm"][-1], row["id"])
    if not isclose(solid.Volume, row["expected_volume_mm3"], rel_tol=1e-6, abs_tol=1e-6):
        raise ValueError(f"B8 rail volume differs from its plan at {row['id']}.")


def _rail_piece(row):
    identity = row["id"]
    parts = []
    for span in row["spans"]:
        shape = _valid_solid(_rail_span(span), identity)
        sections = span["sections_mm"]
        _verify_caps(shape, sections[0], sections[-1], identity)
        parts.append(shape)
    shape = parts[0].multiFuse(parts[1:]) if len(parts) > 1 else parts[0]
    solid = _valid_solid(shape, identity)
    verify_b8_rail_piece(solid, row)
    return solid


def _timber_prism(row):
    top, bottom = row["top_z_mm"], row["bottom_z_mm"]
    points = [(x, y, top) for x, y in row["outline_world_mm"][:-1]]
    solid = _valid_solid(
        Part.Face(_wire(points)).extrude(App.Vector(0, 0, bottom - top)),
        row["timber_id"],
    )
    if abs(solid.Volume - row["expected_volume_mm3"]) > _NUMERICAL_VOLUME_MM3:
        raise ValueError(f"B8 timber volume differs at {row['timber_id']}.")
    return solid


def add_b8_solid_context(document, plan):
    """Apply the already reviewed plan in one transaction on a copied file."""
    verify_b8_solid_checkpoint(document.FileName)
    existing = tuple(document.Objects)
    if (len(existing) != CHECKPOINT_OBJECT_COUNT
            or any(obj.TypeId != "Part::Feature" for obj in existing)
            or any(document.getObject(name) is not None for name in LAYER_NAMES)):
        raise ValueError("Select the unchanged copied B8 reference document.")
    rails, timbers = plan
    layers = (Part.makeCompound([_rail_piece(item) for item in rails]),
              Part.makeCompound([_timber_prism(item) for item in timbers]))
    expected_counts = (len(rails), len(timbers))
    document.UndoMode = 1
    document.openTransaction("Fit B8 reference rails and timbers")
    try:
        for name, label, colour, shape, count in zip(
            LAYER_NAMES, ("B8 reference - rails", "B8 reference - timbers"),
            ((0.68, 0.69, 0.72), (0.49, 0.34, 0.23)),
            layers, expected_counts, strict=True,
        ):
            feature = document.addObject("Part::Feature", name)
            if feature.Name != name or document.getObject(name) is not feature:
                raise ValueError("B8 solid layer ownership is unclear.")
            feature.Label = label
            feature.Shape = shape
            if App.GuiUp:
                feature.ViewObject.ShapeColor = colour
            if len(feature.Shape.Solids) != count:
                raise ValueError(f"B8 solid count changed at {name}.")
        if (document.recompute() is False
                or tuple(document.Objects[:len(existing)]) != existing
                or tuple(obj.Name for obj in document.Objects[len(existing):])
                != LAYER_NAMES):
            raise ValueError("The B8 solid transaction changed the previous layers.")
        verify_b8_solid_checkpoint(document.FileName)
        document.commitTransaction()
    except BaseException as error:
        try:
            document.abortTransaction()
            if tuple(document.Objects) != existing:
                error.add_note("B8 solid rollback did not restore the original objects.")
        except BaseException as abort_error:
            error.add_note(f"B8 solid rollback failed: {abort_error}")
        raise
    return dict(zip(LAYER_NAMES, expected_counts, strict=True))
