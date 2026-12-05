"""Show the L1 chairs assigned to Normal B8 timbers S11 and T1."""

from tracktemplate.adapters.freecad.b8_heel_preview import _guide
from tracktemplate.adapters.freecad.chair_catalogue_placement_preview import (
    _L1_SOURCE_NAMES,
    _prepare_catalogue_family,
)
from tracktemplate.adapters.freecad.chair_reference_preview import (
    _materialise_preview,
)
from tracktemplate.application.b8_l1_source import (
    L1_CONTEXT,
    L1_MODEL_SHA256,
    L1_RUN,
    read_b8_l1_model,
)
from tracktemplate.domain.single_rail_placement import (
    SingleRailPlacement,
    prepare_single_rail_placements,
)


_RAIL_SLUGS = (
    "main-side-stock-rail", "curved-switch-and-closure-rail",
    "straight-switch-and-closure-rail", "turnout-side-stock-rail",
)


def _heel_closure_placements(placements):
    placements = prepare_single_rail_placements(placements)
    entity_id, _, _ = placements[0].timber_id.rpartition(":timber:")
    expected = {
        (f"{entity_id}:chair:{timber.lower()}:{rail}",
         f"{entity_id}:rail:{rail}", f"{entity_id}:timber:{timber}")
        for timber in ("S11", "T1")
        for rail in _RAIL_SLUGS
    }
    actual = {
        (value.position_id, value.rail_id, value.timber_id)
        for value in placements
    }
    if not entity_id or actual != expected:
        raise ValueError("The B8 preview requires four L1 chairs per timber.")
    if any(
        value.family != "L1" or any(
            frame.origin_mm[2] != 0.0
            for frame in (value, *value.fixing_frames)
        )
        for value in placements
    ):
        raise ValueError("The B8 preview requires flat L1 chair frames.")
    return placements


def create_b8_heel_closure_preview(
    model_path, road, placements, verify_source,
):
    """Place the retained L1 components in a detached reference preview."""
    if not callable(verify_source):
        raise TypeError("B8 L1 preview requires live source verification.")
    placements = _heel_closure_placements(placements)
    prepared = read_b8_l1_model(model_path)
    context = (_guide(road["rails"]), _guide(road["timbers"]))
    receipt = {"coverage_summary": "S11 and T1"}
    _, layer_specs, prepare_layers = _prepare_catalogue_family(
        prepared.catalogue_path, placements, context, receipt,
        family="L1", placement_type=SingleRailPlacement,
        model_sha256=L1_MODEL_SHA256, source_names=_L1_SOURCE_NAMES,
        run=L1_RUN, source_context=L1_CONTEXT, prepared_selection=prepared,
        source_handing="LH",
    )

    def prepare_preview():
        layers, result, verify_layers = prepare_layers()
        return layers, dict(result, chair_count=len(placements)), verify_layers

    def verify_inputs():
        verify_source()
        if read_b8_l1_model(prepared.model_path) != prepared:
            raise ValueError("The reviewed L1 model changed during preview.")

    return _materialise_preview(
        "B8HeelClosure", receipt, layer_specs, prepare_preview, verify_inputs,
        title_suffix="L1 chair preview", label_prefix="B8",
    )
