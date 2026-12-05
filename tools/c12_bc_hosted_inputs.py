#!/usr/bin/env python3
"""Recreate the reviewed C12 X7-C facets from the existing public source.

The generator, context adapter and normalizers are from the Templot 556b
source bundle. The bundle preserves the GPL-3.0-or-later and origin notices.
See NOTICE.md and the C12 entry in reference/current/PHASE_EVIDENCE.md.
"""

import argparse
import ast
from decimal import Decimal
import hashlib
from hashlib import sha256
import io
import json
import math
import os
from pathlib import Path
import resource
import subprocess
import sys
import tarfile
import time


ARCHIVE_BYTES = 4_085_760
ARCHIVE_SHA = "3ead0083bcb6424669d9a58cf922c02376edd3fd455cf2965f2564f48891e3a0"
MEMBERS = {
    "source/source_generator/templot_constituents.pas":
        "a3cd75f3d1e1edbdba95c2868143032823efe9d0c2398382ec8b1f88e88054be",
    "source/source_generator/extracted-generators.inc":
        "6284f6d5410b7306d158351a4a2c2ce112d9ceac3819fdb40bc645694bdbb028",
    "source/source_generator/harness-main.inc":
        "4389a2b1025721ff39728fd5fbe88363e8d7eaf0379cae82a0f680cb55fe2c0e",
    "source/turnout_context/context_adapter.py":
        "2e3d7d80057e21594b981d3e9aea25a63d0db415aef57848ce72525961a54f61",
    "source/final_adapter/normalise_blocks.py":
        "c6223953d77ab5cb884eee7a26a7fd362170b1b6aa96c0bd3c68a8d987f4a5a7",
    "source/final_adapter/fixing_geometry.py":
        "44ff440cb98e44e8982de95e81afd53fc24508fa5aac4f92083ac6d96e30e79c",
    "source/requests/bolt.request.json":
        "415419f74b31642c72dc6204c7eefa07a22028e522ed6f9849a0d78ee915678d",
}
MACRO = ("model_railway_curve_template_multitrack_v10_2a8a7b15_"
         "chair_performance_and_representation.FCMacro")
MACRO_SHA = "3ac26e395a8d4eacb1ae6108c12986932fbce94bb2f8d398ee0ec80c0706a848"
FUNCTIONS = {
    "digest", "fixture_functions", "aq2", "second_station", "mark", "shift",
    "request", "piece", "inner", "outer", "seat", "key", "outline_and_roof",
    "native_base", "base", "wing_context", "crossing_marks",
}
RAW = {
    "0b27ab90d8642562562c": (21102, "93c162dbf9e482a99cf47f727c3e5b2ef01ee30978cf6337676944a7704602ab"),
    "33c95670a55c473faee8": (112176, "2a2f914d6ceb6a32e7214eeef8847afcf16665a6e2c2ba1ab01149d4fb79c4eb"),
    "412e72bd85e9dfdd3536": (112176, "64e0ee9f2f7d31ee7337142acac293a7b3f14b35da7b4b350320266a6cd9f62a"),
    "929e3a3613d45fe7aae1": (112176, "6a2d76fda79349b17ddabe28c8c24495649144216731b55230ee694117f6fc2f"),
    "c1fbf4912d4586959c74": (112176, "9edfb37e8ea6120aa4d2052f376c7ea27989e6e1205792d697867f2ef3e62b75"),
    "c5f671d8589bcfa8e545": (105557, "63bc83fb57ab983ca0f5e29d451d4304d10e7635697393266152cca4449c4331"),
    "dbac006f9ee69cd7f383": (105375, "1788c9b097a2737895caeb5ca1c8d7be9f954bf8eb863cf1f978d5076165616b"),
    "fe618a6c4da5480c984a": (22770, "62b11f81282cd2f24fc08639fc5e43f13043ebd4b33b652e74986538208885ab"),
}
BOLT_RAW = (79759, "eeb19b70b2a4c55efc62ab9e76bb67da4e83ef0177b88b49b7d30aa4140f4107")
FACE_SHA = "b7f742458b3823ddc7e06cbe21bd399027df4798034794af5fe92abf4193609d"
FIXING_SHA = "2243b763cc688340be0ebbdfe8322b2fe57b930a0864a9ea93d32c06a3bb8b42"
BASE_SHA = "a735808b8cc0f03def8f7b947b94ae9e183022706beb68ffd3277dd9b542e2f7"
COMPONENT_SHA = "2b870257297747f69b42efe7141059925a8c335b5327f054cb3eaa2bb657c63d"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return sha256(data).hexdigest()


def encoded(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def public_members(path):
    require(path.is_file() and path.stat().st_size == ARCHIVE_BYTES, "archive size")
    raw = path.read_bytes()
    require(digest(raw) == ARCHIVE_SHA, "archive identity")
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as archive:
        result = {}
        for name, expected in MEMBERS.items():
            member = archive.getmember(name)
            require(member.isfile() and 0 < member.size < ARCHIVE_BYTES, "member type")
            with archive.extractfile(member) as handle:
                data = handle.read(member.size + 1)
            require(len(data) == member.size and digest(data) == expected, "member identity")
            result[name] = data
    return result


def context_adapter(members, product):
    macro = product / MACRO
    require(digest(macro.read_bytes()) == MACRO_SHA, "retained macro")
    source = "source/turnout_context/context_adapter.py"
    tree = ast.parse(members[source])
    functions = [node for node in tree.body if isinstance(node, ast.FunctionDef)
                 and node.name in FUNCTIONS]
    require({node.name for node in functions} == FUNCTIONS, "context functions")
    adapter = {
        "ast": ast, "math": math, "hashlib": hashlib, "json": json,
        "MACRO": macro, "S": 1 / 3, "G": 16.5, "FW": 1.0, "HEAD": 0.9,
        "BB": 4 / 3, "REQUESTS": {},
    }
    exec(compile(ast.Module(body=functions, type_ignores=[]), source, "exec"), adapter)
    adapter["FUNCTIONS"], _receipts = adapter["fixture_functions"]()
    return adapter


def prepare_recipe(adapter, product):
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(product))
    from tracktemplate.domain import rea_turnout

    require(Path(rea_turnout.__file__).resolve().is_relative_to(product), "product origin")
    spec = rea_turnout.ReaTurnoutSpecification("C", 12.0)
    d = rea_turnout.rea_turnout_dimensions(spec)
    timber, = (t for t in rea_turnout.rea_turnout_timber_stations(spec)
               if t["identifier"] == "X7-C")
    x = timber["x"]
    s, k, flange = d["inch"], d["k3"], d["flangeway"]
    half = k / 2
    require(timber["section"] == "crossing vee" and d["wing_chair_span"] == 3
            and d["wing_reach"] / s == 78.0 and x == d["a_timber_x"] + 60 * s
            and d["crossing_seat"] == "BCSEAT", "X7-C source case")
    adapter.update(D=d, K=k, H=half, REQUESTS={})
    companion, steps = adapter["second_station"](x)
    require(steps == 51 and abs(companion - (x - 50.5 * s / 200)) < 1e-12,
            "X7-C companion station")
    wing = adapter["wing_context"](x, companion, 78)
    require(wing["ms"]["kind"] == wing["ts"]["kind"] == 3, "two wing flares")
    main, turnout = (wing[side]["add_mm"] for side in ("ms", "ts"))
    main_angle, turnout_angle = (wing[side]["angle_rad"] for side in ("ms", "ts"))

    # Templot 556b math_unit.pas:29990–30019, 30804–30858, 31246–31295.
    # Regular code 26 has no curviform adjustment. BC has the narrow base.
    marks = adapter["crossing_marks"](x, companion, wing, 0.0, 0.0, 0.0)
    marks["bb14"] = adapter["shift"](marks["bb13"], s / 12)
    separation = (16.5 - adapter["aq2"](companion)[0]) / math.cos(half)
    inlong = (9.25 * s + separation + (companion - d["wing_turnout_x"])
              * 2 * math.tan(half) + main + s / 4)
    outlong = (9.25 * s + (x - d["wing_main_x"]) * 2 * math.tan(half)
               + turnout / math.cos(k) + s / 4)
    base = adapter["base"](outlong, inlong, True, False, x, 26)
    inner, outer, seat, key = (adapter[name] for name in ("inner", "outer", "seat", "key"))
    components = [
        outer("WF", marks["bb11"], 3, shear=-half - turnout_angle),
        inner("WM", marks["bb11"], 3, crop=flange / 2 + turnout, widen=s / 4),
        inner("WR", marks["bb1"], 3, crop=flange / 2 + main, widen=s / 4),
        seat("BCSEAT", marks["bb10"], 3),
        key(marks["bb10"], 3),
        outer("VF", marks["bb14"], 2, shear=half + main_angle),
        inner("VM", marks["bb13"], 2, crop=flange / 2 + main, widen=s / 4),
        inner("VR", marks["bb12"], 2, crop=flange / 2 + turnout, widen=s / 4),
        seat("BCSEAT", marks["bb13"], 2),
        key(marks["bb13"], 2),
    ]
    require(digest(encoded(base)) == BASE_SHA and digest(encoded(components)) == COMPONENT_SHA
            and set(adapter["REQUESTS"]) == set(RAW), "reviewed C12 recipe")
    return base, components, x, companion, adapter["REQUESTS"]


def limits():
    for kind, limit in (
        (resource.RLIMIT_CORE, 0), (resource.RLIMIT_AS, 512 * 1024**2),
        (resource.RLIMIT_FSIZE, 16 * 1024**2), (resource.RLIMIT_CPU, 12),
    ):
        resource.setrlimit(kind, (limit, limit))
    os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})


def command(args, name, work, deadline, seconds):
    remaining = min(seconds, deadline - time.monotonic())
    require(remaining > 0, "generation deadline")
    with (work / (name + ".out")).open("xb") as out, (work / (name + ".err")).open("xb") as err:
        subprocess.run(
            args, cwd=work, stdout=out, stderr=err, check=True, timeout=remaining,
            env={"PATH": "/usr/bin:/bin", "LANG": "C", "LC_ALL": "C",
                 "HOME": str(work), "TMPDIR": str(work)},
            preexec_fn=limits,
        )
    return work / (name + ".out")


def module(members, name, work):
    path = "source/final_adapter/" + name + ".py"
    namespace = {"__name__": "_pinned_" + name, "__file__": str(work / name)}
    exec(compile(members[path], path, "exec"), namespace)
    return namespace


def generate(members, compiler, work, requests, deadline):
    for name, data in members.items():
        if name.startswith("source/source_generator/"):
            (work / Path(name).name).write_bytes(data)
    version = command([compiler, "-iV"], "compiler-version", work, deadline, 3)
    require(version.read_bytes().strip() == b"3.2.2", "compiler version")
    command([compiler, "-B", "-O1", "-gl", "-vewnhi", "templot_constituents.pas"],
            "compiler", work, deadline, 12)
    executable = work / "templot_constituents"
    normalizer = module(members, "normalise_blocks", work)["normalise_block"]
    parts = {}
    for request_id, expected in sorted(RAW.items()):
        path = work / (request_id + ".request.json")
        path.write_bytes(encoded(requests[request_id]))
        raw = command([executable, path], request_id, work, deadline, 3).read_bytes()
        require((len(raw), digest(raw)) == expected, "C12 source facets")
        rows = json.loads(raw, parse_float=Decimal)["faces"]
        normal = normalizer(rows, label=request_id)
        require(normal["status"] == "PASS" and normal["added_caps"] == normal["new_vertices"] == 0
                and all(part["closed_edge_incidence"] for part in normal["parts"]),
                "C12 closed constituent faces")
        parts[request_id] = [{key: part[key] for key in ("name", "faces")}
                             for part in normal["parts"]]
    require(digest(encoded(parts)) == FACE_SHA, "reviewed normalized constituent faces")

    path = work / "bolt.request.json"
    path.write_bytes(members["source/requests/bolt.request.json"])
    raw = command([executable, path], "bolt", work, deadline, 3).read_bytes()
    require((len(raw), digest(raw)) == BOLT_RAW, "bolt source facets")
    records = json.loads(raw)["faces"]
    fixing = module(members, "fixing_geometry", work)
    groups = {}
    for name, codes, count, rings, _purpose in fixing["GROUPS"]["bolt"]:
        indices = [i for i, row in enumerate(records) if row["debug_code"] in codes]
        require(len(indices) == count, "bolt subgroup membership")
        groups[name] = fixing["close_subgroup"](records, indices, rings)
    faces = {name: group["faces"] for name, group in groups.items()}
    require(digest(encoded(faces)) == FIXING_SHA, "reviewed fixing faces")
    return parts, groups


def place(base, components, station, companion, generated, fixing):
    top = -base["bottom_z_mm"]
    world = 1500 + station

    def frame(point, insertion=None):
        x, y, z = point
        if insertion is not None:
            theta = insertion["rotation_rad"]
            xy = (complex(x, y) * complex(math.cos(theta), math.sin(theta))
                  + complex(insertion["x_mm"], insertion["y_mm"]))
            x, y = xy.real, xy.imag
            z += insertion["z_mm"]
        return world + x, 7.8 + y + 0.45, z + top

    base_points = [frame(p) for p in base["native_vertices_mm"]]
    parts = {"base-plinth": {
        "faces": [[base_points[i] for i in loop] for loop in base["native_faces"]],
        "rail_code": None, "role": "base",
    }}
    for index, component in enumerate(components):
        for group in generated[component["request_id"]]:
            name = f"c{index:02d}-{component['source_block']}-{group['name']}"
            parts[name] = {
                "faces": [[frame(p, component["insertion"]) for p in row["vertices"]]
                          for row in group["faces"]],
                "rail_code": component["rail_code"], "role": component["role"],
            }
    for index, (u, v) in enumerate(base["bolt_centres_twisted_mm"], start=1):
        for name, group in fixing.items():
            parts[f"fixing-{index:02d}-{name}"] = {
                "faces": [[frame((x + u, y + v, z)) for x, y, z in row["vertices"]]
                          for row in group["faces"]],
                "rail_code": None, "role": "source_fixing",
            }
    require(len(parts) == 43, "BC solid count")
    return {
        "schema": 1, "family": "BC", "timber": "X7-C", "chair_code": 26,
        "anchor_mm": [world, 0, 0], "source_anchor_mm": [world, 8.25, top],
        "position": {
            "timber_station_mm": station, "companion_station_mm": companion,
            "host_anchor_mm": [world, 0, 0], "owner_rail_code": 3,
            "companion_rail_code": 2, "seat": "BCSEAT", "family": "BC",
            "chair_code": 26,
            "wing_rails": ["main-side wing flare", "turnout-side wing flare"],
        },
        "parts": parts, "counts": {"solids": 43, "fixing_groups": 4},
        "source": {"archive_sha256": ARCHIVE_SHA, "base_sha256": BASE_SHA,
                   "components_sha256": COMPONENT_SHA, "faces_sha256": FACE_SHA,
                   "fixing_sha256": FIXING_SHA},
    }


def main():
    parser = argparse.ArgumentParser()
    for command_name in ("archive", "product-root", "compiler", "work-dir", "output"):
        parser.add_argument("--" + command_name, required=True, type=Path)
    args = parser.parse_args()
    stage = "input"
    try:
        require(os.geteuid() != 0 and all(path.is_absolute() for path in vars(args).values()),
                "unprivileged absolute paths")
        product = args.product_root.resolve(strict=True)
        compiler = args.compiler.resolve(strict=True)
        work = args.work_dir
        require(work.parent.resolve(strict=True) == work.parent and args.output.parent == work,
                "local scratch boundary")
        members = public_members(args.archive)
        stage = "recipe"
        base, components, x, companion, requests = prepare_recipe(context_adapter(members, product), product)
        stage = "source-generation"
        work.mkdir(mode=0o700)
        result = generate(members, compiler, work, requests, time.monotonic() + 60)
        stage = "output"
        body = encoded(place(base, components, x, companion, *result))
        require(0 < len(body) < 4 * 1024**2, "bounded geometry output")
        with args.output.open("xb") as out:
            out.write(body)
    except Exception:
        print("C12 BC source preparation failed at " + stage, file=sys.stderr)
        return 1
    print("C12 BC source preparation passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
