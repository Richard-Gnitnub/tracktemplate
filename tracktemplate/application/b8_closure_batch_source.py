"""Read the reviewed S1, L1 and S1J components for the B8 closure."""

import hashlib
from pathlib import Path

from tracktemplate.application.b8_l1_source import (
    L1_CONTEXT,
    L1_RUN,
    read_b8_l1_model,
)
from tracktemplate.application.chair_catalogue import (
    CATALOGUE_SHA256,
    CatalogueBinding,
    CatalogueChair,
    CatalogueChairError,
    _components,
    _encoded,
    _read,
)


S1_MODEL_SHA256 = (
    "a3c8c99a67d9f18b0ee5668400a8bf94f9f39fa641a22da7477141b74cc120eb"
)
S1J_MODEL_SHA256 = (
    "fd5cb5ffa9fa2004ef2930ab9280b4e906175b9233364448d07d8ef63c212c4b"
)
S1J_CONTEXT = "fixed-basic-source-context"
S1J_RUN = "basic-04"


def _read_reviewed_model(path, family, size, digest, run, context, source_code):
    data = _read(path)
    if len(data) != size or hashlib.sha256(data).hexdigest() != digest:
        raise CatalogueChairError(
            f"The selected folder differs from the reviewed {family} model."
        )
    return CatalogueChair(
        catalogue_path="",
        label=family,
        run=run,
        context_json=_encoded(context),
        model_path=str(path),
        model_sha256=digest,
        catalogue_sha256=CATALOGUE_SHA256,
        components=_components(data),
        bindings=(CatalogueBinding(str(path), digest),),
        limitations=(
            "Retained reference geometry only. No prototype, physical-fit "
            "or production acceptance.",
        ),
        metadata_json=_encoded({
            "project_status": "reference-only",
            "intended_uses": ["private-development"],
            "production_geometry_authorized": False,
            "acceptance": "NO_NEW_ACCEPTANCE",
            "source_codes": [source_code],
        }),
    )


def read_reviewed_s1_model(model_path: str | Path) -> CatalogueChair:
    """Read the exact retained S1 components for a reference preview."""
    return _read_reviewed_model(
        Path(model_path).absolute(), "S1", 150_989, S1_MODEL_SHA256,
        L1_RUN, L1_CONTEXT, 1,
    )


def read_b8_closure_batch_models(model_directory: str | Path) -> tuple:
    """Return the three exact copied models without opening CAD documents."""
    folder = Path(model_directory).absolute()
    if not folder.is_dir() or folder.resolve() != folder:
        raise CatalogueChairError(
            "The model folder must be an existing directory without links."
        )
    return (
        read_reviewed_s1_model(folder / "S1.FCStd"),
        read_b8_l1_model(folder / "L1.FCStd"),
        _read_reviewed_model(
            folder / "S1J.FCStd", "S1J", 285_845, S1J_MODEL_SHA256,
            S1J_RUN, S1J_CONTEXT, 7,
        ),
    )
