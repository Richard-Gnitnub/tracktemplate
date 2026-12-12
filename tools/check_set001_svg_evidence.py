"""Check the five files from one SET-001 SVG publication without exporting."""

from collections.abc import Mapping
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import json
from pathlib import Path
import re
from xml.etree import ElementTree


SVG_FILES = frozenset({
    "Curve_Set_001_Track_Template_Compound.svg",
    "Curve_Set_001_Track_01_Centreline.svg",
    "Curve_Set_001_Track_02_Centreline.svg",
    "Curve_Set_001_Combined_Cutting_Profiles.svg",
    "Curve_Set_001_Combined_Engraving.svg",
})
MANIFEST = "Core_Dependency_Manifest.json"
_SVG_NAMESPACE = "{http://www.w3.org/2000/svg}"
_DECIMAL = r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)"
_DIMENSION = re.compile(rf"({_DECIMAL})mm")
_COORDINATE = re.compile(_DECIMAL)
_MOVE_COMMAND = re.compile(r"\s*[Mm]\s*[-+.0-9]")
_DRAW_COMMAND = re.compile(r"[LlHhVvCcSsQqTtAa]\s*[-+.0-9]")
_REFERENCE_TOLERANCE_MM = Decimal("0.05")


def _publication_name(publication, key, prefix):
    name = publication.get(key)
    if (not isinstance(name, str) or Path(name).name != name
            or not name.startswith(prefix) or name == prefix):
        raise ValueError(f"Invalid SVG publication {key}")
    return name


def _read_bundle(parent, publication):
    stage = parent / _publication_name(
        publication, "stage", ".tracktemplate_core_export_set_",
    )
    result = parent / _publication_name(
        publication, "destination", "Core_Export_",
    )
    if publication.get("published") is not True:
        raise ValueError("SVG publication was not observed to complete")
    if stage.exists() or stage.is_symlink():
        raise ValueError("SVG staging directory remains after publication")
    if not result.is_dir() or result.is_symlink():
        raise ValueError("SVG publication directory is missing or indirect")
    info = result.stat()
    identity = (publication.get("device"), publication.get("inode"))
    if (any(type(value) is not int for value in identity)
            or identity != (info.st_dev, info.st_ino)):
        raise ValueError("SVG publication does not match the staged directory")
    files = {path.name: path for path in result.iterdir()}
    if files.keys() != SVG_FILES | {MANIFEST}:
        raise ValueError(
            "SVG publication must contain exactly five SVGs and the manifest"
        )
    if any(path.is_symlink() or not path.is_file() for path in files.values()):
        raise ValueError("SVG bundle contains an indirect or nonregular file")
    contents = {name: path.read_bytes() for name, path in files.items()}
    digests = {
        name: sha256(data).hexdigest() for name, data in contents.items()
    }
    if publication.get("staged") != digests:
        raise ValueError("SVG publication does not match the staged files")
    return contents, digests


def _page_evidence(name, content, reference):
    try:
        root = ElementTree.fromstring(content)
    except ElementTree.ParseError as error:
        raise ValueError(f"Invalid SVG XML in {name}") from error
    if root.tag != _SVG_NAMESPACE + "svg":
        raise ValueError(f"Invalid SVG root in {name}")
    dimensions = [_DIMENSION.fullmatch(root.get(axis, ""))
                  for axis in ("width", "height")]
    if not all(dimensions):
        raise ValueError(f"Missing millimetre page dimensions in {name}")
    physical = tuple(Decimal(match[1]) for match in dimensions)
    frame_fields = root.get("viewBox", "").split()
    if (len(frame_fields) != 4
            or not all(map(_COORDINATE.fullmatch, frame_fields))):
        raise ValueError(f"Invalid SVG page frame in {name}")
    frame = tuple(map(Decimal, frame_fields))
    if min(physical) <= 0 or min(frame[2:]) <= 0:
        raise ValueError(f"Invalid SVG page frame in {name}")
    if not isinstance(reference, (list, tuple)) or len(reference) != 2:
        raise ValueError(f"Invalid SVG reference dimensions in {name}")
    try:
        expected = tuple(Decimal(str(value)) for value in reference)
    except InvalidOperation as error:
        raise ValueError(f"Invalid SVG reference page in {name}") from error
    # The pinned writer's translated style repeats the millimetre sizes in
    # the zero-origin viewBox. Require exact scale before comparing sizes.
    if frame[:2] != (0, 0) or frame[2:] != physical:
        raise ValueError(f"Wrong SVG zero-origin or 1:1 page frame in {name}")
    if not all(value.is_finite() and value > 0 for value in expected):
        raise ValueError(f"Invalid SVG reference dimensions in {name}")
    for observed, target in zip(physical, expected, strict=True):
        if abs(observed - target) > _REFERENCE_TOLERANCE_MM:
            raise ValueError(f"SVG dimensions differ from reference in {name}")
    counts = []
    for group in root.findall(_SVG_NAMESPACE + "g"):
        paths = [path.get("d", "")
                 for path in group.findall(_SVG_NAMESPACE + "path")]
        counts.append(sum(
            bool(_MOVE_COMMAND.match(data) and _DRAW_COMMAND.search(data))
            for data in paths
        ))
    expected_groups = 2 if name.endswith("_Combined_Engraving.svg") else 1
    if len(counts) != expected_groups or not all(counts):
        raise ValueError(f"SVG drawing groups differ from reference in {name}")
    return {"width_mm": float(physical[0]), "height_mm": float(physical[1]),
            "view_box": [float(value) for value in frame],
            "geometry_elements": sum(counts), "geometry_groups": len(counts)}


def check_svg_evidence(parent, publication, expected_pages):
    """Check an observed publication and return each SVG's page and file data.

    The caller supplies the staged-directory observation from its real
    no-replace rename and dimensions from the retained same-input reference.
    This check reads files only. It does not observe or perform the rename.
    """
    if not isinstance(publication, Mapping):
        raise ValueError("SVG publication observation is missing")
    if (not isinstance(expected_pages, Mapping)
            or expected_pages.keys() != SVG_FILES):
        raise ValueError("SVG reference does not cover the five SET-001 pages")
    parent = Path(parent)
    if not parent.is_dir() or parent.is_symlink():
        raise ValueError("SVG publication parent is missing or indirect")
    contents, digests = _read_bundle(parent, publication)
    try:
        artifacts = json.loads(contents[MANIFEST])["subject"]["artifacts"]
    except (ValueError, KeyError, TypeError) as error:
        raise ValueError("Invalid SVG manifest artifact inventory") from error
    expected_artifacts = [
        {"path": name, "format": "svg", "sha256": digests[name]}
        for name in sorted(SVG_FILES)
    ]
    if (not isinstance(artifacts, list) or len(artifacts) != len(SVG_FILES)
            or any(item not in artifacts for item in expected_artifacts)):
        raise ValueError("SVG dependency manifest and published files differ")
    return {
        name: dict(_page_evidence(name, contents[name], expected_pages[name]),
                   sha256=digests[name], bytes=len(contents[name]))
        for name in sorted(SVG_FILES)
    }
