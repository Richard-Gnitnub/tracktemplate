"""Build crossing chair solids for the two reviewed C guide frames."""

from hashlib import sha256
import json
import math
from pathlib import Path

from tracktemplate.adapters.freecad.b8_crossing_tail_preview import _paired_component
from tracktemplate.application.chair_catalogue import _json, _read


_INPUTS = (
    ("geometry.json", 1234785,
     "3f7b972a85e043ed0f289efb1331b4eca43b41d9dc3a10b8b3b7f2025f78e0fa"),
    ("relief.json", 367708,
     "6d6e5232c527b9b9044ee5ffc92c5d9d59b126c81760033ee282630131edb0d6"),
)
_INPUTS_10125 = (
    ("geometry.json", 6582562,
     "18a5b9b55b79e9efc6748fde3230665479e450bacd33c5f3fc6292b73fd39ee3"),
    ("relief.json", 367037,
     "5cfa43bd28f05703457e6b9b88acf10cd6d80ca63512e2a404f2c9fc5f847a7c"),
)
_GRIPS = ("c02-WQ-grip", "c07-VQ-grip")
_TIMBERS = ("X5-B", "X6-C")
_TIMBERS_10125 = ("X5-A", "X6-B", "X7-C", "X8-D")
_POSITION_MM = 1e-7
_GUIDE_SHA256 = "ee71d3bc30e60d69558a951754572f888c8aa76615faaac6a07044dd318fb0d5"
_GUIDE_SHA256_10125 = "cd7bce2e48e68e2002046c2957f84ca26f30ccea4104344ccbe2c9358cb2033a"


def _read_reviewed(folder, name, size, digest):
    data = _read(folder / name)
    if len(data) != size or sha256(data).hexdigest() != digest:
        raise ValueError(f"The reviewed crossing chair input has changed: {name}.")
    return _json(data)


def _guide_digest(road, timber_ids=_TIMBERS):
    # Use integer coordinates at the reviewed position precision. This
    # normalises numerical noise without changing any points used to build.
    guides = tuple((row["name"], row["points"]) for row in road["rails"])
    timbers = tuple((row["identifier"], row["points"]) for row in road["timbers"]
                    if row["identifier"] in timber_ids)
    records = [(name, [(round(p.x / _POSITION_MM), round(p.y / _POSITION_MM),
                        round(p.z / _POSITION_MM)) for p in points])
               for name, points in (*guides, *timbers)]
    payload = json.dumps(records, separators=(",", ":"), allow_nan=False)
    return sha256(payload.encode()).hexdigest()


def _match_position(position, source, timber):
    entity, _, label = position["timber_id"].rpartition(":timber:")
    identity = f"{entity}:chair:{timber.lower()}:vee-point-rail"
    fields = ("family", "chair_code", "seat", "owner_rail_code", "companion_rail_code")
    stations = ("timber_station_mm", "companion_station_mm")
    actual = tuple(position[key] for key in stations) + tuple(position["host_anchor_mm"])
    expected = tuple(source[key] for key in stations) + tuple(source["host_anchor_mm"])
    if not (entity and label == timber
            and position["position_id"] == identity
            and all(position[key] == source[key] for key in fields)
            and tuple(position["wing_rails"]) == tuple(source["wing_rails"])
            and _same_coordinates(actual, expected)):
        raise ValueError(f"The current {timber} chair position differs from the reviewed fit.")


def _same_coordinates(actual, expected):
    return all(math.isclose(a, b, abs_tol=_POSITION_MM, rel_tol=0)
               for a, b in zip(actual, expected, strict=True))


def _relieve_grip(original, plan, name):
    tolerance = original.Area * _POSITION_MM
    if abs(original.Volume - plan["original_volume_mm3"]) > tolerance:
        raise ValueError(f"The original AB grip volume differs at {name}.")
    origin = plan["world_origin_x_mm"]
    cutters = tuple(_paired_component(
        tuple(tuple((x + origin, y, z) for x, y, z in loop) for loop in cell),
        f"{name} cutter {index}",
    ) for index, cell in enumerate(plan["cutters_local_facets"], 1))
    cut = original.cut(cutters)
    if cut.isNull() or not cut.isValid() or len(cut.Solids) != 1:
        raise ValueError(f"The AB grip cut must retain one solid at {name}.")
    retained = cut if cut.ShapeType == "Solid" else cut.Solids[0]
    removal = original.Volume - retained.Volume
    lower, upper = plan["expected_removed_volume_mm3"]
    if not (retained.ShapeType == "Solid" and retained.isValid()
            and retained.isClosed() and len(retained.Shells) == 1
            and retained.Volume > 0 and 0 < removal <= upper
            and removal + tolerance >= lower
            and retained.Orientation == original.Orientation
            and _same_coordinates(retained.Placement.toMatrix().A,
                                  original.Placement.toMatrix().A)):
        raise ValueError(f"The AB grip cut differs from the reviewed fit at {name}.")
    return retained


def build_rea_crossing_chair_parts(folder, road, positions):
    """Return ordered named solids in the applicable reviewed guide frame.

    The caller supplies the current road and resolved positions. The reviewed
    source faces and relief plan remain external inputs. Construction does
    not open or modify a document.
    """
    source = road["source_specification"]
    ratio = source["crossing_ratio"]
    if source["switch_size"] != "C" or ratio not in (10.01, 10.125):
        raise ValueError("Select a reviewed C crossing ratio of 1:10.01 or 1:10.125.")
    if ratio == 10.01:
        inputs, timber_ids, digest = _INPUTS, _TIMBERS, _GUIDE_SHA256
    else:
        inputs, timber_ids, digest = _INPUTS_10125, _TIMBERS_10125, _GUIDE_SHA256_10125
    if _guide_digest(road, timber_ids) != digest:
        raise ValueError("The rail and timber guides differ from the reviewed C turnout.")
    folder = Path(folder).absolute()
    geometry, relief = (_read_reviewed(folder, *record) for record in inputs)
    cases = geometry["cases"]
    for case, position in zip(cases, positions, strict=True):
        _match_position(position, case["position"], case["timber"])

    result = []
    for case in cases:
        parts = {name: _paired_component(row["faces"], name, base=(name == "base-plinth"))
                 for name, row in case["parts"].items()}
        if case["family"] == "AB":
            for name in _GRIPS:
                parts[name] = _relieve_grip(parts[name], relief["targets"][name], name)
        result.append(parts)
    return tuple(result)
