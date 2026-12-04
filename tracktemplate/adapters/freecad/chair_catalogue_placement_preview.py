"""Place retained private chair assemblies without rebuilding geometry.

The fixed catalogue supplies chair-local model-mm B-reps. Each copied
component receives one outer proper track-frame transform. The source
display rail is accounted for but is not placed as part of the chair.
"""

import json
import math

import Part

from tracktemplate.adapters.freecad.chair_catalogue_preview import (
    _PLACEMENT_SERIALISATION_ROUNDOFF,
    _component_colour,
    _import_components,
    _measure_shape,
    _same_presented_shape,
)
from tracktemplate.adapters.freecad.chair_reference_preview import (
    _context_layers,
    _host_placement,
    _materialise_preview,
    _measure_layer,
    _placements,
)
from tracktemplate.application.chair_catalogue import (
    prepare_catalogue_chair,
    verify_catalogue_sources,
)
from tracktemplate.application.chair_pair_catalogue import (
    CONTEXT_IDS,
    prepare_paired_catalogue,
    verify_paired_catalogue,
)
from tracktemplate.application.chair_crossing_pair_catalogue import (
    CROSSING_PAIR_CONTEXT_IDS,
    CROSSING_SPLIT_CONTEXT_IDS,
    prepare_crossing_pair_catalogue,
    prepare_crossing_split_catalogue,
    verify_crossing_pair_catalogue,
    verify_crossing_split_catalogue,
)
from tracktemplate.application.chair_crossing_zy_catalogue import (
    ZY_CONTEXT_IDS,
    prepare_zy_catalogue,
    verify_zy_catalogue,
)
from tracktemplate.domain.chair_placement import (
    PairedChairPlacement,
    PPlacement,
    S1JPlacement,
    S1Placement,
)
from tracktemplate.domain.central_check_placement import (
    CentralCheckPlacement,
    prepare_central_check_placements,
)
from tracktemplate.domain.check_end_placement import (
    CheckEndPlacement,
    prepare_check_end_placements,
)
from tracktemplate.domain.single_rail_placement import (
    SingleRailPlacement,
    prepare_single_rail_placements,
)


_P_MODEL_SHA256 = (
    "939ddccacbea0605048277a6f207957a31fe76684a039a6c2bd0f41f3bc94ae7"
)
_P_SOURCE_NAMES = (
    "base_plinth", "slide_seat", "outer", "display_rail",
    "SourceFixing", "SourceFixing001", "SourceFixing002", "SourceFixing003",
    "SourceFixing004", "SourceFixing005", "SourceFixing006",
    "SourceFixing007", "SourceFixing008", "SourceFixing009",
    "SourceFixing010", "SourceFixing011", "SourceFixing012",
    "SourceFixing013", "SourceFixing014", "SourceFixing015",
    "SourceFixing016", "SourceFixing017", "SourceFixing018",
)
_S1J_MODEL_SHA256 = (
    "fd5cb5ffa9fa2004ef2930ab9280b4e906175b9233364448d07d8ef63c212c4b"
)
_S1J_SOURCE_NAMES = (
    "base_plinth", "seat", "outer", "inner", "key", "display_rail",
    "SourceFixing", "SourceFixing001", "SourceFixing002", "SourceFixing003",
    "SourceFixing004", "SourceFixing005", "SourceFixing006",
    "SourceFixing007", "SourceFixing008", "SourceFixing009",
    "SourceFixing010", "SourceFixing011",
)
_S1_MODEL_SHA256 = (
    "a3c8c99a67d9f18b0ee5668400a8bf94f9f39fa641a22da7477141b74cc120eb"
)
_L1_MODEL_SHA256 = (
    "a0289c046b6ae8cb1e2df88a8f6a1f3f0dc79f7a0ae1870d0b3b13154e0eb042"
)
_CC_MODEL_SHA256 = (
    "b28b574a517e677c86fc35e26cab9a966e41504cb2242968db45e7c07ac81637"
)
_CC_FIXING_NAMES = ("SourceFixing",) + tuple(
    f"SourceFixing{index:03d}" for index in range(1, 16)
)
_CHECK_END_MODELS = (
    ("CCL", "692a8cfbe6845fd9fce4e8b471f1ec37d5388366c6451f9bff2d65601dbccb3d"),
    ("CCR", "d594dfb2f387c2b2a0360863ea8dcc30cd2057ed06095f8eb1e49a9421282fa7"),
)
_CHECK_END_CONTEXT_SHA256 = (
    "4c6d059f99889cb292fc028783d2ee425b7493540e6b22b80f55961df543d2ef"
)
_CHECK_END_SEAT_KEY_NAMES = ("c06_CCSEATCK_CCSEATCK", "c07_CCKEY_CCKEY")
_CHECK_END_COMMON_NAMES = (
    "base_plinth", "c00_SCOUTJAW_SCOUTJAW", "c01_CCFIJAW_body",
    "c01_CCFIJAW_bevel_negative", "c01_CCFIJAW_bevel_positive",
    "c01_CCFIJAW_grip", "c01_CCFIJAW_stiffener",
    "c02_SCCCSEAT_SCCCSEAT", "c03_KEY_KEY",
)
_CHECK_END_NAMES = (
    ("CCL", _CHECK_END_COMMON_NAMES + (
        "c04_MA_body", "c04_MA_bevel_negative", "c04_MA_bevel_positive",
        "c04_MA_grip", "c04_MA_stiffener", "c05_MB_MB",
    ) + _CHECK_END_SEAT_KEY_NAMES + _CC_FIXING_NAMES),
    ("CCR", _CHECK_END_COMMON_NAMES + (
        "c04_MC_body", "c04_MC_bevel_negative", "c04_MC_bevel_positive",
        "c04_MC_grip", "c04_MC_stiffener", "c05_MD_MD",
    ) + _CHECK_END_SEAT_KEY_NAMES + _CC_FIXING_NAMES),
)
_S1_SOURCE_NAMES = (
    "Part_00", "Part_01", "Part_02", "Part_03", "Part_04",
    "SourceFixing", "SourceFixing001", "SourceFixing002", "SourceFixing003",
    "SourceFixing004", "SourceFixing005", "SourceFixing006",
    "SourceFixing007", "SourceFixing008", "SourceFixing009",
    "SourceFixing010", "SourceFixing011",
)
_L1_SOURCE_NAMES = tuple(f"Part_{index:02d}" for index in range(7)) + _CC_FIXING_NAMES
_CONTEXT_SPECS = (
    ("ReferenceRails", "rail context", (0.55, 0.58, 0.62)),
    ("ReferenceTimbers", "timber context", (0.55, 0.40, 0.25)),
)
_DISCRETE_FIELDS = (
    "shape_type", "solid_count", "shell_count", "face_count", "wire_count",
    "edge_count", "vertex_count", "maximum_kernel_tolerance_mm",
    "orientation", "valid", "all_solids_closed",
)


def _require(condition, message, *, family="P"):
    if not condition:
        raise ValueError(f"Private {family} catalogue placement: " + message)


def _prototype_state(shape, *, family="P"):
    """Keep geometry metrics independent of shared display triangulation."""
    measured = _measure_shape(shape)
    # GUI tessellation changes shared face caches. Shape.BoundBox can use
    # those polygons; geometry-based bounds retain the source invariant.
    box = shape.optimalBoundingBox(False, False)
    bounds = (box.XMin, box.YMin, box.ZMin,
              box.XMax, box.YMax, box.ZMax)
    _require(all(math.isfinite(value) for value in bounds),
             "nonfinite geometry-based prototype bounds", family=family)
    return dict(measured, bounds_mm=bounds)


def _verify_component(actual, expected, *, family="P"):
    """Retain native topology, direction, location and validity."""
    _require(_same_presented_shape(actual, expected),
             "component geometry, orientation or placement changed",
             family=family)
    observed = _measure_shape(actual)
    original = _measure_shape(expected)
    _require(all(observed[key] == original[key]
                 for key in _DISCRETE_FIELDS),
             "component topology or validity changed", family=family)
    return observed


def _source_identity(prepared, component):
    return {
        "source_name": component.name,
        "source_label": component.label,
        "source_identity": (prepared.model_sha256, component.name),
    }


def create_private_catalogue_p_preview(
    catalogue_path, placements, context_shapes, source_receipt, verify_source,
):
    """Create one unsaved private P view from confirmed source placements.

    The caller binds proper model-mm frames and copied rail/timber context
    to an unchanged source document. The fixed P/basic-04 catalogue and
    that document are checked again before the single transaction commits.
    Invalid inputs fail before document creation; later failures dispose
    only of this preview. No fit, production or phase acceptance follows.
    """
    return _create_private_catalogue_preview(
        catalogue_path, placements, context_shapes, source_receipt,
        verify_source, family="P", placement_type=PPlacement,
        model_sha256=_P_MODEL_SHA256, source_names=_P_SOURCE_NAMES,
    )


def create_private_catalogue_s1j_preview(
    catalogue_path, placements, context_shapes, source_receipt, verify_source,
):
    """Create one unsaved private S1J view from confirmed joint placements.

    Proper model-mm frames place the fixed S1J/basic-04 components once.
    Source checks, the transaction and preview disposal use the P lifecycle.
    No geometry is rebuilt and no fit or production acceptance follows.
    """
    return _create_private_catalogue_preview(
        catalogue_path, placements, context_shapes, source_receipt,
        verify_source, family="S1J", placement_type=S1JPlacement,
        model_sha256=_S1J_MODEL_SHA256, source_names=_S1J_SOURCE_NAMES,
    )


def create_private_catalogue_l1_preview(
    catalogue_path, placements, context_shapes, source_receipt, verify_source,
):
    """Place retained L1 components through the existing private lifecycle.

    Each body and its four fixing frames keep their catalogue identities.
    This is an explicit unsaved snapshot, with no source-document mutation.
    """
    return _create_private_catalogue_preview(
        catalogue_path, placements, context_shapes, source_receipt,
        verify_source, family="L1", placement_type=SingleRailPlacement,
        model_sha256=_L1_MODEL_SHA256, source_names=_L1_SOURCE_NAMES,
        run="existing-02", source_context="retained-S1-L1-reference-package",
    )


def create_private_catalogue_cc_preview(
    catalogue_path, placements, context_shapes, source_receipt, verify_source,
    *, include_turnout_side=False,
):
    """Place fixed LH CC through the existing component lifecycle.

    The default retains three common main-side frames. The opt-in combines
    those with three qualified turnout-side bodies and indexed fixings.
    The caller qualifies the finite TO-001 source before this entry.
    """
    _require(type(include_turnout_side) is bool,
             "include_turnout_side must be a boolean", family="CC")
    prepared = prepare_catalogue_chair(
        catalogue_path, "CC", run="context-native-02",
    )
    _require(len(prepared.components) == 33
             and tuple(item.name for item in prepared.components[-16:])
             == _CC_FIXING_NAMES,
             "central CC component identities differ", family="CC")
    if include_turnout_side:
        if not callable(verify_source):
            raise TypeError("CC placement requires source verification")
        placements = prepare_central_check_placements(placements)
        expected = {
            (f"TO-001:chair:to-001-timber-{name.lower()}:{side}-stock-rail",
             f"TO-001:rail:{side}-stock-rail", f"TO-001:timber:{name}")
            for name in ("X2-Y", "X3-X", "X4-A")
            for side in ("main-side", "turnout-side")
        }
        _require({(p.position_id, p.rail_id, p.timber_id)
                  for p in placements} == expected,
                 "the six fixed TO-001 CC identities are required",
                 family="CC")
        receipt = json.loads(json.dumps(source_receipt, allow_nan=False))
        _require(isinstance(receipt, dict),
                 "source receipt must be a mapping", family="CC")
        owners = {identity for identity, _rail, _timber in expected}
        pairs = {(identity.replace("stock-rail", "check-rail"), identity)
                 for identity in owners}
        selected = receipt.get("selected_positions")
        shared = receipt.get("shared_supports")
        _require(
            receipt.get("turnout_id") == "TO-001"
            and receipt.get("analysis_position_count") == 168
            and receipt.get("selected_cc_count") == 6
            and receipt.get("represented_source_position_count") == 12
            and isinstance(selected, list) and len(selected) == 6
            and all(isinstance(item, dict) for item in selected)
            and {item.get("position_id") for item in selected} == owners
            and isinstance(shared, list) and len(shared) == 6
            and all(isinstance(item, dict) for item in shared)
            and {(item.get("position_id"), item.get("assembly_position_id"))
                 for item in shared} == pairs,
            "the six source-qualified CC pairs are required", family="CC",
        )
        _require(
            prepared.context.get("context_sha256")
            == "5291c5d1b350373d93d686feb3bad35c5e2dfb62347bfc5d9906bf2c81077b6d",
            "the qualified CC source context differs", family="CC",
        )
        prepared, specs, prepare = _prepare_catalogue_family(
            catalogue_path, placements, context_shapes, receipt,
            family="CC", placement_type=CentralCheckPlacement,
            model_sha256=_CC_MODEL_SHA256,
            source_names=tuple(item.name for item in prepared.components),
            run="context-native-02", source_context=prepared.context,
            prepared_selection=prepared,
        )

        def prepare_layers():
            layers, result, verify = prepare()
            # Only this exact LH cohort changes the inherited RH label.
            # Generic RH and XO callers retain their original receipt.
            result["fixing_angle_frame"] = (
                "uncurved-LH-source-before-common-host-rotation"
            )
            return layers, result, verify

        def verify_inputs():
            verify_source()
            verify_catalogue_sources(prepared)

        return _materialise_preview(
            "CC", receipt, specs, prepare_layers, verify_inputs,
            title_suffix="catalogue placements",
        )
    return _create_private_catalogue_preview(
        catalogue_path, placements, context_shapes, source_receipt,
        verify_source, family="CC", placement_type=PairedChairPlacement,
        model_sha256=_CC_MODEL_SHA256,
        source_names=tuple(item.name for item in prepared.components),
        run="context-native-02", source_context=prepared.context,
    )


def create_private_catalogue_turnout_check_end_preview(
    catalogue_path, placements, context_shapes, source_receipt, verify_source,
):
    """Place three qualified LH check ends through one existing lifecycle.

    The caller supplies the unchanged six source records and finite support.
    This boundary independently binds the exact owners, families and models.
    The complete X1 turnout-side assembly remains outside this private view.
    """
    family = "TurnoutCheckEnds"

    def require(condition, message):
        _require(condition, message, family=family)

    if not callable(verify_source):
        raise TypeError("Turnout check ends require source verification")
    placements = prepare_check_end_placements(placements)
    targets = (("X1-Z", "main-side", "CCL", 14, 21, "ZY"),
               ("X5-B", "main-side", "CCR", 16, 25, "AB"),
               ("X5-B", "turnout-side", "CCL", 16, 25, "AB"))
    expected = {
        (f"TO-001:chair:to-001-timber-{timber.lower()}:{side}-stock-rail",
         f"TO-001:rail:{side}-stock-rail", f"TO-001:timber:{timber}", label)
        for timber, side, label, _code, _raw, _text in targets
    }
    require({(p.position_id, p.rail_id, p.timber_id, p.family)
             for p in placements} == expected,
            "the three fixed TO-001 check-end identities are required")
    receipt = json.loads(json.dumps(source_receipt, allow_nan=False))
    require(isinstance(receipt, dict), "source receipt must be a mapping")
    selected = receipt.get("selected_positions")
    shared = receipt.get("shared_supports")
    owners = {identity for identity, _rail, _timber, _label in expected}
    require(
        receipt.get("turnout_id") == "TO-001"
        and receipt.get("analysis_position_count") == 168
        and receipt.get("selected_check_end_count") == 3
        and receipt.get("represented_source_position_count") == 6
        and receipt.get("selected_family_counts") == {"CCL": 2, "CCR": 1}
        and isinstance(selected, list) and len(selected) == 3
        and all(isinstance(item, dict) for item in selected)
        and {item.get("position_id") for item in selected} == owners
        and isinstance(shared, list) and len(shared) == 3
        and all(isinstance(item, dict) for item in shared)
        and {(item.get("position_id"), item.get("assembly_position_id"))
             for item in shared}
        == {(identity.replace("stock-rail", "check-rail"), identity)
            for identity in owners},
        "the three source-qualified stock/check pairs are required",
    )
    models = dict(_CHECK_END_MODELS)
    records = {item["position_id"]: item for item in selected}
    for timber, side, label, code, raw_code, raw_label in targets:
        owner = (f"TO-001:chair:to-001-timber-{timber.lower()}:"
                 f"{side}-stock-rail")
        record = records[owner]
        originals = record.get("original_positions")
        require(
            record.get("family") == label
            and record.get("prototype_timber_identifier") == timber
            and record.get("source_chair_code") == code
            and record.get("source_rail_code")
            == (1 if side == "main-side" else 4)
            and record.get("source_model_sha256") == models[label]
            and record.get("source_context_sha256") == _CHECK_END_CONTEXT_SHA256
            and isinstance(originals, list) and len(originals) == 2
            and all(isinstance(item, dict) for item in originals),
            "the check-end family or source binding differs",
        )
        for role, original in zip(("stock", "check"), originals):
            require(
                original.get("stable_chair_position_identity")
                == owner.replace("stock-rail", role + "-rail")
                and original.get("rail_identity")
                == f"TO-001:rail:{side}-{role}-rail"
                and original.get("timber_identity") == f"TO-001:timber:{timber}"
                and original.get("chair_code")
                == (raw_code if role == "stock" else 15)
                and original.get("chair_code_label")
                == (raw_label if role == "stock" else "CC"),
                "the original stock/check identities or raw labels differ",
            )
    selections = []
    layer_specs = _CONTEXT_SPECS
    for label, digest in _CHECK_END_MODELS:
        prepared = prepare_catalogue_chair(
            catalogue_path, label, run="context-native-02",
        )
        require(isinstance(prepared.context, dict)
                and prepared.context.get("context_sha256")
                == _CHECK_END_CONTEXT_SHA256,
                "the qualified check-end source context differs")
        prepared, specs, prepare = _prepare_catalogue_family(
            catalogue_path, tuple(p for p in placements if p.family == label),
            None, receipt, family=label, placement_type=CheckEndPlacement,
            model_sha256=digest, source_names=dict(_CHECK_END_NAMES)[label],
            run="context-native-02", source_context=prepared.context,
            prepared_selection=prepared,
        )
        prefixed = tuple((label + "_" + name, title, colour)
                         for name, title, colour in specs)
        layer_specs += prefixed
        selections.append((label, prepared, prefixed, prepare))

    def prepare_layers():
        layers = _context_layers(context_shapes)
        families, verifiers = {}, []
        for label, _prepared, specs, prepare in selections:
            components, result, verify = prepare()
            start = len(layers)
            layers += components
            verifiers.append((start, len(layers), verify))
            result.pop("source_receipt")
            result["family"] = label
            # Only this independently qualified LH cohort changes the label.
            # The generic preparation contract and RH receipts stay unchanged.
            result["fixing_angle_frame"] = (
                "uncurved-LH-source-before-common-host-rotation"
            )
            result["layers"] = [dict(_measure_layer(shape), name=spec[0])
                                for spec, shape in zip(specs, components)]
            families[label] = result
        result = {
            "contract_id": "tracktemplate.private-catalogue-turnout-check-ends.v1",
            "source_receipt": receipt, "families": families,
            "family_count": len(families), "placement_count": len(placements),
            "component_count": sum(item["component_count"]
                                   for item in families.values()),
            "layer_count": len(layers),
            "solid_count": sum(item["solid_count"]
                               for item in families.values()),
            "layers": [dict(_measure_layer(shape), name=spec[0])
                       for spec, shape in zip(layer_specs, layers)],
            "project_status": "reference-only",
            "intended_uses": ["private-development"],
            "production_geometry_authorized": False,
            "length_unit": "mm", "length_basis": "model",
            "scale_denominator": "76.2",
            "placement": "source-check-end-component-frames.v1",
            "fixing_angle_frame": "uncurved-LH-source-before-common-host-rotation",
            "fixing_head_rotation_rad": 0.0, "random_export_parity": False,
            "templot_global_fixing_angle_parity": False,
            "geometry_rebuilt": False,
            "track_placements_added": len(placements),
            "limits": [
                "Only three fixed TO-001 LH check-end assemblies are placed.",
                "The complete X1 turnout-side assembly remains excluded.",
                "No native, physical-fit, production, export or phase acceptance.",
                "Source overlaps and hidden mating closures remain.",
                "No source XML placement, scale or frame conversion reapplied.",
            ],
        }

        def verify_layers(stored):
            require(len(stored) == len(layers), "stored layer count changed")
            for actual, expected in zip(stored[:2], layers[:2]):
                require(_same_presented_shape(actual, expected),
                        "stored context geometry or placement changed")
                _measure_layer(actual)
                require(not actual.Faces and not actual.Solids
                        and len(actual.Edges) == len(expected.Edges),
                        "stored context is no longer the copied wires")
            for start, end, verify in verifiers:
                verify(stored[start:end])

        return layers, result, verify_layers

    def verify_inputs():
        verify_source()
        for _label, prepared, _specs, _prepare in selections:
            verify_catalogue_sources(prepared)

    return _materialise_preview(
        family, receipt, layer_specs, prepare_layers, verify_inputs,
        title_suffix="retained catalogue assemblies",
    )


def create_private_catalogue_turnout_zy_preview(
    catalogue_path, placements, context_shapes, source_receipt, verify_source,
):
    """Place one retained LH X1-Z model through the existing lifecycle.

    The strict source/model boundary admits one owner and one companion.
    Its saved components receive one proper outer frame, without geometry
    reconstruction or a change to generic LH/RH admission.
    """
    from tracktemplate.application.chair_crossing_zy_catalogue import (
        _TO_ZY_CONTEXT_SHA256,
        _TO_ZY_FIXING_SHA256,
        _TO_ZY_MODEL_SHA256,
        _TO_ZY_SOURCE_NAMES,
        _TO_ZY_STATION_MM,
        prepare_turnout_zy_catalogue,
        verify_turnout_zy_catalogue,
    )

    def require(condition, message):
        _require(condition, message, family="TurnoutZY")

    if not callable(verify_source):
        raise TypeError("Turnout ZY placement requires source verification")
    values = _placements(placements, PairedChairPlacement)
    owner = "TO-001:chair:to-001-timber-x1-z:straight-switch-and-closure-rail"
    mate = "TO-001:chair:to-001-timber-x1-z:curved-switch-and-closure-rail"
    rail_id = "TO-001:rail:straight-switch-and-closure-rail"
    timber_id = "TO-001:timber:X1-Z"
    require(len(values) == 1 and values[0].position_id == owner
            and values[0].rail_id == rail_id
            and values[0].timber_id == timber_id
            and values[0].origin_mm[2] == 0.8,
            "the one fixed TO-001 ZY placement is required")
    receipt = json.loads(json.dumps(source_receipt, allow_nan=False))
    require(isinstance(receipt, dict), "source receipt must be a mapping")
    selected = receipt.get("selected_positions")
    require(
        receipt.get("turnout_id") == "TO-001"
        and all(type(receipt.get(key)) is int and receipt[key] == expected
                for key, expected in (
                    ("analysis_position_count", 168), ("selected_zy_count", 1),
                    ("represented_source_position_count", 2),
                    ("retained_research_key_direction_sign", 1),
                ))
        and type(receipt.get("retained_research_key_offset_mm")) in (int, float)
        and receipt["retained_research_key_offset_mm"] == 0
        and receipt.get("selected_family_counts") == {"ZY": 1}
        and receipt.get("shared_supports") == {mate: owner}
        and isinstance(selected, list) and len(selected) == 1
        and isinstance(selected[0], dict),
        "the exact owner/companion receipt and research key policy are required",
    )
    record = selected[0]
    require(
        record.get("position_id") == owner and record.get("family") == "ZY"
        and record.get("source_hand") == "LH"
        and type(record.get("source_rail_code")) is int
        and record["source_rail_code"] == 3
        and type(record.get("source_chair_code")) is int
        and record["source_chair_code"] == 21
        and record.get("prototype_timber_identifier") == "X1-Z"
        and record.get("source_station_mm") == _TO_ZY_STATION_MM
        and record.get("source_model_sha256") == _TO_ZY_MODEL_SHA256
        and record.get("source_context_sha256") == _TO_ZY_CONTEXT_SHA256
        and record.get("fixing_recipe_sha256") == _TO_ZY_FIXING_SHA256,
        "the fixed LH ZY source/model binding differs",
    )
    for field, identity, rail in (
        ("original_position", owner, rail_id),
        ("original_companion", mate,
         "TO-001:rail:curved-switch-and-closure-rail"),
    ):
        original = record.get(field)
        require(
            isinstance(original, dict)
            and original.get("stable_chair_position_identity") == identity
            and original.get("rail_identity") == rail
            and original.get("timber_identity") == timber_id
            and original.get("parent_turnout_identity") == "TO-001"
            and original.get("handedness") == "Left-hand"
            and type(original.get("chair_code")) is int
            and original["chair_code"] == 21
            and original.get("chair_code_label") == "ZY"
            and original.get("special_assignment_deferred") is True
            and original.get("deliberate_omission") is False
            and type(original.get("key_direction_sign")) is int
            and original["key_direction_sign"] == 0
            and original.get("key_orientation")
            == "requires confirmation from the final special-chair subtype and keying arrangement",
            "the original ZY identity, raw assignment or unresolved key differs",
        )
    prepared = prepare_turnout_zy_catalogue(catalogue_path)
    prepared, specs, prepare = _prepare_catalogue_family(
        catalogue_path, values, context_shapes, receipt,
        family="ZY", placement_type=PairedChairPlacement,
        model_sha256=_TO_ZY_MODEL_SHA256, source_names=_TO_ZY_SOURCE_NAMES,
        run="context-native-02", source_context=prepared.context,
        prepared_selection=prepared,
    )

    def prepare_layers():
        layers, result, verify = prepare()
        result.pop("source_receipt")
        # This wrapper qualifies the handed whole model, not the generic
        # helper's SingleRail-only LH component-frame option.
        result.update(
            placement="source-paired-common-timber-frame.v1",
            source_hand="LH", source_rail_code=3,
            retained_research_key_direction_sign=1,
            retained_research_key_offset_mm=0,
        )
        report = {
            **result,
            "contract_id": "tracktemplate.private-catalogue-turnout-zy.v1",
            "source_receipt": receipt, "families": {"ZY": result},
            "family_count": 1,
        }
        return layers, report, verify

    def verify_inputs():
        verify_source()
        verify_turnout_zy_catalogue(prepared)

    return _materialise_preview(
        "TurnoutZY", receipt, specs, prepare_layers, verify_inputs,
        title_suffix="retained catalogue assembly",
    )


def create_private_catalogue_turnout_crossing_preview(
    catalogue_path, placements, context_shapes, source_receipt, verify_source,
):
    """Place four fixed LH assemblies through one existing owned lifecycle.

    Retained model placements already include source geometry and fixing
    normalization. Each component receives its common outer frame once.
    Four separately verified slices share two copied context layers.
    """
    from tracktemplate.application.chair_crossing_pair_catalogue import (
        _TO_CROSSING_BINDINGS,
        prepare_turnout_crossing_catalogue,
        verify_turnout_crossing_catalogue,
    )

    family = "TurnoutCrossings"

    def require(condition, message):
        _require(condition, message, family=family)

    if not callable(verify_source):
        raise TypeError("Turnout crossing placement requires source verification")
    families = tuple(label for label, _spec in _TO_CROSSING_BINDINGS)
    require(isinstance(placements, dict) and tuple(placements) == families,
            "the four ordered LH crossing families are required")
    groups = {label: _placements(placements[label], PairedChairPlacement)
              for label in families}
    receipt = json.loads(json.dumps(source_receipt, allow_nan=False))
    require(isinstance(receipt, dict), "source receipt must be a mapping")
    selected = receipt.get("selected_positions")
    counts = receipt.get("selected_family_counts")
    require(
        receipt.get("turnout_id") == "TO-001"
        and all(type(receipt.get(key)) is int and receipt[key] == expected
                for key, expected in (
                    ("analysis_position_count", 168),
                    ("selected_crossing_count", 4),
                    ("represented_source_position_count", 8),
                    ("retained_research_key_direction_sign", 1),
                ))
        and type(receipt.get("retained_research_key_offset_mm"))
        in (int, float) and receipt["retained_research_key_offset_mm"] == 0
        and isinstance(counts, dict) and counts == dict.fromkeys(families, 1)
        and all(type(value) is int for value in counts.values())
        and isinstance(selected, list) and len(selected) == 4
        and all(isinstance(record, dict) for record in selected),
        "the four source assemblies and retained research key are required",
    )
    raw_codes = {"XA": (23, "XA"), "AA": (25, "AB"),
                 "CD": (26, "BB/BC"), "DD": (27, "CD")}
    shared = {}
    for (label, specification), record in zip(_TO_CROSSING_BINDINGS, selected):
        (name, code, station, model_hash, context_hash, fixing_hash,
         _centres, _names) = specification
        rail_names = (("turnout-side wing rail", "main-side wing rail")
                      if label in ("XA", "AA") else
                      ("vee point rail", "vee splice rail"))
        identities = tuple(
            "TO-001:chair:to-001-timber-" + name.lower() + ":"
            + rail.replace(" ", "-") for rail in rail_names
        )
        owner, companion = identities
        timber_id = "TO-001:timber:" + name
        rail_id = "TO-001:rail:" + rail_names[0].replace(" ", "-")
        values = groups[label]
        require(len(values) == 1 and values[0].position_id == owner
                and values[0].rail_id == rail_id
                and values[0].timber_id == timber_id
                and values[0].origin_mm[2] == 0.8,
                "the crossing family and fixed placement identity differ")
        require(
            record.get("position_id") == owner
            and record.get("family") == label
            and record.get("source_rail_code") == 3
            and record.get("source_hand") == "LH"
            and record.get("source_chair_code") == code
            and record.get("source_station_mm") == station
            and record.get("source_model_sha256") == model_hash
            and record.get("source_context_sha256") == context_hash
            and record.get("fixing_recipe_sha256") == fixing_hash,
            "the crossing identity or retained recipe differs",
        )
        raw_code, raw_label = raw_codes[label]
        for field, identity, rail in zip(
            ("original_position", "original_companion"), identities, rail_names,
        ):
            original = record.get(field, {})
            require(
                isinstance(original, dict)
                and original.get("stable_chair_position_identity") == identity
                and original.get("rail_identity")
                == "TO-001:rail:" + rail.replace(" ", "-")
                and original.get("rail_name") == rail
                and original.get("timber_identity") == timber_id
                and original.get("parent_turnout_identity") == "TO-001"
                and original.get("handedness") == "Left-hand"
                and type(original.get("chair_code")) is int
                and original["chair_code"] == raw_code
                and original.get("chair_code_label") == raw_label
                and original.get("special_assignment_deferred") is True
                and original.get("deliberate_omission") is False
                and type(original.get("key_direction_sign")) is int
                and original["key_direction_sign"] == 0
                and original.get("key_orientation")
                == "requires confirmation from the final special-chair subtype and keying arrangement",
                "the original crossing record or unresolved key differs",
            )
        shared[companion] = owner
    require(receipt.get("shared_supports") == shared,
            "the four explicit source companion links differ")
    prepared_selections = prepare_turnout_crossing_catalogue(catalogue_path)
    selections = []
    layer_specs = _CONTEXT_SPECS
    for (label, specification), prepared in zip(
        _TO_CROSSING_BINDINGS, prepared_selections,
    ):
        _name, _code, _station, model_hash, _context, _fixing, _centres, names = (
            specification
        )
        prepared, specs, prepare = _prepare_catalogue_family(
            catalogue_path, groups[label], None, receipt,
            family=label, placement_type=PairedChairPlacement,
            model_sha256=model_hash, source_names=names,
            run="context-native-02", source_context=prepared.context,
            prepared_selection=prepared,
        )
        prefixed = tuple((label + "_" + name, title, colour)
                         for name, title, colour in specs)
        layer_specs += prefixed
        selections.append((label, prefixed, prepare))

    def prepare_layers():
        layers = _context_layers(context_shapes)
        reports, verifiers = {}, []
        for label, specs, prepare in selections:
            components, result, verify = prepare()
            start = len(layers)
            layers += components
            verifiers.append((start, len(layers), verify))
            result.pop("source_receipt")
            # Strict whole-model LH admission belongs to this wrapper;
            # the generic helper's existing handing guard stays unchanged.
            result.update(
                placement="source-paired-common-timber-frame.v1",
                source_hand="LH", source_rail_code=3,
                retained_research_key_direction_sign=1,
                retained_research_key_offset_mm=0,
                layers=[dict(_measure_layer(shape), name=spec[0])
                        for spec, shape in zip(specs, components)],
            )
            reports[label] = result
        result = {
            "contract_id": "tracktemplate.private-catalogue-turnout-crossings.v1",
            "source_receipt": receipt, "families": reports,
            "family_count": len(reports),
            "placement_count": sum(map(len, groups.values())),
            "component_count": sum(r["component_count"]
                                   for r in reports.values()),
            "layer_count": len(layers),
            "solid_count": sum(r["solid_count"] for r in reports.values()),
            "layers": [dict(_measure_layer(shape), name=spec[0])
                       for spec, shape in zip(layer_specs, layers)],
            "project_status": "reference-only",
            "intended_uses": ["private-development"],
            "production_geometry_authorized": False,
            "length_unit": "mm", "length_basis": "model",
            "scale_denominator": "76.2",
            "placement": "source-paired-common-timber-frame.v1",
            "source_hand": "LH", "source_rail_code": 3,
            "retained_research_key_direction_sign": 1,
            "retained_research_key_offset_mm": 0,
            "geometry_rebuilt": False,
            "track_placements_added": len(groups),
            "limits": [
                "Four fixed LH XA/AA/CD/DD assemblies; eight source identities.",
                "Whole BB and optional AA attachments remain excluded.",
                "Canonical key0 and original exclusions remain unchanged.",
                "No native, GUI, physical-fit, production, export or phase acceptance.",
                "No crop, shear, twist or source normalization reapplied.",
            ],
        }

        def verify_layers(stored):
            require(len(stored) == len(layers), "stored layer count changed")
            for actual, expected in zip(stored[:2], layers[:2]):
                require(_same_presented_shape(actual, expected),
                        "stored context geometry or placement changed")
                _measure_layer(actual)
                require(not actual.Faces and not actual.Solids
                        and len(actual.Edges) == len(expected.Edges),
                        "stored context is no longer the copied wires")
            for start, end, verify in verifiers:
                verify(stored[start:end])

        return layers, result, verify_layers

    def verify_inputs():
        verify_source()
        verify_turnout_crossing_catalogue(prepared_selections)

    return _materialise_preview(
        family, receipt, layer_specs, prepare_layers, verify_inputs,
        title_suffix="retained catalogue assemblies",
    )


def create_private_catalogue_turnout_block_preview(
    catalogue_path,
    placements,
    context_shapes,
    source_receipt,
    verify_source,
):
    """Place five fixed LH main-side blocks through the existing lifecycle.

    Each retained component receives its common outer frame exactly once.
    Five independently bound family slices share two copied context layers.
    Canonical key0 remains unresolved; the pinned models retain +1 keys.
    """
    from tracktemplate.application.chair_pair_catalogue import (
        _TO_MAIN_BLOCK_BINDINGS,
        _turnout_block_component_names,
        _verify_turnout_block_selection,
    )

    family = "TurnoutBlocks"

    def require_selection(condition, message):
        # Preserve the original selection diagnostic across the owner move.
        if not condition:
            raise ValueError("Private paired placement: " + message)

    def require(condition, message):
        _require(condition, message, family=family)

    if not callable(verify_source):
        raise TypeError("Turnout block placement requires source verification")
    bindings = dict(_TO_MAIN_BLOCK_BINDINGS)
    families = tuple(bindings)
    require(
        isinstance(placements, dict) and tuple(placements) == families,
        "the five ordered main-side block families are required",
    )
    groups = {
        label: _placements(placements[label], PairedChairPlacement)
        for label in families
    }
    receipt = json.loads(json.dumps(source_receipt, allow_nan=False))
    require(isinstance(receipt, dict), "source receipt must be a mapping")
    selected = receipt.get("selected_positions")
    require(
        receipt.get("turnout_id") == "TO-001"
        and all(
            type(receipt.get(key)) is int and receipt[key] == expected
            for key, expected in (
                ("analysis_position_count", 168),
                ("selected_block_count", 5),
                ("represented_source_position_count", 5),
                ("retained_research_key_direction_sign", 1),
            )
        )
        and type(receipt.get("retained_research_key_offset_mm"))
        in (int, float)
        and receipt["retained_research_key_offset_mm"] == 0
        and receipt.get("selected_family_counts") == dict.fromkeys(families, 1)
        and isinstance(selected, list)
        and len(selected) == 5
        and all(isinstance(record, dict) for record in selected)
        and not receipt.get("shared_supports"),
        "the five fixed source records and retained research key policy are required",
    )
    selections = []
    layer_specs = _CONTEXT_SPECS
    for number, label in enumerate(families, 1):
        name = "S" + str(number + 7)
        owner = (
            f"TO-001:chair:to-001-timber-{name.lower()}:main-side-stock-rail"
        )
        rail_id, timber_id = (
            "TO-001:rail:main-side-stock-rail",
            "TO-001:timber:" + name,
        )
        values = groups[label]
        require(
            len(values) == 1
            and values[0].position_id == owner
            and values[0].rail_id == rail_id
            and values[0].timber_id == timber_id
            and values[0].origin_mm[2] == 0.8,
            "the block family and fixed placement identity differ",
        )
        record = selected[number - 1]
        original = record.get("original_position", {})
        model_hash, context_hash, fixing_hash, station, _timber = bindings[
            label
        ]
        require(
            record.get("position_id") == owner
            and record.get("family") == label
            and record.get("source_rail_code") == 1
            and record.get("source_hand") == "LH"
            and record.get("source_station_mm")
            == station
            and record.get("source_branch")
            == ("closure" if number == 5 else "switch")
            and record.get("source_model_sha256") == model_hash
            and record.get("source_context_sha256") == context_hash
            and record.get("fixing_recipe_sha256") == fixing_hash
            and isinstance(original, dict)
            and original.get("stable_chair_position_identity") == owner
            and original.get("rail_identity") == rail_id
            and original.get("timber_identity") == timber_id
            and original.get("handedness") == "Left-hand"
            and type(original.get("chair_code")) is int
            and original["chair_code"] == (11 if number <= 2 else 12)
            and original.get("chair_code_label")
            == ("1P/2P" if number <= 2 else "3P-11P")
            and type(original.get("key_direction_sign")) is int
            and original["key_direction_sign"] == 0
            and original.get("key_orientation")
            == "requires a configurable key-direction policy",
            "the original block identity, recipe or unresolved key differs",
        )
        prepared = prepare_catalogue_chair(
            catalogue_path, label, run="context-native-02"
        )
        _verify_turnout_block_selection(
            prepared, label, require=require_selection,
        )
        prepared, specs, prepare = _prepare_catalogue_family(
            catalogue_path,
            values,
            None,
            receipt,
            family=label,
            placement_type=PairedChairPlacement,
            model_sha256=model_hash,
            source_names=_turnout_block_component_names(label),
            run="context-native-02",
            source_context=prepared.context,
            prepared_selection=prepared,
        )
        prefixed = tuple(
            (label + "_" + name, title, colour)
            for name, title, colour in specs
        )
        layer_specs += prefixed
        selections.append((label, prepared, prefixed, prepare))

    def prepare_layers():
        layers = _context_layers(context_shapes)
        reports, verifiers = {}, []
        for label, _prepared, specs, prepare in selections:
            components, result, verify = prepare()
            start = len(layers)
            layers += components
            verifiers.append((start, len(layers), verify))
            result.pop("source_receipt")
            # This wrapper qualifies the handed whole model; the generic
            # helper's SingleRail-only LH option and RH callers stay intact.
            result.update(
                placement="source-paired-common-timber-frame.v1",
                source_hand="LH",
                source_rail_code=1,
                retained_research_key_direction_sign=1,
                retained_research_key_offset_mm=0,
                layers=[
                    dict(_measure_layer(shape), name=spec[0])
                    for spec, shape in zip(specs, components)
                ],
            )
            reports[label] = result
        result = {
            "contract_id": "tracktemplate.private-catalogue-turnout-blocks.v1",
            "source_receipt": receipt,
            "families": reports,
            "family_count": len(reports),
            "placement_count": sum(map(len, groups.values())),
            "component_count": sum(
                r["component_count"] for r in reports.values()
            ),
            "layer_count": len(layers),
            "solid_count": sum(r["solid_count"] for r in reports.values()),
            "layers": [
                dict(_measure_layer(shape), name=spec[0])
                for spec, shape in zip(layer_specs, layers)
            ],
            "project_status": "reference-only",
            "intended_uses": ["private-development"],
            "production_geometry_authorized": False,
            "length_unit": "mm",
            "length_basis": "model",
            "scale_denominator": "76.2",
            "placement": "source-paired-common-timber-frame.v1",
            "source_hand": "LH",
            "source_rail_code": 1,
            "retained_research_key_direction_sign": 1,
            "retained_research_key_offset_mm": 0,
            "geometry_rebuilt": False,
            "track_placements_added": len(groups),
            "limits": [
                "Only five fixed LH main-side blocks; no empty-companion admission.",
                "Canonical key0 and original exclusions remain unchanged.",
                "No native, GUI, physical-fit, production, export or phase acceptance.",
                "No source XML placement, crop, shear, twist or normalisation reapplied.",
            ],
        }

        def verify_layers(stored):
            require(len(stored) == len(layers), "stored layer count changed")
            for actual, expected in zip(stored[:2], layers[:2]):
                require(
                    _same_presented_shape(actual, expected),
                    "stored context geometry or placement changed",
                )
                _measure_layer(actual)
                require(
                    not actual.Faces
                    and not actual.Solids
                    and len(actual.Edges) == len(expected.Edges),
                    "stored context is no longer the copied wires",
                )
            for start, end, verify in verifiers:
                verify(stored[start:end])

        return layers, result, verify_layers

    def verify_inputs():
        verify_source()
        for _label, prepared, _specs, _prepare in selections:
            verify_catalogue_sources(prepared)

    return _materialise_preview(
        family,
        receipt,
        layer_specs,
        prepare_layers,
        verify_inputs,
        title_suffix="retained catalogue assemblies",
    )


def create_private_catalogue_turnout_single_rail_preview(
    catalogue_path, placements, context_shapes, source_receipt, verify_source,
    *, include_r2_exit=False, include_crossing_tail=False,
    include_joint_exit=False,
):
    """Place fixed LH TO-001 assemblies with explicit source-qualified options.

    Exact source identities and indexed fixing frames are mandatory.
    Selected families share copied context and the existing transaction.
    This private snapshot gives no native-fit or production acceptance.
    """
    family = "TurnoutSingleRail"

    def require(condition, message):
        _require(condition, message, family=family)

    require(type(include_r2_exit) is bool, "include_r2_exit must be a boolean")
    require(type(include_crossing_tail) is bool,
            "include_crossing_tail must be a boolean")
    require(type(include_joint_exit) is bool,
            "include_joint_exit must be a boolean")
    if not callable(verify_source):
        raise TypeError("Turnout single rails require source verification")
    placements = prepare_single_rail_placements(placements)
    selected = (
        ("S13", "curved-switch-and-closure-rail", "L1"),
        ("S13", "turnout-side-stock-rail", "L1"),
        ("T1", "curved-switch-and-closure-rail", "L1"),
        ("T1", "turnout-side-stock-rail", "L1"),
        ("T2", "curved-switch-and-closure-rail", "L1"),
        ("T2", "turnout-side-stock-rail", "S1"),
        ("T14", "curved-switch-and-closure-rail", "L1"),
        ("S13", "main-side-stock-rail", "L1"),
        ("S13", "straight-switch-and-closure-rail", "L1"),
        ("T1", "main-side-stock-rail", "L1"),
        ("T1", "straight-switch-and-closure-rail", "L1"),
        ("T2", "straight-switch-and-closure-rail", "L1"),
    )
    if include_r2_exit:
        selected += (("R2", "vee-point-rail", "S1"),
                     ("R2", "vee-splice-rail", "S1"))
    if include_crossing_tail:
        selected += (
            ("X6-C", "main-side-stock-rail", "S1"),
            ("X6-C", "turnout-side-stock-rail", "S1"),
            ("X7-D", "main-side-stock-rail", "S1"),
            ("X7-D", "turnout-side-stock-rail", "S1"),
            ("X8-E", "main-side-stock-rail", "S1"),
            ("X8-E", "turnout-side-stock-rail", "S1"),
            ("X9-F", "vee-splice-rail", "L1"),
            ("X9-F", "vee-point-rail", "L1"),
        )
    if include_joint_exit:
        selected += (("X9-F", "main-side-stock-rail", "S1J"),
                     ("R1", "vee-splice-rail", "L1"),
                     ("R1", "vee-point-rail", "S1J"))
    expected = {
        (f"TO-001:chair:to-001-timber-{timber.lower()}:{rail}",
         f"TO-001:rail:{rail}", f"TO-001:timber:{timber}", label)
        for timber, rail, label in selected
    }
    require({(p.position_id, p.rail_id, p.timber_id, p.family)
             for p in placements} == expected,
            (f"the {len(selected)} fixed TO-001 single-rail identities are required"
             if include_crossing_tail or include_joint_exit else
             "the fourteen fixed TO-001 single-rail identities are required"
             if include_r2_exit else
             "the twelve fixed TO-001 single-rail identities are required"))
    receipt = json.loads(json.dumps(source_receipt, allow_nan=False))
    require(isinstance(receipt, dict), "source receipt must be a mapping")
    selections = []
    layer_specs = _CONTEXT_SPECS
    families = (
        ("L1", _L1_MODEL_SHA256, _L1_SOURCE_NAMES),
        ("S1", _S1_MODEL_SHA256, _S1_SOURCE_NAMES),
    )
    if include_joint_exit:
        families += (("S1J", _S1J_MODEL_SHA256, _S1J_SOURCE_NAMES),)
    for label, digest, names in families:
        prepared, specs, prepare = _prepare_catalogue_family(
            catalogue_path, tuple(p for p in placements if p.family == label),
            None, receipt, family=label, placement_type=SingleRailPlacement,
            model_sha256=digest, source_names=names,
            run="basic-04" if label == "S1J" else "existing-02",
            source_context=("fixed-basic-source-context" if label == "S1J"
                            else "retained-S1-L1-reference-package"),
            source_handing="LH",
        )
        prefixed = tuple((label + "_" + name, title, colour)
                         for name, title, colour in specs)
        layer_specs += prefixed
        selections.append((label, prepared, prefixed, prepare))

    def prepare_layers():
        layers = _context_layers(context_shapes)
        families = {}
        verifiers = []
        for label, _prepared, specs, prepare in selections:
            components, result, verify = prepare()
            start = len(layers)
            layers += components
            verifiers.append((start, len(layers), verify))
            result.pop("source_receipt")
            result["family"] = label
            result["layers"] = [dict(_measure_layer(shape), name=spec[0])
                                for spec, shape in zip(specs, components)]
            families[label] = result
        result = {
            "contract_id": (
                "tracktemplate.private-catalogue-turnout-single-rail.v1"
            ),
            "source_receipt": receipt,
            "families": families,
            "family_count": len(families),
            "placement_count": len(placements),
            "component_count": sum(item["component_count"]
                                   for item in families.values()),
            "layer_count": len(layers),
            "solid_count": sum(item["solid_count"]
                               for item in families.values()),
            "layers": [dict(_measure_layer(shape), name=spec[0])
                       for spec, shape in zip(layer_specs, layers)],
            "project_status": "reference-only",
            "intended_uses": ["private-development"],
            "production_geometry_authorized": False,
            "length_unit": "mm",
            "length_basis": "model",
            "scale_denominator": "76.2",
            "placement": "proper-source-component-frames-on-retained-brep",
            "geometry_rebuilt": False,
            "track_placements_added": len(placements),
            "limits": [
                (f"Only {len(selected)} fixed TO-001 single-rail positions are placed."
                 if include_crossing_tail else
                 "Only fourteen fixed TO-001 single-rail positions are placed."
                 if include_r2_exit else
                 "Only twelve fixed TO-001 single-rail positions are placed."),
                "No physical-fit, production, export or phase acceptance.",
                "Source overlaps and hidden mating closures remain.",
                "No source XML placement, scale or frame conversion reapplied.",
                "Unresolved key direction and original exclusions remain.",
            ],
        }

        def verify_layers(stored):
            require(len(stored) == len(layers), "stored layer count changed")
            for actual, expected in zip(stored[:2], layers[:2]):
                require(_same_presented_shape(actual, expected),
                        "stored context geometry or placement changed")
                _measure_layer(actual)
                require(not actual.Faces and not actual.Solids
                        and len(actual.Edges) == len(expected.Edges),
                        "stored context is no longer the copied wires")
            for start, end, verify in verifiers:
                verify(stored[start:end])

        return layers, result, verify_layers

    def verify_inputs():
        verify_source()
        for _label, prepared, _specs, _prepare in selections:
            verify_catalogue_sources(prepared)

    return _materialise_preview(
        family, receipt, layer_specs, prepare_layers, verify_inputs,
        title_suffix="retained catalogue assemblies",
    )


def _create_private_catalogue_preview(
    catalogue_path, placements, context_shapes, source_receipt, verify_source,
    *, family, placement_type, model_sha256, source_names,
    run="basic-04", source_context="fixed-basic-source-context",
):
    """Place one fixed family through the shared component lifecycle."""
    if not callable(verify_source):
        raise TypeError(f"{family} placement requires source verification")
    receipt = json.loads(json.dumps(source_receipt, allow_nan=False))
    prepared, layer_specs, prepare_layers = _prepare_catalogue_family(
        catalogue_path, placements, context_shapes, receipt,
        family=family, placement_type=placement_type,
        model_sha256=model_sha256, source_names=source_names,
        run=run, source_context=source_context,
    )

    def verify_inputs():
        verify_source()
        verify_catalogue_sources(prepared)

    return _materialise_preview(
        family, receipt, layer_specs, prepare_layers, verify_inputs,
        title_suffix="catalogue placements",
    )


def _prepare_catalogue_family(
    catalogue_path, placements, context_shapes, source_receipt,
    *, family, placement_type, model_sha256, source_names,
    run="basic-04", source_context="fixed-basic-source-context",
    prepared_selection=None, source_handing="RH", verify_rigid_reuse=False,
    derive_component=None,
):
    """Prepare one fixed assembly without creating a document.

    A whole-crossover caller supplies its shared context separately.
    Existing single-family callers keep their original context layers.
    """
    def require(condition, message):
        _require(condition, message, family=family)

    require(source_handing in ("RH", "LH"),
            "source handing must be RH or LH")
    require(source_handing == "RH" or placement_type is SingleRailPlacement,
            "LH source handing requires single-rail component frames")
    if verify_rigid_reuse:
        require(prepared_selection is not None and source_handing == "LH"
                and placement_type is SingleRailPlacement,
                "rigid reuse requires a reviewed LH single-rail selection")
    if derive_component is not None:
        require(verify_rigid_reuse and callable(derive_component),
                "derived components require a reviewed rigid selection")
    if placement_type is SingleRailPlacement:
        placements = prepare_single_rail_placements(placements)
        require(all(value.family == family for value in placements),
                "single-rail family differs from its component frames")
    elif placement_type is CheckEndPlacement:
        placements = prepare_check_end_placements(placements)
        require(all(value.family == family for value in placements),
                "check-end family differs from its component frames")
    else:
        placements = (prepare_central_check_placements(placements)
                      if placement_type is CentralCheckPlacement else
                      _placements(placements, placement_type))
    receipt = json.loads(json.dumps(source_receipt, allow_nan=False))
    require(isinstance(receipt, dict), "source receipt must be a mapping")
    # The whole-crossover caller obtains supplemental selections from the
    # repository-owned frozen reader. It verifies the complete set again
    # at the transaction boundary, with no caller-defined trust callback.
    prepared = (prepare_catalogue_chair(catalogue_path, family, run=run)
                if prepared_selection is None else prepared_selection)
    require(
        prepared.label == family and prepared.run == run
        and prepared.context == source_context
        and prepared.model_sha256 == model_sha256
        and tuple(item.name for item in prepared.components)
        == source_names,
        f"the fixed {family} catalogue component binding differs",
    )
    components = tuple(item for item in prepared.components
                       if item.name != "display_rail")
    excluded = tuple(item for item in prepared.components
                     if item.name == "display_rail")
    context_specs = _CONTEXT_SPECS if context_shapes is not None else ()
    layer_specs = context_specs + tuple(
        (item.name, item.label, _component_colour(item.label))
        for item in components
    )

    def verify_copy(actual, expected):
        if verify_rigid_reuse:
            require(_same_presented_shape(actual, expected),
                    "rigid copy geometry, orientation or placement changed")
        else:
            _verify_component(actual, expected, family=family)

    def prepare_layers():
        all_shapes, all_measurements = _import_components(prepared)
        require(len(all_shapes) == len(all_measurements)
                == len(prepared.components),
                "imported source component count changed")
        admitted = tuple(
            (component, shape, measured)
            for component, shape, measured in zip(
                prepared.components, all_shapes, all_measurements,
            ) if component.name != "display_rail"
        )
        prototype_records = tuple(
            dict(measured, **_source_identity(prepared, component))
            for component, _shape, measured in admitted
        )
        derivations = {}
        if derive_component is not None:
            derived = []
            for component, source, measured in admitted:
                shape, evidence = derive_component(component, source, measured)
                if evidence is None:
                    require(shape is source, "component changed without evidence")
                else:
                    require(shape is not source and not shape.isPartner(source),
                            "derived component shares the original geometry")
                    check = _measure_shape(shape, full_check=True)
                    require(check["solid_count"] == measured["solid_count"],
                            "derived component solid inventory changed")
                    derivations[component.name] = evidence
                derived.append((component, shape, measured))
            admitted = tuple(derived)
        prototypes = tuple(shape for _item, shape, _measured in admitted)
        original_metrics = tuple(_prototype_state(shape, family=family)
                                 for shape in prototypes)
        by_component = [[] for _item in components]
        placed_records = []
        for placement in placements:
            rigid = _host_placement(placement)
            measurements = []
            for index, (component, prototype, _measured) in enumerate(
                admitted,
            ):
                component_frame = placement
                if (isinstance(placement, (CentralCheckPlacement, CheckEndPlacement,
                                           SingleRailPlacement))
                        and component.name in _CC_FIXING_NAMES):
                    fixing_index = _CC_FIXING_NAMES.index(component.name) // 4
                    component_frame = placement.fixing_frames[fixing_index]
                elif (isinstance(placement, CheckEndPlacement)
                      and component.name in _CHECK_END_SEAT_KEY_NAMES):
                    component_frame = placement.check_frame
                component_rigid = (rigid if component_frame is placement
                                   else _host_placement(component_frame))
                # The shallow wrapper shares native geometry, not its location.
                # The B-rep already contains each fitting's local placement.
                shape = Part.Shape(prototype)
                target = component_rigid.multiply(prototype.Placement)
                shape.Placement = target
                require(shape.isPartner(prototype)
                        and shape.Orientation == prototype.Orientation,
                        "rigid placement changed native geometry")
                if verify_rigid_reuse:
                    # An exact native partner at the expected proper rigid
                    # location retains the fully checked prototype's solids.
                    matrix = tuple(shape.Placement.toMatrix().A)
                    intended = tuple(target.toMatrix().A)
                    box = shape.BoundBox
                    bounds = (box.XMin, box.YMin, box.ZMin,
                              box.XMax, box.YMax, box.ZMax)
                    require(all(map(math.isfinite,
                                    (*bounds, *matrix, *intended)))
                            and max(abs(a - b) for a, b in zip(
                                matrix, intended,
                            )) <= _PLACEMENT_SERIALISATION_ROUNDOFF,
                            "rigid occurrence location differs")
                    measured = dict(original_metrics[index], bounds_mm=bounds,
                                    placement_matrix=matrix)
                else:
                    measured = _measure_shape(shape)
                    require(all(measured[key] == original_metrics[index][key]
                                for key in _DISCRETE_FIELDS),
                            "rigid placement changed component invariants")
                measurements.append(dict(
                    measured, **_source_identity(prepared, component),
                    placement_identity=(placement.position_id,
                                        prepared.model_sha256, component.name),
                ))
                if isinstance(placement, (CentralCheckPlacement, CheckEndPlacement,
                                          SingleRailPlacement)):
                    measurements[-1].update(
                        origin_mm=component_frame.origin_mm,
                        x_axis=component_frame.x_axis,
                        y_axis=component_frame.y_axis,
                    )
                by_component[index].append(shape)
            placed_records.append({
                "position_id": placement.position_id,
                "rail_id": placement.rail_id,
                "timber_id": placement.timber_id,
                "origin_mm": placement.origin_mm,
                "x_axis": placement.x_axis,
                "y_axis": placement.y_axis,
                "components": measurements,
            })
        compounds = []
        measured_compounds = []
        for index, expected in enumerate(by_component):
            compound = Part.makeCompound(expected)
            if verify_rigid_reuse:
                measured = _measure_layer(compound)
                require(measured["solid_count"]
                        == len(placements) * original_metrics[index]["solid_count"],
                        "rigid layer solid count changed")
                measured_compounds.append(measured)
            else:
                _measure_shape(compound)
            children = compound.childShapes()
            require(len(children) == len(expected),
                    "component compound child count changed")
            for actual, original in zip(children, expected):
                verify_copy(actual, original)
            compounds.append(compound)
        require(original_metrics == tuple(
            _prototype_state(shape, family=family) for shape in prototypes
        ), "placement changed a shared source component")
        context = (_context_layers(context_shapes)
                   if context_shapes is not None else ())
        layers = context + tuple(compounds)
        if verify_rigid_reuse:
            layer_measurements = (
                [_measure_layer(shape) for shape in context] + measured_compounds
            )
            layer_records = [dict(measured, name=spec[0])
                             for spec, measured in zip(
                                 layer_specs, layer_measurements,
                             )]
        else:
            layer_records = [dict(_measure_layer(shape), name=spec[0])
                             for spec, shape in zip(layer_specs, layers)]
        result = {
            "contract_id": (
                f"tracktemplate.private-catalogue-{family.lower()}-placement.v1"
            ),
            "label": prepared.label,
            "run": prepared.run,
            "context": prepared.context,
            "catalogue_sha256": prepared.catalogue_sha256,
            "source_model_sha256": prepared.model_sha256,
            "source_model_path": prepared.model_path,
            "source_bindings": [
                {"path": item.path, "sha256": item.sha256}
                for item in prepared.bindings
            ],
            "source_metadata": prepared.metadata,
            "source_limitations": list(prepared.limitations),
            "source_receipt": receipt,
            "components": prototype_records,
            "placements": placed_records,
            "excluded_source_components": [{
                **_source_identity(prepared, item),
                "reason": "Source display rail is context, not a chair part.",
            } for item in excluded],
            "project_status": "reference-only",
            "intended_uses": ["private-development"],
            "production_geometry_authorized": False,
            "length_unit": "mm",
            "length_basis": "model",
            "scale_denominator": "76.2",
            "placement": "outer-proper-planar-frame-on-retained-brep",
            "component_count": len(components),
            "placement_count": len(placements),
            "layer_count": len(layers),
            "solid_count": sum(len(shape.Solids) for shape in compounds),
            "layers": layer_records,
            "geometry_rebuilt": False,
            "track_placements_added": len(placements),
            "limits": [
                f"Private fixed-source {family} placement; no physical-fit "
                "acceptance.",
                "No production, export, persistence or phase acceptance.",
                "Source overlaps and hidden mating closures remain.",
                "No source XML placement, scale or frame conversion "
                "reapplied.",
                "Unresolved key direction and original exclusions remain.",
            ],
        }
        if placement_type is CentralCheckPlacement:
            result.update(
                contract_id="tracktemplate.private-catalogue-cc-placement.v1",
                placement="source-central-check-component-frames.v1",
                fixing_head_rotation_rad=0.0, random_export_parity=False,
                fixing_angle_frame="uncurved-RH-source-before-common-host-rotation",
                templot_global_fixing_angle_parity=False,
            )
        if placement_type is CheckEndPlacement:
            result.update(
                placement="source-check-end-component-frames.v1",
                fixing_head_rotation_rad=0.0, random_export_parity=False,
                fixing_angle_frame="uncurved-RH-source-before-common-host-rotation",
                templot_global_fixing_angle_parity=False,
            )
        if placement_type is SingleRailPlacement:
            result.update(
                contract_id=f"tracktemplate.private-catalogue-{family.lower()}-source-placement.v1",
                placement="source-single-rail-component-frames.v1",
                fixing_head_rotation_rad=0.0, random_export_parity=False,
                fixing_angle_frame=(
                    f"uncurved-{source_handing}-source-before-common-host-rotation"
                ),
                templot_global_fixing_angle_parity=False,
            )
        if derive_component is not None:
            result["derived_components"] = derivations

        def verify_layers(stored):
            require(len(stored) == len(layers), "stored layer count changed")
            for index, (actual, expected) in enumerate(zip(stored, layers)):
                require(_same_presented_shape(actual, expected),
                        "stored layer geometry or placement changed")
                if index < len(context):
                    _measure_layer(actual)
                    require(not actual.Faces and not actual.Solids
                            and len(actual.Edges) == len(expected.Edges),
                            "stored context is no longer the copied wires")
                    continue
                verify_copy(actual, expected)
                children = actual.childShapes()
                originals = by_component[index - len(context)]
                require(len(children) == len(originals),
                        "stored component child count changed")
                for child, original in zip(children, originals):
                    verify_copy(child, original)
            require(original_metrics == tuple(
                _prototype_state(shape, family=family) for shape in prototypes
            ), "stored placement changed a shared source component")

        return layers, result, verify_layers

    return prepared, layer_specs, prepare_layers


def create_private_catalogue_crossover_preview(
    catalogue_path, placements_by_family, context_shapes, source_receipt,
    verify_source,
    *, paired_contexts_path=None, include_central_cc=False,
    include_check_ends=False, include_single_rail=False, correct_heel_l1=False,
    include_r2_exit=False, include_r1_exit=False,
    crossing_zy_contexts_path=None, crossing_pair_contexts_path=None,
    crossing_split_contexts_path=None,
):
    """Create one unsaved crossover view with qualified retained assemblies.

    Each family keeps its existing proper model-mm placement contract.
    The caller records every source position and evidenced exclusion.
    All families share one transaction and copied rail/timber context.
    No geometry, scale, source frame or key-direction policy is changed.
    """
    family = "Crossover"

    def require(condition, message):
        _require(condition, message, family=family)

    require(crossing_split_contexts_path is None
            or include_single_rail is True,
            "crossing split coverage requires the single-rail supplement")
    require(crossing_pair_contexts_path is None
            or include_single_rail is True,
            "crossing pair coverage requires the single-rail supplement")
    require(crossing_zy_contexts_path is None or include_single_rail is True,
            "ZY crossing coverage requires the single-rail supplement")
    require(type(include_r1_exit) is bool,
            "include_r1_exit requires an actual Boolean")
    require(not include_r1_exit or include_single_rail is True,
            "R1 exit coverage requires the single-rail supplement")
    require(type(include_r2_exit) is bool,
            "include_r2_exit requires an actual Boolean")
    require(not include_r2_exit or include_single_rail is True,
            "R2 exit coverage requires the single-rail supplement")
    require(type(correct_heel_l1) is bool,
            "correct_heel_l1 requires an actual Boolean")
    require(not correct_heel_l1 or include_single_rail is True,
            "heel correction requires the single-rail supplement")
    require(type(include_single_rail) is bool,
            "include_single_rail requires an actual Boolean")
    require(not include_single_rail or (
        include_check_ends is True and include_central_cc is True
        and paired_contexts_path is not None
    ), "single-rail coverage requires check ends, central CC and pairs")
    require(type(include_check_ends) is bool,
            "include_check_ends requires an actual Boolean")
    require(not include_check_ends or (include_central_cc is True
                                     and paired_contexts_path is not None),
            "check-end preview requires central CC and the paired supplement")
    require(type(include_central_cc) is bool,
            "include_central_cc requires an actual Boolean")
    require(not include_central_cc or paired_contexts_path is not None,
            "central CC requires the paired supplement")
    if not callable(verify_source):
        raise TypeError("Crossover placement requires source verification")
    paired = (() if paired_contexts_path is None
              else prepare_paired_catalogue(paired_contexts_path))
    zy = (() if crossing_zy_contexts_path is None
          else prepare_zy_catalogue(crossing_zy_contexts_path))
    crossing_pairs = (() if crossing_pair_contexts_path is None
                      else prepare_crossing_pair_catalogue(
                          crossing_pair_contexts_path,
                      ))
    crossing_splits = (() if crossing_split_contexts_path is None
                       else prepare_crossing_split_catalogue(
                           crossing_split_contexts_path,
                       ))
    expected_groups = {"S1", "S1J", "P"}
    if paired:
        expected_groups.update(CONTEXT_IDS)
    if include_central_cc:
        expected_groups.add("CC")
    if include_check_ends:
        expected_groups.update(family for family, _digest in _CHECK_END_MODELS)
    if include_single_rail:
        expected_groups.update(("SupplementS1", "SupplementS1J", "L1"))
    if zy:
        expected_groups.update(ZY_CONTEXT_IDS)
    if crossing_pairs:
        expected_groups.update(CROSSING_PAIR_CONTEXT_IDS)
    if crossing_splits:
        expected_groups.update(CROSSING_SPLIT_CONTEXT_IDS)
    require(isinstance(placements_by_family, dict)
            and set(placements_by_family) == expected_groups,
            "the complete qualified placement groups are required")
    receipt = json.loads(json.dumps(source_receipt, allow_nan=False))
    require(isinstance(receipt, dict), "source receipt must be a mapping")
    specifications = (
        ("S1", S1Placement, _S1_MODEL_SHA256, _S1_SOURCE_NAMES,
         "existing-02", "retained-S1-L1-reference-package"),
        ("S1J", S1JPlacement, _S1J_MODEL_SHA256, _S1J_SOURCE_NAMES,
         "basic-04", "fixed-basic-source-context"),
        ("P", PPlacement, _P_MODEL_SHA256, _P_SOURCE_NAMES,
         "basic-04", "fixed-basic-source-context"),
    )
    selections = []
    identities = set()
    layer_specs = _CONTEXT_SPECS
    for label, placement_type, digest, names, run, context in specifications:
        placements = _placements(placements_by_family[label], placement_type)
        ids = {placement.position_id for placement in placements}
        require(not identities.intersection(ids),
                "placement identities overlap between families")
        identities.update(ids)
        prepared, specs, prepare = _prepare_catalogue_family(
            catalogue_path, placements, None, receipt,
            family=label, placement_type=placement_type,
            model_sha256=digest, source_names=names,
            run=run, source_context=context,
        )
        prefixed = tuple((label + "_" + name, title, colour)
                         for name, title, colour in specs)
        layer_specs += prefixed
        selections.append((label, prepared, prefixed, prepare))
    for prepared in paired:
        context_id = prepared.run
        placements = _placements(placements_by_family[context_id],
                                 PairedChairPlacement)
        ids = {placement.position_id for placement in placements}
        require(len(placements) == 2 and not identities.intersection(ids),
                "paired placements are incomplete or overlap another group")
        identities.update(ids)
        _prepared, specs, prepare = _prepare_catalogue_family(
            paired_contexts_path, placements, None, receipt,
            family=prepared.label, placement_type=PairedChairPlacement,
            model_sha256=prepared.model_sha256,
            source_names=tuple(item.name for item in prepared.components),
            run=context_id, source_context=prepared.context,
            prepared_selection=prepared,
        )
        prefix = context_id.replace("-", "_")
        prefixed = tuple((prefix + "_" + name, title, colour)
                         for name, title, colour in specs)
        layer_specs += prefixed
        selections.append((context_id, prepared, prefixed, prepare))
    for prepared in (*zy, *crossing_pairs, *crossing_splits):
        context_id = prepared.run
        placements = _placements(placements_by_family[context_id],
                                 PairedChairPlacement)
        ids = {placement.position_id for placement in placements}
        require(len(placements) == 2 and not identities.intersection(ids),
                "crossing placements are incomplete or overlap another group")
        identities.update(ids)
        _prepared, specs, prepare = _prepare_catalogue_family(
            (crossing_zy_contexts_path if context_id in ZY_CONTEXT_IDS
             else crossing_pair_contexts_path
             if context_id in CROSSING_PAIR_CONTEXT_IDS
             else crossing_split_contexts_path), placements, None, receipt,
            family=prepared.label, placement_type=PairedChairPlacement,
            model_sha256=prepared.model_sha256,
            source_names=tuple(item.name for item in prepared.components),
            run=context_id, source_context=prepared.context,
            prepared_selection=prepared,
        )
        prefix = context_id.replace("-", "_")
        prefixed = tuple((prefix + "_" + name, title, colour)
                         for name, title, colour in specs)
        layer_specs += prefixed
        selections.append((context_id, prepared, prefixed, prepare))
    if include_central_cc:
        prepared = prepare_catalogue_chair(
            catalogue_path, "CC", run="context-native-02",
        )
        placements = prepare_central_check_placements(placements_by_family["CC"])
        ids = {placement.position_id for placement in placements}
        require(len(placements) == 12 and not identities.intersection(ids),
                "central CC placements are incomplete or overlap another group")
        require(len(prepared.components) == 33
                and tuple(item.name for item in prepared.components[-16:])
                == _CC_FIXING_NAMES,
                "central CC component identities differ")
        identities.update(ids)
        _prepared, specs, prepare = _prepare_catalogue_family(
            catalogue_path, placements, None, receipt,
            family="CC", placement_type=CentralCheckPlacement,
            model_sha256=_CC_MODEL_SHA256,
            source_names=tuple(item.name for item in prepared.components),
            run="context-native-02", source_context=prepared.context,
        )
        prefixed = tuple(("CC_" + name, title, colour)
                         for name, title, colour in specs)
        layer_specs += prefixed
        selections.append(("CC", prepared, prefixed, prepare))

    if include_check_ends:
        for family, digest in _CHECK_END_MODELS:
            prepared = prepare_catalogue_chair(
                catalogue_path, family, run="context-native-02",
            )
            placements = prepare_check_end_placements(placements_by_family[family])
            ids = {placement.position_id for placement in placements}
            require(len(placements) == 4 and not identities.intersection(ids),
                    "check-end placements are incomplete or overlap another group")
            require(prepared.context["context_sha256"] == _CHECK_END_CONTEXT_SHA256,
                    "check-end source context differs")
            identities.update(ids)
            _prepared, specs, prepare = _prepare_catalogue_family(
                catalogue_path, placements, None, receipt,
                family=family, placement_type=CheckEndPlacement,
                model_sha256=digest, source_names=dict(_CHECK_END_NAMES)[family],
                run="context-native-02", source_context=prepared.context,
            )
            prefixed = tuple((family + "_" + name, title, colour)
                             for name, title, colour in specs)
            layer_specs += prefixed
            selections.append((family, prepared, prefixed, prepare))

    if include_single_rail:
        single_specs = (
            ("SupplementS1", "S1", 18 if include_r2_exit else 14,
             _S1_MODEL_SHA256, _S1_SOURCE_NAMES,
             "existing-02", "retained-S1-L1-reference-package"),
            ("SupplementS1J", "S1J", 6 if include_r1_exit else 4,
             _S1J_MODEL_SHA256, _S1J_SOURCE_NAMES,
             "basic-04", "fixed-basic-source-context"),
            ("L1", "L1", (26 if correct_heel_l1 else 16)
             + (2 if include_r1_exit else 0),
             _L1_MODEL_SHA256, _L1_SOURCE_NAMES,
             "existing-02", "retained-S1-L1-reference-package"),
        )
        for group, family, count, digest, names, run, context in single_specs:
            placements = prepare_single_rail_placements(placements_by_family[group])
            ids = {placement.position_id for placement in placements}
            require(len(placements) == count and not identities.intersection(ids),
                    "single-rail placements are incomplete or overlap another group")
            identities.update(ids)
            prepared, specs, prepare = _prepare_catalogue_family(
                catalogue_path, placements, None, receipt,
                family=family, placement_type=SingleRailPlacement,
                model_sha256=digest, source_names=names,
                run=run, source_context=context,
            )
            prefixed = tuple((group + "_" + name, title, colour)
                             for name, title, colour in specs)
            layer_specs += prefixed
            selections.append((group, prepared, prefixed, prepare))

    def prepare_layers():
        layers = _context_layers(context_shapes)
        families = {}
        verifiers = []
        for label, _prepared, specs, prepare in selections:
            components, result, verify = prepare()
            start = len(layers)
            layers += components
            verifiers.append((start, len(layers), verify))
            result.pop("source_receipt")
            result["family"] = label
            result["layers"] = [dict(_measure_layer(shape), name=spec[0])
                                for spec, shape in zip(specs, components)]
            families[label] = result
        result = {
            "contract_id": ("tracktemplate.private-catalogue-crossover.v8"
                            if crossing_splits else
                            "tracktemplate.private-catalogue-crossover.v7"
                            if crossing_pairs else
                            "tracktemplate.private-catalogue-crossover.v6"
                            if zy else
                            "tracktemplate.private-catalogue-crossover.v5"
                            if include_single_rail else
                            "tracktemplate.private-catalogue-crossover.v4"
                            if include_check_ends else
                            "tracktemplate.private-catalogue-crossover.v3"
                            if include_central_cc else
                            "tracktemplate.private-catalogue-crossover.v2"),
            "source_receipt": receipt,
            "families": families,
            "family_count": len({item["label"] for item in families.values()}),
            "assembly_group_count": len(families),
            "placement_count": len(identities),
            "component_count": sum(item["component_count"]
                                   for item in families.values()),
            "layer_count": len(layers),
            "solid_count": sum(item["solid_count"]
                               for item in families.values()),
            "layers": [dict(_measure_layer(shape), name=spec[0])
                       for spec, shape in zip(layer_specs, layers)],
            "project_status": "reference-only",
            "intended_uses": ["private-development"],
            "production_geometry_authorized": False,
            "length_unit": "mm",
            "length_basis": "model",
            "scale_denominator": "76.2",
            "placement": "outer-proper-planar-frame-on-retained-brep",
            "geometry_rebuilt": False,
            "track_placements_added": len(identities),
            "limits": [
                "Only source-supported qualified assemblies are placed.",
                "Every other source position keeps its evidenced exclusion.",
                "No physical-fit, production, export or phase acceptance.",
                "Source overlaps and hidden mating closures remain.",
                "No source XML placement, scale or frame conversion "
                "reapplied.",
                "Unresolved key direction remains.",
            ],
        }
        if include_central_cc:
            result["placement"] = "proper-source-component-frames-on-retained-brep"

        def verify_layers(stored):
            require(len(stored) == len(layers), "stored layer count changed")
            for actual, expected in zip(stored[:2], layers[:2]):
                require(_same_presented_shape(actual, expected),
                        "stored context geometry or placement changed")
                _measure_layer(actual)
                require(not actual.Faces and not actual.Solids
                        and len(actual.Edges) == len(expected.Edges),
                        "stored context is no longer the copied wires")
            for start, end, verify in verifiers:
                verify(stored[start:end])

        return layers, result, verify_layers

    def verify_inputs():
        verify_source()
        for _label, prepared, _specs, _prepare in selections:
            if (prepared.run not in CONTEXT_IDS
                    and not (zy and prepared.run in ZY_CONTEXT_IDS)
                    and not (crossing_pairs and prepared.run
                             in CROSSING_PAIR_CONTEXT_IDS)
                    and not (crossing_splits and prepared.run
                             in CROSSING_SPLIT_CONTEXT_IDS)):
                verify_catalogue_sources(prepared)
        if paired:
            verify_paired_catalogue(paired)
        if zy:
            verify_zy_catalogue(zy)
        if crossing_pairs:
            verify_crossing_pair_catalogue(crossing_pairs)
        if crossing_splits:
            verify_crossing_split_catalogue(crossing_splits)

    return _materialise_preview(
        family, receipt, layer_specs, prepare_layers, verify_inputs,
        title_suffix="retained catalogue assemblies",
    )
