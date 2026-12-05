"""Show one retained S1 chair in a detached C9.25 reference preview."""

from dataclasses import asdict

from tracktemplate.adapters.freecad.b8_heel_preview import _guide
from tracktemplate.adapters.freecad.chair_catalogue_placement_preview import (
    _S1_SOURCE_NAMES,
    _prepare_catalogue_family,
)
from tracktemplate.adapters.freecad.chair_reference_preview import (
    _materialise_preview,
)
from tracktemplate.application.b8_closure_batch_source import (
    S1_MODEL_SHA256,
    read_reviewed_s1_model,
)
from tracktemplate.domain.rea_turnout import ReaTurnoutSpecification
from tracktemplate.domain.single_rail_placement import (
    SingleRailPlacement,
    prepare_single_rail_placements,
)


def create_c925_s1_preview(model_path, road, placement, verify_source):
    """Place the reviewed S1 at T4 on the current main-side stock rail."""
    if not callable(verify_source):
        raise TypeError("The C9.25 preview requires live source verification.")
    placements = prepare_single_rail_placements((placement,))
    placement, = placements
    entity_id, _, _ = placement.timber_id.rpartition(":timber:")
    rail = "main-side stock rail"
    rail_slug = rail.replace(" ", "-")
    if not (
        entity_id
        and placement.family == "S1"
        and placement.position_id == f"{entity_id}:chair:t4:{rail_slug}"
        and placement.rail_id == f"{entity_id}:rail:{rail_slug}"
        and placement.timber_id == f"{entity_id}:timber:T4"
        and all(frame.origin_mm[2] == 0.0
                for frame in (placement, *placement.fixing_frames))
        and road.get("source_specification")
        == asdict(ReaTurnoutSpecification("C", 9.25))
    ):
        raise ValueError("The preview requires the flat C9.25 T4 S1 frame.")
    rails = [row for row in road["rails"]
             if row["name"] == f"{rail} gauge face"]
    timbers = [row for row in road["timbers"] if row["identifier"] == "T4"]
    if len(rails) != 1 or len(timbers) != 1:
        raise ValueError("The C9.25 T4 and stock rail guides are required.")

    verify_source()
    prepared = read_reviewed_s1_model(model_path)
    context = (_guide(rails), _guide(timbers))
    receipt = {"coverage_summary": f"T4 {rail}"}
    _, layer_specs, prepare_layers = _prepare_catalogue_family(
        prepared.catalogue_path, placements, context, receipt,
        family="S1", placement_type=SingleRailPlacement,
        model_sha256=S1_MODEL_SHA256, source_names=_S1_SOURCE_NAMES,
        run=prepared.run, source_context=prepared.context,
        prepared_selection=prepared, source_handing="LH",
    )

    def verify_inputs():
        verify_source()
        if read_reviewed_s1_model(prepared.model_path) != prepared:
            raise ValueError("The reviewed S1 model changed during preview.")

    return _materialise_preview(
        "C925S1", receipt, layer_specs, prepare_layers, verify_inputs,
        title_suffix="S1 chair reference preview", label_prefix="C9.25",
    )
