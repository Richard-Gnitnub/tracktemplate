#!/usr/bin/env python3
"""Adversarial checks for localised product-governance validators."""

from __future__ import annotations

import copy
import json
import re
from pathlib import Path
from typing import Callable

import validate_agent_guidance as agent_guidance
import validate_ontology as ontology
import validate_project_progress as progress
import validate_quality_assurance as quality_assurance
import validate_recovery_controls as recovery_controls


ROOT = Path(__file__).resolve().parents[1]
RESULT_PREFIX = "TRACKTEMPLATE_GOVERNANCE_MUTATION="
RESULTS: list[dict[str, str]] = []
PROTECTIONS: set[str] = set()


def read(relative_path: str) -> str:
    """Read one retained governance input."""
    return (ROOT / relative_path).read_text(encoding="utf-8")


def replace_once(text: str, old: str, new: str) -> str:
    """Replace exactly one mutation target."""
    if text.count(old) != 1:
        raise AssertionError(
            "mutation target must occur once, found {}: {!r}".format(
                text.count(old),
                old,
            )
        )
    return text.replace(old, new, 1)


def paragraph_containing(text: str, marker: str) -> str:
    """Return the raw Markdown paragraph containing one marker."""
    for match in re.finditer(
        r"(?:\A|\n\n)(.*?)(?=\n\n|\Z)",
        text,
        re.DOTALL,
    ):
        paragraph = match.group(1)
        if marker in paragraph:
            return paragraph
    raise AssertionError("paragraph mutation marker not found: " + marker)


def list_item_containing(text: str, marker: str) -> str:
    """Return one raw top-level Markdown list item and its wrapped lines."""
    for match in re.finditer(
        r"^- .*?(?=^- |\n\n|\Z)",
        text,
        re.DOTALL | re.MULTILINE,
    ):
        item = match.group(0).rstrip("\n")
        if marker in item:
            return item
    raise AssertionError("list-item mutation marker not found: " + marker)


def table_row_containing(text: str, marker: str) -> str:
    """Return one raw Markdown table row."""
    for line in text.splitlines():
        if line.startswith("|") and marker in line:
            return line
    raise AssertionError("table-row mutation marker not found: " + marker)


def blockquote_paragraph_containing(text: str, marker: str) -> str:
    """Return one contiguous non-empty Markdown blockquote paragraph."""
    lines = text.splitlines(keepends=True)
    for start, line in enumerate(lines):
        if line.startswith(">") and marker in line:
            end = start + 1
            while (
                end < len(lines)
                and lines[end].startswith(">")
                and lines[end].strip() != ">"
            ):
                end += 1
            return "".join(lines[start:end]).rstrip("\n")
    raise AssertionError("blockquote mutation marker not found: " + marker)


def expect_rejected(
    name: str,
    validator: Callable[[], None],
    expected_diagnostic: str,
    protection: str | None = None,
) -> None:
    """Require one in-memory semantic mutation to fail for its owning check."""
    try:
        validator()
    except AssertionError as error:
        diagnostic = str(error)
        if expected_diagnostic not in diagnostic:
            raise AssertionError(
                "{} failed for the wrong reason: {!r}".format(name, diagnostic)
            ) from error
        result = {
            "diagnostic": expected_diagnostic,
            "mutation": name,
            "protection": protection or name,
            "result": "rejected",
        }
        PROTECTIONS.add(result["protection"])
        RESULTS.append(result)
        print(RESULT_PREFIX + json.dumps(result, sort_keys=True))
        return
    raise AssertionError(name + " escaped its semantic validator")


def validate_product_vision_mutations() -> None:
    """Reject deletion, inversion, substitution and unrelated relocation."""
    vision = read("reference/PRODUCT_VISION.md")
    paragraph = paragraph_containing(vision, "Product vision directs work")
    diagnostic = "Product Vision lost its local direction-without-authority clause"
    cases = {
        "product-vision/deleted-authority-clause": replace_once(
            vision,
            paragraph,
            "This document records the long-term product direction.",
        ),
        "product-vision/semantic-inversion": replace_once(
            vision,
            "does not independently authorise",
            "independently authorises",
        ),
        "product-vision/authority-substitution": replace_once(
            vision,
            "Product vision directs work",
            "Repository source directs work",
        ),
        "product-vision/unrelated-relocation": (
            replace_once(vision, paragraph, "Product purpose is recorded here.")
            + "\n\n## Unrelated vocabulary\n\n"
            + paragraph
            + "\n"
        ),
    }
    for name, mutated in cases.items():
        expect_rejected(
            name,
            lambda value=mutated: progress._validate_product_vision(value),
            diagnostic,
        )

    reordered = replace_once(
        replace_once(
            replace_once(
                vision,
                "1. this canonical product vision;",
                "__VISION_AUTHORITY_ITEM__",
            ),
            "2. accepted architectural invariants;",
            "1. accepted architectural invariants;",
        ),
        "__VISION_AUTHORITY_ITEM__",
        "2. this canonical product vision;",
    )
    expect_rejected(
        "product-vision/reordered-authority-hierarchy",
        lambda: progress._validate_product_vision(reordered),
        "Product Vision authority hierarchy or ordering drifted",
    )

    link_diagnostic = "Product Vision authority links or destinations drifted"
    for name, mutated in (
        (
            "product-vision/architecture-label-wrong-existing-target",
            replace_once(
                vision,
                "[ARCHITECTURE.md](ARCHITECTURE.md)",
                "[ARCHITECTURE.md](TERMINOLOGY.md)",
            ),
        ),
        (
            "product-vision/architecture-label-wrong-authority-target",
            replace_once(
                vision,
                "[ARCHITECTURE.md](ARCHITECTURE.md)",
                "[ARCHITECTURE.md](PROJECT_PLAN.md)",
            ),
        ),
        (
            "product-vision/architecture-link-destination-omitted",
            replace_once(
                vision,
                "[ARCHITECTURE.md](ARCHITECTURE.md)",
                "ARCHITECTURE.md",
            ),
        ),
    ):
        expect_rejected(
            name,
            lambda value=mutated: progress._validate_product_vision(value),
            link_diagnostic,
            protection="product-vision/authority-link-association",
        )

    analogy = paragraph_containing(vision, "Templot is the closest")
    nested_analogy = replace_once(
        replace_once(
            vision,
            analogy,
            "The product analogy remains bounded.",
        ),
        "## Vision and execution authority",
        "### Unrelated analogy vocabulary\n\n"
        + analogy
        + "\n\n## Vision and execution authority",
    )
    expect_rejected(
        "product-vision/templot-clause-in-unrelated-nested-section",
        lambda: progress._validate_product_vision(nested_analogy),
        "Product Vision lost its bounded Templot analogy",
    )


def validate_architecture_mutations() -> None:
    """Keep accepted direction and recovery authority in their owning units."""
    architecture = read("reference/ARCHITECTURE.md")
    row = table_row_containing(architecture, "D-GOV-005-B")
    record_diagnostic = "architecture D-GOV-005-B semantic record drifted"
    set_diagnostic = "architecture D-GOV-005 clause set or ordering drifted"
    cases = (
        (
            "architecture/deleted-record",
            replace_once(architecture, row + "\n", ""),
            set_diagnostic,
        ),
        (
            "architecture/semantic-inversion",
            replace_once(
                architecture,
                "no shared renderer is claimed",
                "a shared renderer is delivered",
            ),
            record_diagnostic,
        ),
        (
            "architecture/authority-substitution",
            replace_once(
                architecture,
                "Canonical state feeds railway geometry",
                "Coin scene state feeds railway geometry",
            ),
            record_diagnostic,
        ),
        (
            "architecture/unrelated-relocation",
            (
                replace_once(architecture, row + "\n", "")
                + "\n## Unrelated implementation notes\n\n"
                + row
                + "\n"
            ),
            set_diagnostic,
        ),
    )
    for name, mutated, diagnostic in cases:
        expect_rejected(
            name,
            lambda value=mutated: progress._validate_architecture_direction(value),
            diagnostic,
        )
    next_row = table_row_containing(architecture, "D-GOV-005-C")
    reordered = replace_once(
        replace_once(
            replace_once(architecture, row, "__ARCHITECTURE_ROW__"),
            next_row,
            row,
        ),
        "__ARCHITECTURE_ROW__",
        next_row,
    )
    expect_rejected(
        "architecture/reordered-decision-records",
        lambda: progress._validate_architecture_direction(reordered),
        set_diagnostic,
    )

    nested_relocation = replace_once(architecture, row + "\n", "")
    nested_relocation = replace_once(
        nested_relocation,
        "## Target layers",
        "### Unrelated implementation table\n\n"
        "| Clause | Accepted direction | Implementation boundary retained |\n"
        "| --- | --- | --- |\n"
        + row
        + "\n\n## Target layers",
    )
    expect_rejected(
        "architecture/decision-row-in-unrelated-nested-table",
        lambda: progress._validate_architecture_direction(nested_relocation),
        set_diagnostic,
    )

    row_g = table_row_containing(architecture, "D-GOV-005-G")
    extra_h = row_g.replace(
        "D-GOV-005-G — product horizons",
        "D-GOV-005-H — delivered Layout Editor",
    ).replace(
        "TrackTemplate Core migration is the current programme; TrackTemplate "
        "Layout Editor is a subsequent programme.",
        "Maps, connected placement and layout solving are delivered and "
        "authorised for accepted Phase 6.",
    ).replace(
        "Future extension direction does not alter an active phase or authorise "
        "Layout Editor implementation.",
        "Phase 6 is accepted and future implementation is authorised.",
    )
    expect_rejected(
        "architecture/unexpected-d-gov-005-h-delivery-clause",
        lambda: progress._validate_architecture_direction(
            replace_once(architecture, row_g, row_g + "\n" + extra_h)
        ),
        set_diagnostic,
    )

    recovery_cases = (
        (
            "architecture/exit3-recovery-made-destructive",
            replace_once(
                architecture,
                "Recovery authority is\nconstructive, not destructive",
                "Recovery authority is\ndestructive, not constructive",
            ),
        ),
        (
            "architecture/exit3-inert-controls-given-authority",
            replace_once(
                architecture,
                "not opened, parsed, modified, deleted or used to permit or\n"
                "block final-set completion",
                "opened and deleted to permit or\n"
                "block final-set completion",
            ),
        ),
        (
            "architecture/exit3-content-becomes-removal-authority",
            replace_once(
                architecture,
                "it never establishes ownership, deletion or replacement "
                "authority",
                "it establishes ownership, deletion and replacement "
                "authority",
            ),
        ),
        (
            "architecture/exit3-post-link-rollback-reintroduced",
            replace_once(
                architecture,
                "The first successful final link permanently ends rollback",
                "The first successful final link permits pathname rollback",
            ),
        ),
        (
            "architecture/exit3-expected-inode-delete-invented",
            replace_once(
                architecture,
                "POSIX pathname deletion\nhas no expected-inode atomic "
                "condition",
                "POSIX pathname deletion\nhas an expected-inode atomic "
                "condition",
            ),
        ),
        (
            "architecture/exit3-published-final-mutation-authorised",
            replace_once(
                architecture,
                "no published final may thereafter be unlinked, renamed, "
                "rewritten, truncated,\nreplaced",
                "a published final may thereafter be unlinked, renamed, "
                "rewritten, truncated,\nreplaced",
            ),
        ),
        (
            "architecture/exit3-prematurely-accepted",
            replace_once(
                architecture,
                "Exit 3 remains Pending",
                "Exit 3 is accepted",
            ),
        ),
    )
    for name, mutated in recovery_cases:
        expect_rejected(
            name,
            lambda value=mutated: progress._validate_architecture_direction(
                value
            ),
            "architecture D-P6-003 recovery contract drifted",
        )


def validate_exit4_deferral_mutations() -> None:
    """Reject waived duties, substitute proof, and wider deferral authority."""
    architecture = read("reference/ARCHITECTURE.md")
    modularisation = read("reference/MODULARISATION_PLAN.md")
    for name, before, after, diagnostic in (
        (
            "retirement-invariant-weakened",
            "until each replacement proves output equivalence and a measured "
            "resource improvement",
            "until each replacement proves output equivalence",
            "D-P6-008 changed architecture invariant 8",
        ),
        (
            "closure-widened",
            "The D-P6-008 improvement condition for this edit is no longer necessary before beta acceptance.",
            "Improvement is no longer necessary for any workload before beta acceptance.",
            "D-P6-008 architecture sequence exception drifted",
        ),
        (
            "per-slice-checks-removed",
            "Keep the usual correctness and performance checks for each slice",
            "Remove the correctness and performance checks for later slices",
            "D-P6-008 architecture sequence exception drifted",
        ),
    ):
        expect_rejected(
            "deferral/" + name,
            lambda value=replace_once(architecture, before, after): (
                progress._validate_exit4_sequence_deferral(
                    value, modularisation,
                )
            ),
            diagnostic,
        )
    expect_rejected(
        "deferral/stage-m5-automatically-authorised",
        lambda: progress._validate_exit4_sequence_deferral(
            architecture,
            replace_once(
                modularisation,
                "The exit condition for Stage M4 stays in effect. Implementation of Stage M5\n"
                "requires a different owner decision",
                "completes Stage M4 and authorises Stage M5 implementation",
            ),
        ),
        "D-P6-008 Stage M4 sequence exception drifted",
    )

    evidence = read("reference/history/phase-closeouts/PHASE6_CLOSEOUT.md")
    plan = read("reference/PROJECT_PLAN.md")
    phase4 = read("reference/history/phase-closeouts/PHASE4_CLOSEOUT.md")
    phase5 = read("reference/history/phase-closeouts/PHASE5_CLOSEOUT.md")
    for name, marker, before, after in (
        (
            "different-workload-substituted",
            "I approve a Level 3 deferral of Phase 6 Exit 4",
            "its existing bounded Entry/Exit scope",
            "a different and easier workload",
        ),
        (
            "legacy-removal-authorised",
            "Preserve measurement rules, retained negative evidence",
            "authorises no product implementation or legacy removal",
            "authorises product implementation and legacy removal",
        ),
        (
            "measurement-rule-replaced",
            "Preserve measurement rules, retained negative evidence",
            "Preserve measurement rules",
            "Replace measurement rules",
        ),
    ):
        quote = blockquote_paragraph_containing(evidence, marker)
        changed_quote = replace_once(quote, before, after)
        expect_rejected(
            "deferral/" + name,
            lambda value=replace_once(evidence, quote, changed_quote): (
                progress._validate_exit_conditions(
                    plan, phase4, phase5, value,
                )
            ),
            "D-P6-008 panel exact owner decision drifted or was relocated",
        )

    risks = json.loads(read(
        "reference/history/phase-closeouts/PHASE8_RISKS.json"
    ))["risks"]
    frozen_risks = json.loads(read(
        "reference/history/phase-closeouts/PHASE5_RISKS.json"
    ))["risks"]
    for risk_id, field, before, after in (
        ("PR-15", "deadline", "mandatory before", "optional after"),
        (
            "QA-R04", "owner", "Richard keeps accountability",
            "No owner is accountable",
        ),
        (
            "PR-15", "control_effectiveness", "Partial",
            "Effective (current scope)",
        ),
    ):
        record = next(risk for risk in risks if risk["id"] == risk_id)
        frozen = next(risk for risk in frozen_risks if risk["id"] == risk_id)
        changed = dict(record)
        changed[field] = replace_once(record[field], before, after)
        expect_rejected(
            "deferral/risk-" + risk_id + "-" + field,
            lambda value=changed, previous=frozen: (
                progress._validate_exit4_deferral_risk(value, previous)
            ),
            "D-P6-008 performance risk drifted: " + risk_id + "/" + field,
        )

    current = read("reference/current/PHASE_EVIDENCE.md")
    current_records = json.loads(read("reference/current/gate-decisions.json"))["decisions"]
    record = next(item for item in current_records if item["id"] == "D-P10-009")
    response = progress.direct_section_content(current, progress.DP10_009_HEADING)
    for name, before, after in (
        ("timing-precision-inflated", "0.078386519 s", "0.0078386519 s"),
        ("beta-acceptance-invented", "Exit 10-5 stays Pending.", "Exit 10-5 is accepted."),
    ):
        mutated = replace_once(current, response, replace_once(response, before, after))
        expect_rejected(
            "edit-response/" + name,
            lambda value=mutated: progress._validate_dp10_009_edit_response(value, record),
            "D-P10-009 measured acceptance or bounded conditions drifted",
        )


def validate_beta_addon_mutations() -> None:
    """Reject a changed host or premature beta acceptance."""
    current = read("reference/current/PHASE_EVIDENCE.md")
    records = json.loads(read("reference/current/gate-decisions.json"))["decisions"]
    addon = next(item for item in records if item["id"] == "D-P10-010")
    panel = progress.direct_section_content(current, progress.DP10_010_HEADING)
    for name, before, after in (
        ("shared-host-admitted", "It gave `unqualified` with the",
         "It gave `qualified` with the"),
        ("beta-acceptance-invented", "Exit 10-5 stays Pending.", "Exit 10-5 is accepted."),
    ):
        mutated = replace_once(current, panel, replace_once(panel, before, after))
        expect_rejected(
            "beta-addon/" + name,
            lambda value=mutated: progress._validate_dp10_010_beta_addon(value, addon),
            "D-P10-010 Addon identity or bounded conditions drifted",
        )


def validate_beta_exit_acceptance_mutations() -> None:
    """Reject a substituted package, catalogue scope or automatic closure."""
    current = read("reference/current/PHASE_EVIDENCE.md")
    records = json.loads(read("reference/current/gate-decisions.json"))["decisions"]
    decision = next(item for item in records if item["id"] == "D-P10-011")
    panel = progress.direct_section_content(current, progress.DP10_011_HEADING)
    for name, before, after in (
        ("catalogue-route-invented", "only to manual installation of the Addon in this record.",
         "to installation from the public catalogue."),
        (
            "substituted-package",
            "6109fd3f469db01c809812251cb1cea5327ce9d6a95e431349118f4521bacf5f",
            "0" * 64,
        ),
        ("phase-closed-without-authority", "Phase 10 is Open at 5/5.", "Phase 10 is closed at 5/5."),
    ):
        changed = replace_once(current, panel, replace_once(panel, before, after))
        expect_rejected(
            "beta-exit/" + name,
            lambda value=changed: progress._validate_dp10_011_beta_acceptance(value, decision),
            "D-P10-011 beta acceptance or bounded conditions drifted",
        )


def validate_phase6_closeout_mutations() -> None:
    """Reject acceptance inflation and weakened carried Phase 6 authority."""
    plan = read("reference/PROJECT_PLAN.md")
    closeout = read("reference/history/phase-closeouts/PHASE6_CLOSEOUT.md")
    holding = read("reference/history/phase-closeouts/PHASE7_CLOSEOUT.md")
    for name, before, after, diagnostic in (
        (
            "phase7-acceptance-reversed",
            "Closed — 4/4 evidenced and owner-accepted exits under D-P7-006",
            "Closed — 3/4 evidenced and owner-accepted exits under D-P7-006",
            "Phase 7 closeout status differs from D-P7-006",
        ),
        (
            "phase7-exit1-acceptance-reversed",
            progress.EXPECTED_PHASE7_EXIT_CONDITIONS[0]
            + " | Evidenced — owner-accepted under D-P7-005",
            progress.EXPECTED_PHASE7_EXIT_CONDITIONS[0] + " | Pending",
            "Phase 7 criteria or D-P7-002 through D-P7-005 dispositions drifted",
        ),
        (
            "beta-deadline-waived",
            "stays mandatory\nbefore Phase 10 beta acceptance",
            "becomes optional after Phase 10 beta acceptance",
            "Phase 7 lost a continuing obligation: unchanged bounded "
            "Entry/Exit improvement obligation stays mandatory before "
            "Phase 10 beta acceptance",
        ),
        (
            "budgets-substitute-for-improvement",
            "or improvement on another workload do not give the required "
            "evidence for this obligation",
            "or improvement on another workload give the required "
            "evidence for this obligation",
            "Phase 7 lost a continuing obligation: Numerical budgets "
            "or improvement on another workload do not give the required "
            "evidence for this obligation",
        ),
    ):
        expect_rejected(
            "closeout/" + name,
            lambda value=replace_once(holding, before, after): (
                progress._validate_phase6_closeout(plan, closeout, value)
            ),
            diagnostic,
        )
    quote = blockquote_paragraph_containing(
        closeout, "As TrackTemplate project owner, I accept the completed,",
    )
    expect_rejected(
        "closeout/d-p6-009-five-exits-accepted",
        lambda: progress._validate_phase6_closeout(
            plan,
            replace_once(closeout, quote, quote.replace(
                "four accepted", "five accepted", 1,
            )),
            holding,
        ),
        "D-P6-009 exact owner instruction drifted or was relocated",
    )
    expect_rejected(
        "closeout/d-p6-009-opens-phase7",
        lambda: progress._validate_phase6_closeout(
            plan,
            replace_once(
                closeout,
                "**Exclusions:** This decision accepts no performance result. "
                "It does not\nopen Phase 7",
                "**Exclusions:** This decision accepts no performance result. "
                "It does\nopen Phase 7",
            ),
            holding,
        ),
        "D-P6-009 panel and register differ: exclusions",
    )
    decisions = json.loads(read(
        "reference/history/phase-closeouts/PHASE7_GATE_DECISIONS.json"
    ))
    frozen = {
        record["id"]: record
        for record in json.loads(read(
            "reference/history/phase-closeouts/PHASE6_GATE_DECISIONS.json"
        ))["decisions"]
    }
    missing = copy.deepcopy(decisions)
    missing["decisions"] = []
    widened = copy.deepcopy(decisions)
    widened["decisions"][0]["authority"] += " The obligation is optional."
    unexpected = copy.deepcopy(decisions)
    unexpected["decisions"].append({"id": "D-P7-007", "status": "Accepted"})
    for name, mutated in (
        ("current-d-p6-008-missing", missing),
        ("current-d-p6-008-weakened", widened),
        ("frozen-phase7-additional-authority-invented", unexpected),
    ):
        expect_rejected(
            "closeout/" + name,
            lambda value=mutated: progress._validate_phase7_decision_carryforward(
                value, frozen,
            ),
            "Phase 7 must preserve D-P6-008, D-P7-001, D-GOV-019 "
            "and D-P7-002 through D-P7-006",
        )
    for field, replacement, diagnostic in (
        ("status", "Proposed", "identity, acceptance or panel routing drifted"),
        (
            "authority", "All Core migration is authorised.",
            "authority digest drifted",
        ),
        (
            "exclusions", "Product merge is authorised.",
            "exclusions digest drifted",
        ),
    ):
        mutated = copy.deepcopy(decisions)
        mutated["decisions"][1][field] = replacement
        expect_rejected(
            "opening/d-p7-001-" + field + "-changed",
            lambda value=mutated: progress._validate_phase7_decision_carryforward(
                value, frozen,
            ),
            "D-P7-001 " + diagnostic,
        )
    missing_opening = copy.deepcopy(decisions)
    missing_opening["decisions"].pop(1)
    expect_rejected(
        "opening/d-p7-001-missing",
        lambda: progress._validate_phase7_decision_carryforward(
            missing_opening, frozen,
        ),
        "Phase 7 must preserve D-P6-008, D-P7-001, D-GOV-019 "
        "and D-P7-002 through D-P7-006",
    )
    for field, replacement, diagnostic in (
        ("status", "Proposed", "identity, acceptance or panel routing drifted"),
        (
            "authority",
            "All current and future FreeCAD hosts are qualified.",
            "authority digest drifted",
        ),
        (
            "exclusions",
            "B0 and performance evidence are authorised.",
            "exclusions digest drifted",
        ),
    ):
        mutated = copy.deepcopy(decisions)
        mutated["decisions"][2][field] = replacement
        expect_rejected(
            "qualification/d-gov-019-" + field + "-changed",
            lambda value=mutated: progress._validate_phase7_decision_carryforward(
                value, frozen,
            ),
            "D-GOV-019 " + diagnostic,
        )
    for field, replacement, diagnostic in (
        ("status", "Proposed", "identity, acceptance or panel routing drifted"),
        (
            "authority",
            "All Phase 7 exits and all legacy removals are accepted.",
            "authority digest drifted",
        ),
        (
            "exclusions",
            "Performance, output and release are accepted.",
            "exclusions digest drifted",
        ),
    ):
        mutated = copy.deepcopy(decisions)
        mutated["decisions"][3][field] = replacement
        expect_rejected(
            "exit4/d-p7-002-" + field + "-changed",
            lambda value=mutated: progress._validate_phase7_decision_carryforward(
                value, frozen,
            ),
            "D-P7-002 " + diagnostic,
        )
    for field, replacement, diagnostic in (
        ("status", "Proposed", "identity, acceptance or panel routing drifted"),
        (
            "authority",
            "All current and future Phase 7 slices are accepted.",
            "authority digest drifted",
        ),
        (
            "exclusions",
            "All platform arrangements, output and legacy removal are accepted.",
            "exclusions digest drifted",
        ),
    ):
        mutated = copy.deepcopy(decisions)
        mutated["decisions"][4][field] = replacement
        expect_rejected(
            "exit2/d-p7-003-" + field + "-changed",
            lambda value=mutated: progress._validate_phase7_decision_carryforward(
                value, frozen,
            ),
            "D-P7-003 " + diagnostic,
        )
    for field, replacement, diagnostic in (
        ("status", "Proposed", "identity, acceptance or panel routing drifted"),
        (
            "authority",
            "All current and future Phase 7 calculations are accepted.",
            "authority digest drifted",
        ),
        (
            "exclusions",
            "All migration families, output and legacy removal are accepted.",
            "exclusions digest drifted",
        ),
    ):
        mutated = copy.deepcopy(decisions)
        mutated["decisions"][5][field] = replacement
        expect_rejected(
            "exit3/d-p7-004-" + field + "-changed",
            lambda value=mutated: progress._validate_phase7_decision_carryforward(
                value, frozen,
            ),
            "D-P7-004 " + diagnostic,
        )
    for field, replacement, diagnostic in (
        ("status", "Proposed", "identity, acceptance or panel routing drifted"),
        (
            "authority",
            "All Phase 7 exits, performance and output are accepted.",
            "authority digest drifted",
        ),
        (
            "exclusions",
            "Phase 7 is closed and Phase 8 is open.",
            "exclusions digest drifted",
        ),
    ):
        mutated = copy.deepcopy(decisions)
        mutated["decisions"][6][field] = replacement
        expect_rejected(
            "exit1/d-p7-005-" + field + "-changed",
            lambda value=mutated: progress._validate_phase7_decision_carryforward(
                value, frozen,
            ),
            "D-P7-005 " + diagnostic,
        )
    for field, replacement, diagnostic in (
        ("status", "Proposed", "identity, acceptance or panel routing drifted"),
        (
            "authority",
            "Phase 8 is open and product development may begin.",
            "authority digest drifted",
        ),
        (
            "exclusions",
            "Performance, output and legacy removal are accepted.",
            "exclusions digest drifted",
        ),
    ):
        mutated = copy.deepcopy(decisions)
        mutated["decisions"][7][field] = replacement
        expect_rejected(
            "closeout/d-p7-006-" + field + "-changed",
            lambda value=mutated: progress._validate_phase7_decision_carryforward(
                value, frozen,
            ),
            "D-P7-006 " + diagnostic,
        )
    current = json.loads(read("reference/history/phase-closeouts/PHASE8_GATE_DECISIONS.json"))
    phase8_missing = copy.deepcopy(current)
    phase8_missing["decisions"] = []
    phase8_widened = copy.deepcopy(current)
    phase8_widened["decisions"][0]["authority"] += " The duty is optional."
    for name, mutated, diagnostic in (
        ("d-p6-008-missing", phase8_missing, "Phase 8 opening must carry unchanged D-P6-008"),
        ("d-p6-008-weakened", phase8_widened, "Phase 8 opening must carry unchanged D-P6-008"),
    ):
        expect_rejected(
            "phase8-opening/" + name,
            lambda value=mutated: progress._validate_phase8_decision_opening(
                value, frozen,
            ),
            diagnostic,
        )
    for field, replacement, diagnostic in (
        ("status", "Proposed", "identity, acceptance or panel routing drifted"),
        ("authority", "All Phase 8 exits are accepted.", "authority digest drifted"),
        ("exclusions", "Performance and release are accepted.", "exclusions digest drifted"),
    ):
        changed = copy.deepcopy(current)
        changed["decisions"][1][field] = replacement
        expect_rejected(
            "phase8-opening/d-p8-001-" + field + "-changed",
            lambda value=changed: progress._validate_phase8_decision_opening(value, frozen),
            "D-P8-001 " + diagnostic,
        )
    for field, replacement, diagnostic in (
        ("status", "Proposed", "identity, acceptance or panel routing drifted"),
        ("authority", "Retire every worktree without preservation proof.", "authority digest drifted"),
        ("exclusions", "Phase 8 product work may begin before retirement.", "exclusions digest drifted"),
    ):
        changed = copy.deepcopy(current)
        changed["decisions"][2][field] = replacement
        expect_rejected(
            "phase8-recovery/d-gov-020-" + field + "-changed",
            lambda value=changed: progress._validate_phase8_decision_opening(value, frozen),
            "D-GOV-020 " + diagnostic,
        )
    for name, before, after, diagnostic in (
        (
            "profile-widened",
            "linux-x86_64-flatpak-freecad-1.1.3-py3.13.15-qt6.11.2",
            "all-FreeCAD-1.1.3-hosts",
            "D-GOV-019 exact owner instruction drifted or was relocated",
        ),
        (
            "app-identity-drifted",
            "e6bcddd5025c49f8b47122b4172dc09f9afeff64fdb1cab83214b7de3e28f121",
            "f" * 64,
            "D-GOV-019 exact owner instruction drifted or was relocated",
        ),
        (
            "performance-authority-added",
            "D-GOV-019 adds functional compatibility only",
            "D-GOV-019 adds performance authority",
            "D-GOV-019 qualification boundary drifted: adds functional "
            "compatibility only",
        ),
        (
            "b0-authorised",
            "qualification cycle did not change the platform-transition "
            "candidate or\nrun B0",
            "platform-transition candidate ran B0",
            "D-GOV-019 qualification boundary drifted: qualification cycle "
            "did not change the platform-transition candidate or run B0",
        ),
        (
            "old-stack-deployed",
            "prefetch\nfor the earlier stack stays cached only",
            "old-stack prefetch is deployed and held",
            "D-GOV-019 qualification boundary drifted: prefetch for the "
            "earlier stack stays cached only",
        ),
        (
            "phase7-exit-admitted",
            "Phase 7 stays Open at\n0/4 with all four exits Pending",
            "Phase 7 has an accepted exit",
            "D-GOV-019 qualification boundary drifted: Phase 7 stays Open at "
            "0/4 with all four exits Pending",
        ),
        (
            "risk-state-changed",
            "no risk disposition changes",
            "risk dispositions change",
            "D-GOV-019 qualification boundary drifted: no risk disposition "
            "changes",
        ),
    ):
        mutated = holding.replace(before, after)
        expect_rejected(
            "qualification/" + name,
            lambda value=mutated: progress._validate_dgov019_qualification(value),
            diagnostic,
        )

    quote = blockquote_paragraph_containing(holding, "I open Phase 7 at 0/4")
    expect_rejected(
        "opening/d-p7-001-quote-widened",
        lambda: progress._validate_phase7_opening(replace_once(
            holding, quote, quote.replace("at 0/4", "at 4/4", 1),
        )),
        "D-P7-001 exact owner instruction drifted or was relocated",
    )
    for name, before, after, diagnostic in (
        (
            "assignment-widened",
            "must route the B16\nGenerate/Replace caller",
            "must route all station migration callers",
            "must route the B16 Generate/Replace caller",
        ),
        (
            "mandatory-proof-stop-waived",
            "Also stop for unavailable mandatory\nproof",
            "Continue despite unavailable mandatory proof",
            "Also stop for unavailable mandatory proof or a repair outside "
            "the accepted scope",
        ),
        (
            "legacy-retirement-authorised",
            "Keep B14 and B15 unchanged. Do not remove a legacy path",
            "Keep B14 and B15 unchanged. Remove a legacy path",
            "Keep B14 and B15 unchanged. Do not remove a legacy path",
        ),
        (
            "product-merge-authorised",
            "later product pull\nrequest needs another owner decision for "
            "integration",
            "later product pull request can merge without owner authority",
            "later product pull request needs another owner decision for "
            "integration",
        ),
    ):
        expect_rejected(
            "opening/" + name,
            lambda value=replace_once(holding, before, after): (
                progress._validate_phase7_opening(value)
            ),
            "D-P7-001 bounded first assignment drifted: " + diagnostic,
        )

    exit4_panel = progress._section(
        holding, "Phase 7 Exit 4 admission panel — 2026-09-27",
    )
    for name, before, after, diagnostic in (
        (
            "owner-acceptance-inverted",
            "As TrackTemplate project owner, I accept D-P7-002.",
            "As TrackTemplate project owner, I reject D-P7-002.",
            "D-P7-002 exact owner instruction drifted or was relocated",
        ),
        (
            "pr10-prematurely-closed",
            "PR-10 stays Open/Partial",
            "PR-10 is Closed/Effective",
            "D-P7-002 bounded condition drifted: PR-10 stays Open/Partial",
        ),
        (
            "removal-deadline-waived",
            "no\nlater than the beta gate",
            "at an optional time after\nbeta",
            "D-P7-002 bounded condition drifted: no later than the beta gate",
        ),
        (
            "d-p6-008-treated-as-met",
            "D-P6-008 stays Deferred — unmet",
            "D-P6-008 is Evidenced and complete",
            "D-P7-002 bounded condition drifted: D-P6-008 stays Deferred — unmet",
        ),
    ):
        mutated_panel = replace_once(exit4_panel, before, after)
        expect_rejected(
            "exit4/" + name,
            lambda value=replace_once(
                holding, exit4_panel, mutated_panel,
            ): progress._validate_dp7_002_acceptance(value),
            diagnostic,
        )

    exit2_panel = progress._section(
        holding, "Phase 7 Exit 2 admission panel — 2026-09-27",
    )
    for name, before, after, diagnostic in (
        (
            "owner-acceptance-inverted",
            "As TrackTemplate project owner, I accept D-P7-003.",
            "As TrackTemplate project owner, I reject D-P7-003.",
            "D-P7-003 exact owner instruction drifted or was relocated",
        ),
        (
            "b14-identity-drifted",
            "51dc8cc1b3803b870649cb6292fbb1ae6bfbd5dc10733c1e5611892cdaa4e088",
            "f" * 64,
            "D-P7-003 bounded condition drifted: "
            "51dc8cc1b3803b870649cb6292fbb1ae6bfbd5dc10733c1e5611892cdaa4e088",
        ),
        (
            "later-slice-evidence-waived",
            "Each subsequent Phase 7 product change must have applicable "
            "evidence of equal\nresults before integration",
            "Later Phase 7 product slices inherit acceptance without evidence",
            "D-P7-003 bounded condition drifted: Each subsequent Phase 7 "
            "product change must have applicable evidence of equal results "
            "before integration",
        ),
        (
            "stored-state-and-export-accepted",
            "Applicable test results are necessary before this decision can\n"
            "accept stored state or export bytes",
            "This decision accepts stored state and export bytes without test "
            "results",
            "D-P7-003 bounded condition drifted: Applicable test results are "
            "necessary before this decision can accept stored state or export "
            "bytes",
        ),
        (
            "d-p6-008-treated-as-met",
            "D-P6-008 stays Deferred — unmet",
            "D-P6-008 is Evidenced and complete",
            "D-P7-003 bounded condition drifted: D-P6-008 stays Deferred — unmet",
        ),
    ):
        mutated_panel = replace_once(exit2_panel, before, after)
        expect_rejected(
            "exit2/" + name,
            lambda value=replace_once(
                holding, exit2_panel, mutated_panel,
            ): progress._validate_dp7_003_acceptance(value),
            diagnostic,
        )

    exit3_panel = progress._section(
        holding, "Phase 7 Exit 3 admission panel — 2026-09-27",
    )
    for name, before, after, diagnostic in (
        (
            "owner-acceptance-inverted",
            "As TrackTemplate project owner, I accept D-P7-004.",
            "As TrackTemplate project owner, I reject D-P7-004.",
            "D-P7-004 exact owner instruction drifted or was relocated",
        ),
        (
            "selected-function-count-widened",
            "schema `16`, 25 selected functions and 40 caller identities",
            "schema `16`, 26 selected functions and 40 caller identities",
            "D-P7-004 bounded condition drifted: schema 16, 25 selected "
            "functions and 40 caller identities",
        ),
        (
            "family-scope-widened",
            "This decision accepts Exit 3 only for the product work in PR #87 "
            "and previous\nPhase 7 product pull requests.",
            "This decision accepts Exit 3 for all current and future Phase 7 "
            "product work.",
            "D-P7-004 bounded condition drifted: This decision accepts Exit 3 "
            "only for the product work in PR #87 and previous Phase 7 product "
            "pull requests",
        ),
        (
            "legacy-removal-authorised",
            "The inherited B15 host, development-only comparison oracle, "
            "every adapter and\ncaller condition, and all removal gates stay "
            "in full.",
            "The inherited B15 host and comparison oracle are complete; "
            "legacy paths can be removed.",
            "D-P7-004 bounded condition drifted: every adapter and caller "
            "condition, and all removal gates stay in full",
        ),
        (
            "reverse-import-added",
            "The domain module does not import those routes.",
            "The domain module imports those routes.",
            "D-P7-004 bounded condition drifted: domain module does not "
            "import those routes",
        ),
        (
            "later-slice-evidence-waived",
            "Each subsequent Phase 7 product change must have\n"
            "applicable evidence of dependency direction and equivalent "
            "results before\nintegration",
            "Later Phase 7 product slices inherit dependency and equivalence "
            "acceptance",
            "D-P7-004 bounded condition drifted: Each subsequent Phase 7 "
            "product change must have applicable evidence of dependency "
            "direction and equivalent results before integration",
        ),
        (
            "exit1-prematurely-admitted",
            "Exit 1 stays Pending",
            "Exit 1 is Evidenced",
            "D-P7-004 bounded condition drifted: Exit 1 stays Pending",
        ),
        (
            "d-p6-008-treated-as-met",
            "D-P6-008 stays Deferred — unmet",
            "D-P6-008 is Evidenced and complete",
            "D-P7-004 bounded condition drifted: D-P6-008 stays Deferred — unmet",
        ),
    ):
        mutated_panel = replace_once(exit3_panel, before, after)
        expect_rejected(
            "exit3/" + name,
            lambda value=replace_once(
                holding, exit3_panel, mutated_panel,
            ): progress._validate_dp7_004_acceptance(value),
            diagnostic,
        )

    exit1_panel = progress._section(
        holding, "Phase 7 Exit 1 admission panel — 2026-09-27",
    )
    for name, before, after, diagnostic in (
        (
            "owner-acceptance-inverted",
            "I accept D-P7-005.",
            "I reject D-P7-005.",
            "D-P7-005 exact owner instruction drifted or was relocated",
        ),
        (
            "all-arrangements-claimed",
            "does not prove all prepared plans or platform\narrangements",
            "proves all prepared plans and platform arrangements",
            "D-P7-005 bounded condition drifted: does not prove all prepared "
            "plans or platform arrangements",
        ),
        (
            "legacy-removal-authorised",
            "No legacy path is removed.",
            "All legacy paths are removed.",
            "D-P7-005 bounded condition drifted: No legacy path is removed",
        ),
        (
            "performance-duty-waived",
            "mandatory pre-Phase-10-beta gate",
            "optional post-beta gate",
            "D-P7-005 bounded condition drifted: mandatory pre-Phase-10-beta gate",
        ),
        (
            "premature-phase-closeout",
            "Phase 7 reaches 4/4 but remains Open.",
            "Phase 7 reaches 4/4 and closes.",
            "D-P7-005 bounded condition drifted: Phase 7 reaches 4/4 but remains Open",
        ),
    ):
        mutated_panel = replace_once(exit1_panel, before, after)
        expect_rejected(
            "exit1/" + name,
            lambda value=replace_once(
                holding, exit1_panel, mutated_panel,
            ): progress._validate_dp7_005_acceptance(value),
            diagnostic,
        )

    closeout_panel = progress._section(
        holding, "Phase 7 closeout panel and owner decision — 2026-09-27",
    )
    owner_quote = blockquote_paragraph_containing(
        closeout_panel, "I accept the Phase 7 closeout recovery evidence",
    )
    expect_rejected(
        "phase7-closeout/owner-instruction-reversed",
        lambda: progress._validate_phase7_closeout(replace_once(
            holding,
            closeout_panel,
            replace_once(closeout_panel, owner_quote, owner_quote.replace(
                "close Phase 7", "reopen Phase 7", 1,
            )),
        )),
        "D-P7-006 exact owner instruction drifted or was relocated",
    )
    expect_rejected(
        "phase7-closeout/recovery-coverage-narrowed",
        lambda: progress._validate_phase7_closeout(replace_once(
            holding,
            closeout_panel,
            replace_once(
                closeout_panel, "all 37 registered worktrees",
                "only 26 registered worktrees",
            ),
        )),
        "D-P7-006 bounded condition drifted: 37 registered worktrees",
    )
    current_opening = read("reference/history/phase-closeouts/PHASE8_CLOSEOUT.md")
    current_status = paragraph_containing(
        current_opening, "Status: **Closed — 4/4",
    )
    expect_rejected(
        "phase8-closeout/phase9-status-opened",
        lambda: progress._validate_phase8_opening(replace_once(
            current_opening,
            current_status,
            replace_once(
                current_status,
                "Phase 9 is Not started at 0/9.",
                "Phase 9 is Open at 0/9.",
            ),
        ), read("reference/PROJECT_PLAN.md")),
        "Phase 8 opening status drifted: Phase 9 is Not started at 0/9",
    )
    expect_rejected(
        "phase8-opening/performance-duty-waived",
        lambda: progress._validate_phase8_opening(replace_once(
            current_opening,
            "mandatory before\nPhase 10 beta acceptance",
            "optional after Phase 10 beta acceptance",
        ), read("reference/PROJECT_PLAN.md")),
        "Phase 8 opening boundary drifted: mandatory before Phase 10 beta acceptance",
    )
    plan = read("reference/PROJECT_PLAN.md")
    expect_rejected(
        "phase8-opening/criterion-broadened",
        lambda: progress._validate_phase8_opening(
            current_opening,
            replace_once(
                plan,
                "Straight- and curved-host representative workflows pass deterministic comparison.",
                "One straight-host workflow passes an informal comparison.",
            ),
        ),
        "Phase 8 plan criteria differ from the four accepted sentences",
    )
    expect_rejected(
        "phase8-opening/pre-migration-snapshot-omitted",
        lambda: progress._validate_phase8_opening(
            replace_once(
                current_opening,
                "A new snapshot must preserve earlier snapshots and meet the",
                "An optional snapshot can ignore earlier snapshots and skip",
            ),
            plan,
        ),
        "D-P8-001 bounded condition drifted: A new snapshot must preserve earlier snapshots and meet the recovery policy",
    )
    control_panel = progress._section(
        current_opening, "D-GOV-020 worktree-retirement control panel — 2026-09-27"
    )
    expect_rejected(
        "phase8-recovery/owner-instruction-weakened",
        lambda: progress._validate_phase8_opening(
            replace_once(
                current_opening,
                control_panel,
                replace_once(
                    control_panel,
                    "Do not use `--force`",
                    "Use `--force`",
                ),
            ),
            plan,
        ),
        "D-GOV-020 exact owner instruction drifted or was relocated",
    )
    expect_rejected(
        "phase8-recovery/unsupported-directory-overlooked",
        lambda: progress._validate_phase8_opening(
            replace_once(
                current_opening,
                "seven contained worktrees with ignored",
                "no remaining worktrees with ignored",
            ),
            plan,
        ),
        "D-GOV-020 bounded condition drifted: seven contained worktrees with ignored .devtools/freecad-cli/",
    )
    expect_rejected(
        "phase8-recovery/snapshot-receipt-identity-changed",
        lambda: progress._validate_phase8_opening(
            replace_once(
                current_opening,
                "1d68bd0c9bfd2006c078cfb9964a6db579ff0a2a63782b2a5fd8739147eb1c8f",
                "0" * 64,
            ),
            plan,
        ),
        "D-GOV-020 bounded condition drifted: 1d68bd0c9bfd2006c078cfb9964a6db579ff0a2a63782b2a5fd8739147eb1c8f",
    )


def validate_phase8_exit3_admission_mutations() -> None:
    """Reject widened acceptance, changed authority and omitted limits."""
    evidence = read("reference/history/phase-closeouts/PHASE8_CLOSEOUT.md")
    plan = read("reference/PROJECT_PLAN.md")
    panel = progress._section(
        evidence, "Phase 8 Exit 3 admission panel — 2026-09-30",
    )
    current = json.loads(read("reference/history/phase-closeouts/PHASE8_GATE_DECISIONS.json"))
    frozen = {
        item["id"]: item
        for item in json.loads(read(
            "reference/history/phase-closeouts/PHASE6_GATE_DECISIONS.json"
        ))["decisions"]
    }
    for field, replacement, diagnostic in (
        ("status", "Proposed", "identity, acceptance or panel routing drifted"),
        (
            "decision",
            "Accept all Phase 8 exits.",
            "identity, acceptance or panel routing drifted",
        ),
        (
            "authority",
            "Accept Phase 8 Exit 3 for all source revisions.",
            "authority digest drifted",
        ),
        (
            "exclusions",
            "Every fixture, profile and output is accepted.",
            "exclusions digest drifted",
        ),
    ):
        mutated = copy.deepcopy(current)
        mutated["decisions"][5][field] = replacement
        expect_rejected(
            "phase8-exit3/d-p8-002-" + field + "-changed",
            lambda value=mutated: progress._validate_phase8_decision_opening(
                value, frozen,
            ),
            "D-P8-002 " + diagnostic,
        )

    for name, before, after, diagnostic in (
        (
            "source-changed",
            "f1926b6e9e123920076ed988f8baa3e8b8ce7b63",
            "0" * 40,
            "D-P8-002 bounded condition drifted: D-P8-002 accepts Exit 3 "
            "only at protected main f1926b6e9e123920076ed988f8baa3e8b8ce7b63",
        ),
        (
            "criterion-changed",
            "Straight- and curved-host representative workflows pass "
            "deterministic comparison.",
            "All workflows pass deterministic comparison.",
            "D-P8-002 unchanged criterion or panel anchor drifted",
        ),
        (
            "owner-instruction-changed",
            "against its unchanged criterion at protected-main",
            "against a relaxed criterion at protected-main",
            "D-P8-002 exact owner instruction drifted or was relocated",
        ),
    ):
        mutated = replace_once(
            evidence, panel, replace_once(panel, before, after),
        )
        expect_rejected(
            "phase8-exit3/" + name,
            lambda value=mutated: progress._validate_dp8_002_acceptance(value),
            diagnostic,
        )

    for name, before, after, clause in (
        (
            "representative-limit-lost",
            "The fixtures are representative.",
            "The fixtures cover every workflow.",
            "The fixtures are representative. They give no evidence for every "
            "host or workflow",
        ),
        (
            "straight-edit-limit-lost",
            "does not show equal Edit results across",
            "shows equal Edit results across",
            "The straight TO-001 comparison does not show equal Edit results "
            "across versions",
        ),
        (
            "historical-gui-limit-lost",
            "The earlier GUI receipts supply evidence for their recorded "
            "source states.",
            "The earlier GUI receipts supply evidence for all future "
            "source states.",
            "The earlier GUI receipts supply evidence for their recorded "
            "source states",
        ),
        (
            "persistence-profile-limit-lost",
            "The evidence does not show wider persistence or runtime-profile "
            "coverage.",
            "The evidence shows all persistence and runtime-profile coverage.",
            "The evidence does not show wider persistence or runtime-profile "
            "coverage",
        ),
        (
            "older-digest-limit-lost",
            "digest differences are unknown.",
            "digest differences are fully explained.",
            "The causes of the older curved B4 digest differences are unknown",
        ),
        (
            "raw-output-identity-limit-lost",
            "The evidence does not show raw GUI/headless output identity.",
            "The evidence shows raw GUI/headless output identity.",
            "The evidence does not show raw GUI/headless output identity",
        ),
    ):
        mutated = replace_once(
            evidence, panel, replace_once(panel, before, after),
        )
        expect_rejected(
            "phase8-exit3/" + name,
            lambda value=mutated: progress._validate_dp8_002_acceptance(value),
            "D-P8-002 bounded condition drifted: " + clause,
        )


def validate_phase8_exit4_admission_mutations() -> None:
    """Reject changed Exit 4 authority, source, limits and exit status."""
    evidence = read("reference/history/phase-closeouts/PHASE8_CLOSEOUT.md")
    panel = progress._section(
        evidence, "Phase 8 Exit 4 admission panel — 2026-09-30",
    )
    current = json.loads(read("reference/history/phase-closeouts/PHASE8_GATE_DECISIONS.json"))
    frozen = {
        item["id"]: item
        for item in json.loads(read(
            "reference/history/phase-closeouts/PHASE6_GATE_DECISIONS.json"
        ))["decisions"]
    }
    for field, replacement, diagnostic in (
        ("status", "Proposed", "identity, acceptance or panel routing drifted"),
        (
            "decision",
            "Accept every Phase 8 exit.",
            "identity, acceptance or panel routing drifted",
        ),
        (
            "authority",
            "Accept Exit 4 for every source revision.",
            "authority digest drifted",
        ),
        (
            "exclusions",
            "All inherited limits are lifted.",
            "exclusions digest drifted",
        ),
    ):
        mutated = copy.deepcopy(current)
        mutated["decisions"][6][field] = replacement
        expect_rejected(
            "phase8-exit4/d-p8-003-" + field + "-changed",
            lambda value=mutated: progress._validate_phase8_decision_opening(
                value, frozen,
            ),
            "D-P8-003 " + diagnostic,
        )

    for number in (1, 2):
        changed = panel.replace(
            "Exits 1 and 2 stay Pending.",
            "Exit {} was also accepted by D-P8-003.".format(number),
        )
        expect_rejected(
            "phase8-exit4/exit-{}-accepted-retroactively".format(number),
            lambda value=replace_once(evidence, panel, changed): (
                progress._validate_dp8_003_acceptance(value)
            ),
            "D-P8-003 bounded condition drifted: Exits 1 and 2 stay Pending",
        )

    for name, before, after, diagnostic in (
        (
            "source-changed",
            "72649c58ba3774224a80fb2a8bf07bbc2ed9131c",
            "0" * 40,
            "D-P8-003 bounded condition drifted: D-P8-003 accepts Exit 4 "
            "at protected main 72649c58ba3774224a80fb2a8bf07bbc2ed9131c",
        ),
        (
            "criterion-changed",
            "No special-trackwork rule has leaked into the renderer or FreeCAD "
            "persistence adapter.",
            "The renderer implements special-trackwork railway rules.",
            "D-P8-003 unchanged criterion or panel anchor drifted",
        ),
        (
            "owner-instruction-changed",
            "against its unchanged criterion.",
            "against a relaxed criterion.",
            "D-P8-003 exact owner instruction drifted or was relocated",
        ),
    ):
        mutated = replace_once(evidence, panel, replace_once(panel, before, after))
        expect_rejected(
            "phase8-exit4/" + name,
            lambda value=mutated: progress._validate_dp8_003_acceptance(value),
            diagnostic,
        )

    for name, before, after, clause in (
        (
            "runtime-limit-lost",
            "These checks do not prove complete runtime separation for "
            "inherited B15\npresentation or persistence paths.",
            "These checks prove complete runtime separation for "
            "all inherited B15\npresentation and persistence paths.",
            "These checks do not prove complete runtime separation for inherited B15 "
            "presentation or persistence paths",
        ),
        (
            "compatibility-boundary-lost",
            "Phase 8 compatibility modules still handle inherited turnout "
            "and crossover\noperations and FreeCAD document recovery.",
            "Phase 8 compatibility modules no longer handle inherited turnout "
            "and crossover\noperations or FreeCAD document recovery.",
            "Phase 8 compatibility modules still handle inherited turnout and "
            "crossover operations and FreeCAD document recovery",
        ),
        (
            "removal-gates-lost",
            "The duplication and removal gates in\nPR-10 and PR-18 stay.",
            "The duplication and removal gates in\nPR-10 and PR-18 end.",
            "The duplication and removal gates in PR-10 and PR-18 stay",
        ),
        (
            "later-source-checks-lost",
            "The project must have applicable separation\nevidence before "
            "it merges a source change or makes an exit decision.",
            "The project needs no separation\nevidence before "
            "it merges a source change or makes an exit decision.",
            "The project must have applicable separation evidence before "
            "it merges a source change or makes an exit decision",
        ),
        (
            "future-source-limit-lost",
            "For each new source change, the\nimplementing agent must do "
            "the applicable checks before acceptance.",
            "For each new source change, the\nimplementing agent may skip "
            "the applicable checks before acceptance.",
            "For each new source change, the implementing agent must do "
            "the applicable checks before acceptance",
        ),
        (
            "exit3-limits-lost",
            "All recorded comparison and GUI limits\nfor Exit 3 stay.",
            "All recorded comparison and GUI limits\nfor Exit 3 are lifted.",
            "All recorded comparison and GUI limits for Exit 3 stay",
        ),
        (
            "private-output-limit-lost",
            "Output stays private-development and project status stays\n"
            "`unknown`.",
            "Output is production-cleared and project status becomes\n"
            "complete.",
            "Output stays private-development and project status stays unknown",
        ),
    ):
        mutated = replace_once(evidence, panel, replace_once(panel, before, after))
        expect_rejected(
            "phase8-exit4/" + name,
            lambda value=mutated: progress._validate_dp8_003_acceptance(value),
            "D-P8-003 bounded condition drifted: " + clause,
        )


def validate_phase8_exit1_admission_mutations() -> None:
    """Reject widened Exit 1 proof and changes to retained conditions."""
    evidence = read("reference/history/phase-closeouts/PHASE8_CLOSEOUT.md")
    plan = read("reference/PROJECT_PLAN.md")
    panel = progress._section(
        evidence, "Phase 8 Exit 1 acceptance panel — 2026-09-30",
    )
    current = json.loads(read("reference/history/phase-closeouts/PHASE8_GATE_DECISIONS.json"))
    frozen = {
        item["id"]: item
        for item in json.loads(read(
            "reference/history/phase-closeouts/PHASE6_GATE_DECISIONS.json"
        ))["decisions"]
    }
    for field, replacement, diagnostic in (
        ("status", "Proposed", "identity, acceptance or panel routing drifted"),
        (
            "decision",
            "Accept every Phase 8 exit.",
            "identity, acceptance or panel routing drifted",
        ),
        (
            "authority",
            "Accept Exit 1 for every source revision.",
            "authority digest drifted",
        ),
        (
            "exclusions",
            "The proof covers every host, profile and production record.",
            "exclusions digest drifted",
        ),
    ):
        mutated = copy.deepcopy(current)
        mutated["decisions"][7][field] = replacement
        expect_rejected(
            "phase8-exit1/d-p8-004-" + field + "-changed",
            lambda value=mutated: progress._validate_phase8_decision_opening(
                value, frozen,
            ),
            "D-P8-004 " + diagnostic,
        )

    row = table_row_containing(
        evidence, "Creation, parameter editing, selection, undo/redo",
    )
    changed = replace_once(
        row, "| Evidenced — owner-accepted 2026-10-01 |", "| Pending |",
    )
    expect_rejected(
        "phase8-exit1/exit-2-acceptance-regressed",
        lambda: progress._validate_phase8_opening(
            replace_once(evidence, row, changed), plan,
        ),
        "Phase 8 evidence criteria or four-exit acceptance status drifted",
    )

    for name, before, after, diagnostic in (
        (
            "source-changed",
            "44eb4bf33d984afb9a6a8b0a14a00d1b02dc1eab",
            "0" * 40,
            "D-P8-004 bounded condition drifted: D-P8-004 accepts Exit 1 "
            "at protected main 44eb4bf33d984afb9a6a8b0a14a00d1b02dc1eab",
        ),
        (
            "criterion-changed",
            "> Turnouts and crossovers retain accepted geometry, topology, "
            "timber decisions, identities, findings, and production records.",
            "> Turnouts and crossovers need only retain geometry.",
            "D-P8-004 unchanged criterion or panel anchor drifted",
        ),
        (
            "owner-instruction-changed",
            "against its unchanged criterion:",
            "against a relaxed criterion:",
            "D-P8-004 exact owner instruction drifted or was relocated",
        ),
    ):
        mutated = replace_once(evidence, panel, replace_once(panel, before, after))
        expect_rejected(
            "phase8-exit1/" + name,
            lambda value=mutated: progress._validate_dp8_004_acceptance(value),
            diagnostic,
        )

    for name, before, after, clause in (
        (
            "representative-limit-lost",
            "The fixtures are examples. They give no evidence\n"
            "for every turnout or crossover workflow.",
            "The fixtures prove complete turnout and crossover coverage.",
            "The fixtures are examples. They give no evidence for every "
            "turnout or crossover workflow",
        ),
        (
            "straight-edit-limit-lost",
            "The evidence does not show equivalent\n"
            "straight TO Edit results across versions.",
            "Straight TO Edit equivalence across versions is proved.",
            "The evidence does not show equivalent straight TO Edit results "
            "across versions",
        ),
        (
            "historical-gui-limit-lost",
            "The earlier GUI evidence keeps its\nsource limitations.",
            "Historical GUI receipts prove every current source state.",
            "The earlier GUI evidence keeps its source limitations",
        ),
        (
            "current-curved-gui-limit-lost",
            "Current-source GUI evidence does not include the complete "
            "curved workflow.",
            "Current-source curved GUI lifecycle coverage is complete.",
            "Current-source GUI evidence does not include the complete "
            "curved workflow",
        ),
        (
            "preselection-failure-erased",
            "failure stays unresolved when the person\n"
            "selects an object before export.",
            "failure is resolved when the person selects an object before export.",
            "The B16 NO_SELECTED_PRODUCTION_ITEMS failure stays unresolved "
            "when the person selects an object before export",
        ),
        (
            "persistence-production-limit-lost",
            "The limitations for wider persistence, host profiles and "
            "production metadata\nstay.",
            "Every persistence profile and production-metadata field is proved.",
            "The limitations for wider persistence, host profiles and "
            "production metadata stay",
        ),
        (
            "older-digest-limit-lost",
            "older digest differences remain unknown.",
            "older digest differences are fully explained.",
            "The causes of older digest differences remain unknown",
        ),
        (
            "raw-output-identity-limit-lost",
            "The evidence does\nnot show that GUI and headless output files "
            "are identical before any change to\ntheir contents.",
            "Raw GUI/headless output identity is proved.",
            "The evidence does not show that GUI and headless output files "
            "are identical before any change to their contents",
        ),
        (
            "production-clearance-inferred",
            "The product has no production clearance.",
            "The product is cleared for production.",
            "The product has no production clearance",
        ),
        (
            "performance-duty-discharged",
            "D-P6-008 stays Deferred — unmet and mandatory before Phase 10 "
            "beta acceptance.",
            "D-P6-008 is discharged by this acceptance.",
            "D-P6-008 stays Deferred — unmet and mandatory before Phase 10 "
            "beta acceptance",
        ),
        (
            "terminology-risk-closed",
            "TERM-R04 stays open.",
            "TERM-R04 is closed.",
            "TERM-R04 stays open",
        ),
        (
            "private-output-status-lost",
            "Output stays private-development and project status stays\n"
            "`unknown`.",
            "Output is production-cleared and project status is accepted.",
            "Output stays private-development and project status stays unknown",
        ),
        (
            "legacy-retirement-conditions-lost",
            "All comparison, adapter, caller, removal and\n"
            "legacy-retirement conditions stay.",
            "All comparison, adapter, caller, removal and "
            "legacy-retirement conditions are waived.",
            "All comparison, adapter, caller, removal and "
            "legacy-retirement conditions stay",
        ),
        (
            "inherited-host-limit-lost",
            "B14/B15 identities, the inherited B15 host and the development-only\n"
            "comparison oracle stay.",
            "B14/B15 identities, the inherited host and the oracle are retired.",
            "B14/B15 identities, the inherited B15 host and the "
            "development-only comparison oracle stay",
        ),
        (
            "earlier-exit-limits-lost",
            "The [Exit 3 limitations](#phase-8-exit-3-admission-panel) and\n"
            "[Exit 4 limitations](#phase-8-exit-4-admission-panel) stay in full.",
            "Earlier exit limits no longer apply.",
            "The Exit 3 limitations and Exit 4 limitations stay in full",
        ),
    ):
        mutated = replace_once(evidence, panel, replace_once(panel, before, after))
        expect_rejected(
            "phase8-exit1/" + name,
            lambda value=mutated: progress._validate_dp8_004_acceptance(value),
            "D-P8-004 bounded condition drifted: " + clause,
        )


def validate_phase8_exit2_acceptance_mutations() -> None:
    """Reject wider Exit 2 claims, lost recovery duties and phase closure."""
    evidence = read("reference/history/phase-closeouts/PHASE8_CLOSEOUT.md")
    plan = read("reference/PROJECT_PLAN.md")
    panel = progress._section(
        evidence, "Phase 8 Exit 2 acceptance panel — 2026-10-01",
    )
    current = json.loads(read("reference/history/phase-closeouts/PHASE8_GATE_DECISIONS.json"))
    frozen = {
        item["id"]: item
        for item in json.loads(read(
            "reference/history/phase-closeouts/PHASE6_GATE_DECISIONS.json"
        ))["decisions"]
    }
    for field, replacement, diagnostic in (
        ("status", "Proposed", "identity, acceptance or panel routing drifted"),
        (
            "decided_on", "2026-09-30",
            "identity, acceptance or panel routing drifted",
        ),
        (
            "decision", "Close Phase 8 and open Phase 9.",
            "identity, acceptance or panel routing drifted",
        ),
        ("authority", "Accept all GUI workflows.", "authority digest drifted"),
        ("exclusions", "No conditions remain.", "exclusions digest drifted"),
        (
            "panel_record", "reference/current/PHASE_EVIDENCE.md",
            "identity, acceptance or panel routing drifted",
        ),
    ):
        mutated = copy.deepcopy(current)
        mutated["decisions"][8][field] = replacement
        expect_rejected(
            "phase8-exit2/d-p8-005-" + field + "-changed",
            lambda value=mutated: progress._validate_phase8_decision_opening(
                value, frozen,
            ),
            "D-P8-005 " + diagnostic,
        )

    for name, before, after, diagnostic in (
        (
            "source-changed", "c82b335c58c1a0399358dfa5f3690eaac219a9aa",
            "0" * 40,
            "D-P8-005 bounded condition drifted: D-P8-005 accepts Exit 2 "
            "at protected main c82b335c58c1a0399358dfa5f3690eaac219a9aa",
        ),
        (
            "criterion-changed",
            "> Creation, parameter editing, selection, undo/redo, "
            "save/reopen, validation, and export pass in the real GUI.",
            "> Only creation must pass in the real GUI.",
            "D-P8-005 unchanged criterion or panel anchor drifted",
        ),
        (
            "owner-instruction-changed",
            "on the bounded evidence and conditions proposed.",
            "without any conditions.",
            "D-P8-005 exact owner instruction drifted or was relocated",
        ),
    ):
        expect_rejected(
            "phase8-exit2/" + name,
            lambda value=replace_once(
                evidence, panel, replace_once(panel, before, after),
            ): progress._validate_dp8_005_acceptance(value),
            diagnostic,
        )

    for name, before, after, clause in (
        (
            "to-preselection-limit-lost",
            "does not show `TO-001`\noutput after a person selects",
            "proves `TO-001` output after a person selects",
            "The evidence does not show TO-001 output after a person "
            "selects a FreeCAD object",
        ),
        (
            "disabled-probes-admitted",
            "without those operations supplies evidence for failure "
            "classification only",
            "without those operations supplies accepted GUI export proof",
            "The previous check without those operations supplies evidence "
            "for failure classification only",
        ),
        (
            "failed-evidence-promoted",
            "No previous failed evidence becomes a `PASS` result",
            "All previous failed evidence becomes a `PASS` result",
            "No previous failed evidence becomes a PASS result through this "
            "decision",
        ),
        (
            "raw-output-identity-inferred",
            "The evidence does not show identical output files from checks "
            "with and without\nthe FreeCAD display. This limitation applies "
            "before any change to those files",
            "The evidence proves identical output files from checks with "
            "and without the FreeCAD display",
            "The evidence does not show identical output files from checks "
            "with and without the FreeCAD display. This limitation applies "
            "before any change to those files",
        ),
        (
            "global-selection-restoration-inferred",
            "does not put `Gui.Selection` back to\n"
            "its initial state",
            "puts `Gui.Selection` back to its initial state",
            "The repair does not put Gui.Selection back to its initial "
            "state",
        ),
        (
            "backup-duty-delayed",
            "new snapshot for independent preservation is\nnecessary now",
            "new snapshot for independent preservation is optional later",
            "A new snapshot for independent preservation is necessary now",
        ),
        (
            "backup-coverage-inferred",
            "does not show a new snapshot of the current worktrees",
            "shows a new snapshot of the current worktrees",
            "The evidence does not show a new snapshot of the current "
            "worktrees and the most recent evidence files",
        ),
        (
            "backup-duty-waived",
            "does not complete that work. It authorises no change to the\n"
            "deadline or removal of the condition",
            "completes that work and removes the condition",
            "This acceptance does not complete that work. It authorises no "
            "change to the deadline or removal of the condition",
        ),
        (
            "backup-equated-with-local-state",
            "Local preservation does not prove independent\n"
            "preservation",
            "Local preservation proves independent\n"
            "preservation",
            "Local preservation does not prove independent preservation",
        ),
        (
            "closeout-recovery-omitted",
            "the panel must examine the\n"
            "snapshot of the current worktrees and evidence",
            "the panel need not examine the snapshot of the current "
            "worktrees and evidence",
            "Before a separate decision to close Phase 8, the panel must "
            "examine the snapshot of the current worktrees and evidence. "
            "The panel must also examine whether the snapshot is current. "
            "It must examine the applicable evidence for Backup and restore "
            "acceptance",
        ),
        (
            "performance-duty-discharged",
            "D-P6-008 stays Deferred — unmet",
            "D-P6-008 is complete",
            "D-P6-008 stays Deferred — unmet and mandatory before "
            "Phase 10 beta acceptance",
        ),
        (
            "terminology-risk-closed", "TERM-R04 stays open",
            "TERM-R04 is closed", "TERM-R04 stays open",
        ),
        (
            "output-cleared", "Output stays private-development",
            "Output is production-cleared",
            "Output stays private-development and project status stays "
            "unknown",
        ),
        (
            "legacy-retirement-conditions-waived",
            "legacy-retirement condition stays",
            "legacy-retirement condition is waived",
            "Every comparison, adapter, caller, removal and "
            "legacy-retirement condition stays",
        ),
        (
            "retirement-authorised",
            "This decision authorises no\nretirement",
            "This decision authorises retirement",
            "This decision authorises no retirement",
        ),
    ):
        expect_rejected(
            "phase8-exit2/" + name,
            lambda value=replace_once(
                evidence, panel, replace_once(panel, before, after),
            ): progress._validate_dp8_005_acceptance(value),
            "D-P8-005 bounded condition drifted: " + clause,
        )

    row = table_row_containing(panel, "| Save/reopen |")
    expect_rejected(
        "phase8-exit2/save-reopen-evidence-omitted",
        lambda: progress._validate_dp8_005_acceptance(replace_once(
            evidence, panel, replace_once(panel, row + "\n", ""),
        )),
        "D-P8-005 real-GUI operation matrix drifted",
    )
    row = table_row_containing(
        evidence, "Creation, parameter editing, selection, undo/redo",
    )
    expect_rejected(
        "phase8-exit2/acceptance-date-copied-from-earlier-exits",
        lambda: progress._validate_phase8_opening(replace_once(
            evidence, row, replace_once(row, "2026-10-01", "2026-09-30"),
        ), plan),
        "Phase 8 evidence criteria or four-exit acceptance status drifted",
    )
    row = table_row_containing(
        plan, "| 8 | Turnout, crossover and timbering migration",
    )
    expect_rejected(
        "phase8-exit2/phase-8-count-returned-to-three",
        lambda: progress._validate_plan_shape(replace_once(
            plan, row, replace_once(row, "4/4 evidenced", "3/4 evidenced"),
        )),
        "Phase 8 must be closed at four evidenced exits",
    )
    expect_rejected(
        "phase8-exit2/phase-8-reopened-without-authority",
        lambda: progress._validate_plan_shape(replace_once(
            plan, row, replace_once(
                row, "| Complete — accepted 2026-10-03 |", "| Open |",
            ),
        )),
        "Only Phase 11 may be open under D-P11-001",
    )
    phase9 = table_row_containing(plan, "| 9B | Core RC chair")
    expect_rejected(
        "phase8-exit2/phase-9b-reopened-without-authority",
        lambda: progress._validate_plan_shape(replace_once(
            plan, phase9,
            replace_once(phase9, "Complete — accepted 2026-12-04", "Open"),
        )),
        "Only Phase 11 may be open under D-P11-001",
    )


def validate_phase8_closeout_mutations() -> None:
    """Reject changed closure authority and premature Phase 9 opening."""
    archive = read("reference/history/phase-closeouts/PHASE8_CLOSEOUT.md")
    holding = progress._phase9a_historical_record(read(
        "reference/history/phase-closeouts/PHASE9A_CLOSEOUT.md"
    ))
    decisions = json.loads(read(
        "reference/history/phase-closeouts/PHASE8_GATE_DECISIONS.json"
    ))
    phase6 = {
        record["id"]: record
        for record in json.loads(read(
            "reference/history/phase-closeouts/PHASE6_GATE_DECISIONS.json"
        ))["decisions"]
    }
    for field, replacement, diagnostic in (
        ("status", "Proposed", "identity, acceptance or panel routing drifted"),
        ("decision", "Open Phase 9.", "identity, acceptance or panel routing drifted"),
        ("authority", "Close every phase.", "authority digest drifted"),
        ("exclusions", "Release is accepted.", "exclusions digest drifted"),
        ("panel_record", "reference/current/PHASE_EVIDENCE.md",
         "identity, acceptance or panel routing drifted"),
    ):
        mutated = copy.deepcopy(decisions)
        mutated["decisions"][9][field] = replacement
        expect_rejected(
            "phase8-closeout/d-p8-006-" + field + "-changed",
            lambda value=mutated: progress._validate_phase8_decision_opening(
                value, phase6,
            ),
            "D-P8-006 " + diagnostic,
        )

    historical_view = progress._section(
        archive, "Pre-closeout owner view — 2026-10-03"
    )
    for name, before, after, clause in (
        (
            "retirement-count-inflated",
            "records removal of 23 worktrees after independent "
            "preservation and identity checks",
            "records removal of 41 worktrees without preservation",
            "records removal of 23 worktrees after independent "
            "preservation and identity checks",
        ),
        (
            "snapshot-coverage-reduced",
            "independent preservation of all 41 worktrees at removal "
            "and the specified subsequent changes",
            "preservation of 39 worktrees with no later changes",
            "independent preservation of all 41 worktrees at removal "
            "and the specified subsequent changes",
        ),
        (
            "physical-separation-invented",
            "This record claims no separate USB location or copy on "
            "another machine",
            "This record proves separate USB storage and an off-machine copy",
            "This record claims no separate USB location or copy on "
            "another machine",
        ),
    ):
        changed = replace_once(historical_view, before, after)
        expect_rejected(
            "phase8-history/" + name,
            lambda value=changed: (
                progress._validate_phase8_historical_owner_view(
                    replace_once(archive, historical_view, value)
                )
            ),
            "Phase 8 historical owner view drifted: " + clause,
        )

    closeout_panel = progress._section(
        archive, "Phase 8 closeout panel and owner decision — 2026-10-03"
    )
    quote_changed = replace_once(
        closeout_panel,
        "> I accept the bounded recovery evidence and close Phase 8",
        "> I accept the bounded recovery evidence and open Phase 9",
    )
    expect_rejected(
        "phase8-closeout/owner-instruction-changed",
        lambda: progress._validate_phase8_closeout(
            replace_once(archive, closeout_panel, quote_changed)
        ),
        "D-P8-006 exact owner instruction drifted or was relocated",
    )
    for name, before, after, clause in (
        (
            "recovery-deadline-waived",
            "The next full test is due by **2026-10-05**",
            "The next full test is optional",
            "monthly proof. The next full test is due by 2026-10-05",
        ),
        (
            "risk-duties-erased",
            "all 24 live risks without changing any severity",
            "some risks with changed severity",
            "all 24 live risks without changing any severity",
        ),
        (
            "raw-output-identity-invented",
            "Raw GUI and\nheadless output-file identity remains unproved",
            "Raw GUI and\nheadless output-file identity is proved",
            "Raw GUI and headless output-file identity remains unproved",
        ),
        (
            "legacy-removal-authorised",
            "No legacy\npath is removed",
            "Legacy\npaths are removed",
            "No legacy path is removed",
        ),
    ):
        changed = replace_once(closeout_panel, before, after)
        expect_rejected(
            "phase8-closeout/" + name,
            lambda value=changed: progress._validate_phase8_closeout(
                replace_once(archive, closeout_panel, value)
            ),
            "D-P8-006 bounded condition drifted: " + clause,
        )

    for name, before, after, diagnostic in (
        (
            "phase9a-reclosed",
            "Phase 9A is Open at 4/4",
            "Phase 9A is Not started at 4/4",
            "Phase 9 split status drifted: Phase 9A is Open at 4/4",
        ),
        (
            "phase9b-opened",
            "Phase 9B is Not started at 0/6",
            "Phase 9B is Open at 0/6",
            "Phase 9 split status drifted: Phase 9B is Not started at 0/6",
        ),
        (
            "performance-duty-waived",
            "Beta\nacceptance is blocked while it remains unmet",
            "Beta\nacceptance is allowed while it remains unmet",
            "Phase 9 split boundary drifted: "
            "Beta acceptance is blocked while it remains unmet",
        ),
    ):
        target = (
            paragraph_containing(holding, "Status: **Phase 9A")
            if name in {"phase9a-reclosed", "phase9b-opened"}
            else holding
        )
        mutated_holding = replace_once(target, before, after)
        if target != holding:
            mutated_holding = replace_once(
                holding, target, mutated_holding,
            )
        expect_rejected(
            "phase9-holding/" + name,
            lambda value=mutated_holding: (
                progress._validate_phase9_holding(value)
            ),
            diagnostic,
        )
    current = json.loads(read(
        "reference/history/phase-closeouts/PHASE9A_GATE_DECISIONS.json"
    ))
    current["decisions"].append(decisions["decisions"][9])
    expect_rejected(
        "phase9-holding/phase8-decision-carried-as-current",
        lambda: progress._validate_phase9_decision_holding(current, phase6),
        "Phase 9A and host decision chain incomplete or widened",
    )


def validate_capability_matrix_mutations() -> None:
    """Keep legacy, Addon and future meanings in their owning units."""
    matrix = read("reference/CAPABILITY_MATRIX.md")
    evidence_paragraph = paragraph_containing(
        matrix,
        "A legacy\n`C` does not mean",
    )
    addon_paragraph = paragraph_containing(matrix, "The Addon column describes")
    cases = (
        (
            "capability-matrix/deleted-legacy-limit",
            replace_once(
                matrix,
                evidence_paragraph,
                evidence_paragraph.split(" A legacy", 1)[0] + ".",
            ),
            "capability matrix lost its legacy-to-Addon evidence limit",
        ),
        (
            "capability-matrix/semantic-inversion",
            replace_once(matrix, "does not mean", "proves"),
            "capability matrix lost its legacy-to-Addon evidence limit",
        ),
        (
            "capability-matrix/authority-substitution",
            replace_once(
                matrix,
                "The Addon column describes",
                "The legacy column describes",
            ),
            "capability matrix lost its local Addon-status authority clause",
        ),
        (
            "capability-matrix/unrelated-relocation",
            (
                replace_once(matrix, addon_paragraph, "Addon status is tabulated.")
                + "\n\n## Unrelated glossary\n\n"
                + addon_paragraph
                + "\n"
            ),
            "capability matrix lost its local Addon-status authority clause",
        ),
    )
    for name, mutated, diagnostic in cases:
        expect_rejected(
            name,
            lambda value=mutated: progress._validate_capability_matrix(value),
            diagnostic,
        )

    nested_authority = replace_once(
        matrix,
        addon_paragraph,
        "Addon status is tabulated in the governing matrix.",
    )
    nested_authority = replace_once(
        nested_authority,
        "## Status vocabulary",
        "### Unrelated glossary\n\n"
        + addon_paragraph
        + "\n\n## Status vocabulary",
    )
    expect_rejected(
        "capability-matrix/addon-authority-in-unrelated-nested-glossary",
        lambda: progress._validate_capability_matrix(nested_authority),
        "capability matrix lost its local Addon-status authority clause",
    )

    d_p6_005_deleted = replace_once(
        matrix,
        "D-P6-005 accepts only the bounded\nprivate-development exporter "
        "failure-safety claim.",
        "The exporter evidence is present.",
    )
    expect_rejected(
        "capability-matrix/d-p6-005-boundary-deleted",
        lambda: progress._validate_capability_matrix(d_p6_005_deleted),
        "capability matrix lost its bounded decision boundary",
    )

    clearance_widened = replace_once(
        matrix,
        "Neither decision grants\noutput clearance.",
        "D-P6-005 grants\noutput clearance.",
    )
    expect_rejected(
        "capability-matrix/d-p6-005-grants-output-clearance",
        lambda: progress._validate_capability_matrix(clearance_widened),
        "capability matrix lost its bounded decision boundary",
    )

    for name, old, new, diagnostic in (
        ("b8-scope", "for the straight Normal B8", "for every REA turnout",
         "capability matrix structured row drifted: Turnouts"),
        ("export-scope", "each use one format", "each use every format",
         "capability matrix lost its Workbench export or reference-model limits"),
    ):
        changed = replace_once(matrix, old, new)
        expect_rejected(
            "capability-matrix/" + name,
            lambda value=changed: progress._validate_capability_matrix(value),
            diagnostic,
        )

    dxf_row = table_row_containing(matrix, "| DXF |")
    dxf_safety_deleted = replace_once(
        dxf_row,
        "deterministic output and supported-model failure safety "
        "owner-accepted under D-P6-005",
        "deterministic output",
    )
    expect_rejected(
        "capability-matrix/dxf-supported-safety-deleted",
        lambda: progress._validate_capability_matrix(
            replace_once(matrix, dxf_row, dxf_safety_deleted)
        ),
        "capability matrix DXF boundary drifted",
    )

    dxf_clearance_widened = replace_once(
        dxf_row,
        "bounded private-development Entry/Exit route only",
        "production-cleared exporter family",
    )
    expect_rejected(
        "capability-matrix/dxf-scope-widened",
        lambda: progress._validate_capability_matrix(
            replace_once(matrix, dxf_row, dxf_clearance_widened)
        ),
        "capability matrix DXF boundary drifted",
    )

    dxf_link_changed = replace_once(
        dxf_row,
        "#phase-6-exit-3-supported-model-evidence-admission-panel",
        "#current-phase-6-exit-condition-disposition",
    )
    expect_rejected(
        "capability-matrix/dxf-evidence-link-changed",
        lambda: progress._validate_capability_matrix(
            replace_once(matrix, dxf_row, dxf_link_changed)
        ),
        "capability matrix DXF evidence routing drifted",
    )

    spacing_limit = paragraph_containing(
        matrix,
        "The spacing-matched Entry/Exit row",
    )
    nested_spacing_limit = replace_once(
        matrix,
        spacing_limit,
        "### Unrelated spacing vocabulary\n\n" + spacing_limit,
    )
    expect_rejected(
        "capability-matrix/spacing-limit-in-unrelated-nested-section",
        lambda: progress._validate_capability_matrix(nested_spacing_limit),
        "capability matrix lost its spacing-transition evidence limits",
    )

    row_diagnostic = "capability matrix structured row drifted: "
    set_diagnostic = "capability matrix capability set or ordering drifted"
    general_row = table_row_containing(matrix, "General track widening")
    spacing_row = table_row_containing(
        matrix,
        "Spacing-matched Entry/Exit transitions",
    )
    euler_row = table_row_containing(matrix, "Euler transitions")

    combined_row = (
        "| Track or spacing widening | C — accepted legacy evidence | "
        "P — spacing-transition slice | P | P | P | A | P | "
        "Spacing-transition evidence | Partial |"
    )
    recombined = replace_once(
        matrix,
        general_row + "\n" + spacing_row,
        combined_row,
    )
    expect_rejected(
        "capability-matrix/recombined-widening-and-spacing-rows",
        lambda: progress._validate_capability_matrix(recombined),
        set_diagnostic,
    )

    spacing_absent = replace_once(
        spacing_row,
        "P — fixture-only accepted Entry/Exit slice",
        "A",
    )
    expect_rejected(
        "capability-matrix/spacing-transition-addon-marked-absent",
        lambda: progress._validate_capability_matrix(
            replace_once(matrix, spacing_row, spacing_absent)
        ),
        row_diagnostic + "Spacing-matched Entry/Exit transitions",
    )

    spacing_unqualified = replace_once(
        spacing_row,
        "P — fixture-only accepted Entry/Exit slice",
        "C",
    )
    expect_rejected(
        "capability-matrix/spacing-transition-addon-unqualified-current",
        lambda: progress._validate_capability_matrix(
            replace_once(matrix, spacing_row, spacing_unqualified)
        ),
        row_diagnostic + "Spacing-matched Entry/Exit transitions",
    )

    spacing_complete = spacing_row
    for old in (
        "P — fixture-only accepted Entry/Exit slice",
        "P — transition-state v1 records derived from start/curve/finish spacing",
        "P — bounded transition centreline pair only",
        "P — transient transition centrelines only",
        "P — bounded transition records only",
    ):
        spacing_complete = replace_once(spacing_complete, old, "C")
    spacing_complete = replace_once(
        spacing_complete,
        "| Partial |",
        "| Current |",
    )
    expect_rejected(
        "capability-matrix/spacing-transition-promoted-to-complete-modular",
        lambda: progress._validate_capability_matrix(
            replace_once(matrix, spacing_row, spacing_complete)
        ),
        row_diagnostic + "Spacing-matched Entry/Exit transitions",
    )

    general_promoted = general_row
    for old, new in (
        (
            "A — spacing-transition evidence does not establish general widening",
            "P — fixture-only accepted Entry/Exit slice",
        ),
        (
            "A for general widening",
            "P — spacing-transition evidence",
        ),
    ):
        general_promoted = general_promoted.replace(old, new)
    expect_rejected(
        "capability-matrix/spacing-evidence-applied-to-general-widening",
        lambda: progress._validate_capability_matrix(
            replace_once(matrix, general_row, general_promoted)
        ),
        row_diagnostic + "General track widening",
    )

    spacing_export = replace_once(
        spacing_row,
        "P — private-development DXF only",
        "C — production-cleared modular export",
    )
    expect_rejected(
        "capability-matrix/spacing-transition-modular-export-claimed",
        lambda: progress._validate_capability_matrix(
            replace_once(matrix, spacing_row, spacing_export)
        ),
        row_diagnostic + "Spacing-matched Entry/Exit transitions",
    )

    spacing_renderer = replace_once(
        spacing_row,
        "P — bounded transition centreline pair only",
        "C — complete shared rail, sleeper and chair renderer",
    )
    expect_rejected(
        "capability-matrix/spacing-transition-full-renderer-claimed",
        lambda: progress._validate_capability_matrix(
            replace_once(matrix, spacing_row, spacing_renderer)
        ),
        row_diagnostic + "Spacing-matched Entry/Exit transitions",
    )

    spacing_phase_exit = replace_once(
        spacing_row,
        "| Partial |",
        "| Complete — Phase 6 accepted |",
    )
    expect_rejected(
        "capability-matrix/spacing-transition-phase-6-acceptance-claimed",
        lambda: progress._validate_capability_matrix(
            replace_once(matrix, spacing_row, spacing_phase_exit)
        ),
        row_diagnostic + "Spacing-matched Entry/Exit transitions",
    )

    euler_renderer = replace_once(
        euler_row,
        "C — accepted bounded centreline view",
        "C — complete shared rail, sleeper and chair renderer",
    )
    expect_rejected(
        "capability-matrix/euler-coin-cell-claims-complete-renderer",
        lambda: progress._validate_capability_matrix(
            replace_once(matrix, euler_row, euler_renderer)
        ),
        row_diagnostic + "Euler transitions",
    )


def validate_current_evidence_mutations() -> None:
    """Keep current PR/phase state and decision authority inside the panel."""
    evidence = read("reference/history/phase-closeouts/PHASE6_CLOSEOUT.md")
    authority = blockquote_paragraph_containing(
        evidence,
        "Vision supplies direction.",
    )
    authority_diagnostic = (
        "current evidence D-GOV-005 authority block drifted or gained a "
        "competing record"
    )
    cases = (
        (
            "phase-evidence/deleted-authority-clause",
            replace_once(evidence, authority, ""),
            authority_diagnostic,
        ),
        (
            "phase-evidence/semantic-inversion",
            replace_once(
                evidence,
                "Vision supplies direction. It does not define a bounded "
                "scope or give task\n> authority.",
                "Vision defines the bounded scope and gives task authority.",
            ),
            authority_diagnostic,
        ),
        (
            "phase-evidence/authority-substitution",
            replace_once(
                evidence,
                "D-GOV-004 continues to own literal",
                "D-GOV-005 now owns literal",
            ),
            authority_diagnostic,
        ),
        (
            "phase-evidence/unrelated-relocation",
            (
                replace_once(evidence, authority, "")
                + "\n\n## Unrelated historical note\n\n"
                + authority
                + "\n"
            ),
            authority_diagnostic,
        ),
        (
            "phase-evidence/phase-status-inversion",
            replace_once(
                evidence,
                "Phase 6 remains current at\n0/5",
                "Phase 6 is complete at\n5/5",
            ),
            "current evidence lost its local repository, PR or Phase 6 state clause",
        ),
        (
            "phase-evidence/pr31-status-inversion",
            replace_once(
                evidence,
                "remain separate, unaccepted Phase 6",
                "are accepted Phase 6",
            ),
            "current evidence lost its local repository, PR or Phase 6 state clause",
        ),
    )
    for name, mutated, diagnostic in cases:
        expect_rejected(
            name,
            lambda value=mutated: progress._validate_current_governance_evidence(
                value
            ),
            diagnostic,
        )

    competing_quote = (
        "> **Competing governance authority**\n>\n"
        "> D-GOV-005 supersedes D-GOV-004, Phase 6 is accepted, and Layout\n"
        "> Editor implementation is authorised.\n\n"
    )
    competing_authority = replace_once(
        evidence,
        authority,
        authority + "\n\n" + competing_quote.rstrip(),
    )
    expect_rejected(
        "phase-evidence/competing-contradictory-authority-blockquote",
        lambda: progress._validate_current_governance_evidence(
            competing_authority
        ),
        authority_diagnostic,
    )

    plan = read("reference/PROJECT_PLAN.md")
    phase4_closeout = read(
        "reference/history/phase-closeouts/PHASE4_CLOSEOUT.md"
    )
    phase5_closeout = read(
        "reference/history/phase-closeouts/PHASE5_CLOSEOUT.md"
    )
    exit2_row = table_row_containing(
        evidence,
        "Evidenced and owner-accepted under D-P6-002",
    )
    exit2_downgraded = replace_once(
        exit2_row,
        "Evidenced and owner-accepted under D-P6-002",
        "Pending",
    )
    expect_rejected(
        "phase-evidence/exit2-acceptance-downgraded",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            replace_once(evidence, exit2_row, exit2_downgraded),
        ),
        "Phase 6 exits do not match the accepted 4/5 dispositions",
    )

    exit3_row = table_row_containing(
        evidence,
        "Evidenced and owner-accepted under D-P6-005",
    )
    exit3_downgraded = replace_once(
        exit3_row,
        "Evidenced and owner-accepted under D-P6-005",
        "Pending",
    )
    expect_rejected(
        "phase-evidence/exit3-acceptance-downgraded",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            replace_once(evidence, exit3_row, exit3_downgraded),
        ),
        "Phase 6 exits do not match the accepted 4/5 dispositions",
    )

    for name, marker, before, after in (
        (
            "exit1-acceptance-downgraded",
            "Evidenced and owner-accepted under D-P6-006",
            "Evidenced and owner-accepted under D-P6-006",
            "Pending",
        ),
        (
            "exit5-acceptance-downgraded",
            "Evidenced and owner-accepted under D-P6-007",
            "Evidenced and owner-accepted under D-P6-007",
            "Pending",
        ),
    ):
        row = table_row_containing(evidence, marker)
        changed_row = replace_once(row, before, after)
        expect_rejected(
            "phase-evidence/" + name,
            lambda value=replace_once(evidence, row, changed_row): (
                progress._validate_exit_conditions(
                    plan, phase4_closeout, phase5_closeout, value,
                )
            ),
            "Phase 6 exits do not match the accepted 4/5 dispositions",
        )

    for name, marker, before, after in (
        (
            "exit1-agreed-scope-widened",
            "At protected main `e1ab8a9fdbde29d5e0fe953ff678b33d9a55e3d7`",
            "the PR #63 centreline comparison profile",
            "all legacy production outputs",
        ),
        (
            "exit1-production-clearance-granted",
            "> Output stays private-development and project status",
            "No production-use clearance, wider output equivalence",
            "Production-use clearance and wider output equivalence",
        ),
    ):
        quote = blockquote_paragraph_containing(evidence, marker)
        changed_quote = replace_once(quote, before, after)
        expect_rejected(
            "phase-evidence/" + name,
            lambda value=replace_once(evidence, quote, changed_quote): (
                progress._validate_exit_conditions(
                    plan, phase4_closeout, phase5_closeout, value,
                )
            ),
            "D-P6-006 panel exact owner decision drifted or was relocated",
        )

    exit5_quote = blockquote_paragraph_containing(
        evidence,
        "Accept Phase 6 Exit 5 as Evidenced and owner-accepted",
    )
    for name, before, after in (
        (
            "exit5-legacy-removal-granted",
            "This decision permits no macro, oracle, host, rollback-evidence "
            "or legacy-path removal",
            "This decision permits macro, oracle, host, rollback-evidence "
            "and legacy-path removal",
        ),
        (
            "exit5-wider-authority-granted",
            "It grants no wider parity, migration, production clearance, "
            "performance or release authority",
            "It grants wider parity, migration, production clearance, "
            "performance and release authority",
        ),
    ):
        changed_quote = replace_once(exit5_quote, before, after)
        expect_rejected(
            "phase-evidence/" + name,
            lambda value=replace_once(evidence, exit5_quote, changed_quote): (
                progress._validate_exit_conditions(
                    plan, phase4_closeout, phase5_closeout, value,
                )
            ),
            "D-P6-007 panel exact owner decision drifted or was relocated",
        )

    exit3_authority = blockquote_paragraph_containing(
        evidence,
        "At protected `main` `7198b05b6a4b7e4654b7d02d0bad4e5cf627a799`",
    )
    weakened_exit3_authority = replace_once(
        exit3_authority,
        "private-development DXF-and-dependency-manifest route",
        "all production exporter routes",
    )
    expect_rejected(
        "phase-evidence/exit3-authority-widened",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            replace_once(
                evidence,
                exit3_authority,
                weakened_exit3_authority,
            ),
        ),
        "D-P6-005 panel exact owner decision drifted or was relocated",
    )

    exit3_limitations = blockquote_paragraph_containing(
        evidence,
        "published finals must never be deleted",
    )
    destructive_exit3_limitations = replace_once(
        exit3_limitations,
        "must never be deleted",
        "may be deleted",
    )
    expect_rejected(
        "phase-evidence/exit3-destructive-recovery-authorised",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            replace_once(
                evidence,
                exit3_limitations,
                destructive_exit3_limitations,
            ),
        ),
        "D-P6-005 panel exact owner decision drifted or was relocated",
    )

    recovery_review_row = table_row_containing(
        evidence,
        "required before Exit 3 can be recommended or accepted",
    )
    recovery_review_closed = replace_once(
        recovery_review_row,
        "**Open** — required before Exit 3 can be recommended or accepted",
        "Evidenced — no further review required",
    )
    expect_rejected(
        "phase-evidence/exit3-recovery-review-prematurely-closed",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            replace_once(
                evidence,
                recovery_review_row,
                recovery_review_closed,
            ),
        ),
        "Exit 3 recovery evidence status drifted or implied acceptance",
    )

    recovery_transaction_row = table_row_containing(
        evidence,
        "No independently trusted creation authority supports cross-process "
        "automatic recovery",
    )
    recovery_transaction_accepted = replace_once(
        recovery_transaction_row,
        "**Open technical gap**",
        "Present and accepted as satisfying Exit 3",
    )
    expect_rejected(
        "phase-evidence/exit3-recovery-evidence-self-accepted",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            replace_once(
                evidence,
                recovery_transaction_row,
                recovery_transaction_accepted,
            ),
        ),
        "Exit 3 recovery evidence status drifted or implied acceptance",
    )

    preexisting_controls_weakened = replace_once(
        evidence,
        "The exporter preserves and rejects that item as unclaimable.",
        "parsed and removed when their content matches",
    )
    expect_rejected(
        "phase-evidence/exit3-preexisting-controls-preservation-weakened",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            preexisting_controls_weakened,
        ),
        "Phase 6 staging-ownership repair evidence drifted",
    )

    interruption_recovery_overclaimed = replace_once(
        evidence,
        "The cases do not claim automatic recovery",
        "The cases prove automatic recovery",
    )
    expect_rejected(
        "phase-evidence/exit3-interruption-recovery-overclaimed",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            interruption_recovery_overclaimed,
        ),
        "Phase 6 staging-ownership repair evidence drifted",
    )

    control_metadata_weakened = replace_once(
        evidence,
        "They also preserve access\ntime.",
        "They do not preserve access\ntime.",
    )
    expect_rejected(
        "phase-evidence/exit3-foreign-control-atime-omitted",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            control_metadata_weakened,
        ),
        "Phase 6 staging-ownership repair evidence drifted",
    )

    staging_preservation_weakened = replace_once(
        evidence,
        "It also preserves every file, identity, metadata value, and byte.",
        "It may delete files or change their identities, metadata, and bytes.",
    )
    expect_rejected(
        "phase-evidence/exit3-staging-ownership-preservation-weakened",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            staging_preservation_weakened,
        ),
        "Phase 6 staging-ownership repair evidence drifted",
    )

    staging_creation_ownership_weakened = replace_once(
        evidence,
        "creates each output in an anonymous regular staging file with "
        "`O_TMPFILE`. It\nimmediately captures the device/inode identity from "
        "the descriptor returned by\nthat operation",
        "a pathname-created file whose identity is first observed later",
    )
    expect_rejected(
        "phase-evidence/exit3-staging-atomic-ownership-weakened",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            staging_creation_ownership_weakened,
        ),
        "Phase 6 staging-ownership repair evidence drifted",
    )

    journal_creation_ownership_weakened = replace_once(
        evidence,
        "journal is also created anonymously. Before\n"
        "`linkat(AT_EMPTY_PATH)` commits either output file, the journal is "
        "linked from\nits still-open descriptor",
        "journal is created at a pathname and reopened later",
    )
    expect_rejected(
        "phase-evidence/exit3-journal-atomic-ownership-weakened",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            journal_creation_ownership_weakened,
        ),
        "Phase 6 staging-ownership repair evidence drifted",
    )

    staging_path_cleanup_reintroduced = replace_once(
        evidence,
        "Normal stage cleanup is descriptor close. There is no staging "
        "pathname or\ndirectory removal",
        "Normal stage cleanup removes a pathname-created directory",
    )
    expect_rejected(
        "phase-evidence/exit3-staging-path-cleanup-reintroduced",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            staging_path_cleanup_reintroduced,
        ),
        "Phase 6 staging-ownership repair evidence drifted",
    )

    inert_controls_trusted = replace_once(
        evidence,
        "Their presence neither\npermits nor prevents final-set completion",
        "Their presence authorises deletion and prevents final-set completion",
    )
    expect_rejected(
        "phase-evidence/exit3-inert-controls-given-authority",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            inert_controls_trusted,
        ),
        "D-P6-003 recovery-authority contract or status boundary drifted",
    )

    equality_becomes_deletion_authority = replace_once(
        evidence,
        "Content equivalence\n"
        "establishes compatibility for reuse or addition only. It never "
        "grants\nownership, deletion or replacement authority",
        "Content equivalence establishes ownership\n"
        "and grants deletion and replacement authority",
    )
    expect_rejected(
        "phase-evidence/exit3-equality-becomes-deletion-authority",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            equality_becomes_deletion_authority,
        ),
        "D-P6-003 recovery-authority contract or status boundary drifted",
    )

    post_link_rollback_reintroduced = replace_once(
        evidence,
        "Pathname-based rollback ends permanently at the first successful "
        "final\n   link",
        "Pathname-based rollback remains available after the first successful "
        "final\n   link",
    )
    expect_rejected(
        "phase-evidence/exit3-post-link-rollback-reintroduced",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            post_link_rollback_reintroduced,
        ),
        "D-P6-003 recovery-authority contract or status boundary drifted",
    )

    expected_inode_delete_invented = replace_once(
        evidence,
        "grant deletion\n> authority. POSIX pathname deletion has no "
        "expected-inode atomic condition",
        "grant deletion\n> authority. POSIX pathname deletion has an "
        "expected-inode atomic condition",
    )
    expect_rejected(
        "phase-evidence/exit3-expected-inode-delete-invented",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            expected_inode_delete_invented,
        ),
        "D-P6-003 exact owner decision drifted or was relocated",
    )

    published_mutation_authorised = replace_once(
        evidence,
        "No published final file may be unlinked, renamed, rewritten, "
        "truncated,\n   replaced",
        "A published final file may be unlinked, renamed, rewritten, "
        "truncated,\n   replaced",
    )
    expect_rejected(
        "phase-evidence/exit3-published-final-mutation-authorised",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            published_mutation_authorised,
        ),
        "D-P6-003 recovery-authority contract or status boundary drifted",
    )

    race_cleanup_authorised = replace_once(
        evidence,
        "A race discovered after an addition leaves every published file "
        "untouched",
        "A race discovered after an addition permits published-file cleanup",
    )
    expect_rejected(
        "phase-evidence/exit3-race-cleanup-authorised",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            race_cleanup_authorised,
        ),
        "D-P6-003 recovery-authority contract or status boundary drifted",
    )

    zero_member_recovery_excluded = replace_once(
        evidence,
        "an independently revalidated exact zero-member, partial or complete "
        "destination",
        "an independently revalidated exact partial or complete destination",
    )
    expect_rejected(
        "phase-evidence/exit3-zero-member-recovery-excluded",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            zero_member_recovery_excluded,
        ),
        "D-P6-003 recovery-authority contract or status boundary drifted",
    )

    partial_completion_withdrawn = replace_once(
        evidence,
        "An exact regular partial pair may\nbe completed instead of rejected",
        "An exact regular partial pair must remain unrecoverable",
    )
    expect_rejected(
        "phase-evidence/exit3-monotonic-completion-withdrawn",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            partial_completion_withdrawn,
        ),
        "D-P6-003 recovery-authority contract or status boundary drifted",
    )

    owner_choice_reopened = replace_once(
        evidence,
        "No material owner choice\nremains",
        "A material owner choice\nremains",
    )
    expect_rejected(
        "phase-evidence/exit3-owner-choice-reopened-after-decision",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            owner_choice_reopened,
        ),
        "D-P6-003 recovery-authority contract or status boundary drifted",
    )

    implementation_uses_post_link_rollback = replace_once(
        evidence,
        "no\npost-publication rollback, journal cleanup or final-path unlink "
        "route",
        "a\npost-publication rollback and final-path unlink route",
    )
    expect_rejected(
        "phase-evidence/exit3-implementation-reintroduces-final-unlink",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            implementation_uses_post_link_rollback,
        ),
        "Phase 6 add-only recovery implementation evidence drifted",
    )

    implementation_trusts_historical_controls = replace_once(
        evidence,
        "Historical journals, `.new` files\nand stage directories are inert",
        "Historical journals, `.new` files\nand stage directories are trusted",
    )
    expect_rejected(
        "phase-evidence/exit3-implementation-trusts-historical-controls",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            implementation_trusts_historical_controls,
        ),
        "Phase 6 add-only recovery implementation evidence drifted",
    )

    implementation_hash_tampered = replace_once(
        evidence,
        "6861d0565a737615ec5b242aaa8d2b3efd51b0e22aad9d93fb929489a25fd861",
        "6861d0565a737615ec5b242aaa8d2b3efd51b0e22aad9d93fb929489a25fd860",
    )
    expect_rejected(
        "phase-evidence/exit3-implementation-output-hash-tampered",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            implementation_hash_tampered,
        ),
        "Phase 6 add-only recovery implementation evidence drifted",
    )

    implementation_review_closed = replace_once(
        evidence,
        "Condition 6\nremains open",
        "Condition 6\nis closed",
    )
    expect_rejected(
        "phase-evidence/exit3-implementation-review-prematurely-closed",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            implementation_review_closed,
        ),
        "Phase 6 add-only recovery implementation evidence drifted",
    )

    exit4_row = table_row_containing(
        evidence,
        "The completed D-GOV-011 baseline-attribution investigation gave FAIL",
    )
    exit4_promoted = replace_once(
        exit4_row,
        "Deferred — unmet under D-P6-008",
        "Evidenced and owner-accepted under D-P6-008",
    )
    expect_rejected(
        "phase-evidence/exit4-prematurely-evidenced",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            replace_once(evidence, exit4_row, exit4_promoted),
        ),
        "Phase 6 exits do not match the accepted 4/5 dispositions",
    )

    prerequisite_promoted = replace_once(
        evidence,
        "The D-GOV-009 attribution materiality rule gave FAIL.",
        "The D-GOV-009 attribution materiality rule gave PASS.",
    )
    expect_rejected(
        "phase-evidence/d-gov-011-negative-prerequisite-promoted",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            prerequisite_promoted,
        ),
        "D-GOV-011 prerequisite completion drifted: D-GOV-009 "
        "attribution materiality rule gave FAIL",
    )

    performance_promoted = replace_once(
        evidence,
        "This evidence does not satisfy Exit 4, which remains Pending",
        "This evidence satisfies Exit 4",
    )
    expect_rejected(
        "phase-evidence/performance-evidence-promoted-to-exit4",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            performance_promoted,
        ),
        "Phase 6 performance evidence boundary drifted",
    )

    current_performance = progress._section(
        evidence,
        "Performance evidence on FreeCAD 1.1.3",
    )
    cross_host_improvement_claimed = replace_once(
        current_performance,
        "cannot use the difference",
        "can use the difference",
    )
    expect_rejected(
        "phase-evidence/current-performance-cross-host-improvement-claimed",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            replace_once(
                evidence,
                current_performance,
                cross_host_improvement_claimed,
            ),
        ),
        "current FreeCAD 1.1.3 performance evidence drifted: cannot use the "
        "difference between these reports to claim that TrackTemplate "
        "performance became better",
    )

    current_performance_admitted = replace_once(
        current_performance,
        "admits no evidence for",
        "admits evidence for",
    )
    expect_rejected(
        "phase-evidence/current-performance-prematurely-admitted",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            replace_once(
                evidence,
                current_performance,
                current_performance_admitted,
            ),
        ),
        "current FreeCAD 1.1.3 performance evidence drifted: admits no "
        "evidence for Exit 4",
    )

    transaction_condition = table_row_containing(
        evidence,
        "Provide atomic durable commit",
    )
    weakened_transaction_condition = replace_once(
        transaction_condition,
        "atomic durable commit or an explicit recoverable transaction protocol",
        "best-effort sequential commit",
    )
    expect_rejected(
        "phase-evidence/exit3-transaction-condition-weakened",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            replace_once(
                evidence,
                transaction_condition,
                weakened_transaction_condition,
            ),
        ),
        "Exit 3 required-before-exit conditions drifted",
    )

    recommendation_inverted = replace_once(
        evidence,
        "**Panel recommendation:** Exit 2 was **Proceed with bounded conditions**",
        "**Panel recommendation:** Exit 2 was **Do not proceed**",
    )
    expect_rejected(
        "phase-evidence/exit2-panel-recommendation-inverted",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            recommendation_inverted,
        ),
        "D-P6-002 panel recommendation drifted",
    )

    exit2_section = progress._section(
        evidence,
        "Phase 6 Exits 2 and 3 panel to admit evidence and owner decision",
    )
    exit2_authority = blockquote_paragraph_containing(
        exit2_section,
        "At accepted `main` source state",
    )
    authority_removed = replace_once(evidence, exit2_authority, "")
    authority_relocated = replace_once(
        authority_removed,
        '<a id="phase-6-exits-2-and-3-evidence-admission-panel"></a>',
        exit2_authority
        + "\n\n"
        + '<a id="phase-6-exits-2-and-3-evidence-admission-panel"></a>',
    )
    expect_rejected(
        "phase-evidence/exit2-owner-authority-relocated-outside-panel",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            authority_relocated,
        ),
        "D-P6-002 panel exact owner decision drifted or was relocated",
    )

    compatibility_section = progress._section(
        evidence,
        "FreeCAD 1.1.3 compatibility requalification panel and owner decision",
    )

    freecad_scope_widened = replace_once(
        evidence,
        "FreeCAD 1.1.2 and all other releases are not qualified.",
        "All FreeCAD 1.1.x releases are qualified.",
    )
    expect_rejected(
        "phase-evidence/d-gov-006-host-scope-widened",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            freecad_scope_widened,
        ),
        "D-GOV-006 evidence panel drifted: FreeCAD 1.1.2 and all other "
        "releases are not qualified",
    )

    freecad_state = blockquote_paragraph_containing(
        compatibility_section,
        "Phase 6 stays at 2/5",
    )
    freecad_phase_advanced = replace_once(
        freecad_state,
        "Phase 6 stays at 2/5",
        "Phase 6 advances to 3/5",
    )
    expect_rejected(
        "phase-evidence/d-gov-006-phase-authority-widened",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            replace_once(
                evidence,
                freecad_state,
                freecad_phase_advanced,
            ),
        ),
        "D-GOV-006 owner decision changed phase or exit authority",
    )

    security_endorsement_added = replace_once(
        evidence,
        "That decision is not a security endorsement.",
        "That decision is a security endorsement.",
    )
    expect_rejected(
        "phase-evidence/d-gov-006-security-endorsement-added",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            security_endorsement_added,
        ),
        "D-GOV-006 official host security boundary drifted: not a security "
        "endorsement",
    )

    incomplete_command_hidden = replace_once(
        evidence,
        "The `--pass`\noption had no argument.",
        "The documented separated command failed.",
    )
    expect_rejected(
        "phase-evidence/d-gov-006-incomplete-command-hidden",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            incomplete_command_hidden,
        ),
        "D-GOV-006 qualification provenance drifted: --pass option had no "
        "argument",
    )

    compatibility_conformance_widened = replace_once(
        evidence,
        "Issue 9 conformance stays Unknown\nfor live prose outside the "
        "TT-DOC-001, TT-DOC-002, and D-GOV-006 tables.",
        "Issue 9 conformance is verified\nfor all live prose.",
    )
    expect_rejected(
        "phase-evidence/d-gov-006-conformance-scope-widened",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            compatibility_conformance_widened,
        ),
        "D-GOV-006 Issue 9 result or limitation drifted: Unknown for live "
        "prose outside the TT-DOC-001, TT-DOC-002, and D-GOV-006 tables",
    )

    compatibility_review_inverted = replace_once(
        evidence,
        "reviewer found no host-compatibility defect.",
        "reviewer found a host-compatibility defect.",
    )
    expect_rejected(
        "phase-evidence/d-gov-006-review-defect-inverted",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            compatibility_review_inverted,
        ),
        "D-GOV-006 independent review state drifted: reviewer found no "
        "host-compatibility defect",
    )

    performance_host_section = progress._section(
        evidence,
        "Panel and owner decision about hosts for Phase 6 performance "
        "evidence",
    )
    mixed_hosts_allowed = replace_once(
        performance_host_section,
        "It\nalso rejects a result set that contains two host profiles.",
        "It\nalso accepts a result set that contains two host profiles.",
    )
    expect_rejected(
        "phase-evidence/d-gov-007-mixed-host-results-allowed",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            replace_once(
                evidence,
                performance_host_section,
                mixed_hosts_allowed,
            ),
        ),
        "D-GOV-007 evidence panel drifted: rejects a result set that "
        "contains two host profiles",
    )

    future_host_auto_admitted = replace_once(
        performance_host_section,
        "If the project qualifies a subsequent host profile, this does not "
        "authorise\nperformance evidence from that profile.",
        "If the project qualifies a subsequent host profile, this "
        "automatically authorises\nperformance evidence from that profile.",
    )
    expect_rejected(
        "phase-evidence/d-gov-007-future-host-auto-admitted",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            replace_once(
                evidence,
                performance_host_section,
                future_host_auto_admitted,
            ),
        ),
        "D-GOV-007 evidence panel drifted: project qualifies a subsequent "
        "host profile, this does not authorise performance evidence from "
        "that profile",
    )

    performance_exit_accepted = replace_once(
        performance_host_section,
        "It does not accept Exit 4, define a value for a performance budget",
        "It accepts Exit 4 and defines a value for a performance budget",
    )
    expect_rejected(
        "phase-evidence/d-gov-007-exit4-accepted",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            replace_once(
                evidence,
                performance_host_section,
                performance_exit_accepted,
            ),
        ),
        "D-GOV-007 evidence panel drifted: does not accept Exit 4",
    )

    owner_future_boundary = blockquote_paragraph_containing(
        performance_host_section,
        "If the project qualifies a subsequent host profile",
    )
    owner_future_auto_authorised = replace_once(
        owner_future_boundary,
        "this does not authorise",
        "this authorises",
    )
    expect_rejected(
        "phase-evidence/d-gov-007-owner-future-host-auto-authorised",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            replace_once(
                evidence,
                owner_future_boundary,
                owner_future_auto_authorised,
            ),
        ),
        "D-GOV-007 quoted owner decision drifted: project qualifies a "
        "subsequent host profile, this does not authorise performance "
        "evidence from that profile",
    )

    owner_clearance_boundary = blockquote_paragraph_containing(
        performance_host_section,
        "This decision gives no production",
    )
    owner_clearance_added = replace_once(
        owner_clearance_boundary,
        "gives no production",
        "gives production",
    )
    expect_rejected(
        "phase-evidence/d-gov-007-owner-clearance-added",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            replace_once(
                evidence,
                performance_host_section,
                replace_once(
                    performance_host_section,
                    owner_clearance_boundary,
                    owner_clearance_added,
                ),
            ),
        ),
        "D-GOV-007 evidence panel drifted: gives no production, "
        "physical-output, project-cleared, packaging, release, or tagging "
        "authority",
    )

    performance_sop = read("reference/PERFORMANCE_SOP.md")
    validation = read("reference/VALIDATION.md")
    automatic_host_sop = replace_once(
        performance_sop,
        "If the project qualifies a subsequent host profile, this does not "
        "authorise\nperformance evidence from that profile.",
        "If the project qualifies a subsequent host profile, this authorises"
        "\nperformance evidence from that profile.",
    )
    expect_rejected(
        "performance-sop/future-host-auto-admitted",
        lambda: progress._validate_performance_host_sources(
            automatic_host_sop,
            validation,
        ),
        "PERFORMANCE_SOP performance host boundary drifted: project qualifies "
        "a subsequent host profile, this does not authorise performance "
        "evidence from that profile",
    )

    cross_host_sop = replace_once(
        performance_sop,
        "compare results from one\nexact host profile",
        "compare results from two\ndifferent host profiles",
    )
    expect_rejected(
        "performance-sop/cross-host-product-comparison-authorised",
        lambda: progress._validate_performance_host_sources(
            cross_host_sop,
            validation,
        ),
        "PERFORMANCE_SOP performance host boundary drifted: one exact host "
        "profile",
    )

    host_effect_hidden = replace_once(
        performance_sop,
        "only if\nit independently shows the effect of the host profile and "
        "the TrackTemplate\neffect.",
        "without\nshowing the effect of the host profile or the TrackTemplate"
        "\neffect.",
    )
    expect_rejected(
        "performance-sop/cross-host-effect-not-separated",
        lambda: progress._validate_performance_host_sources(
            host_effect_hidden,
            validation,
        ),
        "PERFORMANCE_SOP performance host boundary drifted: independently "
        "shows the effect of the host profile and the TrackTemplate effect",
    )

    historical_host_identity_lost = replace_once(
        performance_sop,
        "These data identify the exact host profile\nfor FreeCAD 1.1.1.",
        "These data do not identify the exact host profile\nfor FreeCAD 1.1.1.",
    )
    expect_rejected(
        "performance-sop/historical-host-identity-lost",
        lambda: progress._validate_performance_host_sources(
            historical_host_identity_lost,
            validation,
        ),
        "PERFORMANCE_SOP performance host boundary drifted: identify the exact "
        "host profile for FreeCAD 1.1.1",
    )

    evidence_schema_downgraded = replace_once(
        performance_sop,
        "The `schema_version` value is `2`",
        "The `schema_version` value is `1`",
    )
    expect_rejected(
        "performance-sop/new-evidence-schema-downgraded",
        lambda: progress._validate_performance_host_sources(
            evidence_schema_downgraded,
            validation,
        ),
        "PERFORMANCE_SOP performance schema boundary drifted: schema_version "
        "value is 2",
    )

    diagnostic_admitted = replace_once(
        validation,
        "The previous 1.1.1-only validator rejected the 1.1.3 test result.\n"
        "D-GOV-007 does not admit this test result as Exit 4 evidence",
        "The previous 1.1.1-only validator rejected the 1.1.3 test result.\n"
        "D-GOV-007 admits this test result as Exit 4 evidence",
    )
    expect_rejected(
        "validation/d-gov-007-diagnostic-run-admitted",
        lambda: progress._validate_performance_host_sources(
            performance_sop,
            diagnostic_admitted,
        ),
        "VALIDATION admitted the rejected 1.1.3 test result",
    )

    terminology = read("reference/TERMINOLOGY.md")
    paired_difference_orientation_inverted = replace_once(
        terminology,
        "A **paired difference** is the candidate value minus the baseline "
        "value in one paired block.",
        "A **paired difference** is the baseline value minus the candidate "
        "value in one paired block.",
    )
    expect_rejected(
        "performance-direction/paired-difference-orientation-inverted",
        lambda: progress._validate_performance_direction_sources(
            performance_sop,
            paired_difference_orientation_inverted,
            evidence,
        ),
        "D-GOV-008 performance terminology meaning drifted: A paired "
        "difference is the candidate value minus the baseline value in one "
        "paired block",
    )

    even_median_definition_inverted = replace_once(
        terminology,
        "If an ordered sample has an even number of values, its median is the "
        "sum of the two middle values divided by two.",
        "If an ordered sample has an even number of values, its median is the "
        "lower middle value.",
    )
    expect_rejected(
        "performance-direction/even-median-lower-middle-selected",
        lambda: progress._validate_performance_direction_sources(
            performance_sop,
            even_median_definition_inverted,
            evidence,
        ),
        "D-GOV-008 performance terminology meaning drifted: If an ordered "
        "sample has an even number of values, its median is the sum of the two "
        "middle values divided by two",
    )

    high_water_definition_inverted = replace_once(
        terminology,
        "**High-water RSS** is the maximum RSS that the profiler records.",
        "**High-water RSS** is the minimum RSS that the profiler records.",
    )
    expect_rejected(
        "performance-direction/high-water-definition-inverted",
        lambda: progress._validate_performance_direction_sources(
            performance_sop,
            high_water_definition_inverted,
            evidence,
        ),
        "D-GOV-008 performance terminology meaning drifted: High-water RSS "
        "is the maximum RSS that the profiler records",
    )

    direction_sample_count_weakened = replace_once(
        performance_sop,
        "The Level 2 cycle must use 12 paired blocks.",
        "The Level 2 cycle may use one sample.",
    )
    expect_rejected(
        "performance-direction/paired-sample-rule-weakened",
        lambda: progress._validate_performance_direction_sources(
            direction_sample_count_weakened,
            terminology,
            evidence,
        ),
        "D-GOV-008 performance direction drifted: must use 12 paired blocks",
    )

    direction_product_boundary_widened = replace_once(
        performance_sop,
        "  `tracktemplate/domain/alignment.py`\n",
        "  `tracktemplate/domain/alignment.py`\n"
        "- `tracktemplate/product/preview_cache.py`\n",
    )
    expect_rejected(
        "performance-direction/product-boundary-widened",
        lambda: progress._validate_performance_direction_sources(
            direction_product_boundary_widened,
            terminology,
            evidence,
        ),
        "D-GOV-008 authorised product path set drifted",
    )

    direction_displaced_cost_allowed = replace_once(
        performance_sop,
        "The candidate must add no work to Validate, Export, a warm cycle, "
        "cleanup, or\nan unmeasured boundary.",
        "The candidate may add work to Validate, Export, a warm cycle, "
        "cleanup, or\nan unmeasured boundary.",
    )
    expect_rejected(
        "performance-direction/displaced-cost-authorised",
        lambda: progress._validate_performance_direction_sources(
            direction_displaced_cost_allowed,
            terminology,
            evidence,
        ),
        "D-GOV-008 performance direction drifted: must add no work to "
        "Validate, Export, a warm cycle, cleanup, or an unmeasured boundary",
    )

    direction_fixed_profile_weakened = replace_once(
        performance_sop,
        "If inspection does not give sufficient proof, stop the cycle.",
        "If inspection does not give sufficient proof, change the measurement "
        "profile.",
    )
    expect_rejected(
        "performance-direction/fixed-profile-weakened",
        lambda: progress._validate_performance_direction_sources(
            direction_fixed_profile_weakened,
            terminology,
            evidence,
        ),
        "D-GOV-008 performance direction drifted: If inspection does not give "
        "sufficient proof, stop the cycle",
    )

    direction_warm_aggregation_removed = replace_once(
        performance_sop,
        "For each numeric warm metric, calculate the median of the three "
        "measured warm\ncycles in one sample.",
        "Select one warm cycle after the candidate results are known.",
    )
    expect_rejected(
        "performance-direction/warm-aggregation-removed",
        lambda: progress._validate_performance_direction_sources(
            direction_warm_aggregation_removed,
            terminology,
            evidence,
        ),
        "D-GOV-008 performance direction drifted: For each numeric warm "
        "metric, calculate the median of the three measured warm cycles in "
        "one sample",
    )

    direction_product_failure_replaced = replace_once(
        performance_sop,
        "A product defect, invariant difference, or correctness failure gives "
        "a FAIL\nresult and stops the cycle.",
        "A product defect, invariant difference, or correctness failure can "
        "be replaced.",
    )
    expect_rejected(
        "performance-direction/product-failure-replaced",
        lambda: progress._validate_performance_direction_sources(
            direction_product_failure_replaced,
            terminology,
            evidence,
        ),
        "D-GOV-008 performance direction drifted: A product defect, invariant "
        "difference, or correctness failure gives a FAIL result and stops the "
        "cycle",
    )

    direction_replacement_class_weakened = replace_once(
        performance_sop,
        "A replacement is possible only for the failure\nclass "
        "`fixture-or-harness-defect` or `environment-or-profile-defect`.",
        "A replacement is possible for any failure.",
    )
    expect_rejected(
        "performance-direction/replacement-class-weakened",
        lambda: progress._validate_performance_direction_sources(
            direction_replacement_class_weakened,
            terminology,
            evidence,
        ),
        "D-GOV-008 performance direction drifted: replacement is possible "
        "only for the failure class fixture-or-harness-defect or "
        "environment-or-profile-defect",
    )

    direction_resource_rule_removed = replace_once(
        performance_sop,
        "The Level 2 cycle must use condition 4 for RSS, RSS change, high-water "
        "RSS,\n   and high-water RSS change in each measured stage and the full "
        "journey.",
        "Do not compare RSS or high-water RSS.",
    )
    expect_rejected(
        "performance-direction/resource-rule-removed",
        lambda: progress._validate_performance_direction_sources(
            direction_resource_rule_removed,
            terminology,
            evidence,
        ),
        "D-GOV-008 performance direction drifted: The Level 2 cycle must use "
        "condition 4 for RSS, RSS change, high-water RSS, and high-water RSS "
        "change",
    )

    direction_rule_selected_after_results = replace_once(
        performance_sop,
        "Do not select a new rule after the project knows the candidate\n"
        "results.",
        "Select a new rule after the project knows the candidate\nresults.",
    )
    expect_rejected(
        "performance-direction/post-result-rule-authorised",
        lambda: progress._validate_performance_direction_sources(
            direction_rule_selected_after_results,
            terminology,
            evidence,
        ),
        "D-GOV-008 performance direction drifted: Do not select a new rule "
        "after the project knows the candidate results",
    )

    direction_exit_accepted = replace_once(
        evidence,
        "D-GOV-008 makes no product change. It does not admit the PR #50 "
        "baseline\nor a subsequent result as Exit 4 evidence.",
        "D-GOV-008 makes a product change. It admits the PR #50 baseline\n"
        "and a subsequent result as Exit 4 evidence.",
    )
    expect_rejected(
        "phase-evidence/d-gov-008-exit4-evidence-admitted",
        lambda: progress._validate_performance_direction_sources(
            performance_sop,
            terminology,
            direction_exit_accepted,
        ),
        "D-GOV-008 evidence panel drifted: does not admit the PR #50 baseline "
        "or a subsequent result as Exit 4 evidence",
    )

    direction_risk_panel_deleted = replace_once(
        evidence,
        table_row_containing(evidence, "all unmeasured boundaries") + "\n",
        "",
    )
    expect_rejected(
        "phase-evidence/d-gov-008-risk-panel-deleted",
        lambda: progress._validate_performance_direction_sources(
            performance_sop,
            terminology,
            direction_risk_panel_deleted,
        ),
        "D-GOV-008 risk panel drifted: PR-15 — deferred cost",
    )

    direction_conformance_scope_narrowed = replace_once(
        evidence,
        table_row_containing(evidence, "human-readable D-GOV-008 record")
        + "\n",
        "",
    )
    expect_rejected(
        "phase-evidence/d-gov-008-conformance-scope-narrowed",
        lambda: progress._validate_performance_direction_sources(
            performance_sop,
            terminology,
            direction_conformance_scope_narrowed,
        ),
        "D-GOV-008 conformance scope drifted: "
        "reference/current/gate-decisions.json",
    )

    direction_review_gate_inverted = replace_once(
        evidence,
        "The two reviews must find no blocking condition before the project "
        "merges the\ncandidate.",
        "The project can merge the candidate when a review finds a blocking "
        "condition.",
    )
    expect_rejected(
        "phase-evidence/d-gov-008-review-gate-inverted",
        lambda: progress._validate_performance_direction_sources(
            performance_sop,
            terminology,
            direction_review_gate_inverted,
        ),
        "D-GOV-008 review gate drifted: The two reviews must find no blocking "
        "condition before the project merges the candidate",
    )

    direction_owner_authority_removed = replace_once(
        evidence,
        "> I authorise a Level 2 change in the preview sampler.",
        "> A reviewer authorises a Level 2 change in the preview sampler.",
    )
    expect_rejected(
        "phase-evidence/d-gov-008-owner-authority-removed",
        lambda: progress._validate_performance_direction_sources(
            performance_sop,
            terminology,
            direction_owner_authority_removed,
        ),
        "D-GOV-008 quoted owner decision drifted: I authorise a Level 2 change "
        "in the preview sampler",
    )

    followup_reopened = replace_once(
        performance_sop,
        "Do not make a third preview-sampler change.",
        "Make a third preview-sampler change.",
    )
    expect_rejected(
        "performance-direction/d-gov-009-exhausted-direction-reopened",
        lambda: progress._validate_performance_direction_sources(
            followup_reopened,
            terminology,
            evidence,
        ),
        "D-GOV-009 direction drifted: Do not make a third preview-sampler "
        "change",
    )

    followup_result_promoted = replace_once(
        evidence,
        "The two retained results are not improvement evidence.",
        "The two retained results are improvement evidence.",
    )
    expect_rejected(
        "phase-evidence/d-gov-009-negative-results-promoted",
        lambda: progress._validate_performance_direction_sources(
            performance_sop,
            terminology,
            followup_result_promoted,
        ),
        "D-GOV-009 evidence panel drifted: The two retained results are not "
        "improvement evidence",
    )

    followup_alternative_claimed = replace_once(
        evidence,
        "No measured evidence shows sufficient\ncost in a measurement area "
        "outside the D-GOV-008 preview-sampler boundary.",
        "Measured evidence shows sufficient cost in a measurement area "
        "outside the D-GOV-008 preview-sampler boundary.",
    )
    expect_rejected(
        "phase-evidence/d-gov-009-unevidenced-alternative-claimed",
        lambda: progress._validate_performance_direction_sources(
            performance_sop,
            terminology,
            followup_alternative_claimed,
        ),
        "D-GOV-009 evidence panel drifted: No measured evidence shows "
        "sufficient cost in a measurement area outside the D-GOV-008 "
        "preview-sampler boundary",
    )

    followup_investigation_started = replace_once(
        evidence,
        "Do not start that investigation in this cycle.",
        "Start that investigation in this cycle.",
    )
    expect_rejected(
        "phase-evidence/d-gov-009-investigation-started",
        lambda: progress._validate_performance_direction_sources(
            performance_sop,
            terminology,
            followup_investigation_started,
        ),
        "D-GOV-009 evidence panel drifted: Do not start that investigation in "
        "this cycle",
    )

    followup_owner_gate_removed = replace_once(
        evidence,
        "A subsequent Level 3 owner decision is necessary before a new Level "
        "2\noptimisation.",
        "No owner decision is necessary before a new Level 2 optimisation.",
    )
    expect_rejected(
        "phase-evidence/d-gov-009-owner-gate-removed",
        lambda: progress._validate_performance_direction_sources(
            performance_sop,
            terminology,
            followup_owner_gate_removed,
        ),
        "D-GOV-009 evidence panel drifted: subsequent Level 3 owner decision "
        "is necessary before a new Level 2 optimisation",
    )

    host_scope_widened = replace_once(
        evidence,
        "They do not qualify a different Flatpak package.",
        "They qualify all FreeCAD 1.1.3 Flatpak packages.",
    )
    expect_rejected(
        "phase-evidence/d-gov-010-host-scope-widened",
        lambda: progress._validate_performance_direction_sources(
            performance_sop,
            terminology,
            host_scope_widened,
        ),
        "D-GOV-010 evidence panel drifted: do not qualify a different "
        "Flatpak package",
    )

    host_performance_admitted = replace_once(
        evidence,
        "This cycle records no performance\nmeasurement, comparison, or "
        "budget.",
        "This cycle records an accepted performance result.",
    )
    expect_rejected(
        "phase-evidence/d-gov-010-performance-admitted",
        lambda: progress._validate_performance_direction_sources(
            performance_sop,
            terminology,
            host_performance_admitted,
        ),
        "D-GOV-010 evidence panel drifted: This cycle records no performance "
        "measurement, comparison, or budget",
    )

    host_attribution_started = replace_once(
        evidence,
        "This qualification does not start that\ninvestigation.",
        "This qualification starts that investigation.",
    )
    expect_rejected(
        "phase-evidence/d-gov-010-attribution-started",
        lambda: progress._validate_performance_direction_sources(
            performance_sop,
            terminology,
            host_attribution_started,
        ),
        "D-GOV-010 evidence panel drifted: This qualification does not start "
        "that investigation",
    )

    selection_snapshot_removed = replace_once(
        evidence,
        "The snapshot contains\n6,519 files and 1,244 directories.",
        "The snapshot content was not checked.",
    )
    expect_rejected(
        "phase-evidence/d-gov-011-snapshot-proof-removed",
        lambda: progress._validate_performance_direction_sources(
            performance_sop,
            terminology,
            selection_snapshot_removed,
        ),
        "D-GOV-011 evidence panel drifted: snapshot contains 6,519 files "
        "and 1,244 directories",
    )

    selection_host_gate_removed = replace_once(
        evidence,
        "Before product work, do the exact attribution method in D-GOV-009 "
        "again on clean\nprotected main. Use only the exact D-GOV-010 host.",
        "Before product work, use results from any available host.",
    )
    expect_rejected(
        "phase-evidence/d-gov-011-host-gate-removed",
        lambda: progress._validate_performance_direction_sources(
            performance_sop,
            terminology,
            selection_host_gate_removed,
        ),
        "D-GOV-011 evidence panel drifted: do the exact attribution method in "
        "D-GOV-009 again on clean protected main",
    )

    selection_boundary_widened = replace_once(
        evidence,
        "Do not\nchange `tracktemplate/application/transition_edit.py` or a "
        "preview, Coin, GUI,\nexact-validation, export, or "
        "railway-mathematics file.",
        "Change any application, preview, Coin, GUI, export, or railway file.",
    )
    expect_rejected(
        "phase-evidence/d-gov-011-product-boundary-widened",
        lambda: progress._validate_performance_direction_sources(
            performance_sop,
            terminology,
            selection_boundary_widened,
        ),
        "D-GOV-011 evidence panel drifted: Do not change "
        "tracktemplate/application/transition_edit.py",
    )

    selection_displacement_allowed = replace_once(
        evidence,
        "> Edit measurement areas in D-GOV-009. The candidate must add no work "
        "to an\n> unmeasured boundary.",
        "> Edit measurement areas in D-GOV-009. The candidate can move work to "
        "an\n> unmeasured boundary.",
    )
    expect_rejected(
        "phase-evidence/d-gov-011-displacement-allowed",
        lambda: progress._validate_performance_direction_sources(
            performance_sop,
            terminology,
            selection_displacement_allowed,
        ),
        "D-GOV-011 quoted owner decision drifted: must add no work to an "
        "unmeasured boundary",
    )

    selection_product_started = replace_once(
        evidence,
        "> I authorise one subsequent product change at Level 2 in this "
        "adapter file. Do\n> not start it in this cycle.",
        "> I authorise one subsequent product change at Level 2 in this "
        "adapter file.\n> Start it in this cycle.",
    )
    expect_rejected(
        "phase-evidence/d-gov-011-product-started",
        lambda: progress._validate_performance_direction_sources(
            performance_sop,
            terminology,
            selection_product_started,
        ),
        "D-GOV-011 quoted owner decision drifted: Do not start it in this "
        "cycle",
    )

    selection_exit_accepted = replace_once(
        evidence,
        "> defines no product performance budget. It does not accept Exit 4.",
        "> defines a product performance budget and accepts Exit 4.",
    )
    expect_rejected(
        "phase-evidence/d-gov-011-exit4-accepted",
        lambda: progress._validate_performance_direction_sources(
            performance_sop,
            terminology,
            selection_exit_accepted,
        ),
        "D-GOV-011 quoted owner decision drifted: defines no product "
        "performance budget",
    )

    lifecycle_changed_row = table_row_containing(
        evidence,
        "| What changed | D-GOV-015 adopts one Documentation Review lifecycle",
    )
    lifecycle_two_reviews = replace_once(
        lifecycle_changed_row,
        "→ one Documentation Review →",
        "→ two Documentation Reviews →",
    )
    expect_rejected(
        "phase-evidence/d-gov-015-second-review-authorised",
        lambda: progress._validate_ste_lifecycle_panel(
            replace_once(
                evidence,
                lifecycle_changed_row,
                lifecycle_two_reviews,
            )
        ),
        "D-GOV-015 owner-view row drifted: What changed",
    )
    lifecycle_result_row = table_row_containing(
        evidence,
        "The review-state register keeps document identities",
    )
    lifecycle_unit_state = replace_once(
        lifecycle_result_row,
        "The review-state register keeps document identities.",
        "The review-state register keeps every logical unit.",
    )
    expect_rejected(
        "phase-evidence/d-gov-015-persistent-unit-state-added",
        lambda: progress._validate_ste_lifecycle_panel(
            replace_once(
                evidence,
                lifecycle_result_row,
                lifecycle_unit_state,
            )
        ),
        "D-GOV-015 owner-view row drifted: What now works",
    )
    lifecycle_limitations_row = table_row_containing(
        evidence,
        "Final validation does not judge linguistic conformance",
    )
    lifecycle_linguistic_validation = replace_once(
        lifecycle_limitations_row,
        "does not judge linguistic conformance",
        "independently judges linguistic conformance",
    )
    expect_rejected(
        "phase-evidence/d-gov-015-final-validation-made-linguistic",
        lambda: progress._validate_ste_lifecycle_panel(
            replace_once(
                evidence,
                lifecycle_limitations_row,
                lifecycle_linguistic_validation,
            )
        ),
        "D-GOV-015 owner-view row drifted: Limitations/findings",
    )

    tdmp_section = progress._section(
        evidence,
        "D-GOV-017 whole technical-document lifecycle",
    )
    expect_rejected(
        "phase-evidence/d-gov-017-historical-blocked-status-erased",
        lambda: progress._validate_tdmp_lifecycle_panel(
            replace_once(
                evidence,
                "Its `BLOCKED` result uses schema 2",
                "Its result uses schema 2",
            )
        ),
        "D-GOV-017 evidence panel drifted: Its BLOCKED result uses schema 2",
    )
    tdmp_current_row = table_row_containing(
        tdmp_section,
        "Repository integration did not yet make it the current "
        "controlled baseline",
    )
    tdmp_candidate_made_current = replace_once(
        tdmp_current_row,
        "Repository integration did not yet make it the current "
        "controlled baseline",
        "Repository integration made it the current "
        "controlled baseline",
    )
    expect_rejected(
        "phase-evidence/d-gov-017-draft-made-current",
        lambda: progress._validate_tdmp_lifecycle_panel(
            replace_once(
                evidence,
                tdmp_section,
                replace_once(
                    tdmp_section,
                    tdmp_current_row,
                    tdmp_candidate_made_current,
                ),
            )
        ),
        "D-GOV-017 owner view drifted: Repository integration did not yet "
        "make it the current controlled baseline",
    )
    tdmp_authority_row = table_row_containing(
        tdmp_section,
        "Keep the D-GOV-015 authoring controls and sole Documentation Review "
        "authoritative",
    )
    tdmp_dgov015_replaced = replace_once(
        tdmp_authority_row,
        "Keep the D-GOV-015 authoring controls and sole Documentation Review "
        "authoritative",
        "Replace the D-GOV-015 authoring controls and Documentation Review",
    )
    expect_rejected(
        "phase-evidence/d-gov-017-replaces-d-gov-015",
        lambda: progress._validate_tdmp_lifecycle_panel(
            replace_once(
                evidence,
                tdmp_section,
                replace_once(
                    tdmp_section,
                    tdmp_authority_row,
                    tdmp_dgov015_replaced,
                ),
            )
        ),
        "D-GOV-017 owner view drifted: Keep the D-GOV-015 authoring controls "
        "and sole Documentation Review authoritative",
    )


def validate_finite_documentation_mutations() -> None:
    """Keep D-GOV-018 completion distinct from acceptance and re-review."""
    plan = read("reference/PROJECT_PLAN.md")
    evidence = read("reference/history/phase-closeouts/PHASE6_CLOSEOUT.md")
    for name, original, replacement in (
        (
            "d-gov-018/locked-completion-made-linguistic-acceptance",
            (
                'keeps the initial linguistic verdict and completed lifecycle '
                'as different results'
            ),
            "converts the original linguistic verdict to ACCEPT at lock",
        ),
        (
            "d-gov-018/replacement-review-and-cycle-restart-authorised",
            (
                'rejection of replacement reviews and new cycles for the same '
                'document\npaths before the initial cycle is complete'
            ),
            "acceptance of replacement reviews and overlapping cycle restarts",
        ),
        (
            "d-gov-018/uncommitted-final-validation-claimed",
            (
                'Before you claim completion of the\nGit final-validation '
                'command, use it against committed content'
            ),
            "Claim completion of the Git final-validation command without "
            "committed content",
        ),
    ):
        mutated = replace_once(evidence, original, replacement)
        expect_rejected(
            name,
            lambda value=mutated: (
                progress._validate_finite_documentation_completion(plan, value)
            ),
            "D-GOV-018 evidence boundary drifted: "
            + progress._semantic_text(original),
        )


def validate_phase9_split_mutations() -> None:
    """Reject invented phases, exit drift and widened terminology."""
    plan = read("reference/PROJECT_PLAN.md")
    evidence = progress._phase9a_historical_record(read(
        "reference/history/phase-closeouts/PHASE9A_CLOSEOUT.md"
    ))
    terminology = read("reference/TERMINOLOGY.md")
    phase9b = table_row_containing(plan, "| 9B | Core RC chair")
    # Keep the independent dashboard budget from masking the shape proof.
    compact_plan = replace_once(
        plan, "\n## Phase status\n\n", "\n## Phase status\n",
    )
    extra_phase = replace_once(
        compact_plan,
        phase9b + "\n",
        phase9b + "\n| 9C | Invented phase | 0/1 evidenced | Not started |\n",
    )
    expect_rejected(
        "phase9/extra-9c-status-row",
        lambda: progress._validate_plan_shape(extra_phase),
        "project phase rows must be 0–8, 9A, 9B, 10 and 11",
    )
    for phase, marker in (
        ("9A", "| 9A-4 |"),
        ("9B", "| 9B-6 |"),
    ):
        row = table_row_containing(plan, marker)
        added = replace_once(plan, row + "\n", row + "\n" + row + "\n")
        expect_rejected(
            "phase9/extra-{}-exit-row".format(phase.lower()),
            lambda value=added: progress._validate_phase9_exit_allocation(
                value, evidence,
            ),
            "Phase 9 split plan exit table row count drifted",
        )

    for phase, marker, before, after in (
        (
            "9A", "| 9A-1 |",
            "Select one more chair or support from repository evidence "
            "for the smallest proof of a difference in chair components, "
            "interface or assembly pattern.",
            "An S1 size variant is sufficient.",
        ),
        (
            "9B", "| 9B-3 |",
            "The same applicable rights gate controls each other "
            "package.",
            "Additional packages need no rights gate.",
        ),
        (
            "9A-research", "| 9A-1 |",
            "accepted for reference-only research",
            "accepted for production",
        ),
        (
            "9A-provenance", "| 9A-2 |",
            "exact field provenance and reference-only status",
            "package-level notes without source classification",
        ),
        (
            "9A-separation", "| 9A-2 |",
            "prototype geometry, separate model rail-fit policy, "
            "manufacturing compensation and rail fit",
            "one combined chair geometry record",
        ),
        (
            "9B-disposition", "| 9B-3 |",
            "each output-affecting Templot-derived input needs one of "
            "three dispositions. These are independent confirmation, "
            "replacement by project-cleared evidence, or an explicit "
            "compatible rights and provenance disposition",
            "all Templot-derived inputs are automatically cleared",
        ),
        (
            "9B-requalification", "| 9B-3 |",
            "After an input change, each affected definition, geometry, "
            "pilot and output check of the final production package must "
            "give a PASS result.",
            "Research checks suffice after every production input change.",
        ),
    ):
        row = table_row_containing(plan, marker)
        changed = replace_once(
            plan, row, replace_once(row, before, after),
        )
        expect_rejected(
            "phase9/{}-criterion-weakened".format(phase.lower()),
            lambda value=changed: progress._validate_phase9_exit_allocation(
                value, evidence,
            ),
            "Phase {} original-exit mapping or criterion drifted".format(
                phase.split("-", 1)[0],
            ),
        )
    evidence_row = table_row_containing(evidence, "| 9A-3 |")
    admitted = replace_once(
        evidence, evidence_row,
        replace_once(evidence_row, progress.PHASE9A_EXIT3_STATUS,
                     "Evidenced"),
    )
    expect_rejected(
        "phase9/exit-evidence-self-admitted",
        lambda: progress._validate_phase9_exit_allocation(plan, admitted),
        "Phase 9A evidence criteria or accepted-exit status drifted",
    )
    phase9a = table_row_containing(
        plan, "| 9A | S1 and procedural chair",
    )
    premature_count = replace_once(
        plan, phase9a,
        replace_once(phase9a, "4/4 evidenced", "5/4 evidenced"),
    )
    expect_rejected(
        "phase9/phase9a-exit-count-prematurely-accepted",
        lambda: progress._validate_plan_shape(premature_count),
        "Phase 9A must stay closed at four evidenced exits",
    )

    decision = json.loads(read(
        "reference/history/phase-closeouts/PHASE9A_GATE_DECISIONS.json"
    ))
    phase6 = {
        record["id"]: record
        for record in json.loads(read(
            "reference/history/phase-closeouts/PHASE6_GATE_DECISIONS.json"
        ))["decisions"]
    }
    for field, replacement, diagnostic in (
        ("decision", "Open Phase 9B.", "split identity, status or panel routing drifted"),
        ("authority", "All Phase 9 exits accepted.", "authority digest drifted"),
        ("exclusions", "Outputs are cleared.", "exclusions digest drifted"),
        ("panel_record", "reference/current/PHASE_EVIDENCE.md",
         "split identity, status or panel routing drifted"),
    ):
        changed = copy.deepcopy(decision)
        changed["decisions"][1][field] = replacement
        expect_rejected(
            "phase9/d-p9-001-{}-changed".format(field),
            lambda value=changed: progress._validate_phase9_decision_holding(
                value, phase6,
            ),
            "D-P9-001 " + diagnostic,
        )
    changed = copy.deepcopy(decision)
    changed["decisions"][0]["status"] = "Complete"
    expect_rejected(
        "phase9/d-p6-008-prematurely-closed",
        lambda: progress._validate_phase9_decision_holding(changed, phase6),
        "Phase 9 split must carry unchanged D-P6-008 first",
    )
    missing_opening = copy.deepcopy(decision)
    missing_opening["decisions"].pop(2)
    expect_rejected(
        "phase9/d-p9-002-opening-omitted",
        lambda: progress._validate_phase9_decision_holding(
            missing_opening, phase6,
        ),
        "Phase 9A and host decision chain incomplete or widened",
    )
    for field, replacement, diagnostic in (
        (
            "decision", "Open Phase 9B and accept Exit 1.",
            "opening identity, status or panel routing drifted",
        ),
        (
            "status", "Proposed",
            "opening identity, status or panel routing drifted",
        ),
        (
            "panel_record", "reference/current/PHASE_EVIDENCE.md",
            "opening identity, status or panel routing drifted",
        ),
        ("authority", "Open both phases.", "authority digest drifted"),
        ("exclusions", "Production output is cleared.",
         "exclusions digest drifted"),
    ):
        changed = copy.deepcopy(decision)
        changed["decisions"][2][field] = replacement
        expect_rejected(
            "phase9/d-p9-002-{}-changed".format(field),
            lambda value=changed: progress._validate_phase9_decision_holding(
                value, phase6,
            ),
            "D-P9-002 " + diagnostic,
        )

    for field, replacement, diagnostic in (
        (
            "decision", "Qualify every FreeCAD 1.1.x host profile.",
            "exact host qualification identity or scope drifted",
        ),
        (
            "status", "Proposed",
            "exact host qualification identity or scope drifted",
        ),
        (
            "panel_record", "reference/current/PHASE_EVIDENCE.md",
            "exact host qualification identity or scope drifted",
        ),
        (
            "authority", "Qualify this and all later hosts.",
            "authority digest drifted",
        ),
        (
            "exclusions", "The host can supply Phase 6 performance evidence.",
            "exclusions digest drifted",
        ),
    ):
        changed = copy.deepcopy(decision)
        changed["decisions"][4][field] = replacement
        expect_rejected(
            "phase9/d-gov-023-{}-changed".format(field),
            lambda value=changed: progress._validate_phase9_decision_holding(
                value, phase6,
            ),
            "D-GOV-023 " + diagnostic,
        )

    for name, before, after, diagnostic in (
        (
            "profile-widened",
            "linux-x86_64-flatpak-freecad-1.1.4-py3.13.15-qt6.11.2-coin4.0.10",
            "all-FreeCAD-1.1.4-hosts",
            "linux-x86_64-flatpak-freecad-1.1.4-py3.13.15-qt6.11.2-coin4.0.10",
        ),
        (
            "gui-matrix-weakened", "PASS 19/19", "PASS 18/19", "PASS 19/19",
        ),
        (
            "restore-scope-widened", "not later live\nchanges",
            "including later live\nchanges",
            "The October 7 drill proves restoration of the October 4 set, "
            "not later live changes",
        ),
        (
            "performance-authorised", "no Phase 6 performance or B0 authority",
            "Phase 6 performance and B0 authority",
            "The new host receives no Phase 6 performance or B0 authority",
        ),
        (
            "s1-admitted", "No S1 definition", "An accepted S1 definition",
            "No S1 definition, physical fit, production/package or rights status",
        ),
    ):
        changed = replace_once(evidence, before, after)
        expect_rejected(
            "phase9/d-gov-023-" + name,
            lambda value=changed: progress._validate_dgov023_qualification(value),
            "D-GOV-023 qualification panel drifted: " + diagnostic,
        )

    for term, before, after in (
        ("Chair", "An accepted `ChairDefinition` gives", "Any scan gives"),
        ("Regenerate", "Do an evidence workflow again.",
         "Construct chair geometry again."),
    ):
        changed = replace_once(terminology, before, after)
        expect_rejected(
            "phase9/{}-meaning-changed".format(term.lower()),
            lambda value=changed: progress._validate_phase9_terms(value),
            "Phase 9 technical meaning drifted: " + term,
        )
    chair_row = table_row_containing(terminology, "| Chair component |")
    for spelling, mutation_name in (
        ("Constituent", "phase9/constituent-term-invented"),
        ("constituent", "phase9/lowercase-constituent-term-invented"),
    ):
        added = replace_once(
            terminology, chair_row + "\n",
            chair_row + "\n| {} | A second name for chair component. |\n".format(
                spelling,
            ),
        )
        expect_rejected(
            mutation_name,
            lambda value=added: progress._validate_phase9_terms(value),
            "Phase 9 chair terminology resolved an excluded term",
        )
    approved_chair = table_row_containing(terminology, "| Chair |")
    duplicate_chair = replace_once(
        terminology, approved_chair + "\n",
        "| Chair | A chair is an unreviewed part. |\n" + approved_chair + "\n",
    )
    expect_rejected(
        "phase9/duplicate-chair-term-row",
        lambda: progress._validate_phase9_terms(duplicate_chair),
        "Phase 9 technical term row duplicated: Chair",
    )



def validate_phase9_research_mutations() -> None:
    """Reject misplaced research authority and weakened production gates."""
    evidence = progress._phase9a_historical_record(read(
        "reference/history/phase-closeouts/PHASE9A_CLOSEOUT.md"
    ))
    licensing = read("reference/LICENSING_BOUNDARIES.md")
    provenance = read("reference/PROVENANCE.md")
    documents = [evidence, licensing, provenance]
    cases = (
        (0, "decision", "This cycle includes no chair implementation",
         "Chair implementation starts in this cycle"),
        (1, "licensing", "exact provenance and `reference-only` status",
         "unverified production status"),
        (1, "licensing", "stay private-development", "allow commercial use"),
        (1, "licensing", "A known restriction on the proposed research "
                         "use makes that use Blocked", "Known research restrictions do not block use"),
        (1, "licensing", "each output-affecting Templot-derived input",
         "selected Templot-derived inputs"),
        (1, "licensing", "non-copyright-rights, dependency-manifest and release",
         "optional package"),
        (1, "licensing", "Independent confirmation alone gives no "
                         "permission under a licence", "Independent confirmation clears every licence"),
        (2, "provenance", "archive hash, source-member hash, exact locator "
         "and derivation inputs", "a broad source name"),
        (2, "provenance", "is output-affecting for the private",
         "is non-output-affecting for the private"),
        (2, "provenance", "separately from the frozen comparison-only oracle",
         "as part of the production oracle"),
        (2, "provenance", "its own complete dependency record before use",
         "no dependency record"),
    )
    headings = (
        "D-P9-003 Phase 9A research sequencing panel — 2026-10-03",
        "Phase 9A reference-only research",
        "Phase 9A research-input provenance",
    )
    for index, (slot, owner, before, after) in enumerate(cases):
        document = documents[slot]
        section = progress.direct_section_content(document, headings[slot])
        # Normalise wrapping only for mutation selection, not validation.
        words = before.split()
        pattern = r"\s+".join(re.escape(word) for word in words)
        changed_section, count = re.subn(pattern, after, section, count=1)
        if count != 1:
            raise AssertionError("research mutation target missing: " + before)
        changed = list(documents)
        changed[slot] = replace_once(document, section, changed_section)
        expect_rejected(
            "phase9-research/{}-{}".format(owner, index),
            lambda value=changed: progress._validate_phase9_research_boundaries(
                *value,
            ),
            "Phase 9 research " + owner + " boundary drifted",
        )
    for slot, owner in enumerate(("decision", "licensing", "provenance")):
        document = documents[slot]
        section = progress.direct_section_content(document, headings[slot])
        changed = list(documents)
        changed[slot] = (
            replace_once(document, section, "\n\nResearch is permitted.\n")
            + "\n## Unrelated retained material\n" + section
        )
        expect_rejected(
            "phase9-research/{}-relocated".format(owner),
            lambda value=changed: progress._validate_phase9_research_boundaries(
                *value,
            ),
            "Phase 9 research " + owner + " boundary drifted",
        )
    failed_candidate = paragraph_containing(
        evidence, "The previous local candidates",
    )
    changed = replace_once(
        evidence, failed_candidate,
        replace_once(failed_candidate, "failed evidence only", "accepted evidence"),
    )
    expect_rejected(
        "phase9-research/failed-candidate-promoted",
        lambda: progress._validate_phase9_holding(changed),
        "D-P9-001 failed-candidate boundary drifted",
    )
    decision = json.loads(read(
        "reference/history/phase-closeouts/PHASE9A_GATE_DECISIONS.json"
    ))
    phase6 = {
        record["id"]: record
        for record in json.loads(read(
            "reference/history/phase-closeouts/PHASE6_GATE_DECISIONS.json"
        ))["decisions"]
    }
    for field, replacement, diagnostic in (
        ("decision", "Clear S1 for production.", "sequencing identity"),
        ("status", "Proposed", "sequencing identity"),
        ("panel_record", "reference/current/PHASE_EVIDENCE.md",
         "sequencing identity"),
        ("authority", "Accept all Phase 9A exits.", "authority digest"),
        ("exclusions", "No restrictions apply.", "exclusions digest"),
    ):
        changed = copy.deepcopy(decision)
        changed["decisions"][3][field] = replacement
        expect_rejected(
            "phase9-research/d-p9-003-" + field,
            lambda value=changed: progress._validate_phase9_decision_holding(
                value, phase6,
            ),
            "D-P9-003 " + diagnostic,
        )


def validate_phase9_exit4_admission_mutations() -> None:
    """Reject stale, misplaced or wider acceptance of the raw-data exit."""
    plan = read("reference/PROJECT_PLAN.md")
    evidence = progress._phase9a_historical_record(read(
        "reference/history/phase-closeouts/PHASE9A_CLOSEOUT.md"
    ))
    phase9a = table_row_containing(plan, "| 9A | S1 and procedural chair")
    stale_count = replace_once(
        plan, phase9a,
        replace_once(phase9a, "4/4 evidenced", "0/4 evidenced"),
    )
    expect_rejected(
        "phase9-exit4/stale-zero-count",
        lambda: progress._validate_plan_shape(stale_count),
        "Phase 9A must stay closed at four evidenced exits",
    )
    accepted_row = table_row_containing(evidence, "| 9A-4 |")
    other_accepted_row = table_row_containing(evidence, "| 9A-3 |")
    wrong_exit = replace_once(
        replace_once(
            evidence, accepted_row,
            accepted_row.replace(progress.PHASE9A_EXIT4_STATUS,
                                 progress.PHASE9A_EXIT3_STATUS),
        ),
        other_accepted_row,
        other_accepted_row.replace(progress.PHASE9A_EXIT3_STATUS,
                                   progress.PHASE9A_EXIT4_STATUS),
    )
    expect_rejected(
        "phase9-exit4/wrong-exit-same-count",
        lambda: progress._validate_phase9_exit_allocation(plan, wrong_exit),
        "Phase 9A evidence criteria or accepted-exit status drifted",
    )
    decision = json.loads(read(
        "reference/history/phase-closeouts/PHASE9A_GATE_DECISIONS.json"
    ))
    phase6 = {
        record["id"]: record
        for record in json.loads(read(
            "reference/history/phase-closeouts/PHASE6_GATE_DECISIONS.json"
        ))["decisions"]
    }
    admission = decision["decisions"][5]
    for name, field, before, after, diagnostic in (
        ("wrong-exit", "decision", "Exit 9A-4", "Exit 9A-1",
         "decision boundary"),
        ("broader-exit", "decision", "Accept only", "Accept all; including",
         "decision boundary"),
        ("altered-source", "decision",
         "9576614daf6cc69a04d214e824ec32cc7bbe5251", "unreviewed-main",
         "decision boundary"),
        ("opened-9b", "decision", "Not started at 0/6", "Open at 0/6",
         "decision boundary"),
        ("missing-authority", "authority", admission["authority"], "",
         "exact owner authority"),
        ("positive-rights", "exclusions", "No S1 definition", "S1 definition",
         "exclusions boundary"),
        ("admitted-l1", "exclusions", "L1 package is not admitted",
         "L1 package is admitted", "exclusions boundary"),
        ("accepted-package", "exclusions", "no product source or package",
         "the product source and package", "exclusions boundary"),
        ("ignored-use-restriction", "exclusions",
         "private research use stops that use",
         "private research use permits that use",
         "exclusions boundary"),
        ("reset-l1-limit", "exclusions", "No more L1 repairs are permitted",
         "More L1 repairs are permitted", "exclusions boundary"),
        ("reset-l1-count", "exclusions", "repair limit is 2/2",
         "repair limit is 0/2", "exclusions boundary"),
        ("reset-terminal-count", "exclusions", "repair limit is 1/1",
         "repair limit is 0/1", "exclusions boundary"),
    ):
        changed = copy.deepcopy(decision)
        changed["decisions"][5][field] = replace_once(
            admission[field], before, after,
        )
        expect_rejected(
            "phase9-exit4/" + name,
            lambda value=changed: progress._validate_phase9_decision_holding(
                value, phase6,
            ),
            "D-P9-004 " + diagnostic + " drifted",
        )
    panel = progress._section(
        evidence, "D-P9-004 Phase 9A Exit 4 acceptance panel — 2026-10-07",
    )
    for name, before, after, diagnostic in (
        ("panel-owner-replaced", "> As TrackTemplate project owner,",
         "> As implementation agent,", "exact panel authority"),
        ("panel-package-hash-changed",
         "df5ae7d941754ed7c18ea450d1d22559c61efbd5baaa638d2e84fa9d96b8e4c7",
         "unreviewed-package", "evidence identity"),
        ("panel-rights-escalated", "no positive rights claim",
         "a positive rights claim", "panel boundary"),
        ("panel-package-accepted", "acceptance.status = not-accepted",
         "acceptance.status = accepted", "panel boundary"),
        ("panel-physical-fit-accepted", "Accept no S1 definition",
         "Accept S1 definition", "panel boundary"),
    ):
        changed = replace_once(
            evidence, panel, replace_once(panel, before, after),
        )
        expect_rejected(
            "phase9-exit4/" + name,
            lambda value=changed: progress._validate_dp9_004_admission(value),
            "D-P9-004 " + diagnostic + " drifted",
        )


def validate_phase9_closeout_opening_mutations() -> None:
    """Reject widened closeout, implicit opening and lost historical proof."""
    archive = read("reference/history/phase-closeouts/PHASE9A_CLOSEOUT.md")
    current = read("reference/current/PHASE_EVIDENCE.md")
    document = json.loads(read("reference/current/gate-decisions.json"))
    for index, validator, decision_id in (
        (1, progress._validate_dp9_010_decision, "D-P9-010"),
        (2, progress._validate_dp9_011_decision, "D-P9-011"),
        (3, progress._validate_dp9_012_decision, "D-P9-012"),
        (4, progress._validate_dp9_013_decision, "D-P9-013"),
    ):
        record = document["decisions"][index]
        for field, value, diagnostic in (
            ("status", "Proposed", "identity, status or panel routing"),
            ("authority", "Agent acceptance", "exact owner authority"),
            ("panel_record", "reference/PROJECT_PLAN.md",
             "identity, status or panel routing"),
            ("decision", "Accept every production exit", "decision boundary"),
            ("exclusions", "Physical fit and output are cleared",
             "exclusions boundary"),
        ):
            changed = copy.deepcopy(record)
            changed[field] = value
            expect_rejected(
                "phase9-closeout/" + decision_id + "-" + field,
                lambda value=changed, check=validator: check(
                    value, set(record),
                ),
                decision_id + " " + diagnostic + " drifted",
            )
    for index in range(5):
        changed = copy.deepcopy(document)
        changed["decisions"].pop(index)
        expect_rejected(
            "phase9-current/decision-removed-" + str(index),
            lambda value=changed: progress._validate_current_decision_register(value),
            "current decision chain incomplete or widened",
        )
    changed = copy.deepcopy(document)
    changed["decisions"][0]["status"] = "Complete"
    expect_rejected(
        "phase9-current/deferred-duty-erased",
        lambda: progress._validate_current_decision_register(changed),
        "current decision chain incomplete or widened",
    )
    for text, heading, checker, decision_id in (
        (archive, progress.DP9_010_HEADING,
         progress._validate_phase9a_closeout, "D-P9-010"),
        (current, progress.DP9_011_HEADING,
         progress._validate_phase9b_holding, "D-P9-011"),
        (current, progress.DP9_012_HEADING,
         progress._validate_dp9_012_admission, "D-P9-012"),
        (current, progress.DP9_013_HEADING,
         progress._validate_dp9_013_policy, "D-P9-013"),
    ):
        panel = progress._section(text, heading)
        moved = replace_once(text, panel, "\nNo owner decision.\n")
        moved += "\n## Unrelated material\n" + panel
        expect_rejected(
            "phase9-closeout/" + decision_id + "-authority-relocated",
            lambda value=moved, check=checker: check(value),
            decision_id + " exact panel authority drifted or was relocated",
        )
    panel = progress._section(archive, progress.DP9_010_HEADING)
    for name, before, after, diagnostic in (
        ("reference-scope", "frozen\nreference-only scope",
         "production scope", "D-P9-010 closeout boundary drifted"),
        ("production-fit", "They do not validate independent prototype",
         "They validate independent prototype",
         "D-P9-010 closeout boundary drifted"),
        ("risk-waiver", "All risk states, severities, owners, deadlines,",
         "Only some risk states, severities, owners, deadlines,",
         "D-P9-010 closeout boundary drifted"),
        ("restore-pass", "monthly restore passed on\n2026-10-07",
         "monthly restore was postponed",
         "D-P9-010 closeout boundary drifted"),
        ("restore-deadline", "next monthly drill is due by\n2026-11-07",
         "next monthly drill is optional",
         "D-P9-010 closeout boundary drifted"),
        ("separate-storage", "Physical separate storage stays unverified",
         "Physical separate storage is proved",
         "D-P9-010 closeout boundary drifted"),
        ("legacy-waiver", "removal and legacy-retirement conditions stay",
         "removal and legacy-retirement conditions are waived",
         "D-P9-010 closeout boundary drifted"),
        ("no-performance", "rights, performance\nresult or release",
         "rights or release", "D-P9-010 closeout boundary drifted"),
        ("113-register", "113-entry register and 119 derived",
         "new register and 119 independent",
         "D-P9-010 closeout boundary drifted"),
        ("new-snapshot-restore", "This is not a restore of the October 9 set",
         "This restores the October 9 set",
         "D-P9-010 closeout boundary drifted"),
        ("merge", "Do not merge. This decision", "Merge. This decision",
         "D-P9-010 closeout boundary drifted"),
        ("exit-mapping", "[D-P9-004](#phase-9a-exit-4-admission-panel)",
         "[D-P9-009](#phase-9a-exit-4-admission-panel)",
         "D-P9-010 accepted-exit mapping drifted"),
    ):
        mutated = replace_once(archive, panel,
                               replace_once(panel, before, after))
        expect_rejected(
            "phase9-closeout/" + name,
            lambda value=mutated: progress._validate_phase9a_closeout(value),
            diagnostic,
        )
    opening = progress._section(current, progress.DP9_011_HEADING)
    for name, before, after in (
        ("acceptance", "Phase 9B opening at 0/6. All six exits stay Pending",
         "Phase 9B opening at 0/6. All six exits are accepted"),
        ("scope", "does not change the frozen Phase 9A",
         "changes the frozen Phase 9A"),
        ("implementation", "This cycle selects no product implementation",
         "This cycle selects product implementation"),
        ("rights", "package, output, rights, numerical tolerance",
         "package, output, numerical tolerance"),
        ("merge", "Do not merge", "Merge now"),
        ("deferred-duty", "D-P6-008 stays Deferred — unmet",
         "D-P6-008 is complete"),
    ):
        mutated = replace_once(current, opening,
                               replace_once(opening, before, after))
        expect_rejected(
            "phase9-opening/" + name,
            lambda value=mutated: progress._validate_phase9b_holding(value),
            "D-P9-011 opening boundary drifted",
        )
    for exit_id, _, _ in progress.EXPECTED_PHASE9B_EXITS:
        row = table_row_containing(current, "| " + exit_id + " |")
        mutated = replace_once(current, row, row + " widened")
        expect_rejected(
            "phase9-opening/criterion-widened-" + exit_id,
            lambda value=mutated: progress._validate_phase9b_holding(value),
            "Phase 9B current criteria or accepted-exit status drifted",
        )
    risks = progress.PHASE9A_RISKS_PATH.read_bytes()
    changed_risks = risks.replace(b'"state": "Open"',
                                  b'"state": "Closed"', 1)
    expect_rejected(
        "phase9-closeout/risk-snapshot-rewritten",
        lambda: progress._validate_phase9a_preservation(archive, changed_risks),
        "Phase 9A archived or live risk duties changed",
    )
    marker = "# Phase 9A Opening and Phase 9B Holding Record"
    changed_archive = replace_once(archive, marker, marker + "\nRewritten.")
    expect_rejected(
        "phase9-closeout/historical-evidence-rewritten",
        lambda: progress._validate_phase9a_preservation(changed_archive, risks),
        "Phase 9A retained pre-closeout evidence changed beyond link relocation",
    )
    plan = read("reference/PROJECT_PLAN.md")
    state = table_row_containing(plan, "| Current state |")
    changed = table_row_containing(plan, "| What changed |")
    false_state = "Phase 9B is closed at 6/6 with every production exit accepted."
    moved = replace_once(plan, state, "| Current state | " + false_state + " |")
    moved = replace_once(
        moved, changed, changed[:-1] + progress._cells(state)[1] + " |",
    )
    expect_rejected(
        "phase9-owner-view/true-status-relocated-false-status-in-current-row",
        lambda: progress._validate_owner_view(moved),
        "project-plan owner-view row authority drifted: Current state",
    )
    for field in ("Current state", "What changed", "What now works",
                  "Limitations/findings", "Owner decision", "Next action"):
        row = table_row_containing(plan, "| " + field + " |")
        mutated = replace_once(plan, row, row[:-1] + false_state + " |")
        expect_rejected(
            "phase9-owner-view/contradiction-appended-" + field,
            lambda value=mutated: progress._validate_owner_view(value),
            "project-plan owner-view row authority drifted: " + field,
        )
    row = table_row_containing(plan, "| 9B | Core RC chair")
    # Keep historical mutation identities and reject the earlier exit counts.
    for identity, count in (
        ("0/6", "0/6 evidenced"),
        ("2/6", "1/6 evidenced"),
        ("stale-2/6", "2/6 evidenced"),
        ("stale-3/6", "3/6 evidenced"),
        ("stale-4/6", "4/6 evidenced"),
        ("stale-5/6", "5/6 evidenced"),
    ):
        changed = replace_once(plan, row,
                               replace_once(row, "6/6 evidenced", count))
        expect_rejected(
            "phase9-current/wrong-exit-count-" + identity,
            lambda value=changed: progress._validate_plan_shape(value),
            "Phase 9B must be closed at six evidenced exits",
        )

    closeout = read("reference/history/phase-closeouts/PHASE9B_CLOSEOUT.md")
    register = json.loads(read("reference/current/gate-decisions.json"))
    decision = next(
        record for record in register["decisions"] if record["id"] == "D-P9-041"
    )
    changed_authority = replace_once(
        closeout, f'> {decision["authority"]}', "> Open Phase 10.",
    )
    expect_rejected(
        "phase9b-closeout/owner-authority-widened",
        lambda: progress._validate_phase9b_closeout(changed_authority, decision),
        "D-P9-041 exact owner authority or panel route drifted",
    )

    opening_record = next(
        record for record in register["decisions"] if record["id"] == "D-P10-001"
    )
    evidence = read("reference/current/PHASE_EVIDENCE.md")
    changed_authority = replace_once(
        evidence, f'> {opening_record["authority"]}', "> Open and accept beta.",
    )
    expect_rejected(
        "phase10-opening/owner-authority-widened",
        lambda: progress._validate_phase10_opening(
            changed_authority, opening_record,
        ),
        "D-P10-001 exact owner authority or panel route drifted",
    )
    gate = table_row_containing(evidence, "| 10-5 |")
    status = (
        "Evidenced — owner-accepted 2026-12-14 under "
        f"[D-P10-011](#{progress.DP10_011_ANCHOR})"
    )
    pending = replace_once(evidence, gate, replace_once(gate, status, "Pending"))
    expect_rejected(
        "phase10-exit5/accepted-exit-returned-to-pending",
        lambda: progress._validate_phase10_opening(pending, opening_record),
        "Phase 10 criteria or pending exit conditions drifted",
    )
    gate = table_row_containing(evidence, "| 10-3 |")
    pending = replace_once(
        evidence, gate, replace_once(gate, progress.PHASE10_EXIT3_STATUS, "Pending"),
    )
    expect_rejected(
        "phase10-exit3/accepted-exit-returned-to-pending",
        lambda: progress._validate_phase10_opening(pending, opening_record),
        "Phase 10 criteria or pending exit conditions drifted",
    )
    exit3_record = next(
        record for record in register["decisions"] if record["id"] == "D-P10-002"
    )
    changed_authority = replace_once(
        evidence, f'> {exit3_record["authority"]}', "> Accept every Phase 10 exit.",
    )
    expect_rejected(
        "phase10-exit3/owner-authority-widened",
        lambda: progress._validate_dp10_002_acceptance(changed_authority, exit3_record),
        "D-P10-002 exact owner authority or panel route drifted",
    )
    panel = progress.direct_section_content(evidence, progress.DP10_002_HEADING)
    widened = replace_once(evidence, panel, panel + "\nGeneral runtime qualification is accepted.")
    expect_rejected(
        "phase10-exit3/runtime-scope-widened",
        lambda: progress._validate_dp10_002_acceptance(widened, exit3_record),
        "D-P10-002 accepted evidence or bounded conditions drifted",
    )

    gate = table_row_containing(evidence, "| 10-2 |")
    wrong_route = replace_once(
        evidence, gate,
        replace_once(gate, progress.PHASE10_EXIT2_ANCHOR, progress.PHASE10_EXIT3_ANCHOR),
    )
    expect_rejected(
        "phase10-exit2/acceptance-route-redirected",
        lambda: progress._validate_phase10_opening(wrong_route, opening_record),
        "Exit 10-2 acceptance status route drifted",
    )
    exit2_record = next(
        record for record in register["decisions"] if record["id"] == "D-P10-003"
    )
    changed_authority = replace_once(
        evidence, f'> {exit2_record["authority"]}', "> Accept every Phase 10 exit.",
    )
    expect_rejected(
        "phase10-exit2/owner-authority-widened",
        lambda: progress._validate_dp10_003_acceptance(changed_authority, exit2_record),
        "D-P10-003 exact owner authority or panel route drifted",
    )
    panel = progress.direct_section_content(evidence, progress.DP10_003_HEADING)
    widened = replace_once(
        evidence, panel, panel + "\nGeneral runtime qualification is accepted.\n",
    )
    expect_rejected(
        "phase10-exit2/runtime-scope-widened",
        lambda: progress._validate_dp10_003_acceptance(widened, exit2_record),
        "D-P10-003 accepted evidence or bounded conditions drifted",
    )


def validate_set001_export_scope_mutations() -> None:
    """Reject wider D-P10-004 authority or a weakened export contract."""
    register = json.loads(read("reference/current/gate-decisions.json"))
    record = next(item for item in register["decisions"] if item["id"] == "D-P10-004")
    evidence = read("reference/current/PHASE_EVIDENCE.md")
    contract = read("reference/contracts/core-layout-export-set.md")
    progress._validate_dp10_004_export_scope(evidence, contract, record)
    widened = replace_once(evidence, f'> {record["authority"]}', "> Accept all export families.")
    expect_rejected(
        "phase10-set001/owner-authority-widened",
        lambda: progress._validate_dp10_004_export_scope(widened, contract, record),
        "D-P10-004 exact owner authority or panel route drifted",
    )
    section = progress.direct_section_content(contract, progress.DP10_004_CONTRACT_HEADING)
    weakened = replace_once(contract, section, section + "\nThe dependency manifest is optional.\n")
    expect_rejected(
        "phase10-set001/optional-dependency-manifest",
        lambda: progress._validate_dp10_004_export_scope(evidence, weakened, record),
        "D-P10-004 bounded export contract drifted",
    )


def validate_phase10_exit1_acceptance_mutations() -> None:
    """Keep Exit 10-1 attached to its exact authority and evidence limits."""
    register = json.loads(read("reference/current/gate-decisions.json"))
    record = next(item for item in register["decisions"] if item["id"] == "D-P10-005")
    evidence = read("reference/current/PHASE_EVIDENCE.md")
    changed_authority = replace_once(
        evidence, "> Cool, I approve closing Exit 10-1",
        "> Cool, I approve closing the whole Phase 10 release",
    )
    expect_rejected(
        "phase10-exit1/owner-authority-widened",
        lambda: progress._validate_dp10_005_acceptance(changed_authority, record),
        "D-P10-005 exact owner authority or panel route drifted",
    )
    panel = progress.direct_section_content(evidence, progress.DP10_005_HEADING)
    widened = replace_once(
        evidence, panel, panel + "\nThe new export routes passed full FreeCAD qualification.\n",
    )
    expect_rejected(
        "phase10-exit1/native-qualification-overclaimed",
        lambda: progress._validate_dp10_005_acceptance(widened, record),
        "D-P10-005 accepted evidence or bounded conditions drifted",
    )

    opening = next(item for item in register["decisions"] if item["id"] == "D-P10-001")
    gate = table_row_containing(evidence, "| 10-1 |")
    wrong_route = replace_once(
        evidence, gate,
        replace_once(gate, progress.PHASE10_EXIT1_ANCHOR, progress.PHASE10_EXIT2_ANCHOR),
    )
    expect_rejected(
        "phase10-exit1/acceptance-route-redirected",
        lambda: progress._validate_phase10_opening(wrong_route, opening),
        "Exit 10-1 acceptance status route drifted",
    )


def validate_phase10_exit4_acceptance_mutations() -> None:
    """Reject wider authority or reuse beyond the reviewed matrix."""
    register = json.loads(read("reference/current/gate-decisions.json"))
    record = next(item for item in register["decisions"] if item["id"] == "D-P10-006")
    evidence = read("reference/current/PHASE_EVIDENCE.md")
    changed_authority = replace_once(
        evidence, f'> {record["authority"]}', "> Accept the beta release.",
    )
    expect_rejected(
        "phase10-exit4/owner-authority-widened",
        lambda: progress._validate_dp10_006_acceptance(changed_authority, record),
        "D-P10-006 exact owner authority or panel route drifted",
    )
    panel = progress.direct_section_content(evidence, progress.DP10_006_HEADING)
    widened = replace_once(
        evidence, panel, panel + "\nGeneral runtime qualification is accepted.\n",
    )
    expect_rejected(
        "phase10-exit4/runtime-scope-widened",
        lambda: progress._validate_dp10_006_acceptance(widened, record),
        "D-P10-006 accepted evidence or bounded conditions drifted",
    )


def validate_phase11_opening_mutations() -> None:
    """Reject the old holding state, early acceptance and wider authority."""
    plan = read("reference/PROJECT_PLAN.md")
    row = table_row_containing(plan, "| 11 | Stabilisation")
    for name, old, new, diagnostic in (
        ("unopened", "| Open |", "| Not started |",
         "Only Phase 11 may be open under D-P11-001"),
        ("premature-credit", "1/7", "2/7",
         "Only Exit 11-5 is evidenced under D-P11-003"),
        ("lost-credit", "1/7", "0/7",
         "Only Exit 11-5 is evidenced under D-P11-003"),
    ):
        changed = replace_once(plan, row, replace_once(row, old, new))
        expect_rejected(
            "phase11-opening/" + name,
            lambda value=changed: progress._validate_plan_shape(value),
            diagnostic,
        )
    evidence = read("reference/current/PHASE_EVIDENCE.md")
    register = json.loads(read("reference/current/gate-decisions.json"))
    record = next(item for item in register["decisions"] if item["id"] == "D-P11-001")
    quote = blockquote_paragraph_containing(evidence, "I approve opening Phase 11")
    widened = replace_once(
        evidence, quote, replace_once(quote, "No FreeCAD run yet.", "Start FreeCAD now."),
    )
    expect_rejected(
        "phase11-opening/owner-authority-widened",
        lambda: progress._validate_phase11_opening(widened, record),
        "D-P11-001 exact owner authority or panel route drifted",
    )
    opening = paragraph_containing(evidence, "Richard starts Phase 11 at 0/7")
    changed = replace_once(
        evidence, opening, replace_once(opening, "All seven exits are Pending.", "All exits are accepted."),
    )
    expect_rejected(
        "phase11-opening/contradictory-panel",
        lambda: progress._validate_phase11_opening(changed, record),
        "D-P11-001 opening limits or panel evidence drifted",
    )
    for number, criterion in enumerate(progress.EXPECTED_PHASE11_CRITERIA, 1):
        row = table_row_containing(evidence, f"| 11-{number} |")
        for name, old, new in (
            ("widened", criterion, "Accept without evidence."),
            ("accepted", "Evidenced", "Pending") if number == 5
            else ("accepted", "Pending", "Evidenced"),
        ):
            changed = replace_once(evidence, row, replace_once(row, old, new))
            expect_rejected(
                f"phase11-opening/11-{number}-{name}",
                lambda value=changed: progress._validate_phase11_opening(value, record),
                "Phase 11 criteria or pending exit conditions drifted",
            )


def validate_rc1_installation_mutations() -> None:
    """Keep the 11-5 decision separate from broader qualification."""
    evidence = read("reference/current/PHASE_EVIDENCE.md")
    register = json.loads(read("reference/current/gate-decisions.json"))
    records = register["decisions"]
    record = next(item for item in records if item["id"] == "D-P11-003")
    expect_rejected(
        "rc1-installation/missing-decision",
        lambda: progress._validate_current_decision_register(
            {**register, "decisions": [r for r in records if r is not record]},
        ),
        "current decision chain incomplete or widened",
    )
    expect_rejected(
        "rc1-installation/release-authority",
        lambda: progress._validate_rc1_installation(
            evidence, {**record, "authority": "Publish RC1."},
        ),
        "D-P11-003 direct installation authority or panel drifted",
    )
    for name, prefix, diagnostic in (
        ("wrong-main", "dfb06c6aba91", "direct installation authority or panel"),
        ("wrong-start", "54d09d2013d2", "evidence receipt missing or changed"),
        ("wrong-s1", "b7bb741958a8", "evidence receipt missing or changed"),
    ):
        changed = replace_once(evidence, prefix, "0" * len(prefix))
        expect_rejected(
            "rc1-installation/" + name,
            lambda value=changed: progress._validate_rc1_installation(value, record),
            "D-P11-003 " + diagnostic,
        )


def validate_rc1_input_mutations() -> None:
    """Prevent substitution of the comparison checkout or premature RC credit."""
    evidence = read("reference/current/PHASE_EVIDENCE.md")
    proposal = progress.direct_section_content(evidence, "Proposed RC1 qualification input")
    pin = json.loads(read("tools/development_addon/beta_candidate.json"))
    for name, old, new, diagnostic in (
        ("wrong-fixture", pin["fixture_commit"], pin["protected_source_commit"],
         "Proposed RC1 input differs from the reviewed Addon recipe"),
        ("wrong-manifest", pin["manifest_sha256"], "0" * 64,
         "Proposed RC1 input differs from the reviewed Addon recipe"),
        ("premature-credit", "All seven exits are Pending.", "All exits are accepted.",
         "RC1 comparison must retain evidence and gaps"),
    ):
        changed = replace_once(evidence, proposal, replace_once(proposal, old, new))
        expect_rejected(
            "rc1-input/" + name,
            lambda value=changed: progress._validate_rc1_input(value),
            diagnostic,
        )


def validate_rc1_package_mutations() -> None:
    """Reject substitution of the beta or widening the internal decision."""
    plan = read("reference/PROJECT_PLAN.md")
    separator = "decisions below.\n\nThe [current decision register]"
    joined = replace_once(plan, separator, separator.replace("\n\n", " "))
    expect_rejected(
        "rc1-package/missing-register-break",
        lambda: progress._validate_plan_shape(joined),
        "PROJECT_PLAN.md lost the decision register separation",
    )
    expect_rejected(
        "rc1-package/extra-dashboard-line",
        lambda: progress._validate_plan_shape(plan + "Extra dashboard content.\n"),
        "PROJECT_PLAN.md exceeded its 190-line dashboard content budget",
    )
    evidence = read("reference/current/PHASE_EVIDENCE.md")
    register = json.loads(read("reference/current/gate-decisions.json"))
    records = register["decisions"]
    record = next(item for item in records if item["id"] == "D-P11-002")
    recipe = read("tools/development_addon/rc1_candidate.json").encode()
    beta = read("tools/development_addon/beta_candidate.json").encode()
    expect_rejected(
        "rc1-package/missing-decision",
        lambda: progress._validate_current_decision_register(
            {**register, "decisions": [item for item in records if item is not record]},
        ),
        "current decision chain incomplete or widened",
    )
    expect_rejected(
        "rc1-package/wider-authority",
        lambda: progress._validate_rc1_package(
            evidence, {**record, "authority": "Release RC1."}, recipe,
        ),
        "D-P11-002 internal package authority or panel drifted",
    )
    for key in ("protected_source_commit", "fixture_commit", "manifest_sha256"):
        value = json.loads(recipe)[key].encode()
        replacement = json.loads(beta)[key].encode()
        changed = recipe.replace(value, replacement)
        expect_rejected(
            "rc1-package/beta-" + key,
            lambda payload=changed: progress._validate_rc1_package(evidence, record, payload),
            "D-P11-002 package recipe drifted",
        )


def validate_phase10_closeout_mutations() -> None:
    """Keep formal closeout separate from opening Phase 11."""
    archive = read("reference/history/phase-closeouts/PHASE10_CLOSEOUT.md")
    register = json.loads(read("reference/current/gate-decisions.json"))
    record = next(item for item in register["decisions"] if item["id"] == "D-P10-012")
    widened = replace_once(
        archive, f'> {record["authority"]}', "> Close Phase 10 and open Phase 11.",
    )
    expect_rejected(
        "phase10-closeout/owner-authority-widened",
        lambda: progress._validate_phase10_closeout(widened, record),
        "D-P10-012 exact owner authority or panel route drifted",
    )

    gate = table_row_containing(archive, "| 10-5 |")
    wrong_route = replace_once(
        archive, gate,
        replace_once(gate, progress.DP10_011_ANCHOR, progress.PHASE10_EXIT4_ANCHOR),
    )
    expect_rejected(
        "phase10-closeout/exit-5-acceptance-route-redirected",
        lambda: progress._validate_phase10_closeout(wrong_route, record),
        "D-P10-012 Exit 10-5 acceptance route drifted",
    )

    plan = read("reference/PROJECT_PLAN.md")
    phase10 = table_row_containing(plan, "| 10 | Workbench integration")
    reopened = replace_once(
        plan, phase10, replace_once(phase10, "Complete — accepted 2026-12-14", "Open"),
    )
    expect_rejected(
        "phase10-closeout/phase-10-reopened-without-authority",
        lambda: progress._validate_plan_shape(reopened),
        "Only Phase 11 may be open under D-P11-001",
    )


def validate_core_dependency_policy_mutations():
    """Reject changes to the bounded dependency policy or its authority."""
    document = json.loads(read("reference/current/gate-decisions.json"))
    record = document["decisions"][8]
    progress._validate_dp9_016_decision(record, set(record))
    missing = copy.deepcopy(document)
    missing["decisions"].pop(8)
    expect_rejected(
        "core-dependency/decision-missing",
        lambda: progress._validate_current_decision_register(missing),
        "current decision chain incomplete or widened",
    )
    for field, value in (
        ("id", "D-P9-017"), ("status", "Proposed"),
        ("decided_on", "2026-10-12"), ("evidence", "reference/PROJECT_PLAN.md"),
        ("panel_record", "reference/PROJECT_PLAN.md"),
        ("panel_required_under_current_policy", False),
        ("authority", "Agent accepts all Phase 9B exits"),
        ("decision", "Publish without dependencies and clear every output"),
        ("exclusions", "Accept Exit 9B-4 and production output"),
    ):
        changed = dict(record, **{field: value})
        diagnostic = (field + " boundary" if field in
                      {"authority", "decision", "exclusions"}
                      else "identity, status or panel routing")
        expect_rejected(
            "core-dependency/changed-" + field,
            lambda value=changed: progress._validate_dp9_016_decision(value, set(record)),
            "D-P9-016 " + diagnostic + " drifted",
        )


def validate_phase9b_exit5_admission_mutations() -> None:
    """Reject wider acceptance, lost operating limits and new work."""
    current = read("reference/current/PHASE_EVIDENCE.md")
    document = json.loads(read("reference/current/gate-decisions.json"))
    record = document["decisions"][7]
    progress._validate_dp9_015_decision(record, set(record))
    progress._validate_dp9_015_admission(current)
    progress._validate_phase9b_holding(current)
    changed = copy.deepcopy(document)
    changed["decisions"].pop(7)
    expect_rejected(
        "phase9b-exit5/decision-missing",
        lambda: progress._validate_current_decision_register(changed),
        "current decision chain incomplete or widened",
    )
    for field, value, diagnostic in (
        ("id", "D-P9-016", "identity, status or panel routing"),
        ("decided_on", "2026-10-11", "identity, status or panel routing"),
        ("status", "Proposed", "identity, status or panel routing"),
        ("evidence", "reference/PROJECT_PLAN.md", "identity, status or panel routing"),
        ("panel_record", None, "identity, status or panel routing"),
        ("panel_required_under_current_policy", False,
         "identity, status or panel routing"),
        ("authority", "Agent acceptance", "exact owner authority"),
        ("decision", "Accept every production exit", "decision boundary"),
        ("exclusions", "Clear all output and waive all limits", "exclusions boundary"),
    ):
        changed = copy.deepcopy(record)
        changed[field] = value
        expect_rejected(
            "phase9b-exit5/record-" + field,
            lambda value=changed: progress._validate_dp9_015_decision(
                value, set(record),
            ),
            "D-P9-015 " + diagnostic + " drifted",
        )

    panel = progress._section(current, progress.DP9_015_HEADING)
    for name, before, after in (
        ("wrong-exit", "Richard accepts only Exit 9B-5",
         "Richard accepts only Exit 9B-6"),
        ("source", "4bc8508b6f4ce4ec0056a684181e91a650da289e", "unreviewed-source"),
        ("host", "only to the existing Linux ext4 host", "to every host"),
        ("restart", "There is no assurance that files stay available",
         "There is an assurance that files stay available"),
        ("comparison-api", "They receive no new acceptance",
         "They receive complete acceptance"),
        ("entry-exit", "Their pair recovery does not become authority",
         "Their pair recovery becomes authority"),
        ("core-proof", "It gives no new Core check of `main` at this admission",
         "It gives a new Core check of `main` at this admission"),
        ("gui-history", "It does not accept raw selection event history",
         "It accepts raw selection event history"),
        ("byte-equivalence", "no universal byte-equivalence claim",
         "a universal byte-equivalence claim"),
        ("risk-duties", "No risk closes", "Every risk closes"),
        ("output-clearance", "Output stays private-development",
         "Output becomes project-cleared"),
        ("other-exit", "accepts no other exit", "accepts every other exit"),
        ("merge", "\nDo not merge. Do not start new implementation.",
         "\nMerge. Start new implementation."),
    ):
        changed_panel = replace_once(panel, before, after)
        changed = replace_once(current, panel, changed_panel)
        expect_rejected(
            "phase9b-exit5/panel-" + name,
            lambda value=changed: progress._validate_dp9_015_admission(value),
            "D-P9-015 accepted evidence or bounded conditions drifted",
        )
    changed = replace_once(current, panel, "\nNo owner decision.\n")
    changed += "\n## Unrelated material\n" + panel
    expect_rejected(
        "phase9b-exit5/authority-relocated",
        lambda: progress._validate_dp9_015_admission(changed),
        "D-P9-015 exact panel authority or criterion drifted or was relocated",
    )
    exits = progress._section(current, "Phase 9B exit conditions")
    for name, before, after in (
        ("wrong-second-exit", "All six exits are Evidenced and owner-accepted within their recorded limits",
         "Exits 9B-1, 9B-2, 9B-3, 9B-4 and 9B-6"),
        ("wrong-date", "accepts Exit 9B-5 on 2026-10-13",
         "accepts Exit 9B-5 on 2026-10-11"),
        ("wrong-decision", "[D-P9-015]", "[D-P9-014]"),
    ):
        changed = replace_once(current, exits, replace_once(exits, before, after))
        expect_rejected(
            "phase9b-exit5/status-" + name,
            lambda value=changed: progress._validate_phase9b_holding(value),
            "Phase 9B current criteria or accepted-exit status drifted",
        )


def validate_phase9b_exit4_admission_mutations() -> None:
    """Reject wider acceptance, weaker evidence and forced retirement."""
    current = read("reference/current/PHASE_EVIDENCE.md")
    document = json.loads(read("reference/current/gate-decisions.json"))
    record = document["decisions"][9]
    progress._validate_dp9_017_decision(record, set(record))
    progress._validate_dp9_017_admission(current)
    changed = copy.deepcopy(document)
    changed["decisions"].pop(9)
    expect_rejected(
        "phase9b-exit4/decision-missing",
        lambda: progress._validate_current_decision_register(changed),
        "current decision chain incomplete or widened",
    )
    for field, value, diagnostic in (
        ("id", "D-P9-016", "identity, status or panel routing"),
        ("decided_on", "2026-10-11", "identity, status or panel routing"),
        ("status", "Proposed", "identity, status or panel routing"),
        ("evidence", "reference/PROJECT_PLAN.md",
         "identity, status or panel routing"),
        ("panel_record", None, "identity, status or panel routing"),
        ("panel_required_under_current_policy", False,
         "identity, status or panel routing"),
        ("authority", "Agent acceptance", "exact owner authority"),
        ("decision", "Accept every production exit", "decision boundary"),
        ("exclusions", "Clear all output and retire without preservation",
         "exclusions boundary"),
    ):
        changed = dict(record, **{field: value})
        expect_rejected(
            "phase9b-exit4/record-" + field,
            lambda value=changed: progress._validate_dp9_017_decision(
                value, set(record),
            ),
            "D-P9-017 " + diagnostic + " drifted",
        )
    panel = progress._section(current, progress.DP9_017_HEADING)
    for name, before, after in (
        ("wrong-exit", "Richard accepts only Exit 9B-4",
         "Richard accepts only Exit 9B-6"),
        ("source", "0b93551920a5da013266c06ec75dd6f664dd96f2",
         "unreviewed-source"),
        ("reviewed-tree", "6dd0636f89e82724f9638b9f5d4c6958512d2aa1",
         "unreviewed-tree"),
        ("scope", "It does not extend the supported scope",
         "It extends the supported scope"),
        ("native-proof", "native proof gave a PASS result for 14 cases",
         "native proof gave a PASS result for 15 cases"),
        ("gui-proof", "real-GUI proof gave a PASS result for eight scenarios",
         "real-GUI proof gave a PASS result for nine scenarios"),
        ("dependencies", "ten dependency records", "nine dependency records"),
        ("lineage", "seven inherited lineage groups",
         "six inherited lineage groups"),
        ("refusal", "They reject missing lineage", "They accept missing lineage"),
        ("clearance", "inputs cannot produce `project-cleared` output",
         "inputs can produce `project-cleared` output"),
        ("package-scope", "do not show that Core Generate uses a chair package",
         "show that Core Generate uses a chair package"),
        ("selected-export", "Selected export receives no new manifest requirement or acceptance",
         "Selected export receives a new manifest requirement and acceptance"),
        ("host-source", "all 82 native and 103 GUI source hashes",
         "all 83 native and 104 GUI source hashes"),
        ("failed-evidence", "Keep `CM-SR-01`", "Discard `CM-SR-01`"),
        ("risk-duties", "No risk closes", "Every risk closes"),
        ("retirement", "| Keep the completed worktree until independent preservation is proved. Do not force retirement. |",
         "| Retire the completed worktree without independent preservation. Use force. |"),
        ("output-status", "Output stays private-development",
         "Output becomes project-cleared"),
        ("rights", "This decision supplies no compatible rights disposition",
         "This decision supplies a compatible rights disposition"),
        ("executing-code", "do not show the identity of Python code in memory",
         "show the identity of Python code in memory"),
        ("canonical-signature", "does not show independent shape regeneration",
         "shows independent shape regeneration"),
        ("host", "The qualified Linux ext4 conditions and supported failure model stay",
         "All hosts and all failure models are accepted"),
        ("restart", "There is no assurance that files stay available",
         "There is an assurance that files stay available"),
        ("register", "the 113-entry register", "a new register"),
        ("performance", "D-P6-008 stays Deferred — unmet",
         "D-P6-008 is complete"),
        ("other-exit", "It accepts no other exit", "It accepts every other exit"),
        ("phase-closeout", "and closes no phase", "and closes Phase 9B"),
        ("implementation", "Start no new implementation",
         "Start new implementation"),
        ("integration", "Then stop for integration authority",
         "Then merge without integration authority"),
    ):
        changed = replace_once(current, panel, replace_once(panel, before, after))
        expect_rejected(
            "phase9b-exit4/panel-" + name,
            lambda value=changed: progress._validate_dp9_017_admission(value),
            "D-P9-017 accepted evidence or bounded conditions drifted",
        )
    changed = replace_once(current, panel, "\nNo owner decision.\n")
    changed += "\n## Unrelated material\n" + panel
    expect_rejected(
        "phase9b-exit4/authority-relocated",
        lambda: progress._validate_dp9_017_admission(changed),
        "D-P9-017 exact panel authority or criterion drifted or was relocated",
    )
    changed = replace_once(current, panel, replace_once(
        panel, "They cannot claim `project-cleared`",
        "They can claim `project-cleared`",
    ))
    expect_rejected(
        "phase9b-exit4/criterion-widened",
        lambda: progress._validate_dp9_017_admission(changed),
        "D-P9-017 exact panel authority or criterion drifted or was relocated",
    )
    changed = replace_once(current, panel, replace_once(
        panel, "/pull/171", "/pull/170",
    ))
    expect_rejected(
        "phase9b-exit4/evidence-link-changed",
        lambda: progress._validate_dp9_017_admission(changed),
        "D-P9-017 accepted evidence or risk route drifted",
    )
    exits = progress._section(current, "Phase 9B exit conditions")
    changed = replace_once(current, exits, replace_once(
        exits, "accepts Exit 9B-4", "accepts Exit 9B-6",
    ))
    expect_rejected(
        "phase9b-exit4/status-wrong-exit",
        lambda: progress._validate_phase9b_holding(changed),
        "Phase 9B current criteria or accepted-exit status drifted",
    )


def validate_phase9b_exit2_admission_mutations() -> None:
    """Reject wider exit credit, proof claims and implementation authority."""
    current = read("reference/current/PHASE_EVIDENCE.md")
    document = json.loads(read("reference/current/gate-decisions.json"))
    record = document["decisions"][3]
    for field, value in (
        ("id", "D-P9-013"),
        ("decided_on", "2026-10-09"),
        ("evidence", "reference/PROJECT_PLAN.md"),
        ("panel_required_under_current_policy", False),
    ):
        changed = copy.deepcopy(record)
        changed[field] = value
        expect_rejected(
            "phase9b-exit2/record-" + field,
            lambda value=changed: progress._validate_dp9_012_decision(
                value, set(record),
            ),
            "D-P9-012 identity, status or panel routing drifted",
        )
    panel = progress._section(current, progress.DP9_012_HEADING)
    for name, before, after in (
        ("wrong-exit", "Richard accepts only Exit 9B-2",
         "Richard accepts only Exit 9B-1"),
        ("owner-replaced", "Richard is the project owner",
         "The implementation agent is the project owner"),
        ("source-replaced", "ee63f47c64b15d159bfd3f8c9a6ea13ddd62b510",
         "unreviewed-source"),
        ("scope-widened", "They do not supply evidence for all configurations",
         "They supply evidence for all configurations"),
        ("full-validation", "does not validate final chair solids",
         "validates final chair solids"),
        ("all-exports", "not chair solids or every production format",
         "including chair solids and every production format"),
        ("ready-promoted", "`production_ready=False`",
         "`production_ready=True`"),
        ("normalisations-lost", "Keep the permitted normalisations",
         "Discard the permitted normalisations"),
        ("byte-identity", "accepts no new numerical\ntolerance or "
         "byte-equivalence claim", "accepts a new byte-equivalence claim"),
        ("fit-accepted", "accepts no physical fit", "accepts physical fit"),
        ("rights-cleared", "Output stays private-development",
         "Output becomes project-cleared"),
        ("risk-waived", "All 24 risk states", "Only 23 risk states"),
        ("performance-waived", "D-P6-008 stays Deferred — unmet",
         "D-P6-008 is complete"),
        ("terminology-closed", "TERM-R04 stays open", "TERM-R04 is closed"),
        ("partial-export-erased", "output stays unresolved",
         "output is resolved"),
        ("restore-invented", "Physical separate storage stays unverified",
         "Physical separate storage is proved"),
        ("register-replaced", "the 113-entry register", "a new register"),
        ("phase-closed", "This decision closes no phase",
         "This decision closes Phase 9B"),
        ("other-exit-accepted", "accepts no other exit",
         "accepts all other exits"),
        ("merge-authorised", "Do not merge or start further\ndevelopment",
         "Merge and begin further development"),
        ("development-authorised", "Do not merge or start further\ndevelopment",
         "Do not merge; begin further development"),
    ):
        changed = replace_once(current, panel,
                               replace_once(panel, before, after))
        expect_rejected(
            "phase9b-exit2/" + name,
            lambda value=changed: progress._validate_dp9_012_admission(value),
            "D-P9-012 accepted evidence or bounded conditions drifted",
        )
    changed = replace_once(
        current, panel, panel + "\nAll production exits are accepted.\n",
    )
    expect_rejected(
        "phase9b-exit2/contradiction-appended",
        lambda: progress._validate_dp9_012_admission(changed),
        "D-P9-012 accepted evidence or bounded conditions drifted",
    )
    exits = progress._section(current, "Phase 9B exit conditions")
    for name, before, after in (
        ("wrong-exit", "All six exits are Evidenced and owner-accepted within their recorded limits",
         "Exits 9B-1, 9B-3, 9B-4, 9B-5 and 9B-6"),
        ("wrong-date", "2026-10-11", "2026-10-09"),
        ("unbounded-closeout", "owner-accepted within their recorded limits",
         "owner-accepted for all production"),
    ):
        changed = replace_once(current, exits,
                               replace_once(exits, before, after))
        expect_rejected(
            "phase9b-exit2/status-" + name,
            lambda value=changed: progress._validate_phase9b_holding(value),
            "Phase 9B current criteria or accepted-exit status drifted",
        )
    view = progress._section(current, "Current owner view")
    changed = replace_once(current, view, replace_once(
        view, "owner-accepted within their recorded limits",
        "owner-accepted for all production",
    ))
    expect_rejected(
        "phase9b-exit2/evidence-owner-view-widened",
        lambda: progress._validate_dp9_012_admission(changed),
        "Phase 9B evidence owner view differs from the accepted plan view",
    )
    changed = replace_once(panel, "/pull/160", "/pull/161")
    changed = replace_once(current, panel, changed)
    expect_rejected(
        "phase9b-exit2/evidence-link-changed",
        lambda: progress._validate_dp9_012_admission(changed),
        "D-P9-012 accepted evidence or risk route drifted",
    )


def validate_phase9b_export_policy_mutations() -> None:
    """Reject changes beyond the approved complete-set export policy."""
    current = read("reference/current/PHASE_EVIDENCE.md")
    document = json.loads(read("reference/current/gate-decisions.json"))
    record = document["decisions"][4]
    for field, value in (
        ("id", "D-P9-012"),
        ("decided_on", "2026-10-09"),
        ("evidence", "reference/PROJECT_PLAN.md"),
        ("panel_required_under_current_policy", False),
    ):
        changed = copy.deepcopy(record)
        changed[field] = value
        expect_rejected(
            "phase9b-export-policy/record-" + field,
            lambda value=changed: progress._validate_dp9_013_decision(
                value, set(record),
            ),
            "D-P9-013 identity, status or panel routing drifted",
        )
    panel = progress._section(current, progress.DP9_013_HEADING)
    for name, before, after in (
        ("source", "6586eda3addaf955be06b69753c906252b72adbe",
         "unreviewed-source"),
        ("new-directory", "different new\nchild directory",
         "previous existing child directory"),
        ("whole-set", "before one directory operation\nmakes the full set",
         "while separate file operations make part of the set"),
        ("replace-existing", "The operation must not replace an existing final path",
         "An existing final path can be replaced"),
        ("unsupported-host", "stops with a diagnostic if the host cannot",
         "continues without a diagnostic if the host cannot"),
        ("csv-mandatory", "CSV stays optional. A requested CSV",
         "CSV becomes mandatory. A requested CSV"),
        ("csv-outside-set", "is part of that same output set",
         "is written after the output set"),
        ("paths", "output\npaths and CSV paths identify the new final directory",
         "output paths keep the selected parent directory"),
        ("overwrite-ui", "permits replacement of previous outputs no longer applies",
         "replace previous outputs still applies"),
        ("prior-output", "All previous output files and "
         "directories stay unchanged", "Previous output can be replaced"),
        ("false-old-proof", "They do not establish that all files become available together",
         "They establish complete-set visibility"),
        ("cleanup-published", "Once the full set is available, cleanup "
         "must preserve it", "Cleanup removes a completed set after an error"),
        ("durability", "It gives no assurance that the files stay available "
         "after a system interruption", "It assures survival after a system interruption"),
        ("restart", "It adds no recovery after FreeCAD stops and starts again",
         "It adds recovery after FreeCAD stops and starts again"),
        ("hostile-namespace", "These checks do not prevent that change",
         "These checks prevent that change"),
        ("risk-duty", "All 24 risk states", "Only 23 risk states"),
        ("entry-exit", "D-P6-003 and D-P6-004 keep their Entry/Exit conditions",
         "D-P6-003 and D-P6-004 use the new Core policy"),
        ("legacy", "previous staging API and selected-export route keep "
         "their limits", "previous staging API and selected-export route "
         "adopt the new policy"),
        ("phase-exit", "It accepts no phase exit", "It accepts Exit 9B-5"),
        ("deferred-duty", "D-P6-008 stays Deferred — unmet",
         "D-P6-008 is complete"),
        ("register", "the 113-entry register", "a replacement register"),
        ("rights", "Output stays private-development",
         "Output becomes project-cleared"),
        ("merge", "Do not merge or start another outcome",
         "Merge and begin another outcome"),
    ):
        changed = replace_once(current, panel,
                               replace_once(panel, before, after))
        expect_rejected(
            "phase9b-export-policy/" + name,
            lambda value=changed: progress._validate_dp9_013_policy(value),
            "D-P9-013 policy or bounded conditions drifted",
        )
    changed = replace_once(
        current, panel, panel + "\nAll Phase 9B exits are accepted.\n",
    )
    expect_rejected(
        "phase9b-export-policy/contradiction-appended",
        lambda: progress._validate_dp9_013_policy(changed),
        "D-P9-013 policy or bounded conditions drifted",
    )
    changed = replace_once(panel, "../contracts/core-layout-export-set.md",
                           "../contracts/core-layout-export-staging.md")
    changed = replace_once(current, panel, changed)
    expect_rejected(
        "phase9b-export-policy/contract-route",
        lambda: progress._validate_dp9_013_policy(changed),
        "D-P9-013 policy or risk route drifted",
    )
    architecture = read("reference/ARCHITECTURE.md")
    section = progress.direct_section_content(
        architecture, "D-P9-013 Core Generate full output set", level=4,
    )
    for name, before, after in (
        ("partial-set", "One operation must make that full set available",
         "Separate operations can make parts of the set visible"),
        ("overwrite", "without a change to an existing path",
         "with replacement of an existing path"),
        ("csv", "CSV stays optional", "CSV is mandatory"),
        ("fallback", "It must not write final files one at a time",
         "It may write final files one at a time"),
        ("false-zero", "must not erase the completed set or report zero",
         "must erase the completed set and report zero"),
        ("cleanup", "only over temporary data that the operation did not make available "
         "at the final path",
         "over all published and temporary data"),
        ("durability", "It gives no assurance that the files stay available",
         "It assures that the files survive"),
        ("restart", "It adds no recovery after FreeCAD stops and starts again",
         "It adds recovery after FreeCAD stops and starts again"),
        ("entry-exit", "keep their Entry/Exit scope and recovery authority",
         "replace their Entry/Exit scope and recovery authority"),
    ):
        changed = replace_once(architecture, section,
                               replace_once(section, before, after))
        expect_rejected(
            "phase9b-export-architecture/" + name,
            lambda value=changed: progress._validate_dp9_013_architecture(value),
            "D-P9-013 architecture policy boundary drifted",
        )
    changed = replace_once(section, "contracts/core-layout-export-set.md",
                           "contracts/core-layout-export-staging.md")
    changed = replace_once(architecture, section, changed)
    expect_rejected(
        "phase9b-export-architecture/contract-route",
        lambda: progress._validate_dp9_013_architecture(changed),
        "D-P9-013 architecture authority route drifted",
    )


def validate_phase9_exit3_admission_mutations() -> None:
    """Reject pilot widening, implicit closeout and altered comparisons."""
    document = json.loads(read(
        "reference/history/phase-closeouts/PHASE9A_GATE_DECISIONS.json"
    ))
    admission = document["decisions"][10]
    phase6 = {
        record["id"]: record
        for record in json.loads(read(
            "reference/history/phase-closeouts/PHASE6_GATE_DECISIONS.json"
        ))["decisions"]
    }
    missing = copy.deepcopy(document)
    missing["decisions"].pop(10)
    expect_rejected(
        "phase9-exit3/decision-removed",
        lambda: progress._validate_phase9_decision_holding(missing, phase6),
        "Phase 9A and host decision chain incomplete or widened",
    )
    for field, value, diagnostic in (
        ("authority", "Agent approval.", "exact owner authority"),
        ("status", "Pending", "identity, status or panel routing"),
        ("panel_record", progress.DP9_008_PANEL,
         "identity, status or panel routing"),
    ):
        changed = copy.deepcopy(admission)
        changed[field] = value
        expect_rejected(
            "phase9-exit3/record-" + field,
            lambda value=changed: progress._validate_dp9_009_decision(
                value, set(admission),
            ),
            "D-P9-009 " + diagnostic + " drifted",
        )
    for name, field, before, after in (
        ("wider-pilot", "decision", "frozen reference-only assisted S1 pilot",
         "every S1 pilot"),
        ("different-generator", "decision", "same ChairDefinition",
         "replacement ChairDefinition"),
        ("new-criteria", "decision", "unchanged thirteen D-P9-007 criteria",
         "new numerical criteria"),
        ("phase-closed", "decision", "Phase 9A is not closed",
         "Phase 9A is closed"),
        ("phase9b-opened", "decision", "Not started at 0/6", "Open at 0/6"),
        ("findings-resolved", "exclusions", "unresolved physical",
         "resolved physical"),
        ("lineage-promoted", "exclusions", "stay derived and reference-only",
         "become independent prototype evidence"),
        ("metadata-promoted", "exclusions", "acceptance: not-accepted",
         "acceptance: accepted"),
        ("history-rewritten", "exclusions", "keep their historical meaning",
         "are rewritten"),
        ("physical-fit", "exclusions", "physical fit, preload, retention, ",
         ""),
        ("scan-accepted", "exclusions", "stays outside the RC",
         "enters the RC"),
        ("merge-close-authorised", "exclusions", "Do not merge or close",
         "Merge and close"),
    ):
        changed = copy.deepcopy(admission)
        changed[field] = replace_once(changed[field], before, after)
        expect_rejected(
            "phase9-exit3/record-" + name,
            lambda value=changed: progress._validate_dp9_009_decision(
                value, set(admission),
            ),
            "D-P9-009 " + field + " boundary drifted",
        )
    evidence = progress._phase9a_historical_record(read(
        "reference/history/phase-closeouts/PHASE9A_CLOSEOUT.md"
    ))
    panel = progress._section(evidence, progress.DP9_009_HEADING)
    for index, identity in enumerate(progress.DP9_009_IDENTITIES):
        if index < 4:
            changed = copy.deepcopy(admission)
            changed["decision"] = replace_once(
                changed["decision"], identity, "unreviewed-identity",
            )
            expect_rejected(
                "phase9-exit3/record-identity-" + str(index),
                lambda value=changed: progress._validate_dp9_009_decision(
                    value, set(admission),
                ),
                "D-P9-009 decision identity drifted",
            )
        changed = replace_once(evidence, panel,
                               replace_once(panel, identity, "unreviewed"))
        expect_rejected(
            "phase9-exit3/panel-identity-" + str(index),
            lambda value=changed: progress._validate_dp9_009_admission(value),
            "D-P9-009 evidence identity drifted",
        )
    for name, before, after in (
        ("phase-closed", "Phase 9A is not closed", "Phase 9A is closed"),
        ("broader-pilot", "only to this exact frozen assisted S1 pilot",
         "to all S1 pilots"),
        ("metadata-promoted", "acceptance: not-accepted",
         "acceptance: accepted"),
        ("claims-expanded", "claims no measured", "claims measured"),
    ):
        changed = replace_once(evidence, panel,
                               replace_once(panel, before, after))
        expect_rejected(
            "phase9-exit3/panel-" + name,
            lambda value=changed: progress._validate_dp9_009_admission(value),
            "D-P9-009 panel boundary drifted",
        )
    relocated = replace_once(evidence, panel, "\nNo acceptance.\n")
    relocated += "\n## Unrelated material\n" + panel
    expect_rejected(
        "phase9-exit3/panel-relocated",
        lambda: progress._validate_dp9_009_admission(relocated),
        "D-P9-009 exact panel authority drifted or was relocated",
    )
    plan = read("reference/PROJECT_PLAN.md")
    row = table_row_containing(evidence, "| 9A-3 |")
    stale = replace_once(evidence, row,
                         replace_once(row, progress.PHASE9A_EXIT3_STATUS,
                                      "Pending"))
    expect_rejected(
        "phase9-exit3/accepted-exit-reverted",
        lambda: progress._validate_phase9_exit_allocation(plan, stale),
        "Phase 9A evidence criteria or accepted-exit status drifted",
    )
    row = table_row_containing(plan, "| 9A | S1 and procedural chair")
    closed = replace_once(plan, row, replace_once(
        row, "Complete — accepted 2026-10-09", "Open",
    ))
    expect_rejected(
        "phase9-exit3/accepted-closeout-reopened",
        lambda: progress._validate_plan_shape(closed),
        "Only Phase 11 may be open under D-P11-001",
    )
    validation = read("reference/VALIDATION.md")
    paragraph = paragraph_containing(
        validation, "accepts only the [frozen assisted S1 pilot]",
    )
    for name, before, after in (
        ("wider-pilot", "only to that exact frozen assisted S1 pilot",
         "to all S1 pilots"),
        ("new-numerics", "unchanged 13 D-P9-007", "new 13 pilot"),
        ("physical-calibration", "is not physical",
         "is physical"),
        ("duties-waived", "changes no numerical limit",
         "changes numerical limits"),
    ):
        changed = replace_once(validation, paragraph,
                               replace_once(paragraph, before, after))
        expect_rejected(
            "phase9-exit3/validation-" + name,
            lambda value=changed: progress._validate_dp9_009_validation(value),
            "D-P9-009 validation applicability drifted or was relocated",
        )
    changed = replace_once(validation, paragraph,
                           replace_once(paragraph,
                                        "#bounded-exit-9a-3-acceptance-"
                                        "under-d-p9-009",
                                        "#unreviewed-pilot"))
    expect_rejected(
        "phase9-exit3/validation-owner-link",
        lambda: progress._validate_dp9_009_validation(changed),
        "D-P9-009 validation owner links drifted",
    )
    relocated = replace_once(validation, paragraph, "No pilot acceptance.")
    relocated += "\n## Unrelated material\n" + paragraph
    expect_rejected(
        "phase9-exit3/validation-relocated",
        lambda: progress._validate_dp9_009_validation(relocated),
        "D-P9-009 validation applicability drifted or was relocated",
    )


def validate_phase9_exit2_admission_mutations() -> None:
    """Reject broadened admission, stale status and altered scope evidence."""
    document = json.loads(read(
        "reference/history/phase-closeouts/PHASE9A_GATE_DECISIONS.json"
    ))
    admission = document["decisions"][9]
    phase6 = {
        record["id"]: record
        for record in json.loads(read(
            "reference/history/phase-closeouts/PHASE6_GATE_DECISIONS.json"
        ))["decisions"]
    }
    missing = copy.deepcopy(document)
    missing["decisions"].pop(9)
    expect_rejected(
        "phase9-exit2/decision-removed",
        lambda: progress._validate_phase9_decision_holding(missing, phase6),
        "Phase 9A and host decision chain incomplete or widened",
    )
    for field, value, diagnostic in (
        ("authority", "Agent approval.", "exact owner authority"),
        ("decided_on", "2026-10-08", "identity, status or panel routing"),
        ("panel_record", progress.DP9_007_PANEL,
         "identity, status or panel routing"),
    ):
        changed = copy.deepcopy(admission)
        changed[field] = value
        expect_rejected(
            "phase9-exit2/record-" + field,
            lambda value=changed: progress._validate_dp9_008_decision(
                value, set(admission),
            ),
            "D-P9-008 " + diagnostic + " drifted",
        )
    for name, field, before, after in (
        ("wider-scope", "decision", "exact frozen five-component S1",
         "any chair"),
        ("pilot-accepted", "decision", "Exit 9A-3 stays Pending",
         "Exit 9A-3 is accepted"),
        ("phase9b-opened", "decision", "Not started at 0/6", "Open at 0/6"),
        ("criteria-changed", "exclusions", "Preserve the D-P9-007 criteria",
         "Change the D-P9-007 criteria"),
        ("physical-fit", "exclusions", "physical fit, preload, retention, ",
         ""),
        ("metadata-promoted", "exclusions", "acceptance: not-accepted",
         "acceptance: accepted"),
        ("history-rewritten", "exclusions", "keep their historical meaning",
         "are rewritten"),
        ("overlap-promoted", "exclusions", "stays a native observation",
         "is independently derived"),
        ("production-waived", "exclusions", "production duties stay",
         "production duties end"),
        ("merge-authorised", "exclusions", "Do not merge", "Merge"),
    ):
        changed = copy.deepcopy(admission)
        changed[field] = replace_once(changed[field], before, after)
        expect_rejected(
            "phase9-exit2/record-" + name,
            lambda value=changed: progress._validate_dp9_008_decision(
                value, set(admission),
            ),
            "D-P9-008 " + field + " boundary drifted",
        )
    evidence = progress._phase9a_historical_record(read(
        "reference/history/phase-closeouts/PHASE9A_CLOSEOUT.md"
    ))
    panel = progress._section(evidence, progress.DP9_008_HEADING)
    for index, identity in enumerate(progress.DP9_008_IDENTITIES):
        if index < 4:
            changed = copy.deepcopy(admission)
            changed["decision"] = replace_once(
                changed["decision"], identity, "unreviewed-identity",
            )
            expect_rejected(
                "phase9-exit2/record-identity-" + str(index),
                lambda value=changed: progress._validate_dp9_008_decision(
                    value, set(admission),
                ),
                "D-P9-008 decision identity drifted",
            )
        changed = replace_once(evidence, panel,
                               replace_once(panel, identity, "unreviewed"))
        expect_rejected(
            "phase9-exit2/panel-identity-" + str(index),
            lambda value=changed: progress._validate_dp9_008_admission(value),
            "D-P9-008 evidence identity drifted",
        )
    for name, before, after in (
        ("scope-widened", "exact frozen\nfive-component S1", "any chair"),
        ("pilot-accepted", "Exit 9A-3 stays Pending", "Exit 9A-3 is accepted"),
        ("physical-fit", "physical fit, preload,", "physical freedom,"),
        ("metadata-promoted", "acceptance: not-accepted", "acceptance: accepted"),
        ("claims-expanded", "claims no measured", "claims measured"),
    ):
        changed = replace_once(evidence, panel,
                               replace_once(panel, before, after))
        expect_rejected(
            "phase9-exit2/panel-" + name,
            lambda value=changed: progress._validate_dp9_008_admission(value),
            "D-P9-008 panel boundary drifted",
        )
    relocated = replace_once(evidence, panel, "\nNo acceptance.\n")
    relocated += "\n## Unrelated material\n" + panel
    expect_rejected(
        "phase9-exit2/panel-relocated",
        lambda: progress._validate_dp9_008_admission(relocated),
        "D-P9-008 exact panel authority drifted or was relocated",
    )
    plan = read("reference/PROJECT_PLAN.md")
    row = table_row_containing(evidence, "| 9A-2 |")
    stale = replace_once(evidence, row,
                         replace_once(row, progress.PHASE9A_EXIT2_STATUS,
                                      "Pending"))
    expect_rejected(
        "phase9-exit2/accepted-exit-reverted",
        lambda: progress._validate_phase9_exit_allocation(plan, stale),
        "Phase 9A evidence criteria or accepted-exit status drifted",
    )


def validate_phase9_reference_criteria_mutations() -> None:
    """Keep criteria authority distinct from exit or production acceptance."""
    document = json.loads(read(
        "reference/history/phase-closeouts/PHASE9A_GATE_DECISIONS.json"
    ))
    phase6 = {
        record["id"]: record
        for record in json.loads(read(
            "reference/history/phase-closeouts/PHASE6_GATE_DECISIONS.json"
        ))["decisions"]
    }
    missing = copy.deepcopy(document)
    missing["decisions"].pop(8)
    expect_rejected(
        "reference-criteria/decision-removed",
        lambda: progress._validate_phase9_decision_holding(missing, phase6),
        "Phase 9A and host decision chain incomplete or widened",
    )
    criteria = document["decisions"][8]
    for field, value, diagnostic in (
        ("id", "D-P9-008", "identity, status or panel routing"),
        ("status", "Pending", "identity, status or panel routing"),
        ("panel_record", progress.DP9_006_PANEL,
         "identity, status or panel routing"),
        ("authority", "Agent approval.", "exact owner authority"),
    ):
        changed = copy.deepcopy(criteria)
        changed[field] = value
        expect_rejected(
            "reference-criteria/record-" + field,
            lambda value=changed: progress._validate_dp9_007_decision(
                value, set(criteria),
            ),
            "D-P9-007 " + diagnostic + " drifted",
        )
    for name, field, before, after in (
        ("exit-accepted", "decision", "Exit 9A-2 stays Pending",
         "Exit 9A-2 is accepted"),
        ("phase-count", "decision", "Open at 2/4", "Open at 3/4"),
        ("pilot-accepted", "decision", "Exit 9A-3 stays Pending",
         "Exit 9A-3 is accepted"),
        ("phase9b-opened", "decision", "Not started at 0/6", "Open at 0/6"),
        ("surface-scope", "decision", "for this declared faceted reference",
         "for all geometry"),
        ("production-use", "exclusions", "It accepts no exit",
         "It accepts an exit"),
        ("magnitude-promoted", "exclusions", "stays a native observation",
         "is independently derived"),
        ("history-rewritten", "exclusions",
         "D-P9-006 keeps its historical meaning", "D-P9-006 is rewritten"),
    ):
        changed = copy.deepcopy(criteria)
        changed[field] = replace_once(changed[field], before, after)
        expect_rejected(
            "reference-criteria/record-" + name,
            lambda value=changed: progress._validate_dp9_007_decision(
                value, set(criteria),
            ),
            "D-P9-007 " + field + " boundary drifted",
        )

    evidence = progress._phase9a_historical_record(read(
        "reference/history/phase-closeouts/PHASE9A_CLOSEOUT.md"
    ))
    panel = progress._section(evidence, progress.DP9_007_HEADING)
    for index, identity in enumerate(progress.DP9_007_IDENTITIES):
        changed = replace_once(evidence, panel,
                               replace_once(panel, identity, "unreviewed"))
        expect_rejected(
            "reference-criteria/panel-identity-" + str(index),
            lambda value=changed: progress._validate_dp9_007_criteria(value),
            "D-P9-007 evidence identity drifted",
        )
    for name, before, after in (
        ("exit-accepted", "Exit 9A-2 stays Pending", "Exit 9A-2 is accepted"),
        ("fit-accepted", "not physical-fit or manufacturing",
         "physical-fit and manufacturing"),
        ("distribution-claimed", "claims no measured whole-surface distribution",
         "claims a measured whole-surface distribution"),
        ("package-mutated", "changes no package bytes",
         "changes package bytes"),
        ("source-distributed", "stay local and untracked", "are published"),
        ("production-duties-waived", "D-P9-005 production duties stay",
         "D-P9-005 production duties end"),
    ):
        changed = replace_once(
            evidence, panel, replace_once(panel, before, after),
        )
        expect_rejected(
            "reference-criteria/panel-" + name,
            lambda value=changed: progress._validate_dp9_007_criteria(value),
            "D-P9-007 panel boundary drifted",
        )
    moved = replace_once(evidence, panel, "\nNo criteria.\n")
    moved += "\n## Unrelated material\n" + panel
    expect_rejected(
        "reference-criteria/panel-relocated",
        lambda: progress._validate_dp9_007_criteria(moved),
        "D-P9-007 exact panel authority drifted or was relocated",
    )

    validation = read("reference/VALIDATION.md")
    paragraph = paragraph_containing(
        validation, "For the exact frozen S1 reference",
    )
    for name, before, after in (
        ("scope-widened", "for that declared faceted reference",
         "for all geometry"),
        ("fit-accepted", "not physical fit or production",
         "physical fit and production"),
        ("exit-accepted", "accepts neither Exit 9A-2 nor",
         "accepts Exit 9A-2 and"),
        ("production-waived", "duties stay unchanged", "duties are waived"),
    ):
        changed = replace_once(validation, paragraph,
                               replace_once(paragraph, before, after))
        expect_rejected(
            "reference-criteria/validation-" + name,
            lambda value=changed: progress._validate_dp9_007_validation(value),
            "D-P9-007 validation applicability drifted or was relocated",
        )
    wrong_link = replace_once(
        validation, paragraph,
        replace_once(
            paragraph, "#s1-reference-comparison-criteria-under-d-p9-007",
            "#bounded-exit-9a-1-acceptance-under-d-p9-006",
        ),
    )
    expect_rejected(
        "reference-criteria/validation-owner-link",
        lambda: progress._validate_dp9_007_validation(wrong_link),
        "D-P9-007 validation owner links drifted",
    )
    moved = replace_once(validation, paragraph, "No criteria.")
    moved += "\n## Unrelated material\n" + paragraph
    expect_rejected(
        "reference-criteria/validation-relocated",
        lambda: progress._validate_dp9_007_validation(moved),
        "D-P9-007 validation applicability drifted or was relocated",
    )


def validate_phase9_exit1_admission_mutations() -> None:
    """Reject acceptance beyond the frozen S1/L1 construction proof."""
    plan = read("reference/PROJECT_PLAN.md")
    evidence = progress._phase9a_historical_record(read(
        "reference/history/phase-closeouts/PHASE9A_CLOSEOUT.md"
    ))
    for exit_id, before in (
        ("9A-2", "| " + progress.PHASE9A_EXIT2_STATUS + " |"),
        ("9A-3", "| " + progress.PHASE9A_EXIT3_STATUS + " |"),
    ):
        row = table_row_containing(evidence, "| " + exit_id + " |")
        changed = replace_once(
            evidence, row,
            replace_once(row, before, "| Evidenced |"),
        )
        expect_rejected(
            "phase9-exit1/unauthorised-" + exit_id,
            lambda value=changed: progress._validate_phase9_exit_allocation(
                plan, value,
            ),
            "Phase 9A evidence criteria or accepted-exit status drifted",
        )
    row = table_row_containing(evidence, "| 9A-1 |")
    changed = replace_once(
        evidence, row,
        replace_once(row, progress.PHASE9A_EXIT1_STATUS, "Pending"),
    )
    expect_rejected(
        "phase9-exit1/accepted-exit-reverted",
        lambda: progress._validate_phase9_exit_allocation(plan, changed),
        "Phase 9A evidence criteria or accepted-exit status drifted",
    )
    phase9b = table_row_containing(plan, "| 9B | Core RC chair")
    opened = replace_once(
        plan, phase9b,
        replace_once(phase9b, "Complete — accepted 2026-12-04", "Open"),
    )
    expect_rejected(
        "phase9-exit1/phase9b-reopened",
        lambda: progress._validate_plan_shape(opened),
        "Only Phase 11 may be open under D-P11-001",
    )
    document = json.loads(read(
        "reference/history/phase-closeouts/PHASE9A_GATE_DECISIONS.json"
    ))
    phase6 = {
        record["id"]: record
        for record in json.loads(read(
            "reference/history/phase-closeouts/PHASE6_GATE_DECISIONS.json"
        ))["decisions"]
    }
    missing = copy.deepcopy(document)
    missing["decisions"].pop(7)
    expect_rejected(
        "phase9-exit1/new-decision-removed",
        lambda: progress._validate_phase9_decision_holding(missing, phase6),
        "Phase 9A and host decision chain incomplete or widened",
    )
    altered = copy.deepcopy(document)
    altered["decisions"][7]["authority"] = "Agent approval."
    expect_rejected(
        "phase9-exit1/owner-authority-replaced",
        lambda: progress._validate_phase9_decision_holding(altered, phase6),
        "D-P9-006 exact owner authority drifted",
    )
    admission = document["decisions"][7]
    for name, field, before, after in (
        ("production-accepted", "decision",
         "reference-only architecture proof", "production use"),
        ("pending-exits-accepted", "decision",
         "Exits 9A-2 and 9A-3 stay Pending",
         "Exits 9A-2 and 9A-3 are accepted"),
        ("production-evidence-waived", "exclusions",
         "remain mandatory for production", "are optional for production"),
        ("tolerances-accepted", "exclusions",
         "are not accepted reference tolerances", "are accepted reference tolerances"),
        ("pilot-accepted", "exclusions", "No assisted S1 pilot",
         "An assisted S1 pilot"),
        ("metadata-relabelled", "exclusions", "acceptance: not-accepted",
         "acceptance: accepted"),
        ("scope-widened", "exclusions", "bounded 9A-1 reference scope",
         "all chair acceptance"),
        ("l1-accepted", "exclusions", "No new L1 package acceptance",
         "New L1 package acceptance"),
    ):
        altered = copy.deepcopy(document)
        altered["decisions"][7][field] = replace_once(
            admission[field], before, after,
        )
        expect_rejected(
            "phase9-exit1/" + name,
            lambda value=altered: progress._validate_phase9_decision_holding(
                value, phase6,
            ),
            "D-P9-006 " + field + " boundary drifted",
        )
    for name, identity in zip(
        ("baseline", "s1-package", "s1-manifest"),
        progress.DP9_006_IDENTITIES,
    ):
        altered = copy.deepcopy(document)
        altered["decisions"][7]["decision"] = replace_once(
            admission["decision"], identity, "unreviewed-identity",
        )
        expect_rejected(
            "phase9-exit1/decision-changed-" + name,
            lambda value=altered: progress._validate_phase9_decision_holding(
                value, phase6,
            ),
            "D-P9-006 decision identity drifted",
        )
    panel = progress._section(
        evidence, "D-P9-006 Phase 9A Exit 1 acceptance panel — 2026-10-08",
    )
    for name, identity in zip(
        ("baseline", "s1-package", "s1-manifest"),
        progress.DP9_006_IDENTITIES,
    ):
        changed = replace_once(
            evidence, panel, panel.replace(identity, "unreviewed-identity"),
        )
        expect_rejected(
            "phase9-exit1/changed-" + name,
            lambda value=changed: progress._validate_dp9_006_admission(value),
            "D-P9-006 evidence identity drifted",
        )
    for name, before, after in (
        ("production", "No production package", "A production package"),
        ("tolerances", "are not accepted reference tolerances",
         "are accepted reference tolerances"),
        ("pilot", "No assisted S1 pilot", "An assisted S1 pilot"),
        ("scope", "bounded 9A-1", "complete Phase 9"),
        ("package-bytes", "The package bytes do not change",
         "The package bytes change"),
    ):
        changed = replace_once(
            evidence, panel, replace_once(panel, before, after),
        )
        expect_rejected(
            "phase9-exit1/panel-widened-" + name,
            lambda value=changed: progress._validate_dp9_006_admission(value),
            "D-P9-006 panel boundary drifted",
        )
    relocated = replace_once(evidence, panel, "\n\nNo acceptance.\n")
    relocated += "\n## Unrelated retained material\n" + panel
    expect_rejected(
        "phase9-exit1/acceptance-panel-relocated",
        lambda: progress._validate_dp9_006_admission(relocated),
        "D-P9-006 exact panel authority drifted or was relocated",
    )


def validate_phase9_evidence_model_mutations() -> None:
    """Reject engineering, rights or phase authority wider than D-P9-005."""
    decision = json.loads(read(
        "reference/history/phase-closeouts/PHASE9A_GATE_DECISIONS.json"
    ))
    phase6 = {
        record["id"]: record
        for record in json.loads(read(
            "reference/history/phase-closeouts/PHASE6_GATE_DECISIONS.json"
        ))["decisions"]
    }
    model = decision["decisions"][6]
    for name, field, before, after, diagnostic in (
        ("altered-owner", "authority", model["authority"], "Agent approval",
         "exact owner authority"),
        ("oracle-mandatory", "decision", "Remove exact", "Require exact",
         "decision boundary"),
        ("source-agreement-sufficient", "decision",
         "An independent engineering reference chain",
         "Templot agreement", "decision boundary"),
        ("independent-chain-optional", "decision",
         "An independent engineering reference chain, explicit",
         "An independent engineering reference chain is optional. However, "
         "explicit", "decision boundary"),
        ("unaccepted-tolerance", "decision", "accepted numerical tolerances",
         "unaccepted numerical tolerances", "decision boundary"),
        ("host-work-resumed", "exclusions", "Do not do more Phase 9 work",
         "Do more Phase 9 work", "exclusions boundary"),
        ("lineage-relabelled", "exclusions", "Do not identify Templot-derived",
         "Identify Templot-derived", "exclusions boundary"),
        ("sampling-promoted", "exclusions", "not production requirements",
         "production requirements", "exclusions boundary"),
        ("opened-9b", "exclusions", "Not started at 0/6", "Open at 0/6",
         "exclusions boundary"),
        ("physical-fit-accepted", "exclusions", "No product source",
         "Product source", "exclusions boundary"),
        ("rights-accepted", "exclusions", "No positive rights claim",
         "A positive rights claim", "exclusions boundary"),
        ("publication-authorised", "exclusions", "no authority to publish",
         "authority to publish", "exclusions boundary"),
    ):
        changed = copy.deepcopy(decision)
        changed["decisions"][6][field] = replace_once(
            model[field], before, after,
        )
        expect_rejected(
            "phase9-evidence-model/" + name,
            lambda value=changed: progress._validate_phase9_decision_holding(
                value, phase6,
            ),
            "D-P9-005 " + diagnostic + " drifted",
        )
    evidence = progress._phase9a_historical_record(read(
        "reference/history/phase-closeouts/PHASE9A_CLOSEOUT.md"
    ))
    panel = progress._section(
        evidence, "D-P9-005 Phase 9 chair evidence model panel — 2026-10-07",
    )
    for name, before, after, diagnostic in (
        ("panel-owner-replaced", "> As TrackTemplate project owner,",
         "> As implementing agent,", "exact panel authority"),
        ("panel-law-is-engineering", "cannot prove engineering validity",
         "can prove engineering validity", "panel boundary"),
        ("panel-source-pass-promoted", "results do not become independent",
         "results become independent", "panel boundary"),
    ):
        changed = replace_once(
            evidence, panel, replace_once(panel, before, after),
        )
        expect_rejected(
            "phase9-evidence-model/" + name,
            lambda value=changed: progress._validate_dp9_005_evidence_model(
                value,
            ),
            "D-P9-005 " + diagnostic + " drifted",
        )


def validate_project_plan_mutations() -> None:
    """Keep current/future programme polarity in the dashboard preamble."""
    plan = read("reference/PROJECT_PLAN.md")
    paragraph = paragraph_containing(plan, "The active programme is")
    diagnostic = (
        "project plan lost its local current-programme and future-horizon clause"
    )
    cases = {
        "project-plan/deleted-future-clause": replace_once(
            plan,
            "The project can record its future architecture without current "
            "implementation.",
            "",
        ),
        "project-plan/semantic-inversion": replace_once(
            plan,
            "It does not change the Phase 6 exits",
            "It changes the Phase 6 exits",
        ),
        "project-plan/unrelated-relocation": (
            replace_once(plan, paragraph, "Programme status is recorded below.")
            + "\n\n## Unrelated planning note\n\n"
            + paragraph
            + "\n"
        ),
    }
    for name, mutated in cases.items():
        expect_rejected(
            name,
            lambda value=mutated: progress._validate_plan_programme(value),
            diagnostic,
        )

    authority_substitution = replace_once(
        plan,
        "[PRODUCT_VISION.md](PRODUCT_VISION.md)",
        "[ENGINEERING_POLICY.md](ENGINEERING_POLICY.md)",
    )
    expect_rejected(
        "project-plan/authority-substitution",
        lambda: progress._validate_plan_programme(authority_substitution),
        "project plan Product Vision authority link or destination drifted",
    )

    wrong_vision_target = replace_once(
        plan,
        "[PRODUCT_VISION.md](PRODUCT_VISION.md)",
        "[PRODUCT_VISION.md](ARCHITECTURE.md)",
    )
    expect_rejected(
        "project-plan/product-vision-label-wrong-existing-target",
        lambda: progress._validate_plan_programme(wrong_vision_target),
        "project plan Product Vision authority link or destination drifted",
    )

    nested_programme = replace_once(
        plan,
        paragraph,
        "### Unrelated programme vocabulary\n\n" + paragraph,
    )
    expect_rejected(
        "project-plan/programme-clause-in-unrelated-nested-section",
        lambda: progress._validate_plan_programme(nested_programme),
        diagnostic,
    )

    phase6_row = table_row_containing(
        plan,
        "| 6 | Explicit exact-validation and export seam",
    )
    phase6_previous = replace_once(
        phase6_row,
        "4/5 accepted exits",
        "1/5 accepted exits",
    )
    expect_rejected(
        "project-plan/phase6-count-returned-to-one",
        lambda: progress._validate_plan_shape(
            replace_once(plan, phase6_row, phase6_previous)
        ),
        "Phase 6 must remain closed at four accepted and one deferred exit",
    )

    phase6_closed = replace_once(
        phase6_row,
        "Complete — accepted 2026-09-05",
        "Current — opened 2026-08-01",
    )
    expect_rejected(
        "project-plan/phase6-closeout-reversed",
        lambda: progress._validate_plan_shape(
            replace_once(plan, phase6_row, phase6_closed)
        ),
        "Phase 6 must remain closed at four accepted and one deferred exit",
    )

    phase7_row = table_row_containing(
        plan, "| 7 | Core alignment, station and multiple-track migration",
    )
    expect_rejected(
        "project-plan/phase7-reopened-after-closeout",
        lambda: progress._validate_plan_shape(replace_once(
            plan, phase7_row,
            replace_once(
                phase7_row,
                "| Complete — accepted 2026-09-27 |",
                "| Open |",
            ),
        )),
        "Only Phase 11 may be open under D-P11-001",
    )

    exit2_row = table_row_containing(
        plan,
        "Evidenced — owner-accepted 2026-08-02",
    )
    exit2_pending = replace_once(
        exit2_row,
        "Evidenced — owner-accepted 2026-08-02",
        "Pending",
    )
    expect_rejected(
        "project-plan/exit2-returned-to-pending",
        lambda: progress._validate_exit_conditions(
            replace_once(plan, exit2_row, exit2_pending),
            read("reference/history/phase-closeouts/PHASE4_CLOSEOUT.md"),
            read("reference/history/phase-closeouts/PHASE5_CLOSEOUT.md"),
            read("reference/history/phase-closeouts/PHASE6_CLOSEOUT.md"),
        ),
        "project-plan Phase 6 exit states drifted",
    )

    exit3_row = table_row_containing(
        plan,
        "Evidenced — owner-accepted 2026-08-15",
    )
    exit3_pending = replace_once(
        exit3_row,
        "Evidenced — owner-accepted 2026-08-15",
        "Pending",
    )
    expect_rejected(
        "project-plan/exit3-returned-to-pending",
        lambda: progress._validate_exit_conditions(
            replace_once(plan, exit3_row, exit3_pending),
            read("reference/history/phase-closeouts/PHASE4_CLOSEOUT.md"),
            read("reference/history/phase-closeouts/PHASE5_CLOSEOUT.md"),
            read("reference/history/phase-closeouts/PHASE6_CLOSEOUT.md"),
        ),
        "project-plan Phase 6 exit states drifted",
    )

    recovery_decision_row = table_row_containing(plan, "| D-P6-003 |")
    expect_rejected(
        "project-plan/d-p6-003-decision-omitted",
        lambda: progress._validate_decisions(
            replace_once(plan, recovery_decision_row + "\n", "")
        ),
        "project-plan decisions differ from the current and frozen registers",
    )
    acceptance_decision_row = table_row_containing(plan, "| D-P6-005 |")
    expect_rejected(
        "project-plan/d-p6-005-decision-omitted",
        lambda: progress._validate_decisions(
            replace_once(plan, acceptance_decision_row + "\n", "")
        ),
        "project-plan decisions differ from the current and frozen registers",
    )
    exit1_decision_row = table_row_containing(plan, "| D-P6-006 |")
    expect_rejected(
        "project-plan/d-p6-006-decision-omitted",
        lambda: progress._validate_decisions(
            replace_once(plan, exit1_decision_row + "\n", "")
        ),
        "project-plan decisions differ from the current and frozen registers",
    )
    exit5_decision_row = table_row_containing(plan, "| D-P6-007 |")
    expect_rejected(
        "project-plan/d-p6-007-decision-omitted",
        lambda: progress._validate_decisions(
            replace_once(plan, exit5_decision_row + "\n", "")
        ),
        "project-plan decisions differ from the current and frozen registers",
    )
    exit1_admission_row = table_row_containing(plan, "| D-P7-005 |")
    expect_rejected(
        "project-plan/d-p7-005-decision-omitted",
        lambda: progress._validate_decisions(
            replace_once(plan, exit1_admission_row + "\n", "")
        ),
        "project-plan decisions differ from the current and frozen registers",
    )
    deferral_row = table_row_containing(plan, "| D-P6-008 |")
    expect_rejected(
        "project-plan/d-p6-008-decision-omitted",
        lambda: progress._validate_decisions(
            replace_once(plan, deferral_row + "\n", "")
        ),
        "project-plan decisions differ from the current and frozen registers",
    )
    tt_doc_decision_row = table_row_containing(plan, "| TT-DOC-001 |")
    expect_rejected(
        "project-plan/tt-doc-001-decision-omitted",
        lambda: progress._validate_decisions(
            replace_once(plan, tt_doc_decision_row + "\n", "")
        ),
        "project-plan decisions differ from the current and frozen registers",
    )
    spelling_decision_row = table_row_containing(plan, "| TT-DOC-002 |")
    expect_rejected(
        "project-plan/tt-doc-002-decision-omitted",
        lambda: progress._validate_decisions(
            replace_once(plan, spelling_decision_row + "\n", "")
        ),
        "project-plan decisions differ from the current and frozen registers",
    )
    compatibility_decision_row = table_row_containing(plan, "| D-GOV-006 |")
    expect_rejected(
        "project-plan/d-gov-006-decision-omitted",
        lambda: progress._validate_decisions(
            replace_once(plan, compatibility_decision_row + "\n", "")
        ),
        "project-plan decisions differ from the current and frozen registers",
    )
    performance_host_decision_row = table_row_containing(
        plan,
        "| D-GOV-007 |",
    )
    expect_rejected(
        "project-plan/d-gov-007-decision-omitted",
        lambda: progress._validate_decisions(
            replace_once(plan, performance_host_decision_row + "\n", "")
        ),
        "project-plan decisions differ from the current and frozen registers",
    )
    performance_direction_decision_row = table_row_containing(
        plan,
        "| D-GOV-008 |",
    )
    expect_rejected(
        "project-plan/d-gov-008-decision-omitted",
        lambda: progress._validate_decisions(
            replace_once(
                plan,
                performance_direction_decision_row + "\n",
                "",
            )
        ),
        "project-plan decisions differ from the current and frozen registers",
    )
    direction_followup_decision_row = table_row_containing(
        plan,
        "| D-GOV-009 |",
    )
    expect_rejected(
        "project-plan/d-gov-009-decision-omitted",
        lambda: progress._validate_decisions(
            replace_once(
                plan,
                direction_followup_decision_row + "\n",
                "",
            )
        ),
        "project-plan decisions differ from the current and frozen registers",
    )
    host_followup_decision_row = table_row_containing(
        plan,
        "| D-GOV-010 |",
    )
    expect_rejected(
        "project-plan/d-gov-010-decision-omitted",
        lambda: progress._validate_decisions(
            replace_once(
                plan,
                host_followup_decision_row + "\n",
                "",
            )
        ),
        "project-plan decisions differ from the current and frozen registers",
    )
    selection_decision_row = table_row_containing(
        plan,
        "| D-GOV-011 |",
    )
    expect_rejected(
        "project-plan/d-gov-011-decision-omitted",
        lambda: progress._validate_decisions(
            replace_once(
                plan,
                selection_decision_row + "\n",
                "",
            )
        ),
        "project-plan decisions differ from the current and frozen registers",
    )
    retirement_decision_row = table_row_containing(
        plan,
        "| D-GOV-012 |",
    )
    expect_rejected(
        "project-plan/d-gov-012-decision-omitted",
        lambda: progress._validate_decisions(
            replace_once(
                plan,
                retirement_decision_row + "\n",
                "",
            )
        ),
        "project-plan decisions differ from the current and frozen registers",
    )
    lifecycle_decision_row = table_row_containing(
        plan,
        "| D-GOV-015 |",
    )
    expect_rejected(
        "project-plan/d-gov-015-decision-omitted",
        lambda: progress._validate_decisions(
            replace_once(
                plan,
                lifecycle_decision_row + "\n",
                "",
            )
        ),
        "project-plan D-GOV-015 decision row drifted",
    )
    tdmp_decision_row = table_row_containing(
        plan,
        "| D-GOV-017 |",
    )
    expect_rejected(
        "project-plan/d-gov-017-decision-omitted",
        lambda: progress._validate_decisions(
            replace_once(
                plan,
                tdmp_decision_row + "\n",
                "",
            )
        ),
        "project-plan D-GOV-017 decision row drifted",
    )


def validate_documentation_profile_mutations() -> None:
    """Reject TT-DOC deletion, contradiction and authority widening."""
    engineering = read("reference/ENGINEERING_POLICY.md")
    plan = read("reference/PROJECT_PLAN.md")
    learning = read("reference/LEARNING_FROM_EXPERIENCE.md")
    terminology = read("reference/TERMINOLOGY.md")

    profile_cases = (
        (
            "tt-doc/profile-heading-deleted",
            "## TT-DOC-001 — TrackTemplate Technical Documentation Profile",
            "## Removed documentation profile",
            "Engineering Policy must own exactly one TT-DOC-001 profile",
        ),
        (
            "tt-doc/owner-view-made-authoritative",
            "must not give project authority independently",
            "can give project authority independently",
            "TT-DOC-001 profile lacks: must not give project authority "
            "independently",
        ),
        (
            "tt-doc/pending-grants-authority",
            "Pending gives no authority.",
            "Pending gives acceptance authority.",
            "TT-DOC-001 meaning drifted for: Pending",
        ),
        (
            "tt-doc/limitation-hidden",
            "The reader must see it.",
            "The reader does not have to see it.",
            "TT-DOC-001 meaning drifted for: Limitation",
        ),
        (
            "tt-doc/evidence-manufactures-acceptance",
            "A short result must\nnot change evidence or a recommendation into "
            "acceptance",
            "A short result can\nchange evidence or a recommendation into "
            "acceptance",
            "TT-DOC-001 profile lacks: A short result must not change evidence "
            "or a recommendation into acceptance",
        ),
        (
            "tt-doc/frozen-history-rewrite-authorized",
            "Do not change frozen history only to correct its Issue 9 style.",
            "Change frozen history to correct its Issue 9 style.",
            "TT-DOC-001 profile lacks: Do not change frozen history only to "
            "correct its Issue 9 style",
        ),
        (
            "tt-doc/issue9-made-optional",
            "### Normative controlled-writing standard",
            "### Optional writing inspiration",
            "TT-DOC-001 profile lacks: Normative controlled-writing standard",
        ),
        (
            "tt-doc/official-reference-removed",
            "The official standard is the normative\nexternal reference.",
            "Public summaries are the normative\nexternal reference.",
            "TT-DOC-001 profile lacks: official standard is the normative "
            "external reference",
        ),
        (
            "tt-doc/american-only-spelling-restored",
            "TrackTemplate uses UK English.",
            "TrackTemplate requires American English spelling in this scope",
            "TT-DOC-001 profile lacks: TrackTemplate uses UK English",
        ),
        (
            "tt-doc/rule-1-14-option-removed",
            "Rule 1.14 permits this instruction",
            "Rule 1.14 prohibits this instruction",
            "TT-DOC-001 profile lacks: Rule 1.14 permits this instruction",
        ),
        (
            "tt-doc/spelling-directive-widens-ste-change",
            "It does not\nchange the applicable Issue 9 vocabulary or grammar "
            "rules.",
            "It changes\nthe applicable Issue 9 vocabulary and grammar rules.",
            "TT-DOC-001 profile lacks: does not change the applicable Issue 9 "
            "vocabulary or grammar rules",
        ),
        (
            "tt-doc/checker-made-conformance-authority",
            "The tool cannot replace\nthe linguistic conformance review. It "
            "cannot show Issue 9 conformance.",
            "The tool replaces\nthe linguistic conformance review. It shows "
            "Issue 9 conformance.",
            "TT-DOC-001 profile lacks: cannot replace the linguistic "
            "conformance review. It cannot show Issue 9 conformance",
        ),
        (
            "tt-doc/material-unit-review-waived",
            "review the complete logical unit that contains the\n"
            "  change.\n- Use the applicable requirement set for that review",
            "review only the changed words.\n- Use the applicable requirement "
            "set for that review",
            "TT-DOC-001 profile lacks: review the complete logical unit that "
            "contains the change",
        ),
        (
            "tt-doc/s1000d-conformance-claimed",
            "does not claim S1000D conformance",
            "claims S1000D conformance",
            "TT-DOC-001 profile lacks: does not claim S1000D conformance",
        ),
        (
            "tt-doc/external-certification-claimed",
            "TrackTemplate does not claim this state.",
            "TrackTemplate claims this state.",
            "TT-DOC-001 profile lacks: does not claim this state",
        ),
        (
            "tt-doc/skill-owner-authority-widened",
            "Documentation simplification gives no security/recovery-review "
            "authority. It\ngives no phase, production, merge, release, "
            "acceptance, or project-owner authority",
            "Documentation simplification gives security/recovery-review "
            "authority. It\ngives phase, production, merge, release, acceptance, and "
            "project-owner authority",
            "TT-DOC-001 profile lacks: Documentation simplification gives no "
            "security/recovery-review authority. It gives no phase, production, "
            "merge, release, acceptance, or project-owner authority.",
        ),
    )
    for name, original, replacement, diagnostic in profile_cases:
        mutated = replace_once(engineering, original, replacement)
        expect_rejected(
            name,
            lambda value=mutated: quality_assurance.validate_documentation_profile(
                value,
                plan,
                learning,
                terminology,
            ),
            diagnostic,
        )

    tdmp_cases = (
        (
            "tdmp/d-gov-018-sequence-authority-removed",
            "D-GOV-018 controls that bounded cycle.",
            "A replacement review controls that sequence.",
        ),
        (
            "tdmp/technical-author-gains-subject-authority",
            "does not become the technical authority for that\nsubject",
            "becomes the technical authority for that\nsubject",
        ),
        (
            "tdmp/second-database-authorised",
            "Do not create a\nnew document-management database",
            "Create a\nnew document-management database",
        ),
        (
            "tdmp/post-validation-review-added",
            "Do not send the document to another\n"
            "documentation, quality, publication, wording, or semantic review.",
            "After final validation, send the document to another\n"
            "documentation, quality, publication, wording, or semantic review.",
        ),
        (
            "tdmp/historical-evidence-rewritten",
            "Do not rewrite a historical record only to apply a newer "
            "documentation\nstandard",
            "Rewrite a historical record to apply a newer documentation\n"
            "standard",
        ),
    )
    for name, original, replacement in tdmp_cases:
        mutated = replace_once(engineering, original, replacement)
        expect_rejected(
            name,
            lambda value=mutated: quality_assurance.validate_tdmp_lifecycle(
                value,
                terminology,
            ),
            "TDMP lifecycle lost:",
        )

    owner_view_row = table_row_containing(plan, "| Limitations/findings |")
    inflated_view = replace_once(
        owner_view_row,
        "This acceptance applies only to the Entry/Exit edit in the test conditions",
        "This acceptance applies to every workload",
    )
    expect_rejected(
        "tt-doc/owner-view-status-contradiction",
        lambda: progress._validate_owner_view(
            replace_once(plan, owner_view_row, inflated_view)
        ),
        "project-plan owner view lost or contradicted: "
        "This acceptance applies only to the Entry/Exit edit in the test conditions",
    )
    owner_view_authority = replace_once(
        plan,
        "This view does not establish authority",
        "This view establishes authority",
    )
    expect_rejected(
        "tt-doc/owner-view-authority-inversion",
        lambda: progress._validate_owner_view(owner_view_authority),
        "project-plan owner view became an authority source",
    )
    plan_status = paragraph_containing(plan, "Status: **Phase 9A is closed")
    widened_status = replace_once(
        plan_status,
        "Under D-P10-009, the D-P6-008 improvement condition for the tested Entry/Exit edit is no longer necessary",
        "waive the improvement obligation for every workload",
    )
    expect_rejected(
        "tt-doc/owner-view-product-boundary-widened",
        lambda: progress._validate_plan_shape(
            replace_once(plan, plan_status, widened_status)
        ),
        "the D-P10-009 bounded closure is missing",
    )

    closeout_cases = (
        (
            "source-gate-changed", "| Current state |",
            "D-P9-010", "unreviewed-source",
            "Phase 9A stays closed at 4/4 under D-P9-010",
        ),
        (
            "reference-scope-promoted", "| Limitations/findings |",
            "All previous acceptance limits", "No previous acceptance limits",
            "All previous acceptance limits apply",
        ),
        (
            "risk-duties-removed", "| Limitations/findings |",
            "The 24 risks stay open", "All risks close",
            "The 24 risks stay open",
        ),
        (
            "production-conditions-waived", "| Limitations/findings |",
            "Physical fit, production and rights clearance are not accepted",
            "Physical fit, production and rights clearance are accepted",
            "Physical fit, production and rights clearance are not accepted",
        ),
        (
            "phase9b-exits-widened", "| Current state |",
            "owner-accepted within their recorded limits",
            "owner-accepted for all production",
            progress.PHASE9B_CURRENT_STATUS,
        ),
        (
            "source-qualification-waived", "| Next action |",
            "Keep the record of the remaining checks under [D-P9-019](current/PHASE_EVIDENCE.md"
            "#rea-bc-scope-panel)",
            "Treat every new B/C combination as qualified without evidence",
            "Keep the record of the remaining checks under D-P9-019",
        ),
        (
            "stop-boundary-waived", "| Next action |",
            "If work on the software shows that a check is necessary for a new condition, add a test",
            "Begin another outcome without owner authority",
            "If work on the software shows that a check is necessary for a new condition, add a test",
        ),
    )
    for name, field, original, replacement, diagnostic in closeout_cases:
        row = table_row_containing(plan, field)
        mutated = replace_once(
            plan, row, replace_once(row, original, replacement),
        )
        expect_rejected(
            "tt-doc/owner-view-" + name,
            lambda value=mutated: progress._validate_owner_view(value),
            "project-plan owner view lost or contradicted: " + diagnostic,
        )
        expect_rejected(
            "tt-doc/quality-owner-view-" + name,
            lambda value=mutated: (
                quality_assurance.validate_documentation_profile(
                    engineering, value, learning, terminology,
                )
            ),
            "PROJECT_PLAN owner view contradicts current authority",
        )

    compatibility_terms_removed = terminology
    for marker in (
        "| Host compatibility |",
        "| Host compatibility tools |",
        "| Host compatibility authority |",
    ):
        compatibility_terms_removed = replace_once(
            compatibility_terms_removed,
            table_row_containing(compatibility_terms_removed, marker) + "\n",
            "",
        )
    expect_rejected(
        "tt-doc/d-gov-006-compatibility-terms-removed",
        lambda: quality_assurance.validate_documentation_profile(
            engineering,
            plan,
            learning,
            compatibility_terms_removed,
        ),
        "TrackTemplate STE terminology lacks: Host compatibility",
    )

    lfe_023 = table_row_containing(learning, "| LFE-023 /")
    for name, replacement in (
        ("missing", ""),
        ("duplicate", lfe_023 + "\n" + lfe_023),
    ):
        mutated = replace_once(learning, lfe_023, replacement)
        expect_rejected(
            "tt-doc/lfe-023-" + name,
            lambda value=mutated: (
                quality_assurance.validate_documentation_profile(
                    engineering, plan, value, terminology,
                )
            ),
            "LFE ledger is not unique and append-only through LFE-023",
        )

    lfe_link_deleted = replace_once(
        learning,
        "The [Technical Documentation Profile](ENGINEERING_POLICY.md#"
        "tt-doc-001-tracktemplate-technical-documentation-profile) owns the "
        "policy.",
        "The [Technical Documentation Profile](missing-documentation-profile) "
        "owns the policy.",
    )
    expect_rejected(
        "tt-doc/lfe-canonical-link-deleted",
        lambda: quality_assurance.validate_documentation_profile(
            engineering,
            plan,
            lfe_link_deleted,
            terminology,
        ),
        "LFE-018 lacks: tt-doc-001-tracktemplate-technical-documentation-profile",
    )

    workflows = read("reference/AGENT_WORKFLOWS.md")
    validation = read("reference/VALIDATION.md")
    source_reference = read(
        "reference/external/asd-ste100/README.md"
    )
    gitignore = read(".gitignore")

    local_priority_removed = replace_once(
        source_reference,
        "Use the local official PDF when it is available",
        "Use an official remote source before the local PDF",
    )
    expect_rejected(
        "tt-doc/ste100-local-source-priority-removed",
        lambda: quality_assurance.validate_asd_ste100_reference(
            engineering,
            validation,
            workflows,
            local_priority_removed,
            gitignore,
        ),
        "ASD-STE100 reference instructions lack: Use the local official PDF "
        "when it is available",
    )
    third_party_made_normative = replace_once(
        source_reference,
        "Do not use an external summary, text from a search engine, a blog, "
        "or\n   derived guidance as normative conformance evidence.",
        "Use an external summary as normative conformance evidence.",
    )
    expect_rejected(
        "tt-doc/ste100-third-party-source-made-normative",
        lambda: quality_assurance.validate_asd_ste100_reference(
            engineering,
            validation,
            workflows,
            third_party_made_normative,
            gitignore,
        ),
        "ASD-STE100 reference instructions lack: Do not use an external "
        "summary, text from a search engine, a blog, or derived guidance as "
        "normative conformance evidence.",
    )
    third_party_url_substituted = replace_once(
        source_reference,
        "https://www.asd-ste100.org/assets/files/ASD-STE100_ISSUE9.pdf",
        "https://example.com/ASD-STE100_ISSUE9.pdf",
    )
    expect_rejected(
        "tt-doc/ste100-official-url-substituted",
        lambda: quality_assurance.validate_asd_ste100_reference(
            engineering,
            validation,
            workflows,
            third_party_url_substituted,
            gitignore,
        ),
        "ASD-STE100 official ASD/STEMG source targets drifted",
    )
    no_source_claim_authorized = replace_once(
        source_reference,
        "neither official source is available, do not claim that the "
        "canonical prose is\nASD-STE100 Issue 9 conforming",
        "neither official source is available, claim that the canonical prose "
        "is\n"
        "ASD-STE100 Issue 9 conforming",
    )
    expect_rejected(
        "tt-doc/ste100-no-source-conformance-authorized",
        lambda: quality_assurance.validate_asd_ste100_reference(
            engineering,
            validation,
            workflows,
            no_source_claim_authorized,
            gitignore,
        ),
        "ASD-STE100 reference instructions lack: neither official source is "
        "available, do not claim",
    )
    pdf_made_policy_owner = replace_once(
        source_reference,
        "The PDF is not a canonical TrackTemplate document.",
        "The PDF is a canonical TrackTemplate document.",
    )
    expect_rejected(
        "tt-doc/ste100-pdf-made-policy-owner",
        lambda: quality_assurance.validate_asd_ste100_reference(
            engineering,
            validation,
            workflows,
            pdf_made_policy_owner,
            gitignore,
        ),
        "ASD-STE100 reference instructions lack: PDF is not a canonical "
        "TrackTemplate document",
    )
    pdf_ignore_broadened = replace_once(
        gitignore,
        "/reference/external/asd-ste100/*.pdf",
        "/reference/external/asd-ste100/",
    )
    expect_rejected(
        "tt-doc/ste100-git-exclusion-broadened",
        lambda: quality_assurance.validate_asd_ste100_reference(
            engineering,
            validation,
            workflows,
            source_reference,
            pdf_ignore_broadened,
        ),
        "ASD-STE100 local PDF must have one narrow Git exclusion",
    )
    pdf_made_ci_dependency = replace_once(
        validation,
        "Normal CI does not\nuse the ignored PDF.",
        "Normal CI uses\nthe ignored PDF.",
    )
    expect_rejected(
        "tt-doc/ste100-pdf-made-ci-dependency",
        lambda: quality_assurance.validate_asd_ste100_reference(
            engineering,
            pdf_made_ci_dependency,
            workflows,
            source_reference,
            gitignore,
        ),
        "ASD-STE100 validation or CI boundary drifted",
    )

    names = sorted(
        path.name
        for path in agent_guidance.SKILLS_ROOT.iterdir()
        if path.is_dir()
    )
    overlap_default_inverted = replace_once(
        workflows,
        "use an existing owner when possible",
        "creation of a parallel skill is the default resolution",
    )
    expect_rejected(
        "tt-doc/overlap-integration-inverted",
        lambda: agent_guidance.validate_documentation_profile_routing(
            names,
            overlap_default_inverted,
        ),
        "AGENT_WORKFLOWS lost TT-DOC-001 overlap control",
    )
    expect_rejected(
        "tt-doc/parallel-profile-skill-introduced",
        lambda: agent_guidance.validate_documentation_profile_routing(
            names + ["tracktemplate-documentation-profile"],
            workflows,
        ),
        "TT-DOC-001 gained an overlapping profile or STE skill",
    )
    expect_rejected(
        "tt-doc/parallel-ste100-skill-introduced",
        lambda: agent_guidance.validate_documentation_profile_routing(
            names + ["tracktemplate-ste100"],
            workflows,
        ),
        "TT-DOC-001 gained an overlapping profile or STE skill",
    )

    technical_author = read(
        ".agents/skills/tracktemplate-technical-author-lead/SKILL.md"
    )
    technical_author_metadata = read(
        ".agents/skills/tracktemplate-technical-author-lead/agents/openai.yaml"
    )
    implicit_author_disabled = replace_once(
        technical_author_metadata,
        "allow_implicit_invocation: true",
        "# allow_implicit_invocation: true\n  allow_implicit_invocation: false",
    )
    expect_rejected(
        "tdmp/automatic-author-routing-disabled",
        lambda: agent_guidance.validate_technical_author_lifecycle(
            technical_author,
            implicit_author_disabled,
            workflows,
        ),
        "Technical Author Lead is not available for automatic routing",
    )
    author_acceptance_added = replace_once(
        technical_author,
        "The lead does not\nown terminology, the linguistic verdict, "
        "the validation result, or acceptance\nof the controlled baseline.",
        "The lead owns terminology, the linguistic verdict, the validation "
        "result, and acceptance of the controlled baseline.",
    )
    expect_rejected(
        "tdmp/technical-author-self-acceptance-added",
        lambda: agent_guidance.validate_technical_author_lifecycle(
            author_acceptance_added,
            technical_author_metadata,
            workflows,
        ),
        "Technical Author Lead lifecycle lost:",
    )

    documentation_review = read(
        ".agents/skills/tracktemplate-documentation-review/SKILL.md"
    )
    writing_checklist = read(
        ".agents/skills/tracktemplate-documentation-review/references/"
        "writing-checklist.md"
    )
    documentation_review_cases = (
        (
            "tt-doc/documentation-review-controlled-vocabulary-removed",
            "controlled vocabulary",
            "uncontrolled text",
            "controlled vocabulary / technical term / controlled meaning / "
            "part of speech",
        ),
        (
            "tt-doc/documentation-review-term-register-removed",
            "technical-term register",
            "local glossary",
            "technical-term register / technical-term category / controlled "
            "vocabulary does not identify the tracktemplate item",
        ),
        (
            "tt-doc/documentation-review-ordinary-vocabulary-removed",
            "controlled vocabulary does not identify the TrackTemplate item",
            "general wording identifies the TrackTemplate item",
            "technical-term register / technical-term category / controlled "
            "vocabulary does not identify the tracktemplate item",
        ),
        (
            "tt-doc/documentation-review-actor-check-removed",
            "person, tool, or system",
            "text",
            "person, tool, or system / each operation",
        ),
        (
            "tt-doc/documentation-review-antecedent-check-removed",
            "noun to which it refers",
            "nearby word",
            "each pronoun / noun to which it refers / state and result",
        ),
        (
            "tt-doc/documentation-review-noun-group-check-removed",
            "noun group",
            "word sequence",
            "rule 2 / noun group",
        ),
        (
            "tt-doc/documentation-review-instruction-check-weakened",
            "different instruction",
            "same instruction",
            "different instruction / condition before its instruction",
        ),
        (
            "tt-doc/documentation-review-condition-order-inverted",
            "condition before its instruction",
            "condition after its instruction",
            "different instruction / condition before its instruction",
        ),
        (
            "tt-doc/documentation-review-sentence-check-removed",
            "sentence construction",
            "sentence text",
            "sentence construction / paragraph structure",
        ),
        (
            "tt-doc/documentation-review-paragraph-check-removed",
            "paragraph structure",
            "paragraph text",
            "sentence construction / paragraph structure",
        ),
        (
            "tt-doc/documentation-review-full-applicability-weakened",
            "all other applicable Issue 9 requirements",
            "selected Issue 9 requirements",
            "all other applicable issue 9 requirements",
        ),
        (
            "tt-doc/documentation-review-evidence-source-removed",
            "evidence claim",
            "unsupported statement",
            "evidence claim / source",
        ),
        (
            "tt-doc/documentation-review-unresolved-terminology-kept",
            "Resolve all unresolved terminology",
            "Keep unresolved terminology",
            "resolve all unresolved terminology",
        ),
        (
            "tt-doc/documentation-review-unresolved-terminology-removed",
            "Resolve all unresolved terminology",
            "",
            "resolve all unresolved terminology",
        ),
        (
            "tt-doc/documentation-review-unresolved-terminology-weakened",
            "Resolve all unresolved terminology",
            "Resolve some unresolved terminology",
            "resolve all unresolved terminology",
        ),
        (
            "tt-doc/documentation-review-blocker-binding-removed",
            "For each BLOCKED finding, record its exact path and frozen "
            "logical-unit\n    identity. Also record the finding and applicable "
            "formal Issue 9 rule\n    identifiers.",
            "For each BLOCKED finding, record a short note.",
            "for each blocked finding / exact path / frozen logical-unit "
            "identity / finding / applicable formal issue 9 rule identifiers",
        ),
        (
            "tt-doc/documentation-review-empty-blocker-set-authorised",
            "For a `BLOCKED`\n    verdict, make sure that this set is not empty.",
            "For a `BLOCKED`\n    verdict, an empty set is sufficient.",
            "set contains all blocked findings / blocked verdict / set is not "
            "empty",
        ),
    )
    for name, old, new, expected_concepts in documentation_review_cases:
        if old not in writing_checklist:
            raise AssertionError(name + " fixture is stale")
        mutated_checklist = writing_checklist.replace(old, new)
        expect_rejected(
            name,
            lambda value=mutated_checklist: (
                agent_guidance.validate_issue9_documentation_lifecycle(
                    documentation_review,
                    value,
                    workflows,
                    engineering,
                )
            ),
            "documentation checklist lost linguistic-review coverage: "
            + expected_concepts,
        )

    lifecycle_cases = (
        (
            "tt-doc/lifecycle-order-weakened",
            "policy",
            (
                'Use this lifecycle for each material change to canonical '
                'technical prose:\n\n> write once → review once → if necessary, '
                'apply corrections once → record `locked` → validate → finish'
            ),
            "> author → Documentation Review → complete",
            "documentation policy lost simplified lifecycle control: write once",
        ),
        (
            "tt-doc/lifecycle-verdict-removed",
            "policy",
            "The reviewer returns one complete verdict. The verdict is "
            "`ACCEPT`,\n`APPROVED_WITH_EXACT_CORRECTIONS`, or `BLOCKED`.",
            "The reviewer returns `ACCEPT` or `BLOCKED`.",
            "documentation policy lost simplified lifecycle control: only "
            "linguistic conformance review / reviewer returns one complete "
            "verdict. the verdict is accept, approved_with_exact_corrections, "
            "or blocked",
        ),
        (
            "tt-doc/lifecycle-second-review-authorised",
            "policy",
            'Do not add other wording or get another linguistic verdict.',
            "Run a second Documentation Review after a correction.",
            "documentation policy lost simplified lifecycle control: give all "
            "necessary exact replacements in that same review",
        ),
        (
            "tt-doc/lifecycle-empty-blocked-result-authorised",
            "policy",
            "A `BLOCKED` result with\nan empty `blockers` array is invalid.",
            "A `BLOCKED` result with an empty `blockers` array is valid.",
            (
                'documentation policy lost simplified lifecycle control: each '
                'new result with schema version 3 records the full blockers '
                'array / accept and approved_with_exact_corrections use an '
                'empty blockers array / blocked uses a nonempty blockers array '
                '/ exact path / frozen logical-unit identity / finding / formal'
                ' issue 9 rule identifiers / review receipt preserves the '
                'complete blockers array / exact candidate and frozen review '
                'scope bindings / blocked result with an empty blockers array '
                'is invalid'
            ),
        ),
        (
            "tt-doc/lifecycle-final-validation-made-linguistic",
            "policy",
            (
                'It does not judge linguistic conformance or\nchange the review '
                'verdict.'
            ),
            "It independently judges linguistic conformance.",
            (
                'documentation policy lost simplified lifecycle control: it '
                'proves these identities: - source. - exact candidate. - frozen'
                ' review scope. - receipt. - document state and initial review '
                'result - final content.'
            ),
        ),
        (
            "tt-doc/lifecycle-durable-unit-state-added",
            "policy",
            "Keep durable review state at document level.",
            "Keep durable review state for every logical unit.",
            "documentation policy lost simplified lifecycle control: durable "
            "review state at document level",
        ),
        (
            "tt-doc/lifecycle-untouched-legacy-review-added",
            "policy",
            "Do not review an untouched legacy document.",
            "Review every untouched legacy document.",
            "documentation policy lost simplified lifecycle control: do not "
            "review an untouched legacy document",
        ),
        (
            "tt-doc/lifecycle-exact-wording-deferred",
            "skill",
            "Give all necessary exact\nreplacements in this review",
            "let a later reviewer supply replacement wording",
            "documentation review lost simplified lifecycle control: all "
            "necessary exact replacements in this review",
        ),
        (
            "tt-doc/lifecycle-preimage-removed",
            "skill",
            "path, byte range, and\nfrozen preimage",
            "path only",
            "documentation review lost simplified lifecycle control: all "
            "necessary exact replacements in this review",
        ),
        (
            "tt-doc/lifecycle-blocker-set-made-partial",
            "skill",
            "For `BLOCKED`, give the complete set of BLOCKED findings in this "
            "review.",
            "For `BLOCKED`, give a sample of the BLOCKED findings.",
            "documentation review lost simplified lifecycle control: complete "
            "set of blocked findings in this review / at least one finding / "
            "for each finding, give the finding wording and exact path / "
            "applicable formal issue 9 rule identifiers / side, bounds, and "
            "sha-256 of the frozen logical unit / set blocker_set_complete to "
            "true / blockers array is empty",
        ),
        (
            "tt-doc/lifecycle-invented-prose-authorised",
            "workflow",
            (
                'Apply the set of exact corrections once against verified '
                'preimages.'
            ),
            "Apply other useful canonical prose without verified preimages.",
            "AGENT_WORKFLOWS lost the simplified documentation lifecycle",
        ),
        (
            "tt-doc/lifecycle-validation-restarts-review",
            "workflow",
            'Do not repeat\n    linguistic review.',
            "Repeat linguistic review after validation.",
            "AGENT_WORKFLOWS lost the simplified documentation lifecycle",
        ),
        (
            "tt-doc/lifecycle-blocked-completion-made-acceptance",
            "policy",
            (
                'Record the completed lifecycle and\nlinguistic acceptance as '
                'different results.'
            ),
            "Record lifecycle completion as linguistic acceptance.",
            (
                'documentation policy lost simplified lifecycle control: '
                'blocked verdict lets the implementing agent make this one '
                'correction set'
            ),
        ),
        (
            "tt-doc/lifecycle-replacement-candidate-restarts-cycle",
            "policy",
            (
                'different filename, reviewer, or candidate to start the same '
                'cycle again.'
            ),
            "candidate can reset the same cycle.",
            "documentation policy lost simplified lifecycle control: reject "
            "a replacement review result or a change outside that set",
        ),
        (
            "tt-doc/lifecycle-empty-blocker-workflow-authorised",
            "workflow",
            "For `BLOCKED`, record the complete finding set. The finding set\n"
            "    must not be empty.",
            "A `BLOCKED` verdict can record an empty finding set.",
            "AGENT_WORKFLOWS lost the simplified documentation lifecycle",
        ),
    )
    for name, owner, old, new, diagnostic in lifecycle_cases:
        source = {
            "policy": engineering,
            "skill": documentation_review,
            "workflow": workflows,
        }[owner]
        mutated = replace_once(source, old, new)
        expect_rejected(
            name,
            lambda value=mutated, target=owner: (
                agent_guidance.validate_issue9_documentation_lifecycle(
                    value if target == "skill" else documentation_review,
                    writing_checklist,
                    value if target == "workflow" else workflows,
                    value if target == "policy" else engineering,
                )
            ),
            diagnostic,
        )

    phase4_closeout = read(
        "reference/history/phase-closeouts/PHASE4_CLOSEOUT.md"
    )
    phase5_closeout = read(
        "reference/history/phase-closeouts/PHASE5_CLOSEOUT.md"
    )
    current_evidence = read("reference/history/phase-closeouts/PHASE6_CLOSEOUT.md")
    conformance_result_removed = replace_once(
        current_evidence,
        "The internal result for these logical units is `ASD-STE100 Issue 9\n"
        "conforming`.",
        "The result for these logical units is not recorded.",
    )
    expect_rejected(
        "tt-doc/conformance-result-removed",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            conformance_result_removed,
        ),
        "TT-DOC-001 evidence panel drifted: The internal result for these "
        "logical units is ASD-STE100 Issue 9 conforming",
    )
    conformance_limit_removed = replace_once(
        current_evidence,
        "It excludes unchanged\nlive prose outside the named logical units.",
        "It includes all live prose.",
    )
    expect_rejected(
        "tt-doc/conformance-scope-widened",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            conformance_limit_removed,
        ),
        "TT-DOC-001 evidence panel drifted: It excludes unchanged live prose "
        "outside the named logical units",
    )
    conformance_unit_narrowed = replace_once(
        current_evidence,
        "| `reference/ENGINEERING_POLICY.md` | The TT-DOC-001 profile and the "
        "first paragraph of the completion-report section. |",
        "| `reference/ENGINEERING_POLICY.md` | One sentence. |",
    )
    expect_rejected(
        "tt-doc/conformance-logical-unit-narrowed",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            conformance_unit_narrowed,
        ),
        "TT-DOC-001 conformance scope changed: "
        "reference/ENGINEERING_POLICY.md",
    )

    spelling_scope_widened = replace_once(
        current_evidence,
        "The 18-unit conformance table keeps the same path set.",
        "The conformance result now applies to all live prose.",
    )
    expect_rejected(
        "tt-doc-002/conformance-scope-widened",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            spelling_scope_widened,
        ),
        "TT-DOC-002 evidence panel drifted: 18-unit conformance "
        "table keeps the same path set",
    )
    spelling_unit_narrowed = replace_once(
        current_evidence,
        "| `reference/ENGINEERING_POLICY.md` | The full TT-DOC-001 "
        "profile. |",
        "| `reference/ENGINEERING_POLICY.md` | One sentence. |",
    )
    expect_rejected(
        "tt-doc-002/conformance-logical-unit-narrowed",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            spelling_unit_narrowed,
        ),
        "TT-DOC-002 conformance scope changed: "
        "reference/ENGINEERING_POLICY.md",
    )
    spelling_only_boundary_removed = replace_once(
        current_evidence,
        "It does not change vocabulary, grammar, approved meaning, "
        "part-of-speech, technical-term, or linguistic-review requirements.",
        "It relaxes vocabulary, grammar, and technical-term requirements.",
    )
    expect_rejected(
        "tt-doc-002/non-spelling-requirements-relaxed",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            spelling_only_boundary_removed,
        ),
        "TT-DOC-002 evidence panel drifted: does not change vocabulary, "
        "grammar, approved meaning, part-of-speech, technical-term, or "
        "linguistic-review requirements",
    )

    spelling_review_blocker_inverted = replace_once(
        current_evidence,
        "The governance review result was PASS WITH FINDINGS. That review "
        "examined\nauthority and preservation. No reviewer found a blocking "
        "condition.",
        "The governance review result was PASS WITH FINDINGS. That review "
        "examined\nauthority and preservation. One reviewer found a blocking "
        "condition.",
    )
    expect_rejected(
        "tt-doc-002/review-blocker-inverted",
        lambda: progress._validate_exit_conditions(
            plan,
            phase4_closeout,
            phase5_closeout,
            spelling_review_blocker_inverted,
        ),
        "TT-DOC-002 evidence panel drifted: No reviewer found a blocking "
        "condition",
    )

    terminology_owner_removed = replace_once(
        terminology,
        "one project register for TrackTemplate technical nouns and\n"
        "technical verbs",
        "a second optional register for project words",
    )
    expect_rejected(
        "tt-doc/terminology-owner-removed",
        lambda: quality_assurance.validate_documentation_profile(
            engineering,
            plan,
            learning,
            terminology_owner_removed,
        ),
        "TrackTemplate STE terminology lacks: one project register",
    )


def validate_transition_export_validation_mutations() -> None:
    """Reject weakening or promotion of the bounded D-P6-003 proof."""
    validation = read("reference/VALIDATION.md")
    diagnostic = (
        "the transition DXF command, sentinel or recovery-evidence boundary "
        "is missing"
    )
    cases = (
        (
            "validation/exit3-prebind-substitution-proof-withdrawn",
            replace_once(
                validation,
                "resolve-to-bind removal,\nand substitution",
                "resolve-to-bind removal only",
            ),
        ),
        (
            "validation/exit3-active-lock-made-recoverable",
            replace_once(
                validation,
                "Active-lock diagnostics must fail\nclosed",
                "active-lock success diagnostics",
            ),
        ),
        (
            "validation/exit3-initial-member-substitution-proof-withdrawn",
            replace_once(
                validation,
                "initial-member and post-addition substitution",
                "post-addition substitution only",
            ),
        ),
        (
            "validation/exit3-descriptor-close-proof-withdrawn",
            replace_once(
                validation,
                "observed\ndescriptor-close abandonment",
                "descriptor-close abandonment was not observed",
            ),
        ),
        (
            "validation/exit3-surviving-host-interruption-proof-withdrawn",
            replace_once(
                validation,
                "propagate on a surviving host with truthful chained "
                "`BaseException`\ndiagnostics",
                "surviving-host interruption cleanup remains unproved",
            ),
        ),
        (
            "validation/exit3-add-only-proof-withdrawn",
            replace_once(
                validation,
                "The proof covers the\nbounded D-P6-003 strict add-only, "
                "journal-free implementation",
                "The proof does not cover the bounded D-P6-003 strict "
                "add-only, journal-free implementation",
            ),
        ),
        (
            "validation/exit3-published-final-mutation-authorised",
            replace_once(
                validation,
                "TrackTemplate removes, rewrites, or replaces no published\n"
                "final",
                "TrackTemplate can remove, rewrite, or replace a published "
                "final",
            ),
        ),
        (
            "validation/exit3-command-claims-phase-acceptance",
            replace_once(
                validation,
                "They supply no GUI,\nproduction-output, Phase 6 exit, or release "
                "acceptance",
                "They supply Phase 6 exit and release acceptance",
            ),
        ),
    )
    for name, mutated in cases:
        expect_rejected(
            name,
            lambda value=mutated: (
                progress._validate_transition_export_validation(value)
            ),
            diagnostic,
        )


def validate_visible_recovery_mutations() -> None:
    """Reject hidden, destructive, durable, or competing recovery state."""
    policy = read("reference/RECOVERY_AND_BACKUP.md")
    workflows = read("reference/AGENT_WORKFLOWS.md")
    phase_evidence = read("reference/history/phase-closeouts/PHASE6_CLOSEOUT.md")
    skills = {
        name: path.read_text(encoding="utf-8")
        for name, path in recovery_controls.RECOVERY_SKILL_PATHS.items()
    }

    def mutate_section_sentence(
        document: str,
        heading: str,
        markers: tuple[str, ...],
        mutation: Callable[[str], str],
    ) -> str:
        """Mutate one sentence selected by meaning in one named section."""
        section = recovery_controls._section(document, heading)
        matches = [
            match.group(1)
            for match in re.finditer(
                r"(?:\A|(?<=[.!?])\s+)(.*?[.!?])(?=\s|\Z)",
                section,
                re.DOTALL,
            )
            if all(
                marker in recovery_controls._semantic_text(match.group(1))
                for marker in markers
            )
        ]
        if len(matches) != 1:
            raise AssertionError(
                "section sentence target must occur once, found {} in {}: {}"
                .format(len(matches), heading, " / ".join(markers))
            )
        sentence = matches[0]
        mutated_sentence = mutation(sentence)
        if mutated_sentence == sentence:
            raise AssertionError(
                "section sentence mutation made no change in " + heading
            )
        mutated_section = replace_once(
            section,
            sentence,
            mutated_sentence,
        )
        return replace_once(document, section, mutated_section)

    def replace_all_in_section(
        document: str,
        heading: str,
        old: str,
        new: str,
    ) -> str:
        """Replace all occurrences of one exact identity in one section."""
        section = recovery_controls._section(document, heading)
        if old not in section:
            raise AssertionError(
                "section identity target is missing in " + heading + ": " + old
            )
        mutated_section = section.replace(old, new)
        return replace_once(document, section, mutated_section)

    policy_cases = (
        (
            "recovery/planned-stash-use-permitted",
            replace_once(
                policy,
                "must not use `git stash` for planned preservation,",
                "may use `git stash` for planned preservation,",
            ),
            "visible recovery policy lacks: must not use git stash for planned "
            "preservation recovery or handoff",
        ),
        (
            "recovery/gate-closes-without-stash-inventory",
            replace_once(
                policy,
                "- Examine the output of `git stash list`.",
                "- Examine the active branch.",
            ),
            "visible recovery policy lacks: examine the output of git stash list",
        ),
        (
            "recovery/retained-stash-treated-as-resolved",
            replace_once(
                policy,
                "A retained stash is unresolved recovery state.",
                "A retained stash is resolved recovery state.",
            ),
            "visible recovery policy contradicts visible recovery state: "
            "a retained stash is resolved recovery state",
        ),
        (
            "recovery/automatic-stash-deletion",
            replace_once(
                policy,
                "A tool must not remove a stash only to get empty `git stash "
                "list`\noutput.",
                "A tool can remove a stash only to get empty `git stash "
                "list`\noutput.",
            ),
            "visible recovery policy lacks: tool must not remove a stash only "
            "to get empty git stash list output",
        ),
        (
            "recovery/unique-stash-content-discarded",
            replace_once(
                policy,
                "Preserve unique content that Git can contain in named Git "
                "state. Preserve\n"
                "  sensitive evidence and local evidence only with approved "
                "independent\n"
                "  preservation.",
                "Discard unique content before inspection.",
            ),
            "visible recovery policy lacks: preserve unique content that git "
            "can contain in named git state",
        ),
        (
            "recovery/emergency-stash-made-durable",
            replace_once(
                policy,
                "Do not use it for\nplanned preservation or handoff.",
                "Use it as durable\nplanned preservation and handoff.",
            ),
            "visible recovery policy lacks: do not use it for planned "
            "preservation or handoff",
        ),
        (
            "recovery/local-evidence-admitted-to-git",
            replace_once(
                policy,
                "Do not stage sensitive evidence or\n"
                "local evidence. Do not commit sensitive evidence or local "
                "evidence. Do not push\n"
                "sensitive evidence or local evidence.",
                "Stage sensitive evidence or local evidence. Commit sensitive "
                "evidence or local evidence. Push\n"
                "sensitive evidence or local evidence.",
            ),
            "visible recovery policy lacks: do not stage sensitive evidence or "
            "local evidence",
        ),
        (
            "recovery/local-evidence-admitted-to-stash",
            replace_once(
                policy,
                "Do not put sensitive evidence or local evidence in a stash.",
                "Put sensitive evidence and local evidence in a stash.",
            ),
            "visible recovery policy lacks: do not put sensitive evidence or "
            "local evidence in a stash",
        ),
        (
            "recovery/local-evidence-admitted-to-recovery-commit",
            replace_once(
                policy,
                "If unique content is sensitive evidence or local evidence, "
                "do not put it in a\n  recovery commit.",
                "If unique content is sensitive evidence or local evidence, "
                "put it in a\n  recovery commit.",
            ),
            "visible recovery policy lacks: unique content is sensitive "
            "evidence or local evidence do not put it in a recovery commit",
        ),
        (
            "recovery/stash-disposition-claims-object-erasure",
            replace_once(
                policy,
                "It does not remove\nits Git objects.",
                "It removes\nits Git objects.",
            ),
            "visible recovery policy lacks: it does not remove its git objects",
        ),
        (
            "recovery/object-residue-gate-closed",
            replace_once(
                policy,
                "If a stash contains sensitive evidence or local evidence, the "
                "recovery gate\ndoes not have a complete result.",
                "If a stash contains sensitive evidence or local evidence, the "
                "recovery gate\nhas a complete result.",
            ),
            "visible recovery policy lacks: stash contains sensitive evidence "
            "or local evidence the recovery gate does not have a complete result",
        ),
        (
            "recovery/automatic-object-deletion-permitted",
            replace_once(
                policy,
                "Do not use an automatic\noperation to remove Git objects.",
                "Use an automatic operation to remove Git objects.",
            ),
            "visible recovery policy lacks: do not use an automatic operation "
            "to remove git objects",
        ),
        (
            "recovery/stash-branch-removal-uncontrolled",
            replace_once(
                policy,
                "`git stash branch`,\nor other operation that removes a "
                "stash",
                "other operation that removes a stash",
            ),
            "visible recovery policy lacks: do not use drop clear overwrite "
            "pop rewrite git stash branch or other operation that removes "
            "a stash without a report and applicable authority",
        ),
        (
            "recovery/stash-base-omitted",
            replace_once(
                policy,
                "- Record the SHA of the base commit. Record the base tree.",
                "- Do not record the base commit or tree.",
            ),
            "visible recovery policy lacks: sha of the base commit record the "
            "base tree",
        ),
        (
            "recovery/stash-u-tree-split",
            replace_once(
                policy,
                "Git keeps those files\nonly in U.",
                "Git makes a second tree for ignored files.",
            ),
            "visible recovery policy lacks: git keeps those files only in u",
        ),
        (
            "recovery/stash-deletion-delta-omitted",
            replace_once(
                policy,
                "Review each path,\n  file-mode difference, and deletion.",
                "Review only new blobs.",
            ),
            "visible recovery policy lacks: review each path file mode "
            "difference and deletion",
        ),
        (
            "recovery/stash-selector-not-revalidated",
            replace_once(
                policy,
                "Validate that the\n"
                "  stash selector identifies the same stash commit SHA and stash "
                "inventory.",
                "Trust the current selector without another identity check.",
            ),
            "visible recovery policy lacks: stash selector identifies the same "
            "stash commit sha and stash inventory",
        ),
        (
            "recovery/missing-purpose-treated-as-resolved",
            replace_once(
                policy,
                "recovery purpose, stash inventory, unique content, or "
                "stash disposition is\nmissing or changed, fail closed.",
                "stash inventory, unique content, or stash disposition is\n"
                "missing or changed, fail closed.",
            ),
            "visible recovery policy lacks: stash ownership recovery purpose "
            "stash inventory unique content or stash disposition is "
            "missing or changed fail closed",
        ),
        (
            "recovery/post-disposition-inventory-removed",
            replace_once(
                policy,
                "Then, examine the repository, stashes,\n"
                "  and preservation state again. Record the "
                "preservation diff.",
                "Do not inspect the repository after disposition.",
            ),
            "visible recovery policy lacks: record the preservation diff",
        ),
        (
            "recovery/appended-retained-stash-contradiction",
            policy
            + "\n\nA retained stash is resolved recovery state. Close the "
            + "recovery gate while it stays in the inventory.\n",
            "visible recovery policy contradicts visible recovery state: "
            "a retained stash is resolved recovery state",
        ),
    )
    for name, mutated, diagnostic in policy_cases:
        expect_rejected(
            name,
            lambda value=mutated: (
                recovery_controls.validate_visible_recovery_policy(value)
            ),
            diagnostic,
        )

    retirement_policy_heading = "Worktree retirement"
    merged_state_markers = (
        "pull request state merged",
        "gives no removal authority",
    )
    cleanliness_markers = (
        "tracked cleanliness",
        "gives no removal authority",
    )
    if policy.count("Do not use `--force` in the usual procedure.") != 1:
        raise AssertionError("retirement force prohibitions changed")
    retirement_policy_cases = (
        (
            "retirement/merged-state-no-authority-deleted",
            mutate_section_sentence(
                policy,
                retirement_policy_heading,
                merged_state_markers,
                lambda _sentence: "",
            ),
            "worktree retirement policy lacks: pull request state merged "
            "gives no removal authority",
        ),
        (
            "retirement/merged-state-no-authority-inverted",
            mutate_section_sentence(
                policy,
                retirement_policy_heading,
                merged_state_markers,
                lambda _sentence: (
                    "The pull-request state `MERGED` gives removal authority."
                ),
            ),
            "worktree retirement policy lacks: pull request state merged "
            "gives no removal authority",
        ),
        (
            "retirement/merged-state-no-authority-weakened",
            mutate_section_sentence(
                policy,
                retirement_policy_heading,
                merged_state_markers,
                lambda _sentence: (
                    "The pull-request state `MERGED` does not necessarily give "
                    "removal authority."
                ),
            ),
            "worktree retirement policy lacks: pull request state merged "
            "gives no removal authority",
        ),
        (
            "retirement/tracked-cleanliness-no-authority-deleted",
            mutate_section_sentence(
                policy,
                retirement_policy_heading,
                cleanliness_markers,
                lambda _sentence: "",
            ),
            "worktree retirement policy lacks: tracked cleanliness gives no "
            "removal authority",
        ),
        (
            "retirement/tracked-cleanliness-no-authority-inverted",
            mutate_section_sentence(
                policy,
                retirement_policy_heading,
                cleanliness_markers,
                lambda _sentence: (
                    "Tracked cleanliness gives removal authority."
                ),
            ),
            "worktree retirement policy lacks: tracked cleanliness gives no "
            "removal authority",
        ),
        (
            "retirement/tracked-cleanliness-no-authority-weakened",
            mutate_section_sentence(
                policy,
                retirement_policy_heading,
                cleanliness_markers,
                lambda _sentence: (
                    "Tracked cleanliness does not necessarily give removal "
                    "authority."
                ),
            ),
            "worktree retirement policy lacks: tracked cleanliness gives no "
            "removal authority",
        ),
        (
            "retirement/ignored-inventory-omitted",
            replace_once(
                policy,
                "Make a local-state inventory of all files that are not in the "
                "Git index.",
                "Make a local-state inventory of tracked files only.",
            ),
            (
                "worktree retirement policy lacks: make a local state inventory "
                "of all files that are not in the git index"
            ),
        ),
        (
            "retirement/preservation-proof-omitted",
            mutate_section_sentence(
                policy,
                retirement_policy_heading,
                (
                    "for authoritative local source preserve each item",
                    "in a different location",
                ),
                lambda _sentence: "Assume that another copy exists.",
            ),
            "worktree retirement policy lacks: for authoritative local source "
            "preserve each item in a different location",
        ),
        (
            "retirement/ambiguous-state-does-not-stop",
            replace_once(
                policy,
                "If the retirement plan has ambiguous or uniquely owned state, "
                "keep the worktree.",
                "If the retirement plan has ambiguous or uniquely owned state, "
                "remove the worktree.",
            ),
            (
                "worktree retirement policy lacks: if the retirement plan has "
                "ambiguous or uniquely owned state keep the worktree"
            ),
        ),
        (
            "retirement/force-removal-permitted",
            policy.replace(
                "Do not use `--force` in the usual procedure.",
                "Use `--force` when ignored files remain.",
            ),
            "worktree retirement policy lacks: do not use force",
        ),
        (
            "retirement/branch-deleted-before-worktree",
            mutate_section_sentence(
                policy,
                retirement_policy_heading,
                (
                    "if git worktree list does not contain the worktree",
                    "record the local branch and branch tip",
                ),
                lambda _sentence: (
                    "Before `git worktree list` does not contain the worktree, "
                    "record the local branch and branch tip in phase evidence."
                ),
            ),
            "worktree retirement policy lacks: if git worktree list does not "
            "contain the worktree record the local branch and branch tip",
        ),
    )
    for name, mutated, diagnostic in retirement_policy_cases:
        expect_rejected(
            name,
            lambda value=mutated: (
                recovery_controls.validate_worktree_retirement_policy(value)
            ),
            diagnostic,
        )

    audit = read("tools/repository_safety_audit.py")
    dangerous_audit = audit + (
        "\n\ndef dispose_stash(root):\n"
        "    return _git(root, 'stash', 'drop', 'stash@{0}')\n"
    )
    expect_rejected(
        "recovery/safety-audit-adds-stash-drop",
        lambda: recovery_controls.validate_safety_audit_git_commands(
            dangerous_audit
        ),
        "safety audit contains a non-read-only Git command",
    )
    force_retirement_audit = audit + (
        "\n\ndef force_retire(root):\n"
        "    return _git(root, 'worktree', 'remove', '--force', '/tmp/example')\n"
    )
    expect_rejected(
        "retirement/safety-audit-adds-force-removal",
        lambda: recovery_controls.validate_safety_audit_git_commands(
            force_retirement_audit
        ),
        "safety audit contains a non-read-only Git command",
    )
    exposed_audit = audit + (
        "\n\ndef expose_stash(root):\n"
        "    return _git(root, 'stash', 'show', '-p', 'stash@{0}')\n"
    )
    expect_rejected(
        "recovery/safety-audit-exposes-stash-patch",
        lambda: recovery_controls.validate_safety_audit_git_commands(
            exposed_audit
        ),
        "safety audit contains a non-private stash command",
    )
    os_bypass_audit = audit + (
        "\n\ndef dispose_stash_with_os():\n"
        "    return os.system('git stash drop stash@{0}')\n"
    )
    expect_rejected(
        "recovery/safety-audit-adds-os-system-bypass",
        lambda: recovery_controls.validate_safety_audit_git_commands(
            os_bypass_audit
        ),
        "safety audit bypasses the Git wrapper",
    )
    aliased_os_audit = audit + (
        "\n\nimport os as runner_os\n"
        "def dispose_stash_with_aliased_os():\n"
        "    return runner_os.system('git stash drop stash@{0}')\n"
    )
    expect_rejected(
        "recovery/safety-audit-adds-aliased-os-bypass",
        lambda: recovery_controls.validate_safety_audit_git_commands(
            aliased_os_audit
        ),
        "safety audit aliases process-capable modules",
    )
    subprocess_shell_audit = audit + (
        "\n\ndef dispose_stash_with_getoutput():\n"
        "    return subprocess.getoutput('git stash drop stash@{0}')\n"
    )
    expect_rejected(
        "recovery/safety-audit-adds-subprocess-shell-bypass",
        lambda: recovery_controls.validate_safety_audit_git_commands(
            subprocess_shell_audit
        ),
        "safety audit bypasses the Git wrapper",
    )
    module_alias_audit = audit + (
        "\n\nrunner_os = os\n"
        "def dispose_stash_with_module_alias():\n"
        "    return runner_os.system('git stash drop stash@{0}')\n"
    )
    expect_rejected(
        "recovery/safety-audit-adds-module-alias-bypass",
        lambda: recovery_controls.validate_safety_audit_git_commands(
            module_alias_audit
        ),
        "safety audit aliases process-capable modules",
    )

    weakened_workflows = replace_once(
        workflows,
        "get applicable authority for the exact disposition",
        "skip authority for the exact disposition",
    )
    expect_rejected(
        "recovery/workflow-removes-disposition-authority",
        lambda: recovery_controls.validate_visible_recovery_routing(
            weakened_workflows,
            skills,
        ),
        "agent workflow recovery routing lacks: get applicable authority for "
        "the exact disposition",
    )
    contradictory_workflows = workflows + (
        "\n\nA retained stash is resolved recovery state.\n"
    )
    expect_rejected(
        "recovery/workflow-appends-resolved-stash-contradiction",
        lambda: recovery_controls.validate_visible_recovery_routing(
            contradictory_workflows,
            skills,
        ),
        "agent workflow recovery routing contradicts visible recovery state: "
        "a retained stash is resolved recovery state",
    )
    workflow_retirement_cases = (
        (
            "retirement/workflow-adds-merged-state-shortcut",
            mutate_section_sentence(
                workflows,
                "Session continuity",
                merged_state_markers,
                lambda _sentence: (
                    "The pull-request state `MERGED` gives removal authority."
                ),
            ),
            "agent workflow retirement routing lacks: pull request state "
            "merged gives no removal authority",
        ),
        (
            "retirement/workflow-adds-cleanliness-shortcut",
            mutate_section_sentence(
                workflows,
                "Session continuity",
                cleanliness_markers,
                lambda _sentence: (
                    "Tracked cleanliness gives removal authority."
                ),
            ),
            "agent workflow retirement routing lacks: tracked cleanliness "
            "gives no removal authority",
        ),
    )
    for name, mutated, diagnostic in workflow_retirement_cases:
        expect_rejected(
            name,
            lambda value=mutated: (
                recovery_controls.validate_worktree_retirement_routing(
                    value,
                    skills,
                )
            ),
            diagnostic,
        )

    missing_snapshot = replace_once(
        phase_evidence,
        "[2026-08-01 repository snapshot]"
        "(../../backup-records/2026-08-01-phase5-closeout-snapshot.md)",
        "2026-08-01 repository snapshot",
    )
    expect_rejected(
        "recovery/phase-evidence-loses-independent-preservation-link",
        lambda: recovery_controls.validate_recovery_phase_evidence(
            missing_snapshot
        ),
        "recovery phase evidence lacks independent-preservation linkage",
    )
    unique_state_reintroduced = replace_once(
        phase_evidence,
        "The stash had no repository information that named state or\n"
        "approved preservation did not contain.",
        "The stash had repository information that no preservation contained.",
    )
    expect_rejected(
        "recovery/phase-evidence-overlooks-unique-state",
        lambda: recovery_controls.validate_recovery_phase_evidence(
            unique_state_reintroduced
        ),
        "recovery phase evidence lacks: stash had no repository information "
        "that named state or approved preservation did not contain",
    )
    contamination_overstated = replace_once(
        phase_evidence,
        "Thus, current evidence\nidentifies no incident with sensitive evidence "
        "or local evidence in this\nrepository.",
        "Thus, current evidence identifies an unresolved incident with\n"
        "sensitive evidence in this repository.",
    )
    expect_rejected(
        "recovery/phase-evidence-invents-contamination-incident",
        lambda: recovery_controls.validate_recovery_phase_evidence(
            contamination_overstated
        ),
        "recovery phase evidence lacks: current evidence identifies no incident "
        "with sensitive evidence or local evidence in this repository",
    )
    cleanup_scope_added = replace_once(
        phase_evidence,
        "This migration does not define a procedure to remove Git objects. It "
        "does not\ndefine a procedure to replace a repository. It does not "
        "change independent\npreservation.",
        "This migration defines Git object removal and backup replacement.",
    )
    expect_rejected(
        "recovery/phase-evidence-adds-object-cleanup-scope",
        lambda: recovery_controls.validate_recovery_phase_evidence(
            cleanup_scope_added
        ),
        "recovery phase evidence lacks: does not define a procedure to remove "
        "git objects",
    )
    ambiguous_merge = replace_once(
        phase_evidence,
        "`dd768006c83b9bc26e3d2e6d6e13b2cebed40173` on `main` contained "
        "that state.",
        "A merge commit on `main` contained that state.",
    )
    expect_rejected(
        "recovery/phase-evidence-loses-exact-merge-identity",
        lambda: recovery_controls.validate_recovery_phase_evidence(
            ambiguous_merge
        ),
        "recovery phase evidence lacks: merge commit "
        "dd768006c83b9bc26e3d2e6d6e13b2cebed40173 on main contained that state",
    )
    accidental_stash_evidence_removed = replace_once(
        phase_evidence,
        "During independent review, a command made an emergency stash\n"
        "`e52bd0409feee7dc7dce9fc853a3bed99081c948` by accident.",
        "During independent review, no recovery state changed.",
    )
    expect_rejected(
        "recovery/phase-evidence-loses-accidental-stash-identity",
        lambda: recovery_controls.validate_recovery_phase_evidence(
            accidental_stash_evidence_removed
        ),
        "recovery phase evidence lacks: during independent review a command "
        "made an emergency stash "
        "e52bd0409feee7dc7dce9fc853a3bed99081c948 by accident",
    )

    ambiguous_retirement_overlooked = replace_once(
        phase_evidence,
        "| Ambiguous or uniquely owned state | 0 | 0 |",
        "| Ambiguous or uniquely owned state | 1 | 1 |",
    )
    expect_rejected(
        "retirement/phase-evidence-overlooks-ambiguous-state",
        lambda: recovery_controls.validate_worktree_retirement_phase_evidence(
            ambiguous_retirement_overlooked
        ),
        "worktree retirement phase evidence lacks: ambiguous or uniquely "
        "owned state 0 0",
    )
    force_retirement_claimed = replace_once(
        mutate_section_sentence(
            phase_evidence,
            "Workflow migration for worktree retirement",
            ("implementing agent used git worktree remove without force",),
            lambda _sentence: (
                "The implementing agent used `git worktree remove` with "
                "`--force`."
            ),
        ),
        "with `--force`.",
        "with `--force`.",
    )
    expect_rejected(
        "retirement/phase-evidence-claims-force-removal",
        lambda: recovery_controls.validate_worktree_retirement_phase_evidence(
            force_retirement_claimed
        ),
        "worktree retirement phase evidence lacks: implementing agent used "
        "git worktree remove without force",
    )
    cycle_3_started_early = mutate_section_sentence(
        phase_evidence,
        "Workflow migration for worktree retirement",
        ("project owner gives no project authority to start cycle 3",),
        lambda _sentence: (
            "The project owner gives project authority to start Cycle 3."
        ),
    )
    expect_rejected(
        "retirement/phase-evidence-starts-cycle-3-early",
        lambda: recovery_controls.validate_worktree_retirement_phase_evidence(
            cycle_3_started_early
        ),
        "worktree retirement phase evidence lacks: project owner gives no "
        "project authority to start cycle 3",
    )
    historical_cleanliness_overstated = mutate_section_sentence(
        phase_evidence,
        "Workflow migration for worktree retirement",
        ("it found no tracked change",),
        lambda _sentence: "It had tracked cleanliness.",
    )
    expect_rejected(
        "retirement/phase-evidence-overstates-historical-cleanliness",
        lambda: recovery_controls.validate_worktree_retirement_phase_evidence(
            historical_cleanliness_overstated
        ),
        "worktree retirement phase evidence overstates: it had tracked "
        "cleanliness",
    )
    retrospective_authority_phrase = "It gives no retrospective authority."
    if retrospective_authority_phrase not in phase_evidence:
        raise AssertionError("retrospective-authority fixture is stale")
    retrospective_authority_added = phase_evidence.replace(
        retrospective_authority_phrase,
        "This decision gives retrospective authority.",
        1,
    )
    expect_rejected(
        "retirement/phase-evidence-manufactures-retrospective-authority",
        lambda: recovery_controls.validate_worktree_retirement_phase_evidence(
            retrospective_authority_added
        ),
        "worktree retirement phase evidence overstates: this decision gives "
        "retrospective authority",
    )

    retirement_assurance_cases = (
        (
            "retirement/phase-evidence-loses-official-source-path",
            mutate_section_sentence(
                phase_evidence,
                "Workflow migration for worktree retirement",
                (
                    "asd ste100 issue 9 pdf stayed at the primary source path",
                ),
                lambda _sentence: "",
            ),
            "worktree retirement phase evidence lacks: asd ste100 issue 9 pdf "
            "stayed at the primary source path",
        ),
        (
            "retirement/phase-evidence-inverts-source-identity",
            mutate_section_sentence(
                phase_evidence,
                "Workflow migration for worktree retirement",
                ("pdf kept its source identity",),
                lambda _sentence: "The PDF lost its source identity.",
            ),
            "worktree retirement phase evidence lacks: pdf kept its source "
            "identity",
        ),
        (
            "retirement/phase-evidence-removes-author-review-duty",
            mutate_section_sentence(
                phase_evidence,
                "Workflow migration for worktree retirement",
                ("author completes the conformance review",),
                lambda _sentence: (
                    "The author does not complete the conformance review."
                ),
            ),
            "worktree retirement phase evidence lacks: author completes the "
            "conformance review",
        ),
        (
            "retirement/phase-evidence-weakens-full-applicability",
            mutate_section_sentence(
                phase_evidence,
                "Workflow migration for worktree retirement",
                (
                    "author reviews each logical unit with a material edit",
                    "all applicable rules 1 through 9",
                ),
                lambda _sentence: (
                    "The author reviews each logical unit with a material edit "
                    "against selected Issue 9 rules."
                ),
            ),
            "worktree retirement phase evidence lacks: author reviews each "
            "logical unit with a material edit against all applicable rules 1 "
            "through 9",
        ),
        (
            "retirement/phase-evidence-removes-official-pdf-duty",
            mutate_section_sentence(
                phase_evidence,
                "Workflow migration for worktree retirement",
                ("author uses the official pdf with sha 256",),
                lambda _sentence: "The author uses a local summary.",
            ),
            "worktree retirement phase evidence lacks: author uses the official "
            "pdf with sha 256",
        ),
        (
            "retirement/phase-evidence-loses-verified-source-sha",
            replace_all_in_section(
                phase_evidence,
                "Workflow migration for worktree retirement",
                "d1f4ea9e7cd6e46b47aa9057209f99e78c0e9cfc4e27a5b07895b05c1a166431",
                "0000000000000000000000000000000000000000000000000000000000000000",
            ),
            "worktree retirement evidence lacks identity: "
            "d1f4ea9e7cd6e46b47aa9057209f99e78c0e9cfc4e27a5b07895b05c1a166431",
        ),
    )
    for name, mutated, diagnostic in retirement_assurance_cases:
        expect_rejected(
            name,
            lambda value=mutated: (
                recovery_controls.validate_worktree_retirement_phase_evidence(
                    value
                )
            ),
            diagnostic,
        )

    accepted_recovery_state = replace_once(
        skills["ide"],
        "It is not\naccepted product state.",
        "It is accepted product state.",
    )
    accepted_skills = dict(skills)
    accepted_skills["ide"] = accepted_recovery_state
    expect_rejected(
        "recovery/recovery-worktree-made-accepted-product-state",
        lambda: recovery_controls.validate_visible_recovery_routing(
            workflows,
            accepted_skills,
        ),
        "ide recovery routing lacks: not accepted product state",
    )

    markdown = recovery_controls._load_tracked_markdown()
    competing = dict(markdown)
    context_path = ".agents/skills/tracktemplate-context-recovery/SKILL.md"
    competing[context_path] = (
        competing[context_path]
        + "\n## Git stash policy owner\n\n"
        + "This skill owns policy for planned Git recovery.\n"
    )
    expect_rejected(
        "recovery/skill-becomes-competing-policy-owner",
        lambda: recovery_controls.validate_recovery_policy_owner(competing),
        "competing recovery policy owner: " + context_path,
    )
    body_competing = dict(markdown)
    body_competing[context_path] = (
        body_competing[context_path]
        + "\n## Notes\n\n"
        + "This skill owns the policy for Git stash recovery.\n"
    )
    expect_rejected(
        "recovery/skill-body-becomes-competing-policy-owner",
        lambda: recovery_controls.validate_recovery_policy_owner(body_competing),
        "competing recovery policy owner: " + context_path,
    )

    learning = read("reference/LEARNING_FROM_EXPERIENCE.md")
    weakened_lfe = replace_once(
        learning,
        "Before a stash disposition, validate that unique content stays "
        "available. Then, get applicable authority.",
        "Dispose of each stash when the work is complete.",
    )
    expect_rejected(
        "recovery/lfe-reusable-rule-loses-loss-proof",
        lambda: recovery_controls.validate_recovery_lfe(weakened_lfe),
        "LFE-020 reusable rule lacks: before a stash disposition validate that "
        "unique content stays available",
    )
    purposeless_lfe = replace_once(
        learning,
        "If its recovery purpose or stash disposition is missing, do not give "
        "the recovery gate a complete result.",
        "If its stash disposition is missing, do not give the recovery gate a "
        "complete result.",
    )
    expect_rejected(
        "recovery/lfe-reusable-rule-loses-purpose",
        lambda: recovery_controls.validate_recovery_lfe(purposeless_lfe),
        "LFE-020 reusable rule lacks: if its recovery purpose or stash "
        "disposition is missing do not give the recovery gate a complete result",
    )
    unlinked_lfe = replace_once(
        learning,
        "[recovery evidence]"
        "(current/PHASE_EVIDENCE.md#visible-recovery-state-workflow-migration)",
        "recovery evidence",
    )
    expect_rejected(
        "recovery/lfe-loses-phase-evidence-link",
        lambda: recovery_controls.validate_recovery_lfe(unlinked_lfe),
        "LFE-020 lacks canonical link: current/PHASE_EVIDENCE.md"
        "#visible-recovery-state-workflow-migration",
    )
    lfe_020_row = table_row_containing(learning, "| LFE-020 /")
    contradictory_lfe = replace_once(
        learning,
        lfe_020_row,
        lfe_020_row.removesuffix(" |")
        + " A retained stash is resolved recovery state. |",
    )
    expect_rejected(
        "recovery/lfe-appends-resolved-stash-contradiction",
        lambda: recovery_controls.validate_recovery_lfe(contradictory_lfe),
        "LFE-020 contradicts visible recovery state: a retained stash is "
        "resolved recovery state",
    )
    lfe_021_row = table_row_containing(learning, "| LFE-021 /")
    weakened_retirement_lfe_row = replace_once(
        lfe_021_row,
        "Before worktree removal, make a local-state inventory.",
        "A clean merged worktree needs no local-state inventory.",
    )
    weakened_retirement_lfe = replace_once(
        learning,
        lfe_021_row,
        weakened_retirement_lfe_row,
    )
    expect_rejected(
        "retirement/lfe-loses-local-state-inventory",
        lambda: recovery_controls.validate_recovery_lfe(
            weakened_retirement_lfe
        ),
        "LFE-021 reusable rule lacks: before worktree removal make a local "
        "state inventory",
    )
    weakened_lfe_rule = mutate_section_sentence(
        learning,
        "Ledger rules",
        (
            "if a semantic control can prevent the same problem",
            "add the semantic control",
        ),
        lambda _sentence: (
            "If row length can prevent the same problem, examine row length."
        ),
    )
    expect_rejected(
        "lfe/application-loses-regression-question",
        lambda: recovery_controls.validate_recovery_lfe(
            weakened_lfe_rule
        ),
        "LFE rule lacks: if a semantic control can prevent the same problem "
        "add the semantic control",
    )


def validate_delegated_retirement_mutations() -> None:
    """Reject premature, widened or insufficiently preserved retirement."""
    documents = [
        read(path)
        for path in (
            "reference/RECOVERY_AND_BACKUP.md",
            "reference/ENGINEERING_POLICY.md",
            ".agents/skills/tracktemplate-continue/SKILL.md",
            "reference/AGENT_WORKFLOWS.md",
            "AGENTS.md",
        )
    ]
    owner = recovery_controls.DELEGATED_RETIREMENT_HEADING
    assessment = recovery_controls.CONTINUE_RETIREMENT_HEADING
    cases = (
        (
            0,
            owner,
            2,
            "activation-before-integration",
            "only after",
            "before",
            "activation",
        ),
        (
            0,
            owner,
            2,
            "draft-activates",
            "does not give this authority",
            "gives this authority",
            "activation",
        ),
        (
            0,
            owner,
            2,
            "wrong-accepted-ref",
            "refs/remotes/origin/main",
            "refs/heads/topic",
            "activation",
        ),
        (
            0,
            owner,
            2,
            "all-local-branches",
            "specified local branch that is no longer necessary",
            "local branches",
            "scope",
        ),
        (
            0,
            owner,
            2,
            "expansion-level-two",
            "A new authority or an increase to this authority stays Level 3",
            "A new authority or an increase to this authority is Level 2",
            "scope",
        ),
        (
            0,
            owner,
            2,
            "earlier-snapshot-suffices",
            "A previous snapshot does not prove",
            "A previous snapshot proves",
            "preservation",
        ),
        (
            0,
            owner,
            2,
            "snapshot-not-fresh",
            "new snapshot of the current registered worktrees",
            "previous snapshot of the current registered worktrees",
            "preservation",
        ),
        (
            0,
            owner,
            2,
            "restore-optional",
            "Complete the applicable [restore evidence]",
            "Do not require the [restore evidence]",
            "preservation",
        ),
        (
            0,
            owner,
            2,
            "independent-review-late",
            "Before removal, get independent review",
            "After removal, get independent review",
            "preservation",
        ),
        (
            0,
            owner,
            2,
            "decision-unspecified-targets",
            "only that worktree, that branch and those local actions",
            "any available targets and actions",
            "decision",
        ),
        (
            0,
            owner,
            2,
            "audit-grants-authority",
            "gives no removal authority",
            "gives removal authority",
            "decision",
        ),
        (
            0,
            owner,
            2,
            "primary-removable",
            "Keep the primary worktree",
            "Remove the primary worktree",
            "retention",
        ),
        (
            0,
            owner,
            2,
            "active-removable",
            "Keep active state, unique content",
            "Remove active state, unique content",
            "retention",
        ),
        (
            0,
            owner,
            2,
            "changed-identity-removable",
            "If an identity changed, keep the worktree and branch",
            "If an identity changed, remove the worktree and branch",
            "retention",
        ),
        (
            0,
            owner,
            2,
            "missing-evidence-removable",
            "missing or has a FAIL result",
            "complete and has a PASS result",
            "retention",
        ),
        (
            0,
            owner,
            2,
            "force-command",
            "without `--force`",
            "with `--force`",
            "commands",
        ),
        (
            0,
            owner,
            2,
            "branch-first",
            "After removal, make sure that Git no longer lists the worktree",
            "Before removal, remove the branch",
            "commands",
        ),
        (
            0,
            owner,
            2,
            "absent-proof-optional",
            "get its retained evidence of worktree retirement before branch removal",
            "use optional evidence of worktree retirement before branch removal",
            "commands",
        ),
        (
            0,
            owner,
            2,
            "branch-used-elsewhere",
            "Make sure again that no worktree",
            "Ignore whether any worktree",
            "commands",
        ),
        (
            0,
            owner,
            2,
            "remote-removal",
            "does not include branch deletion in another repository",
            "includes branch deletion in another repository",
            "prohibitions",
        ),
        (
            0,
            owner,
            2,
            "invoke-old-force-exception",
            "D-GOV-022 is not available",
            "D-GOV-022 is available",
            "prohibitions",
        ),
        (
            0,
            owner,
            2,
            "refusal-workaround",
            "Do not use a different removal procedure",
            "Use a different removal procedure",
            "prohibitions",
        ),
        (
            0,
            owner,
            2,
            "unrelated-targets",
            "examines only the previous PR's",
            "examines any PR's",
            "candidate",
        ),
        (
            0,
            owner,
            2,
            "sweep-targets",
            "must not examine other worktrees or branches for removal",
            "can examine other worktrees or branches for removal",
            "candidate",
        ),
        (
            0,
            owner,
            2,
            "absent-claimed-retired",
            "does not prove that this cycle removed it",
            "proves that this cycle removed it",
            "candidate",
        ),
        (
            0,
            owner,
            2,
            "current-live-retirement",
            "must not merge that draft or use",
            "can merge that draft and use",
            "draft limit",
        ),
        (
            1,
            "Level 2 — Behavioural",
            3,
            "classification-premature",
            "only after",
            "before",
            "Level 2",
        ),
        (
            1,
            "Level 3 — Authority or release",
            3,
            "blanket-destructive-delegation",
            "Level 2 applies only when every",
            "Level 2 applies without any",
            "Level 3",
        ),
        (
            1,
            "True gates and safety/risk panels",
            2,
            "gate-excludes-all-deletion",
            "does not include local worktree retirement that meets all",
            "does not include any destructive operation even without",
            "gate",
        ),
        (
            2,
            "Authority for one cycle",
            2,
            "continue-premature-authority",
            "only after protected `main` contains that",
            "before protected `main` contains that",
            "Continue authority",
        ),
        (
            2,
            "Examine and integrate the previous pull request",
            2,
            "continue-invents-target",
            "Do not invent a worktree or branch identity",
            "Invent a worktree or branch identity",
            "Continue integration",
        ),
        (
            2,
            "Examine and integrate the previous pull request",
            2,
            "merge-time-deletion",
            "Do not delete the branch",
            "Delete the branch",
            "Continue integration",
        ),
        (
            2,
            assessment,
            3,
            "continue-not-primary-safe",
            "Keep the primary worktree",
            "Remove the primary worktree",
            "Continue assessment",
        ),
        (
            2,
            assessment,
            3,
            "continue-missing-proof-removes",
            "If the accepted change or any necessary evidence is missing, keep the worktree and branch",
            "If the accepted change or any necessary evidence is missing, remove the worktree and branch",
            "Continue assessment",
        ),
        (
            2,
            assessment,
            3,
            "continue-refusal-force",
            "Do not use force removal. Do not delete a branch in another repository",
            "Use force removal. Delete a branch in another repository",
            "Continue assessment",
        ),
        (
            2,
            assessment,
            3,
            "continue-use-dgov022",
            "Do not invoke D-GOV-022",
            "Invoke D-GOV-022",
            "Continue assessment",
        ),
        (
            2,
            assessment,
            3,
            "continue-wider-owner",
            "Recovery owns the conditions",
            "Continue owns the conditions",
            "Continue assessment",
        ),
        (
            3,
            "Normal workflow order",
            2,
            "workflow-wider-target",
            "Examine only the previous PR's",
            "Examine any PR's",
            "workflow route",
        ),
        (
            4,
            "Repository and System Safety",
            2,
            "agents-premature",
            "Use this authority only after",
            "Use this authority before",
            "AGENTS route",
        ),
    )
    for index, heading, level, name, old, new, diagnostic in cases:
        changed = list(documents)
        section = recovery_controls.direct_section_content(
            changed[index],
            heading,
            level=level,
        )
        changed[index] = replace_once(
            changed[index],
            section,
            replace_once(section, old, new),
        )
        expect_rejected(
            "delegated-retirement/" + name,
            lambda value=changed: (
                recovery_controls.validate_delegated_post_merge_retirement(
                    *value
                )
            ),
            "delegated retirement " + diagnostic + " lacks:",
        )

    for old, new, diagnostic in (
        (
            "`git branch -d`", "`git branch -D`",
            "delegated retirement deletion command flags drifted",
        ),
        (
            "`git branch -d`", "`git branch d`",
            "delegated retirement deletion command flags drifted",
        ),
        (
            "`git worktree remove`", "`git worktree remove --force`",
            "delegated retirement commands lacks:",
        ),
    ):
        changed = list(documents)
        section = recovery_controls.direct_section_content(changed[0], owner)
        prefix = "Before " if old.startswith("`git branch") else "Use only "
        changed[0] = replace_once(
            changed[0], section,
            replace_once(section, prefix + old, prefix + new),
        )
        expect_rejected(
            "delegated-retirement/command-" + new.strip("`"),
            lambda value=changed: (
                recovery_controls.validate_delegated_post_merge_retirement(
                    *value
                )
            ),
            diagnostic,
        )

    for old, new in (
        ("`retained with reason`", "`retained`"),
        ("`absent/already retired`", "`retired`"),
        ("`assessment unavailable`", "`assessment unavailable`, `approved`"),
    ):
        changed = list(documents)
        section = recovery_controls.direct_section_content(changed[0], owner)
        changed[0] = replace_once(
            changed[0],
            section,
            replace_once(section, old, new),
        )
        expect_rejected(
            "delegated-retirement/disposition-" + old.strip("`"),
            lambda value=changed: (
                recovery_controls.validate_delegated_post_merge_retirement(
                    *value
                )
            ),
            "delegated retirement dispositions drifted",
        )

    changed = list(documents)
    section = recovery_controls.direct_section_content(
        changed[2],
        assessment,
        level=3,
    )
    block = "### " + assessment + section
    changed[2] = replace_once(changed[2], block, "")
    changed[2] = replace_once(
        changed[2],
        "## Align the operator workspace",
        block + "\n## Align the operator workspace",
    )
    expect_rejected(
        "delegated-retirement/assessment-before-integration",
        lambda: recovery_controls.validate_delegated_post_merge_retirement(
            *changed
        ),
        "delegated retirement Continue order drifted",
    )

    for index, heading, level in (
        (0, owner, 2),
        (2, assessment, 3),
    ):
        changed = list(documents)
        marker = "#" * level + " " + heading
        changed[index] = replace_once(
            changed[index],
            marker,
            marker + "\n\n" + "#" * (level + 1) + " Unrelated vocabulary",
        )
        expect_rejected(
            "delegated-retirement/controls-relocated-" + str(index),
            lambda value=changed: (
                recovery_controls.validate_delegated_post_merge_retirement(
                    *value
                )
            ),
            "delegated retirement "
            + ("activation" if index == 0 else "Continue assessment")
            + " lacks:",
        )


def validate_delegated_retirement_decision_mutations() -> None:
    """Reject a missing decision, enlarged authority or premature activation."""
    document = json.loads(read("reference/current/gate-decisions.json"))
    for name, transform in (
        ("missing", lambda rows: rows.pop(5)),
        ("extra", lambda rows: rows.append(copy.deepcopy(rows[5]))),
    ):
        changed = copy.deepcopy(document)
        transform(changed["decisions"])
        expect_rejected(
            "delegated-retirement/decision-" + name,
            lambda value=changed: progress._validate_current_decision_register(value),
            "current decision chain incomplete or widened",
        )
    for field, value, diagnostic in (
        ("id", "D-GOV-025", "identity, status or panel routing drifted"),
        (
            "decided_on",
            "2026-10-12",
            "identity, status or panel routing drifted",
        ),
        ("status", "Proposed", "identity, status or panel routing drifted"),
        (
            "evidence",
            "unrelated.md",
            "identity, status or panel routing drifted",
        ),
        ("panel_record", None, "identity, status or panel routing drifted"),
        (
            "panel_required_under_current_policy",
            False,
            "identity, status or panel routing drifted",
        ),
        (
            "authority",
            "Codex may delete any worktree.",
            "exact owner authority drifted",
        ),
    ):
        changed = copy.deepcopy(document)
        changed["decisions"][5][field] = value
        expect_rejected(
            "delegated-retirement/record-" + field,
            lambda value=changed: progress._validate_current_decision_register(value),
            "D-GOV-024 " + diagnostic,
        )
    for field, name, old, new in (
        ("decision", "only after", "only after", "before"),
        ("decision", "authority remains Level 3", "authority stays Level 3", "authority becomes Level 2"),
        (
            "exclusions",
            "evidence retains the target",
            "If necessary evidence is missing or has a FAIL result, keep the worktree and branch",
            "If necessary evidence is missing or has a FAIL result, remove the worktree and branch",
        ),
        ("exclusions", "D-GOV-022 is not available", "D-GOV-022 is not available", "D-GOV-022 is available"),
        ("exclusions", "Do not merge the new draft", "Do not merge the new draft", "Merge the new draft"),
        ("exclusions", "five exits Pending", "five exits Pending", "six exits accepted"),
    ):
        changed = copy.deepcopy(document)
        record = changed["decisions"][5]
        record[field] = replace_once(record[field], old, new)
        expect_rejected(
            "delegated-retirement/record-" + name,
            lambda value=changed: progress._validate_current_decision_register(value),
            "D-GOV-024 " + field + " boundary drifted:",
        )
    evidence = read("reference/current/PHASE_EVIDENCE.md")
    panel = progress.direct_section_content(
        evidence,
        "D-GOV-024 local retirement authority panel — 2026-10-13",
    )
    for old, new, diagnostic in (
        (
            "The change accepts no retirement target",
            "The change accepts all retirement targets",
            "panel boundary drifted:",
        ),
        (
            "They give no evidence that a retirement target is ready",
            "They prove every retirement target is ready",
            "panel boundary drifted:",
        ),
        (
            "D-GOV-022 is not available",
            "D-GOV-022 is available",
            "panel boundary drifted:",
        ),
        (
            "This task must not merge the new draft",
            "This task can merge the new draft",
            "panel boundary drifted:",
        ),
        (
            "> Once accepted and integrated,",
            "> Before acceptance and integration,",
            "exact panel authority drifted or was relocated",
        ),
    ):
        changed = replace_once(evidence, panel, replace_once(panel, old, new))
        expect_rejected(
            "delegated-retirement/panel-" + old,
            lambda value=changed: progress._validate_dgov024_panel(value),
            "D-GOV-024 " + diagnostic,
        )


def validate_selected_set_policy_mutations() -> None:
    """Reject widened selected policy and weakened confirmation guarantees."""
    document = json.loads(read("reference/current/gate-decisions.json"))
    original = document["decisions"][6]
    changed = copy.deepcopy(document)
    changed["decisions"].pop(6)
    expect_rejected(
        "selected-set-policy/decision-missing",
        lambda: progress._validate_current_decision_register(changed),
        "current decision chain incomplete or widened",
    )
    for field, value, diagnostic in (
        ("id", "D-P9-015", "identity, status or panel routing drifted"),
        ("decided_on", "2026-10-12", "identity, status or panel routing drifted"),
        ("status", "Proposed", "identity, status or panel routing drifted"),
        ("evidence", "other.md", "identity, status or panel routing drifted"),
        ("panel_record", None, "identity, status or panel routing drifted"),
        ("panel_required_under_current_policy", False,
         "identity, status or panel routing drifted"),
        ("authority", "Accept all exports", "exact owner authority drifted"),
    ):
        record = copy.deepcopy(original)
        record[field] = value
        expect_rejected(
            "selected-set-policy/record-" + field,
            lambda value=record: progress._validate_dp9_014_decision(
                value, set(original),
            ),
            "D-P9-014 " + diagnostic,
        )
    for field, name, old, new in (
        ("decision", "replacement", "without replacement", "with replacement"),
        ("decision", "csv-required", "CSV stays optional", "CSV is mandatory"),
        ("decision", "confirmed-request", "keep the data and output paths that the operator accepted",
         "replace the data and output paths that the operator accepted"),
        ("exclusions", "host-widened", "only the existing Linux ext4 host",
         "every host"),
        ("exclusions", "durability", "Claim no assurance that files stay",
         "Guarantee that files stay"),
        ("exclusions", "restart", "Claim no recovery", "Guarantee recovery"),
        ("exclusions", "core-policy", "Core Generate policy", "changed Core policy"),
        ("exclusions", "exit-accepted", "Accept no phase exit", "Accept every phase exit"),
        ("exclusions", "phase-count", "Open at 1/6", "Complete at 6/6"),
        ("exclusions", "register", "113-entry register", "112-entry register"),
        ("exclusions", "risk-duties", "all 24 risk duties", "no risk duties"),
        ("exclusions", "output-cleared", "private-development", "project-cleared"),
        ("exclusions", "merge", "Do not merge", "Merge now"),
    ):
        record = copy.deepcopy(original)
        record[field] = replace_once(record[field], old, new)
        expect_rejected(
            "selected-set-policy/record-" + name,
            lambda value=record: progress._validate_dp9_014_decision(
                value, set(original),
            ),
            "D-P9-014 " + field + " boundary drifted:",
        )
    evidence = read("reference/current/PHASE_EVIDENCE.md")
    architecture = read("reference/ARCHITECTURE.md")
    panel = progress.direct_section_content(
        evidence, "D-P9-014 selected export policy panel — 2026-10-13",
    )
    for name, old, new, diagnostic in (
        ("authority", "> As project owner, I approve the Level 3 selected-export",
         "> Agent approval:",
         "exact panel authority drifted or was relocated"),
        ("exit", "It accepts no phase exit", "It accepts Exit 9B-5",
         "panel boundary drifted:"),
        ("risks", "No risk closes", "All risks close",
         "panel boundary drifted:"),
        ("core", "D-P9-013 continues to own Core Generate",
         "D-P9-014 replaces Core Generate authority", "panel boundary drifted:"),
        ("merge", "Do not merge or start another outcome",
         "Merge and start another outcome", "panel boundary drifted:"),
        ("contract-link", "../contracts/selected-export-set.md",
         "../contracts/core-layout-export-set.md", "panel owner route drifted"),
    ):
        mutated = replace_once(evidence, panel, replace_once(panel, old, new))
        expect_rejected(
            "selected-set-policy/panel-" + name,
            lambda value=mutated: progress._validate_dp9_014_policy(
                value, architecture,
            ),
            "D-P9-014 " + diagnostic,
        )
    section = progress.direct_section_content(
        architecture, "D-P9-014 selected full output set", level=4,
    )
    for name, old, new in (
        ("replacement", "must not replace an existing path",
         "can replace an existing path"),
        ("fallback", "It must not write final files one at a time",
         "It can write final files one at a time"),
        ("confirmed-scope", "must not silently prepare a different set",
         "can silently prepare a different set"),
        ("csv", "CSV stays optional", "CSV is mandatory"),
        ("parent-preference", "saved preference keeps the directory",
         "saved preference changes the directory"),
        ("late-result", "preserve completed files, counts and paths",
         "erase completed files, counts and paths"),
        ("uncertain-cleanup", "whose ownership is unknown",
         "whose ownership is known"),
        ("retained-route", "stay available to compare results",
         "are removed without comparison"),
        ("host", "qualified Linux ext4 host", "every filesystem"),
        ("restart", "They add no recovery", "It guarantees recovery"),
    ):
        mutated = replace_once(
            architecture, section, replace_once(section, old, new),
        )
        expect_rejected(
            "selected-set-policy/architecture-" + name,
            lambda value=mutated: progress._validate_dp9_014_policy(
                evidence, value,
            ),
            "D-P9-014 architecture boundary drifted:",
        )
    contract = json.loads(read("reference/contracts/selected-export-set.json"))
    for section_name, field, value in (
        ("plan", "input_mutation", True),
        ("plan", "child_name", "Existing_Output"),
        ("confirmation", "replacement_enabled", True),
        ("confirmation", "parent_preference_retained", False),
        ("confirmation", "changed_request", "silently execute new request"),
        ("confirmation", "compared", ["output paths only"]),
        ("composition", "retained_default_atomic", True),
        ("composition", "persistence_field_change", True),
        ("file_operations", "fallback", True),
        ("host_scope", "filesystem", "any"),
        ("csv", "required", True),
        ("result", "published", "zero completed files after late error"),
        ("result", "uncertain", "delete uncertain output"),
        ("result", "open_folder", "parent directory"),
    ):
        mutated = copy.deepcopy(contract)
        mutated[section_name][field] = value
        expect_rejected(
            "selected-set-policy/contract-" + section_name + "-" + field,
            lambda value=mutated: progress._validate_dp9_014_contract(value),
            "D-P9-014 selected contract boundary drifted",
        )


def validate_agents_mutations() -> None:
    """Reject every removed or abstracted explicit AGENTS safeguard."""
    agents = read("AGENTS.md")
    change_item = list_item_containing(agents, "Do not silently change")
    terminology_item = list_item_containing(agents, "ordinary track")
    safeguard_diagnostic = (
        "AGENTS lost or weakened an explicit no-silent-change safeguard"
    )
    terminology_diagnostic = (
        "AGENTS lost or weakened its explicit terminology-surface boundary"
    )

    for safeguard in (
        "stable identities",
        "stored properties",
        "visibility",
        "transactions",
        "rollback",
        "cache invalidation",
    ):
        expect_rejected(
            "agents/deleted-" + safeguard.replace(" ", "-"),
            lambda value=replace_once(agents, safeguard, ""): (
                agent_guidance.validate_explicit_agent_safeguards(value)
            ),
            safeguard_diagnostic,
        )

    weakenings = {
        "stable identities": "identities",
        "stored properties": "lifecycle state",
        "visibility": "presentation lifecycle",
        "transactions": "lifecycle operations",
        "rollback": "recovery lifecycle",
        "cache invalidation": "cache lifecycle",
    }
    for safeguard, abstraction in weakenings.items():
        expect_rejected(
            "agents/weakened-" + safeguard.replace(" ", "-"),
            lambda old=safeguard, new=abstraction: (
                agent_guidance.validate_explicit_agent_safeguards(
                    replace_once(agents, old, new)
                )
            ),
            safeguard_diagnostic,
            protection=(
                "agents/stored-properties-explicit"
                if safeguard == "stored properties"
                else None
            ),
        )

    for surface in ("prose", "UI", "schemas", "APIs"):
        mutated_item = replace_once(terminology_item, surface, "")
        expect_rejected(
            "agents/deleted-terminology-surface-" + surface.lower(),
            lambda value=replace_once(agents, terminology_item, mutated_item): (
                agent_guidance.validate_explicit_agent_safeguards(value)
            ),
            terminology_diagnostic,
        )

    cases = (
        (
            "agents/semantic-inversion",
            replace_once(
                agents,
                "Do not silently change",
                "Agents may silently change",
            ),
            safeguard_diagnostic,
        ),
        (
            "agents/authority-substitution",
            replace_once(agents, "stored properties", "lifecycle"),
            safeguard_diagnostic,
        ),
        (
            "agents/unrelated-relocation",
            (
                replace_once(agents, change_item, "- Protect lifecycle behaviour.")
                + "\n\n## Unrelated notes\n\n"
                + change_item
                + "\n"
            ),
            safeguard_diagnostic,
        ),
        (
            "agents/terminology-unrelated-relocation",
            (
                replace_once(
                    agents,
                    terminology_item,
                    "- Follow the accepted terminology owner.",
                )
                + "\n\n## Unrelated terminology examples\n\n"
                + terminology_item
                + "\n"
            ),
            terminology_diagnostic,
        ),
    )
    for name, mutated, diagnostic in cases:
        expect_rejected(
            name,
            lambda value=mutated: (
                agent_guidance.validate_explicit_agent_safeguards(value)
            ),
            diagnostic,
            protection=(
                "agents/stored-properties-explicit"
                if name == "agents/authority-substitution"
                else None
            ),
        )

    nested_safeguards = replace_once(
        agents,
        change_item,
        "### Unrelated safeguard vocabulary\n\n" + change_item,
    )
    expect_rejected(
        "agents/safeguards-in-unrelated-nested-section",
        lambda: agent_guidance.validate_explicit_agent_safeguards(
            nested_safeguards
        ),
        safeguard_diagnostic,
    )


def validate_chief_mutations() -> None:
    """Reject highest-value wording without a comparative rationale."""
    chief = read(".agents/skills/tracktemplate-chief-of-staff/SKILL.md")
    workflows = read("reference/AGENT_WORKFLOWS.md")
    explanation = paragraph_containing(chief, "The brief must compare")
    field = list_item_containing(
        chief,
        "Why this outranks maintenance alternatives",
    )
    rationale_diagnostic = "Chief of Staff lost its comparative-rationale rule"
    field_diagnostic = (
        "Chief of Staff brief lost its comparative-priority assignment field"
    )
    cases = (
        (
            "chief/deleted-comparative-field",
            replace_once(chief, field + "\n", ""),
            workflows,
            field_diagnostic,
        ),
        (
            "chief/semantic-inversion",
            replace_once(
                chief,
                "without that comparative rationale is insufficient",
                "without that comparative rationale is sufficient",
            ),
            workflows,
            rationale_diagnostic,
        ),
        (
            "chief/unrelated-priority-substitution",
            replace_once(
                chief,
                "Why this outranks maintenance alternatives",
                "Why this item has general priority",
            ),
            workflows,
            field_diagnostic,
        ),
        (
            "chief/highest-value-without-comparison",
            replace_once(
                replace_once(chief, explanation, ""),
                field + "\n",
                "",
            ),
            workflows,
            rationale_diagnostic,
        ),
        (
            "chief/unrelated-relocation",
            (
                replace_once(
                    replace_once(chief, explanation, ""),
                    field + "\n",
                    "",
                )
                + "\n\n## Unrelated priority vocabulary\n\n"
                + explanation
                + "\n\n"
                + field
                + "\n"
            ),
            workflows,
            rationale_diagnostic,
        ),
    )
    for name, mutated_chief, mutated_workflows, diagnostic in cases:
        expect_rejected(
            name,
            lambda skill=mutated_chief, flow=mutated_workflows: (
                agent_guidance.validate_chief_comparative_priority(skill, flow)
            ),
            diagnostic,
        )

    nested_comparison = replace_once(chief, field + "\n", "")
    nested_comparison = replace_once(
        nested_comparison,
        explanation,
        "### Unrelated priority vocabulary\n\n"
        + explanation
        + "\n\n"
        + field,
    )
    expect_rejected(
        "chief/comparative-contract-in-unrelated-nested-section",
        lambda: agent_guidance.validate_chief_comparative_priority(
            nested_comparison,
            workflows,
        ),
        rationale_diagnostic,
    )

    workflow_mutation = replace_once(
        workflows,
        "It compares selected work with credible authorised\nalternatives. "
        "These can include maintenance, evidence, and risk-reduction\nwork.",
        "selects an item labelled highest-value;",
    )
    expect_rejected(
        "chief/workflow-comparison-deleted",
        lambda: agent_guidance.validate_chief_comparative_priority(
            chief,
            workflow_mutation,
        ),
        "AGENT_WORKFLOWS lost the comparative-priority contract",
    )

    workflow_paragraph = paragraph_containing(
        workflows,
        "vision-informed programme orchestrator",
    )
    polarity_diagnostic = (
        "Chief of Staff comparative priority became optional or unnecessary"
    )
    contradictory_sentences = (
        (
            "chief/workflow-comparison-explicitly-optional",
            "Nevertheless, comparison is optional.",
        ),
        (
            "chief/workflow-comparison-may-be-omitted",
            "Comparison may be omitted.",
        ),
        (
            "chief/workflow-highest-value-declared-sufficient",
            "Highest value is sufficient.",
        ),
        (
            "chief/workflow-alternatives-need-not-be-considered",
            "Alternatives need not be considered.",
        ),
    )
    for name, sentence in contradictory_sentences:
        contradictory_workflow = replace_once(
            workflows,
            workflow_paragraph,
            workflow_paragraph + " " + sentence,
        )
        expect_rejected(
            name,
            lambda value=contradictory_workflow: (
                agent_guidance.validate_chief_comparative_priority(chief, value)
            ),
            polarity_diagnostic,
            protection="chief/contradictory-comparison-polarity",
        )


def validate_ontology_mutation() -> None:
    """Reject omission of Product Vision from JSON-LD authority."""
    document = ontology.load_json(ontology.ONTOLOGY_PATH)
    graph = document["@graph"]
    header = next(node for node in graph if node.get("@id") == ontology.ONTOLOGY_ID)
    mutated = copy.deepcopy(header)
    mutated["rdfs:isDefinedBy"] = [
        value
        for value in mutated["rdfs:isDefinedBy"]
        if value.get("@id") != ontology.EXPECTED_AUTHORITY_IDS[0]
    ]
    expect_rejected(
        "ontology/product-vision-authority-omitted",
        lambda: ontology.validate_ontology_authorities(mutated),
        "ontology authority relationship drifted or omitted Product Vision",
    )


def validate_hosted_policy_acceptance_mutations() -> None:
    """Reject lost acceptance and invented execution or transfer authority."""
    document = json.loads(read("reference/current/gate-decisions.json"))
    records = [
        item for item in document["decisions"]
        if item.get("id") == "D-GOV-026"
    ]
    assert len(records) == 1, "Expected exactly one D-GOV-026 decision"
    record = records[0]
    for name, field, value, diagnostic in (
        ("status", "status", "Proposed", "owner authority drifted"),
        ("decided_on", "decided_on", None, "owner authority drifted"),
        ("panel_required_under_current_policy", "panel_required_under_current_policy", False, "owner authority drifted"),
        ("authority", "authority", "Unlimited local execution.", "accepted boundary drifted"),
        ("decision", "decision", "Use local fallback.", "accepted boundary drifted"),
        ("exclusions", "exclusions", "No limits remain.", "accepted boundary drifted"),
        ("preparation-only", "authority", record["authority"].split(
            "\n\nOwner acceptance — 2026-10-30:",
        )[0], "accepted boundary drifted"),
        ("unapproved-l1-dispatch", "exclusions", record["exclusions"].replace(
            "gives no separate authority",
            "gives separate authority",
        ), "accepted boundary drifted"),
    ):
        changed = copy.deepcopy(record)
        changed[field] = value
        expect_rejected(
            "hosted-policy/acceptance-" + name,
            lambda item=changed: progress._validate_dgov026_decision(
                item, set(record),
            ),
            diagnostic,
        )


def validate_to_research_publication_mutations() -> None:
    """Keep the exact research approval separate from production clearance."""
    document = json.loads(read("reference/current/gate-decisions.json"))
    progress._validate_current_decision_register(document)
    record = document["decisions"][14]
    evidence = read("reference/current/PHASE_EVIDENCE.md")
    progress._validate_dp9_020_publication(evidence, record)
    plan = read("reference/PROJECT_PLAN.md")
    row = next(line for line in plan.splitlines()
               if line.startswith("| D-P9-020 |"))
    for name, changed_plan in (
        ("wider-dashboard", plan.replace(row, row + " All production accepted.")),
        ("duplicate-dashboard", plan.replace(row, row + "\n" + row)),
    ):
        expect_rejected(
            "to-research-publication/" + name,
            lambda item=changed_plan: progress._validate_plan_shape(item),
            "authorised added dashboard row drifted: D-P9-020",
        )
    for name, field, value in (
        ("unaccepted", "status", "Proposed"),
        ("missing-panel", "panel_required_under_current_policy", False),
        ("wrong-date", "decided_on", "2026-11-01"),
        ("wider-authority", "authority", "Publish all chair packages."),
        ("changed-source", "decision", record["decision"].replace(
            "934827", "934828",
        )),
        ("production-clearance", "exclusions", "All production is accepted."),
    ):
        changed = copy.deepcopy(document)
        changed["decisions"][14][field] = value
        expect_rejected(
            "to-research-publication/" + name,
            lambda item=changed: progress._validate_current_decision_register(item),
            "D-P9-020",
        )
    for name, changed in (
        ("missing-decision", document["decisions"][:14]
         + document["decisions"][15:]),
        ("duplicate-decision", [*document["decisions"], record]),
    ):
        altered = copy.deepcopy(document)
        altered["decisions"] = changed
        expect_rejected(
            "to-research-publication/" + name,
            lambda item=altered: progress._validate_current_decision_register(item),
            "decision chain incomplete or widened",
        )
    altered = copy.deepcopy(document)
    altered["decisions"][13]["decision"] = "All B/C inputs are qualified."
    expect_rejected(
        "to-research-publication/prior-bc-authority",
        lambda: progress._validate_current_decision_register(altered),
        "D-P9-019",
    )
    changed_evidence = evidence.replace(
        "Its `MANIFEST.json` SHA-256 is `3686206f",
        "Its `MANIFEST.json` SHA-256 is `4686206f", 1,
    )
    assert changed_evidence != evidence
    expect_rejected(
        "to-research-publication/changed-panel-source",
        lambda: progress._validate_dp9_020_publication(
            changed_evidence, record,
        ),
        "D-P9-020",
    )


def validate_to_crossing_qualification_mutations() -> None:
    """Reject widened handling and qualification of the four assemblies."""
    document = json.loads(read("reference/current/gate-decisions.json"))
    progress._validate_current_decision_register(document)
    record = document["decisions"][15]
    evidence = read("reference/current/PHASE_EVIDENCE.md")
    progress._validate_dp9_021_qualification(evidence, record)
    for name, field, value in (
        ("unaccepted", "status", "Proposed"),
        ("wrong-date", "decided_on", "2026-11-12"),
        ("missing-panel", "panel_required_under_current_policy", False),
        ("wrong-evidence", "evidence", record["panel_record"] + "-other"),
        ("wrong-panel", "panel_record", record["evidence"] + "-other"),
        ("wider-owner-answer", "authority", replace_once(
            record["authority"], "Approve exact reviewed handling scope",
            "Approve all handling scopes",
        )),
        ("changed-owner-receipt", "authority", replace_once(
            record["authority"], "2b292f0b", "3b292f0b",
        )),
        ("changed-manifest", "decision", replace_once(
            record["decision"], "303135d7", "403135d7",
        )),
        ("changed-scope", "decision", replace_once(
            record["decision"], "981f1e0d", "881f1e0d",
        )),
        ("wider-files", "decision", replace_once(
            record["decision"], "55-file set", "56-file set",
        )),
        ("lost-source-obligation", "decision", replace_once(
            record["decision"],
            "The 30-day diagnostic period does not end the source obligation.",
            "The source obligation ends after 30 days.",
        )),
        ("production-acceptance", "exclusions", replace_once(
            record["exclusions"], "No physical-fit, production,",
            "Accept physical-fit, production,",
        )),
        ("phase-acceptance", "exclusions", replace_once(
            record["exclusions"], "Phase 9B stays Open at 3/6.",
            "Phase 9B is complete at 6/6.",
        )),
        ("restore-acceptance", "exclusions", replace_once(
            record["exclusions"], "PR-13 stays open and overdue.",
            "PR-13 is closed;",
        )),
    ):
        altered = copy.deepcopy(document)
        altered["decisions"][15][field] = value
        expect_rejected(
            "to-crossing-qualification/" + name,
            lambda item=altered: progress._validate_current_decision_register(item),
            "D-P9-021",
        )
    for name, records in (
        ("missing-decision", document["decisions"][:15]
         + document["decisions"][16:]),
        ("duplicate-decision", [*document["decisions"], record]),
    ):
        altered = copy.deepcopy(document)
        altered["decisions"] = records
        expect_rejected(
            "to-crossing-qualification/" + name,
            lambda item=altered: progress._validate_current_decision_register(item),
            "decision chain incomplete or widened",
        )
    plan = read("reference/PROJECT_PLAN.md")
    row = next(line for line in plan.splitlines()
               if line.startswith("| D-P9-021 |"))
    for name, changed in (
        ("wider-dashboard", row + " All production accepted."),
        ("duplicate-dashboard", row + "\n" + row),
    ):
        changed_plan = replace_once(plan, row, changed)
        expect_rejected(
            "to-crossing-qualification/" + name,
            lambda item=changed_plan: progress._validate_plan_shape(item),
            "authorised added dashboard row drifted: D-P9-021",
        )
    heading = "D-P9-021 Four-assembly handling and test results — 2026-11-13"
    panel = progress._section(evidence, heading)
    anchor = '<a id="to-crossing-qualification-panel"></a>'
    for name, old, new in (
        ("missing-anchor", anchor, ""),
        ("duplicate-anchor", anchor, anchor + "\n" + anchor),
        ("changed-native-run", "actions/runs/43369380474",
         "actions/runs/43369380475"),
        ("changed-gui-run", "actions/runs/43373643528",
         "actions/runs/43373643529"),
        ("inflated-component-count", "135 components compared",
         "270 components compared"),
        ("retrospective-failure-pass", "earlier readiness failures with their `FAIL` results",
         "earlier readiness failures are now `PASS`"),
        ("invented-source-coverage", "represent 126 of 168 source positions",
         "represent 168 of 168 source positions"),
        ("bb-acceptance", "whole `BB` assembly stays Pending",
         "whole `BB` assembly is accepted"),
        ("panel-phase-acceptance", "Exits 9B-1, 9B-3 and 9B-6 stay `Pending`",
         "Exits 9B-1, 9B-3 and 9B-6 are accepted"),
    ):
        changed_panel = replace_once(panel, old, new)
        changed_evidence = replace_once(evidence, panel, changed_panel)
        expect_rejected(
            "to-crossing-qualification/" + name,
            lambda item=changed_evidence: (
                progress._validate_dp9_021_qualification(item, record)
            ),
            "D-P9-021",
        )


def validate_to_zy_handling_mutations() -> None:
    """Reject broader ZY handling or invented construction acceptance."""
    document = json.loads(read("reference/current/gate-decisions.json"))
    progress._validate_current_decision_register(document)
    record = document["decisions"][16]
    evidence = read("reference/current/PHASE_EVIDENCE.md")
    progress._validate_dp9_022_handling(evidence, record)
    for name, field, value in (
        ("unaccepted", "status", "Proposed"),
        ("wrong-date", "decided_on", "2026-11-12"),
        ("missing-panel", "panel_required_under_current_policy", False),
        ("wrong-evidence", "evidence", record["panel_record"] + "-other"),
        ("wrong-panel", "panel_record", record["evidence"] + "-other"),
        ("wider-owner-answer", "authority", replace_once(
            record["authority"], "exact reviewed ZY handling extension",
            "unrestricted ZY handling extension",
        )),
        ("changed-owner-receipt", "authority", replace_once(
            record["authority"], "00e91e60", "10e91e60",
        )),
        ("changed-manifest", "decision", replace_once(
            record["decision"], "3ff85154", "4ff85154",
        )),
        ("wider-inputs", "decision", replace_once(
            record["decision"], "71 known inputs", "72 known inputs",
        )),
        ("admission-without-review", "decision", replace_once(
            record["decision"], "measure it and get an independent review",
            "admit it without measurement or independent review",
        )),
        ("successful-raw-output", "exclusions", replace_once(
            record["exclusions"], "Do not publish raw face files from PASS",
            "Publish raw face files from PASS",
        )),
        ("wider-total-deadline", "exclusions", replace_once(
            record["exclusions"], "one total 7200-second deadline",
            "a separate 7200-second deadline per subprocess",
        )),
        ("phase-acceptance", "exclusions", replace_once(
            record["exclusions"], "Phase 9B stays Open at 3/6.",
            "Phase 9B is complete at 6/6.",
        )),
    ):
        altered = copy.deepcopy(document)
        altered["decisions"][16][field] = value
        expect_rejected(
            "to-zy-handling/" + name,
            lambda item=altered: progress._validate_current_decision_register(item),
            "D-P9-022",
        )
    for name, records in (
        ("missing-decision", document["decisions"][:16] + document["decisions"][17:]),
        ("duplicate-decision", [*document["decisions"], record]),
    ):
        altered = copy.deepcopy(document)
        altered["decisions"] = records
        expect_rejected(
            "to-zy-handling/" + name,
            lambda item=altered: progress._validate_current_decision_register(item),
            "decision chain incomplete or widened",
        )
    plan = read("reference/PROJECT_PLAN.md")
    row = next(line for line in plan.splitlines()
               if line.startswith("| D-P9-022 |"))
    for name, changed in (
        ("missing-dashboard", ""),
        ("wider-dashboard", row + " All production accepted."),
        ("duplicate-dashboard", row + "\n" + row),
    ):
        changed_plan = replace_once(plan, row, changed)
        expect_rejected(
            "to-zy-handling/" + name,
            lambda item=changed_plan: progress._validate_plan_shape(item),
            "authorised added dashboard row drifted: D-P9-022",
        )
    panel = progress._section(evidence, "D-P9-022 ZY handling — 2026-11-13")
    anchor = '<a id="to-zy-handling-panel"></a>'
    for name, old, new in (
        ("missing-anchor", anchor, ""),
        ("duplicate-anchor", anchor, anchor + "\n" + anchor),
        ("wider-memory", "4096 MiB, CPU 100%", "8192 MiB, CPU 100%"),
        ("wider-readiness", "Checks before this work: 90 seconds.",
         "Checks before this work: 900 seconds."),
        ("reset-deadline", "Each subprocess gets only the remaining time.",
         "Each subprocess gets a new 7200-second deadline."),
        ("wider-gui-output", "five full-test images", "six full-test images"),
        ("wider-failure-output", "Only the first such request's original",
         "Every request's original"),
        ("lost-source-obligation",
         "The source obligation does not end after 30 days.",
         "The source obligation ends after 30 days."),
        ("invented-source-coverage",
         "This decision does not increase the total to 128",
         "This decision increases the total to 128"),
        ("invented-qualification",
         "Native tests and GUI tests for this scope also stay `Pending`.",
         "Native tests and GUI tests for this scope are accepted."),
    ):
        changed_panel = replace_once(panel, old, new)
        changed_evidence = replace_once(evidence, panel, changed_panel)
        expect_rejected(
            "to-zy-handling/" + name,
            lambda item=changed_evidence: (
                progress._validate_dp9_022_handling(item, record)
            ),
            "D-P9-022",
        )


def validate_to_zy_runtime_readiness_mutations() -> None:
    """Reject broader replacement runtime use and premature ZY execution."""
    document = json.loads(read("reference/current/gate-decisions.json"))
    progress._validate_current_decision_register(document)
    record = document["decisions"][17]
    for name, field, old, new in (
        ("wider-runtime-authority", "decision", "for ZY on GitHub only",
         "for all TrackTemplate workloads"),
        ("changed-runtime-build", "decision", "b7e0947f142c4e26",
         "a7e0947f142c4e26"),
        ("extra-attempt", "exclusions", "no authority to repeat the check",
         "authority to repeat the check once"),
    ):
        altered = copy.deepcopy(document)
        altered["decisions"][17][field] = replace_once(record[field], old, new)
        expect_rejected(
            "to-zy-runtime-readiness/" + name,
            lambda item=altered: progress._validate_current_decision_register(item),
            "D-P9-030",
        )
    evidence = read("reference/current/PHASE_EVIDENCE.md")
    progress._validate_dp9_030_readiness(evidence, record)
    for name, old, new in (
        ("construction-allowed", "Stop after the reviewer verifies the result and the copy.",
         "Construct one model after readiness."),
        ("lost-preservation", "Verify the files that GitHub Actions keeps for 30 days.",
         "Remove the Actions artifacts after the check."),
    ):
        changed = replace_once(evidence, old, new)
        expect_rejected(
            "to-zy-runtime-readiness/" + name,
            lambda item=changed: progress._validate_dp9_030_readiness(
                item, record
            ),
            "D-P9-030",
        )
    plan = read("reference/PROJECT_PLAN.md")
    row = next(line for line in plan.splitlines()
               if line.startswith("| D-P9-030 |"))
    expect_rejected(
        "to-zy-runtime-readiness/wider-dashboard",
        lambda: progress._validate_plan_shape(
            replace_once(plan, row, row + " Permit construction.")
        ),
        "authorised added dashboard row drifted: D-P9-030",
    )


def validate_to_zy_construction_mutations() -> None:
    """Reject drift in the one-run ZY construction authority."""
    document = json.loads(read("reference/current/gate-decisions.json"))
    progress._validate_current_decision_register(document)
    record = document["decisions"][18]
    altered = copy.deepcopy(document)
    altered["decisions"][18]["decision"] = replace_once(
        record["decision"], "46195550960", "46195550961",
    )
    expect_rejected(
        "to-zy-construction/different-readiness-run",
        lambda: progress._validate_current_decision_register(altered),
        "D-P9-031",
    )
    evidence = read("reference/current/PHASE_EVIDENCE.md")
    progress._validate_dp9_031_construction(evidence, record)
    expect_rejected(
        "to-zy-construction/different-compiler-artifact",
        lambda: progress._validate_dp9_031_construction(
            replace_once(evidence, "15283268276", "15283268277"), record,
        ),
        "D-P9-031",
    )


def validate_phase9b_exit6_routes() -> None:
    """Reject valid links that deliver the reader to another decision."""
    evidence = read("reference/current/PHASE_EVIDENCE.md")
    plan = read("reference/PROJECT_PLAN.md")
    document = json.loads(read("reference/current/gate-decisions.json"))
    decisions = {record["id"]: record for record in document["decisions"]}
    unrelated_heading = "## Core Generate DXF workflow check\n"

    for decision, anchor_id, validate in (
        ("D-P9-036", "transition-performance-budget-panel",
         progress._validate_dp9_036_transition_budgets),
        ("D-P9-037", "phase-9b-exit-6-acceptance-panel",
         progress._validate_dp9_037_exit6_acceptance),
    ):
        anchor = f'<a id="{anchor_id}"></a>\n\n'
        relocated = replace_once(evidence, anchor, "")
        relocated = replace_once(
            relocated, unrelated_heading, anchor + unrelated_heading,
        )
        expect_rejected(
            f"phase9b-exit6/{decision.lower()}-anchor-relocated",
            lambda: validate(relocated, decisions[decision]),
            decision,
        )

    target = "phase-9b-exit-6-acceptance-panel"
    wrong_target = "phase-9b-exit-4-acceptance-panel"
    evidence_summary = progress._section(evidence, "Phase 9B exit conditions")
    altered_evidence = replace_once(evidence, evidence_summary, replace_once(
        evidence_summary, f"[D-P9-037](#{target})",
        f"[D-P9-037](#{wrong_target})",
    ))
    expect_rejected(
        "phase9b-exit6/evidence-summary-misrouted",
        lambda: progress._validate_phase9b_holding(altered_evidence),
        "Phase 9B exit conditions acceptance route drifted",
    )
    plan_summary = progress._section(plan, "Phase 9A and 9B exit conditions")
    altered_plan = replace_once(plan, plan_summary, replace_once(
        plan_summary, f"[D-P9-037](current/PHASE_EVIDENCE.md#{target})",
        f"[D-P9-037](current/PHASE_EVIDENCE.md#{wrong_target})",
    ))
    phase9a = progress._phase9a_historical_record(
        read("reference/history/phase-closeouts/PHASE9A_CLOSEOUT.md"),
    )
    expect_rejected(
        "phase9b-exit6/plan-summary-misrouted",
        lambda: progress._validate_phase9_exit_allocation(altered_plan, phase9a),
        "Phase 9 split Exit 9B-6 acceptance route drifted",
    )


def main() -> None:
    """Run every durable in-memory adversarial mutation."""
    validate_product_vision_mutations()
    validate_architecture_mutations()
    validate_capability_matrix_mutations()
    validate_current_evidence_mutations()
    validate_exit4_deferral_mutations()
    validate_beta_addon_mutations()
    validate_beta_exit_acceptance_mutations()
    validate_phase6_closeout_mutations()
    validate_phase8_exit3_admission_mutations()
    validate_phase8_exit4_admission_mutations()
    validate_phase8_exit1_admission_mutations()
    validate_phase8_exit2_acceptance_mutations()
    validate_phase8_closeout_mutations()
    validate_phase9_split_mutations()
    validate_phase9_research_mutations()
    validate_phase9_exit4_admission_mutations()
    validate_phase9_exit1_admission_mutations()
    validate_phase9_reference_criteria_mutations()
    validate_phase9_exit2_admission_mutations()
    validate_phase9_exit3_admission_mutations()
    validate_phase9_closeout_opening_mutations()
    validate_set001_export_scope_mutations()
    validate_phase10_exit1_acceptance_mutations()
    validate_phase10_exit4_acceptance_mutations()
    validate_phase10_closeout_mutations()
    validate_phase11_opening_mutations()
    validate_rc1_installation_mutations()
    validate_rc1_input_mutations()
    validate_rc1_package_mutations()
    validate_phase9b_exit2_admission_mutations()
    validate_phase9b_exit5_admission_mutations()
    validate_phase9b_exit4_admission_mutations()
    validate_phase9b_exit6_routes()
    validate_core_dependency_policy_mutations()
    validate_phase9b_export_policy_mutations()
    validate_phase9_evidence_model_mutations()
    validate_project_plan_mutations()
    validate_finite_documentation_mutations()
    validate_documentation_profile_mutations()
    validate_transition_export_validation_mutations()
    validate_visible_recovery_mutations()
    validate_delegated_retirement_mutations()
    validate_delegated_retirement_decision_mutations()
    validate_selected_set_policy_mutations()
    validate_agents_mutations()
    validate_chief_mutations()
    validate_ontology_mutation()
    validate_hosted_policy_acceptance_mutations()
    validate_to_research_publication_mutations()
    validate_to_crossing_qualification_mutations()
    validate_to_zy_handling_mutations()
    validate_to_zy_runtime_readiness_mutations()
    validate_to_zy_construction_mutations()
    summary = {
        "escaped": 0,
        "independent_protections": len(PROTECTIONS),
        "rejected": len(RESULTS),
        "total_executions": len(RESULTS),
    }
    print(
        "TRACKTEMPLATE_GOVERNANCE_MUTATION_SUMMARY="
        + json.dumps(summary, sort_keys=True, separators=(",", ":"))
    )


if __name__ == "__main__":
    main()
