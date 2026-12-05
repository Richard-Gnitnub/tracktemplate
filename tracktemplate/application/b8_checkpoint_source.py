"""Read exact independently reopened B8 chair checkpoints."""

from collections import Counter
from io import BytesIO
from xml.etree import ElementTree
from zipfile import ZipFile

from tracktemplate.application import (
    b8_crossing_source,
    b8_crossing_tail_source,
    b8_switch_source,
)
from tracktemplate.application.b8_heel_source import _read_reviewed_model_bytes


MODEL_BYTES = 12_979_665
MODEL_SHA256 = (
    "37b123e3b978aa3139cfceb4f0639e483db6ac12ba24db67f7fe876e4e80e93a"
)
CHAIR_COUNT = 80
SOLID_COUNT = 1876
THROUGH_X9_BYTES = 16_394_812
THROUGH_X9_SHA256 = (
    "787a640ccaa0e24df69268ed8e200085b44bb7827596b78d9260360c7a726654"
)
THROUGH_X9_CHAIR_COUNT = 94
THROUGH_X9_SOLID_COUNT = 2178
GUIDE_EDGES = (("ReferenceRails", 3765), ("ReferenceTimbers", 576))
_CLOSURE_LAYERS = (("L1Heel", 23), ("S1", 17), ("L1", 23), ("S1J", 17))
_PLACEMENT_FIELDS = ("Px", "Py", "Pz", "Q0", "Q1", "Q2", "Q3")
_PLACEMENT_IDENTITY = (0., 0., 0., 0., 0., 0., 1.)
_LABEL_PREFIX = "B8 reference - "


def verify_b8_checkpoint(path):
    """Recheck the exact checkpoint file without opening its members."""
    _read_checkpoint_bytes(path)


def _read_checkpoint_bytes(path):
    return _read_reviewed_model_bytes(
        path, MODEL_BYTES, MODEL_SHA256, "80-chair B8 checkpoint",
    )


def _checkpoint_labels(archive, tail_names):
    document = ElementTree.fromstring(archive.read("Document.xml"))
    objects = document.findall("./Objects/Object")
    names = tuple(item.get("name") for item in objects)
    known = {name for name, _count in GUIDE_EDGES}
    known.update(name for source in (b8_crossing_source, b8_switch_source)
                 for name, _label, _count in source.CHAIR_LAYERS)
    known.update(tail_names)
    count = len(known) + sum(value for _group, value in _CLOSURE_LAYERS)
    if (len(names) != count or len(set(names)) != count
            or not known.issubset(names)
            or any(item.get("type") != "Part::Feature" for item in objects)
            or Counter(name.partition("_")[0]
                       for name in set(names) - known) != dict(_CLOSURE_LAYERS)):
        raise ValueError("Unexpected B8 checkpoint feature inventory.")
    labels = {}
    members = set(archive.namelist())
    for item in document.findall("./ObjectData/Object"):
        name = item.get("name")
        properties = item.find("Properties")
        label = properties.find("Property[@name='Label']/String").get("value")
        pose = properties.find("Property[@name='Placement']/PropertyPlacement")
        part = properties.find("Property[@name='Shape']/Part")
        member = f"{name}.Shape.brp"
        if (name in labels or not label.startswith(_LABEL_PREFIX)
                or tuple(float(pose.get(key)) for key in _PLACEMENT_FIELDS)
                != _PLACEMENT_IDENTITY
                or part.get("file") != member or member not in members):
            raise ValueError(f"Unexpected B8 checkpoint layer at {name}.")
        labels[name] = label.removeprefix(_LABEL_PREFIX)
    if set(labels) != set(names):
        raise ValueError("Incomplete B8 checkpoint feature properties.")
    return names, labels


def _checkpoint_colours(archive, names):
    document = ElementTree.fromstring(archive.read("GuiDocument.xml"))
    colours = {}
    for item in document.findall("./ViewProviderData/ViewProvider"):
        name = item.get("name")
        colour = item.find(
            "./Properties/Property[@name='LineColor']/PropertyColor",
        )
        packed = int(colour.get("value"))
        if name in colours or not 0 <= packed <= 0xFFFFFFFF:
            raise ValueError(f"Invalid B8 checkpoint colour at {name}.")
        colours[name] = tuple(((packed >> shift) & 255) / 255
                              for shift in (24, 16, 8))
    if set(colours) != set(names):
        raise ValueError("Incomplete B8 checkpoint view properties.")
    return colours


def read_b8_checkpoint(path):
    """Return the pinned archive bytes and ordered safe feature metadata."""
    return _read_checkpoint_metadata(_read_checkpoint_bytes(path), ())


def _read_through_x9_bytes(path):
    return _read_reviewed_model_bytes(
        path, THROUGH_X9_BYTES, THROUGH_X9_SHA256, "94-chair B8 checkpoint",
    )


def verify_b8_through_x9_checkpoint(path):
    """Recheck the exact 94-chair checkpoint without opening its members."""
    _read_through_x9_bytes(path)


def read_b8_through_x9_checkpoint(path):
    """Read ordered feature metadata from the exact 94-chair checkpoint."""
    return _read_checkpoint_metadata(
        _read_through_x9_bytes(path),
        tuple(name for name, _label, _count in b8_crossing_tail_source.chair_layers()),
    )


def _read_checkpoint_metadata(data, tail_names):
    with ZipFile(BytesIO(data)) as archive:
        members = archive.namelist()
        if len(members) != len(set(members)):
            raise ValueError("Duplicate members in the B8 checkpoint.")
        names, labels = _checkpoint_labels(archive, tail_names)
        colours = _checkpoint_colours(archive, names)
    return data, tuple((name, labels[name], colours[name]) for name in names)
