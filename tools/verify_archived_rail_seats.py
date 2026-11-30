#!/usr/bin/env python3
"""Verify a private rail-seat binding report against its exact FCStd input.

The report supplies ``model`` (bytes and SHA-256) and ``positions`` (one
row per saved rail position). Each row names its stable position, rail,
station and centre, and one or more ``bindings``. A binding names the
saved seat feature, its assembly or assemblies, and its exact BRep member
and digest. Keep the report and the model in private evidence storage.

This read-only check verifies identity, saved geometric payload and group
membership. Rail contact and clearance require their own geometry proof.
"""

import argparse
import json
from hashlib import file_digest, sha256
from pathlib import Path
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile


def require(valid, message):
    if not valid:
        raise ValueError(message)


def indexed(rows, key, description):
    result = {}
    for row in rows:
        name = key(row)
        require(
            isinstance(name, str) and name and name not in result,
            f"Missing or repeated {description}: {name}",
        )
        result[name] = row
    return result


def exact_member(archive, members, name, expected):
    require(
        name in members and not members[name].is_dir(),
        f"Saved BRep member is missing: {name}",
    )
    require(
        members[name].file_size == expected["bytes"],
        f"Saved BRep length differs: {name}",
    )
    data = archive.read(members[name])
    require(
        sha256(data).hexdigest() == expected["sha256"],
        f"Saved BRep hash differs: {name}",
    )
    require(b"\nSo\n" in data, f"Saved BRep contains no solid: {name}")


def verify_bindings(model, report, analysis_object, rail):
    """Verify every included position against the copied model and return counts."""
    with model.open("rb") as source:
        digest = file_digest(source, "sha256").hexdigest()
        size = source.tell()
        require(
            report["model"] == {"bytes": size, "sha256": digest},
            "Copied FreeCAD document identity differs",
        )
        source.seek(0)
        with ZipFile(source) as archive:
            members = indexed(
                archive.infolist(),
                lambda item: item.filename,
                "archive member",
            )
            root = ElementTree.fromstring(
                archive.read(members["Document.xml"])
            )
            kinds = indexed(
                root.findall("./Objects/Object"),
                lambda obj: obj.get("name"),
                "type entry",
            )
            objects = indexed(
                root.findall("./ObjectData/Object"),
                lambda obj: obj.get("name"),
                "object",
            )
            analysis = objects[analysis_object].find(
                './Properties/Property[@name="ChairAnalysisResultJSON"]/String',
            )
            require(analysis is not None, "Saved chair analysis is missing")
            positions = indexed(
                (
                    row
                    for row in json.loads(analysis.attrib["value"])[
                        "positions"
                    ]
                    if row["rail_identity"] == rail
                    and not row["deliberate_omission"]
                ),
                lambda row: row["stable_chair_position_identity"],
                "saved rail position",
            )
            verified = indexed(
                report["positions"],
                lambda row: row["position_id"],
                "bound rail position",
            )
            require(
                positions and verified.keys() == positions.keys(),
                "Binding report does not cover exactly the saved rail positions",
            )
            seats = set()
            for key, row in verified.items():
                position = positions[key]
                require(
                    row["rail_id"] == rail
                    and row["station_mm"] == position["rail_station"]
                    and row["centre_world_xy_mm"] == position["centre_point"],
                    f"Saved rail position differs: {key}",
                )
                bindings = indexed(
                    row["bindings"],
                    lambda item: item["object"],
                    "seat binding",
                )
                require(bindings, f"No seat is bound: {key}")
                for name, binding in bindings.items():
                    verify_seat(
                        archive,
                        members,
                        objects,
                        kinds,
                        verified_seat=name,
                        binding=binding,
                    )
                    seats.add(name)
    return {
        "rail": rail,
        "position_count": len(positions),
        "distinct_saved_seats": len(seats),
    }


def verify_seat(archive, members, objects, kinds, *, verified_seat, binding):
    name = verified_seat
    require(
        kinds[name].get("type") == "Part::Feature",
        f"Seat is not a saved Part feature: {name}",
    )
    shape = objects[name].find('./Properties/Property[@name="Shape"]/Part')
    require(
        shape is not None
        and shape.get("file") == binding["saved_brep_member"],
        f"Saved seat shape binding differs: {name}",
    )
    groups = binding["assembly_names"]
    require(
        isinstance(groups, list)
        and groups
        and len(groups) == len(set(groups)),
        f"Missing or repeated seat assembly: {name}",
    )
    for group in groups:
        require(
            kinds[group].get("type") == "App::DocumentObjectGroup",
            f"Seat assembly is not a saved document group: {group}",
        )
        links = objects[group].findall(
            './Properties/Property[@name="Group"]/LinkList/Link'
        )
        require(
            sum(link.get("value") == name for link in links) == 1,
            f"Seat membership differs: {group} / {name}",
        )
    exact_member(
        archive, members, binding["saved_brep_member"], binding["shape"]
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--bindings", type=Path, required=True)
    parser.add_argument("--analysis-object", required=True)
    parser.add_argument("--rail", required=True)
    args = parser.parse_args()
    try:
        report = json.loads(args.bindings.read_bytes())
        result = verify_bindings(
            args.model, report, args.analysis_object, args.rail
        )
    except (
        OSError,
        ValueError,
        TypeError,
        KeyError,
        BadZipFile,
        ElementTree.ParseError,
    ) as error:
        parser.exit(1, f"Archived rail-seat binding failed: {error}\n")
    print(
        "TRACKTEMPLATE_ARCHIVED_RAIL_SEATS="
        + json.dumps(result, sort_keys=True)
    )


if __name__ == "__main__":
    main()
