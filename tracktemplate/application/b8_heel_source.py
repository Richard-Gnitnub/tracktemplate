"""Read six shapes from the exact reviewed private Normal B8 model."""

from hashlib import sha256
from io import BytesIO
import os
from pathlib import Path
import stat
from zipfile import ZipFile


MODEL_BYTES = 34_354_745
REVIEWED_TOE_CHAINAGE_MM = 1500.0
MODEL_SHA256 = (
    "6c7ecf24382d350560489bbcb9c8468bebc1fb419e6918846b3d1e3ef90a1508"
)
GUIDE_NAMES = ("B8RailGuides", "B8TimberGuides")
CHAIR_NAMES = (
    "B8BlockS9Rail1", "B8BlockS9Rail4", "B8BlockS10Rail1", "B8BlockS10Rail4",
)


def read_b8_heel_model(model_path) -> dict[str, str]:
    """Return detached BRep text without extracting or restoring the FCStd."""
    return _read_reviewed_brep_members(
        model_path, MODEL_BYTES, MODEL_SHA256, (*GUIDE_NAMES, *CHAIR_NAMES),
        "20-chair B8 FreeCAD file",
    )


def _read_reviewed_brep_members(
    model_path, size, digest, names, description,
) -> dict[str, str]:
    """Read only named BRep members after checking the exact archive bytes."""
    data = _read_reviewed_model_bytes(model_path, size, digest, description)
    # The whole-file hash binds the ZIP layout and the selected members.
    # Never read Document.xml, a proxy, or any other object from this archive.
    with ZipFile(BytesIO(data)) as archive:
        return {
            name: archive.read(f"{name}.Shape.brp").decode("ascii")
            for name in names
        }


def _read_reviewed_model_bytes(model_path, size, digest, description) -> bytes:
    """Read a bounded regular archive and require the reviewed identity."""
    path = Path(model_path).absolute()
    if path.resolve(strict=True) != path:
        raise ValueError("Select the reviewed B8 file without symbolic links.")
    flags = os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW
    with os.fdopen(os.open(path, flags), "rb") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_size != size:
            raise ValueError(f"Select the reviewed {description}.")
        data = stream.read(size + 1)
    if len(data) != size or sha256(data).hexdigest() != digest:
        raise ValueError(
            "The selected file differs from the reviewed B8 file.",
        )
    return data
