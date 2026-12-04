"""Read the reviewed standalone L1 source for the B8 chair preview."""

import hashlib
from pathlib import Path

from tracktemplate.application.chair_catalogue import (
    CATALOGUE_SHA256,
    CatalogueBinding,
    CatalogueChair,
    CatalogueChairError,
    _components,
    _encoded,
    _read,
)


L1_MODEL_SHA256 = (
    "a0289c046b6ae8cb1e2df88a8f6a1f3f0dc79f7a0ae1870d0b3b13154e0eb042"
)
L1_RUN = "existing-02"
L1_CONTEXT = "retained-S1-L1-reference-package"
_L1_MODEL_BYTES = 166_364


def read_b8_l1_model(model_path: str | Path) -> CatalogueChair:
    """Read the exact L1 component archive selected for this preview."""
    path = Path(model_path).absolute()
    data = _read(path)
    if (len(data) != _L1_MODEL_BYTES
            or hashlib.sha256(data).hexdigest() != L1_MODEL_SHA256):
        raise CatalogueChairError(
            "The selected file differs from the reviewed L1 FreeCAD file."
        )
    # The catalogue hash identifies lineage. This read binds only the
    # selected model, independently of the original catalogue directory.
    return CatalogueChair(
        catalogue_path="",
        label="L1",
        run=L1_RUN,
        context_json=_encoded(L1_CONTEXT),
        model_path=str(path),
        model_sha256=L1_MODEL_SHA256,
        catalogue_sha256=CATALOGUE_SHA256,
        components=_components(data),
        bindings=(CatalogueBinding(str(path), L1_MODEL_SHA256),),
        limitations=(
            "Source recipe; no prototype dimensional or production "
            "acceptance.",
            "Retained model only; no new native or physical-fit acceptance.",
        ),
        metadata_json=_encoded({
            "project_status": "reference-only",
            "intended_uses": ["private-development"],
            "production_geometry_authorized": False,
            "acceptance": "NO_NEW_ACCEPTANCE",
            "reference_admission": "Local L1 second-pattern proof; "
                                   "no separate admission",
            "source_codes": [5],
        }),
    )
