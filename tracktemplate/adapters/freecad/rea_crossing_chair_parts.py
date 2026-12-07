"""Build detached chair solids in the reviewed crossing guide frames."""

from hashlib import sha256
import json
import math
from pathlib import Path

from tracktemplate.adapters.freecad.b8_crossing_tail_preview import (
    _donor_parts,
    _paired_component,
    _source_models,
)
from tracktemplate.adapters.freecad.chair_catalogue_placement_preview import (
    _L1_SOURCE_NAMES,
)
from tracktemplate.adapters.freecad.chair_catalogue_preview import (
    _import_component,
)
from tracktemplate.application.b8_closure_batch_source import (
    read_b8_closure_batch_models,
)
from tracktemplate.application.b8_l1_source import read_b8_l1_model
from tracktemplate.application.chair_catalogue import _json, _read
from tracktemplate.domain.chair_placement import PairedChairPlacement
from tracktemplate.domain.single_rail_placement import SingleRailPlacement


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
_END_TIMBERS = ("X1", "X11")
_END_INPUT = (
    "end-positions.json", 25414,
    "31913ac29139ef00427676db56311facb7082d758e532b04dc980aa4dd656a72",
)
_END_INPUT_6875 = (
    "tail-positions-6875.json", 12850,
    "338d6de43bbd347977651298ad90035b0841531799a081660a43c75e90dbf1cc",
)
_END_INPUT_15125 = (
    "tail-positions-15125.json", 11331,
    "ac0dbe3e352266ce62f21247f4de2e091ca511e60f7ba865a6cb6fc99f736e7b",
)
_EF_INPUT_15125 = (
    "x12-ef-15125.json", 2370886,
    "3f43b134b47a65bc1ca430e7c6e786b6c8bcf1890964480d3479d4db971963e9",
)
_EF_FRAME = (
    "x relative to X12 timber centre; y absolute toe-local gauge coordinate; "
    "z from timber top"
)
_FRAME_FIELDS = ("origin_mm", "x_axis", "y_axis")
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


def _frame_data(frame):
    return {name: getattr(frame, name) for name in _FRAME_FIELDS}


def _match_end_frame(actual, expected):
    return all(_same_coordinates(actual[name], expected[name])
               for name in _FRAME_FIELDS)


def _end_poses(positions, expected, count):
    if len(positions) != count or len(expected) != count:
        raise ValueError(f"The crossing ends require {count} reviewed positions.")
    entity, _, _label = positions[0].timber_id.rpartition(":timber:")
    poses = []
    for position, row in zip(positions, expected, strict=True):
        timber = row["timber"]
        rail = row["rail"]
        if not (type(position) is SingleRailPlacement and entity
                and position.position_id == (
                    f"{entity}:chair:{timber.lower()}:{rail}")
                and position.timber_id == f"{entity}:timber:{timber}"
                and position.rail_id == f"{entity}:rail:{rail}"
                and position.family == row["family"]):
            raise ValueError(f"The {timber} chair identity differs at {rail}.")
        body = _frame_data(position)
        fixings = tuple(_frame_data(frame) for frame in position.fixing_frames)
        if not (_match_end_frame(body, row["body"])
                and len(fixings) == len(row["fixings"])
                and all(_match_end_frame(actual, expected_frame)
                        for actual, expected_frame in zip(
                            fixings, row["fixings"], strict=True,
                        ))):
            raise ValueError(
                f"The {timber} chair or fixing frame differs at {rail}."
            )
        poses.append({"body": body, "fixings": fixings})
    return poses


def _placed_end_donors(positions, poses, prototypes):
    result = []
    for position, pose in zip(positions, poses, strict=True):
        components = prototypes[position.family]
        parts = _donor_parts(components, pose, position.position_id)
        names = (name for name, _shape in components)
        result.append(dict(zip(names, parts, strict=True)))
    return tuple(result)


def _reviewed_ef_geometry(folder, switch, road, position, row):
    geometry = _read_reviewed(folder, *_EF_INPUT_15125)
    case = geometry["cases"][switch]
    station = position.origin_mm[0]
    expected_scope = {
        "switch": switch, "ratio": 15.125, "timber": "X12",
        "exit": road["exit_sleeper_profile"]["profile_id"],
    }
    indexed = case["indexed_fixing_origins"]
    parts, roles = case["parts"], case["part_roles"]
    fixing_roles = {
        f"fixing_{index:02d}_{part}": {
            "role": "source_fixing", "index": index, "part": part,
        }
        for index in range(1, 5)
        for part in ("boss", "ferrule", "head", "pan")
    }
    if not (
        geometry["status"] == "PASS_OFFLINE_EF_CANDIDATE"
        and geometry["frame"] == _EF_FRAME
        and case["input_scope"] == expected_scope
        and _same_coordinates((station,), (case["world_timber_centre_x_mm"],))
        and len(parts) == 33 and parts.keys() == roles.keys()
        and roles.get("base_plinth") == {"role": "base"}
        and {name: role for name, role in roles.items()
             if role["role"] == "source_fixing"} == fixing_roles
        and tuple(index for index, _ in indexed) == (1, 2, 3, 4)
        and len(row["fixings"]) == 4
        and all(_match_end_frame(
            {"origin_mm": (station + x, y, z),
             "x_axis": (1.0, 0.0), "y_axis": (0.0, 1.0)}, expected,
        ) for (_, (x, y, z)), expected in zip(
            indexed, row["fixings"], strict=True,
        ))
    ):
        raise ValueError(
            "The reviewed X12 EF geometry or indexed fixing frames differ."
        )
    return parts


def _build_15125_parts(folder, switch, road, positions, expected):
    if len(positions) != 3 or len(expected) != 3:
        raise ValueError("The crossing ends require 3 reviewed positions.")
    shared, *single = positions
    row, *single_rows = expected
    poses = _end_poses(single, single_rows, 2)
    entity, _, _label = single[0].timber_id.rpartition(":timber:")
    owner = "vee-point-rail"
    if not (
        type(shared) is PairedChairPlacement
        and shared.position_id == f"{entity}:chair:x12:{owner}"
        and shared.rail_id == f"{entity}:rail:{owner}"
        and shared.timber_id == f"{entity}:timber:X12"
        and row["timber"] == "X12" and row["rail"] == owner
        and row["family"] == "EF" and row["companion_rail"] == "vee-splice-rail"
        and _match_end_frame(_frame_data(shared), row["body"])
    ):
        raise ValueError("The reviewed shared X12 EF position differs.")
    parts = _reviewed_ef_geometry(folder, switch, road, shared, row)
    l1 = read_b8_l1_model(folder / "L1.FCStd")
    if tuple(component.name for component in l1.components) != _L1_SOURCE_NAMES:
        raise ValueError("The reviewed tail donor differs for L1.")
    components = [(component.name, _import_component(component)[0])
                  for component in l1.components]
    station = shared.origin_mm[0]
    # The neutral file already contains the reviewed directions and lateral
    # positions. Shift its timber-centred X to the validated world station.
    ef = {
        name: _paired_component(
            [[(station + x, y, z) for x, y, z in face] for face in faces],
            f"{shared.position_id}/{name}", base=(name == "base_plinth"),
        )
        for name, faces in parts.items()
    }
    return (ef, *_placed_end_donors(single, poses, {"L1": components}))


def _build_end_parts(folder, road, positions):
    source = road["source_specification"]
    switch = source["switch_size"]
    ratio = source["crossing_ratio"]
    if switch not in ("B", "C") or ratio not in (6.875, 10.125, 15.125):
        raise ValueError(
            "Select reviewed B or C 1:6.875, 1:10.125 or 1:15.125 crossing ends."
        )
    if ratio == 6.875:
        input_record, timber_ids, count = _END_INPUT_6875, ("X8", "X9"), 4
    elif ratio == 15.125:
        input_record, timber_ids, count = _END_INPUT_15125, ("X12", "X13"), 3
    else:
        input_record, timber_ids, count = _END_INPUT, _END_TIMBERS, 8
    folder = Path(folder).absolute()
    review = _read_reviewed(folder, *input_record)
    if review["schema_version"] != 1:
        raise ValueError("The crossing end position record is unsupported.")
    case = review["switches"][switch]
    if _guide_digest(road, timber_ids) != case["guide_sha256"]:
        raise ValueError(
            "The rail and timber guides differ at the crossing ends."
        )
    if ratio == 15.125:
        return _build_15125_parts(
            folder, switch, road, positions, case["positions"],
        )
    poses = _end_poses(positions, case["positions"], count)
    prototypes = _source_models(read_b8_closure_batch_models(folder))
    return _placed_end_donors(positions, poses, prototypes)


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
    source faces and relief plan, or end positions and donor models, are
    external inputs. Construction does not open or modify a document.
    """
    positions = tuple(positions)
    source = road["source_specification"]
    ratio = source["crossing_ratio"]
    if ratio == 15.125 or (positions and type(positions[0]) is SingleRailPlacement):
        return _build_end_parts(folder, road, positions)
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
