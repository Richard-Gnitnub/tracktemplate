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
    path = Path(model_path).absolute()
    if path.resolve(strict=True) != path:
        raise ValueError("Select the reviewed B8 file without symbolic links.")
    flags = os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW
    with os.fdopen(os.open(path, flags), "rb") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_size != MODEL_BYTES:
            raise ValueError("Select the reviewed 20-chair B8 FreeCAD file.")
        data = stream.read(MODEL_BYTES + 1)
    if len(data) != MODEL_BYTES or sha256(data).hexdigest() != MODEL_SHA256:
        raise ValueError(
            "The selected file differs from the reviewed B8 file.",
        )
    # The whole-file hash binds the ZIP layout and the six selected members.
    # Never read Document.xml, a proxy, or any other object from this archive.
    with ZipFile(BytesIO(data)) as archive:
        return {
            name: archive.read(f"{name}.Shape.brp").decode("ascii")
            for name in (*GUIDE_NAMES, *CHAIR_NAMES)
        }
