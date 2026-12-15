#!/usr/bin/env python3
"""Validate the compact dashboard, frozen closeouts, and current records."""

from __future__ import annotations

import hashlib
import json
import pathlib
import re

from governance_markdown import direct_section_content


ROOT = pathlib.Path(__file__).resolve().parents[1]
MARKDOWN_LINK_RE = re.compile(r"(?<!!)\[([^\]]+)\]\(([^)]+)\)")
PLAN_PATH = ROOT / "reference" / "PROJECT_PLAN.md"
PRODUCT_VISION_PATH = ROOT / "reference" / "PRODUCT_VISION.md"
CAPABILITY_MATRIX_PATH = ROOT / "reference" / "CAPABILITY_MATRIX.md"
ARCHITECTURE_PATH = ROOT / "reference" / "ARCHITECTURE.md"
MODULARISATION_PATH = ROOT / "reference" / "MODULARISATION_PLAN.md"
VALIDATION_PATH = ROOT / "reference" / "VALIDATION.md"
PERFORMANCE_SOP_PATH = ROOT / "reference" / "PERFORMANCE_SOP.md"
TERMINOLOGY_PATH = ROOT / "reference" / "TERMINOLOGY.md"
CURRENT_EVIDENCE_PATH = ROOT / "reference" / "current" / "PHASE_EVIDENCE.md"
RISKS_PATH = ROOT / "reference" / "current" / "risks.json"
CURRENT_DECISIONS_PATH = (
    ROOT / "reference" / "current" / "gate-decisions.json"
)
PHASE4_CLOSEOUT_PATH = (
    ROOT
    / "reference"
    / "history"
    / "phase-closeouts"
    / "PHASE4_CLOSEOUT.md"
)
PHASE4_RISKS_PATH = (
    ROOT
    / "reference"
    / "history"
    / "phase-closeouts"
    / "PHASE4_RISKS.json"
)
PHASE4_DECISIONS_PATH = (
    ROOT
    / "reference"
    / "history"
    / "phase-closeouts"
    / "PHASE4_GATE_DECISIONS.json"
)
PHASE5_CLOSEOUT_PATH = (
    ROOT
    / "reference"
    / "history"
    / "phase-closeouts"
    / "PHASE5_CLOSEOUT.md"
)
PHASE5_RISKS_PATH = (
    ROOT
    / "reference"
    / "history"
    / "phase-closeouts"
    / "PHASE5_RISKS.json"
)
PHASE5_DECISIONS_PATH = (
    ROOT
    / "reference"
    / "history"
    / "phase-closeouts"
    / "PHASE5_GATE_DECISIONS.json"
)
PHASE6_CLOSEOUT_PATH = (
    ROOT / "reference" / "history" / "phase-closeouts" / "PHASE6_CLOSEOUT.md"
)
PHASE6_RISKS_PATH = (
    ROOT / "reference" / "history" / "phase-closeouts" / "PHASE6_RISKS.json"
)
PHASE6_DECISIONS_PATH = (
    ROOT
    / "reference"
    / "history"
    / "phase-closeouts"
    / "PHASE6_GATE_DECISIONS.json"
)
PHASE7_CLOSEOUT_PATH = (
    ROOT / "reference" / "history" / "phase-closeouts" / "PHASE7_CLOSEOUT.md"
)
PHASE7_RISKS_PATH = (
    ROOT / "reference" / "history" / "phase-closeouts" / "PHASE7_RISKS.json"
)
PHASE7_DECISIONS_PATH = (
    ROOT
    / "reference"
    / "history"
    / "phase-closeouts"
    / "PHASE7_GATE_DECISIONS.json"
)
PHASE8_CLOSEOUT_PATH = (
    ROOT / "reference" / "history" / "phase-closeouts" / "PHASE8_CLOSEOUT.md"
)
PHASE8_RISKS_PATH = (
    ROOT / "reference" / "history" / "phase-closeouts" / "PHASE8_RISKS.json"
)
PHASE8_DECISIONS_PATH = (
    ROOT
    / "reference"
    / "history"
    / "phase-closeouts"
    / "PHASE8_GATE_DECISIONS.json"
)
PHASE9A_CLOSEOUT_PATH = (
    ROOT / "reference" / "history" / "phase-closeouts" / "PHASE9A_CLOSEOUT.md"
)
PHASE9A_RISKS_PATH = (
    ROOT / "reference" / "history" / "phase-closeouts" / "PHASE9A_RISKS.json"
)
PHASE9A_DECISIONS_PATH = (
    ROOT / "reference" / "history" / "phase-closeouts"
    / "PHASE9A_GATE_DECISIONS.json"
)
PHASE9B_CLOSEOUT_PATH = (
    ROOT / "reference" / "history" / "phase-closeouts" / "PHASE9B_CLOSEOUT.md"
)
PHASE10_CLOSEOUT_PATH = (
    ROOT / "reference" / "history" / "phase-closeouts" / "PHASE10_CLOSEOUT.md"
)
REDIRECT_PATH = (
    ROOT / "reference" / "phase-evidence" / "PHASE4_CANONICAL_STATE.md"
)
CI_PATH = ROOT / ".github" / "workflows" / "ci.yml"

PHASE_TOTALS = {
    0: 6,
    1: 9,
    2: 5,
    3: 5,
    4: 6,
    5: 4,
    6: 5,
    7: 4,
    8: 4,
    "9A": 4,
    "9B": 6,
    10: 5,
    11: 7,
}
EXPECTED_DP9_004_AUTHORITY = (
    'As TrackTemplate project owner, I accept Phase 9A Exit 9A-4 against '
    'protected "main" "9576614daf6cc69a04d214e824ec32cc7bbe5251".\n\n'
    'Phase 9B remains unopened.\n\n'
    'Complete only the directly dependent Level 3 repository alignment '
    'and normal exact-green integration. After integration, Phase 9A '
    'becomes "1/4".\n\n'
    'Use normal Git preservation. Do not create another external backup '
    'unless current repository policy specifically requires one.'
)
DP9_004_PANEL = (
    "reference/history/phase-closeouts/PHASE9A_CLOSEOUT.md#phase-9a-exit-4-admission-panel"
)
EXPECTED_DP9_005_AUTHORITY_SHA256 = (
    "687f3eb50b863ff5e6dc426201c889f4b1cd856f494951acf04f050a08e3e435"
)
DP9_005_PANEL = (
    "reference/history/phase-closeouts/PHASE9A_CLOSEOUT.md#phase-9-chair-evidence-model-panel"
)
EXPECTED_DP9_006_AUTHORITY = (
    "As project owner, I accept the proposed bounded Level 3 admission of "
    "Phase 9A Exit 9A-1.\n\n"
    "Complete the required repository alignment and integrate the "
    "exact-green change."
)
DP9_006_PANEL = (
    "reference/history/phase-closeouts/PHASE9A_CLOSEOUT.md#phase-9a-exit-1-acceptance-panel"
)
DP9_006_IDENTITIES = (
    "49c72c294335898ba4e2f3cb02581c8ef6e539a7",
    "df5ae7d941754ed7c18ea450d1d22559c61efbd5baaa638d2e84fa9d96b8e4c7",
    "cf45882bbdfa645bd893a22ca0e7f9200810282a2aab015c98074e0c1aee941a",
)
EXPECTED_DP9_007_AUTHORITY = (
    "As project owner, I accept the proposed 13 S1 reference-comparison "
    "criteria and their bounded conditions.\n\n"
    "Authorise the required Level 3 repository alignment.\n\n"
    "Preserve existing geometry, the 113-entry register and production "
    "boundaries. Exit 9A-2 remains Pending until separately accepted."
)
DP9_007_PANEL = (
    "reference/history/phase-closeouts/PHASE9A_CLOSEOUT.md"
    "#phase-9a-reference-comparison-criteria-panel"
)
DP9_007_HEADING = (
    "D-P9-007 S1 reference-comparison criteria panel — 2026-10-08"
)
DP9_007_IDENTITIES = (
    "dda3ea33b5687b42215924d7a830eedb9f4372ff",
    "7444309a79f5940c7026b571871b118f70d0ce93578380ef89adcb187c723861",
    "7d5a08b269b52e6ebbc26453853ce308343ccd54636454d589add2e1397cc2d6",
    "9d3def6445bc0181ad971639110927c380a8b15d162e00d69ac5f017c6f98f18",
)
EXPECTED_DP9_008_AUTHORITY = (
    "As project owner, I accept Phase 9A Exit 9A-2 for the frozen S1 "
    "reference-only scope under D-P9-007.\n\n"
    "Complete the required Level 3 repository alignment and publish the "
    "exact-green draft PR.\n\n"
    "Preserve all existing acceptance boundaries. Do not merge."
)
DP9_008_PANEL = (
    "reference/history/phase-closeouts/PHASE9A_CLOSEOUT.md#phase-9a-exit-2-acceptance-panel"
)
DP9_008_HEADING = (
    "D-P9-008 Phase 9A Exit 2 acceptance panel — 2026-10-09"
)
DP9_008_IDENTITIES = (
    "2a121632f27055434666c01dbd55e7b8f791ecbc",
    *DP9_006_IDENTITIES[1:],
    DP9_007_IDENTITIES[2],
    "1c6f650a04c87940cd60f3b8be1ffac4d6619d669404f23bf97e26bdaefb5963",
)
EXPECTED_DP9_009_AUTHORITY = (
    "As project owner, I accept Phase 9A Exit 9A-3 for the frozen "
    "reference-only S1 pilot, including its declared components, landmarks "
    "and retained findings, under D-P9-007.\n\n"
    "Complete the Level 3 repository alignment and publish an exact-green "
    "draft PR.\n\n"
    "Preserve existing acceptance boundaries. Do not merge or close Phase 9A."
)
DP9_009_PANEL = (
    "reference/history/phase-closeouts/PHASE9A_CLOSEOUT.md#phase-9a-exit-3-acceptance-panel"
)
DP9_009_HEADING = (
    "D-P9-009 Phase 9A Exit 3 acceptance panel — 2026-10-09"
)
DP9_009_IDENTITIES = (
    "94b7ffe08f3e298c91025ab12a2c1883215cc279",
    *DP9_006_IDENTITIES[1:],
    DP9_007_IDENTITIES[2],
    "5d49f95be5bed2b215d07c1594fae68c0c9cadede5afcc455e2811ffb2432085",
    "35012b98549f3c8a1f2e7904a4b84a338b4754346ab8dad39190aca1c6da0dcc",
)
EXPECTED_DP9_010_AUTHORITY = (
    "As project owner, I accept Phase 9A closeout at 4/4 for the frozen "
    "reference-only scope, subject to the existing closeout conditions.\n\n"
    "Complete the required Level 3 alignment and publish an exact-green "
    "draft PR."
)
EXPECTED_DP9_011_AUTHORITY = "Im happy to roll into 9b iot maintain flow."
DP9_010_HEADING = "Phase 9A closeout panel and owner decision — 2026-10-09"
DP9_011_HEADING = "D-P9-011 Phase 9B opening panel — 2026-10-09"
EXPECTED_DP9_012_AUTHORITY = (
    "As project owner, I accept Phase 9B Exit 2 on the reviewed evidence "
    "and bounded conditions. Authorise the necessary Level 3 decision and "
    "repository alignment to an exact-green draft PR. Preserve all "
    "exclusions and remaining exit criteria. Do not merge or begin further "
    "development."
)
DP9_012_HEADING = (
    "D-P9-012 Phase 9B Exit 2 acceptance panel — 2026-10-11"
)
DP9_012_PANEL = (
    "reference/current/PHASE_EVIDENCE.md#phase-9b-exit-2-acceptance-panel"
)
EXPECTED_DP9_013_AUTHORITY = (
    "As project owner, I approve the proposed Phase 9B Core Generate export "
    "policy: unique collision-free folders, atomic whole-set publication, "
    "optional CSV, revised output paths and preservation of all previously "
    "published outputs.\n\n"
    "Authorise the necessary Level 3 alignment and bounded implementation."
    "\n\nQualify atomic publication without claiming durability or restart "
    "recovery. Preserve all other export and acceptance boundaries."
)
DP9_013_HEADING = (
    "D-P9-013 Core Generate export policy panel — 2026-10-11"
)
DP9_013_PANEL = (
    "reference/current/PHASE_EVIDENCE.md#phase-9b-core-export-policy-panel"
)
EXPECTED_DP9_015_AUTHORITY = (
    "As project owner, I accept Phase 9B Exit 9B-5 as Evidenced and "
    "owner-accepted under D-P9-013/D-P9-014, with all recorded limitations "
    "preserved. Authorise the necessary Level 3 alignment and one exact-green "
    "draft PR. Do not merge or begin new implementation."
)
DP9_015_HEADING = (
    "D-P9-015 Phase 9B Exit 5 acceptance panel — 2026-10-13"
)
DP9_015_PANEL = (
    "reference/current/PHASE_EVIDENCE.md#phase-9b-exit-5-acceptance-panel"
)
EXPECTED_DP9_017_AUTHORITY = (
    "As project owner, I accept Phase 9B Exit 9B-4 as Evidenced and "
    "owner-accepted under D-P9-016, with all recorded limitations preserved."
    "\n\nComplete the necessary Level 3 alignment and publish one exact-green "
    "draft PR.\n\nRetain the completed worktree until independent preservation "
    "is proved. Do not force retirement.\n\nNo new implementation, additional "
    "exit acceptance, production clearance or phase closeout.\n\n"
    "Stop for integration authority."
)
DP9_017_HEADING = (
    "D-P9-017 Phase 9B Exit 4 acceptance panel — 2026-10-13"
)
DP9_017_PANEL = (
    "reference/current/PHASE_EVIDENCE.md#phase-9b-exit-4-acceptance-panel"
)
PHASE9A_EXIT1_STATUS = "Evidenced — owner-accepted 2026-10-08"
PHASE9A_EXIT2_STATUS = "Evidenced — owner-accepted 2026-10-09"
PHASE9A_EXIT3_STATUS = "Evidenced — owner-accepted 2026-10-09"
PHASE9A_EXIT4_STATUS = "Evidenced — owner-accepted 2026-10-07"
EXPECTED_PHASE7_EXIT_CONDITIONS = (
    "Core layouts can be created, edited, saved, reopened, validated, and "
    "exported through modular paths.",
    "Accepted B14/B15 geometry, station mapping, identities, ordering, and "
    "metadata remain equivalent.",
    "Domain calculations for this family have no FreeCAD/Qt dependency or "
    "reverse adapter import.",
    "Legacy core-layout paths have either been safely retired or have a "
    "documented blocker and removal gate.",
)
EXPECTED_PHASE9A_EXITS = (
    (
        "9A-1", "3",
        "The procedural chair generator constructs all named chair "
        "components in the bounded scope and the assembled S1 chair from "
        "the S1 ChairDefinition accepted for reference-only research. It can "
        "construct them again "
        "without the source scan/CAD file or FreeCAD geometry that the "
        "product kept from the first construction. Select one more chair "
        "or support from repository evidence for the smallest proof of a "
        "difference in chair components, interface or assembly pattern. "
        "The other chair or support must use the same neutral "
        "ChairDefinition schema and procedural chair generator. An S1 "
        "dimension variant is not sufficient. A five-box or opaque-mesh "
        "fallback must not have production-ready status.",
    ),
    (
        "9A-2", "4",
        "Standalone and FreeCAD tests give a PASS result for definition "
        "package load and round-trip. The two test paths reject corrupt "
        "and unsupported packages. Package load and round-trip preserve "
        "chair component identities, prototype geometry, separate model "
        "rail-fit policy, manufacturing compensation and rail fit. "
        "They preserve "
        "exact field provenance and reference-only status for each "
        "Templot-derived input. The two test paths give a PASS result "
        "for the S1 "
        "geometry that the generator constructs against accepted "
        "reference tolerances.",
    ),
    (
        "9A-3", "5",
        "The operator-assisted S1 pilot is documented and accepted for "
        "bounded reference-only architecture proof through the same "
        "ChairDefinition and "
        "procedural chair generator. The RC qualification matrix does not "
        "include arbitrary automatic scan assimilation.",
    ),
    (
        "9A-4", "6, raw evidence",
        "Raw S1 evidence that cannot be redistributed stays isolated. Its "
        "permitted fitting and use basis is recorded before that evidence "
        "supports the bounded proof or pilot.",
    ),
)
EXPECTED_PHASE9B_EXITS = (
    (
        "9B-1", "1",
        "Each release-candidate production format has deterministic repeat "
        "evidence for representative inputs. Preserved B14/B15 behaviour "
        "has legacy/new equivalence evidence. New procedural chair geometry "
        "uses accepted 9A definition and independent engineering evidence "
        "under D-P9-005. It does "
        "not use five-box equality.",
    ),
    (
        "9B-2", "2",
        "Timber and chair decisions and record identities stay stable across "
        "edit, save/reopen, validation and export across migrated Core "
        "trackwork.",
    ),
    (
        "9B-3", "6, package clearance",
        "Each chair and support family necessary for the agreed "
        "TrackTemplate Core release candidate is complete across migrated "
        "trackwork. The accepted S1 package has an explicit licence. It "
        "has no dependency with NC, NOASSERTION, reference-only or "
        "unknown status. It has no dependency that is incompatible with "
        "the project-cleared commercial/publication path. The same "
        "applicable rights gate controls each other package. Before "
        "production, publication, redistribution or commercial clearance, "
        "each output-affecting Templot-derived input needs one of three "
        "dispositions. These are independent confirmation, replacement by "
        "project-cleared evidence, or an explicit compatible rights and "
        "provenance disposition. After an input change, each affected "
        "definition, geometry, pilot and output check of the final "
        "production package must give a PASS result.",
    ),
    (
        "9B-4", "7",
        "Representative output manifests reproduce the complete "
        "package/dependency classification. They cannot claim "
        "project-cleared if an applicable input is replaced by a "
        "restricted or unresolved source.",
    ),
    (
        "9B-5", "8",
        "Export failure cannot replace only part of an accepted output set "
        "or corrupt the editable model.",
    ),
    (
        "9B-6", "9",
        "Editing and end-to-end performance meet the provisional budgets "
        "derived from measured baselines.",
    ),
)
PHASE9B_CURRENT_STATUS = (
    "D-P9-041 completes Phase 9B at 6/6. All six exits are Evidenced "
    "and owner-accepted within their recorded limits."
)
PHASE11_CURRENT_STATUS = (
    "Phase 10 is Complete at 5/5 under D-P10-012. Phase 11 is Open at 1/7 under D-P11-003."
)
PHASE11_EXIT5_ANCHOR = "phase-11-exit-5-acceptance-panel"
PHASE11_EXIT5_ROUTE = f"current/PHASE_EVIDENCE.md#{PHASE11_EXIT5_ANCHOR}"
PHASE11_OPENING_ANCHOR = "phase-11-opening-panel"
PHASE11_OPENING_ROUTE = f"current/PHASE_EVIDENCE.md#{PHASE11_OPENING_ANCHOR}"
DP10_009_STATUS = (
    "Under D-P10-009, the D-P6-008 improvement condition for the tested Entry/Exit "
    "edit is no longer necessary."
)
DP10_009_ANCHOR = "phase-10-entry-exit-response-acceptance-panel"
DP10_009_HEADING = "D-P10-009 Decision on the Entry/Exit edit time"
DP10_009_AUTHORITY = (
    "I approve accepting the measured responsiveness for the tested Entry/Exit "
    "edit and closing D-P6-008 now. Record the Level 3 decision using the evidence "
    "we already have. Keep beta acceptance separate. No more runs."
)
DP10_010_ANCHOR = "phase-10-beta-addon-admission-panel"
DP10_010_HEADING = "D-P10-010 Decision on the beta Addon and its host"
DP10_010_AUTHORITY = (
    "I approve the exact Addon-only FreeCAD 1.1.4 R45039 profile and pinned "
    "0.1.0 package. Record the Level 3 decision. Keep beta acceptance separate. "
    "No FreeCAD run."
)
DP10_011_ANCHOR = "phase-10-beta-exit-acceptance-panel"
DP10_011_HEADING = "D-P10-011 Phase 10 Exit 5 acceptance panel"
DP10_011_AUTHORITY = "I agree with your reccomendation, proceede."
DP10_011_RECOMMENDATION = (
    "I recommend accepting the seven-command beta for manual installation of the "
    "pinned Addon 0.1.0 on the approved Flatpak FreeCAD 1.1.4 R45039 profile, "
    "within the tested limits."
)
DP10_012_ANCHOR = "phase-10-closeout-panel"
DP10_012_ROUTE = f"history/phase-closeouts/PHASE10_CLOSEOUT.md#{DP10_012_ANCHOR}"
DP10_012_AUTHORITY = (
    "I approve merging #396 and formally closing Phase 10 at 5/5. "
    "Phase 11 opening stays separate."
)
PHASE10_EXIT5_STATUS = "Evidenced — owner-accepted 2026-12-14 under D-P10-011"
PHASE10_OPENING_ANCHOR = "phase-10-opening-panel"
PHASE10_EXIT3_ANCHOR = "phase-10-exit-3-acceptance-panel"
DP10_002_HEADING = "D-P10-002 Phase 10 Exit 3 acceptance panel"
DP10_002_AUTHORITY = "I approve closing Exit 10-3 on the reviewed evidence and scope."
PHASE10_EXIT3_STATUS = "Evidenced — owner-accepted 2026-12-04"
PHASE10_EXIT2_ANCHOR = "phase-10-exit-2-acceptance-panel"
DP10_003_HEADING = "D-P10-003 Phase 10 Exit 2 acceptance panel"
DP10_003_AUTHORITY = "I accept exit 10-2"
PHASE10_EXIT2_STATUS = f"{PHASE10_EXIT3_STATUS} under D-P10-003"
DP10_004_ANCHOR = "phase-10-set001-export-identity-panel"
DP10_004_HEADING = "D-P10-004 SET-001 Workbench export identity panel"
DP10_004_CONTRACT_HEADING = "SET-001 export from the Workbench"
DP10_004_AUTHORITY = (
    "I approve. Record the installed Addon as exporter and B15 as verified "
    "source history. Keep the manifest, one format and atomic publication. "
    "Connect SET-001 to the Workbench, prove it offline and get independent "
    "review. No FreeCAD run."
)
PHASE10_EXIT1_ANCHOR = "phase-10-exit-1-acceptance-panel"
DP10_005_HEADING = "D-P10-005 Phase 10 Exit 1 acceptance panel"
DP10_005_AUTHORITY = (
    "Cool, I approve closing Exit 10-1 for the seven agreed Workbench "
    "commands. Complete the risk panel, record the decision and update "
    "the exit. Reuse the existing evidence and keep its limits. "
    "No FreeCAD run."
)
PHASE10_EXIT1_STATUS = "Evidenced — owner-accepted 2026-12-11 under D-P10-005"
PHASE10_EXIT4_ANCHOR = "phase-10-exit-4-acceptance-panel"
DP10_006_HEADING = "D-P10-006 Phase 10 Exit 4 acceptance panel"
DP10_006_AUTHORITY = (
    "You have my acceptance, use relevant skills close out the exitnin "
    "accordance with repo policies"
)
PHASE10_EXIT4_STATUS = "Evidenced — owner-accepted 2026-12-12 under D-P10-006"
PHASE10_FEATURE_FREEZE_ANCHOR = "phase-10-beta-feature-freeze-panel"
DP10_007_HEADING = "D-P10-007 Phase 10 beta feature freeze panel"
DP10_007_SOURCE = "d5446124b4ca3e50c83d23bbcf36f89a97370bd3"
DP10_007_AUTHORITY = (
    "I approve freezing the seven-command beta feature scope at `d544612` within "
    "the reviewed limits. Record the decision under the repository’s Level 3 "
    "process. Limit follow-up changes to release blockers, defects, evidence and "
    "documentation. Keep Exit 10-5 pending and bring beta acceptance back to me "
    "once the outstanding checks are complete."
)
EXPECTED_PHASE10_CRITERIA = (
    "All agreed release-candidate capabilities run through modular source; "
    "no unowned production path depends on historical monkey patches.",
    "The Workbench loads the authoritative package; any retained launcher "
    "contains composition/startup only, and the Addon artifact cannot drift "
    "from source.",
    "Clean install, first run, normal workflow, save/reopen, and upgrade paths "
    "pass.",
    "Full automated, headless, GUI, export, and performance matrices have no "
    "untriaged failure.",
    "The beta is feature-complete; subsequent changes are limited to release "
    "blockers, defects, evidence, and documentation.",
)
EXPECTED_PHASE11_CRITERIA = (
    "Zero known correctness, data-loss, document-corruption, "
    "migration-corruption, or production-export defects in supported workflows.",
    "Zero open blocker/critical defects; any accepted lesser issue is "
    "documented with impact and workaround.",
    "No release-critical workflow is represented only by an unperformed test.",
    "All required automated, FreeCAD headless, real-GUI, persistence, "
    "exact-output, rollback, and performance checks pass.",
    "The artifact installs and runs from its documented package without relying "
    "on the development checkout.",
    "Version, source commit, build inputs, artifact checksum, validation "
    "evidence, and known limitations are traceable.",
    "The user explicitly accepts the evidence and authorises "
    "creation/publication of the release candidate.",
)
EXPECTED_RISK_IDS = {
    *{
        "PR-{:02d}".format(value)
        for value in range(1, 23)
        if value != 14
    },
    "QA-R03",
    "QA-R04",
    "QA-R05",
}
EXPECTED_PHASE4_DECISION_IDS = {
    "D-P4-001",
    "D-P4-002",
    "D-P4-003",
    "D-P4-004",
    "D-P4-005",
    "D-P4-006",
    "D-GOV-001",
    "D-GOV-002",
    "D-GOV-003",
    "D-P4-007",
    "D-P4-008",
    "D-P4-009",
}
EXPECTED_PHASE5_DECISION_IDS = {
    "D-P5-001",
    "D-GOV-004",
    "D-P5-002",
    "D-P5-003",
}
# Each tuple contains the date, decision, panel route, authority digest, and
# exclusions digest. The digests bind the complete UTF-8 register fields.
EXPECTED_PHASE6_DECISIONS = {
    "D-P6-001": (
        "2026-08-01",
        "Open Phase 6.",
        "reference/history/phase-closeouts/PHASE6_CLOSEOUT.md#phase-6-opening-panel",
        "30251ac623544df6a253373edf5c01fa174c5166a9deac0a1859d6187b411f94",
        "5d64c15adbcf5ed432adcbb48bc24620d12a254d24f97bd3b737edc454565199",
    ),
    "D-GOV-005": (
        "2026-08-01",
        (
            "Adopt the TrackTemplate Product Vision and an execution model "
            "based on it."
        ),
        (
            "reference/history/phase-closeouts/PHASE6_CLOSEOUT.md"
            "#product-vision-and-execution-governance-panel"
        ),
        "5f374fbeb09e7f5409c5063afdac92e62ac3cf4b11c595985e74151cd5ee64f9",
        "bf5e99281efe057f11f4ccdbbd87261344ece78ec45a4c37355175c725b3a0a3",
    ),
    "D-P6-002": (
        "2026-08-02",
        "Accept Phase 6 Exit 2 and retain Exit 3 Pending.",
        (
            "reference/history/phase-closeouts/PHASE6_CLOSEOUT.md"
            "#phase-6-exits-2-and-3-evidence-admission-panel"
        ),
        "25a3ece0a3a0057f66bea805c24bea0c661d7a9b0208639cd40d7271847dc5e8",
        "51f76d4a6339f3b28bdb11c09c8e2f56c6b079607bd831cb9a4ce4a8beb57d98",
    ),
    "D-P6-003": (
        "2026-08-02",
        "Select strict completion rules for Exit 3 recovery.",
        (
            "reference/history/phase-closeouts/PHASE6_CLOSEOUT.md"
            "#phase-6-exit-3-recovery-authority-contract-panel"
        ),
        "e513389bcddb1dceaa29cf6e2c00bbcc7ecf9a3b1b9f0d734474023307e608fb",
        "bc8bfe13e0d53f3839734e12cac312b4443593476228c7180bbda7d22e8449fa",
    ),
    "D-P6-004": (
        "2026-08-15",
        "Define the supported exporter failure model and its evidence limit.",
        (
            "reference/history/phase-closeouts/PHASE6_CLOSEOUT.md"
            "#phase-6-exporter-fault-model-clarification-panel"
        ),
        "6bc24b07a9d1e5bb8c8f99eb3605a188c374d7101db2b99b279a08152b70dab5",
        "13c36c9a504efa48b4f1ae308ce1e16c259de2a05e3988cfd06b94a15e87081a",
    ),
    "D-P6-005": (
        "2026-08-15",
        "Accept Phase 6 Exit 3 for the bounded B16 Entry/Exit exporter.",
        (
            "reference/history/phase-closeouts/PHASE6_CLOSEOUT.md"
            "#phase-6-exit-3-supported-model-evidence-admission-panel"
        ),
        "52ede8d935c565028ab570dc31279b390db801b4f579f70b9a593a7ccc6952b5",
        "88d1b941e15afd12ad36106a8c7e32db01446b46b8269746801197b0971263a7",
    ),
    "D-P6-006": (
        "2026-09-05",
        "Accept Phase 6 Exit 1 for the agreed bounded Entry/Exit "
        "centreline comparison scope.",
        "reference/history/phase-closeouts/PHASE6_CLOSEOUT.md"
        "#phase-6-exit-1-bounded-output-evidence-admission-panel",
        "1f6448d96c0e976e446fef6faaf83f030f54435d54711e7c89b00fd3ab7f4290",
        "177d9e71e772e982766aac17175103591ef793324abaf9dc58310c8e7671ecf6",
    ),
    "D-P6-007": (
        "2026-09-05",
        "Accept Phase 6 Exit 5 for bounded legacy preservation.",
        "reference/history/phase-closeouts/PHASE6_CLOSEOUT.md"
        "#phase-6-exit-5-preservation-evidence-admission-panel",
        "bf243cda021a835703ee691dcb0095d5c800d356c52f1d5147a10fddb367fef9",
        "b2e53e328e4216868c116c886c1e23bd0423a43f3543ce683bc27fe1111619ec",
    ),
    "D-P6-008": (
        "2026-09-05",
        "Defer the unmet Phase 6 Exit 4 obligation until before Phase 10 "
        "beta acceptance.",
        "reference/history/phase-closeouts/PHASE6_CLOSEOUT.md#phase-6-exit-4-deferral-panel",
        "5002dbe0a37e083325116bc2e9b8ba934a1c50d42794220a391d6b2fd4bb42a3",
        "4bcb11b6dca8a3562e23fc97baa1730f81af7473f1fac7f912f2f20c13a55fe9",
    ),
    "D-P6-009": (
        "2026-09-05",
        "Close Phase 6.",
        "reference/history/phase-closeouts/PHASE6_CLOSEOUT.md"
        "#phase-6-closeout-panel",
        "cedb7c30d9809238382c2c14accdf6afdf5eb7e05f8c2bc01e79f1a823350fa8",
        "e9c5f9db188bfeeb2b2e3e7dc9171cbc534aa2bde9c954e436c0fe19239694d7",
    ),
    "TT-DOC-001": (
        "2026-08-15",
        "Adopt the TrackTemplate Technical Documentation Profile.",
        (
            "reference/history/phase-closeouts/PHASE6_CLOSEOUT.md"
            "#tt-doc-001-documentation-architecture-panel"
        ),
        "60cfd12a3941b0ef596c70229bae3ca10026b28e622907e022f951eb17b5edea",
        "99a0e8ec8a6a4ff44cb3320741ed64d76884b2996f5024985ffe39ddce9fe0e1",
    ),
    "TT-DOC-002": (
        "2026-08-15",
        "Correct the TT-DOC-001 instruction for UK English.",
        (
            "reference/history/phase-closeouts/PHASE6_CLOSEOUT.md"
            "#tt-doc-002-uk-english-spelling-correction-panel"
        ),
        "ba5f655e63fe208696e9fd03808b7e4a84b736439e24d81a2c009c95a2b62ba8",
        "7e0289ab67901a6b3078d620e7f1f14c8b72ea0826b903cc3e6cf4676dae7cd3",
    ),
    "D-GOV-006": (
        "2026-08-15",
        "Qualify the exact FreeCAD 1.1.3 host profile.",
        (
            "reference/history/phase-closeouts/PHASE6_CLOSEOUT.md"
            "#freecad-1-1-3-compatibility-requalification-panel"
        ),
        "c5255a5f08624f980d410a6cd45453e27fcad3d689b2b1fcea3c7bcfbec90f29",
        "4ed48bdaf7b64ae2c3af23426c9ab0bcdcc38a8204a6acda38e363cbe562c41a",
    ),
    "D-GOV-007": (
        "2026-08-16",
        (
            "Authorise the exact FreeCAD 1.1.3 profile for Phase 6 "
            "performance evidence."
        ),
        (
            "reference/history/phase-closeouts/PHASE6_CLOSEOUT.md"
            "#phase-6-performance-evidence-host-boundary-panel"
        ),
        "7efed03343a5e0f5809ebe66d8a8fe8c09aea964c9fcc9d409db9a361af432e7",
        "de60cdef93da0d1752f33bf342dfee26e5ae9fde7e043f0dfce7c4451d2f888c",
    ),
    "D-GOV-008": (
        "2026-08-16",
        (
            "Accept the Phase 6 Exit 4 comparison baseline and performance "
            "direction."
        ),
        (
            "reference/history/phase-closeouts/PHASE6_CLOSEOUT.md"
            "#phase-6-exit-4-performance-direction-panel"
        ),
        "020bb03a2ff19a9ef0e35746b45a8ae1791028aa5aeb3ea2948fdf3625131b46",
        "26e987683368b4641eff1a0214dfddc74625635f9e5d75fd94c44d343eac2e86",
    ),
    "D-GOV-009": (
        "2026-08-23",
        (
            "Record the D-GOV-008 direction as exhausted and select baseline "
            "attribution."
        ),
        (
            "reference/history/phase-closeouts/PHASE6_CLOSEOUT.md"
            "#phase-6-exit-4-d-gov-009-panel"
        ),
        "a3772cf1a6b5fc251dae1e608440d69d0bb54601341686df0d5b493a30cb5d51",
        "63cf152328ead842c439bf704d64cdfe987d52504991afacf33d4fd59c07e653",
    ),
    "D-GOV-010": (
        "2026-08-23",
        "Qualify the new exact FreeCAD 1.1.3 host profile.",
        (
            "reference/history/phase-closeouts/PHASE6_CLOSEOUT.md"
            "#freecad-1-1-3-py31313-qt6111-qualification-panel"
        ),
        "6560bc0b5c85f626bafa3c967f793a18f9671319813f1eebcabe00ecc7117405",
        "6ea566c0ed669a0220ec9ed12ff0739bde6a15649523855cee505161d5b248f7",
    ),
    "D-GOV-011": (
        "2026-08-23",
        "Select one canonical-record performance hypothesis.",
        (
            "reference/history/phase-closeouts/PHASE6_CLOSEOUT.md"
            "#phase-6-exit-4-d-gov-011-direction-selection-panel"
        ),
        "60096e93c2464f2939a4f3f44894508c43dcd04134f98ce541f60d0ff16b4089",
        "09c6d15c429b174f6ca68a7eddbd39de652c2b9861108ec644ed961e4ae6b0e1",
    ),
    "D-GOV-012": (
        "2026-08-25",
        "Record the sequence nonconformance after worktree retirement.",
        (
            "reference/history/phase-closeouts/PHASE6_CLOSEOUT.md"
            "#d-gov-012-worktree-sequence-nonconformance"
        ),
        "5cb62e99d39efbb0653bc7b6e126ddb6b49b17135d52c5c4665edd22faafe99b",
        "d9c5f694e0068cf39f76e755fec1a629c7b0b8bdcb69586d538c2cea6407071d",
    ),
    "D-GOV-015": (
        "2026-08-31",
        "Adopt the simplified single-review STE lifecycle.",
        (
            "reference/history/phase-closeouts/PHASE6_CLOSEOUT.md"
            "#d-gov-015-simplified-ste-lifecycle"
        ),
        "d5d8412b161b9312a8a86f5a460c62254bbcffeb925593e57ed7814159ac1e99",
        "869717862c88675519f8b24b74419e33dcca25a3077272a43fa5c0e188131ad0",
    ),
    "D-GOV-017": (
        "2026-09-04",
        (
            "Establish the complete Technical Documentation Management Plan "
            "and Technical Author Lead responsibility."
        ),
        (
            "reference/history/phase-closeouts/PHASE6_CLOSEOUT.md"
            "#d-gov-017-whole-technical-document-lifecycle"
        ),
        "4f312b96a27fe3cc520766bee2cabab4efbdfba8e501210e79e34115d000ffd6",
        "96924cd013d596cc1807fe5859b1a6ca5459e7541b736d38a1674ec00e3b11d7",
    ),
    "D-GOV-018": (
        "2026-09-05",
        (
            'Adopt one documentation review, one set of exact corrections, the '
            'locked state, and validation.'
        ),
        "reference/history/phase-closeouts/PHASE6_CLOSEOUT.md"
        "#d-gov-018-finite-documentation-completion",
        'c31761007ac55ca883cf54ca84dd065955322e8849cddc6330f12f6d44f84a32',
        '444b8aa0d26b67cd6c33e30d2b7b57c9288a2bb6866d8b6c05dc71e02ef01c4d',
    ),
}
EXPECTED_PHASE6_DECISION_IDS = set(EXPECTED_PHASE6_DECISIONS)
EXPECTED_PHASE6_AUTHORITY = (
    "At source state `35d4124c28d6be7e536a5f3773681ff0bf243283`, "
    "open Phase 6 at 0/5 for bounded exact-validation and export-seam work "
    "on the accepted B16 Entry/Exit transition slice. Separate Level 2 "
    "tranches may establish the exact centreline result, oracle, and "
    "contracts, "
    "complete stage signatures and invalidation, transient exact geometry "
    "in a disposable FreeCAD document, private-development target-format "
    "export with atomic staging and rollback, and complete "
    "edit/Validate/Export performance evidence."
)
EXPECTED_PHASE6_EXCLUSIONS = (
    "No Phase 6 exit, production-output clearance, or `project-cleared` "
    "status is accepted. No operator route, migration route, whole-layout "
    "work, or complete B14 export port is accepted. No persisted-schema "
    "change, retained production shape, or legacy-oracle retirement is "
    "accepted. No numerical performance budget, new runtime dependency, "
    "packaging, release, or later-phase authority is accepted. Any required "
    "manifest-schema change receives separate API, licensing, validation, "
    "and owner review."
)
EXPECTED_EXIT2_PANEL_AUTHORITY = (
    "At accepted `main` source state "
    "`a5b6a79bf3e73e1673d440077bd65000986bb4c7`, accept Phase 6 Exit 2, "
    "“No transient production objects leak into the editable document”, as "
    "`Evidenced` and owner-accepted only for the accepted B16 Entry/Exit "
    "transition exact-validation and export routes assessed by this panel. "
    "Phase 6 advances from 0/5 to 1/5. Exit 3 remains Pending until its six "
    "recorded required-before-exit conditions are satisfied and a fresh Level "
    "3 review to admit evidence recommends acceptance."
)
EXPECTED_EXIT2_PANEL_EXCLUSIONS_ONE = (
    "No authority is granted for Phase 6 Exit 1, 3, 4, or 5. Production "
    "clearance, physical-output clearance, `project-cleared` status, and "
    "output equivalence are not granted. No product-wide export roster, GUI "
    "workflow, or operator workflow is granted. No persisted or retained "
    "exact geometry is granted."
)
EXPECTED_EXIT2_PANEL_EXCLUSIONS_TWO = (
    "Whole-B14 parity, whole-layout parity, legacy retirement, and performance "
    "acceptance are not granted. No packaging, release authority, or risk "
    "downgrade is granted. The export remains private-development with "
    "deliberately `unknown` project status. PR #33 performance evidence does "
    "not satisfy Exit 4."
)
EXPECTED_EXIT3_ACCEPTANCE_SCOPE = (
    "At protected `main` `7198b05b6a4b7e4654b7d02d0bad4e5cf627a799`, I "
    "accept Phase 6 Exit 3, “Export is deterministic and failure-safe”, as "
    "Evidenced and owner-accepted only for the bounded B16 Entry/Exit "
    "private-development DXF-and-dependency-manifest route under D-P6-003 "
    "and D-P6-004. Phase 6 advances from 1/5 to 2/5."
)
EXPECTED_EXIT3_ACCEPTANCE_COVERAGE = (
    "This acceptance covers deterministic names, bytes, hashes, schema, and "
    "identifiers. It covers descriptor-relative add-only/no-overwrite "
    "publication. It covers exact-complete reuse and exact-partial monotonic "
    "completion. It covers supported exception, cancellation, and retained "
    "interruption evidence. It also covers staging, publication, cleanup, "
    "durability, and process-termination evidence. Qualified FreeCAD import "
    "and host execution are included."
)
EXPECTED_EXIT3_ACCEPTANCE_COVERAGE_CONTINUED = (
    "Truthful conservative diagnostics are included. Restart-based "
    "containment with independent destination revalidation is also included."
)
EXPECTED_EXIT3_ACCEPTANCE_LIMITATIONS = (
    "It does not extend assurance to interruption at every arbitrary "
    "instruction. It does not extend assurance to repeated interruption of "
    "cleanup, physical power loss, or unqualified hosts or file systems. "
    "Continuously active external mutation after final observation is not "
    "included. Destructive or manual recovery is not included."
)
EXPECTED_EXIT3_ACCEPTANCE_PRESERVATION = (
    "Existing and published finals must never be deleted, renamed, rewritten, "
    "truncated, replaced or manually altered to recover."
)
EXPECTED_EXIT3_ACCEPTANCE_EXCLUSIONS = (
    "Output remains private-development with project status `unknown`. No "
    "authority is granted for Exit 1, 4, or 5. No production or "
    "physical-output clearance is granted. No `project-cleared` status or "
    "output equivalence is granted. No GUI/operator or wider-family authority "
    "is granted. No persisted schema or retained exact geometry is granted. "
    "No performance acceptance, legacy retirement, packaging, or release "
    "authority is granted. No risk downgrade or later-phase authority is "
    "granted."
)
EXPECTED_EXIT1_ACCEPTANCE_SCOPE = (
    "At protected main `e1ab8a9fdbde29d5e0fe953ff678b33d9a55e3d7`, I agree "
    "the PR #63 centreline comparison profile as the agreed bounded scope "
    "of Phase 6 Exit 1."
)
EXPECTED_EXIT1_ACCEPTANCE_AUTHORITY = (
    "I accept Exit 1 as Evidenced and owner-accepted for its retained "
    "exact-validation, Part geometry and DXF export/import evidence, subject "
    "to the recorded numerical, host and assurance limits. Phase 6 advances "
    "from **2/5 to 3/5**."
)
EXPECTED_EXIT1_ACCEPTANCE_EXCLUSIONS = (
    "Output stays private-development and project status stays `unknown`. "
    "Exits 4 and 5 remain Pending. No production-use clearance, wider output "
    "equivalence, operator-route acceptance, performance acceptance or legacy "
    "retirement is granted. Risks and the stopped D-GOV-011 direction remain "
    "unchanged."
)
EXPECTED_EXIT5_ACCEPTANCE_AUTHORITY = (
    "Accept Phase 6 Exit 5 as Evidenced and owner-accepted for continued "
    "preservation of the immutable B14 reference, byte-identical B15 "
    "behavioural reference, and the retained development-only legacy "
    "comparison/recovery route for the bounded Entry/Exit slice. Preserve "
    "D-P4-003's modular-only product composition and all existing ownership "
    "and retirement conditions."
)
EXPECTED_EXIT5_ACCEPTANCE_EXCLUSIONS = (
    "This decision permits no macro, oracle, host, rollback-evidence or "
    "legacy-path removal. It grants no wider parity, migration, production "
    "clearance, performance or release authority."
)
EXPECTED_EXIT4_DEFERRAL_QUOTE = (
    "I approve a Level 3 deferral of Phase 6 Exit 4—“Editing resource use "
    "improves beyond normal noise, with complete end-to-end cost accounted "
    "for”—for its existing bounded Entry/Exit scope, to a mandatory acceptance "
    "condition before the Phase 10 beta gate.",
    "Record four accepted exits and one deferred, unmet obligation. Do not "
    "report 5/5 acceptance. Permit only the necessary sequencing exception "
    "for separately authorised later Core development. Preserve normal "
    "per-slice checks, comparison paths and all retirement conditions.",
    "I accept the bounded sequencing exposure. I remain accountable for "
    "delivery through a named Phase 10 integration owner and for acceptance "
    "after independent review. Numerical budgets or improvement on another "
    "workload cannot discharge this obligation. If it remains unmet, beta "
    "acceptance is blocked.",
    "Preserve measurement rules, retained negative evidence and stopped "
    "directions. Authorise only the directly dependent Level 3 repository "
    "alignment. This decision accepts no performance result, closes no phase, "
    "opens no subsequent phase, authorises no product implementation or "
    "legacy removal, and changes no output or release status.",
)
EXPECTED_EXIT4_RISK_APPENDICES = {
    "owner": (
        "Under D-P6-008, Richard keeps accountability and owns delivery until "
        "a named Phase 10 integration owner takes delivery responsibility. "
        "Richard accepts the result after independent review."
    ),
    "deadline": (
        "The unchanged obligation for the bounded Entry/Exit scope of "
        "Phase 6 Exit 4 is mandatory before Phase 10 beta acceptance under "
        "D-P6-008."
    ),
    "required_work": (
        "Preserve the D-P6-008 obligation, measurement rules, retained "
        "negative evidence and stopped directions. Numerical budgets or "
        "improvement on another workload do not give the required evidence "
        "for the obligation. If it stays unmet, Richard must not accept beta."
    ),
    "closure_evidence": (
        "D-P6-008 also requires independent evidence review and Richard's "
        "acceptance of the unchanged improvement obligation for the bounded "
        "Entry/Exit scope before Phase 10 beta acceptance."
    ),
}
EXPECTED_STE_LIFECYCLE_PLAN_ROW = (
    "| D-GOV-015 | 2026-08-31 | Accepted | The "
    "[decision](history/phase-closeouts/PHASE6_CLOSEOUT.md#d-gov-015-simplified-ste-lifecycle) "
    "adopts author → freeze scope → one Documentation Review → optional exact "
    "reviewed correction once → one final deterministic validation → complete "
    "or owner stop. Phase 6 stays at 2/5. If validation is exact-green, the "
    "owner permits one draft pull request. The owner gives no merge authority. |"
)
EXPECTED_TDMP_PLAN_ROW = (
    "| D-GOV-017 | 2026-09-04 | Accepted | The "
    "[decision](history/phase-closeouts/PHASE6_CLOSEOUT.md#d-gov-017-whole-technical-document-"
    "lifecycle) establishes one TDMP and the Technical Author Lead "
    "responsibility. For governance prose, the finite route is write once under "
    "D-GOV-015, one Documentation Review, apply its required adjustment once if "
    "any, one final deterministic validation, then done. CI can verify final "
    "bytes but cannot reopen review or wording. A general quality review applies "
    "only to separately changed source or tests. The stopped additional review "
    "returned no result and made no tracked mutation. Phase 6 stays at 2/5, and "
    "project status stays `unknown`. |"
)
EXPECTED_PHASE6_DISPOSITIONS = [
    (
        "Evidenced and owner-accepted under D-P6-006 for the agreed scope of "
        "the PR #63 comparison of Entry/Exit centrelines. The recorded "
        "numerical, host, and assurance limits apply. The owner gives no "
        "production clearance and accepts no wider output equivalence."
    ),
    (
        "Evidenced and owner-accepted under D-P6-002 — bounded to the accepted "
        "B16 Entry/Exit exact-validation and export routes with the recorded "
        "limitations"
    ),
    (
        "Evidenced and owner-accepted under D-P6-005. This is bounded to the "
        "private-development B16 Entry/Exit DXF-and-manifest route under "
        "D-P6-003 and D-P6-004. The recorded platform, recovery, and "
        "assurance limitations apply. Project status remains `unknown`."
    ),
    (
        "Deferred — unmet under D-P6-008: "
        "D-GOV-008 and D-GOV-009 keep their initial authority and "
        "retained negative evidence. The completed D-GOV-011 "
        "baseline-attribution investigation gave FAIL. The attribution "
        "materiality rule did not change. The owner accepted the "
        "result as retained negative evidence and stopped that product "
        "direction. D-GOV-011 and its initial evidence do not change. "
        "The project made no product change and admitted no improvement "
        "evidence."
    ),
    (
        "Evidenced and owner-accepted under D-P6-007 for continued "
        "preservation of B14, B15, and the bounded route for development "
        "comparison and recovery. All ownership and retirement conditions "
        "still apply. The owner gives no removal or wider authority."
    ),
]
EXPECTED_PHASE6_PERFORMANCE_DISPOSITION = (
    "Under D-P6-002, Phase 6 remains 1/5 with Exit 2 alone Evidenced and "
    "owner-accepted. This evidence does not satisfy Exit 4, which remains "
    "Pending."
)
EXPECTED_EXIT3_CONDITION_ROWS = {
    "Export transaction owner": [
        "Export transaction owner",
        "Before another Exit 3 panel",
        (
            "Provide atomic durable commit or an explicit recoverable "
            "transaction protocol for the DXF-and-manifest set."
        ),
    ],
    "Export path-safety owner": [
        "Export path-safety owner",
        "Before another Exit 3 panel",
        (
            "Provide descriptor-relative path control sufficient to address "
            "rename and symbolic-link races."
        ),
    ],
    "Export validation owner": [
        "Export validation owner",
        "Before another Exit 3 panel",
        (
            "Provide focused interruption, partial-commit and recovery "
            "evidence."
        ),
    ],
    "Qualified FreeCAD validation owner": [
        "Qualified FreeCAD validation owner",
        "Before another Exit 3 panel",
        (
            "Import and validate the zero-length DXF POINT in the qualified "
            "FreeCAD profile."
        ),
    ],
    "Validation-document owner": [
        "Validation-document owner",
        "Before another Exit 3 panel",
        (
            "Register the qualified command and required success sentinel "
            "durably in reference/VALIDATION.md."
        ),
    ],
    "Phase owner and independent reviewers": [
        "Phase owner and independent reviewers",
        "After the preceding conditions pass",
        (
            "Conduct a fresh Level 3 review to admit evidence before any "
            "Exit 3 acceptance."
        ),
    ],
}
EXPECTED_EXIT3_RECOVERY_ROWS = {
    "Recoverable DXF-and-manifest transaction": [
        "Recoverable DXF-and-manifest transaction",
        (
            "Open technical gap — durable live-invocation controls and "
            "in-process rollback are present. No independently trusted "
            "creation authority supports cross-process automatic recovery."
        ),
    ],
    "Descriptor-relative rename and symbolic-link control": [
        "Descriptor-relative rename and symbolic-link control",
        (
            "Present — all transaction operations use the bound directory "
            "descriptor. Focused replacement proofs fail closed. A Level 3 "
            "panel has not admitted this evidence."
        ),
    ],
    "Interruption, partial-commit and recovery proof": [
        "Interruption, partial-commit and recovery proof",
        (
            "Open technical gap — abrupt one-link and two-link termination "
            "prove exact residue preservation and fail-closed rejection. They "
            "do not prove automatic recovery."
        ),
    ],
    "Qualified zero-length POINT import": [
        "Qualified zero-length POINT import",
        (
            "Present — qualified FreeCAD imports one exact vertex and restores "
            "host state. A Level 3 panel has not admitted this evidence."
        ),
    ],
    "Durable qualified command and sentinel": [
        "Durable qualified command and sentinel",
        (
            "Present in reference/VALIDATION.md. A Level 3 panel has not "
            "admitted this evidence."
        ),
    ],
    "Fresh Level 3 review to admit evidence": [
        "Fresh Level 3 review to admit evidence",
        "Open — required before Exit 3 can be recommended or accepted.",
    ],
}
EXPECTED_CONTINUATION_DECISION = (
    "Authorise explicit repository-driven continuation cycles."
)
EXPECTED_CONTINUATION_AUTHORITY = (
    "Only an explicit project-owner invocation containing the literal "
    "`$tracktemplate-continue` command starts one cycle. That cycle may "
    "integrate one previous exact-green authorised Level 1 or Level 2 pull "
    "request, synchronise protected main in every path, reconstruct canonical "
    "repository authority, classify candidates, select and deliver one "
    "highest-value worthwhile authorised Level 1 or Level 2 outcome or stop "
    "cleanly, use the bounded chief-of-staff and technical-lead workflows where "
    "applicable, validate and obtain separate read-only staff review, repair "
    "BLOCKER findings only through at most two shared repair-and-review passes "
    "with affected final validation and a new separate read-only review after "
    "every repair, delegate only review-frozen publication of the exact "
    "final-reviewed source, and publish one exact-green draft pull request "
    "before stopping with a plain-English owner acceptance pack."
)
EXPECTED_CONTINUATION_EXCLUSIONS = (
    "Natural-language equivalents do not invoke it. A next-tranche sentence, "
    "review finding, branch name, test expectation or source shape is not "
    "authority; maintenance, governance/tooling and non-blocking review "
    "findings cannot nominate themselves as the next tranche. Delegated "
    "publication has no independent source-edit or CI-repair authority. No "
    "Level 3 decision, renderer or phase acceptance, migration support, "
    "production output or chair clearance, release or tagging, protection "
    "bypass, force push, history rewrite, destructive reset or restore, git "
    "clean, branch deletion, destructive operation, unresolved product choice "
    "or same-invocation readying or merge of the newly published draft is "
    "authorised."
)
ALLOWED_TREATMENTS = {"Tolerate", "Remove", "Mitigate"}
ALLOWED_SEVERITIES = {"Low", "Medium", "High", "Critical"}
ALLOWED_EFFECTIVENESS = {
    "Effective (current scope)",
    "Partial",
    "Not yet effective",
    "Ineffective",
}


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def _read(path: pathlib.Path) -> str:
    _require(path.is_file(), "missing required control: {}".format(path))
    return path.read_text(encoding="utf-8")


def _cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def _semantic_markdown(value: str) -> str:
    """Normalise presentation whitespace while retaining Markdown targets."""
    value = re.sub(r"(?<=\w)-\s*\n\s*(?=\w)", "-", value)
    value = value.replace("**", "").replace("`", "")
    return " ".join(value.split())


def _semantic_text(value: str) -> str:
    """Normalise presentation Markdown after its structure is isolated."""
    return MARKDOWN_LINK_RE.sub(r"\1", _semantic_markdown(value))


def _document_preamble(text: str, title: str) -> str:
    """Return direct document preamble content before any child heading."""
    title_marker = "# " + title
    _require(
        text.startswith(title_marker + "\n"),
        "document title drifted: " + title,
    )
    return direct_section_content(text, title, level=1)


def _raw_paragraphs(text: str) -> list[str]:
    """Return non-empty Markdown paragraphs without semantic normalisation."""
    return [
        block
        for block in re.split(r"\n[ \t]*\n", text)
        if block.strip()
    ]


def _paragraphs(text: str) -> list[str]:
    """Return semantic paragraphs while ignoring line wrapping and Markdown."""
    return [_semantic_text(block) for block in _raw_paragraphs(text)]


def _require_paragraph(text: str, expected: str, message: str) -> str:
    """Require one exact semantic paragraph and return its raw Markdown."""
    expected_semantic = _semantic_text(expected)
    for paragraph in _raw_paragraphs(text):
        if _semantic_text(paragraph) == expected_semantic:
            return paragraph
    raise AssertionError(message)


def _require_links(
    paragraph: str,
    expected: tuple[tuple[str, str], ...],
    message: str,
) -> None:
    """Require the exact label-target associations in one paragraph."""
    actual = tuple(
        (_semantic_text(label), target.strip())
        for label, target in MARKDOWN_LINK_RE.findall(paragraph)
    )
    _require(actual == expected, message)


def _table_blocks(section: str) -> list[list[str]]:
    """Return each contiguous Markdown table as a separate line block."""
    blocks: list[list[str]] = []
    current: list[str] = []
    for line in section.splitlines():
        if line.startswith("|"):
            current.append(line)
        elif current:
            blocks.append(current)
            current = []
    if current:
        blocks.append(current)
    return blocks


def _structured_table_rows(
    section: str,
    expected_header: tuple[str, ...],
    table_name: str,
) -> dict[str, list[str]]:
    """Return rows from exactly one table with the expected header."""
    semantic_header = [_semantic_markdown(cell) for cell in expected_header]
    candidates = []
    for block in _table_blocks(section):
        header = [_semantic_markdown(cell) for cell in _cells(block[0])]
        if header == semantic_header:
            candidates.append(block)
    _require(
        len(candidates) == 1,
        table_name + " must contain exactly one governing table",
    )
    block = candidates[0]
    _require(
        len(block) >= 2
        and len(_cells(block[1])) == len(expected_header)
        and all(
            re.fullmatch(r":?-{3,}:?", cell) is not None
            for cell in _cells(block[1])
        ),
        table_name + " has an invalid Markdown separator row",
    )

    rows: dict[str, list[str]] = {}
    for line in block[2:]:
        cells = _cells(line)
        _require(
            len(cells) == len(expected_header),
            table_name + " contains a row with the wrong cell count",
        )
        semantic_cells = [_semantic_markdown(cell) for cell in cells]
        _require(
            semantic_cells[0] not in rows,
            "duplicate structured governance row: " + semantic_cells[0],
        )
        rows[semantic_cells[0]] = semantic_cells
    return rows


def _numbered_items(section: str) -> list[tuple[int, str]]:
    """Return one Markdown ordered list without depending on line wrapping."""
    items: list[tuple[int, str]] = []
    for match in re.finditer(
        r"^(\d+)\. (.*?)(?=^\d+\. |\n\n|\Z)",
        section,
        re.DOTALL | re.MULTILINE,
    ):
        items.append((int(match.group(1)), _semantic_text(match.group(2))))
    return items


def _section(text: str, heading: str) -> str:
    marker = "## " + heading
    _require(marker in text, "missing project-plan section: " + marker)
    tail = text.split(marker, 1)[1]
    next_heading = re.search(r"^## ", tail, re.MULTILINE)
    return tail if next_heading is None else tail[:next_heading.start()]


def _validate_transition_export_validation(validation: str) -> None:
    """Bind the current commands to bounded D-P6-003 implementation proof."""
    validation_flat = " ".join(validation.split())
    _require(
        (
            ".venv/bin/python "
            "tests/validate_phase6_transition_dxf_export.py"
        )
        in validation
        and (
            "flatpak run --command=FreeCADCmd org.freecad.FreeCAD \\\n"
            "  tests/freecad_validate_phase6_transition_dxf_export.py"
        )
        in validation
        and (
            "Phase 6 transition DXF qualified FreeCAD validation passed"
        )
        in validation
        and (
            "exact zero-member, DXF-only, manifest-only, and complete-pair "
            "states"
        )
        in validation_flat
        and "Historical controls stay inert" in validation_flat
        and "interruption after each addition" in validation_flat
        and "next-invocation monotonic completion" in validation_flat
        and "Complete-pair reuse must include directory synchronisation"
        in validation_flat
        and "A synchronisation failure must preserve data and fail closed"
        in validation_flat
        and "resolve-to-bind removal, and substitution" in validation_flat
        and "post-lock substitution" in validation_flat
        and "initial-member and post-addition substitution" in validation_flat
        and "Unsupported primitives must fail closed" in validation_flat
        and "It refuses non-regular finals and byte collisions"
        in validation_flat
        and "Active-lock diagnostics must fail closed" in validation_flat
        and "observed descriptor-close abandonment" in validation_flat
        and "The original interruption must propagate on a surviving host "
        "with truthful chained `BaseException` diagnostics" in validation_flat
        and "It must stay the primary interruption when an anonymous close "
        "fails" in validation_flat
        and "Cleanup must attempt all remaining anonymous closes"
        in validation_flat
        and "Bound-directory close diagnostics must not replace the original "
        "error" in validation_flat
        and "Post-link/pre-sync durability uncertainty must stay "
        "non-recoverable"
        in validation_flat
        and "All retained-state diagnostics must be truthful"
        in validation_flat
        and (
            "The proof covers the bounded D-P6-003 strict add-only, "
            "journal-free "
            "implementation"
        )
        in validation_flat
        and "TrackTemplate removes, rewrites, or replaces no published final"
        in validation_flat
        and "exact partial preservation, and next-invocation completion"
        in validation_flat
        and "surviving-host interruption cleanup" in validation_flat
        and (
            "They supply no GUI, production-output, Phase 6 exit, or release "
            "acceptance"
        )
        in validation_flat,
        "the transition DXF command, sentinel or recovery-evidence boundary "
        "is missing",
    )


def _validate_plan_programme(plan: str) -> None:
    """Bind programme and horizon claims to the dashboard preamble."""
    preamble = direct_section_content(plan, "Project Plan", level=1)
    diagnostic = (
        "project plan lost its local current-programme and future-horizon "
        "clause"
    )
    programme_paragraph = next(
        (
            paragraph
            for paragraph in _raw_paragraphs(preamble)
            if "The active programme is" in _semantic_text(paragraph)
        ),
        "",
    )
    programme = _semantic_text(programme_paragraph)
    for fragment in (
        "active programme is the TrackTemplate Core macro-to-Addon migration",
        "migration has defined completion conditions",
        "Addon must be the usual route",
        "modular tracktemplate package must contain the one authoritative "
        "product implementation",
        "Addon must not use the legacy macro when the product operates",
        "must not use the legacy macro",
        "owner must accept the claimed Core parity and output",
        "Each distribution build must give the same result",
        "Release qualification must pass",
    ):
        _require(
            fragment in programme,
            diagnostic + ": " + fragment,
        )
    layout_paragraph = next(
        (
            _semantic_text(paragraph)
            for paragraph in _raw_paragraphs(preamble)
            if "The Layout Editor is" in _semantic_text(paragraph)
        ),
        "",
    )
    for fragment in (
        "Layout Editor is the later programme",
        "does not change the Phase 6 exits",
        "project can record its future architecture without current implementation",
    ):
        _require(
            fragment in layout_paragraph,
            diagnostic + ": " + fragment,
        )
    _require_links(
        programme_paragraph,
        (("PRODUCT_VISION.md", "PRODUCT_VISION.md"),),
        "project plan Product Vision authority link or destination drifted",
    )


def _validate_owner_view(plan: str) -> None:
    """Keep bounded current acceptance in the derived owner view."""
    section = _section(plan, "Current owner view")
    rows = [
        _cells(line) for line in section.splitlines()
        if line.startswith("|")
    ][2:]
    _require(
        [len(row) for row in rows] == [2] * 6
        and [_semantic_text(row[0]) for row in rows] == [
            "Current state", "What changed", "What now works",
            "Limitations/findings", "Owner decision", "Next action",
        ],
        "project-plan owner view fields drifted",
    )
    owner_view = _semantic_text(section)
    for fragment in (
        'Phase 9A stays closed at 4/4 under D-P9-010',
        PHASE9B_CURRENT_STATUS,
        PHASE11_CURRENT_STATUS,
        'records the completed LMS chair development model as the owner\'s "prototype"',
        'More LMS chair development is paused until after Phase 11',
        'The LMS chair that the project keeps has three parts: a complete casting, a key and a rail',
        'Its native checks and FreeCAD reload give PASS results',
        'Independent review gives PASS WITH FINDINGS for the native development model',
        'The full LMS validation suite gives a FAIL result because STEP reload gives a FAIL result',
        'STEP output is not qualified',
        'Physical fit, production and rights clearance are not accepted',
        'All previous acceptance limits apply',
        'The 24 risks stay open',
        'This acceptance applies only to the Entry/Exit edit in the test conditions',
        DP10_009_STATUS,
        'TERM-R04 stays open',
        'Output stays private-development. Project status stays unknown',
        'The remaining checks and production package clearance can occur after Exit 9B-3',
        'Keep the source geometry and provenance',
        'D-P9-040 accepts Exit 9B-3 for the turnout software in the test conditions',
        'If work on the software shows that a check is necessary for a new condition, add a test',
        'Keep the record of the remaining checks under D-P9-019',
        'Preserve the LMS model and its evidence with a FAIL result',
        'TrackTemplate uses the same software to calculate rail, timber and chair positions from the turnout input data',
        'The B8 assembly and the checks on B and C',
        'Keep the C10 baseline and the TO-001 and XO-001 regression tests',
        'Compare the SET-001 STEP files with the reference geometry. Do not start FreeCAD.',
    ):
        _require(
            fragment in owner_view,
            "project-plan owner view lost or contradicted: " + fragment,
        )
    expected_row_digests = (
        '235f58d9ba93978658f0de97df6b775b1b0b8ca1ae6ac90b4a4bde500f490f96',
        'ab9818634a29a50d85f2af1e5e0b576fa2f4787ae258b77572838f3bb9403a24',
        'bea766dd9230d6f0dd04ec84cbd1c54d0257ffd9854a99affbd40d2d77166acd',
        '954a8872e041aa9de2e965c9c1c3688287af13a012b9dc580f341c853edcba4b',
        '7d3377e179714e677c24ab420e09e55fa4c318cb69f5252008b13c3263d532fb',
        'e636fa77d08433d0f82f345f60978117a3aa03f8d7e5069b339b4199d14c0675',
    )
    for row, digest in zip(rows, expected_row_digests):
        _require(
            hashlib.sha256(_semantic_text(row[1]).encode("utf-8")).hexdigest()
            == digest,
            "project-plan owner-view row authority drifted: "
            + _semantic_text(row[0]),
        )
    _require_links(
        section,
        (("D-P9-010", "history/phase-closeouts/PHASE9A_CLOSEOUT.md"
          "#phase-9a-closeout-panel"),
         ("D-P9-040", "current/PHASE_EVIDENCE.md"
          "#phase-9b-exit-3-acceptance-panel"),
         ("D-P9-018", "current/PHASE_EVIDENCE.md"
          "#lms-chair-record-and-templot-development-panel"),
         ("D-P10-001", f"current/PHASE_EVIDENCE.md#{PHASE10_OPENING_ANCHOR}"),
         ("D-P10-002", f"current/PHASE_EVIDENCE.md#{PHASE10_EXIT3_ANCHOR}"),
         ("D-P10-003", f"current/PHASE_EVIDENCE.md#{PHASE10_EXIT2_ANCHOR}"),
         ("D-P10-005", f"current/PHASE_EVIDENCE.md#{PHASE10_EXIT1_ANCHOR}"),
         ("D-P10-006", f"current/PHASE_EVIDENCE.md#{PHASE10_EXIT4_ANCHOR}"),
         ("D-P10-009", f"current/PHASE_EVIDENCE.md#{DP10_009_ANCHOR}"),
         ("D-P10-011", f"current/PHASE_EVIDENCE.md#{DP10_011_ANCHOR}"),
         ("D-P10-012", DP10_012_ROUTE),
         ("D-P11-001", PHASE11_OPENING_ROUTE),
         ("D-P11-003", PHASE11_EXIT5_ROUTE),
         ("D-P9-019", "current/PHASE_EVIDENCE.md#rea-bc-scope-panel")),
        "project-plan owner view closeout or acceptance route drifted",
    )
    _require(
        "Obtain on-site confirmation that the safely unmounted USB is removed "
        "and stored separately" not in owner_view,
        "project-plan owner view restored the unsupported USB product-start gate",
    )
    plan_preamble = direct_section_content(plan, "Project Plan", level=1)
    _require(
        "canonical registers and evidence are the source of this owner view. "
        "This view does not establish authority"
        in _semantic_text(plan_preamble),
        "project-plan owner view became an authority source",
    )


def _validate_plan_shape(plan: str) -> dict[int | str, dict[str, object]]:
    headings = re.findall(r"^#{1,2} .+$", plan, re.MULTILINE)
    _require(
        headings
        == [
            "# Project Plan",
            "## Current owner view",
            "## Phase status",
            "## Phase 6 exit conditions",
            "## Phase 7 exit conditions",
            "## Phase 8 exit conditions",
            "## Phase 9A and 9B exit conditions",
            "## Live risks",
            "## Owner decisions",
            "## Authority and evidence links",
        ],
        "PROJECT_PLAN.md contains an unsupported dashboard section",
    )
    required_separator = (
        "Release qualification must pass.\n\n"
        "The Layout Editor is the later programme."
    )
    _require(
        plan.count(required_separator) == 1,
        "PROJECT_PLAN.md lost the Core/Layout paragraph separation",
    )
    compact_plan = plan.replace(required_separator, required_separator.replace("\n\n", "\n"), 1)
    # D-P11-002 split the register paragraph without adding dashboard content.
    register_break = (
        "registers own their historical decisions below.\n\n"
        "The [current decision register](current/gate-decisions.json)"
    )
    _require(
        compact_plan.count(register_break) == 1,
        "PROJECT_PLAN.md lost the decision register separation",
    )
    compact_plan = compact_plan.replace(register_break, register_break.replace("\n\n", " "), 1)
    # Preserve the exact authorised dashboard additions.
    for decision_id, expected_digest in (
        ('D-P9-018',
         'c9a090af7402fef052700aeea35b9c9120a98e6e8109ff25de9bd486bc10f316'),
        ('D-P9-019',
         'a3d647f355adae6cb527c66b40c45daa48fa72ec9b62d26ff1b2e3b8b9d55255'),
        ('D-P9-020',
         '0cd43275768d3c42afe0c6a33e69d6099fd09b7f17c95391f2de7fe6d97e09d9'),
        ('D-P9-021',
         '8913a335d220de309e13df1ef728ae910520460fc73cafa9af8207b4cf858714'),
        ('D-P9-022',
         'e8e14822f4599348f82db3fbf220995312894693526a7e7f213fa9da070d0a17'),
        ('D-P9-030',
         'f7a0c63cb29a85ad3788973b36f389292d3c9d02b2a42189d74142b4643ee6a4'),
        ('D-P9-031',
         '8fdc10bc48ea76f49b1807a07e0d19a2eb0df1b172f50b287678bb0333468de0'),
        ('D-P9-032',
         '616afcbff9e7c79b729ab19dd012fc19022a327172a46617716adabd02700550'),
        ('D-P9-033',
         'f6c133d1871657d304b97c8976079b9a13085ae083661d30981ea194016e7d40'),
        ('D-P9-036',
         '0707c03a29b4df12a0feb2cc0c028011a7b58b8703562acf0e9be7a469707c4c'),
        ('D-P9-037',
         'bcdf17ccc98c703746f6cd4d7827fe2d919faf9d1ffe8945843008ee382b3abc'),
        ('D-P9-038',
         'b96c94cd96624e9fd39df3847b89f7c39b1158fd47e15c65a3b34484b6cec1ea'),
        ('D-P9-039',
         '95f0cc7c5553fcf86300ee8ab97e1959e0839fccfd439fcb6581944f7260bfd9'),
        ('D-P9-040',
         '1140aa091490d7f83a7076e30fe192a9b5885b094f9641d8f7252598b08a9ec5'),
        ('D-P9-041',
         '1a6c215625f8f253b9e5c790979b3a597191bbfba23244efd201e4d9694330a2'),
        ('D-P10-001',
         '7b7cfe91f4e373a3180072ecf9e88be3aa90d35e9dc0d5e386035404f6d63c9d'),
        ('D-P10-002', '9634e12dd780174e454a04113b872312fa618841e250c1ccdcaa12247d8eee6c'),
        ('D-P10-003', 'c238372d8ae877963544a31b0b0f83ad372173341c632acdb8a8dcb08932f90c'),
        ('D-P10-004', 'b59687ec9d77f6c2f0f92affdd2bb51d02c3b48f355cc613c7247a46a8500034'),
        ('D-P10-005', 'bda2e609dcc375031b5c3bfdf414aa85339511b1f5502ae4220b848e843414c9'),
        ('D-P10-006', 'ccc4080c13d59c33ef0ac12056de330feff30132f603a320d7bb6509ffe138b2'),
        ('D-P10-007', '89638087ebb41dcb3d7f055be32e55c6a04407f826446e0ea90f4884fd165e73'),
        ('D-P10-008', '6fe95b5b792f1da18d1d2e919599f190b634e70c3236fd91fe673ef5cdb8a2cd'),
        ('D-P10-009', '843e947d61fcca6c39e4467ffe640447a90c6352c002e10e16ed9ad290b5f7fa'),
        ('D-P10-010', 'e0a65695c54420679cdddb241e70f1ff3bb5a20bff759d0200ca052e352c7226'),
        ('D-P10-011', 'd834fc0ed6f598c1fee3b7ece3c71c9bbd9d16ff8163545b4df321075f84e722'),
        ('D-P10-012', '0a3d5e6e6bb68618d421da5abd1618cd5aea67d29ab2cd23647b9d328c3aa31d'),
        ('D-GOV-025',
         '2f808aa6ee67c50d23b176474cdfe78830179379e9c9ae61e3eac09e270e69e1'),
        ('D-GOV-026',
         'b89d26ea39fb09bc7ddf5010711985b763c045c2f75621cd448cf180e387d964'),
        ('D-GOV-028',
         'b4971d378b7eea3dc29c6235344081d22e01eabb24b0438e26afc119385a293a'),
        ('D-GOV-029',
         'd4509dc2ffc2e922500d13d9f7e2eab9a3c7669861bb9c4390355d8b3deff353'),
        ('D-GOV-030',
         '45911e870d354b4fb605329a8381ef475e1b02d4bc7dfaefa6d4ab3648044cff'),
        ('D-GOV-031',
         '0f4eee11a2751836bdbc22041620256a1211931128c83436b0e5681f440c1f2f'),
        ('D-GOV-032',
         'a6c73fb52233a20602233861325e441cd798aa8d0dfa57f86056692960457d70'),
        ('D-GOV-033',
         '526455c479f3a5319db77a2f0ecdc972f258fcc49babc03180c61e4bf01f7f80'),
        ('D-P11-001',
         'eed509f0050b21d89ba16432960d0414285a5428a80f2671fc7e449f3f0bd452'),
        ('D-P11-002',
         'a652110101ee2c28f1f2bb4d0cf799a85ceca5430e608b7fb27e42564644a175'),
        ('D-P11-003',
         '8a18cdc75a34b8ab109ad9c53bf09c478b6d75c9ef8bafe6c1c37e28daf20a81'),
    ):
        added_rows = [
            line for line in compact_plan.splitlines()
            if line.startswith("| " + decision_id + " |")
        ]
        _require(
            len(added_rows) == 1
            and hashlib.sha256(added_rows[0].encode("utf-8")).hexdigest()
            == expected_digest,
            "authorised added dashboard row drifted: " + decision_id,
        )
        compact_plan = compact_plan.replace(added_rows[0] + "\n", "", 1)
    _require(
        len(compact_plan.splitlines()) <= 190,
        "PROJECT_PLAN.md exceeded its 190-line dashboard content budget",
    )
    for forbidden in (
        "### Deliverables",
        "### Goal",
        "Slice definition of done",
        "Mandatory safety/risk panel",
        "Principal control assurance matrix",
        "QA audit risk log",
    ):
        _require(
            forbidden not in plan,
            "implementation/policy detail returned: " + forbidden,
        )
    _require(
        "current/PHASE_EVIDENCE.md" in plan,
        "project plan does not route to the fixed current evidence path",
    )
    closeout_links = _section(plan, "Authority and evidence links")
    _require(
        ("Phase 9B closeout",
         "history/phase-closeouts/PHASE9B_CLOSEOUT.md#phase-9b-closeout-panel")
        in MARKDOWN_LINK_RE.findall(closeout_links),
        "project plan does not route to the frozen Phase 9B closeout",
    )
    _require(
        ("Phase 10 opening",
         f"current/PHASE_EVIDENCE.md#{PHASE10_OPENING_ANCHOR}")
        in MARKDOWN_LINK_RE.findall(closeout_links),
        "project plan does not route to the Phase 10 opening",
    )
    _require(
        ("Phase 10 closeout", DP10_012_ROUTE)
        in MARKDOWN_LINK_RE.findall(closeout_links),
        "project plan does not route to the frozen Phase 10 closeout",
    )
    _require(
        ("Phase 11 opening", PHASE11_OPENING_ROUTE)
        in MARKDOWN_LINK_RE.findall(closeout_links),
        "project plan does not route to the Phase 11 opening",
    )
    _validate_plan_programme(plan)
    _validate_owner_view(plan)
    _require(
        "CAPABILITY_MATRIX.md" in plan,
        "project plan does not route to the capability evidence map",
    )
    _require(
        "history/phase-closeouts/PHASE4_CLOSEOUT.md" in plan,
        "project plan does not route to the frozen Phase 4 closeout",
    )
    _require(
        "history/phase-closeouts/PHASE5_CLOSEOUT.md" in plan,
        "project plan does not route to the frozen Phase 5 closeout",
    )
    _require(
        "phase-evidence/PHASE4_CANONICAL_STATE.md" not in plan,
        "project plan routes to the retired descriptive Phase 4 path",
    )

    rows: dict[int | str, dict[str, object]] = {}
    for line in _section(plan, "Phase status").splitlines():
        cells = _cells(line) if line.startswith("|") else []
        if len(cells) != 4 or cells[0] in {"Phase", "---:"}:
            continue
        _require(
            re.fullmatch(r"\d+(?:[A-Z])?", cells[0]) is not None,
            "invalid project phase row: " + cells[0],
        )
        match = re.fullmatch(
            r"(\d+)/(\d+) (evidenced|accepted exits)"
            r"(; one deferred, unmet obligation)?",
            cells[2],
        )
        _require(match is not None, "invalid phase exit status: " + cells[2])
        phase = int(cells[0]) if cells[0].isdigit() else cells[0]
        _require(
            phase not in rows,
            "duplicate project phase row: {}".format(phase),
        )
        rows[phase] = {
            "count": int(match.group(1)),
            "total": int(match.group(2)),
            "status_term": match.group(3),
            "deferred_obligation": bool(match.group(4)),
            "state": cells[3],
        }

    _require(
        set(rows) == set(PHASE_TOTALS),
        "project phase rows must be 0–8, 9A, 9B, 10 and 11",
    )
    for phase, total in PHASE_TOTALS.items():
        _require(rows[phase]["total"] == total, "phase total drifted: {}".format(phase))
        expected_term = "accepted exits" if phase == 6 else "evidenced"
        _require(
            rows[phase]["status_term"] == expected_term,
            "phase exit-status term drifted: {}".format(phase),
        )
        _require(
            rows[phase]["deferred_obligation"] == (phase == 6),
            "phase deferred-obligation status drifted: {}".format(phase),
        )
    _require(rows[4]["count"] == 6, "Phase 4 must show six evidenced exits")
    _require(
        rows[4]["state"] == "Complete — accepted 2026-07-28",
        "Phase 4 must be closed with the accepted date",
    )
    _require(
        rows[5]["count"] == 4
        and rows[5]["state"] == "Complete — accepted 2026-08-01",
        "Phase 5 must be closed with all four accepted exits",
    )
    _require(
        rows[6]["count"] == 4
        and str(rows[6]["state"])
        == "Complete — accepted 2026-09-05",
        "Phase 6 must remain closed at four accepted and one deferred exit",
    )
    _require(
        {phase for phase, row in rows.items() if row["state"] == "Open"} == {11},
        "Only Phase 11 may be open under D-P11-001",
    )
    _require(
        rows[7]["count"] == 4
        and rows[7]["state"] == "Complete — accepted 2026-09-27",
        "Phase 7 must be closed at four evidenced exits",
    )
    _require(
        rows[8]["count"] == 4
        and rows[8]["state"] == "Complete — accepted 2026-10-03",
        "Phase 8 must be closed at four evidenced exits",
    )
    _require(
        rows["9A"]["count"] == 4
        and rows["9A"]["state"] == "Complete — accepted 2026-10-09",
        "Phase 9A must stay closed at four evidenced exits",
    )
    _require(
        rows["9B"]["count"] == 6
        and rows["9B"]["state"] == "Complete — accepted 2026-12-04",
        "Phase 9B must be closed at six evidenced exits",
    )
    _require(
        rows[10]["count"] == 5
        and rows[10]["state"] == "Complete — accepted 2026-12-14",
        "Phase 10 must be closed at five evidenced exits under D-P10-012",
    )
    _require(
        rows[11]["count"] == 1,
        "Only Exit 11-5 is evidenced under D-P11-003",
    )
    preamble = direct_section_content(plan, "Project Plan", level=1)
    _require(
        DP10_009_STATUS in _semantic_text(preamble),
        "the D-P10-009 bounded closure is missing",
    )
    _require(
        ("Phase 9A is closed at 4/4 under D-P9-010 for its frozen "
         "reference-only scope. " + PHASE9B_CURRENT_STATUS + " "
         + PHASE11_CURRENT_STATUS)
        in _semantic_text(preamble),
        "project-plan Phase 9 or 10 closeout or Phase 11 opening status drifted",
    )
    return rows


def _validate_phase9_exit_allocation(plan: str, evidence: str) -> None:
    """Bind unchanged criteria and the separately accepted exits."""
    section = _section(plan, "Phase 9A and 9B exit conditions")
    table_lines = [
        line for line in section.splitlines() if line.startswith("| ")
    ]
    expected_length = 4 + len(EXPECTED_PHASE9A_EXITS) + len(
        EXPECTED_PHASE9B_EXITS
    )
    _require(
        len(table_lines) == expected_length,
        "Phase 9 split plan exit table row count drifted",
    )
    first_b = 2 + len(EXPECTED_PHASE9A_EXITS)
    a_rows = [_cells(line) for line in table_lines[:first_b]]
    b_rows = [_cells(line) for line in table_lines[first_b:]]
    _require(
        a_rows[:2] == [
            ["Phase 9A exit", "Original exit", "Exact criterion"],
            ["---", "---:", "---"],
        ]
        and b_rows[:2] == [
            ["Phase 9B exit", "Original exit", "Exact criterion"],
            ["---", "---:", "---"],
        ],
        "Phase 9 split plan table structure drifted",
    )
    for phase, rows, expected in (
        ("9A", a_rows[2:], EXPECTED_PHASE9A_EXITS),
        ("9B", b_rows[2:], EXPECTED_PHASE9B_EXITS),
    ):
        actual = [
            (row[0], row[1], _semantic_text(row[2]))
            for row in rows
            if len(row) == 3
        ]
        _require(
            actual == list(expected),
            "Phase {} original-exit mapping or criterion drifted".format(phase),
        )

    evidence_section = _section(evidence, "Reallocated Phase 9 requirements")
    evidence_rows = [
        _cells(line)
        for line in evidence_section.splitlines()
        if line.startswith("| ")
    ]
    _require(
        len(evidence_rows) == 2 + len(EXPECTED_PHASE9A_EXITS)
        and evidence_rows[:2] == [
            ["Phase 9A exit", "Status", "Exact criterion"],
            ["---", "---", "---"],
        ]
        and [
            (row[0], row[1], _semantic_text(row[2]))
            for row in evidence_rows[2:]
            if len(row) == 3
        ]
        == [
            (
                exit_id,
                {
                    "9A-1": PHASE9A_EXIT1_STATUS,
                    "9A-2": PHASE9A_EXIT2_STATUS,
                    "9A-3": PHASE9A_EXIT3_STATUS,
                    "9A-4": PHASE9A_EXIT4_STATUS,
                }.get(exit_id, "Pending"),
                criterion,
            )
            for exit_id, _, criterion in EXPECTED_PHASE9A_EXITS
        ],
        "Phase 9A evidence criteria or accepted-exit status drifted",
    )
    flat = _semantic_text(section)
    for clause in (
        "nine criteria in the accepted Phase 9 gate control the two phases",
        "Exit 6 has two acceptance duties",
        "All nine requirements continue to apply",
        "Each acceptance duty has one phase owner",
        "Phase 9A technical proof does not clear a production package or "
        "output",
        "all chair and support families necessary for the agreed Core "
        "release candidate",
        "It does not include all Templot families or post-Core capabilities",
        "neutral ChairDefinition",
        "independent engineering reference chain",
        "Exact Templot 556b execution and output are optional supporting "
        "evidence",
        "provenance, rights, transactional-export and performance controls "
        "continue to apply",
        "D-P9-012 accepts only Exit 9B-2 on 2026-10-11",
        "D-P9-015 accepts only Exit 9B-5 on 2026-10-13",
        "D-P9-017 accepts only Exit 9B-4 on 2026-10-13",
        "D-P9-039 accepts only Exit 9B-1 on the reviewed export routes",
        "D-P9-040 accepts only Exit 9B-3 for the turnout software in the test conditions",
        PHASE9B_CURRENT_STATUS,
    ):
        _require(
            clause in flat,
            "Phase 9 split boundary drifted: " + clause,
        )
    for identity, exit_number in (("D-P9-037", 6), ("D-P9-039", 1), ("D-P9-040", 3)):
        targets = [
            target for label, target in MARKDOWN_LINK_RE.findall(section)
            if label == identity
        ]
        _require(
            targets == [
                "current/PHASE_EVIDENCE.md"
                f"#phase-9b-exit-{exit_number}-acceptance-panel",
            ],
            f"Phase 9 split Exit 9B-{exit_number} acceptance route drifted",
        )
    _require(
        "regenerate" not in flat.lower()
        and "constituent" not in flat.lower(),
        "Phase 9 planning reintroduced an unapproved chair term or verb",
    )



def _validate_phase9_research_boundaries(
    evidence: str, licensing: str, provenance: str,
) -> None:
    """Keep research permission and production duties in their owners."""
    sections = (
        (
            "decision", evidence,
            "D-P9-003 Phase 9A research sequencing panel — 2026-10-03",
            (
                "Phase 9A can use frozen, provenance-recorded Templot5 "
                "revision 556b S1/REA inputs for bounded reference-only research",
                "This project decision gives no third-party permission "
                "or positive rights finding",
                "Research inputs that affect output must keep that "
                "dependency role",
                "The comparison oracle stays separate and available under "
                "its frozen contract",
                "Phase 9A stays Open at 0/4. Phase 9B stays Not started at "
                "0/6. Every exit stays Pending",
                "Output stays private-development and project status stays unknown",
                "This cycle includes no chair implementation",
                "All 24 risk dispositions, owners, deadlines and controls "
                "stay the same",
            ),
        ),
        (
            "licensing", licensing, "Phase 9A reference-only research",
            (
                "Every Templot-derived field keeps exact provenance and "
                "reference-only status",
                "The neutral TrackTemplate ChairDefinition stays "
                "canonical",
                "The research package and its outputs stay "
                "private-development and must not have project-cleared "
                "status",
                "Research data and outputs stay local and untracked "
                "without separate redistribution authority",
                "A known restriction on the proposed research use makes "
                "that use Blocked",
                "each output-affecting Templot-derived input needs one "
                "of these recorded dispositions",
                "independent confirmation with an accepted evidence chain",
                "replacement by project-cleared evidence",
                "an explicit compatible rights and provenance disposition "
                "for the intended use",
                "show acceptance under all applicable package, "
                "non-copyright-rights, dependency-manifest and release "
                "gates",
                "Independent confirmation alone gives no permission under "
                "a licence or another party's rights",
                "No production dependency with project-cleared status may "
                "have reference-only, NC, NOASSERTION, unknown or "
                "incompatible status",
                "The final production package must pass each affected "
                "qualification check after an input change",
            ),
        ),
        (
            "provenance", provenance, "Phase 9A research-input provenance",
            (
                "Each Templot-derived field must identify the archive hash, "
                "source-member hash, exact locator and derivation inputs",
                "It must keep templot_reference_data and reference-only status",
                "A research input that affects geometry is output-affecting "
                "for the private research package and output",
                "Record that role separately from the frozen comparison-only oracle",
                "Do not change the blocked production manifest or oracle "
                "lineage to report the new research role",
                "The research package needs its own complete dependency "
                "record before use",
                "Independent confirmation or replacement must keep the "
                "historical Templot lineage",
                "No path silently changes research data into "
                "independently evidenced prototype facts or gives a "
                "package production clearance",
            ),
        ),
    )
    for owner, document, heading, clauses in sections:
        section = _semantic_text(direct_section_content(document, heading))
        for clause in clauses:
            _require(
                clause in section,
                "Phase 9 research " + owner + " boundary drifted: " + clause,
            )


def _validate_phase9_terms(terminology: str) -> None:
    """Keep the five owner-approved meanings and unresolved terms distinct."""
    section = _section(terminology, "ASD-STE100 project terminology")
    rows: dict[str, str] = {}
    seen_terms: set[str] = set()
    for line in section.splitlines():
        if not line.startswith("| "):
            continue
        cells = _cells(line)
        if len(cells) != 2:
            continue
        if cells[0] == "---":
            continue
        term = _semantic_text(cells[0])
        _require(
            term.casefold() not in seen_terms,
            "Phase 9 technical term row duplicated: " + term,
        )
        seen_terms.add(term.casefold())
        rows[term] = _semantic_text(cells[1])
    expected = {
        "Chair": (
            "A chair is a railway support fitting that TrackTemplate "
            "represents. It supports and locates a rail at a sleeper, "
            "timber or other applicable support. An accepted "
            "ChairDefinition gives its exact type, geometry, components "
            "and rail interface."
        ),
        "Chair component": (
            "A chair component is one named part of a chair definition "
            "or chair assembly. Examples are a base or plinth, seat, jaw, "
            "rib, fillet, key, fastening or interface component."
        ),
        "Procedural chair geometry": (
            "Procedural chair geometry is derived chair geometry that "
            "TrackTemplate constructs deterministically from accepted "
            "ChairDefinition data and named chair components. It is not "
            "retained Part geometry, an opaque mesh or a hand-drawn "
            "final body."
        ),
        "Procedural chair generator": (
            "A procedural chair generator is the TrackTemplate software "
            "path that constructs procedural chair geometry from an "
            "accepted ChairDefinition."
        ),
        "Construct": (
            "Create derived chair geometry from accepted canonical "
            "chair-definition data. The operation does not change that "
            "canonical data."
        ),
        "Regenerate": (
            "Do an evidence workflow again. Replace its retained result."
        ),
    }
    for term, meaning in expected.items():
        _require(
            rows.get(term) == meaning,
            "Phase 9 technical meaning drifted: " + term,
        )
    _require(
        all(term.casefold() != "constituent" for term in rows)
        and "ordinary chair" in terminology.lower()
        and "The chair terms do not define “ordinary chair”" in terminology,
        "Phase 9 chair terminology resolved an excluded term",
    )


def _validate_performance_host_sources(
    performance_sop: str,
    validation: str,
) -> None:
    """Keep the exact-host performance authority in its two owning units."""
    performance_sop_flat = _semantic_text(performance_sop)
    validation_flat = _semantic_text(validation)
    for source_name, source_text in (
        ("PERFORMANCE_SOP", performance_sop_flat),
        ("VALIDATION", validation_flat),
    ):
        for required_clause in (
            "linux-x86_64-flatpak-freecad-1.1.1",
            "linux-x86_64-flatpak-freecad-1.1.3",
            "linux-x86_64-flatpak-freecad-1.1.3-py3.13.13-qt6.11.1",
            "D-GOV-010",
            "authorise only",
            "supply candidate",
            "A subsequent decision can admit only a performance result from "
            "one of these profiles",
            "schema-2",
            "1.1.1 report from 2026-08-02 is a schema-1 report",
            "does not have a host_profile_id field",
            "qualified-runtime contract hash",
            "identify the exact host profile for FreeCAD 1.1.1",
            "as 1.1.1 evidence",
            "one exact host profile",
            "admit no performance result",
            "baseline",
            "do not accept Exit 4",
        ):
            _require(
                required_clause in source_text,
                source_name + " performance host boundary drifted: "
                + required_clause,
            )
        _require(
            "do not identify the exact host profile for FreeCAD 1.1.1"
            not in source_text,
            source_name + " performance host boundary drifted: identify the "
            "exact host profile for FreeCAD 1.1.1 (contradicted)",
        )
    _require(
        "independently shows the effect of the host profile and the "
        "TrackTemplate effect" in performance_sop_flat,
        "PERFORMANCE_SOP performance host boundary drifted: independently "
        "shows the effect of the host profile and the TrackTemplate effect",
    )
    _require(
        "independently shows both effects. These are the host-profile effect "
        "and the TrackTemplate effect" in validation_flat,
        "VALIDATION performance host boundary drifted: independently shows "
        "the effect of the host profile and the TrackTemplate effect",
    )
    _require(
        "project qualifies a subsequent host profile, this does not "
        "authorise performance evidence from that profile"
        in performance_sop_flat,
        "PERFORMANCE_SOP performance host boundary drifted: project qualifies "
        "a subsequent host profile, this does not authorise performance "
        "evidence from that profile",
    )
    _require(
        "Qualification of a subsequent host profile does not authorise its "
        "performance evidence" in validation_flat,
        "VALIDATION performance host boundary drifted: project qualifies a "
        "subsequent host profile, this does not authorise performance evidence "
        "from that profile",
    )
    _require(
        "previous 1.1.1-only validator rejected the 1.1.3 test result"
        in validation_flat
        and "D-GOV-007 does not admit this test result as Exit 4 evidence"
        in validation_flat,
        "VALIDATION admitted the rejected 1.1.3 test result",
    )
    for required_clause in (
        "profile_id",
        "identifies the measurement method, not the record schema",
        "schema_version value is 2",
    ):
        _require(
            required_clause in performance_sop_flat,
            "PERFORMANCE_SOP performance schema boundary drifted: "
            + required_clause,
        )
    for required_clause in (
        "validator examines new schema-2 results",
        "rejects schema 1",
        "host_profile_id value that is not a string",
        "result set that contains two host profiles",
    ):
        _require(
            required_clause in validation_flat,
            "VALIDATION performance schema boundary drifted: "
            + required_clause,
        )
    _require(
        "ID and FreeCAD version of the exact host profile"
        in performance_sop_flat,
        "PERFORMANCE_SOP performance host boundary drifted: ID and FreeCAD "
        "version of the exact host profile",
    )
    _require(
        "ID and FreeCAD version of its exact host profile" in validation_flat,
        "VALIDATION performance host boundary drifted: ID and FreeCAD version "
        "of its exact host profile",
    )
    _require(
        "claim that TrackTemplate performance became better, compare results "
        "from one exact host profile" in performance_sop_flat,
        "PERFORMANCE_SOP performance comparison drifted: compare results "
        "from one exact host profile",
    )
    _require(
        "Use one exact host profile to compare TrackTemplate performance"
        in validation_flat,
        "VALIDATION performance comparison drifted: use one exact host "
        "profile",
    )


def _validate_performance_direction_sources(
    performance_sop: str,
    terminology: str,
    current_evidence: str,
) -> None:
    """Keep D-GOV-008 history and D-GOV-009 bounded."""
    heading = "Phase 6 Exit 4 comparison direction"
    _require(
        '<a id="phase-6-exit-4-comparison-direction"></a>\n\n## '
        + heading in performance_sop,
        "D-GOV-008 performance-direction anchor or heading is missing",
    )
    direction = _section(performance_sop, heading)
    direction_flat = _semantic_text(direction)
    for required_clause in (
        "accepts the PR #50 performance series as the comparison baseline",
        "83deda4bdb01c5c5677f568ac62625572b19c3bce313af515ba4fa6b9840298a",
        "f370b029bb4c1ce34987dc025a741185e233df04",
        "linux-x86_64-flatpak-freecad-1.1.3",
        "phase6-transition-edit-validate-export-profile-v1",
        "For each of the 31 interior stations, the API does a 240-step Simpson "
        "integration from station zero",
        "3.263 ms of process CPU time for each preview regeneration",
        "profile recorded 0.144 seconds for integration and 0.163 seconds for "
        "the preview sampler",
        "zero-origin integration is a measured cost during Edit",
        "One preview batch function can calculate all preview displacement "
        "values without zero-origin integration at each interior station",
        "must do all new calculation work during measured Edit",
        "must add no work to Validate, Export, a warm cycle, cleanup, or an "
        "unmeasured boundary",
        "does not measure process launch, module import, fixture construction, "
        "dialog opening, or document disposal at the end",
        "must add no work to other setup or teardown that the profile does not "
        "measure",
        "Code inspection must show that the candidate does all new product "
        "work during measured Edit",
        "If inspection does not give sufficient proof, stop the cycle",
        "result is FAIL if measured Edit does not include all new candidate "
        "work",
        "tracktemplate/presentation/transition_preview.py",
        "tracktemplate/domain/alignment.py",
        "preserve the scalar alignment API",
        "Preview points must agree with their oracle within 1.0e-10 mm",
        "Exact validation, DXF bytes, manifest bytes, hashes, and diagnostics "
        "must not change",
        "Do not add a cache that the evidence does not make necessary",
        "Do not add a runtime dependency or a public API",
        "must use 12 paired blocks",
        "Use the baseline first in six blocks",
        "Use the candidate first in the other six blocks",
        "Preserve all raw attempts",
        "Record the failure class before a replacement pair starts",
        "A product defect, invariant difference, or correctness failure gives "
        "a FAIL result and stops the cycle",
        "replacement is possible only for the failure class "
        "fixture-or-harness-defect or environment-or-profile-defect",
        "attempt with this failure must give no measurement for the comparison",
        "Record the failure class before replacement",
        "same block and the same recorded sequence",
        "For each numeric warm metric, calculate the median of the three "
        "measured warm cycles in one sample",
        "warm block value for that sample",
        "All warm-cycle correctness results must be PASS",
        "candidate minus baseline",
        "paired difference for process CPU time in Edit is negative in a "
        "minimum of 10 of the 12 blocks",
        "median of the paired differences for Edit wall time is negative",
        "medians of the paired differences for cold-journey CPU and wall time "
        "are negative",
        "The Level 2 cycle must use the no-displacement rule for Validate, "
        "Export, cleanup, all warm block values, all resource metrics, and the "
        "journey remainder",
        "median of its paired differences is more than its baseline MAD",
        "result is also FAIL if 10 or more paired differences are positive",
        "The Level 2 cycle must use condition 4 for RSS, RSS change, high-water "
        "RSS, and high-water RSS change in each measured stage and the full "
        "journey",
        "All discrete invariants must have results equal to the baseline "
        "results",
        "Code inspection must show that the candidate does all new product "
        "work during measured Edit",
        "New work in an unmeasured boundary gives FAIL",
        "One sample cannot give a PASS result",
        "Do not select a new rule after the project knows the candidate "
        "results",
        "makes no product change",
        "does not admit the baseline or a subsequent result as Exit 4 "
        "evidence",
        "Exit 4 stays Pending",
        "subsequent decision at Level 3 must admit the evidence",
    ):
        _require(
            required_clause in direction_flat,
            "D-GOV-008 performance direction drifted: " + required_clause,
        )
    boundary_marker = "The authorised product boundary at Level 2 is:"
    boundary_end = "The product change must preserve the scalar alignment API."
    _require(
        direction.count(boundary_marker) == 1 and boundary_end in direction,
        "D-GOV-008 authorised product boundary structure drifted",
    )
    boundary = direction.split(boundary_marker, 1)[1].split(boundary_end, 1)[0]
    authorised_product_paths = set(
        re.findall(r"`(tracktemplate/[^`]+)`", boundary)
    )
    _require(
        authorised_product_paths
        == {
            "tracktemplate/domain/alignment.py",
            "tracktemplate/presentation/transition_preview.py",
        },
        "D-GOV-008 authorised product path set drifted",
    )
    _require_links(
        direction,
        ((
            "PR #50 performance series",
            "benchmarks/2026-08-16-phase6-freecad-1.1.3-transition-"
            "pipeline-performance.md",
        ),),
        "D-GOV-008 baseline report link drifted",
    )

    terminology_flat = _semantic_text(terminology)
    for required_term in (
        "comparison baseline",
        "performance hypothesis",
        "comparison rule",
        "performance optimisation",
        "Zero-origin integration",
        "preview sampler",
        "preview regeneration",
        "preview batch function",
        "Simpson integration",
        "interior station",
        "endpoint calculation",
        "unmeasured boundary",
        "paired block",
        "paired difference",
        "first quartile",
        "median absolute deviation (MAD)",
        "Measurement noise",
        "no-displacement rule",
        "warm block value",
        "resource metric",
        "High-water RSS",
        "journey remainder",
        "discrete invariant",
        "Setup",
        "Teardown",
    ):
        _require(
            required_term in terminology_flat,
            "D-GOV-008 performance terminology drifted: " + required_term,
        )
    for meaning_clause in (
        "A preview batch function calculates all preview displacement values "
        "in one function",
        "A paired difference is the candidate value minus the baseline value "
        "in one paired block",
        "If an ordered sample has an odd number of values, its median is the "
        "middle value",
        "If an ordered sample has an even number of values, its median is the "
        "sum of the two middle values divided by two",
        "Python statistics.quantiles(..., method='inclusive') gives a first "
        "quartile",
        "High-water RSS is the maximum RSS that the profiler records",
        "A resource metric is an RSS, RSS change, high-water RSS, or high-water "
        "RSS change in a performance record",
        "A journey remainder is the full-journey CPU or wall time minus the "
        "measured operation times",
    ):
        _require(
            meaning_clause in terminology_flat,
            "D-GOV-008 performance terminology meaning drifted: "
            + meaning_clause,
        )

    panel_heading = "Phase 6 Exit 4 performance-direction panel"
    _require(
        '<a id="phase-6-exit-4-performance-direction-panel"></a>\n\n## '
        + panel_heading in current_evidence,
        "D-GOV-008 panel anchor or heading is missing",
    )
    panel = _section(current_evidence, panel_heading)
    panel_flat = _semantic_text(panel)
    for required_clause in (
        "9169b7e7beec5cf614b8a5284db0f97367728def",
        "Phase 6 has 2/5 accepted exits",
        "Exit 4 is Pending",
        "D-GOV-008 is the next decision ID",
        "accepts this series as the comparison baseline",
        "must collect new samples in paired blocks",
        "block must have a baseline sample and a candidate sample",
        "must not use the 1.1.1 report to claim that TrackTemplate performance "
        "became better",
        "fixture-or-harness-defect",
        "selects a performance hypothesis for zero-origin integration in the "
        "preview sampler",
        "approximately 88% of the sampler time in the profile",
        "must use 12 paired blocks",
        "Preserve all raw attempts",
        "product defect, invariant difference, or correctness failure gives a "
        "FAIL result and stops the cycle",
        "replacement is possible only for the failure class "
        "fixture-or-harness-defect or environment-or-profile-defect",
        "attempt with this failure must give no measurement for the comparison",
        "warm block value for that sample",
        "All warm-cycle correctness results must be PASS",
        "Use the no-displacement rule for Validate, Export, cleanup, all warm "
        "block values, all resource metrics, and the journey remainder",
        "Use the same rule for RSS, RSS change, high-water RSS, and high-water "
        "RSS change",
        "result is FAIL if measured Edit does not include all new candidate "
        "work",
        "One sample cannot give a PASS result",
        "defines a comparison rule and not a product budget",
        "makes no product change",
        "does not admit the PR #50 baseline or a subsequent result as Exit 4 "
        "evidence",
        "Exit 4 stays Pending",
        "subsequent decision at Level 3 must admit the evidence",
    ):
        _require(
            required_clause in panel_flat,
            "D-GOV-008 evidence panel drifted: " + required_clause,
        )

    for risk_clause in (
        "PR-15 — deferred cost",
        "QA-R04 — no product performance budget",
        "PR-22 — authority transfer",
        "PR-13 — repository or evidence loss",
        "all unmeasured boundaries",
        "High / Mitigate / Partial. The disposition does not change",
        "High / Remove / Effective for the current bounded scope. The "
        "disposition does not change",
        "Critical / Mitigate / Effective for the current bounded scope. The "
        "disposition does not change",
    ):
        _require(
            risk_clause in panel_flat,
            "D-GOV-008 risk panel drifted: " + risk_clause,
        )

    for conformance_clause in (
        "Documentation conformance",
        "local Issue 9 source",
        "This is the official source",
        "TrackTemplate UK English spelling directive",
        "reference/PERFORMANCE_SOP.md",
        "reference/TERMINOLOGY.md",
        "five new performance-term rows",
        "reference/PROJECT_PLAN.md",
        "reference/current/PHASE_EVIDENCE.md",
        "reference/current/gate-decisions.json",
        "Issue 9 conformance stays Unknown for other live prose",
    ):
        _require(
            conformance_clause in panel_flat,
            "D-GOV-008 conformance scope drifted: " + conformance_clause,
        )

    for review_clause in (
        "Two reviewers who did not make the change must examine one exact "
        "candidate",
        "performance reviewer must examine the baseline and performance "
        "hypothesis",
        "reviewer must examine the comparison rule, no-displacement rule, and "
        "unmeasured boundaries",
        "governance reviewer must examine authority, evidence, documentation, "
        "and preservation",
        "The two reviews must find no blocking condition before the project "
        "merges the candidate",
        "pull request and completion report must record the results",
        "panel must not change after those reviews",
    ):
        _require(
            review_clause in panel_flat,
            "D-GOV-008 review gate drifted: " + review_clause,
        )

    decision_marker = (
        "> **D-GOV-008 — Accept the Exit 4 comparison baseline and "
        "performance direction**"
    )
    _require(
        panel.count(decision_marker) == 1,
        "D-GOV-008 quoted owner decision is missing or duplicated",
    )
    decision_quote = panel.split(decision_marker, 1)[1]
    decision_quote_flat = _semantic_text(
        "\n".join(
            line[2:] if line.startswith("> ") else ""
            for line in decision_quote.splitlines()
            if line.startswith(">")
        )
    )
    for decision_clause in (
        "I accept the PR #50 FreeCAD 1.1.3 series as the comparison baseline",
        "I select one performance hypothesis",
        "I authorise a Level 2 change in the preview sampler",
        "rule uses 12 paired blocks on the exact 1.1.3 host profile",
        "candidate must add no work to an unmeasured boundary",
        "Inspection must show that the candidate does all new product work "
        "during measured Edit",
        "product defect, invariant difference, or correctness failure gives "
        "FAIL and stops the cycle",
        "replacement is possible only for the failure class "
        "fixture-or-harness-defect or environment-or-profile-defect",
        "attempt with this failure must give no measurement for the comparison",
        "Level 2 cycle must record the sequence before measurements start",
        "same block and the same recorded sequence",
        "This decision makes no product change",
        "does not admit the PR #50 baseline or a subsequent result as Exit 4 "
        "evidence",
        "Exit 4 stays Pending",
        "Phase 6 stays at 2/5 accepted exits",
        "subsequent decision at Level 3 must admit the evidence before owner "
        "acceptance of Exit 4",
    ):
        _require(
            decision_clause in decision_quote_flat,
            "D-GOV-008 quoted owner decision drifted: " + decision_clause,
        )

    _require_links(
        panel,
        (
            (
                "PR #50 performance series",
                "../../benchmarks/2026-08-16-phase6-freecad-1.1.3-transition-"
                "pipeline-performance.md",
            ),
            (
                "comparison-direction section",
                "../../PERFORMANCE_SOP.md#phase-6-exit-4-comparison-direction",
            ),
            (
                "local Issue 9 source",
                "../../external/asd-ste100/README.md",
            ),
        ),
        "D-GOV-008 panel link drifted",
    )

    for required_term in (
        "retained negative evidence",
        "exhausted performance direction",
        "baseline-attribution investigation",
        "measurement area",
        "attribution series",
        "attribution noise floor",
        "attribution materiality rule",
        "unattributed remainder",
    ):
        _require(
            required_term in terminology_flat,
            "D-GOV-009 performance terminology drifted: " + required_term,
        )
    for meaning_clause in (
        "Retained negative evidence is preserved evidence from a candidate "
        "with a FAIL comparison result or a required invariant difference",
        "An exhausted performance direction is a performance hypothesis that "
        "has sufficient retained negative evidence to stop new product work "
        "in that direction",
        "A baseline-attribution investigation measures one accepted operator "
        "journey and reports each measurement area without a product change",
        "An attribution series is a set of process samples from that "
        "investigation",
        "Three values give the attribution noise floor",
        "They are the Edit CPU MAD for the baseline, the Edit CPU MAD for "
        "attribution, and the maximum of the calibrated instrumentation "
        "overhead",
        "The noise floor is the highest of these three values",
        "The attribution materiality rule gives PASS when the first quartile "
        "for an applicable measurement area is higher than that floor",
        "An unattributed remainder is measured journey time that is not part "
        "of a different measurement area",
    ):
        _require(
            meaning_clause in terminology_flat,
            "D-GOV-009 performance terminology meaning drifted: "
            + meaning_clause,
        )

    followup_heading = "Phase 6 Exit 4 baseline-attribution direction"
    _require(
        '<a id="phase-6-exit-4-baseline-attribution-direction"></a>\n\n## '
        + followup_heading in performance_sop,
        "D-GOV-009 direction anchor or heading is missing",
    )
    followup_direction = _section(performance_sop, followup_heading)
    followup_direction_flat = _semantic_text(followup_direction)
    for required_clause in (
        "D-GOV-009 records the D-GOV-008 performance direction as exhausted "
        "for new product work for Phase 6 Exit 4",
        "D-GOV-008 stays Accepted as the authority for its comparison "
        "baseline, performance hypothesis, comparison rule, and first boundary "
        "at Level 2",
        "Preserve the two subsequent results from Level 2 as retained negative "
        "evidence",
        "The two results are not improvement evidence",
        "They are not Exit 4 evidence",
        "Do not make a third preview-sampler change",
        "new polynomial, approximation, cache, or other variation of the "
        "D-GOV-008 hypothesis",
        "does not show sufficient measured cost in a different measurement "
        "area that is not part of the D-GOV-008 preview-sampler boundary",
        "D-GOV-009 investigation used the accepted Edit journey on FreeCAD 1.1.3",
        "reported these measurement areas",
        "accepted Edit journey on FreeCAD 1.1.3",
        "Canonical-state and state-construction work",
        "Preview and sampler construction",
        "Coin binding or scene-graph replacement",
        "GUI processing",
        "unattributed remainder",
        "retained record contains the exact host profile, source state, "
        "workload, method, measurement boundary, and instrumentation overhead",
        "reports a measurement area as Unknown when the evidence does not show "
        "a TrackTemplate product boundary or an architectural boundary",
        "investigation changed no product source",
        "made no performance optimisation",
        "result is direction-selection evidence only",
        "D-GOV-011 uses this result to select one different performance "
        "hypothesis",
        "does not change the D-GOV-008 comparison rule",
        "does not do either retained comparison again",
        "defines no product performance budget and does not accept Exit 4",
    ):
        _require(
            required_clause in followup_direction_flat,
            "D-GOV-009 direction drifted: " + required_clause,
        )

    canonical_heading = "Phase 6 Exit 4 canonical-record direction"
    _require(
        '<a id="phase-6-exit-4-canonical-record-direction"></a>\n\n## '
        + canonical_heading in performance_sop,
        "D-GOV-011 direction anchor or heading is missing",
    )
    canonical_direction = _section(performance_sop, canonical_heading)
    canonical_direction_flat = _semantic_text(canonical_direction)
    for required_clause in (
        "D-GOV-011 selects one performance hypothesis in the measured canonical "
        "area of Edit",
        "route reads the selected canonical record three times before the write",
        "necessary check reads it one more time after the write",
        "remove only two repeated reads before the write",
        "keep one live read before the write and the read after the write",
        "tracktemplate/adapters/freecad/transition_state.py",
        "one live state for the stale-edit-base and stable-identity checks",
        "During object mapping, it must use the same state for the selected "
        "object",
        "object-mapping check must still read other canonical records",
        "still reject a duplicate stable identity",
        "public read and update contracts must not change",
        "Do not add a cache",
        "Do not move a record read to selection, setup, teardown, preview, "
        "Coin, or GUI processing",
        "preserve canonical state and transaction semantics",
        "preserve one-unit Undo/Redo",
        "persistence, lifecycle, cleanup, exact validation, deterministic "
        "export, diagnostics, and failure recovery",
        "do the exact attribution method in D-GOV-009 again on clean protected "
        "main",
        "linux-x86_64-flatpak-freecad-1.1.3-py3.13.13-qt6.11.1",
        "new baseline series of 10 processes and a new attribution series of "
        "10 processes",
        "attribution materiality rule in D-GOV-009",
        "Record the 12-block comparison sequence before a product change",
        "six baseline-first blocks and six candidate-first blocks",
        "new process for each sample",
        "full accepted journey for Edit, Validate, Export, warm reuse, "
        "correctness, lifecycle, output, and cleanup",
        "Process CPU time for Edit is lower in at least 10 of 12 paired blocks",
        "median paired difference is negative",
        "median paired differences for Edit wall time and cold-journey CPU "
        "and wall time are negative",
        "D-GOV-008 no-displacement rule to Validate, Export, cleanup, warm "
        "block values, resource metrics, and the journey remainder",
        "preview and sampler construction, Coin or scene-graph work, GUI "
        "processing, and the unattributed remainder",
        "measurement areas in D-GOV-009 in both samples of each paired block",
        "same test-owned instrumentation in both samples",
        "All discrete invariants and warm-cycle correctness results are equal "
        "to the baseline results",
        "product change removes the two repeated reads",
        "must add no work to an unmeasured boundary",
        "missing condition gives FAIL",
        "host-identity difference gives FAIL",
        "product defect or invariant difference gives FAIL and stops the cycle",
        "Preserve all attempts. Classify a failure before a replacement",
        "Do not select a new rule after the project knows the candidate results",
        "authorises one subsequent product change at Level 2 in this boundary",
        "makes no product change",
        "admits no performance result or Exit 4 evidence",
        "Exit 4 stays Pending",
        "subsequent owner decision at Level 3 is necessary before the owner can "
        "admit a "
        "subsequent result for Exit 4",
    ):
        _require(
            required_clause in canonical_direction_flat,
            "D-GOV-011 direction drifted: " + required_clause,
        )

    followup_panel_heading = "Phase 6 Exit 4 D-GOV-009 panel"
    _require(
        '<a id="phase-6-exit-4-d-gov-009-panel"></a>\n\n## '
        + followup_panel_heading in current_evidence,
        "D-GOV-009 panel anchor or heading is missing",
    )
    followup_panel = _section(current_evidence, followup_panel_heading)
    followup_panel_flat = _semantic_text(followup_panel)
    for required_clause in (
        "bbc90531813415ca966131351f668256cdca838f",
        "D-GOV-009 follows D-GOV-008",
        "does not change D-GOV-008",
        "does not change a retained comparison",
        "Phase 6 has 2/5 accepted exits",
        "Exit 4 is Pending",
        "Project status is unknown",
        "6e1a0c755d7872fe631332d4d1ce4330febdd81b",
        "044244345ea65b8a5ed99548be8f2f1f9f34537eddf813dbb7f92f9c4696f936",
        "temporary D-GOV-008 profile measured 50 preview regenerations",
        "recorded approximately 3.263 ms of process CPU time for one "
        "regeneration",
        "For the 50 regenerations, it recorded 0.144 seconds of integration "
        "process CPU time and 0.163 seconds of preview-sampling process CPU "
        "time",
        "Edit CPU was lower in only 9 of 12 paired blocks",
        "Twenty-two metrics had FAIL results",
        "no length limit and did not keep the 1.0e-10 mm preview-oracle "
        "tolerance in the full product domain",
        "64c167b424fefe604ada0b66deb435eaa32e924ff09c2265a3f9f9569382874b",
        "f402ef196ef78f287357f5484b47505a31a2799c3e6b2160053b6ae927d3a110",
        "73a236a44ce39d4ac8aace714dcac0e4c9f400bf030561718a9c77bf1301ec8b",
        "All 24 samples had PASS validation results",
        "Edit CPU was lower in only 5 of 12 paired blocks",
        "paired median difference was +2.923202 ms",
        "candidate median was approximately 10.71% higher",
        "Ten metrics had FAIL results",
        "The two retained results are not improvement evidence",
        "evidence does not show sufficient cost in a measurement area outside "
        "the D-GOV-008 preview-sampler boundary",
        "Exit 4 stays Pending",
        "local branch agent/phase6-exit4-preview-batch-performance contains "
        "the first candidate",
        "2026-08-23-phase6-exit4-simpson-polynomial-failed-comparison-01",
        "snapshot with checksum PASS results",
        "audit checks showed content identity",
        "Do not change this retained state as part of D-GOV-009",
        "Do not publish it",
        "Do not merge it",
        "Do not remove it",
        "two retained negative results are sufficient to stop new product "
        "work in the D-GOV-008 direction",
        "Do not make a third preview sampler, polynomial, approximation, "
        "cache, or other variation of the D-GOV-008 hypothesis",
        "No measured evidence shows sufficient cost in a measurement area "
        "outside the D-GOV-008 preview-sampler boundary",
        "next action is a bounded baseline-attribution investigation at Level "
        "1",
        "can report a result for each of these measurement areas if the "
        "architecture and the measurement method let it do this",
        "investigation is attribution only",
        "Do not start that investigation in this cycle",
        "subsequent Level 3 owner decision is necessary before a new Level 2 "
        "optimisation",
        "No risk state, treatment, severity, owner, deadline, or control "
        "effectiveness changes",
        "exact Edit cost in each measurement area stays Unknown",
        "internal result for the D-GOV-009 logical units is ASD-STE100 Issue 9 "
        "conforming",
        "This result is a TrackTemplate conformance assessment",
        "It is not external ASD certification, endorsement, or an official "
        "conformance assessment",
        "It does not include exact machine data",
        "It does not include unchanged live prose outside the named logical "
        "units",
        "It does not include frozen history",
        "Issue 9 conformance stays Unknown for other live prose",
        "Proceed with bounded conditions",
    ):
        _require(
            required_clause in followup_panel_flat,
            "D-GOV-009 evidence panel drifted: " + required_clause,
        )

    for risk_clause in (
        "PR-12 — stale or repeated direction",
        "PR-13 — repository or evidence loss",
        "PR-15 — deferred cost",
        "PR-16 — incomplete cache signature",
        "PR-22 — authority transfer",
        "QA-R04 — no product performance budget",
        "Critical / Mitigate / Effective for the current bounded scope",
        "High / Remove / Effective for the current bounded scope",
    ):
        _require(
            risk_clause in followup_panel_flat,
            "D-GOV-009 risk panel drifted: " + risk_clause,
        )

    for review_clause in (
        "new read-only QA, risk, evidence, validation, and documentation "
        "review of the exact candidate",
        "The reviewer who did not make the change must examine the evidence "
        "classes and the two retained negative results",
        "reviewer must also make sure that the change does not start the "
        "baseline-attribution investigation",
        "reviewer must make sure that the change does not admit Exit 4",
        "The project must not merge the candidate if the reviewer finds a "
        "blocking condition",
        "panel must not change after the exact-candidate review",
    ):
        _require(
            review_clause in followup_panel_flat,
            "D-GOV-009 review gate drifted: " + review_clause,
        )

    followup_marker = (
        "> **D-GOV-009 — Record the D-GOV-008 direction as exhausted and "
        "select baseline attribution**"
    )
    _require(
        followup_panel.count(followup_marker) == 1,
        "D-GOV-009 quoted owner decision is missing or duplicated",
    )
    followup_quote = followup_panel.split(followup_marker, 1)[1]
    followup_quote_flat = _semantic_text(
        "\n".join(
            line[2:] if line.startswith("> ") else ""
            for line in followup_quote.splitlines()
            if line.startswith(">")
        )
    )
    for decision_clause in (
        "D-GOV-008 stays Accepted as the authority",
        "D-GOV-009 after D-GOV-008",
        "Preserve the two subsequent Level 2 attempts as retained negative "
        "evidence",
        "The two results are not improvement evidence",
        "They are not Exit 4 evidence",
        "Do not make a third preview sampler, polynomial, approximation, "
        "cache, or other variation of that hypothesis",
        "Current measurements do not show sufficient cost in a measurement "
        "area outside the D-GOV-008 bounded preview-sampler work",
        "next action is a bounded Level 1 baseline-attribution "
        "investigation",
        "Report a result for each measurement area if the method lets the "
        "investigation do this",
        "investigation is attribution only",
        "Do not start the investigation in this cycle",
        "subsequent explicit Level 3 owner decision is necessary before a new "
        "Level 2 optimisation",
        "Phase 6 stays at 2/5 accepted exits",
        "Exit 4 stays Pending",
        "Project status stays unknown",
        "changes no product source, public API, railway mathematics, "
        "persistence, export behaviour, performance threshold, qualified host "
        "profile, or retained evidence",
        "gives no production authority, physical-output authority, "
        "project-cleared status, packaging, release, or tagging authority",
    ):
        _require(
            decision_clause in followup_quote_flat,
            "D-GOV-009 quoted owner decision drifted: " + decision_clause,
        )

    qualification_heading = (
        "Qualification panel and owner decision for the new exact FreeCAD "
        "1.1.3 host profile"
    )
    _require(
        '<a id="freecad-1-1-3-py31313-qt6111-qualification-panel"></a>\n\n'
        "## " + qualification_heading in current_evidence,
        "D-GOV-010 panel anchor or heading is missing",
    )
    qualification_panel = _section(current_evidence, qualification_heading)
    qualification_flat = _semantic_text(qualification_panel)
    for required_clause in (
        "dc750df93682b3b0fd5fdf79fa6fe94296a10697",
        "changes no TrackTemplate product source",
        "Phase 6 has 2/5 accepted exits",
        "Exit 4 is Pending",
        "Project status is unknown",
        "linux-x86_64-flatpak-freecad-1.1.3-py3.13.13-qt6.11.1",
        "revision 44987 (Git)",
        "145529fe741292ff0b3977a01195bf0247425794",
        "fa3ef6bebc139083246bd4fb6b8baf6a032a3b5bbb0a57479cb14d52bad733ae",
        "d7a54c855bce9f4fb7b00b33d43f0ecb1908af510f9147bcc9bc32f614a6bbad",
        "org.kde.Platform/x86_64/6.11",
        "org.kde.Sdk/x86_64/6.11",
        "CPython 3.13.13",
        "PySide6 6.11.1 with Qt 6.11.1",
        "OpenCASCADE 7.8.1",
        "SIM Coin 4.0.8",
        "runtime guard accepts this profile only when all of its exact_match "
        "data are equal to the reported data",
        "do not change the runtime guard",
        "do not qualify a different Flatpak package",
        "0a655275f30aa75c6c5de61e99ca675a832870fe705bfa3b8b448ef38002ab8c",
        "probe reported only the profile that D-GOV-010 identifies and zero "
        "mismatches",
        "Legacy and modular results were equal for both workflows",
        "zero open documents after cleanup",
        "eff5df685a7b37b98cb23a2f853f186aa03a014bda0d2ac19754b8d8fa296e88",
        "fcc98740aaaea626541d095f35d18e98a4b9bff72ce0968d71a5370e83f36865",
        "0c06db37b9bdab8114fe600b34dd62a3beb7af1adc2edc8622fe1eff006fded3",
        "e8bb482506b81ff0e328ffb64f3c37de820fe7a171e8247c866c2d1c38edaf77",
        "16fa438aba7fa967a134241087239a86c14f65a03ad48ea20ef086910cb80713",
        "fixture-or-harness-defect",
        "a4e7168492056439f78dde745b541dc778c82879ef5b8ef3f4568683a60bd54a",
        "d132f439fd0a1f144f2891d2789bbb0cdebe376500c1fb62508d90113cc09cca",
        "adc996312467c3bb821f04f88024e62983418aae5b7977760a3612edb337c25b",
        "bab8889d4e0e920bf5c72fbda11a2d925c86385e450da689dd0730aa8a831306",
        "6df27b7a89079588dfa5ca513ba7df42a7967edfb7ddf3c2eabad1fa017a78c7",
        "No TrackTemplate product source changes",
        "D-GOV-006 and its exact CPython 3.13.14 and PySide6/Qt 6.10.3 "
        "profile do not change",
        "D-GOV-007 authority for its two named profiles does not change",
        "D-GOV-010 authorises this profile to supply candidate evidence for "
        "performance in a subsequent cycle",
        "Each comparison must use one profile with an exact identity",
        "not a TrackTemplate before/after comparison with a result from a "
        "different exact profile",
        "This cycle records no performance measurement, comparison, or "
        "budget",
        "makes no new measurement from either D-GOV-008 result",
        "Both results are retained negative evidence",
        "D-GOV-009 stays the current Exit 4 direction",
        "must record a baseline for this profile",
        "This qualification does not start that investigation",
        "does not select an optimisation candidate and does not accept Exit "
        "4",
        "No risk state, treatment, severity, owner, deadline, or control "
        "effectiveness changes",
        "Issue 9 result for these logical units is Unknown",
        "Continue with bounded conditions",
    ):
        _require(
            required_clause in qualification_flat,
            "D-GOV-010 evidence panel drifted: " + required_clause,
        )

    for risk_clause in (
        "PR-01 — release workflow coverage",
        "PR-13 — repository or evidence loss",
        "PR-17 — persistence or migration corruption",
        "PR-22 — authority transfer",
        "QA-R03 — release GUI evidence",
        "QA-R04 — no product performance budget",
        "Critical / Mitigate / Effective for the current bounded scope",
        "High / Remove / Effective for the current bounded scope",
    ):
        _require(
            risk_clause in qualification_flat,
            "D-GOV-010 risk panel drifted: " + risk_clause,
        )

    for reviewed_path in (
        "reference/PROJECT_PLAN.md",
        "reference/VALIDATION.md",
        "reference/PERFORMANCE_SOP.md",
        "reference/contracts/phase1-compatibility.json",
        "reference/current/PHASE_EVIDENCE.md",
        "reference/current/gate-decisions.json",
    ):
        _require(
            reviewed_path in qualification_panel,
            "D-GOV-010 documentation scope drifted: " + reviewed_path,
        )

    for review_clause in (
        "A new reviewer did not make the change",
        "This reviewer must examine the exact host identity",
        "must also make sure that the change does not start D-GOV-009 "
        "baseline attribution",
        "must not change files",
        "must not merge the candidate after a BLOCK review result",
        "panel must not change after the exact-state review",
    ):
        _require(
            review_clause in qualification_flat,
            "D-GOV-010 review gate drifted: " + review_clause,
        )

    qualification_marker = (
        "> **D-GOV-010 — Qualify the new exact FreeCAD 1.1.3 host profile**"
    )
    _require(
        qualification_panel.count(qualification_marker) == 1,
        "D-GOV-010 quoted owner decision is missing or duplicated",
    )
    qualification_quote = qualification_panel.split(
        qualification_marker,
        1,
    )[1]
    qualification_quote_flat = _semantic_text(
        "\n".join(
            line[2:] if line.startswith("> ") else ""
            for line in qualification_quote.splitlines()
            if line.startswith(">")
        )
    )
    for decision_clause in (
        "qualify only "
        "linux-x86_64-flatpak-freecad-1.1.3-py3.13.13-qt6.11.1",
        "does not qualify all FreeCAD 1.1.3 hosts",
        "Keep the exact FreeCAD 1.1.1 profile qualified",
        "Keep the D-GOV-006 exact FreeCAD 1.1.3 profile qualified",
        "D-GOV-010 authorises this profile to supply candidate evidence for "
        "performance in a subsequent cycle",
        "Each comparison must use one profile with an exact identity",
        "For a TrackTemplate before/after comparison, do not use results from "
        "profiles with different exact identities",
        "Before the project claims that TrackTemplate performance changed on "
        "this profile, the D-GOV-009 investigation must record a baseline for "
        "this profile",
        "admits no performance result",
        "defines no performance budget",
        "does not start baseline attribution",
        "does not select an optimisation candidate",
        "does not accept Exit 4",
        "changes no product source, public API, railway mathematics, "
        "persistence, schema, export behaviour, qualified-host criterion, "
        "performance threshold, or evidence",
        "Phase 6 stays at 2/5 accepted exits",
        "Exit 4 stays Pending",
        "Project status stays unknown",
        "No risk disposition changes",
    ):
        _require(
            decision_clause in qualification_quote_flat,
            "D-GOV-010 quoted owner decision drifted: " + decision_clause,
        )

    selection_heading = "Phase 6 Exit 4 D-GOV-011 direction-selection panel"
    _require(
        '<a id="phase-6-exit-4-d-gov-011-direction-selection-panel"></a>\n\n'
        "## " + selection_heading in current_evidence,
        "D-GOV-011 panel anchor or heading is missing",
    )
    selection_panel = _section(current_evidence, selection_heading)
    selection_flat = _semantic_text(selection_panel)
    for required_clause in (
        "bd0c87a9e1c034e538d1cda5f978d305fa0cfaa2",
        "D-GOV-011 follows D-GOV-009 and D-GOV-010",
        "changes performance direction only",
        "changes no product source",
        "Phase 6 has 2/5 accepted exits",
        "Exit 4 is Pending",
        "Project status is unknown",
        "D-GOV-009 records the preview-sampler direction as exhausted",
        "D-GOV-010 qualifies the exact host for this evidence",
        "D-GOV-009 attribution record is completed and preserved",
        "attribution noise floor is 2.895891 ms",
        "first quartile of the canonical area was only 0.0731425 ms higher than "
        "that floor",
        "evidence does not report the cost of each operation in that area",
        "not improvement evidence or Exit 4 evidence",
        "77-entry SHA256SUMS check had a PASS result",
        "8e47cb21e4aa8fe4ec1706b60d0ec1c665e3a338d626e7d99fd62e105a31ba22",
        "196060f8d22ac3dcebec720beb77e779534d4371f1212e3da0849ee3f9826568",
        "9695a0d279a4f1472fcfd676a310a66382a0350b05b58b70a215d31cf9f0eee9",
        "02525791c17fa5630be57608543b7c0dfa3c7254cc22c623ff79c007e0a94880",
        "9928501e6460b68742f441f497be602de10596e33d772a65245efa1ee2549c71",
        "f706b4405db524d87bc50bfb36579482450ffa137c84546a502d66354a959d5c",
        "8414286cf783789afc5c079541438e1ff129c9e012163396842bc1607ea33aee",
        "52f141c5c45a9c5752d93d70aece9943e7b535bfde0804c53fc7b5d2cbad6388",
        "2026-08-23-phase6-exit4-attribution-preservation-01",
        "snapshot contains 6,519 files and 1,244 directories",
        "byte check found no difference between the source and snapshot",
        "manifest had a PASS result in the snapshot",
        "does not replace the retained negative-evidence snapshots",
        "linux-x86_64-flatpak-freecad-1.1.3-py3.13.13-qt6.11.1",
        "baseline series has 10 processes",
        "attribution series also has 10 processes",
        "Each process starts FreeCAD",
        "All correctness, deterministic-output, lifecycle, cleanup, and "
        "host-identity checks had PASS results",
        "Full Edit baseline",
        "29.571971 ms",
        "21.0001125 ms",
        "Canonical state and state construction",
        "3.126380 ms",
        "2.9690335 ms",
        "Preview and sampler construction",
        "1.9991765 ms",
        "1.95987775 ms",
        "Coin or scene-graph work",
        "0.3987415 ms",
        "0.38801125 ms",
        "GUI processing",
        "20.109802 ms",
        "19.804105 ms",
        "TrackTemplate product boundary is Unknown",
        "Unattributed remainder",
        "2.5621155 ms",
        "2.40463225 ms",
        "attribution noise floor is 2.895891 ms",
        "median of the calibrated instrumentation overhead is 0.01776712815 ms",
        "Its maximum is 0.0187707963 ms",
        "baseline and attribution series are not paired",
        "median differences are -1.0994865 ms for process CPU time and "
        "+22.4718825 ms for wall time",
        "application span for "
        "tracktemplate/application/transition_edit.py::edit_transition_length_mm",
        "tracktemplate/adapters/freecad/transition_state.py",
        "measurement subtracts the preview and ViewProvider refresh that occur "
        "in the application span",
        "does not include Coin work or the two calls for GUI processing that "
        "the method names",
        "selected record, apply_transition_edit calls read_transition_object",
        "object-mapping scan calls it for the selected record for a third time",
        "read after the write is necessary for the write check",
        "scan of the other canonical record is necessary for duplicate-identity "
        "rejection",
        "transaction and the property write are necessary for persistence and "
        "one-unit Undo/Redo",
        "product change must not replace the accepted calculation with the "
        "input length",
        "assessment identifies only one hypothesis from the measured cost, identified "
        "operation, and architecture",
        "Keep one live read of the selected record before the write",
        "state for the stale-base and stable-identity checks",
        "During object mapping, use the same state for the selected object",
        "removes two repeated reads of all selected-record data from the measured "
        "Edit route",
        "hypothesis has a different product boundary from D-GOV-008",
        "changes no preview sampler, railway calculation, polynomial, "
        "approximation, cache, Coin route, or GUI processing",
        "only permitted product file is "
        "tracktemplate/adapters/freecad/transition_state.py",
        "Do not change tracktemplate/application/transition_edit.py",
        "do the exact attribution method in D-GOV-009 again on clean protected "
        "main",
        "new baseline series of 10 processes and a new attribution series "
        "of 10 processes",
        "attribution materiality rule in D-GOV-009",
        "record the 12-block sequence before product work",
        "Six blocks use the baseline first",
        "Six blocks use the candidate first",
        "Process CPU time for Edit must be lower in at least 10 of 12 paired "
        "blocks",
        "D-GOV-008 no-displacement rule to Validate, Export, cleanup, warm "
        "block values, resource metrics, and the journey remainder",
        "same test-owned instrumentation in both samples",
        "must add no work to an unmeasured boundary",
        "No risk state, treatment, severity, owner, deadline, or control "
        "effectiveness changes",
        "size of a subsequent improvement is Unknown",
        "internal result for the D-GOV-011 logical units is ASD-STE100 Issue 9 "
        "conforming",
        "Issue 9 conformance stays Unknown for other live prose",
        "reviewer who did not make the change must examine the preserved "
        "evidence",
        "reviewer must not change files",
        "project must not merge the candidate after a BLOCK review result",
        "panel must not change after the exact-state review",
        "Proceed with bounded conditions",
    ):
        _require(
            required_clause in selection_flat,
            "D-GOV-011 evidence panel drifted: " + required_clause,
        )

    for reviewed_path in (
        "reference/PERFORMANCE_SOP.md",
        "reference/TERMINOLOGY.md",
        "reference/PROJECT_PLAN.md",
        "reference/current/PHASE_EVIDENCE.md",
        "reference/current/gate-decisions.json",
    ):
        _require(
            reviewed_path in selection_panel,
            "D-GOV-011 documentation scope drifted: " + reviewed_path,
        )

    for risk_clause in (
        "PR-12 — stale or repeated direction",
        "PR-13 — repository or evidence loss",
        "PR-15 — deferred cost",
        "PR-17 — persistence or migration corruption",
        "PR-22 — authority transfer",
        "QA-R04 — no product performance budget",
        "Critical / Mitigate / Effective (current bounded scope)",
        "High / Remove / Effective (current bounded scope)",
    ):
        _require(
            risk_clause in selection_flat,
            "D-GOV-011 risk panel drifted: " + risk_clause,
        )

    selection_marker = (
        "> **D-GOV-011 — Select one canonical-record performance hypothesis**"
    )
    _require(
        selection_panel.count(selection_marker) == 1,
        "D-GOV-011 quoted owner decision is missing or duplicated",
    )
    selection_quote = selection_panel.split(selection_marker, 1)[1]
    selection_quote_flat = _semantic_text(
        "\n".join(
            line[2:] if line.startswith("> ") else ""
            for line in selection_quote.splitlines()
            if line.startswith(">")
        )
    )
    for decision_clause in (
        "accept the retained attribution result in D-GOV-009 as "
        "direction-selection evidence only",
        "exact D-GOV-010 host is "
        "linux-x86_64-flatpak-freecad-1.1.3-py3.13.13-qt6.11.1",
        "median for process CPU time in the canonical measurement area is "
        "3.126380 ms",
        "first quartile is 2.9690335 ms",
        "only 0.0731425 ms higher than the attribution noise floor, which is "
        "2.895891 ms",
        "not improvement evidence",
        "not Exit 4 evidence",
        "select one performance hypothesis",
        "Read the selected canonical record one time before the write",
        "state for the stale-base and stable-identity checks",
        "During object mapping, use the same state for the selected object",
        "Keep the scan of other canonical records",
        "Keep the read after the write",
        "only permitted product file is "
        "tracktemplate/adapters/freecad/transition_state.py",
        "new ten-process baseline and ten-process attribution series",
        "attribution materiality rule in D-GOV-009",
        "Record the 12-block sequence before product work",
        "Process CPU time for Edit must be lower in at least 10 of 12 paired "
        "blocks",
        "Apply the D-GOV-008 no-displacement rule to all non-target stages",
        "Apply it to the other Edit measurement areas in D-GOV-009",
        "must add no work to an unmeasured boundary",
        "Preserve canonical state and transaction semantics",
        "Preserve one-unit Undo/Redo",
        "I authorise one subsequent product change at Level 2 in this adapter "
        "file",
        "Do not start it in this cycle",
        "Preserve D-GOV-008, D-GOV-009, D-GOV-010, the two retained negative "
        "results, and the attribution corpus",
        "makes no product change",
        "admits no performance result",
        "defines no product performance budget",
        "does not accept Exit 4",
        "Phase 6 stays at 2/5 accepted exits",
        "Exit 4 stays Pending",
        "Project status stays unknown",
        "No risk disposition changes",
        "gives no production authority",
        "gives no physical-output authority",
        "gives no project-cleared status",
        "gives no packaging, release, or tagging authority",
    ):
        _require(
            decision_clause in selection_quote_flat,
            "D-GOV-011 quoted owner decision drifted: " + decision_clause,
        )


def _validate_exit_conditions(
    plan: str,
    phase4_closeout: str,
    phase5_closeout: str,
    current_evidence: str,
) -> None:
    phase6_plan = _section(plan, "Phase 6 exit conditions")
    _require(
        "The table gives the results at Phase 6 closeout." in phase6_plan
        and ("The D-P6-008 improvement condition for this edit is no longer "
             "necessary before beta acceptance.") in phase6_plan,
        "project-plan Phase 6 closure route or historical scope drifted",
    )
    _require(
        ("D-P10-009", f"current/PHASE_EVIDENCE.md#{DP10_009_ANCHOR}")
        in MARKDOWN_LINK_RE.findall(phase6_plan),
        "project-plan Phase 6 closure route or historical scope drifted",
    )
    plan_states: list[str] = []
    for line in phase6_plan.splitlines():
        cells = _cells(line) if line.startswith("|") else []
        if len(cells) == 3 and cells[0] not in {"Exit condition", "---"}:
            plan_states.append(cells[1])

    phase4_section = phase4_closeout.split(
        "## Current Phase 4 exit-condition disposition",
        1,
    )[1]
    next_heading = phase4_section.find("\n## ")
    if next_heading >= 0:
        phase4_section = phase4_section[:next_heading]
    phase4_states: list[str] = []
    for line in phase4_section.splitlines():
        cells = _cells(line) if line.startswith("|") else []
        if len(cells) != 2 or cells[0] in {"Exit condition", "---"}:
            continue
        phase4_states.append(cells[1].split(":", 1)[0])

    expected_plan = [
        "Evidenced — owner-accepted 2026-09-05",
        "Evidenced — owner-accepted 2026-08-02",
        "Evidenced — owner-accepted 2026-08-15",
        "Deferred — unmet",
        "Evidenced — owner-accepted 2026-09-05",
    ]
    expected_phase4 = [
        "Evidenced",
        "Evidenced",
        "Evidenced",
        "Evidenced",
        "Evidenced",
        "Evidenced",
    ]
    _require(
        plan_states == expected_plan,
        "project-plan Phase 6 exit states drifted",
    )
    _require(
        phase4_states == expected_phase4,
        "frozen Phase 4 exit states drifted",
    )
    phase4_flat = " ".join(phase4_closeout.split())
    _require(
        "all six revised exit conditions" in phase4_flat.lower(),
        "frozen Phase 4 summary count drifted",
    )

    phase5_section = _section(
        phase5_closeout,
        "Final Phase 5 exit-condition disposition",
    )
    phase5_states: list[str] = []
    for line in phase5_section.splitlines():
        cells = _cells(line) if line.startswith("|") else []
        if len(cells) == 2 and cells[0] not in {"Exit condition", "---"}:
            phase5_states.append(cells[1])
    _require(
        phase5_states
        == [
            (
                "Accepted — Coin is selected for the demonstrated B16 "
                "Entry/Exit boundary using the retained correctness, editing, "
                "qualified FreeCAD, maintainability and descriptive "
                "2–32-object resource evidence"
            ),
            (
                "Accepted — one logical object and layer per transition, "
                "stable Entry/Exit identities and deterministic pointer "
                "mapping remain exact across the 2–32-object observations; "
                "no whole-layout claim is made"
            ),
            (
                "Accepted — edit, no-op, Undo/Redo, failure recovery and "
                "reopen retain compact objects and zero `Shape` properties "
                "without constructing exact `Part` geometry"
            ),
            (
                "Accepted — the owner explicitly accepts the demonstrated "
                "lifecycle and the confined one-empty-switch-child-per-object "
                "limitation at exact source commit "
                "`0f437f9de8c81f773a50e4b03c1ad6efd8a34169`"
            ),
        ],
        "frozen Phase 5 exit evidence drifted",
    )
    phase5_flat = " ".join(phase5_closeout.split())
    _require(
        "Closed — all 4/4 Phase 5 exits were accepted under D-P5-002 on "
        "2026-07-31, and Phase 5 was closed under D-P5-003 on 2026-08-01"
        in phase5_flat,
        "frozen Phase 5 closeout status drifted",
    )
    for anchor in (
        "phase-5-opening-panel",
        "phase-5-coin-renderer-and-editing-acceptance-panel",
        "phase-5-closeout-panel",
    ):
        _require(
            'id="{}"'.format(anchor) in phase5_closeout,
            "frozen Phase 5 panel is missing: " + anchor,
        )
    _require(
        "2026-08-01-phase5-closeout-01" in phase5_closeout
        and "QA-R01 remains closed" in phase5_closeout,
        "Phase 5 closeout backup condition is missing",
    )

    _require(
        "| D-P6-006 | 2026-09-05 | Accepted | The [decision]"
        "(history/phase-closeouts/PHASE6_CLOSEOUT.md"
        "#phase-6-exit-1-bounded-output-evidence-admission-panel) "
        "accepts Exit 1 for the agreed scope of the PR #63 comparison of "
        "Entry/Exit centrelines. Phase 6 advances to 3/5. Exits 4 and 5 stay "
        "Pending. All stated limitations and exclusions still apply. |" in plan,
        "D-P6-006 bounded Exit 1 acceptance decision row drifted",
    )
    _require(
        "| D-P6-007 | 2026-09-05 | Accepted | The [decision]"
        "(history/phase-closeouts/PHASE6_CLOSEOUT.md"
        "#phase-6-exit-5-preservation-evidence-admission-panel) "
        "accepts Exit 5 for continued legacy preservation in the bounded "
        "Entry/Exit slice. Phase 6 advances to 4/5. Exit 4 stays Pending. "
        "All retirement conditions and wider exclusions still apply. "
        "The owner authorises no removal. |" in plan,
        "D-P6-007 bounded Exit 5 acceptance decision row drifted",
    )
    _require(
        "| D-P6-008 | 2026-09-05 | Accepted | The [decision]"
        "(history/phase-closeouts/PHASE6_CLOSEOUT.md#phase-6-exit-4-deferral-panel) gives Exit 4 "
        "Deferred — unmet status. Its unchanged obligation stays mandatory "
        "before Phase 10 beta acceptance. "
        "Phase 6 keeps four accepted exits and one deferred, unmet obligation. "
        "The owner accepts only the bounded sequencing exposure. Phase closure "
        "and Phase 7 opening need different decisions. |" in plan,
        "D-P6-008 bounded deferral decision row drifted",
    )
    completion = _semantic_text(
        direct_section_content(
            current_evidence,
            "Completed baseline-attribution investigation for D-GOV-011",
        )
    )
    for fragment in (
        "1b29a1c82caf39fc329ecded3dd811fd1cd3ba24",
        "linux-x86_64-flatpak-freecad-1.1.3-py3.13.13-qt6.11.1",
        "each contained 10 samples",
        "All 20 samples gave PASS results for their correctness checks",
        "D-GOV-009 attribution materiality rule gave FAIL. That rule did "
        "not change",
        "first quartile was 3.057969 ms",
        "noise floor was 3.8645155 ms",
        "project made no product change and did not compare a candidate "
        "with the baseline",
        "0bcd0cc7e02c86e77fd2fd31893fe0f2c9b8476928bb01901d1c6fded6683bb8",
        "6f88ab16a3948b9ddd63670c90e56a9b4257491aee64b63c64c79ba866448060",
        "project owner accepted the result as retained negative evidence",
        "owner stopped the D-GOV-011 product direction",
        "Do not do the measurement again. Do not change the measurement rule",
        "Do not make the product change",
        "D-GOV-011 stays Accepted as initial authority",
        "Phase 6 stays at 2/5 accepted exits. Exit 4 stays Pending",
        "Risks do not change, and project status stays unknown",
        "selected next product boundary is bounded equivalent output from "
        "the B14/B15 and B16 Entry/Exit centrelines",
        "work includes exact validation and DXF export/import",
        "D-P6-001 authorises the bounded Level 2 work",
        "No new owner decision is necessary to start that work in a "
        "subsequent cycle",
        "It does not start the selected product work or accept an exit",
    ):
        _require(
            fragment in completion,
            "D-GOV-011 prerequisite completion drifted: " + fragment,
        )

    current_flat = " ".join(current_evidence.split())
    decision_quote_flat = " ".join(
        " ".join(
            line[2:] if line.startswith("> ") else ""
            for line in current_evidence.splitlines()
            if line.startswith(">")
        ).split()
    )
    _require(
        "Closed — owner-accepted 2026-09-05 under D-P6-009. "
        "The closeout has four accepted exits and one deferred, unmet "
        "obligation. "
        "The final count is 4/5 accepted exits. The owner accepted Exit 1 under "
        "D-P6-006 on 2026-09-05. The owner accepted Exit 2 under D-P6-002 "
        "on 2026-08-02. The owner accepted Exit 3 under D-P6-005 on "
        "2026-08-15. The owner accepted Exit 5 under D-P6-007 on "
        "2026-09-05. Under D-P6-008, the owner gave Exit 4 Deferred — unmet "
        "status on 2026-09-05" in current_flat,
        "frozen record does not preserve the accepted Phase 6 closeout state",
    )
    performance_section = _section(
        current_evidence,
        "B16 Entry/Exit edit-through-export performance",
    )
    performance_flat = " ".join(performance_section.split())
    _require(
        "This bounded Level 2 performance-evidence tranche" in performance_flat
        and "The complete cold journey was" in performance_flat
        and "does not establish an improvement beyond normal noise"
        in performance_flat
        and EXPECTED_PHASE6_PERFORMANCE_DISPOSITION in performance_flat
        and (
            "../../benchmarks/"
            "2026-08-02-phase6-transition-pipeline-performance.md"
        )
        in performance_section,
        "Phase 6 performance evidence boundary drifted",
    )
    current_performance_heading = "Performance evidence on FreeCAD 1.1.3"
    _require(
        '<a id="phase-6-performance-evidence-on-freecad-1-1-3"></a>\n\n'
        "## " + current_performance_heading in current_evidence,
        "current FreeCAD 1.1.3 performance anchor or heading is missing",
    )
    current_performance = _section(
        current_evidence,
        current_performance_heading,
    )
    current_performance_flat = " ".join(current_performance.split())
    for required_clause in (
        "f370b029bb4c1ce34987dc025a741185e233df04",
        "linux-x86_64-flatpak-freecad-1.1.3",
        "All samples use evidence schema 2",
        "full cold journey had a median of 142.912 ms",
        "full warm cycle for Validate and Export had a median of 10.417 ms",
        "correctness checks found no failure in the three cold journeys or "
        "nine warm cycles",
        "2026-08-16-phase6-freecad-1.1.3-transition-pipeline-performance.md",
        "83deda4bdb01c5c5677f568ac62625572b19c3bce313af515ba4fa6b9840298a",
        "cannot use the difference between these reports to claim that "
        "TrackTemplate performance became better",
        "risk dispositions do not change",
        "admits no evidence for Exit 4",
        "defines no performance budget",
        "Phase 6 stays at 2/5 accepted exits",
        "Exit 4 stays Pending",
    ):
        _require(
            required_clause in current_performance_flat,
            "current FreeCAD 1.1.3 performance evidence drifted: "
            + required_clause,
        )
    _require(
        "Phase 5 closeout" in current_evidence
        and "(PHASE5_CLOSEOUT.md)" in current_evidence,
        "current Phase 6 record does not link its frozen predecessor",
    )
    recovery_section = _section(
        current_evidence,
        "B16 Entry/Exit durable DXF recovery",
    )
    recovery_flat = " ".join(recovery_section.split())
    _require(
        "7acdab4f925592d49394960c76f7552e1b47be9d" in recovery_section
        and "versioned internal journal" in recovery_flat
        and "immediately after the first and second final links"
        in recovery_flat
        and "automatic recovery claim is therefore withdrawn" in recovery_flat
        and (
            "Phase 6 transition DXF qualified FreeCAD validation passed"
        )
        in recovery_section
        and "Phase 6 therefore remains 1/5 with Exit 3 Pending"
        in recovery_flat,
        "Phase 6 durable DXF recovery evidence boundary drifted",
    )
    recovery_rows = _structured_table_rows(
        recovery_section,
        (
            "Exit 3 required-before-exit condition",
            "Present evidence after this tranche",
        ),
        "Exit 3 recovery evidence status",
    )
    _require(
        recovery_rows == EXPECTED_EXIT3_RECOVERY_ROWS,
        "Exit 3 recovery evidence status drifted or implied acceptance",
    )
    staging_repair_section = _section(
        current_evidence,
        "B16 Entry/Exit staging-ownership repair",
    )
    staging_repair_flat = " ".join(staging_repair_section.split())
    _require(
        "284695784004320d541cd3fc5def4369e43c7f5c"
        in staging_repair_section
        and "25360f23fc8393517d8c3ab7145cf7812193dc94"
        in staging_repair_section
        and "recommended **Do not proceed** for Exit 3"
        in staging_repair_flat
        and "remaining `mkdir`-to-first-open ownership interval"
        in staging_repair_flat
        and "Content equivalence" in staging_repair_flat
        and "O_TMPFILE" in staging_repair_section
        and "linkat(AT_EMPTY_PATH)" in staging_repair_section
        and "internal v2 interruption journal" in staging_repair_flat
        and "That journal is also created anonymously" in staging_repair_flat
        and "journal is linked from its still-open descriptor"
        in staging_repair_flat
        and "`.new` remains only a reserved ambiguity detector"
        in staging_repair_flat
        and "no staging pathname or directory removal"
        in staging_repair_flat
        and "every file, identity, metadata value, and byte"
        in staging_repair_flat
        and "destination_changed=True" in staging_repair_section
        and "cleanup_complete=False" in staging_repair_section
        and "recoverable=False" in staging_repair_section
        and "No final output survives" in staging_repair_flat
        and "file appears in the process working directory"
        in staging_repair_flat
        and "both anonymous files have zero links before commit"
        in staging_repair_flat
        and "valid v2 journal" in staging_repair_flat
        and "changed its access time" in staging_repair_flat
        and "descriptor-relative non-reading metadata inspection"
        in staging_repair_flat
        and "preserves and rejects that item as unclaimable"
        in staging_repair_flat
        and "matching partial DXF" in staging_repair_flat
        and "lone v1 journal, and `.new` control" in staging_repair_flat
        and "They also preserve access time" in staging_repair_flat
        and "do not claim automatic recovery" in staging_repair_flat
        and "All pre-existing transaction-control residue remains preserved"
        in staging_repair_flat
        and "remain open Exit 3 technical gaps" in staging_repair_flat
        and (
            "Phase 6 remains 1/5 with Exit 2 alone Evidenced and "
            "owner-accepted. Exit 3 remains Pending"
        )
        in staging_repair_flat,
        "Phase 6 staging-ownership repair evidence drifted",
    )
    recovery_contract_heading = (
        "Phase 6 Exit 3 recovery-authority contract panel and owner decision"
    )
    _require(
        '<a id="phase-6-exit-3-recovery-authority-contract-panel"></a>\n\n'
        "## "
        + recovery_contract_heading
        in current_evidence,
        "D-P6-003 panel anchor or heading association is missing",
    )
    recovery_contract_section = direct_section_content(
        current_evidence,
        recovery_contract_heading,
    )
    recovery_contract_flat = " ".join(recovery_contract_section.split())
    for required_contract_clause in (
        "strict add-only, journal-free monotonic completion",
        "unpublished payloads in anonymous, creation-bound descriptors",
        "Before publication, abandonment consists only of closing owned "
        "anonymous descriptors",
        "Publication may only add an absent deterministic final pathname",
        "No published final file may be unlinked, renamed, rewritten, "
        "truncated, replaced",
        "Pathname-based rollback ends permanently at the first successful "
        "final link",
        "After any post-publication failure, every published final is "
        "preserved",
        "A later invocation may add only an absent exact counterpart",
        "inspection grants no deletion or replacement authority",
        "Success is reported only after the complete final pair and required "
        "durability state are independently revalidated as exact",
        "Substitution, ambiguity, collision, replay, inconsistency",
        "A race discovered after an addition leaves every published file "
        "untouched",
        "`cleanup_complete`, `recoverable`, `destination_changed`",
        "`recoverable=True` requires an independently revalidated exact "
        "zero-member, partial or complete destination",
        "A surviving published final on a failed invocation requires "
        "`cleanup_complete=False`",
        "Identical complete-pair reuse, deterministic bytes and filenames",
        "host or filesystem without every required anonymous-file",
        "Authenticating or verifying a pathname does not create authority to "
        "delete it",
        "POSIX pathname deletion has no expected-inode atomic condition",
        "Cross-process recovery means safe monotonic completion, not "
        "destructive cleanup",
        "TrackTemplate never removes foreign or uncertain destination state",
        "inert foreign residue",
        "Their presence neither permits nor prevents final-set completion",
        "Content equivalence establishes compatibility for reuse or addition "
        "only",
        "An exact regular partial pair may be completed instead of rejected",
        "collision policy is therefore defined per final member",
        "No accepted consumer requires exact-partial collision failure",
        "No material owner choice remains",
        "Automatic recovery is not present",
        "Prove pre-publication descriptor abandonment and interruption after "
        "each addition",
        "Prove post-addition races and next-invocation monotonic completion",
        "Phase 6 remains 1/5",
        "Exit 3 remains Pending",
        "No risk state, treatment, or effectiveness changes",
        "tracktemplate/adapters/export/transition_dxf.py",
        "tracktemplate/application/transition_export.py",
        "must stop without publication",
        "Freeze both export contract/result IDs",
        "identical output fingerprints and `created` result signatures",
        "generic storage framework, or runtime dependency",
    ):
        _require(
            required_contract_clause in recovery_contract_flat,
            "D-P6-003 recovery-authority contract or status boundary drifted",
        )
    _require_paragraph(
        recovery_contract_section,
        (
            "Panel recommendation: Proceed with bounded conditions. The "
            "fresh filesystem-security and architecture/API reviewers accept "
            "the strict add-only contract and later bounded Level 2 work. The "
            "governance and staff-level quality review finds no status, "
            "evidence or authority contradiction. No material owner choice or "
            "dissent remains."
        ),
        "D-P6-003 panel recommendation drifted",
    )
    recovery_contract_quoted = _blockquote_paragraphs(
        recovery_contract_section
    )
    _require(
        recovery_contract_quoted
        == [
            _semantic_text(
                "D-P6-003 — Select strict add-only, journal-free monotonic "
                "completion for Exit 3 recovery"
            ),
            _semantic_text(
                "At accepted main source state "
                "cee78cff84618c6a5be3be99714682f5822c814f, select strict "
                "add-only, journal-free monotonic completion as the required "
                "cross-process recovery-authority contract for the bounded B16 "
                "Entry/Exit DXF-and-manifest pair. A later bounded Level 2 "
                "tranche is authorised to recompute the exact expected pair. "
                "It may create unpublished payloads only in anonymous "
                "creation-bound descriptors. It may abandon unpublished work "
                "only by closing those descriptors."
            ),
            _semantic_text(
                "It may inspect existing finals without acquiring mutation "
                "authority. It may publish only by adding an absent final "
                "pathname without overwrite. The first successful final link "
                "permanently ends rollback. No published final may be unlinked, "
                "renamed, rewritten, truncated or replaced. Authenticating or "
                "verifying a pathname does not grant deletion authority. POSIX "
                "pathname deletion has no expected-inode atomic condition."
            ),
            _semantic_text(
                "After any post-publication failure, all published finals are "
                "preserved, including any exact partial or complete output "
                "pair. A later invocation may add only an absent exact "
                "counterpart. Success may be reported only after independent "
                "revalidation shows that the complete final pair is exact. "
                "Mismatch, non-regular finals, symbolic links, collision, "
                "replay, substitution, inconsistency, ambiguity or unsupported "
                "primitives fail closed without further mutation. Foreign or "
                "uncertain destination state is never removed."
            ),
            _semantic_text(
                "The cleanup_complete, recoverable, destination_changed, and "
                "related diagnostics must describe the state actually retained. "
                "recoverable=True is permitted only after independently "
                "revalidating an exact zero-member, partial or complete "
                "destination with safe retry or remaining add-only authority. "
                "Ambiguity, mismatch, uncertain durability, or an unsupported "
                "primitive remains non-recoverable. Any successful addition "
                "requires destination_changed=True. Any surviving published "
                "final on a failed invocation requires cleanup_complete=False."
            ),
            _semantic_text(
                "Identical complete-pair reuse, deterministic filenames and "
                "bytes, manifest schema and contract IDs, the two-file layout, "
                "no-overwrite behaviour and reuse-identical-or-fail collision "
                "refusal remain unchanged. One exact regular partial member may "
                "now be completed rather than treated as a collision. Phase 6 "
                "remains 1/5 and Exit 3 remains Pending until implementation, "
                "focused interruption/recovery evidence and a fresh Level 3 "
                "review to admit evidence."
            ),
            _semantic_text(
                "No product code is changed by this decision. It does not mark "
                "Exit 3 or another exit Evidenced or owner-accepted. It grants "
                "no production, physical-output, project-cleared, equivalence, "
                "GUI, operator, wider-family, performance, legacy-retirement, "
                "packaging, or release authority. It changes no risk state."
            ),
            _semantic_text(
                "It does not authorise post-publication unlink, rename, rewrite, "
                "truncation, replacement, or pathname-based rollback. It does "
                "not authorise reading or deleting pre-existing controls. It "
                "does not authorise mutation of foreign or uncertain destination "
                "state. It does not authorise deletion authority from equality, "
                "metadata, or pathname verification. It does not authorise "
                "output name, byte, schema, layout, contract/result ID, or "
                "collision-policy value changes. It adds no trust service, "
                "generic storage framework, or runtime dependency."
            ),
        ],
        "D-P6-003 exact owner decision drifted or was relocated",
    )
    implementation_heading = (
        "B16 Entry/Exit add-only DXF monotonic recovery"
    )
    implementation_section = direct_section_content(
        current_evidence,
        implementation_heading,
    )
    implementation_flat = _semantic_text(implementation_section)
    for required_implementation_clause in (
        "ccacb5ca638b1e3a79fb59107a97d90e9434f0d5",
        "exact regular partial pair raised "
        "transition-dxf-export-collision",
        "stages only absent payloads in anonymous creation-bound descriptors",
        "Historical journals, .new files and stage directories are inert",
        "no post-publication rollback, journal cleanup or final-path unlink "
        "route",
        "Phase 6 transition DXF export validation passed",
        "same created result signature as fresh creation",
        "interruption after each addition and next-invocation completion",
        "Completion occurs only after the required directory "
        "synchronisation",
        "fail-closed complete-pair preservation when synchronisation fails",
        "resolve-to-bind removal, and substitution",
        "Post-lock, initial-member, and post-addition substitution",
        "active-lock ambiguity",
        "Non-regular and byte-collision refusal",
        "observed descriptor closure during pre-publication abandonment",
        "A sentinel proves that normal publication makes no unlink, rename, "
        "replace, or rmdir call",
        "6861d0565a737615ec5b242aaa8d2b3efd51b0e22aad9d93fb929489a25fd861",
        "16de67625d952e9bb0c7c3f7891b30987f78d7c5878a9838999ab0909f131552",
        "7b2757bc3559013a2399df7efe6c25721288f8dad56b6cc05d93c2938c86c2b1",
        "8cff21c710de1da266d0a0c590cd90dc4edf46c37403275c146e2ffe5a9b3e9f",
        "Phase 6 transition DXF qualified FreeCAD validation passed",
        "Conditions 1 and 3 now have bounded evidence",
        "Condition 6 remains open",
        "not a decision to admit Exit 3 evidence or give owner acceptance",
        "Phase 6 remains 1/5 with only Exit 2 Evidenced and owner-accepted",
        "Exit 3 remains Pending",
        "PR-09, PR-13, PR-16, PR-22, and QA-R03 retain their existing states",
    ):
        _require(
            required_implementation_clause in implementation_flat,
            "Phase 6 add-only recovery implementation evidence drifted: "
            + required_implementation_clause,
        )
    interruption_section = direct_section_content(
        current_evidence,
        "B16 Entry/Exit surviving-host interruption cleanup",
    )
    interruption_flat = _semantic_text(interruption_section)
    for required_interruption_clause in (
        "49d9a85ee3f942a801c65f1cd051a2586ffa10d8",
        "anonymous staging descriptor remained open",
        "implementation-defect under D-P6-003 invariant 2",
        "A first independent security review then returned BLOCKED for "
        "retention",
        "TransitionDxfExportError instead of the original "
        "CleanupInterruption",
        "A second independent security review confirmed those paths but "
        "returned BLOCKED for retention",
        "retained regression reproduced [True, True] against that second "
        "reviewed state",
        "preserves the original KeyboardInterrupt, SystemExit, or custom "
        "direct BaseException type and value",
        "Each descriptor enters the outer ownership map immediately after "
        "open",
        "Cleanup attempts every observed invocation-owned anonymous "
        "descriptor",
        "completion and bound-directory cleanup routers also preserve an "
        "active direct interruption",
        "A failed or uncertain close is reported as cleanup-incomplete and "
        "non-recoverable",
        "The existing chained TransitionDxfExportError contains this report",
        "Publication is marked durability-uncertain before linkat",
        "It keeps that status until the directory fsync returns",
        "unchanged, clean, and recoverable diagnostic",
        "diagnostic is changed, not clean, and recoverable",
        "No exception class, public ID, receipt, filename, output byte, "
        "schema, or collision policy changes",
        "Phase 6 transition DXF export validation passed",
        "Phase 6 transition DXF qualified FreeCAD validation passed",
        "Process-kill, os._exit, and a second interruption",
        "Exit 3 remains Pending for a fresh Level 3 panel",
        "Phase 6 remains 1/5",
        "no risk or output authority changes",
    ):
        _require(
            required_interruption_clause in interruption_flat,
            "Phase 6 interruption cleanup evidence drifted: "
            + required_interruption_clause,
        )
    _validate_transition_export_validation(_read(VALIDATION_PATH))
    current_section = _section(
        current_evidence,
        "Current Phase 6 exit-condition disposition",
    )
    current_rows: list[list[str]] = []
    for line in current_section.splitlines():
        cells = _cells(line) if line.startswith("|") else []
        if len(cells) == 2 and cells[0] not in {"Exit condition", "---"}:
            current_rows.append(cells)
    _require(
        len(current_rows) == 5
        and [row[0] for row in current_rows]
        == [
            (
                "The selected slice has equivalent exact validation and "
                "production output for the agreed bounded work"
            ),
            "No transient production objects leak into the editable document",
            "Export is deterministic and failure-safe",
            (
                "Editing resource use improves beyond normal noise, with "
                "complete end-to-end cost accounted for"
            ),
            (
                "The legacy path remains available until parity and "
                "project-owner acceptance permit removal"
            ),
        ]
        and [row[1] for row in current_rows] == EXPECTED_PHASE6_DISPOSITIONS
        and "D-P6-008 gives Exit 4 Deferred — unmet status without acceptance. "
        "Its unchanged obligation for the bounded Entry/Exit scope is "
        "mandatory before Phase 10 beta acceptance"
        in _semantic_text(current_section),
        "Phase 6 exits do not match the accepted 4/5 dispositions",
    )
    exit1_heading = "Phase 6 Exit 1: panel and owner decision"
    _require(
        '<a id="phase-6-exit-1-bounded-output-evidence-admission-panel">'
        "</a>\n\n## " + exit1_heading in current_evidence,
        "D-P6-006 panel anchor or heading association is missing",
    )
    exit1_section = direct_section_content(current_evidence, exit1_heading)
    exit1_flat = _semantic_text(exit1_section)
    for fragment in (
        "e1ab8a9fdbde29d5e0fe953ff678b33d9a55e3d7",
        "bec649dff77c3889e186980c0bd3190f5a8c85b5",
        "independent read-only QA/risk review before the owner decision",
        "Proceed with bounded conditions",
        "eight named Entry/Exit centreline cases in PR #63 and the "
        "additional standalone resolution check",
        "fixed numerical comparison limit is 1e-8 mm",
        "Sampling, integration, and import errors each have a different limit",
        "does not give an absolute error bound for every ideal curve",
        "linux-x86_64-flatpak-freecad-1.1.3-py3.13.13-qt6.11.1",
        "No severity, treatment, owner, deadline, or control effectiveness "
        "changes",
        "D-GOV-011 stays FAIL retained negative evidence",
        "panel did not require another measurement",
    ):
        _require(
            fragment in exit1_flat,
            "D-P6-006 evidence-admission panel drifted: " + fragment,
        )
    _require(
        _blockquote_paragraphs(exit1_section) == [
            _semantic_text(EXPECTED_EXIT1_ACCEPTANCE_SCOPE),
            _semantic_text(EXPECTED_EXIT1_ACCEPTANCE_AUTHORITY),
            _semantic_text(EXPECTED_EXIT1_ACCEPTANCE_EXCLUSIONS),
        ],
        "D-P6-006 panel exact owner decision drifted or was relocated",
    )
    exit5_heading = (
        "Phase 6 Exit 5: panel and owner decision — 2026-09-05"
    )
    _require(
        '<a id="phase-6-exit-5-preservation-evidence-admission-panel">'
        "</a>\n\n## " + exit5_heading in current_evidence,
        "D-P6-007 panel anchor or heading association is missing",
    )
    exit5_section = direct_section_content(current_evidence, exit5_heading)
    exit5_flat = _semantic_text(exit5_section)
    for fragment in (
        "7d312839152e038f36619faabc9aee80ccda7137",
        "89ab7ee6f6444456f26928fd0abf66e049df78f5",
        "51dc8cc1b3803b870649cb6292fbb1ae6bfbd5dc10733c1e5611892cdaa4e088",
        "3ac26e395a8d4eacb1ae6108c12986932fbce94bb2f8d398ee0ec80c0706a848",
        "independent read-only QA/risk review before the owner decision",
        "Proceed with bounded conditions",
        "tools/phase3_transition_pilot.py",
        "linux-x86_64-flatpak-freecad-1.1.3-py3.13.13-qt6.11.1",
        "No severity, treatment, owner, deadline, or control effectiveness "
        "changes",
        "Current evidence identifies no materially new performance hypothesis",
        "The project selected no further product work. No owner decision "
        "is ready",
    ):
        _require(
            fragment in exit5_flat,
            "D-P6-007 preservation panel drifted: " + fragment,
        )
    _require(
        _blockquote_paragraphs(exit5_section) == [
            _semantic_text(
                EXPECTED_EXIT5_ACCEPTANCE_AUTHORITY + " "
                + EXPECTED_EXIT5_ACCEPTANCE_EXCLUSIONS
            ),
        ],
        "D-P6-007 panel exact owner decision drifted or was relocated",
    )
    deferral_heading = (
        "Phase 6 Exit 4: deferral panel and owner decision — 2026-09-05"
    )
    _require(
        '<a id="phase-6-exit-4-deferral-panel"></a>\n\n## '
        + deferral_heading in current_evidence,
        "D-P6-008 panel anchor or heading association is missing",
    )
    deferral_section = direct_section_content(
        current_evidence, deferral_heading,
    )
    deferral_flat = _semantic_text(deferral_section)
    for clause in (
        "dbd3d061fb2fdd4522d769dd04c36d063cf918d9",
        "a9308b37a2d70bd489ff2496dde194d70fed995a",
        "independent read-only architecture and QA/risk challenge before "
        "the owner decision",
        "Proceed with bounded conditions",
        "prerequisite gave FAIL under the unchanged materiality rule",
        "No risk severity, state, treatment, or control effectiveness changes",
        "Richard keeps accountability and owns delivery until a named "
        "Phase 10 integration owner takes delivery responsibility",
        "Independent evidence review and Richard's acceptance are mandatory "
        "before "
        "Phase 10 beta acceptance",
        "No automatic extension is permitted",
        "exception applies only to migration step 6 and Stage M4 progression",
        "Before Phase 6 closeout, verify backup currency and coverage of "
        "the valuable evidence in all retained worktrees",
        "Phase 6 stays open at 4/5 accepted exits. Exit 4 is Deferred — unmet",
        "Phase 7 stays Not started. The owner accepts no performance result",
    ):
        _require(
            clause in deferral_flat,
            "D-P6-008 deferral panel drifted: " + clause,
        )
    _require(
        _blockquote_paragraphs(deferral_section)
        == [
            _semantic_text(paragraph)
            for paragraph in EXPECTED_EXIT4_DEFERRAL_QUOTE
        ],
        "D-P6-008 panel exact owner decision drifted or was relocated",
    )
    exit3_acceptance_heading = (
        "Phase 6 Exit 3 supported-model panel to admit evidence and owner "
        "decision"
    )
    _require(
        '<a id="phase-6-exit-3-supported-model-evidence-admission-panel">'
        "</a>\n\n## "
        + exit3_acceptance_heading
        in current_evidence,
        "D-P6-005 panel anchor or heading association is missing",
    )
    exit3_acceptance_section = direct_section_content(
        current_evidence,
        exit3_acceptance_heading,
    )
    exit3_acceptance_flat = _semantic_text(exit3_acceptance_section)
    for required_acceptance_clause in (
        "7198b05b6a4b7e4654b7d02d0bad4e5cf627a799",
        "PROCEED TO OWNER ACCEPTANCE WITH BOUNDED CONDITIONS",
        "There was no dissent",
        "No supported-model defect, unsafe recovery path, material evidence "
        "gap, or contradiction with D-P6-003/D-P6-004 was found",
        "No risk state, treatment, effectiveness, or disposition changes",
        "No product source, test oracle, schema, manifest, output byte, "
        "identifier, or railway behaviour changes",
        "fresh independent acceptance review",
        "exact-head protected CI",
        "preservation-audited protected-main integration",
    ):
        _require(
            required_acceptance_clause in exit3_acceptance_flat,
            "D-P6-005 evidence-admission panel drifted: "
            + required_acceptance_clause,
        )
    exit3_acceptance_quoted = _blockquote_paragraphs(
        exit3_acceptance_section
    )
    _require(
        exit3_acceptance_quoted
        == [
            _semantic_text(
                "D-P6-005 — Accept Phase 6 Exit 3 for the bounded B16 "
                "Entry/Exit exporter"
            ),
            _semantic_text(EXPECTED_EXIT3_ACCEPTANCE_SCOPE),
            _semantic_text(EXPECTED_EXIT3_ACCEPTANCE_COVERAGE),
            _semantic_text(
                EXPECTED_EXIT3_ACCEPTANCE_COVERAGE_CONTINUED
            ),
            _semantic_text(EXPECTED_EXIT3_ACCEPTANCE_LIMITATIONS),
            _semantic_text(EXPECTED_EXIT3_ACCEPTANCE_PRESERVATION),
            _semantic_text(EXPECTED_EXIT3_ACCEPTANCE_EXCLUSIONS),
        ],
        "D-P6-005 panel exact owner decision drifted or was relocated",
    )
    tt_doc_heading = (
        "TT-DOC-001 documentation-architecture panel and owner decision"
    )
    _require(
        '<a id="tt-doc-001-documentation-architecture-panel"></a>\n\n## '
        + tt_doc_heading
        in current_evidence,
        "TT-DOC-001 panel anchor or heading association is missing",
    )
    tt_doc_section = direct_section_content(current_evidence, tt_doc_heading)
    tt_doc_flat = _semantic_text(
        re.sub(r"^> ?", "", tt_doc_section, flags=re.MULTILINE)
    )
    for required_clause in (
        "f03818d71bce06c5cfb85da84d8f3f230e08b47c",
        "Phase 6 stays at 2/5",
        "No risk disposition or product authority changes",
        "reference/ENGINEERING_POLICY.md owns the documentation lifecycle and "
        "completion reports",
        "The panel examined all 28 skills",
        "No new skill or competing primary responsibility is necessary",
        "ASD-STE100 Simplified Technical English, Issue 9",
        "2025-01-15",
        "reference/TERMINOLOGY.md is the one project terminology owner",
        "official Issue 9 standard",
        "Some descriptive sentences have more than 25 words",
        "Full Issue 9 conformance of the live corpus is not verified",
        "Issue 9 conformance assessment for this candidate",
        "The review examined each full logical unit in this table",
        "The internal result for these logical units is ASD-STE100 Issue 9 "
        "conforming",
        "This result is a TrackTemplate conformance assessment",
        "It is not external ASD certification, endorsement, or an official "
        "conformance assessment",
        "It excludes exact machine data and externally controlled information",
        "It excludes unchanged live prose outside the named logical units",
        "It also excludes frozen history",
        "Two reviewers independently reviewed the exact candidate",
        "The architecture and Issue 9 review result was PASS WITH FINDINGS",
        "The quality review result was PASS WITH FINDINGS",
        "No reviewer found a blocking condition",
        "Issue 9 conformance is Unknown for unchanged live prose",
        "The reviewers did not change the candidate",
        "The same reviewers also examined previous candidate states",
        "Proceed with bounded conditions",
        "TT-DOC-001 — TrackTemplate Technical Documentation Profile",
        "owner view → canonical information → proof/provenance",
        "The owner view gives no project authority",
        "normative standard for canonical technical prose in English in the "
        "defined bounded scope",
        "All new prose in this bounded scope must obey the applicable ASD-STE100 "
        "Issue 9 requirements",
        "A reviewer must use the official standard for the linguistic review",
        "claims no S1000D conformance",
        "claims no external ASD certification, endorsement, or official "
        "conformance assessment",
        "changes no phase or exit status",
        "changes no risk disposition, product source, or product behaviour",
        "Exits 1, 4, and 5 stay Pending",
        "Project status stays unknown",
    ):
        _require(
            required_clause in tt_doc_flat,
            "TT-DOC-001 evidence panel drifted: " + required_clause,
        )
    expected_conformance_scope = {
        "AGENTS.md": ("completion-report requirement",),
        "reference/ENGINEERING_POLICY.md": (
            "TT-DOC-001 profile",
            "first paragraph",
            "completion-report section",
        ),
        "reference/PROJECT_PLAN.md": (
            "preamble",
            "current owner view",
            "TT-DOC-001 decision row",
            "authority links",
        ),
        "reference/CAPABILITY_MATRIX.md": (
            "first evidence limit",
            "DXF row",
        ),
        "reference/TERMINOLOGY.md": (
            "ASD-STE100 project terminology section",
        ),
        "reference/current/PHASE_EVIDENCE.md": (
            "TT-DOC-001 panel",
            "current-register paragraph",
        ),
        "reference/current/gate-decisions.json": (
            "human-readable TT-DOC-001 record",
            "Exact JSON data stays outside",
        ),
        "reference/LEARNING_FROM_EXPERIENCE.md": ("LFE-018 only",),
        "reference/AGENT_WORKFLOWS.md": (
            "TT-DOC-001 workflow-integration section",
        ),
        ".agents/skills/tracktemplate-change-validation/SKILL.md": (
            "profile preparation",
            "Issue 9 validation rules",
            "full output section",
        ),
        ".agents/skills/tracktemplate-context-recovery/SKILL.md": (
            "owner-view guidance",
            "recovery-report introduction",
        ),
        ".agents/skills/tracktemplate-continue/SKILL.md": (
            "full Owner acceptance pack section",
        ),
        ".agents/skills/tracktemplate-documentation-alignment/SKILL.md": (
            "profile preparation",
            "full report section",
        ),
        ".agents/skills/tracktemplate-documentation-review/SKILL.md": (
            "full preparation",
            "editing-rules",
            "output sections",
        ),
        (
            ".agents/skills/tracktemplate-documentation-review/references/"
            "document-ownership.md"
        ): ("two changed ownership rows",),
        (
            ".agents/skills/tracktemplate-documentation-review/references/"
            "writing-checklist.md"
        ): (
            "introduction",
            "full Ownership, Accuracy, and Concision sections",
        ),
        ".agents/skills/tracktemplate-quality-review/SKILL.md": (
            "full preparation and output sections",
        ),
        ".agents/skills/tracktemplate-technical-lead/SKILL.md": (
            "profile guidance in preparation and final handoff",
        ),
    }
    conformance_rows = _structured_table_rows(
        tt_doc_section,
        ("Path", "Full logical unit"),
        "TT-DOC-001 Issue 9 conformance scope",
    )
    _require(
        set(conformance_rows) == set(expected_conformance_scope),
        "TT-DOC-001 conformance-scope path set drifted",
    )
    for reviewed_path, scope_fragments in expected_conformance_scope.items():
        scope = conformance_rows[reviewed_path][1]
        _require(
            all(fragment in scope for fragment in scope_fragments),
            "TT-DOC-001 conformance scope changed: " + reviewed_path,
        )
    _require(
        "[official Issue 9 standard](https://www.asd-ste100.org/assets/files/"
        "ASD-STE100_ISSUE9.pdf)" in tt_doc_section,
        "TT-DOC-001 conformance review lost its official Issue 9 source",
    )
    spelling_heading = (
        "TT-DOC-002 UK English spelling-directive correction panel and owner "
        "decision"
    )
    _require(
        '<a id="tt-doc-002-uk-english-spelling-correction-panel"></a>\n\n## '
        + spelling_heading
        in current_evidence,
        "TT-DOC-002 panel anchor or heading association is missing",
    )
    spelling_section = direct_section_content(
        current_evidence,
        spelling_heading,
    )
    spelling_flat = _semantic_text(
        re.sub(r"^> ?", "", spelling_section, flags=re.MULTILINE)
    )
    for required_clause in (
        "54d5d8312429ededff83084a3bc39c8756729d19",
        "ASD-STE100 Simplified Technical English, Issue 9",
        "stays the normative standard",
        "Issue 9 Rule 1.14 permits a different spelling",
        "project owner gives the UK English spelling directive",
        "changes spelling only",
        "does not change vocabulary, grammar, approved meaning, part-of-speech, "
        "technical-term, or linguistic-review requirements",
        "reference/ENGINEERING_POLICY.md stays the one canonical owner of "
        "TT-DOC-001",
        "reference/TERMINOLOGY.md stays the one project owner",
        "does not add spelling entries to that register",
        "accepted TT-DOC-001 quotation and LFE-018 do not change",
        "changes only the previous spelling rule",
        "information order does not change: owner view → canonical information "
        "→ proof/provenance",
        "American English spelling is not necessary after this correction",
        "18-unit conformance table keeps the same path set",
        "original 18-unit conformance scope does not expand",
        "internal result for these six units is ASD-STE100 Issue 9 conforming",
        "TrackTemplate UK English spelling directive",
        "Issue 9 conformance stays Unknown for live prose outside",
        "ASD-STE100 review result was PASS WITH FINDINGS",
        "candidate obeys Issue 9 with the TrackTemplate UK English spelling "
        "directive",
        "governance review result was PASS WITH FINDINGS",
        "That review examined authority and preservation",
        "No reviewer found a blocking condition",
        "The reviewers did not change the candidate",
        "The same reviewers also examined previous candidate states",
        "The finding is that Issue 9 conformance stays Unknown for live prose "
        "outside the logical units in the two tables",
        "This decision changes no phase, exit, risk, or evidence acceptance",
        "Phase 6 stays at 2/5",
        "Exits 1, 4, and 5 stay Pending",
        "Project status stays unknown",
    ):
        _require(
            required_clause in spelling_flat,
            "TT-DOC-002 evidence panel drifted: " + required_clause,
        )
    expected_spelling_scope = {
        "reference/ENGINEERING_POLICY.md": (
            "full TT-DOC-001 profile",
        ),
        "reference/PROJECT_PLAN.md": (
            "current owner view",
            "TT-DOC-002 decision row",
        ),
        "reference/current/PHASE_EVIDENCE.md": (
            "TT-DOC-002 panel",
            "current-register paragraph",
        ),
        "reference/current/gate-decisions.json": (
            "human-readable TT-DOC-002 record",
            "Exact JSON data stays outside",
        ),
        ".agents/skills/tracktemplate-documentation-review/SKILL.md": (
            "full Editing rules section",
        ),
        (
            ".agents/skills/tracktemplate-documentation-review/references/"
            "writing-checklist.md"
        ): ("full Concision and tone section",),
    }
    spelling_rows = _structured_table_rows(
        spelling_section,
        ("Path", "Full logical unit that changed"),
        "TT-DOC-002 Issue 9 conformance scope",
    )
    _require(
        set(spelling_rows) == set(expected_spelling_scope),
        "TT-DOC-002 conformance-scope path set drifted",
    )
    for reviewed_path, scope_fragments in expected_spelling_scope.items():
        scope = spelling_rows[reviewed_path][1]
        _require(
            all(fragment in scope for fragment in scope_fragments),
            "TT-DOC-002 conformance scope changed: " + reviewed_path,
        )
    _require(
        "[official Issue 9 standard](https://www.asd-ste100.org/assets/files/"
        "ASD-STE100_ISSUE9.pdf)" in spelling_section,
        "TT-DOC-002 conformance review lost its official Issue 9 source",
    )
    compatibility_heading = (
        "FreeCAD 1.1.3 compatibility requalification panel and owner decision"
    )
    _require(
        '<a id="freecad-1-1-3-compatibility-requalification-panel"></a>\n\n'
        "## " + compatibility_heading in current_evidence,
        "D-GOV-006 panel anchor or heading association is missing",
    )
    compatibility_section = _section(
        current_evidence,
        compatibility_heading,
    )
    compatibility_flat = _semantic_text(
        re.sub(r"^> ?", "", compatibility_section, flags=re.MULTILINE)
    )
    for required_clause in (
        "724a3b79ab5b71025041e84eac3501a457b3fb76",
        "Phase 6 stays at 2/5",
        "exact 1.1.1 and 1.1.3 host profiles",
        "FreeCAD 1.1.2 and all other releases are not qualified",
        "linux-x86_64-flatpak-freecad-1.1.3",
        "145529fe741292ff0b3977a01195bf0247425794",
        "CPython 3.13.14",
        "PySide6/Qt 6.10.3",
        "OpenCASCADE 7.8.1",
        "SIM Coin 4.0.8",
        "Expected host-version difference with no TrackTemplate contract "
        "effect",
        "benchmark-output/validation-pipeline/20260815T195204447910Z/",
        "corrected standalone profile with 187 parsed files and 59 of 59 "
        "results",
        "benchmark-output/validation-pipeline/20260815T184826613031Z/",
        "1.1.3 transition host and GUI profile",
        "call_aQfBr45aDcefyiKCYr3AToMc",
        "the required argument for option '--pass' is missing",
        "result for the invocation without a --pass argument is "
        "fixture-or-harness-defect",
        "contract command --pass --require-qualified was not the command "
        "with exit code 1",
        "58bd07e3d79c706cdbb8c3cd41eb7cf2090c2d12437c197a05eb5a9945aeae69",
        "security issues in FCStd and file handling",
        "Each FreeCAD release before 1.1.3 has one or more of these issues",
        "1.1.1 functional compatibility decision",
        "not a security endorsement",
        "panel found no TrackTemplate compatibility defect",
        "cannot examine a packaged Workbench or Addon",
        "Timing differences are not defects or Phase 6 Exit 4 evidence",
        "changes no tracktemplate product module",
        "Phase 10 package.xml intent stays at exact 1.1.1",
        "PR-17 — persistence or migration corruption",
        "Continue with bounded conditions",
        "D-GOV-006 — Qualify the exact FreeCAD 1.1.3 host profile",
        "changes compatibility authority only",
        "Output stays private-development",
        "Project status stays unknown",
    ):
        _require(
            required_clause in compatibility_flat,
            "D-GOV-006 evidence panel drifted: " + required_clause,
        )
    compatibility_qualification = _semantic_text(
        direct_section_content(
            compatibility_section,
            "Qualification evidence",
            level=3,
        )
    )
    for required_clause in (
        "initial invocation used flatpak run --command=FreeCADCmd",
        "--pass option had no argument",
        "the required argument for option '--pass' is missing",
        "call_aQfBr45aDcefyiKCYr3AToMc",
        "result for the invocation without a --pass argument is "
        "fixture-or-harness-defect",
        "contract command --pass --require-qualified was not the command "
        "with exit code 1",
        "invocation with exit code 1 did not produce a runtime record",
        "Other runtime checks show that the installed host is the exact "
        "1.1.3 host profile",
        "After that, an invocation of the contract command qualified 1.1.3",
        "diagnostic command --pass=--require-qualified gave the same result "
        "as the contract command",
        "does not replace the contract command",
        "58bd07e3d79c706cdbb8c3cd41eb7cf2090c2d12437c197a05eb5a9945aeae69",
    ):
        _require(
            required_clause in compatibility_qualification,
            "D-GOV-006 qualification provenance drifted: "
            + required_clause,
        )
    compatibility_host_review = _semantic_text(
        direct_section_content(
            compatibility_section,
            "Official host review",
            level=3,
        )
    )
    for required_clause in (
        "FreeCAD 1.1.3 release",
        "security issues in FCStd and file handling",
        "Each FreeCAD release before 1.1.3 has one or more of these issues",
        "recommends that all users install 1.1.3",
        "1.1.1 functional compatibility decision",
        "not a security endorsement",
    ):
        _require(
            required_clause in compatibility_host_review,
            "D-GOV-006 official host security boundary drifted: "
            + required_clause,
        )
    compatibility_issue9 = direct_section_content(
        compatibility_section,
        "Issue 9 review",
        level=3,
    )
    for reviewed_path, scope_fragments in {
        "reference/TERMINOLOGY.md": (
            "three Host compatibility rows",
            "Qualify and Requalify technical-verb rows",
        ),
        "reference/PROJECT_PLAN.md": (
            "current owner view",
            "D-GOV-006 summary",
            "D-GOV-006 decision row",
            "compatibility authority link",
        ),
        "reference/VALIDATION.md": (
            "full FreeCAD document validation unit",
            "Phase 1 runtime and legacy ingress compatibility unit",
        ),
        "reference/contracts/phase1-compatibility.json": (
            "human-readable bounded-scope strings",
            "security limit",
            "1.1.3 evidence strings",
            "support rule",
            "evidence-gap string",
        ),
        "reference/current/PHASE_EVIDENCE.md": (
            "full D-GOV-006 panel",
            "D-GOV-006 carried-control sentences",
        ),
        "reference/current/gate-decisions.json": (
            "human-readable D-GOV-006 record",
            "Exact JSON data stays outside",
        ),
    }.items():
        _require(
            reviewed_path in compatibility_issue9
            and all(
                fragment in compatibility_issue9
                for fragment in scope_fragments
            ),
            "D-GOV-006 Issue 9 review scope drifted: " + reviewed_path,
        )
    compatibility_issue9_flat = _semantic_text(compatibility_issue9)
    for required_clause in (
        "official Issue 9 standard",
        "TrackTemplate UK English spelling directive",
        "Before the final reviews, ASD-STE100 Issue 9 conformance was not "
        "verified",
        "these six corrected units",
        "final documentation review must examine this exact state",
        "pull request and completion report must record the result",
        "Unknown for live prose outside the TT-DOC-001, TT-DOC-002, and "
        "D-GOV-006 tables",
        "Frozen history also stays outside this assessment",
    ):
        _require(
            required_clause in compatibility_issue9_flat,
            "D-GOV-006 Issue 9 result or limitation drifted: "
            + required_clause,
        )
    compatibility_review = _semantic_text(
        direct_section_content(
            compatibility_section,
            "Review state",
            level=3,
        )
    )
    for required_clause in (
        "initial compatibility review examined FreeCAD and the API",
        "Its result was BLOCKED",
        "reviewer found no host-compatibility defect",
        "command record was not correct",
        "security limitation and Issue 9 review were missing",
        "initial quality review examined authority and preservation",
        "Its result was PASS WITH FINDINGS",
        "found no blocking condition in the supported bounded scope",
        "initial quality reviewer did not have the session call",
        "reviewers did not change the candidate",
        "two reviewers must examine the final exact state",
        "two final reviews must find no blocking condition before merge",
        "pull request and completion report must record the two final results",
        "panel must not change after the reviews",
    ):
        _require(
            required_clause in compatibility_review,
            "D-GOV-006 independent review state drifted: "
            + required_clause,
        )
    compatibility_decision_paragraphs = _blockquote_paragraphs(
        compatibility_section
    )
    _require(
        any(
            "This decision changes compatibility authority only" in paragraph
            for paragraph in compatibility_decision_paragraphs
        )
        and any(
            "Phase 6 stays at 2/5" in paragraph
            and "Exits 1, 4, and 5 stay Pending" in paragraph
            for paragraph in compatibility_decision_paragraphs
        ),
        "D-GOV-006 owner decision changed phase or exit authority",
    )
    performance_host_heading = (
        "Panel and owner decision about hosts for Phase 6 performance evidence"
    )
    _require(
        '<a id="phase-6-performance-evidence-host-boundary-panel"></a>\n\n'
        "## " + performance_host_heading in current_evidence,
        "D-GOV-007 panel anchor or heading association is missing",
    )
    performance_host_section = _section(
        current_evidence,
        performance_host_heading,
    )
    performance_host_flat = _semantic_text(
        re.sub(r"^> ?", "", performance_host_section, flags=re.MULTILINE)
    )
    performance_rule_flat = _semantic_text(
        performance_host_section.split("### Documentation conformance", 1)[0]
    )
    for required_clause in (
        "authorises only these two exact host profiles to supply candidate "
        "evidence for Phase 6 performance",
        "later decision can admit a performance result only if it comes from "
        "one of these exact host profiles",
        "project qualifies a subsequent host profile, this does not authorise "
        "performance evidence from that profile",
    ):
        _require(
            required_clause in performance_rule_flat,
            "D-GOV-007 evidence panel drifted: " + required_clause,
        )
    for required_clause in (
        "3f20de704a060ab37478c34b3a7cb3586a9b2220",
        "D-GOV-006 qualifies the exact "
        "linux-x86_64-flatpak-freecad-1.1.3 host profile",
        "Phase 6 stays at 2/5 accepted exits",
        "Exit 4 stays Pending",
        "previous validator rejected a result unless it recorded FreeCAD 1.1.1",
        "previous validator then rejected that result",
        "20260815T214842401485Z-profile/sample-01.log",
        "D-GOV-007 does not admit this test result as Exit 4 evidence",
        "linux-x86_64-flatpak-freecad-1.1.1",
        "linux-x86_64-flatpak-freecad-1.1.3",
        "authorises only these two exact host profiles to supply candidate "
        "evidence for Phase 6 performance",
        "later decision can admit a performance result only if it comes from "
        "one of these exact host profiles",
        "Each new schema-2 result has exact host identity",
        "records the ID and FreeCAD version of its exact host profile",
        "rejects a result that names a different host profile or FreeCAD "
        "version",
        "rejects a result set that contains two host profiles",
        "project qualifies a subsequent host profile, this does not "
        "authorise performance evidence from that profile",
        "compare TrackTemplate performance, use one exact host profile",
        "independently shows the effect of the host profile and the "
        "TrackTemplate effect",
        "The different results do not show that TrackTemplate performance "
        "became better",
        "1.1.1 performance report does not have a host_profile_id field",
        "qualified-runtime contract hash",
        "data identify the exact host profile for FreeCAD 1.1.1",
        "D-GOV-007 keeps this report as 1.1.1 evidence",
        "1.1.1 report is a schema-1 report",
        "New samples and performance records use schema 2",
        "schema_version value identifies the structure of the evidence record",
        "profile_id value is phase6-transition-edit-validate-export-profile-v1",
        "identifies the measurement method and not the record schema",
        "standalone validator has the two exact ID/version mappings",
        "rejects schema 1 and FreeCAD 1.1.2",
        "rejects a result unless its ID/version pair is one of the two mappings",
        "rejects a host_profile_id value that is not a string",
        "rejects an exact-geometry receipt that records a different FreeCAD "
        "version",
        "does not measure performance",
        "does not admit the test result",
        "defines no value for a performance budget",
        "changes the schema for internal performance-evidence records from 1 "
        "to 2",
        "changes no TrackTemplate product behaviour, product output, product "
        "schema",
        "PR-15 — deferred cost",
        "host difference cannot be evidence of a TrackTemplate or "
        "deferred-cost change",
        "QA-R04 — no value for a performance budget",
        "decision defines no budget and admits no performance result",
        "Continue with bounded conditions",
        "D-GOV-007 — Authorise the exact 1.1.3 profile for Phase 6 "
        "performance evidence",
        "does not accept Exit 4",
        "separate Level 3 decision from the owner is necessary",
        "gives no production, physical-output, project-cleared, packaging, "
        "release, or tagging authority",
        "Exits 1 and 5 stay Pending",
        "Output stays private-development",
        "Project status stays unknown",
    ):
        _require(
            required_clause in performance_host_flat,
            "D-GOV-007 evidence panel drifted: " + required_clause,
        )
    performance_decision_flat = " ".join(
        _blockquote_paragraphs(performance_host_section)
    )
    for required_clause in (
        "authorises the exact linux-x86_64-flatpak-freecad-1.1.1 profile and "
        "the exact linux-x86_64-flatpak-freecad-1.1.3 profile to supply "
        "candidate evidence",
        "later decision can admit a performance result only if it comes from "
        "one of these exact host profiles",
        "Each new schema-2 result must have exact host identity",
        "1.1.1 report from 2026-08-02 is a schema-1 report",
        "project qualifies a subsequent host profile, this does not authorise "
        "performance evidence from that profile",
        "separate Level 3 decision from the owner is necessary",
        "changes the schema for internal performance-evidence records to "
        "version 2",
        "does not accept Exit 4",
        "product output, product schema",
        "gives no production, physical-output, project-cleared, packaging, "
        "release, or tagging authority",
    ):
        _require(
            required_clause in performance_decision_flat,
            "D-GOV-007 quoted owner decision drifted: " + required_clause,
        )
    performance_host_issue9 = direct_section_content(
        performance_host_section,
        "Documentation conformance",
        level=3,
    )
    expected_performance_scope = {
        "reference/PERFORMANCE_SOP.md": (
            "full section with the heading `Hosts for Phase 6 performance "
            "evidence`",
        ),
        "reference/VALIDATION.md": (
            "full compatibility unit for Phase 1 runtime and legacy ingress",
        ),
        "reference/PROJECT_PLAN.md": (
            "current owner view",
            "D-GOV-007 phase summary",
            "D-GOV-007 decision row",
        ),
        "reference/current/PHASE_EVIDENCE.md": (
            "full D-GOV-007 panel",
            "changed Exit 4 disposition",
            "D-GOV-007 carried-control sentences",
        ),
        "reference/current/gate-decisions.json": (
            "human-readable D-GOV-007 record",
            "Exact JSON data is not part of the linguistic assessment",
        ),
    }
    for reviewed_path, scope_fragments in expected_performance_scope.items():
        _require(
            reviewed_path in performance_host_issue9
            and all(
                fragment in performance_host_issue9
                for fragment in scope_fragments
            ),
            "D-GOV-007 Issue 9 review scope drifted: " + reviewed_path,
        )
    performance_host_issue9_flat = _semantic_text(performance_host_issue9)
    for required_clause in (
        "official Issue 9 standard",
        "TrackTemplate UK English spelling directive",
        "Before the conformance review, no reviewer verified ASD-STE100 Issue 9 "
        "conformance for these five changed units",
        "conformance review must examine this exact candidate",
        "pull request and completion report must record the result",
        "machine values are not part of the linguistic review",
        "Issue 9 conformance stays Unknown for other live prose",
    ):
        _require(
            required_clause in performance_host_issue9_flat,
            "D-GOV-007 Issue 9 result or limitation drifted: "
            + required_clause,
        )
    performance_review_flat = _semantic_text(
        direct_section_content(
            performance_host_section,
            "Review state",
            level=3,
        )
    )
    for required_clause in (
        "reviewer who did not make this change must examine the exact "
        "candidate",
        "reviewer must not change files",
        "host rule for performance, the decision to admit evidence, authority, "
        "preservation, and the Issue 9 assessment",
        "must find no blocking condition before the project merges the "
        "candidate",
        "pull request and completion report record the result",
        "panel must not change after the review",
    ):
        _require(
            required_clause in performance_review_flat,
            "D-GOV-007 independent review gate drifted: " + required_clause,
        )
    _validate_performance_host_sources(
        _read(PERFORMANCE_SOP_PATH),
        _read(VALIDATION_PATH),
    )
    current_register_flat = _semantic_text(
        direct_section_content(current_evidence, "Carried controls and exclusions")
    )
    for required_clause in (
        "TT-DOC-001",
        "TT-DOC-002",
        "TT-DOC-002 corrects only the spelling instruction",
        "D-GOV-006 qualifies only the exact FreeCAD 1.1.3 profile",
        "D-GOV-007 changes only the host rule and the directly dependent "
        "schema for internal records of performance evidence",
        "admits no performance result and defines no budget",
        "does not claim that performance became better",
        "does not accept Exit 4",
        "D-GOV-010 qualifies only the profile with ID "
        "linux-x86_64-flatpak-freecad-1.1.3-py3.13.13-qt6.11.1",
        "two profiles that the project qualified before D-GOV-010 stay "
        "qualified. Their evidence does not change",
        "authorises its profile to supply candidate evidence for performance "
        "in a subsequent cycle",
        "Each comparison must use one profile with an exact identity",
        "does not change D-GOV-009 or Exit 4",
        "D-GOV-011 accepts the D-GOV-009 attribution result as "
        "direction-selection evidence only",
        "selects one subsequent hypothesis at Level 2 in "
        "tracktemplate/adapters/freecad/transition_state.py",
        "keeps one live read of the selected record before the write",
        "removes only two repeated reads",
        "defines the new same-host baseline and comparison rule",
        "makes no product change. It admits no performance result, defines no "
        "budget, and does not accept Exit 4",
        "gave FAIL and stopped the product change",
        "owner accepted the result as retained negative evidence",
        "Do not do the measurement again",
        "Do not select a different Exit 4 optimisation "
        "only to continue performance work",
        "D-P6-006 accepts the subsequent bounded Exit 1 result",
        "D-P6-007 accepts Exit 5 for continued legacy preservation",
        "Current evidence identifies no materially new performance hypothesis",
        "Under D-P6-008, the unmet Exit 4 obligation stays mandatory before "
        "Phase 10 "
        "beta acceptance",
        "The next action is the Phase 6 closeout recommendation",
    ):
        _require(
            required_clause in current_register_flat,
            "current-register TT-DOC-002 wording drifted: " + required_clause,
        )
    _require(
        'id="phase-6-opening-panel"' in current_evidence
        and "Proceed with bounded conditions" in current_evidence
        and "I accept D-P6-001 exactly as presented" in current_evidence
        and EXPECTED_PHASE6_AUTHORITY in decision_quote_flat
        and EXPECTED_PHASE6_EXCLUSIONS in decision_quote_flat,
        "Phase 6 opening panel or exact owner acceptance is missing",
    )
    exit2_panel_heading = (
        "Phase 6 Exits 2 and 3 panel to admit evidence and owner decision"
    )
    _require(
        '<a id="phase-6-exits-2-and-3-evidence-admission-panel"></a>\n\n'
        "## "
        + exit2_panel_heading
        in current_evidence,
        "D-P6-002 panel anchor or heading association is missing",
    )
    exit2_panel_section = direct_section_content(
        current_evidence,
        exit2_panel_heading,
    )
    _require_paragraph(
        exit2_panel_section,
        (
            "Panel recommendation: Exit 2 was Proceed with bounded conditions "
            "and sufficient to recommend Evidenced. Exit 3 was Do not proceed "
            "and must remain Pending. There was no dissent between the "
            "independent reviewers."
        ),
        "D-P6-002 panel recommendation drifted",
    )
    exit2_quoted = _blockquote_paragraphs(exit2_panel_section)
    _require(
        exit2_quoted
        == [
            _semantic_text(
                "D-P6-002 — Accept Phase 6 Exit 2 and retain Exit 3 Pending"
            ),
            _semantic_text(EXPECTED_EXIT2_PANEL_AUTHORITY),
            _semantic_text(EXPECTED_EXIT2_PANEL_EXCLUSIONS_ONE),
            _semantic_text(EXPECTED_EXIT2_PANEL_EXCLUSIONS_TWO),
        ],
        "D-P6-002 panel exact owner decision drifted or was relocated",
    )
    condition_rows = _structured_table_rows(
        exit2_panel_section,
        ("Accountable owner", "Deadline", "Condition"),
        "Exit 3 required-before-exit conditions",
    )
    _require(
        condition_rows == EXPECTED_EXIT3_CONDITION_ROWS,
        "Exit 3 required-before-exit conditions drifted",
    )


def _validate_phase6_closeout(
    plan: str,
    closeout: str,
    holding: str,
) -> None:
    """Keep Phase 6 closure, deferred performance and Phase 7 distinct."""
    panel = _section(
        closeout, "Phase 6 closeout panel and owner decision — 2026-09-05",
    )
    _require(
        '<a id="phase-6-closeout-panel"></a>' in closeout
        and _blockquote_paragraphs(panel) == [
            "As TrackTemplate project owner, I accept the completed, "
            "independently reviewed recovery evidence and approve Phase 6 "
            "closeout with four accepted exits and one deferred, unmet "
            "obligation. Preserve D-P6-008 in full.",
            "Complete the directly dependent closeout alignment. I separately "
            "authorise protected-main integration of the resulting "
            "exact-green change.",
        ],
        "D-P6-009 exact owner instruction drifted or was relocated",
    )
    decision = next(
        record
        for record in _load_json(PHASE6_DECISIONS_PATH)["decisions"]
        if record["id"] == "D-P6-009"
    )
    for field in ("authority", "exclusions"):
        _require(
            _semantic_text(str(decision[field])) in _semantic_text(panel),
            "D-P6-009 panel and register differ: " + field,
        )
    _require(
        "Closed — 4/4 evidenced and owner-accepted exits under D-P7-006. "
        "Phase 8 is Not started at 0/4"
        in _semantic_text(direct_section_content(holding, (
            "Phase 7 Core Alignment, Station and Multiple-Track Migration "
            "Closeout"
        ), level=1)),
        "Phase 7 closeout status differs from D-P7-006",
    )
    for text, heading, exit1_status, exit2_status, exit3_status, exit4_status in (
        (
            plan,
            "Phase 7 exit conditions",
            "Evidenced — owner-accepted 2026-09-27",
            "Evidenced — owner-accepted 2026-09-27",
            "Evidenced — owner-accepted 2026-09-27",
            "Evidenced — owner-accepted 2026-09-27",
        ),
        (
            holding,
            "Phase 7 exit conditions",
            "Evidenced — owner-accepted under D-P7-005",
            "Evidenced — owner-accepted under D-P7-003",
            "Evidenced — owner-accepted under D-P7-004",
            "Evidenced — owner-accepted under D-P7-002",
        ),
    ):
        rows = [
            _cells(line)[:2]
            for line in _section(text, heading).splitlines()
            if line.startswith("|")
            and _cells(line)[0] not in {"Exit condition", "---"}
        ]
        _require(
            rows
            == [
                [EXPECTED_PHASE7_EXIT_CONDITIONS[0], exit1_status],
                [EXPECTED_PHASE7_EXIT_CONDITIONS[1], exit2_status],
                [EXPECTED_PHASE7_EXIT_CONDITIONS[2], exit3_status],
                [EXPECTED_PHASE7_EXIT_CONDITIONS[3], exit4_status],
            ],
            "Phase 7 criteria or D-P7-002 through D-P7-005 dispositions drifted",
        )
    carried = _semantic_text(
        _section(holding, "Carried authority and live risks")
    )
    for clause in (
        "stays unchanged in full",
        "unchanged bounded Entry/Exit improvement obligation stays "
        "mandatory before Phase 10 beta acceptance",
        "Richard keeps accountability and owns delivery until a named "
        "Phase 10 integration owner takes delivery responsibility",
        "Independent review and Richard's acceptance are mandatory",
        "Numerical budgets or improvement on another workload do not "
        "give the required evidence for this obligation",
        "If it stays unmet, Richard must not accept beta",
        "Normal per-slice checks, comparison paths, invariant 8, and all "
        "retirement conditions still apply",
        "Phase 6 closeout preserves D-GOV-011 and its negative evidence",
        "Its product direction stays stopped",
        "Do not repeat stopped experiments. Do not change their measurement "
        "rules",
        "bounded output stays private-development",
        "Project status stays unknown",
    ):
        _require(
            clause in carried,
            "Phase 7 lost a continuing obligation: " + clause,
        )


def _load_json(path: pathlib.Path) -> dict[str, object]:
    try:
        value = json.loads(_read(path))
    except json.JSONDecodeError as error:
        raise AssertionError("invalid JSON in {}".format(path)) from error
    _require(isinstance(value, dict), "{} must contain an object".format(path))
    return value


def _validate_exit4_deferral_risk(
    record: dict[str, object],
    frozen: dict[str, object],
) -> None:
    """Permit only the four D-P6-008 duty appends to each frozen risk."""
    _require(set(record) == set(frozen), "D-P6-008 risk fields drifted")
    for field, previous in frozen.items():
        appendix = EXPECTED_EXIT4_RISK_APPENDICES.get(field)
        expected = (
            previous if appendix is None else str(previous) + " " + appendix
        )
        _require(
            record[field] == expected,
            "D-P6-008 performance risk drifted: " + str(record["id"])
            + "/" + field,
        )


def _live_risks_after_dp10_009(
    archived: list[dict[str, object]],
    phase5: list[dict[str, object]],
) -> list[dict[str, object]]:
    """Preserve archived duties except the two resolved deferral additions."""
    baseline = {
        record["id"]: record
        for record in phase5
        if record["id"] in {"PR-15", "QA-R04"}
    }
    current = []
    for record in archived:
        original = baseline.get(record["id"])
        if original is None:
            current.append(record)
            continue
        _validate_exit4_deferral_risk(record, original)
        current.append({
            **original,
            "required_work": str(original["required_work"])
            + " Preserve the D-P6-008 measurement rules and retained negative evidence. "
            "Do not start the work that the Phase 6 closeout identifies as stopped.",
            "closure_evidence": str(original["closure_evidence"])
            + " D-P10-009 records Richard’s acceptance of the measured time for "
            "the Entry/Exit edit in this test.",
        })
    return current


def _validate_risks(plan: str) -> None:
    document = _load_json(RISKS_PATH)
    phase8_document = _load_json(PHASE8_RISKS_PATH)
    phase7_document = _load_json(PHASE7_RISKS_PATH)
    phase6_document = _load_json(PHASE6_RISKS_PATH)
    phase5_document = _load_json(PHASE5_RISKS_PATH)
    phase4_document = _load_json(PHASE4_RISKS_PATH)
    _require(
        set(document) == {"schema_version", "current_phase", "updated_on", "risks"},
        "current risk-register fields changed",
    )
    _require(
        set(phase5_document)
        == {"schema_version", "current_phase", "updated_on", "risks"},
        "frozen Phase 5 risk-register fields changed",
    )
    _require(
        set(phase4_document)
        == {"schema_version", "current_phase", "updated_on", "risks"},
        "frozen Phase 4 risk-register fields changed",
    )
    _require(document["schema_version"] == 1, "unsupported risk-register schema")
    _require(
        phase5_document["schema_version"] == 1,
        "unsupported frozen Phase 5 risk-register schema",
    )
    _require(
        phase4_document["schema_version"] == 1,
        "unsupported frozen risk-register schema",
    )
    _require(
        document["current_phase"] == 11
        and document["updated_on"] == "2026-12-14",
        "risk register is not the D-P11-001 state",
    )
    _require(
        set(phase8_document) == set(document)
        and phase8_document["schema_version"] == 1
        and phase8_document["current_phase"] == 8
        and phase8_document["updated_on"] == "2026-10-03",
        "frozen risk snapshot is not the Phase 8 closeout state",
    )
    _require(
        document["risks"] == _live_risks_after_dp10_009(
            phase8_document["risks"], phase5_document["risks"],
        ),
        "Phase 10 live risks differ from the bounded D-P10-009 adjustment",
    )
    _require(
        set(phase7_document) == set(document)
        and phase7_document["schema_version"] == 1
        and phase7_document["current_phase"] == 7
        and phase7_document["updated_on"] == "2026-09-27",
        "frozen risk snapshot is not the Phase 7 closeout state",
    )
    _require(
        phase8_document["risks"] == phase7_document["risks"],
        "Phase 8 risks differ from the Phase 7 closeout set",
    )
    _require(
        set(phase6_document) == set(document)
        and phase6_document["schema_version"] == 1
        and phase6_document["current_phase"] == 6
        and phase6_document["updated_on"] == "2026-09-05",
        "frozen risk snapshot is not the Phase 6 closeout state",
    )
    _require(
        phase7_document["risks"] == phase6_document["risks"],
        "Phase 7 risks differ from the complete Phase 6 closeout set",
    )
    _require(
        phase5_document["current_phase"] == 5
        and phase5_document["updated_on"] == "2026-08-01",
        "frozen risk snapshot is not the Phase 5 closeout state",
    )
    _require(
        phase4_document["current_phase"] == 4,
        "frozen risk snapshot is not for Phase 4",
    )
    records = document["risks"]
    _require(isinstance(records, list), "risks must be a list")
    phase5_records = phase5_document["risks"]
    _require(isinstance(phase5_records, list), "Phase 5 risks must be a list")

    expected_fields = {
        "id",
        "severity",
        "state",
        "treatment",
        "control_effectiveness",
        "summary",
        "owner",
        "deadline",
        "required_work",
        "closure_evidence",
    }
    by_id: dict[str, dict[str, object]] = {}
    for record in records:
        _require(isinstance(record, dict), "each risk must be an object")
        _require(set(record) == expected_fields, "risk fields changed")
        risk_id = record["id"]
        _require(isinstance(risk_id, str) and risk_id not in by_id, "duplicate risk ID")
        _require(record["state"] == "Open", "closed risk retained in live register")
        _require(record["severity"] in ALLOWED_SEVERITIES, "invalid risk severity")
        _require(record["treatment"] in ALLOWED_TREATMENTS, "invalid risk treatment")
        _require(
            record["control_effectiveness"] in ALLOWED_EFFECTIVENESS,
            "invalid control effectiveness",
        )
        for field in (
            "summary",
            "owner",
            "deadline",
            "required_work",
            "closure_evidence",
        ):
            _require(
                isinstance(record[field], str) and bool(record[field].strip()),
                "{} lacks {}".format(risk_id, field),
            )
        _require(
            "Phase " in record["deadline"],
            "{} lacks a phase deadline".format(risk_id),
        )
        by_id[risk_id] = record

    _require(set(by_id) == EXPECTED_RISK_IDS, "live risk IDs drifted")
    phase5_by_id = {
        str(record["id"]): record
        for record in phase5_records
        if isinstance(record, dict) and "id" in record
    }
    _require(
        set(phase5_by_id) == set(by_id),
        "current risks do not preserve the frozen Phase 5 risk set",
    )
    governance_risks = {"PR-12", "PR-20", "PR-22"}
    immutable_risk_fields = expected_fields - {
        "summary",
        "owner",
        "required_work",
        "closure_evidence",
    }
    for risk_id, record in by_id.items():
        frozen = phase5_by_id[risk_id]
        if risk_id in {"PR-15", "QA-R04"}:
            continue
        if risk_id not in governance_risks:
            _require(
                record == frozen,
                "non-governance risk changed from Phase 5: " + risk_id,
            )
            continue
        for field in immutable_risk_fields:
            _require(
                record[field] == frozen[field],
                "governance-only risk changed protected field: "
                + risk_id
                + "/"
                + field,
            )
    _require(
        "Product Vision owner" in str(by_id["PR-12"]["required_work"])
        and "unchanged execution loops"
        in str(by_id["PR-12"]["required_work"]),
        "PR-12 lacks product-direction or loop-prevention control",
    )
    _require(
        "canonical-versus-derived authority"
        in str(by_id["PR-20"]["required_work"])
        and "Layout Editor" in str(by_id["PR-20"]["required_work"]),
        "PR-20 lacks horizon and canonical-authority scope controls",
    )
    _require(
        "Level 3" in str(by_id["PR-22"]["required_work"])
        and "independently accepted" in str(by_id["PR-22"]["required_work"])
        and "sole acceptance authority"
        in str(by_id["PR-22"]["required_work"]),
        "PR-22 does not enforce independent Level 3 acceptance",
    )
    for risk_id in ("PR-16", "PR-17", "QA-R03", "QA-R04"):
        _require(
            by_id[risk_id]["control_effectiveness"] == "Partial",
            "{} changed without Phase 5 evidence".format(risk_id),
        )
    for risk_id in ("PR-20", "PR-22"):
        _require(
            by_id[risk_id]["control_effectiveness"]
            == "Effective (current scope)",
            "{} lost the bounded opening control".format(risk_id),
        )
    plan_ids = set(
        re.findall(
            r"^\| (PR-\d{2}|QA-R\d{2}) \|",
            _section(plan, "Live risks"),
            re.MULTILINE,
        )
    )
    _require(
        plan_ids == set(by_id),
        "project-plan risk summary differs from risks.json",
    )


def _validate_phase7_decision_carryforward(
    document: dict[str, object],
    phase6_decisions: dict[str, dict[str, object]],
) -> None:
    """Preserve the deferred obligation and each frozen Phase 7 decision."""
    _require(
        set(document)
        == {"schema_version", "current_phase", "updated_on", "decisions"}
        and document["schema_version"] == 1
        and document["current_phase"] == 7
        and document["updated_on"] == "2026-09-27",
        "frozen decision register is not the Phase 7 closeout state",
    )
    records = document["decisions"]
    _require(
        isinstance(records, list)
        and len(records) == 8
        and records[0] == phase6_decisions["D-P6-008"],
        "Phase 7 must preserve D-P6-008, D-P7-001, D-GOV-019 and D-P7-002 through D-P7-006",
    )
    opening = records[1]
    panel = "reference/history/phase-closeouts/PHASE7_CLOSEOUT.md#phase-7-opening-panel"
    _require(
        isinstance(opening, dict)
        and set(opening) == set(phase6_decisions["D-P6-008"])
        and opening["id"] == "D-P7-001"
        and opening["decided_on"] == "2026-09-05"
        and opening["status"] == "Accepted"
        and opening["decision"] == "Open Phase 7."
        and opening["evidence"] == panel
        and opening["panel_record"] == panel
        and opening["panel_required_under_current_policy"] is True,
        "D-P7-001 identity, acceptance or panel routing drifted",
    )
    for field, digest in (
        (
            "authority",
            "34cb61bbf51f8d8a84fffbb47af4c240f5d31592ef2f033a623ecd2cec243a14",
        ),
        (
            "exclusions",
            "f26cb8b8e2e956c23845dea9e35736e8c33be818533774fa815c93c0d1e384b8",
        ),
    ):
        value = opening[field]
        _require(
            isinstance(value, str)
            and hashlib.sha256(value.encode("utf-8")).hexdigest() == digest,
            "D-P7-001 " + field + " digest drifted",
        )

    qualification = records[2]
    qualification_panel = (
        "reference/history/phase-closeouts/PHASE7_CLOSEOUT.md"
        "#freecad-1-1-3-py31315-qt6112-qualification-panel"
    )
    _require(
        isinstance(qualification, dict)
        and set(qualification) == set(phase6_decisions["D-P6-008"])
        and qualification["id"] == "D-GOV-019"
        and qualification["decided_on"] == "2026-09-19"
        and qualification["status"] == "Accepted"
        and qualification["decision"]
        == "Qualify the exact current FreeCAD 1.1.3 host profile."
        and qualification["evidence"] == qualification_panel
        and qualification["panel_record"] == qualification_panel
        and qualification["panel_required_under_current_policy"] is True,
        "D-GOV-019 identity, acceptance or panel routing drifted",
    )
    for field, digest in (
        (
            "authority",
            "4467555f3faecc33fbfb16e3991568a4a37e0fd158d98323a97fe294ab604da4",
        ),
        (
            "exclusions",
            "2076cd0b514f8e00f3002516444ee0e5a183c07e58faa18b73b39916d578efa4",
        ),
    ):
        value = qualification[field]
        _require(
            isinstance(value, str)
            and hashlib.sha256(value.encode("utf-8")).hexdigest() == digest,
            "D-GOV-019 " + field + " digest drifted",
        )

    exit4 = records[3]
    exit4_panel = (
        "reference/history/phase-closeouts/PHASE7_CLOSEOUT.md"
        "#phase-7-exit-4-admission-panel"
    )
    _require(
        isinstance(exit4, dict)
        and set(exit4) == set(phase6_decisions["D-P6-008"])
        and exit4["id"] == "D-P7-002"
        and exit4["decided_on"] == "2026-09-27"
        and exit4["status"] == "Accepted"
        and exit4["decision"]
        == "Accept Phase 7 Exit 4 on the retained-path preservation and "
        "removal-gate basis."
        and exit4["evidence"] == exit4_panel
        and exit4["panel_record"] == exit4_panel
        and exit4["panel_required_under_current_policy"] is True,
        "D-P7-002 identity, acceptance or panel routing drifted",
    )
    for field, digest in (
        (
            "authority",
            "a19850657e643e7bbe5bfa120ffee5c436ac94e5b168445224607a224be463bb",
        ),
        (
            "exclusions",
            "bc59404ca0a11bb13c7dc1c50607731888f8430dcd67f01125d0f9bf446995aa",
        ),
    ):
        value = exit4[field]
        _require(
            isinstance(value, str)
            and hashlib.sha256(value.encode("utf-8")).hexdigest() == digest,
            "D-P7-002 " + field + " digest drifted",
        )

    exit2 = records[4]
    exit2_panel = (
        "reference/history/phase-closeouts/PHASE7_CLOSEOUT.md"
        "#phase-7-exit-2-admission-panel"
    )
    _require(
        isinstance(exit2, dict)
        and set(exit2) == set(phase6_decisions["D-P6-008"])
        and exit2["id"] == "D-P7-003"
        and exit2["decided_on"] == "2026-09-27"
        and exit2["status"] == "Accepted"
        and exit2["decision"]
        == "Accept Phase 7 Exit 2 on a maintained-equivalence basis for the "
        "retained B14/B15 oracle and every Phase 7 product slice integrated "
        "through PR #87."
        and exit2["evidence"] == exit2_panel
        and exit2["panel_record"] == exit2_panel
        and exit2["panel_required_under_current_policy"] is True,
        "D-P7-003 identity, acceptance or panel routing drifted",
    )
    for field, digest in (
        (
            "authority",
            "75399d5ac3767d20d8065f7a1584a8f3f980856ac86a0d1c0697992d11e4cf2a",
        ),
        (
            "exclusions",
            "dfd6d792f5ccd9d1cfda9063a32e5f68ccce9205549c3ae30ce5a804a013dd50",
        ),
    ):
        value = exit2[field]
        _require(
            isinstance(value, str)
            and hashlib.sha256(value.encode("utf-8")).hexdigest() == digest,
            "D-P7-003 " + field + " digest drifted",
        )

    exit3 = records[5]
    exit3_panel = (
        "reference/history/phase-closeouts/PHASE7_CLOSEOUT.md"
        "#phase-7-exit-3-admission-panel"
    )
    _require(
        isinstance(exit3, dict)
        and set(exit3) == set(phase6_decisions["D-P6-008"])
        and exit3["id"] == "D-P7-004"
        and exit3["decided_on"] == "2026-09-27"
        and exit3["status"] == "Accepted"
        and exit3["decision"]
        == "Accept Phase 7 Exit 3 for the Phase 7 Core alignment, station, "
        "straight-route, handedness, platform and multiple-track calculation "
        "family integrated through PR #87."
        and exit3["evidence"] == exit3_panel
        and exit3["panel_record"] == exit3_panel
        and exit3["panel_required_under_current_policy"] is True,
        "D-P7-004 identity, acceptance or panel routing drifted",
    )
    for field, digest in (
        (
            "authority",
            "df1521f526da3bfed6efbeea13165134793b6e7546719a562bcfb11ec3ea6dd1",
        ),
        (
            "exclusions",
            "d78fc988115a6121bfe98a08caf4564559658a9322b627f2e51610c25820255c",
        ),
    ):
        value = exit3[field]
        _require(
            isinstance(value, str)
            and hashlib.sha256(value.encode("utf-8")).hexdigest() == digest,
            "D-P7-004 " + field + " digest drifted",
        )

    exit1 = records[6]
    exit1_panel = (
        "reference/history/phase-closeouts/PHASE7_CLOSEOUT.md"
        "#phase-7-exit-1-admission-panel"
    )
    _require(
        isinstance(exit1, dict)
        and set(exit1) == set(phase6_decisions["D-P6-008"])
        and exit1["id"] == "D-P7-005"
        and exit1["decided_on"] == "2026-09-27"
        and exit1["status"] == "Accepted"
        and exit1["decision"]
        == "Accept Phase 7 Exit 1 on the integrated modular Core layout "
        "lifecycle evidence through PR #91."
        and exit1["evidence"] == exit1_panel
        and exit1["panel_record"] == exit1_panel
        and exit1["panel_required_under_current_policy"] is True,
        "D-P7-005 identity, acceptance or panel routing drifted",
    )
    for field, digest in (
        (
            "authority",
            "bfd2afd122f8f166b39f4616910519e08c4570ebe42ad79ffc749106eb84e899",
        ),
        (
            "exclusions",
            "b126c9587b3cff7a7726e02cbeabaa1efcb0e510ee36f84284d5ade28388af05",
        ),
    ):
        value = exit1[field]
        _require(
            isinstance(value, str)
            and hashlib.sha256(value.encode("utf-8")).hexdigest() == digest,
            "D-P7-005 " + field + " digest drifted",
        )

    closeout = records[7]
    closeout_panel = (
        "reference/history/phase-closeouts/PHASE7_CLOSEOUT.md"
        "#phase-7-closeout-panel"
    )
    _require(
        isinstance(closeout, dict)
        and set(closeout) == set(phase6_decisions["D-P6-008"])
        and closeout["id"] == "D-P7-006"
        and closeout["decided_on"] == "2026-09-27"
        and closeout["status"] == "Accepted"
        and closeout["decision"] == "Close Phase 7 at 4/4 accepted exits."
        and closeout["evidence"] == closeout_panel
        and closeout["panel_record"] == closeout_panel
        and closeout["panel_required_under_current_policy"] is True,
        "D-P7-006 identity, acceptance or panel routing drifted",
    )
    for field, digest in (
        (
            "authority",
            "43f8d660c0a6edb07d3dc930812eb8f7460cf37d06c228962ebd42601bb89888",
        ),
        (
            "exclusions",
            "3dbb4a1bc7172cafd57e136f1b962356aa881ee62ff3f2781dcd1ff7ab5739f5",
        ),
    ):
        value = closeout[field]
        _require(
            isinstance(value, str)
            and hashlib.sha256(value.encode("utf-8")).hexdigest() == digest,
            "D-P7-006 " + field + " digest drifted",
        )


def _validate_phase8_decision_opening(
    document: dict[str, object],
    phase6_decisions: dict[str, dict[str, object]],
) -> None:
    """Bind frozen Phase 8 decisions and the deferred Phase 6 duty."""
    _require(
        set(document)
        == {"schema_version", "current_phase", "updated_on", "decisions"}
        and document["schema_version"] == 1
        and document["current_phase"] == 8
        and document["updated_on"] == "2026-10-03",
        "frozen decision register is not the Phase 8 closeout state",
    )
    decisions = document["decisions"]
    _require(
        isinstance(decisions, list)
        and len(decisions) == 10
        and decisions[0] == phase6_decisions["D-P6-008"],
        "Phase 8 opening must carry unchanged D-P6-008",
    )
    opening = decisions[1]
    expected_panel = "reference/history/phase-closeouts/PHASE8_CLOSEOUT.md#phase-8-opening-panel"
    _require(
        isinstance(opening, dict)
        and set(opening) == {
            "id", "decided_on", "status", "decision", "authority",
            "exclusions", "evidence", "panel_required_under_current_policy",
            "panel_record",
        }
        and opening["id"] == "D-P8-001"
        and opening["decided_on"] == "2026-09-27"
        and opening["status"] == "Accepted"
        and opening["decision"] == "Open Phase 8 at 0/4."
        and opening["evidence"] == expected_panel
        and opening["panel_record"] == expected_panel
        and opening["panel_required_under_current_policy"] is True,
        "D-P8-001 identity, acceptance or panel routing drifted",
    )
    for field, digest in (
        ("authority", "c5e352e28134a7b474e841c77696e6de97b479e44f176d1a6696867ff2f62501"),
        ("exclusions", "290f14e71522bc8b2555dfde0daca20807b51b7472600e60f985e51bb3e8840f"),
    ):
        value = opening[field]
        _require(
            isinstance(value, str)
            and hashlib.sha256(value.encode("utf-8")).hexdigest() == digest,
            "D-P8-001 " + field + " digest drifted",
        )
    control = decisions[2]
    control_panel = "reference/history/phase-closeouts/PHASE8_CLOSEOUT.md#worktree-retirement-control-panel"
    _require(
        isinstance(control, dict)
        and set(control) == set(opening)
        and control["id"] == "D-GOV-020"
        and control["decided_on"] == "2026-09-27"
        and control["status"] == "Accepted"
        and control["decision"] == "Authorise the bounded worktree-retirement control correction."
        and control["evidence"] == control_panel
        and control["panel_record"] == control_panel
        and control["panel_required_under_current_policy"] is True,
        "D-GOV-020 identity, acceptance or panel routing drifted",
    )
    for field, digest in (
        ("authority", "3216a7c28fd75298ba9e7464bbe0cbb8a470b556ef7e6709c83bb700443030f1"),
        ("exclusions", "70bd50cb5aac4c5ccff24926b4e8ad0056453793457b7f3556d0245dd44cd60f"),
    ):
        value = control[field]
        _require(
            isinstance(value, str)
            and hashlib.sha256(value.encode("utf-8")).hexdigest() == digest,
            "D-GOV-020 " + field + " digest drifted",
        )
    nested = decisions[3]
    nested_panel = (
        "reference/history/phase-closeouts/PHASE8_CLOSEOUT.md"
        "#nested-freecad-retirement-control-panel"
    )
    _require(
        isinstance(nested, dict)
        and set(nested) == set(opening)
        and nested["id"] == "D-GOV-021"
        and nested["decided_on"] == "2026-09-27"
        and nested["status"] == "Accepted"
        and nested["decision"]
        == "Authorise the bounded nested FreeCAD retirement-control treatment."
        and nested["evidence"] == nested_panel
        and nested["panel_record"] == nested_panel
        and nested["panel_required_under_current_policy"] is True,
        "D-GOV-021 identity, acceptance or panel routing drifted",
    )
    for field, digest in (
        ("authority", "dc0364e8aa040030d1caf6a11308956d43be6d13818371f2417c0c7a8424cae5"),
        ("exclusions", "0947d5275f44a792fc9281fcc8d577476f41572567b0b9d150830bbbcdfc63e0"),
    ):
        value = nested[field]
        _require(
            isinstance(value, str)
            and hashlib.sha256(value.encode("utf-8")).hexdigest() == digest,
            "D-GOV-021 " + field + " digest drifted",
        )
    exception = decisions[4]
    exception_panel = (
        "reference/history/phase-closeouts/PHASE8_CLOSEOUT.md"
        "#nested-freecad-mechanical-exception-panel"
    )
    _require(
        isinstance(exception, dict)
        and set(exception) == set(opening)
        and exception["id"] == "D-GOV-022"
        and exception["decided_on"] == "2026-09-27"
        and exception["status"] == "Accepted"
        and exception["decision"]
        == "Permit a conditional, single-operation nested FreeCAD worktree-removal exception."
        and exception["evidence"] == exception_panel
        and exception["panel_record"] == exception_panel
        and exception["panel_required_under_current_policy"] is True,
        "D-GOV-022 identity, acceptance or panel routing drifted",
    )
    for field, digest in (
        ("authority", "9a3baf11bc143e7f6be392b6f2cfcb1da1d95f2e696470053ef1a7fcee501e51"),
        ("exclusions", "02527919067dbf74326d75271760cc3ff61e2925ab36b71ee7999295a5e2bdd7"),
    ):
        value = exception[field]
        _require(
            isinstance(value, str)
            and hashlib.sha256(value.encode("utf-8")).hexdigest() == digest,
            "D-GOV-022 " + field + " digest drifted",
        )

    admission = decisions[5]
    admission_panel = (
        "reference/history/phase-closeouts/PHASE8_CLOSEOUT.md"
        "#phase-8-exit-3-admission-panel"
    )
    _require(
        isinstance(admission, dict)
        and set(admission) == set(opening)
        and admission["id"] == "D-P8-002"
        and admission["decided_on"] == "2026-09-30"
        and admission["status"] == "Accepted"
        and admission["decision"]
        == "Accept Phase 8 Exit 3 for the reviewed representative comparisons "
        "at f1926b6. Phase 8 is Open at 1/4."
        and admission["evidence"] == admission_panel
        and admission["panel_record"] == admission_panel
        and admission["panel_required_under_current_policy"] is True,
        "D-P8-002 identity, acceptance or panel routing drifted",
    )
    for field, digest in (
        (
            "authority",
            "7ea8947cf7e819c88cf7d5694a8c8320db67b515e5d6397fe539e6009c209f7d",
        ),
        (
            "exclusions",
            "b74ce8d108ebbbe15d50e5661eed68328ff080b088e2fda1045b62b92bc2d1fd",
        ),
    ):
        value = admission[field]
        _require(
            isinstance(value, str)
            and hashlib.sha256(value.encode("utf-8")).hexdigest() == digest,
            "D-P8-002 " + field + " digest drifted",
        )

    exit4 = decisions[6]
    exit4_panel = (
        "reference/history/phase-closeouts/PHASE8_CLOSEOUT.md"
        "#phase-8-exit-4-admission-panel"
    )
    _require(
        isinstance(exit4, dict)
        and set(exit4) == set(opening)
        and exit4["id"] == "D-P8-003"
        and exit4["decided_on"] == "2026-09-30"
        and exit4["status"] == "Accepted"
        and exit4["decision"]
        == "Accept Phase 8 Exit 4 at protected main 72649c5. The Exit 4 "
        "condition stays the same. Phase 8 is Open at 2/4."
        and exit4["evidence"] == exit4_panel
        and exit4["panel_record"] == exit4_panel
        and exit4["panel_required_under_current_policy"] is True,
        "D-P8-003 identity, acceptance or panel routing drifted",
    )
    for field, digest in (
        (
            "authority",
            "f717d7e25af0d7b4b680ca6013953aee8c9a79eb0622f84390d3d63983a0b048",
        ),
        (
            "exclusions",
            "9e1434ed3f81ba336612cb20acdb46a83a75dd1f84442cb1f51c5d8f59746948",
        ),
    ):
        value = exit4[field]
        _require(
            isinstance(value, str)
            and hashlib.sha256(value.encode("utf-8")).hexdigest() == digest,
            "D-P8-003 " + field + " digest drifted",
        )

    exit1 = decisions[7]
    exit1_panel = (
        "reference/history/phase-closeouts/PHASE8_CLOSEOUT.md"
        "#phase-8-exit-1-acceptance-panel"
    )
    _require(
        isinstance(exit1, dict)
        and set(exit1) == set(opening)
        and exit1["id"] == "D-P8-004"
        and exit1["decided_on"] == "2026-09-30"
        and exit1["status"] == "Accepted"
        and exit1["decision"]
        == "Accept Phase 8 Exit 1 at protected main 44eb4bf for the reviewed "
        "straight and curved TO-001/XO-001 examples. The Exit 1 "
        "condition stays the same. Phase 8 is Open at 3/4."
        and exit1["evidence"] == exit1_panel
        and exit1["panel_record"] == exit1_panel
        and exit1["panel_required_under_current_policy"] is True,
        "D-P8-004 identity, acceptance or panel routing drifted",
    )
    for field, digest in (
        (
            "authority",
            "2923191cd7b6d4750cd4f8e3c7f341aa5d41a765308fd595d0e952c41a7e53fa",
        ),
        (
            "exclusions",
            "49f639674ddf7896b1d7b9fba51a15a981847c3fc42ed81605903c0020069ba0",
        ),
    ):
        value = exit1[field]
        _require(
            isinstance(value, str)
            and hashlib.sha256(value.encode("utf-8")).hexdigest() == digest,
            "D-P8-004 " + field + " digest drifted",
        )

    exit2 = decisions[8]
    exit2_panel = (
        "reference/history/phase-closeouts/PHASE8_CLOSEOUT.md"
        "#phase-8-exit-2-acceptance-panel"
    )
    _require(
        isinstance(exit2, dict)
        and set(exit2) == set(opening)
        and exit2["id"] == "D-P8-005"
        and exit2["decided_on"] == "2026-10-01"
        and exit2["status"] == "Accepted"
        and exit2["decision"]
        == "Accept Phase 8 Exit 2 at protected main c82b335 for the reviewed "
        "TO-001 and XO-001 examples. The Exit 2 condition stays the same. "
        "Phase 8 is Open at 4/4."
        and exit2["evidence"] == exit2_panel
        and exit2["panel_record"] == exit2_panel
        and exit2["panel_required_under_current_policy"] is True,
        "D-P8-005 identity, acceptance or panel routing drifted",
    )
    for field, digest in (
        (
            'authority',
            '05183ee7e0c7077e845762912fe5d8adaa4e34bdc55076c62de891f912f125ed',
        ),
        (
            'exclusions',
            "b101b9a3fe5ff8ff522eed8f0080da4b373eeed282417473a868fe2438b24c0a",
        ),
    ):
        value = exit2[field]
        _require(
            isinstance(value, str)
            and hashlib.sha256(value.encode("utf-8")).hexdigest() == digest,
            "D-P8-005 " + field + " digest drifted",
        )

    closeout = decisions[9]
    closeout_panel = (
        "reference/history/phase-closeouts/PHASE8_CLOSEOUT.md"
        "#phase-8-closeout-panel"
    )
    _require(
        isinstance(closeout, dict)
        and set(closeout) == set(opening)
        and closeout["id"] == "D-P8-006"
        and closeout["decided_on"] == "2026-10-03"
        and closeout["status"] == "Accepted"
        and closeout["decision"]
        == "Close Phase 8 at 4/4 accepted exits at protected main cfd4387. "
        "Keep Phase 9 Not started at 0/9."
        and closeout["evidence"] == closeout_panel
        and closeout["panel_record"] == closeout_panel
        and closeout["panel_required_under_current_policy"] is True,
        "D-P8-006 identity, acceptance or panel routing drifted",
    )
    for field, digest in (
        (
            "authority",
            "c9b5e7516ac7d594c5e388d7f87baace0f688dd3597c33c4eee7b1e0872ea156",
        ),
        (
            "exclusions",
            "e3733fdd8fdf9c62c10b074cfbed629878ebced36b3e6e8f0ad5eff56d7f30f5",
        ),
    ):
        value = closeout[field]
        _require(
            isinstance(value, str)
            and hashlib.sha256(value.encode("utf-8")).hexdigest() == digest,
            "D-P8-006 " + field + " digest drifted",
        )


def _validate_phase9_decision_holding(
    document: dict[str, object],
    phase6_decisions: dict[str, dict[str, object]],
) -> None:
    """Bind Phase 9 decisions, exact host qualification and Phase 6 duty."""
    _require(
        set(document)
        == {"schema_version", "current_phase", "updated_on", "decisions"}
        and document["schema_version"] == 1
        and document["current_phase"] == 9
        and document["updated_on"] == "2026-10-09",
        "current decision register date drifted",
    )
    records = document["decisions"]
    _require(
        isinstance(records, list)
        and bool(records)
        and records[0] == phase6_decisions["D-P6-008"],
        "Phase 9 split must carry unchanged D-P6-008 first",
    )
    _require(
        len(records) == 12,
        "Phase 9A and host decision chain incomplete or widened",
    )
    split = records[1]
    panel = (
        "reference/history/phase-closeouts/PHASE9A_CLOSEOUT.md"
        "#phase-9-programme-alignment-panel"
    )
    _require(
        isinstance(split, dict)
        and set(split) == {
            "id", "decided_on", "status", "decision", "authority",
            "exclusions", "evidence", "panel_required_under_current_policy",
            "panel_record",
        }
        and split["id"] == "D-P9-001"
        and split["decided_on"] == "2026-10-03"
        and split["status"] == "Accepted"
        and split["decision"] == (
            "Approve five bounded TrackTemplate technical meanings. Divide "
            "the nine Phase 9 criteria in the accepted gate into four "
            "Pending Phase 9A exits and six Pending Phase 9B exits. The "
            "two phases stay Not started."
        )
        and split["evidence"] == panel
        and split["panel_record"] == panel
        and split["panel_required_under_current_policy"] is True,
        "D-P9-001 split identity, status or panel routing drifted",
    )
    for field, digest in (
        (
            "authority",
            "37927dae096f791a1cf5963ac70b63840d0a04aab58d6b97caabb2b356085c62",
        ),
        (
            "exclusions",
            "9c593d81527de1ed92cc7e46f91bd74a9e3828c1cf83efbc617fbb71dc51ba96",
        ),
    ):
        value = split[field]
        _require(
            isinstance(value, str)
            and hashlib.sha256(value.encode("utf-8")).hexdigest() == digest,
            "D-P9-001 " + field + " digest drifted",
        )

    opening = records[2]
    opening_panel = (
        "reference/history/phase-closeouts/PHASE9A_CLOSEOUT.md#phase-9a-opening-panel"
    )
    _require(
        isinstance(opening, dict)
        and set(opening) == set(split)
        and opening["id"] == "D-P9-002"
        and opening["decided_on"] == "2026-10-03"
        and opening["status"] == "Accepted"
        and opening["decision"] == (
            "Open only Phase 9A at 0/4 with four Pending exits after "
            "exact-green integration of the reviewed alignment at "
            "protected main 851ef81. Phase 9B remains Not started at 0/6."
        )
        and opening["evidence"] == opening_panel
        and opening["panel_record"] == opening_panel
        and opening["panel_required_under_current_policy"] is True,
        "D-P9-002 opening identity, status or panel routing drifted",
    )
    for field, digest in (
        (
            "authority",
            "89303b970e5ead09fb446c494410a36a3ccf3628f41b001e6bf48bccd8a30e42",
        ),
        (
            "exclusions",
            "879544ae8060b36253710ffbd5e338c273a30792ab92482f20181fcbfeb8948d",
        ),
    ):
        value = opening[field]
        _require(
            isinstance(value, str)
            and hashlib.sha256(value.encode("utf-8")).hexdigest() == digest,
            "D-P9-002 " + field + " digest drifted",
        )


    research = records[3]
    research_panel = (
        "reference/history/phase-closeouts/PHASE9A_CLOSEOUT.md#phase-9a-research-sequencing-panel"
    )
    _require(
        isinstance(research, dict)
        and set(research) == set(split)
        and research["id"] == "D-P9-003"
        and research["decided_on"] == "2026-10-03"
        and research["status"] == "Accepted"
        and research["decision"] == (
            "Allow bounded Phase 9A reference-only research from frozen "
            "Templot5 revision 556b S1/REA inputs before independent "
            "production evidence is complete. Phase 9B keeps "
            "production/package clearance and each applicable evidence, "
            "rights, manifest and release gate."
        )
        and research["evidence"] == research_panel
        and research["panel_record"] == research_panel
        and research["panel_required_under_current_policy"] is True,
        "D-P9-003 sequencing identity, status or panel routing drifted",
    )
    for field, digest in (
        (
            'authority',
            'b853c3134647cd3579278cc8102a96931d7c2c2aca7f3d1247785fe50a4b9811',
        ),
        (
            'exclusions',
            "e4df362c505357eb10e8d0b8484cde2244cbb67e527f55aadf3aa8eab3c15511",
        ),
    ):
        value = research[field]
        _require(
            isinstance(value, str)
            and hashlib.sha256(value.encode("utf-8")).hexdigest() == digest,
            "D-P9-003 " + field + " digest drifted",
        )

    host = records[4]
    host_panel = (
        "reference/history/phase-closeouts/PHASE9A_CLOSEOUT.md"
        "#freecad-1-1-4-coin4-0-10-qualification-panel"
    )
    _require(
        isinstance(host, dict)
        and set(host) == set(split)
        and host["id"] == "D-GOV-023"
        and host["decided_on"] == "2026-10-07"
        and host["status"] == "Accepted"
        and host["decision"] == (
            "Qualify only the exact installed FreeCAD 1.1.4 / SIM Coin "
            "4.0.10 host profile for functional compatibility after the "
            "complete matrix and independent review. Preserve the four "
            "earlier profiles."
        )
        and host["evidence"] == host_panel
        and host["panel_record"] == host_panel
        and host["panel_required_under_current_policy"] is True,
        "D-GOV-023 exact host qualification identity or scope drifted",
    )
    for field, digest in (
        (
            "authority",
            "349940753dbba2a36a8cfd97d50ac854097bccf6ed42535335acb2748f01b1bd",
        ),
        (
            "exclusions",
            "a462c62b2008a2b6f2d9339bbc567cf2d6111b7e3fdac49a13fb924423a19d25",
        ),
    ):
        value = host[field]
        _require(
            isinstance(value, str)
            and hashlib.sha256(value.encode("utf-8")).hexdigest() == digest,
            "D-GOV-023 " + field + " digest drifted",
        )

    admission = records[5]
    _require(
        isinstance(admission, dict)
        and set(admission) == set(split)
        and admission["id"] == "D-P9-004"
        and admission["decided_on"] == "2026-10-07"
        and admission["status"] == "Accepted"
        and admission["evidence"] == DP9_004_PANEL
        and admission["panel_record"] == DP9_004_PANEL
        and admission["panel_required_under_current_policy"] is True,
        "D-P9-004 identity, status or panel routing drifted",
    )
    _require(
        admission["authority"] == EXPECTED_DP9_004_AUTHORITY,
        "D-P9-004 exact owner authority drifted",
    )
    for field, clauses in (
        ("decision", (
            "Accept only Phase 9A Exit 9A-4",
            "protected main 9576614daf6cc69a04d214e824ec32cc7bbe5251",
            "a PASS result from CI for the same head",
            "Phase 9A is Open at 1/4",
            "Exits 9A-1–3 stay Pending",
            "Phase 9B stays Not started at 0/6",
        )),
        ("exclusions", (
            "Only the recorded S1 evidence separation and permitted "
            "private research use are accepted",
            "local and untracked, reference-only and private-development",
            "The L1 package is not admitted",
            "No S1 definition, numerical tolerance, assisted S1 pilot, "
            "physical fit, package, production output or positive rights "
            "claim is accepted",
            "No third-party permission, risk closure, performance result, "
            "release or legacy removal follows",
            "A known restriction on the proposed private research use stops that use",
            "conditions recorded and reviewed before use",
            "All 24 risk states, owners, deadlines and controls stay "
            "unchanged",
            "D-P6-008 stays Deferred — unmet and TERM-R04 stays open",
            "Frozen oracle gaps",
            "The L1 repair limit is 2/2",
            "The owner-authorised terminal repair limit is 1/1",
            "No more L1 repairs are permitted under either limit",
            "This cycle changes no product source or package acceptance "
            "field",
            "Output stays private-development and project status stays "
            "unknown",
        )),
    ):
        value = admission[field]
        _require(
            isinstance(value, str)
            and all(clause in _semantic_text(value) for clause in clauses),
            "D-P9-004 " + field + " boundary drifted",
        )


    model = records[6]
    _require(
        isinstance(model, dict)
        and set(model) == set(split)
        and model["id"] == "D-P9-005"
        and model["decided_on"] == "2026-10-07"
        and model["status"] == "Accepted"
        and model["evidence"] == DP9_005_PANEL
        and model["panel_record"] == DP9_005_PANEL
        and model["panel_required_under_current_policy"] is True,
        "D-P9-005 identity, status or panel routing drifted",
    )
    authority = model["authority"]
    _require(
        isinstance(authority, str)
        and hashlib.sha256(authority.encode("utf-8")).hexdigest()
        == EXPECTED_DP9_005_AUTHORITY_SHA256,
        "D-P9-005 exact owner authority drifted",
    )
    for field, clauses in (
        ("decision", (
            "Remove exact Templot 556b execution and output as mandatory "
            "chair acceptance evidence",
            "An independent engineering reference chain, explicit provenance "
            "and accepted numerical tolerances are mandatory for every "
            "production-affecting value",
            "with its historical lineage",
            "only the dependent Level 3 repository alignment",
        )),
        ("exclusions", (
            "Do not do more Phase 9 work on this host to operate 556b "
            "through Lazarus, Windows VM or Wine",
            "Do not identify Templot-derived values as independent "
            "without evidence",
            "not production requirements without independent engineering "
            "justification",
            "Preserve the frozen contracts, source identities, historical "
            "lineage and failed evidence",
            "Phase 9A stays Open at 1/4 under D-P9-004",
            "Exits 9A-1–3 stay Pending",
            "Phase 9B stays Not started at 0/6",
            "No product source, chair value, numerical tolerance, "
            "definition, assisted S1 pilot, physical fit, package or "
            "production output is accepted",
            "No positive rights claim, third-party permission, risk closure, "
            "performance result, release or legacy removal follows",
            "All 24 risk states, owners, deadlines and controls stay "
            "unchanged",
            "D-P6-008 stays Deferred — unmet and TERM-R04 stays open",
            "Output stays private-development and project status stays unknown",
            "no authority to publish or merge this new candidate",
        )),
    ):
        value = model[field]
        _require(
            isinstance(value, str)
            and all(clause in _semantic_text(value) for clause in clauses),
            "D-P9-005 " + field + " boundary drifted",
        )

    _validate_dp9_006_decision(records[7], set(split))
    _validate_dp9_007_decision(records[8], set(split))
    _validate_dp9_008_decision(records[9], set(split))
    _validate_dp9_009_decision(records[10], set(split))
    _validate_dp9_010_decision(records[11], set(split))


def _validate_dp9_009_decision(
    admission: dict[str, object], fields: set[str],
) -> None:
    """Bind pilot acceptance without closing Phase 9A or widening scope."""
    _require(
        isinstance(admission, dict)
        and set(admission) == fields
        and admission["id"] == "D-P9-009"
        and admission["decided_on"] == "2026-10-09"
        and admission["status"] == "Accepted"
        and admission["evidence"] == DP9_009_PANEL
        and admission["panel_record"] == DP9_009_PANEL
        and admission["panel_required_under_current_policy"] is True,
        "D-P9-009 identity, status or panel routing drifted",
    )
    _require(
        admission["authority"] == EXPECTED_DP9_009_AUTHORITY,
        "D-P9-009 exact owner authority drifted",
    )
    for identity in DP9_009_IDENTITIES[:4]:
        _require(
            identity in str(admission["decision"]),
            "D-P9-009 decision identity drifted",
        )
    for field, clauses in (
        ("decision", (
            "Accept only Phase 9A Exit 9A-3 for the frozen reference-only "
            "assisted S1 pilot with the D-P9-007 conditions. This acceptance "
            "includes its declared components, landmarks and findings that "
            "the project keeps",
            "The same ChairDefinition and procedural chair generator stay",
            "The unchanged thirteen D-P9-007 criteria apply only to this "
            "exact frozen assisted S1 pilot, with complete finite "
            "face and section correspondence",
            "Phase 9A is Open at 4/4",
            "All four Phase 9A exits are Evidenced and owner-accepted",
            "Phase 9A is not closed",
            "Phase 9B stays Not started at 0/6",
        )),
        ("exclusions", (
            "Preserve the D-P9-007 criteria and numerical limits",
            "This decision claims no measured whole-surface distribution "
            "or independently derived absolute base/seat overlap magnitude",
            "All 119 lineage records stay derived and reference-only",
            "All 113 source quantities keep unresolved physical "
            "measurement uncertainty",
            "Preserve product geometry, numerical implementation, frozen "
            "package bytes, historical package metadata, source lineage "
            "and the 113-entry register",
            "The package keeps acceptance: not-accepted and validation: "
            "not-run",
            "This external decision accepts only the identified assisted "
            "S1 pilot and Exit 9A-3",
            "D-P9-006, D-P9-007 and D-P9-008 keep their historical meaning",
            "This decision accepts no independent prototype dimension, "
            "physical fit, preload, retention, manufacturing capability, "
            "production package, output or rights claim",
            "Arbitrary automatic scan assimilation stays outside the RC "
            "qualification matrix",
            "D-P9-004 private-use conditions and D-P9-005 production "
            "duties stay",
            "All 24 risk states, owners, deadlines and controls stay "
            "unchanged",
            "Keep all L1 repair limits, D-P6-008 Deferred — unmet, TERM-R04 "
            "open and all legacy-retirement conditions",
            "Output stays private-development and project status stays "
            "unknown",
            "Publish one draft PR with a PASS result from CI for its exact "
            "head. Do not merge or close Phase 9A",
            "This decision authorises no product implementation or Phase 9B "
            "work",
        )),
    ):
        value = admission[field]
        _require(
            isinstance(value, str)
            and all(clause in _semantic_text(value) for clause in clauses),
            "D-P9-009 " + field + " boundary drifted",
        )


def _validate_dp9_009_admission(evidence: str) -> None:
    """Keep the owner decision, pilot evidence and limits in one panel."""
    anchor = '<a id="phase-9a-exit-3-acceptance-panel"></a>'
    _require(evidence.count(anchor) == 1, "D-P9-009 panel anchor drifted")
    panel = _section(evidence, DP9_009_HEADING)
    _require(
        "\n\n".join(_blockquote_paragraphs(panel))
        == EXPECTED_DP9_009_AUTHORITY,
        "D-P9-009 exact panel authority drifted or was relocated",
    )
    for identity in DP9_009_IDENTITIES:
        _require(identity in panel, "D-P9-009 evidence identity drifted")
    for anchor in (
        "bounded-exit-9a-3-acceptance-under-d-p9-009",
        "s1-reference-comparison-criteria-under-d-p9-007",
    ):
        _require(
            "../../phase-evidence/S1_PILOT_PLAN.md#" + anchor in panel,
            "D-P9-009 canonical owner link drifted",
        )
    flat = _semantic_text(panel)
    for clause in (
        "Richard accepts only Exit 9A-3 for the frozen reference-only "
        "assisted S1 pilot with the D-P9-007 conditions",
        "This acceptance includes its declared components, landmarks and "
        "findings that the project keeps",
        "The four exit criteria stay unchanged",
        "Phase 9A is Open at 4/4",
        "All four Phase 9A exits are Evidenced and owner-accepted",
        "Phase 9A is not closed",
        "Phase 9B stays Not started at 0/6",
        "The method uses the same neutral ChairDefinition and procedural "
        "chair generator",
        "apply only to this exact frozen assisted S1 pilot",
        "This decision adds no geometry, numerical limit or product behaviour",
        "Proceed with bounded conditions",
        "All 24 risk states, owners, deadlines, treatments and controls "
        "stay unchanged",
        "This decision closes no risk",
        "This is not external independence",
        "Product geometry, numerical implementation, package bytes, "
        "historical package metadata, source lineage and the 113-entry "
        "register stay unchanged",
        "D-P9-006, D-P9-007 and D-P9-008 keep their historical meaning",
        "The package keeps acceptance: not-accepted and validation: not-run",
        "This external decision accepts only the identified assisted S1 "
        "pilot and Exit 9A-3",
        "This decision accepts no independent prototype dimension, "
        "physical fit, preload, retention, manufacturing capability, "
        "production package, output or rights claim",
        "It claims no measured whole-surface distribution or independently "
        "derived absolute base/seat overlap magnitude",
        "D-P9-004 private-use conditions and D-P9-005 production duties stay",
        "All L1 repair limits, D-P6-008, TERM-R04 and legacy-retirement "
        "conditions stay",
        "Output stays private-development and project status stays "
            "unknown",
        "Publish one draft PR with a PASS result from CI for its exact "
        "head. Do not merge or close Phase 9A",
        "This decision selects no product implementation or Phase 9B work",
    ):
        _require(clause in flat, "D-P9-009 panel boundary drifted: " + clause)


def _validate_dp9_009_validation(validation: str) -> None:
    """Apply existing comparison criteria only to the accepted pilot."""
    section = direct_section_content(
        validation, "6. Chair-definition and assimilation validation", level=3,
    )
    paragraph = _require_paragraph(
        section,
        "D-P9-009 accepts only the frozen assisted S1 pilot for Exit 9A-3 "
        "reference-only architecture proof. The unchanged 13 D-P9-007 "
        "criteria, with complete finite face and section correspondence, "
        "apply only to that exact frozen assisted S1 pilot. The owner "
        "accepts its declared components, landmarks and findings that the "
        "project keeps.<br><br>Source-coordinate calibration is not physical "
        "measurement calibration. No value becomes a measured physical "
        "dimension or independently evidenced prototype fact. This "
        "decision claims no measured whole-surface distribution or "
        "independently derived absolute base/seat overlap magnitude. It "
        "changes no numerical limit, production duty or validation "
        "requirement outside this bounded acceptance.<br><br> Phase 9A stays "
        "Open at 4/4. Phase 9B stays Not started at 0/6.",
        "D-P9-009 validation applicability drifted or was relocated",
    )
    _require_links(
        paragraph,
        (("D-P9-009", "history/phase-closeouts/PHASE9A_CLOSEOUT.md"
          "#phase-9a-exit-3-acceptance-panel"),
         ("frozen assisted S1 pilot", "phase-evidence/S1_PILOT_PLAN.md"
          "#bounded-exit-9a-3-acceptance-under-d-p9-009")),
        "D-P9-009 validation owner links drifted",
    )


def _validate_dp9_008_decision(
    admission: dict[str, object], fields: set[str],
) -> None:
    """Bind Exit 9A-2 admission to the owner's frozen research scope."""
    _require(
        isinstance(admission, dict)
        and set(admission) == fields
        and admission["id"] == "D-P9-008"
        and admission["decided_on"] == "2026-10-09"
        and admission["status"] == "Accepted"
        and admission["evidence"] == DP9_008_PANEL
        and admission["panel_record"] == DP9_008_PANEL
        and admission["panel_required_under_current_policy"] is True,
        "D-P9-008 identity, status or panel routing drifted",
    )
    _require(
        admission["authority"] == EXPECTED_DP9_008_AUTHORITY,
        "D-P9-008 exact owner authority drifted",
    )

    for identity in DP9_008_IDENTITIES[:4]:
        _require(
            identity in str(admission["decision"]),
            "D-P9-008 decision identity drifted",
        )
    for field, clauses in (
        ("decision", (
            "Accept only Phase 9A Exit 9A-2 for the exact frozen "
            "five-component S1 reference under the thirteen criteria "
            "that D-P9-007 accepts",
            "Phase 9A is Open at 3/4",
            "Exits 9A-1, 9A-2 and 9A-4 are Evidenced and owner-accepted",
            "Exit 9A-3 stays Pending",
            "Phase 9B stays Not started at 0/6",
        )),
        ("exclusions", (
            "Preserve the D-P9-007 criteria and numerical limits",
            "Complete finite face and section correspondence stays "
            "the accepted comparison",
            "Its absolute common volume stays a native observation",
            "This decision claims no measured whole-surface distribution "
            "or independently derived absolute base/seat overlap magnitude",
            "Preserve product geometry, numerical implementation, frozen "
            "package bytes, historical package metadata, source lineage "
            "and the 113-entry register",
            "The package keeps acceptance: not-accepted and "
            "validation: not-run",
            "This external decision accepts the identified evidence for "
            "Exit 9A-2 only",
            "D-P9-006 and D-P9-007 keep their historical meaning",
            "This decision accepts no assisted S1 pilot, independent "
            "prototype dimension, physical fit, preload, retention, "
            "manufacturing capability, production package, output or "
            "rights claim",
            "D-P9-004 private-use conditions and D-P9-005 production "
            "duties stay",
            "All 24 risk states, owners, deadlines and controls stay "
            "unchanged",
            "Keep all L1 repair limits, D-P6-008 Deferred — unmet, "
            "TERM-R04 open and all legacy-retirement conditions",
            "Output stays private-development and project status stays "
            "unknown",
            "Publish one draft PR with a PASS result from CI for its "
            "exact head. Do not merge",
            "This decision authorises no product implementation, Phase 9A "
            "closeout or Phase 9B work",
        )),
    ):
        value = admission[field]
        _require(
            isinstance(value, str)
            and all(clause in _semantic_text(value) for clause in clauses),
            "D-P9-008 " + field + " boundary drifted",
        )


def _validate_dp9_008_admission(evidence: str) -> None:
    """Require the exact decision and retained evidence in their panel."""
    anchor = '<a id="phase-9a-exit-2-acceptance-panel"></a>'
    _require(evidence.count(anchor) == 1, "D-P9-008 panel anchor drifted")
    panel = _section(evidence, DP9_008_HEADING)
    _require(
        "\n\n".join(_blockquote_paragraphs(panel))
        == EXPECTED_DP9_008_AUTHORITY,
        "D-P9-008 exact panel authority drifted or was relocated",
    )
    for identity in DP9_008_IDENTITIES:
        _require(identity in panel, "D-P9-008 evidence identity drifted")
    for link in (
        "#phase-9a-reference-comparison-criteria-panel",
        "../../phase-evidence/S1_PILOT_PLAN.md"
        "#s1-reference-comparison-criteria-under-d-p9-007",
    ):
        _require(
            any(target == link for _label, target in
                MARKDOWN_LINK_RE.findall(panel)),
            "D-P9-008 canonical owner link drifted",
        )

    flat = _semantic_text(panel)
    for clause in (
        "Richard accepts only Exit 9A-2 for the exact frozen "
        "five-component S1 reference under D-P9-007",
        "The four exit criteria stay unchanged",
        "Phase 9A is Open at 3/4",
        "Exit 9A-3 stays Pending",
        "Phase 9B stays Not started at 0/6",
        "Standalone and qualified FreeCAD tests give PASS results for "
        "package load, round-trip and rejection of corrupt or unsupported "
        "packages",
        "The tests preserve the separation of prototype geometry, model "
        "rail-fit policy and manufacturing compensation",
        "This decision adds no geometry, numerical limit or product "
        "behaviour",
        "Proceed with bounded conditions",
        "This decision closes no risk",
        "This is not external independence",
        "Its absolute common volume stays a native observation",
        "This decision claims no measured whole-surface distribution or "
        "independently derived absolute base/seat overlap magnitude",
        "Product geometry, numerical implementation, package bytes, "
        "historical package metadata, source lineage and the 113-entry "
        "register stay unchanged",
        "D-P9-006 and D-P9-007 keep their historical meaning",
        "The package keeps acceptance: not-accepted and validation: not-run",
        "This external decision accepts the identified evidence for "
        "Exit 9A-2 only",
        "This decision accepts no assisted S1 pilot, independent prototype "
        "dimension, physical fit, preload, retention, manufacturing "
        "capability, production package, output or rights claim",
        "D-P9-004 private-use conditions and D-P9-005 production duties stay",
        "All L1 repair limits, D-P6-008, TERM-R04 and legacy-retirement "
        "conditions stay",
        "Output stays private-development and project status stays unknown",
        "Publish one draft PR with a PASS result from CI for its exact "
        "head. Do not merge",
        "This decision selects no product implementation, Phase 9A "
        "closeout or Phase 9B work",
    ):
        _require(clause in flat, "D-P9-008 panel boundary drifted: " + clause)


def _validate_dp9_007_decision(
    criteria: dict[str, object], fields: set[str],
) -> None:
    """Accept reference criteria without accepting another phase exit."""
    _require(
        isinstance(criteria, dict)
        and set(criteria) == fields
        and criteria["id"] == "D-P9-007"
        and criteria["decided_on"] == "2026-10-08"
        and criteria["status"] == "Accepted"
        and criteria["evidence"] == DP9_007_PANEL
        and criteria["panel_record"] == DP9_007_PANEL
        and criteria["panel_required_under_current_policy"] is True,
        "D-P9-007 identity, status or panel routing drifted",
    )
    _require(
        criteria["authority"] == EXPECTED_DP9_007_AUTHORITY,
        "D-P9-007 exact owner authority drifted",
    )
    _require(
        DP9_007_IDENTITIES[0] in str(criteria["decision"]),
        "D-P9-007 accepted source identity drifted",
    )
    for field, clauses in (
        ("decision", (
            "Accept the 13 S1 reference-comparison criteria and their "
            "bounded conditions",
            "exact frozen package, manifest and A0 rail section",
            "The comparison uses complete finite face and section "
            "correspondence. Separate surface maximum and distribution "
            "statistics are not necessary for this declared faceted reference",
            "existing numerical limits and dimensional propagation become "
            "accepted reference-comparison criteria only",
            "Exit 9A-2 stays Pending until separate owner acceptance",
            "Phase 9A stays Open at 2/4",
            "Exit 9A-3 stays Pending",
            "Phase 9B stays Not started at 0/6",
        )),
        ("exclusions", (
            "This decision accepts criteria only",
            "It accepts no exit, assisted S1 pilot, independent prototype "
            "dimension, physical fit, preload, retention, manufacturing "
            "capability, production package, output or rights claim",
            "base/seat overlap magnitude stays a native observation",
            "This decision claims no measured whole-surface distribution",
            "Preserve product geometry, numerical implementation, package "
            "bytes, historical package metadata, source lineage and the "
            "113-entry register",
            "D-P9-006 keeps its historical meaning",
            "D-P9-004 private-use conditions and D-P9-005 production duties "
            "stay",
            "All 24 risk states, owners, deadlines and controls stay "
            "unchanged",
            "Keep D-P6-008 Deferred — unmet, TERM-R04 open, all L1 repair "
            "limits and legacy-retirement conditions",
            "Output stays private-development and project status stays "
            "unknown",
            "Authorise repository alignment only",
            "No product implementation or Phase 9B opening follows",
        )),
    ):
        value = criteria[field]
        _require(
            isinstance(value, str)
            and all(clause in _semantic_text(value) for clause in clauses),
            "D-P9-007 " + field + " boundary drifted",
        )


def _validate_dp9_007_criteria(evidence: str) -> None:
    """Bind the policy panel to its exact authority and local evidence."""
    anchor = '<a id="phase-9a-reference-comparison-criteria-panel"></a>'
    _require(evidence.count(anchor) == 1, "D-P9-007 panel anchor drifted")
    panel = _section(evidence, DP9_007_HEADING)
    _require(
        "\n\n".join(_blockquote_paragraphs(panel))
        == EXPECTED_DP9_007_AUTHORITY,
        "D-P9-007 exact panel authority drifted or was relocated",
    )
    for identity in DP9_007_IDENTITIES:
        _require(identity in panel, "D-P9-007 evidence identity drifted")
    for link in (
        "../../phase-evidence/S1_PILOT_PLAN.md"
        "#s1-reference-comparison-criteria-under-d-p9-007",
        "#phase-9a-exit-1-acceptance-panel",
    ):
        _require(
            any(target == link for _label, target in
                MARKDOWN_LINK_RE.findall(panel)),
            "D-P9-007 canonical owner link drifted",
        )
    flat = _semantic_text(panel)
    for clause in (
        "Richard accepts the 13 comparison criteria and their bounded "
        "conditions for the exact frozen five-component S1 reference",
        "This decision changes comparison authority only",
        "Exit 9A-2 stays Pending until separate owner acceptance",
        "Phase 9A stays Open at 2/4",
        "Exit 9A-3 stays Pending",
        "Phase 9B stays Not started at 0/6",
        "This frozen faceted reference uses complete finite face and "
        "section correspondence. Separate surface maximum and distribution "
        "statistics are not necessary for this comparison",
        "accepted numerical limits keep their existing values and "
        "dimensional propagation",
        "They are reference-comparison criteria only",
        "They are not physical-fit or manufacturing tolerances",
        "base/seat overlap relation has independent support",
        "Its absolute common volume stays a native observation, not an "
        "independently derived value",
        "This decision claims no measured whole-surface distribution",
        "This decision changes no package bytes, historical package "
        "metadata, source geometry, numerical implementation or entry "
        "in the 113-entry register",
        "Source values and the detailed source comparison stay local "
        "and untracked",
        "These results do not accept Exit 9A-2",
        "Proceed with bounded conditions",
        "Their owners, deadlines, treatments and controls stay unchanged",
        "This decision closes no risk",
        "author and reviewer share one agent team and workspace",
        "D-P9-006 keeps its historical meaning",
        "This decision accepts no assisted S1 pilot, independent prototype "
        "dimension, physical fit, preload, retention, manufacturing "
        "capability, production package, output or rights claim",
        "D-P9-004 private-use conditions and D-P9-005 production duties stay",
        "All L1 repair limits, D-P6-008, TERM-R04 and legacy-retirement "
        "conditions stay",
        "Output stays private-development and project status stays unknown",
        "authority covers repository alignment only, with no product "
        "implementation",
    ):
        _require(clause in flat, "D-P9-007 panel boundary drifted: " + clause)


def _validate_dp9_007_validation(validation: str) -> None:
    """Limit the finite-surface policy to the declared frozen reference."""
    section = direct_section_content(
        validation, "6. Chair-definition and assimilation validation", level=3,
    )
    paragraph = _require_paragraph(
        section,
        "For the exact frozen S1 reference, D-P9-007 accepts the 13 "
        "reference-comparison criteria. Complete finite face and section "
        "correspondence is the comparison method for that declared faceted "
        "reference. Separate surface maximum and distribution statistics "
        "are not necessary for this comparison. The numerical "
        "limits control reference comparison, not physical fit or production. "
        "This decision accepts neither Exit 9A-2 nor the assisted S1 pilot. "
        "The other comparison and production duties stay unchanged.",
        "D-P9-007 validation applicability drifted or was relocated",
    )
    _require_links(
        paragraph,
        (("D-P9-007", "history/phase-closeouts/PHASE9A_CLOSEOUT.md"
          "#phase-9a-reference-comparison-criteria-panel"),
         ("13 reference-comparison criteria", "phase-evidence/S1_PILOT_PLAN.md"
          "#s1-reference-comparison-criteria-under-d-p9-007")),
        "D-P9-007 validation owner links drifted",
    )


def _validate_dp9_006_decision(
    admission: dict[str, object], fields: set[str],
) -> None:
    """Bind the new owner decision without changing historical records."""
    _require(
        isinstance(admission, dict)
        and set(admission) == fields
        and admission["id"] == "D-P9-006"
        and admission["decided_on"] == "2026-10-08"
        and admission["status"] == "Accepted"
        and admission["evidence"] == DP9_006_PANEL
        and admission["panel_record"] == DP9_006_PANEL
        and admission["panel_required_under_current_policy"] is True,
        "D-P9-006 identity, status or panel routing drifted",
    )
    _require(
        admission["authority"] == EXPECTED_DP9_006_AUTHORITY,
        "D-P9-006 exact owner authority drifted",
    )
    for identity in DP9_006_IDENTITIES:
        _require(
            identity in str(admission["decision"]),
            "D-P9-006 decision identity drifted",
        )
    for field, clauses in (
        ("decision", (
            "Accept only the frozen five-component S1 ChairDefinition and "
            "Phase 9A Exit 9A-1 for reference-only architecture proof",
            "existing L1 proof supports the different-pattern condition "
            "through the same neutral ChairDefinition schema and "
            "procedural chair generator",
            "Phase 9A is Open at 2/4",
            "Exits 9A-1 and 9A-4 are Evidenced and owner-accepted",
            "Exits 9A-2 and 9A-3 stay Pending",
            "Phase 9B stays Not started at 0/6",
        )),
        ("exclusions", (
            "evidence condition only for the named frozen S1 "
            "ChairDefinition and Exit 9A-1",
            "Independent engineering evidence, explicit provenance and "
            "accepted numerical tolerances remain mandatory for production",
            "leaves the frozen package bytes and historical acceptance: "
            "not-accepted and validation: not-run metadata unchanged",
            "supersedes historical acceptance only for the bounded "
            "9A-1 reference scope",
            "No product source, canonical dimension, rail profile, "
            "numerical tolerance, manufacturing assumption or 113-entry "
            "register changes",
            "No assisted S1 pilot, physical fit, preload, retention, "
            "manufacturing capability, production package, output or "
            "rights claim is accepted",
            "Construction guards are not accepted reference tolerances "
            "or physical-fit tolerances",
            "No new L1 package acceptance or use authority follows",
            "L1 repair limits stay at 2/2 and at 1/1 for the last repair",
            "No further L1 repair is permitted",
            "All 24 risk states, owners, deadlines and controls stay "
            "unchanged",
            "D-P6-008 stays Deferred — unmet and TERM-R04 stays open",
            "Keep D-P9-004 private-use conditions",
            "No third-party permission, risk closure, performance result, "
            "release or legacy removal follows",
            "Output stays private-development and project status stays "
            "unknown",
        )),
    ):
        value = admission[field]
        _require(
            isinstance(value, str)
            and all(clause in _semantic_text(value) for clause in clauses),
            "D-P9-006 " + field + " boundary drifted",
        )


def _validate_dp9_006_admission(evidence: str) -> None:
    """Bind the frozen reference proof to the single newly accepted exit."""
    anchor = '<a id="phase-9a-exit-1-acceptance-panel"></a>'
    _require(evidence.count(anchor) == 1, "D-P9-006 panel anchor drifted")
    panel = _section(
        evidence, "D-P9-006 Phase 9A Exit 1 acceptance panel — 2026-10-08",
    )
    _require(
        "\n\n".join(_blockquote_paragraphs(panel))
        == EXPECTED_DP9_006_AUTHORITY,
        "D-P9-006 exact panel authority drifted or was relocated",
    )
    for identity in DP9_006_IDENTITIES:
        _require(identity in panel, "D-P9-006 evidence identity drifted")
    flat = _semantic_text(panel)
    for clause in (
        "Richard accepts only the frozen S1 ChairDefinition and Exit 9A-1 "
        "for reference-only architecture proof",
        "The four exit criteria stay unchanged",
        "D-P9-004 keeps Exit 9A-4 accepted",
        "Phase 9A is Open at 2/4",
        "Exits 9A-2 and 9A-3 stay Pending",
        "Phase 9B stays Not started at 0/6",
        "Repeat construction needs no source scan/CAD file or FreeCAD "
        "geometry from the first construction",
        "existing L1 proof uses the same neutral ChairDefinition schema "
        "and procedural chair generator",
        "five named chair components and seven solids",
        "more than an S1 dimension variant",
        "No L1 package is accepted for production or additional use",
        "A five-box or opaque-mesh fallback has no production-ready status",
        "Independent production evidence is not necessary before this "
        "acceptance",
        "D-P9-005 continues to require independent engineering evidence, "
        "explicit provenance and accepted tolerances for production",
        "This external decision identifies the frozen package and "
        "manifest by their hashes",
        "acceptance: not-accepted and validation: not-run keep their "
        "historical values",
        "The package bytes do not change",
        "supersedes those historical acceptance fields only for the "
        "bounded 9A-1 reference scope",
        "are not accepted reference tolerances or physical-fit tolerances",
        "No assisted S1 pilot, preload, retention or manufacturing "
        "capability is accepted",
        "This decision gives no independent evidence for a Templot "
        "dimension as a prototype fact",
        "Proceed with bounded conditions",
        "author and reviewer share one agent team and workspace",
        "All 24 risk states, owners, deadlines and controls stay unchanged",
        "A known restriction stops the proposed use",
        "No production package, output, rights claim, third-party permission, "
        "risk closure, performance result, release or legacy removal is "
        "accepted",
        "D-P6-008 stays Deferred — unmet and TERM-R04 stays open",
        "Output stays private-development and project status stays unknown",
    ):
        _require(clause in flat, "D-P9-006 panel boundary drifted: " + clause)


def _validate_dp9_005_evidence_model(evidence: str) -> None:
    """Keep evidence-method authority separate from chair acceptance."""
    anchor = '<a id="phase-9-chair-evidence-model-panel"></a>'
    _require(evidence.count(anchor) == 1, "D-P9-005 panel anchor drifted")
    panel = _section(
        evidence, "D-P9-005 Phase 9 chair evidence model panel — 2026-10-07",
    )
    quote = "\n\n".join(_blockquote_paragraphs(panel))
    _require(
        hashlib.sha256(quote.encode("utf-8")).hexdigest()
        == EXPECTED_DP9_005_AUTHORITY_SHA256,
        "D-P9-005 exact panel authority drifted or was relocated",
    )
    flat = _semantic_text(panel)
    for clause in (
        "89f5441bed8f8b1b6c7e0c3a400246994923d72b",
        "It does not change the acceptance of Exit 9A-4",
        "Proceed with bounded conditions",
        "reviewer and author are in the same agent team and workspace",
        "All 24 risk states, owners, deadlines and controls stay unchanged",
        "Third-party permission by itself cannot prove engineering validity",
        "Source-derived PASS results do not become independent engineering "
        "evidence",
        "Phase 9A stays Open at 1/4 under D-P9-004",
        "Exits 9A-1–3 stay Pending",
        "Phase 9B stays Not started at 0/6",
        "No product change, definition, numerical tolerance, assisted S1 "
        "pilot, physical fit, package or production output is accepted",
        "This decision supplies no authority to publish or merge this "
        "new candidate",
    ):
        _require(clause in flat, "D-P9-005 panel boundary drifted: " + clause)


def _validate_dp9_004_admission(evidence: str) -> None:
    """Bind the owner instruction, raw evidence and single-exit admission."""
    anchor = '<a id="phase-9a-exit-4-admission-panel"></a>'
    _require(
        evidence.count(anchor) == 1,
        "D-P9-004 acceptance panel anchor drifted",
    )
    panel = _section(
        evidence, "D-P9-004 Phase 9A Exit 4 acceptance panel — 2026-10-07",
    )
    _require(
        " ".join(_blockquote_paragraphs(panel))
        == _semantic_text(EXPECTED_DP9_004_AUTHORITY),
        "D-P9-004 exact panel authority drifted or was relocated",
    )
    flat = _semantic_text(panel)
    for identity in (
        "2faddc9c1bc0ab3a60553f8a9ab14b9e04d7a14608f3404259cbf262f7309cf3",
        "df5ae7d941754ed7c18ea450d1d22559c61efbd5baaa638d2e84fa9d96b8e4c7",
        "cf45882bbdfa645bd893a22ca0e7f9200810282a2aab015c98074e0c1aee941a",
        "base-plinth", "rail-seat", "key", "inner-jaw", "outer-jaw",
        "tmp/phase9a-post144-cycle/owner-decision-packet.json",
        "tmp/phase9a-post144-cycle/admission-challenge/evidence-admission.json",
        "../../LICENSING_BOUNDARIES.md#phase-9a-reference-only-research",
    ):
        _require(identity in panel, "D-P9-004 evidence identity drifted")
    for clause in (
        "Richard is the panel chair and owns the decision",
        "independent reviewer for the same source state",
        "Proceed with bounded conditions",
        "reviewers share one agent team and filesystem",
        "not a professional rights review",
        "It does not admit the L1 package",
        "NOASSERTION",
        "acceptance.status = not-accepted",
        "not-performed",
        "no positive rights claim or third-party permission",
        "All 24 risks keep their recorded states, owners, deadlines and "
        "control effectiveness",
        "D-P6-008 stays Deferred — unmet",
        "TERM-R04 stays open",
        "A known restriction on the proposed private research use stops that use",
        "Accept Exit 9A-4 only",
        "Phase 9A at 1/4",
        "Keep Exits 9A-1–3 Pending and Phase 9B Not started at 0/6",
        "Accept no S1 definition, numerical tolerance, assisted S1 pilot, "
        "physical fit, package or production output",
        "Accept no performance result, release, risk closure or legacy "
        "removal",
        "Output stays private-development and project status stays unknown",
        "The L1 repair limit is 2/2",
        "The owner-authorised terminal repair limit is 1/1",
        "No more L1 repairs are permitted under either limit",
        "This cycle changes no product source, research input or package "
        "acceptance field",
    ):
        _require(clause in flat, "D-P9-004 panel boundary drifted: " + clause)


def _validate_dp8_005_acceptance(evidence: str) -> None:
    """Bind Exit 2 acceptance without phase closure or wider GUI claims."""
    panel = _section(evidence, "Phase 8 Exit 2 acceptance panel — 2026-10-01")
    decision = _load_json(PHASE8_DECISIONS_PATH)["decisions"][8]
    quotes = _blockquote_paragraphs(panel)
    criterion = (
        "Creation, parameter editing, selection, undo/redo, save/reopen, "
        "validation, and export pass in the real GUI."
    )
    _require(
        '<a id="phase-8-exit-2-acceptance-panel"></a>' in evidence
        and quotes[:1] == [criterion],
        "D-P8-005 unchanged criterion or panel anchor drifted",
    )
    _require(
        " ".join(quotes[1:]) == _semantic_text(str(decision["authority"])),
        "D-P8-005 exact owner instruction drifted or was relocated",
    )
    rows = [
        _cells(line)
        for line in panel.splitlines()
        if line.startswith("| ")
    ]
    _require(
        len(rows) == 9
        and all(len(row) == 3 and all(row) for row in rows)
        and [row[0] for row in rows[2:]] == [
            "Creation", "Parameter editing", "Selection", "Undo/redo",
            "Save/reopen", "Validation", "Export",
        ],
        "D-P8-005 real-GUI operation matrix drifted",
    )
    flat = _semantic_text(panel)
    for clause in (
        "D-P8-005 accepts Exit 2 at protected main "
        "c82b335c58c1a0399358dfa5f3690eaac219a9aa for the reviewed "
        "TO-001 and XO-001 examples",
        "Phase 8 is Open at 4/4",
        "All four exits are Evidenced and owner-accepted",
        "Phase 8 stays Open",
        "Phase 9 stays Not started",
        "It did not use checks without that display in place of those "
        "checks",
        "This panel claims no new FreeCAD operation",
        "48 source hashes equal to the source at c82b335",
        "Each check examines selected_objects in "
        "SelectedProductionExportDialog six times. Those data stay equal",
        "Ten mandatory probe_2d_export_bounds operations complete and "
        "close their temporary documents",
        "The repair preserves that empty value and the operations that use "
        "highlighted_record_ids",
        "Use of the previous evidence supplies no new result at c82b335",
        "linux-x86_64-flatpak-freecad-1.1.3-py3.13.15-qt6.11.2",
        "It gives no product-performance acceptance",
        "Independent reviewer /root/exit2_admission_evidence",
        "/root/exit2_source_currency examines the source changes and "
        "conditions for use of the previous checks",
        "/root/exit2_admission_risks examines all 24 live risks",
        "These reviewers did not make the PR #126 repair or do its checks",
        "The panel recommendation is Proceed with bounded conditions",
        "No risk owner, deadline, treatment, severity, disposition or "
        "control effectiveness changes",
        "The recorded owners must complete the necessary work by the "
        "recorded deadlines",
        "They do not prove every input, control, selection route or host "
        "profile",
        "The evidence does not show TO-001 output after a person selects "
        "a FreeCAD object",
        "The accepted checks with PASS results for that route use XO-001 "
        "only",
        "The project keeps the previous NO_SELECTED_PRODUCTION_ITEMS "
        "failures and the evidence for failure classification",
        "The mandatory operations occur in the checks with PASS results",
        "The previous check without those operations supplies evidence for "
        "failure classification only",
        "The project does not have the complete source of the initial "
        "failed test",
        "No previous failed evidence becomes a PASS result through this "
        "decision",
        "The limitation for straight TO-001 Edit across versions stays. The "
        "source limitations for previous checks stay",
        "The limitations for wider persistence, host profiles and "
        "production metadata stay",
        "The causes of previous hash differences are unknown",
        "The evidence does not show identical output files from checks with "
        "and without the FreeCAD display. This limitation applies before "
        "any change to those files",
        "The repair does not put Gui.Selection back to its initial state",
        "The SVG and CSV checks do not show results for every output format",
        "The Exit 1, Exit 3 and Exit 4 conditions and limitations stay",
        "A new snapshot for independent preservation is necessary now",
        "The evidence does not show a new snapshot of the current worktrees "
        "and the most recent evidence files",
        "Local preservation does not prove independent preservation",
        "Richard must complete the independent preservation",
        "The implementation/QA owner must make sure that all work obeys the "
        "recovery policy",
        "This acceptance does not complete that work. It authorises no "
        "change to the deadline or removal of the condition",
        "Before a separate decision to close Phase 8, the panel must "
        "examine the snapshot of the current worktrees and evidence. The "
        "panel must also examine whether the snapshot is current. It must "
        "examine the applicable evidence for Backup and restore acceptance",
        "A person controls physical USB removal and separate storage. The "
        "evidence does not show completion of those actions",
        "This decision authorises no retirement",
        "D-P6-008 stays Deferred — unmet and mandatory before Phase 10 "
        "beta acceptance",
        "TERM-R04 stays open",
        "Output stays private-development and project status stays unknown",
        "B14/B15 identities, the inherited B15 host and the "
        "development-only comparison oracle stay",
        "Every comparison, adapter, caller, removal and legacy-retirement "
        "condition stays",
        "It accepts no product change, risk closure, performance result, "
        "wider migration, production clearance, phase closure, release or "
        "legacy-path removal",
        "They authorise the merge after acceptance from an independent "
        "reviewer. Checks for the exact candidate must give PASS",
    ):
        _require(clause in flat, "D-P8-005 bounded condition drifted: " + clause)


def _validate_dp8_004_acceptance(evidence: str) -> None:
    """Bind Exit 1 acceptance to its exact source and representative proof."""
    panel = _section(evidence, "Phase 8 Exit 1 acceptance panel — 2026-09-30")
    decision = _load_json(PHASE8_DECISIONS_PATH)["decisions"][7]
    quotes = _blockquote_paragraphs(panel)
    criterion = (
        "Turnouts and crossovers retain accepted geometry, topology, timber "
        "decisions, identities, findings, and production records."
    )
    _require(
        '<a id="phase-8-exit-1-acceptance-panel"></a>' in evidence
        and quotes[:1] == [criterion],
        "D-P8-004 unchanged criterion or panel anchor drifted",
    )
    _require(
        " ".join(quotes[1:]) == _semantic_text(str(decision["authority"])),
        "D-P8-004 exact owner instruction drifted or was relocated",
    )
    flat = _semantic_text(panel)
    for clause in (
        "D-P8-004 accepts Exit 1 at protected main "
        "44eb4bf33d984afb9a6a8b0a14a00d1b02dc1eab for the reviewed "
        "straight and curved TO-001 and XO-001 examples",
        "Phase 8 is Open at 3/4",
        "Exits 3 and 4 keep their accepted status",
        "Exit 2 stays Pending",
        "Exit 3 acceptance alone does not supply that evidence",
        "all 82 ordered timber records and unique identities",
        "all 86 records and their connections to stored objects",
        "two findings from the earlier source and seven resolved findings",
        "all analysis data except performance_timings_ms",
        "Curved TO Create/Edit has ten ordered records",
        "Curved XO has four direct records and an eight-record index",
        "The 48 TO source hashes and 58 XO source hashes are the same "
        "as those at 44eb4bf",
        "The panel claims no new FreeCAD or GUI run",
        "Independent reviewer /root/exit1_admission",
        "all 24 live risks",
        "recommendation is Proceed with bounded conditions for Exit 1",
        "No risk owner, deadline, treatment, severity, disposition or "
        "control effectiveness changes",
        "The recorded owners must complete these duties by their "
        "recorded deadlines",
        "The fixtures are examples. They give no evidence for every "
        "turnout or crossover workflow",
        "The evidence does not show equivalent straight TO Edit results "
        "across versions",
        "The earlier GUI evidence keeps its source limitations",
        "Current-source GUI evidence does not include the complete "
        "curved workflow",
        "The B16 NO_SELECTED_PRODUCTION_ITEMS failure stays unresolved "
        "when the person selects an object before export",
        "Successful export from highlighted rows does not resolve that failure",
        "The limitations for wider persistence, host profiles and "
        "production metadata stay",
        "The causes of older digest differences remain unknown",
        "The evidence does not show that GUI and headless output files "
        "are identical before any change to their contents",
        "All failed evidence, diagnostics, deferred clearance findings "
        "and non-production limitations stay",
        "The product has no production clearance",
        "The Exit 3 limitations and Exit 4 limitations stay in full",
        "D-P6-008 stays Deferred — unmet and mandatory before Phase 10 "
        "beta acceptance",
        "TERM-R04 stays open",
        "Output stays private-development and project status stays unknown",
        "B14/B15 identities, the inherited B15 host and the "
        "development-only comparison oracle stay",
        "All comparison, adapter, caller, removal and legacy-retirement "
        "conditions stay",
        "This decision accepts no product change, risk closure, performance "
        "result, wider migration, phase closure, release or legacy-path removal",
        "may merge after acceptance from an independent reviewer",
        "Checks for the exact candidate must give PASS",
        "Exit 2 needs separate evidence and an owner decision",
    ):
        _require(clause in flat, "D-P8-004 bounded condition drifted: " + clause)


def _validate_dp8_002_acceptance(evidence: str) -> None:
    """Bind Exit 3 admission to its exact source, instruction and limits."""
    panel = _section(evidence, "Phase 8 Exit 3 admission panel — 2026-09-30")
    decision = _load_json(PHASE8_DECISIONS_PATH)["decisions"][5]
    quotes = _blockquote_paragraphs(panel)
    criterion = (
        "Straight- and curved-host representative workflows pass "
        "deterministic comparison."
    )
    _require(
        '<a id="phase-8-exit-3-admission-panel"></a>' in evidence
        and quotes[:1] == [criterion],
        "D-P8-002 unchanged criterion or panel anchor drifted",
    )
    _require(
        " ".join(quotes[1:]) == _semantic_text(str(decision["authority"])),
        "D-P8-002 exact owner instruction drifted or was relocated",
    )
    flat = _semantic_text(panel)
    for clause in (
        "D-P8-002 accepts Exit 3 only at protected main "
        "f1926b6e9e123920076ed988f8baa3e8b8ce7b63",
        "Phase 8 is Open at 1/4",
        "Exits 1, 2 and 4 stay Pending",
        "The fixtures are representative. They give no evidence for every "
        "host or workflow",
        "The straight TO-001 comparison does not show equal Edit results "
        "across versions",
        "The earlier GUI receipts supply evidence for their recorded source "
        "states",
        "There is no complete GUI evidence for both curved workflows at the "
        "current source state",
        "The evidence does not show wider persistence or runtime-profile "
        "coverage",
        "Stable save/reopen data does not show raw shape-byte identity",
        "The causes of the older curved B4 digest differences are unknown",
        "comparison uses all data except performance_timings_ms. It does "
        "not identify the causes of those older differences",
        "The evidence does not show raw GUI/headless output identity",
        "Compared geometry does not show byte or style identity",
        "All recorded failures, diagnostics, deferred clearance findings "
        "and non-production limits stay",
        "D-P6-008 stays Deferred — unmet and mandatory before Phase 10 "
        "beta acceptance",
        "TERM-R04 stays open",
        "Output stays private-development and project status stays unknown",
        "Frozen B14/B15 identities, the inherited B15 host and the "
        "development-only comparison oracle stay",
        "Every comparison, adapter, caller, removal and legacy-retirement "
        "condition stays",
        "This decision accepts no performance result, wider migration, "
        "production clearance, phase closure or release",
        "All risk owners, deadlines, dispositions and control effectiveness "
        "stay unchanged",
        "Another exit must have its own bounded owner decision",
    ):
        _require(clause in flat, "D-P8-002 bounded condition drifted: " + clause)


def _validate_dp8_003_acceptance(evidence: str) -> None:
    """Bind Exit 4 admission to its exact source, instruction and limits."""
    panel = _section(evidence, "Phase 8 Exit 4 admission panel — 2026-09-30")
    decision = _load_json(PHASE8_DECISIONS_PATH)["decisions"][6]
    quotes = _blockquote_paragraphs(panel)
    criterion = (
        "No special-trackwork rule has leaked into the renderer or FreeCAD "
        "persistence adapter."
    )
    _require(
        '<a id="phase-8-exit-4-admission-panel"></a>' in evidence
        and quotes[:1] == [criterion],
        "D-P8-003 unchanged criterion or panel anchor drifted",
    )
    _require(
        " ".join(quotes[1:]) == _semantic_text(str(decision["authority"])),
        "D-P8-003 exact owner instruction drifted or was relocated",
    )
    flat = _semantic_text(panel)
    for clause in (
        "D-P8-003 accepts Exit 4 at protected main "
        "72649c58ba3774224a80fb2a8bf07bbc2ed9131c",
        "Phase 8 is Open at 2/4",
        "Exits 1 and 2 stay Pending",
        "Exit 3 keeps its accepted status",
        "The Git comparison between these commits shows no changes to "
        "TrackTemplate.FCMacro",
        "The Phase 8 package changes are in the domain, application and "
        "compatibility layers",
        "contain no turnout, crossover, timber or B4 terms",
        "41 modules and 61 import edges",
        "no cycles, no prohibited layer edges and no forbidden domain imports",
        "independent QA/risk review by /root/exit4_audit",
        "all 24 live risks",
        "recommendation is Proceed with bounded conditions for Exit 4 only",
        "The risk owners, deadlines, treatments and control effectiveness "
        "stay the same",
        "This decision closes no risk",
        "The risk register gives the owners and deadlines",
        "Comparison, dependency and recovery checks are mandatory for each "
        "new source change",
        "The project must have applicable separation evidence before it "
        "merges a source change or makes an exit decision",
        "These checks do not replace Exit 1 or Exit 2 evidence",
        "source and structure checks apply to the exact 72649c5 state",
        "Phase 8 compatibility modules still handle inherited turnout and "
        "crossover operations and FreeCAD document recovery",
        "The duplication and removal gates in PR-10 and PR-18 stay",
        "These checks do not prove complete runtime separation for inherited B15 "
        "presentation or persistence paths",
        "For each new source change, the implementing agent must do the "
        "applicable checks before acceptance",
        "All recorded comparison and GUI limits for Exit 3 stay",
        "D-P6-008 stays Deferred — unmet and mandatory before Phase 10 "
        "beta acceptance",
        "TERM-R04 stays open",
        "Output stays private-development and project status stays unknown",
        "Frozen B14/B15 identities, the inherited B15 host and the "
        "development-only comparison oracle stay",
        "All comparison, adapter, caller, removal and legacy-retirement "
        "conditions stay",
        "This decision accepts no performance result, wider migration, "
        "production clearance, phase closure, release or legacy-path removal",
        "Stop after this alignment",
    ):
        _require(clause in flat, "D-P8-003 bounded condition drifted: " + clause)


def _validate_phase7_closeout(evidence: str) -> None:
    """Bind the closeout to the exact owner instruction and bounded proof."""
    panel = _section(
        evidence, "Phase 7 closeout panel and owner decision — 2026-09-27"
    )
    decision = _load_json(PHASE7_DECISIONS_PATH)["decisions"][7]
    _require(
        '<a id="phase-7-closeout-panel"></a>' in evidence
        and _blockquote_paragraphs(panel)
        == [_semantic_text(str(decision["authority"]))],
        "D-P7-006 exact owner instruction drifted or was relocated",
    )
    flat = _semantic_text(panel)
    for clause in (
        "all four original exits Evidenced and owner-accepted",
        "Phase 8 stays Not started at 0/4",
        "37 registered worktrees",
        "exact source-to-snapshot comparison",
        "2026-09-05 disposable restore drill remains within the monthly interval",
        "No new drill was required, and no 37-worktree restore is claimed",
        "Physical storage of the USB away from the computer remains operator-controlled and unverified",
        "all 24 live risks without changing a disposition",
        "D-P6-008 keep the deferred, unmet performance obligation",
        "mandatory before Phase 10 beta acceptance",
        "Both frozen B14/B15 identities",
        "development-only comparison oracle remain",
        "Every per-slice comparison, adapter, caller, removal, and legacy-retirement condition remains",
        "No legacy path is removed",
        "Project status stays unknown and output stays private-development",
        "does not open Phase 8 or authorise product work",
        "accepts no performance result, wider migration-family completion, production output, release state, or legacy-path removal",
    ):
        _require(clause in flat, "D-P7-006 bounded condition drifted: " + clause)


def _validate_phase8_opening(evidence: str, plan: str) -> None:
    """Keep the four original criteria and historical opening proof."""
    preamble = _semantic_text(direct_section_content(
        evidence,
        "Phase 8 Turnout, Crossover and Timbering Migration Closeout",
        level=1,
    ))
    for clause in (
        "Closed — 4/4 evidenced and owner-accepted exits under D-P8-006",
        "Phase 9 is Not started at 0/9",
        "D-P7-006",
        "all four original exits Evidenced and owner-accepted",
    ):
        _require(clause in preamble, "Phase 8 opening status drifted: " + clause)
    criteria = (
        "Turnouts and crossovers retain accepted geometry, topology, timber decisions, identities, findings, and production records.",
        "Creation, parameter editing, selection, undo/redo, save/reopen, validation, and export pass in the real GUI.",
        "Straight- and curved-host representative workflows pass deterministic comparison.",
        "No special-trackwork rule has leaked into the renderer or FreeCAD persistence adapter.",
    )
    plan_exits = _section(plan, "Phase 8 exit conditions")
    evidence_exits = _section(evidence, "Phase 8 exit conditions")
    _require(
        [line[2:] for line in plan_exits.splitlines() if line.startswith("- ")]
        == list(criteria),
        "Phase 8 plan criteria differ from the four accepted sentences",
    )
    rows = [
        _cells(line)
        for line in evidence_exits.splitlines()
        if line.startswith("| ")
    ]
    expected_rows = [
        ["Exit condition", "Status", "Evidence"], ["---"] * 3,
    ]
    admitted = {
        1: ("D-P8-004", "2026-09-30", "acceptance"),
        2: ("D-P8-005", "2026-10-01", "acceptance"),
        3: ("D-P8-002", "2026-09-30", "admission"),
        4: ("D-P8-003", "2026-09-30", "admission"),
    }
    for number, criterion in enumerate(criteria, start=1):
        decision_id, date, panel_kind = admitted[number]
        expected_rows.append([
            criterion,
            "Evidenced — owner-accepted " + date,
            f"[{decision_id} panel and decision]"
            f"(#phase-8-exit-{number}-{panel_kind}-panel)",
        ])
    _require(
        rows == expected_rows,
        "Phase 8 evidence criteria or four-exit acceptance status drifted",
    )
    flat = _semantic_text(evidence)
    for clause in (
        "D-P8-001 opens Phase 8 at 0/4",
        "TERM-R04 remains open",
        "The product draft requires a separate integration decision",
        "D-P6-008 stays in full",
        "The 24 live risks retain their owners, deadlines, treatment and control effectiveness",
        "No risk disposition changes",
        "No wider migration-family completion, untested platform arrangement, performance result, production output, release or legacy-path removal is accepted",
        "Project status remains unknown",
    ):
        _require(clause in flat, "Phase 8 opening boundary drifted: " + clause)
    duties = _semantic_text(_section(evidence, "Continuing duties and risks"))
    for clause in (
        "mandatory before Phase 10 beta acceptance",
        "If it remains unmet, beta acceptance is blocked",
    ):
        _require(clause in duties, "Phase 8 opening boundary drifted: " + clause)
    panel = _section(evidence, "Phase 8 opening panel — 2026-09-27")
    opening = _load_json(PHASE8_DECISIONS_PATH)["decisions"][1]
    _require(
        '<a id="phase-8-opening-panel"></a>' in evidence
        and _blockquote_paragraphs(panel)
        == [_semantic_text(str(opening["authority"]))],
        "D-P8-001 exact owner instruction drifted or was relocated",
    )
    panel_flat = _semantic_text(panel)
    for clause in (
        "3fed822b25b2288370e586f14334d5a16e6065d2",
        "all 24 live risks",
        "first slice internal and development-only",
        "five inherited B15 callers",
        "A new snapshot must preserve earlier snapshots and meet the recovery policy",
        "does not claim that the snapshot or removal is complete",
        "TERM-R04 remains open",
        "must not add a public turnout API, schema or UI term",
        "product draft requires a separate integration decision",
    ):
        _require(
            clause in panel_flat,
            "D-P8-001 bounded condition drifted: " + clause,
        )
    control_panel = _section(
        evidence, "D-GOV-020 worktree-retirement control panel — 2026-09-27"
    )
    control = _load_json(PHASE8_DECISIONS_PATH)["decisions"][2]
    _require(
        '<a id="worktree-retirement-control-panel"></a>' in evidence
        and " ".join(_blockquote_paragraphs(control_panel))
        == _semantic_text(str(control["authority"])),
        "D-GOV-020 exact owner instruction drifted or was relocated",
    )
    control_flat = _semantic_text(control_panel)
    for clause in (
        "18dee347f4e1284bbd1a6e2b6f1658870064576e",
        "39 registered worktrees",
        "2026-09-27-pre-phase8-turnout-migration-01",
        "tmp/phase8-pre-migration-recovery/terminal-backup-receipt.json",
        "1d68bd0c9bfd2006c078cfb9964a6db579ff0a2a63782b2a5fd8739147eb1c8f",
        "independent recovery review",
        "does not prove coverage of later worktrees",
        "Physical removal and separate storage remain unverified",
        "/root/retirement_governance_audit",
        "Proceed with bounded conditions",
        "PR-13 remains Critical and PR-22 remains High",
        "risk disposition",
        "only as retained evidence or authoritative local source",
        "exact HEAD is contained in the accepted commit",
        "separate passing plan and audit",
        "Preserve the five branches with unmerged commits",
        "Do not start the authorised product slice",
        "seven contained worktrees with ignored .devtools/freecad-cli/",
        "does not authorise another control change or their retirement",
    ):
        _require(
            clause in control_flat,
            "D-GOV-020 bounded condition drifted: " + clause,
        )
    nested_panel = _section(
        evidence, "D-GOV-021 nested FreeCAD retirement-control panel — 2026-09-27"
    )
    nested = _load_json(PHASE8_DECISIONS_PATH)["decisions"][3]
    _require(
        '<a id="nested-freecad-retirement-control-panel"></a>' in evidence
        and " ".join(_blockquote_paragraphs(nested_panel))
        == _semantic_text(str(nested["authority"])),
        "D-GOV-021 exact owner instruction drifted or was relocated",
    )
    nested_flat = _semantic_text(nested_panel)
    for clause in (
        "e74e70c2a736de07b50b847f141794efe68234f7",
        "seven contained parent worktrees",
        "660ed03f5dc6aeb2dd0e623cc4ed5880b4c90cb7",
        "six modified files",
        "empty __pycache__ directory",
        "no unique nested commit, stash, or unreachable object",
        "2026-09-27-pre-phase8-turnout-migration-01",
        "does not cover the later full registered-worktree estate",
        "new non-overwriting independent snapshot",
        "complete nested trees",
        "Physical removal or separate storage has not been confirmed",
        "/root/nested_governance_panel",
        "Proceed with bounded conditions",
        "PR-13 remains Critical/Open/Mitigate/Effective for current scope",
        "PR-22 remains High/Open/Remove/Effective for current scope",
        "five branches with unmerged commits stay",
        "plain git worktree remove refuses it as modified or untracked",
        "The non-force mechanical route needs a separate owner decision",
        "No Phase 8 product work starts before the complete retirement prerequisite passes",
        "Phase 8 stays Open at 0/4",
        "D-P6-008 and all recorded limitations remain",
    ):
        _require(clause in nested_flat, "D-GOV-021 bounded condition drifted: " + clause)
    exception_panel = _section(
        evidence, "D-GOV-022 nested FreeCAD mechanical exception panel — 2026-09-27"
    )
    exception = _load_json(PHASE8_DECISIONS_PATH)["decisions"][4]
    _require(
        '<a id="nested-freecad-mechanical-exception-panel"></a>' in evidence
        and " ".join(_blockquote_paragraphs(exception_panel))
        == _semantic_text(str(exception["authority"])),
        "D-GOV-022 exact owner instruction drifted or was relocated",
    )
    exception_flat = _semantic_text(exception_panel)
    for clause in (
        "exactly one git worktree remove --force",
        "usual removal procedure does not use --force",
        "git worktree remove operation without --force refuses only because",
        "test in a temporary repository gives PASS for the exact proposed git worktree remove --force operation",
        "No --force operation occurred",
        "37 worktrees",
        "36 branches",
        "five branches with unmerged commits",
        "Physical removal and separate storage remain unconfirmed",
        "At that checkpoint, the product prerequisite stayed open",
    ):
        _require(clause in exception_flat, "D-GOV-022 boundary drifted: " + clause)
    retirement_result = _section(
        evidence, "Phase 8 worktree-retirement result — 2026-09-28"
    )
    for clause in (
        "1a8861b342727c54af7ecc95aa42adf4b66082c4",
        "245b4d56c1cd1d827db6f0af787bdda6e4d131b3",
        "2026-09-27-pre-dgov022-worktree-retirement-01",
        "Both D-GOV-022 worktrees had a separate passing retirement plan and current audit",
        "Git removed each with ordinary `git worktree remove`",
        "Six worktrees were registered: protected `main`, three worktrees with unmerged branches, and the two D-GOV-022 worktrees",
        "Four worktrees remained: protected `main` and the same three worktrees with unmerged branches",
        "The same eight local branches have the same tips. Git removed no branch",
        "No stash exists. `main` is unchanged and clean",
        "589 exact entries from the terminal worktree",
        "776 exact entries from the replacement worktree",
        "deb71c8ca87cb947ff3de7abbfd635103133ade8",
        "e8e373f8cd1f52d32a5094364e7228f19ea5cd4a5b9f938c9c908ab48d534e19",
        "The project completed the Phase 8 worktree retirement and recovery checks",
        "The recorded snapshot, restore, audit, preservation and clean protected-`main` evidence supports that result",
        "Physical removal and separate storage remain unverified",
        "The approved USB can stay connected to the computer and available to software during development",
        "This state alone does not block the authorised product slice",
        "clean, synchronised protected `main` must be verified again before product work",
    ):
        _require(clause in retirement_result, "Phase 8 retirement evidence drifted: " + clause)
    _require(
        "The product-start recovery gate stays open" not in retirement_result,
        "Phase 8 retirement result restored the unsupported USB product-start gate",
    )
    _require(
        "history/phase-closeouts/PHASE7_CLOSEOUT.md#phase-7-closeout-panel"
        in evidence
        and "PHASE8_GATE_DECISIONS.json" in evidence
        and "PHASE8_RISKS.json" in evidence,
        "Phase 8 opening lost canonical evidence routing",
    )


def _validate_phase8_historical_owner_view(evidence: str) -> None:
    """Keep the superseded owner view visible in frozen Phase 8 history."""
    section = _semantic_text(
        _section(evidence, "Pre-closeout owner view — 2026-10-03")
    )
    for clause in (
        "Phase 8 is Open at 4/4 under D-P8-005",
        "records removal of 23 worktrees after independent preservation "
        "and identity checks",
        "All 45 local branches kept the same tips",
        "independent preservation of all 41 worktrees at removal and the "
        "specified subsequent changes",
        "monthly recovery test is due by 2026-10-05",
        "evidence does not show TO-001 output after a person selects a "
        "FreeCAD object",
        "TERM-R04 stays open",
        "This record claims no separate USB location or copy on another "
        "machine",
        "D-GOV-022 authority remains unused",
        "Git removed all seven without --force",
        "five branches with unmerged commits",
        "All eight previous branch refs values stayed the same",
        "B14/B15 identities",
        "development-only comparison oracle",
        "every comparison, adapter, caller, removal and "
        "legacy-retirement condition remain",
        "D-P6-008 remains mandatory before Phase 10 beta acceptance",
        "separate owner decision is necessary to close Phase 8",
        "Do not close Phase 8 or open Phase 9 through this record",
    ):
        _require(
            clause in section,
            "Phase 8 historical owner view drifted: " + clause,
        )


def _validate_phase8_closeout(evidence: str) -> None:
    """Bind the exact closeout decision and preserved proof limits."""
    panel = _section(
        evidence, "Phase 8 closeout panel and owner decision — 2026-10-03"
    )
    decision = _load_json(PHASE8_DECISIONS_PATH)["decisions"][9]
    _require(
        '<a id="phase-8-closeout-panel"></a>' in evidence
        and _blockquote_paragraphs(panel)
        == [_semantic_text(str(decision["authority"]))],
        "D-P8-006 exact owner instruction drifted or was relocated",
    )
    flat = _semantic_text(panel)
    for clause in (
        "D-P8-006 closes Phase 8 at 4/4",
        "All four original criteria and the accepted limits",
        "Phase 9 stays Not started at 0/9",
        "cfd4387b9f61f425266448c1ace7d7fea3a889cf",
        "39 exact inputs and a final 113-entry assessment packet",
        "monthly proof. The next full test is due by 2026-10-05",
        "remains physically attached",
        "two intermediate Ruff-cache states",
        "all 24 live risks without changing any severity",
        "TO preselected-object output remain unproved",
        "Previous digest differences have unknown causes",
        "Raw GUI and headless output-file identity remains unproved",
        "Both frozen B14/B15 identities",
        "development-only comparison oracle",
        "TERM-R04 stays open",
        "No legacy path is removed",
        "D-P6-008 stays Deferred — unmet and mandatory before Phase 10 beta acceptance",
        "all per-slice comparison, adapter, caller, removal and legacy-retirement conditions remain",
        "does not open Phase 9 or authorise product work",
        "no performance result, wider migration, production-output clearance, release, risk closure or legacy-path removal",
    ):
        _require(clause in flat, "D-P8-006 bounded condition drifted: " + clause)


def _validate_dp9_010_decision(
    record: dict[str, object], fields: set[str],
) -> None:
    """Bind D-P9-010 to exact owner authority and bounded publication."""
    panel = (
        "reference/history/phase-closeouts/PHASE9A_CLOSEOUT.md"
        "#phase-9a-closeout-panel"
    )
    _require(
        isinstance(record, dict)
        and set(record) == fields
        and record["id"] == "D-P9-010"
        and record["decided_on"] == "2026-10-09"
        and record["status"] == "Accepted"
        and record["evidence"] == panel
        and record["panel_record"] == panel
        and record["panel_required_under_current_policy"] is True,
        "D-P9-010 identity, status or panel routing drifted",
    )
    _require(
        record["authority"] == EXPECTED_DP9_010_AUTHORITY,
        "D-P9-010 exact owner authority drifted",
    )
    for field, digest in (
        ("decision", (
            "f2a0b8dd1954175972e499d6a71de60f5875d5436508d2160cd1e3a569687674"
        )),
        ("exclusions", (
            "90232244cfbef470164efb8f09e50e0d559dab17741a90cc08da1a2d8266543d"
        )),
    ):
        value = record[field]
        _require(
            isinstance(value, str)
            and hashlib.sha256(value.encode("utf-8")).hexdigest() == digest,
            "D-P9-010 " + field + " boundary drifted",
        )


def _validate_dp9_011_decision(
    record: dict[str, object], fields: set[str],
) -> None:
    """Bind D-P9-011 to exact owner authority and bounded publication."""
    panel = (
        "reference/current/PHASE_EVIDENCE.md"
        "#phase-9b-opening-panel"
    )
    _require(
        isinstance(record, dict)
        and set(record) == fields
        and record["id"] == "D-P9-011"
        and record["decided_on"] == "2026-10-09"
        and record["status"] == "Accepted"
        and record["evidence"] == panel
        and record["panel_record"] == panel
        and record["panel_required_under_current_policy"] is True,
        "D-P9-011 identity, status or panel routing drifted",
    )
    _require(
        record["authority"] == EXPECTED_DP9_011_AUTHORITY,
        "D-P9-011 exact owner authority drifted",
    )
    for field, digest in (
        ("decision", (
            "2ed858632dbed3cdfec88c917143d030711924ccb398223af1199c39d49d0644"
        )),
        ("exclusions", (
            "bcc391db31fc5ed01372b309cf081cb9ff4d2162f8a48a131ff18a9eef8962aa"
        )),
    ):
        value = record[field]
        _require(
            isinstance(value, str)
            and hashlib.sha256(value.encode("utf-8")).hexdigest() == digest,
            "D-P9-011 " + field + " boundary drifted",
        )


def _validate_dp9_012_decision(
    record: dict[str, object], fields: set[str],
) -> None:
    """Bind Exit 9B-2 alone to explicit owner and draft-only authority."""
    _require(
        isinstance(record, dict)
        and set(record) == fields
        and record["id"] == "D-P9-012"
        and record["decided_on"] == "2026-10-11"
        and record["status"] == "Accepted"
        and record["evidence"] == DP9_012_PANEL
        and record["panel_record"] == DP9_012_PANEL
        and record["panel_required_under_current_policy"] is True,
        "D-P9-012 identity, status or panel routing drifted",
    )
    _require(
        record["authority"] == EXPECTED_DP9_012_AUTHORITY,
        "D-P9-012 exact owner authority drifted",
    )
    for field, digest in (
        ("decision", (
            "660e2db8dc2c6683e66e80015bafc6f964610790c08ebf292439dcf38cb939f0"
        )),
        ("exclusions", (
            "2c83ec4c72b6ad1b32712a41954dd50e46b0b7442a595e4c20e5cfb131ff477a"
        )),
    ):
        value = record[field]
        _require(
            isinstance(value, str)
            and hashlib.sha256(value.encode("utf-8")).hexdigest() == digest,
            "D-P9-012 " + field + " boundary drifted",
        )


def _validate_dp9_013_decision(
    record: dict[str, object], fields: set[str],
) -> None:
    """Keep the approved export policy distinct from exit acceptance."""
    _require(
        isinstance(record, dict)
        and set(record) == fields
        and record["id"] == "D-P9-013"
        and record["decided_on"] == "2026-10-11"
        and record["status"] == "Accepted"
        and record["evidence"] == DP9_013_PANEL
        and record["panel_record"] == DP9_013_PANEL
        and record["panel_required_under_current_policy"] is True,
        "D-P9-013 identity, status or panel routing drifted",
    )
    _require(
        record["authority"] == EXPECTED_DP9_013_AUTHORITY,
        "D-P9-013 exact owner authority drifted",
    )
    for field, digest in (
        ("decision", (
            "680fb50a290cd74886a7fecb59a4f8fb452fd205c14c2ecff6a64289075204a8"
        )),
        ("exclusions", (
            "d0a01cd7d63bd3a3387504dd62dea8cc97ae7e308fa61588f7bae1805501ff1c"
        )),
    ):
        value = record[field]
        _require(
            isinstance(value, str)
            and hashlib.sha256(value.encode("utf-8")).hexdigest() == digest,
            "D-P9-013 " + field + " boundary drifted",
        )


def _validate_dgov024_decision(
    record: dict[str, object],
    fields: set[str],
) -> None:
    """Bind only the integrated local-retirement exception to its owner."""
    panel = (
        "reference/current/PHASE_EVIDENCE.md#delegated-local-retirement-panel"
    )
    _require(
        isinstance(record, dict)
        and set(record) == fields
        and record["id"] == "D-GOV-024"
        and record["decided_on"] == "2026-10-13"
        and record["status"] == "Accepted"
        and record["evidence"] == panel
        and record["panel_record"] == panel
        and record["panel_required_under_current_policy"] is True,
        "D-GOV-024 identity, status or panel routing drifted",
    )
    authority = record["authority"]
    _require(
        isinstance(authority, str)
        and hashlib.sha256(authority.encode("utf-8")).hexdigest()
        == "47bf598fcf46073b1635c7d6f36e2ba4d6a1d9dca3b4941d35c07b0823206b24",
        "D-GOV-024 exact owner authority drifted",
    )
    for field, clauses in (
        (
            "decision",
            (
                "Authorise Codex to make Level 2 decisions for permanent "
                "removal of completed local worktrees under the conditions "
                "that Recovery owns",
                "Codex can then remove the specified worktree and its "
                "specified local branch that is no longer necessary",
                "only after protected main contains the accepted change",
                "A new authority or an increase to this authority stays Level 3",
            ),
        ),
        (
            "exclusions",
            (
                "Preserve exact identity, accepted-history containment, the "
                "complete local-state inventory, independent preservation, "
                "snapshot and restore evidence, retirement audit, independent "
                "review and checks after removal",
                "Make sure that no person or process uses the worktree",
                "If necessary evidence is missing or has a FAIL result, keep "
                "the worktree and branch",
                "Keep primary main, active state, unique content, ambiguous "
                "or uniquely owned state, and state without sufficient "
                "evidence of planned preservation",
                "only the previous PR's recorded local worktree and branch "
                "after clean main synchronisation and repeated IDE workspace alignment",
                "Examine their identities again directly before removal",
                "Record retired, retained with reason, absent/already retired or assessment unavailable",
                "Do not examine other worktrees or branches for removal",
                "only git worktree remove and the specified contained git "
                "branch -d after worktree removal",
                "If a usual Git removal command gives a Git error, keep the "
                "worktree or branch that Git did not remove",
                "Do not delete branches in another repository",
                "Do not use force removal",
                "Do not delete tags",
                "Do not change the sequence of existing commits",
                "Do not use git worktree prune, git stash or manual deletion "
                "of a directory and its contents",
                "D-GOV-022 is not available through this authority",
                "Preserve all frozen decisions and their limits",
                "Do not merge the new draft",
                "Do not use the new removal authority during this task",
                "Phase 9A stays closed at 4/4 for its frozen reference-only scope",
                "Phase 9B stays Open at 1/6, with five exits Pending",
                "Preserve the 113-entry register, geometry and all 24 risk duties",
                "D-P6-008 stays Deferred — unmet",
                "TERM-R04 stays open",
                "Output stays private-development",
                "Project status stays unknown",
                "Accept no production, rights, performance, release or phase result",
            ),
        ),
    ):
        _require(
            isinstance(record[field], str), "D-GOV-024 " + field + " missing"
        )
        flat = _semantic_text(record[field])
        for clause in clauses:
            _require(
                clause in flat,
                "D-GOV-024 " + field + " boundary drifted: " + clause,
            )


def _validate_dgov024_panel(evidence: str) -> None:
    """Keep the amendment separate from live removal or exit acceptance."""
    panel = direct_section_content(
        evidence,
        "D-GOV-024 local retirement authority panel — 2026-10-13",
    )
    record = _load_json(CURRENT_DECISIONS_PATH)["decisions"][5]
    authority = record["authority"].replace("Adopted owner addendum:\n\n", "")
    _require(
        evidence.count('<a id="delegated-local-retirement-panel"></a>') == 1
        and "\n\n".join(_blockquote_paragraphs(panel)) == authority,
        "D-GOV-024 exact panel authority drifted or was relocated",
    )
    flat = _semantic_text(panel)
    for clause in (
        "After protected main contains the accepted change, Codex can make "
        "Level 2 decisions for permanent local worktree retirement",
        "The change accepts no retirement target",
        "57bbacbcb19b79f3521ecea333e7c8fbe9f2e199",
        "9526611884e368c3fe8c3b7299e4d48becea45c5",
        "All 60 existing worktrees and 67 branches stay",
        "52 known dirty-file identities and six IDE reference identities stay the same",
        "They give no evidence that a retirement target is ready",
        "retirement_authority_audit",
        "Proceed with bounded conditions",
        "The independent review is within one agent team. It is not a "
        "review by a different organisation",
        "Critical/Open/Mitigate and all backup duties stay",
        "High/Open/Remove and its existing duties stay",
        "Medium/Open/Mitigate and its existing duties stay",
        "D-GOV-022 is not available through this authority",
        "Current evidence does not show that no person or process uses each worktree",
        "It does not prove the snapshot coverage or planned preservation for "
        "each worktree",
        "These unknown conditions prevent removal of the applicable "
        "worktree or branch",
        "after main synchronisation and repeated IDE workspace alignment",
        "The safety audit stays read-only and unchanged",
        "This task must not merge the new draft or remove a worktree or branch",
        "It supplies no Phase 9B exit evidence",
        "Phase 9B stays Open at 1/6, with five exits Pending",
    ):
        _require(clause in flat, "D-GOV-024 panel boundary drifted: " + clause)
    _require_links(
        panel,
        (
            (
                "Recovery owner",
                "../RECOVERY_AND_BACKUP.md#delegated-local-retirement",
            ),
            ("decision register", "gate-decisions.json"),
        ),
        "D-GOV-024 panel owner route drifted",
    )


def _validate_dp9_014_decision(
    record: dict[str, object], fields: set[str],
) -> None:
    """Bind only the approved selected-output policy and its limits."""
    panel = (
        "reference/current/PHASE_EVIDENCE.md#phase-9b-selected-export-policy-panel"
    )
    _require(
        isinstance(record, dict)
        and set(record) == fields
        and record["id"] == "D-P9-014"
        and record["decided_on"] == "2026-10-13"
        and record["status"] == "Accepted"
        and record["evidence"] == panel
        and record["panel_record"] == panel
        and record["panel_required_under_current_policy"] is True,
        "D-P9-014 identity, status or panel routing drifted",
    )
    authority = record["authority"]
    _require(
        isinstance(authority, str)
        and hashlib.sha256(authority.encode("utf-8")).hexdigest()
        == "c6680a48f125ad6d01aa574c7e7dd8e4144b6843baf4b9b8e5e06bb589a8f949",
        "D-P9-014 exact owner authority drifted",
    )
    for field, clauses in (
        ("decision", (
            "usual B16 Export selected production items route",
            "different new directory inside the directory that the operator selects",
            (
                "One directory operation makes the full selected output set available"
                " without replacement of an existing path"
            ),
            (
                "CSV stays optional and is part of the same set when the operator "
                "selects it"
            ),
            "Preserve previous output",
            "Remove replacement of existing output from this usual route",
            (
                "necessary Level 3 alignment and one bounded product change towards "
                "Exit 9B-5"
            ),
            (
                "keep the data and output paths that the operator accepted through "
                "the file operations"
            ),
        )),
        ("exclusions", (
            "only the existing Linux ext4 host with an operator-controlled output directory",
            "Claim no assurance that files stay available after a system interruption",
            "Claim no recovery after FreeCAD stops and starts again",
            "Claim no assurance for every filesystem or for changes that "
            "another process makes to the directory during the operation",
            (
                "Preserve filenames, content requirements, selected production data, "
                "their identities and the isolated FreeCAD operation"
            ),
            (
                "Preserve the frozen B14/B15 paths, previous selected command and "
                "file adapter, and APIs used to compare results. Preserve the Core "
                "Generate policy and D-P6-003/D-P6-004 Entry/Exit authority"
            ),
            "Change no geometry, package bytes, numerical limits, persistent "
            "schema or runtime dependency",
            "Accept no phase exit or closeout",
            "Phase 9A stays closed at 4/4 for its frozen reference-only scope",
            "Phase 9B stays Open at 1/6 under D-P9-012",
            "Only Exit 9B-2 is Evidenced and owner-accepted",
            "The other five exits stay Pending",
            "Preserve all six exact criteria, the 113-entry register, all 24 "
            "risk duties and legacy-retirement conditions",
            "D-P6-008 stays Deferred — unmet",
            "TERM-R04 stays open",
            "Output stays private-development",
            "Project status stays unknown",
            "Accept no production output, physical fit, manufacturing "
            "capability, rights, performance or release result",
            "necessary validation, independent review and finite documentation lifecycle",
            "Publish one exact-green draft PR, then stop",
            "Do not merge or start another outcome",
        )),
    ):
        _require(isinstance(record[field], str), "D-P9-014 " + field + " missing")
        flat = _semantic_text(record[field])
        for clause in clauses:
            _require(
                clause in flat,
                "D-P9-014 " + field + " boundary drifted: " + clause,
            )


def _validate_dp9_014_policy(evidence: str, architecture: str) -> None:
    """Keep selected publication, confirmation and evidence limits bounded."""
    panel = direct_section_content(
        evidence, "D-P9-014 selected export policy panel — 2026-10-13",
    )
    record = _load_json(CURRENT_DECISIONS_PATH)["decisions"][6]
    _require(
        evidence.count('<a id="phase-9b-selected-export-policy-panel"></a>') == 1
        and _blockquote_paragraphs(panel) == [
            _semantic_text(paragraph)
            for paragraph in record["authority"].split("\n\n")
        ],
        "D-P9-014 exact panel authority drifted or was relocated",
    )
    flat = _semantic_text(panel)
    for clause in (
        "This Level 3 decision changes output paths and replacement behaviour",
        "It accepts no phase exit",
        "98f637723154b1038c161bda7456650e37edf28f",
        "D-P9-013 continues to own Core Generate",
        "D-P6-003/D-P6-004 keep their Entry/Exit authority",
        "The previous results and their limits stay",
        "selected_set_architecture_risk",
        "examined all 24 risk records",
        "Proceed with bounded conditions",
        "a0bdb8dd9459133c9864d858fd1662296119c8bee0e655a29cb62fa3510051ec",
        "No risk closes",
        "Phase 9A stays closed at 4/4 for its frozen reference-only scope",
        "Phase 9B stays Open at 1/6 under D-P9-012",
        "Only Exit 9B-2 is Evidenced and owner-accepted",
        "The other five exits stay Pending",
        "113-entry register and legacy-retirement conditions stay the same",
        "D-P6-008 stays Deferred — unmet",
        "TERM-R04 stays open",
        "Output stays private-development",
        "Project status stays unknown",
        "qualified Linux ext4 host and an operator-controlled output directory",
        "It gives no assurance that files stay available after a system interruption",
        "It adds no recovery after FreeCAD stops and starts again",
        "Do not merge or start another outcome",
        "This panel supplies no phase-exit acceptance",
    ):
        _require(clause in flat, "D-P9-014 panel boundary drifted: " + clause)
    _require_links(
        panel,
        (("architecture", "../ARCHITECTURE.md"
          "#d-p9-014-selected-complete-output-set"),
         ("selected API requirements", "../contracts/selected-export-set.md"),
         ("current register", "risks.json"),
         ("standalone selected-set test", "../../tests/validate_selected_export_set.py"),
         ("real-GUI test", "../../tools/freecad_bridge/run_selected_export_set_gui.py"),
         ("chair continuity test", "../../tests/freecad_validate_chair_export_continuity.py"),
         ("selected-set FreeCAD test", "../../tests/freecad_validate_selected_export_set.py")),
        "D-P9-014 panel owner route drifted",
    )
    section = direct_section_content(
        architecture, "D-P9-014 selected full output set", level=4,
    )
    flat = _semantic_text(section)
    for clause in (
        "usual B16 Export selected production items route",
        "different new directory for each operation",
        "inside the directory that the operator selects",
        (
            "All selected files must pass their existing checks before one "
            "directory operation makes the full set available at its final path"
        ),
        "That operation must not replace an existing path",
        (
            "If the host cannot supply that operation, the selected operation "
            "must stop with a diagnostic"
        ),
        "It must not write final files one at a time as a different route",
        (
            "CSV stays optional. If the operator selects CSV, it is part of the "
            "same set"
        ),
        "Previous output files and directories stay the same",
        "usual selected route prevents replacement of existing output",
        (
            "Filenames, content requirements, selected production data and their "
            "identities stay the same"
        ),
        (
            "preview, operator decision, checks before file creation and final "
            "operation must use the same output paths and selected production "
            "data"
        ),
        (
            "After the operator accepts those data, the operation must not "
            "silently prepare a different set"
        ),
        "saved preference keeps the directory that the operator selects",
        "result and Open Folder control identify the completed output directory",
        "only to the qualified Linux ext4 host and an operator-controlled output directory",
        (
            "They give no assurance that files stay available after a system "
            "interruption"
        ),
        "They add no recovery after FreeCAD stops and starts again",
        (
            "They give no assurance for every filesystem or for changes that "
            "another process makes to the directory during the operation"
        ),
        "An error after that operation must preserve completed files, counts and paths",
        "Cleanup must preserve completed output and data whose ownership is unknown",
        "isolated FreeCAD operation and editable-model preservation conditions stay",
        (
            "previous selected command and file adapter stay available to compare"
            " results"
        ),
        (
            "frozen B14/B15 paths and Core Generate policy do not change. The "
            "Phase 7 APIs used to compare results and prepare files also do not "
            "change. D-P6-003/D-P6-004 keep their Entry/Exit authority"
        ),
        (
            "This canonical policy accepts no phase exit, production output, "
            "rights, performance or release result"
        ),
    ):
        _require(clause in flat, "D-P9-014 architecture boundary drifted: " + clause)
    _require_links(
        section,
        (("D-P9-014", "current/PHASE_EVIDENCE.md"
          "#phase-9b-selected-export-policy-panel"),
         ("selected API requirements", "contracts/selected-export-set.md")),
        "D-P9-014 architecture owner route drifted",
    )


def _validate_dp9_014_contract(document: dict[str, object]) -> None:
    """Protect the declared selected API, host and confirmation contract."""
    canonical = json.dumps(document, sort_keys=True, separators=(",", ":"))
    _require(
        hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        == "5b3ba62be5b22a121431aa57aa2be064b731dca6ab64ef40ea9284e3993fade5",
        "D-P9-014 selected contract boundary drifted",
    )


def _validate_dp9_015_decision(
    record: dict[str, object], fields: set[str],
) -> None:
    """Bind only Exit 9B-5 to the owner's bounded acceptance."""
    _require(
        isinstance(record, dict)
        and set(record) == fields
        and record["id"] == "D-P9-015"
        and record["decided_on"] == "2026-10-13"
        and record["status"] == "Accepted"
        and record["evidence"] == DP9_015_PANEL
        and record["panel_record"] == DP9_015_PANEL
        and record["panel_required_under_current_policy"] is True,
        "D-P9-015 identity, status or panel routing drifted",
    )
    _require(
        record["authority"] == EXPECTED_DP9_015_AUTHORITY,
        "D-P9-015 exact owner authority drifted",
    )
    for field, digest in (
        ("decision", (
            "1fc0a78dbc03230221b8ede4ad86f4ed6b0644c1126bcb58d366d4e4f8e9d329"
        )),
        ("exclusions", (
            "4a8b2b61899dff4b743b9197155cc1575cbe0a8324d893d6839bbcc644d41406"
        )),
    ):
        value = record[field]
        _require(
            isinstance(value, str)
            and hashlib.sha256(value.encode("utf-8")).hexdigest() == digest,
            "D-P9-015 " + field + " boundary drifted",
        )


def _validate_dp9_015_admission(evidence: str) -> None:
    """Keep the accepted evidence and every recorded limitation together."""
    panel = _section(evidence, DP9_015_HEADING)
    _require(
        evidence.count('<a id="phase-9b-exit-5-acceptance-panel"></a>') == 1
        and _blockquote_paragraphs(panel) == [
            EXPECTED_DP9_015_AUTHORITY, EXPECTED_PHASE9B_EXITS[4][2],
        ],
        "D-P9-015 exact panel authority or criterion drifted or was relocated",
    )
    _require(
        hashlib.sha256(_semantic_text(panel).encode("utf-8")).hexdigest()
        == "add9bbb6aa5e335e5df58df48f92fb65bda85f2fcc65f6fc1ea9915ce880aa55",
        "D-P9-015 accepted evidence or bounded conditions drifted",
    )
    _require_links(
        panel,
        (("PR #168", "https://github.com/Richard-Gnitnub/tracktemplate/pull/168"),
         ("CI run 38409599795", "https://github.com/Richard-Gnitnub/tracktemplate"
          "/actions/runs/38409599795"),
         ("D-P9-013 panel", "#phase-9b-core-export-policy-panel"),
         ("D-P9-014 panel", "#phase-9b-selected-export-policy-panel"),
         ("current register", "risks.json")),
        "D-P9-015 accepted evidence or risk route drifted",
    )


def _validate_dp9_016_decision(record, fields):
    """Bind the new output policy to bounded authority, without exit acceptance."""
    panel = "reference/current/PHASE_EVIDENCE.md#phase-9b-core-dependency-manifest-panel"
    _require(
        isinstance(record, dict) and set(record) == fields
        and record["id"] == "D-P9-016"
        and record["decided_on"] == "2026-10-13"
        and record["status"] == "Accepted"
        and record["evidence"] == panel and record["panel_record"] == panel
        and record["panel_required_under_current_policy"] is True,
        "D-P9-016 identity, status or panel routing drifted",
    )
    for field, digest in (
        ('authority', 'a5e908a218be9ebe5737f00a7ec30b75ef8cc7d039c9c34f4ace92d60270b5f2'),
        ('decision', 'c72c304a6961cde412f2675829bfb139f8a57ccb5d81ce9bc508cb632974a494'),
        ('exclusions', '3b3d7717666cae1b6d9cf232d8b2f1434b2d70169e957df975971e6999265e25'),
    ):
        _require(
            isinstance(record[field], str)
            and hashlib.sha256(record[field].encode("utf-8")).hexdigest() == digest,
            "D-P9-016 " + field + " boundary drifted",
        )


def _validate_dp9_017_decision(
    record: dict[str, object], fields: set[str],
) -> None:
    """Bind only Exit 9B-4 to the owner's bounded acceptance."""
    _require(
        isinstance(record, dict)
        and set(record) == fields
        and record["id"] == "D-P9-017"
        and record["decided_on"] == "2026-10-13"
        and record["status"] == "Accepted"
        and record["evidence"] == DP9_017_PANEL
        and record["panel_record"] == DP9_017_PANEL
        and record["panel_required_under_current_policy"] is True,
        "D-P9-017 identity, status or panel routing drifted",
    )
    _require(
        record["authority"] == EXPECTED_DP9_017_AUTHORITY,
        "D-P9-017 exact owner authority drifted",
    )
    for field, digest in (
        ("decision", (
            "354cc6c73904450ea0d04e0fedbb27014886fa336787f58a3f440f55d417cc3b"
        )),
        ("exclusions", (
            "6fbb44f990f6e7f282261b818e49a074619fe76af8cb9a0ff4918d7e2800a234"
        )),
    ):
        value = record[field]
        _require(
            isinstance(value, str)
            and hashlib.sha256(value.encode("utf-8")).hexdigest() == digest,
            "D-P9-017 " + field + " boundary drifted",
        )


def _validate_dp9_017_admission(evidence: str) -> None:
    """Keep accepted evidence, exclusions and worktree preservation together."""
    panel = _section(evidence, DP9_017_HEADING)
    _require(
        evidence.count('<a id="phase-9b-exit-4-acceptance-panel"></a>') == 1
        and _blockquote_paragraphs(panel) == [
            *EXPECTED_DP9_017_AUTHORITY.split("\n\n"),
            EXPECTED_PHASE9B_EXITS[3][2],
        ],
        "D-P9-017 exact panel authority or criterion drifted or was relocated",
    )
    _require(
        hashlib.sha256(_semantic_text(panel).encode("utf-8")).hexdigest()
        == "457df354762b7cd57cad5a9f482687d4daa9bc88eb1d2bb52028845aa20e90bd",
        "D-P9-017 accepted evidence or bounded conditions drifted",
    )
    _require_links(
        panel,
        (("PR #171", "https://github.com/Richard-Gnitnub/tracktemplate/pull/171"),
         ("CI run 38463966509", "https://github.com/Richard-Gnitnub/tracktemplate"
          "/actions/runs/38463966509"),
         ("D-P9-016 panel", "#phase-9b-core-dependency-manifest-panel"),
         ("output contract", "../contracts/core-layout-export-set.md"
          "#dependency-manifest"),
         ("Manifest tests", "../../tests/validate_core_dependency_manifest.py"),
         ("manifest clearance gate", "../../tools/validate_dependency_manifest.py"),
         ("licensing controls", "../../tests/validate_licensing_controls.py"),
         ("package checks", "../../tests/validate_phase4_chair_definition.py"),
         ("current register", "risks.json")),
        "D-P9-017 accepted evidence or risk route drifted",
    )


def _validate_dgov026_decision(record, fields):
    """Bind the accepted policy to its exact owner decision and limits."""
    panel = (
        "reference/current/PHASE_EVIDENCE.md#hosted-validation-policy-panel"
    )
    _require(
        isinstance(record, dict) and set(record) == fields
        and record["id"] == "D-GOV-026"
        and record["decided_on"] == "2026-10-30"
        and record["status"] == "Accepted"
        and record["evidence"] == panel
        and record["panel_record"] == panel
        and record["panel_required_under_current_policy"] is True,
        "D-GOV-026 accepted identity or owner authority drifted",
    )
    for field, digest in (
        ("authority", "e5aed5f0440b1b860df253c68afc48cd3bf5c6e648ffa875e69581890bb85d90"),
        ("decision", "a4263fb9abe860b451e478e2b8b15b096e5876d09c0dcab9d7b5d48e41ddd5b7"),
        ("exclusions", "b92438847a2e735e59f5df7b9efd26e934c6be11a063967fc8d1f0de48e741cb"),
    ):
        value = record[field]
        _require(
            isinstance(value, str)
            and hashlib.sha256(value.encode("utf-8")).hexdigest() == digest,
            "D-GOV-026 " + field + " accepted boundary drifted",
        )


def _validate_dp9_019_decision(record, fields):
    """Bind B/C scope and sequence to the owner's exact bounded authority."""
    panel = "reference/current/PHASE_EVIDENCE.md#rea-bc-scope-panel"
    _require(
        isinstance(record, dict) and set(record) == fields
        and record["id"] == "D-P9-019"
        and record["decided_on"] == "2026-11-01"
        and record["status"] == "Accepted"
        and record["evidence"] == panel and record["panel_record"] == panel
        and record["panel_required_under_current_policy"] is True,
        "D-P9-019 scope identity or panel authority drifted",
    )
    for field, expected in (
        ("authority", "2466545cd97930e27291a383d68a6faad9d7138870acdd51c37f3d534fef2d82"),
        ("decision", "5c926073c6064e086b54ec797bbc311674922e4d8510268d57eef3c1f417bdd0"),
        ("exclusions", "9a5779e3e89e096916d1b013852ab4b45f8e7e03872aaa6074ea0d6a2107c51d"),
    ):
        value = record[field]
        _require(
            isinstance(value, str)
            and hashlib.sha256(value.encode("utf-8")).hexdigest() == expected,
            "D-P9-019 " + field + " authority or boundary drifted",
        )


def _validate_dp9_020_decision(record, fields):
    """Bind the exact owner-approved S1 research publication disposition."""
    panel = "reference/current/PHASE_EVIDENCE.md#to-single-research-publication-panel"
    _require(
        isinstance(record, dict) and set(record) == fields
        and record["id"] == "D-P9-020"
        and record["decided_on"] == "2026-11-02"
        and record["status"] == "Accepted"
        and record["evidence"] == panel and record["panel_record"] == panel
        and record["panel_required_under_current_policy"] is True,
        "D-P9-020 publication identity or panel authority drifted",
    )
    for field, expected in (
        ("authority", "0847addd4d978fd52e403f086fd97fad8f10dccd560263ca0f38ab1af348d1ce"),
        ("decision", "fb8688987b81fa12f5020e556e7c8570720d8b478a43320f01cd03de2d8d7978"),
        ("exclusions", "35850fc4c168aee6934de08876d6fde3bcf8a270c15a452acf292494aab359fc"),
    ):
        value = record[field]
        _require(
            isinstance(value, str)
            and hashlib.sha256(value.encode("utf-8")).hexdigest() == expected,
            "D-P9-020 " + field + " authority or boundary drifted",
        )


def _validate_dp9_020_publication(evidence: str, record: dict) -> None:
    """Preserve the approved source set, recipient rights and exclusions."""
    panel = _section(evidence, "D-P9-020 S1 publication — 2026-11-02")
    _require(
        record["id"] == "D-P9-020"
        and evidence.count('<a id="to-single-research-publication-panel"></a>') == 1
        and hashlib.sha256(_semantic_text(panel).encode("utf-8")).hexdigest()
        == "2f9583aecf3d656a3c4e71c4484b73df48d915ae1d4349ae5a3b883b530b6b43",
        "D-P9-020 publication panel or boundaries drifted",
    )


def _validate_dp9_021_decision(record, fields):
    """Bind the exact four-assembly handling approval and its limits."""
    panel = "reference/current/PHASE_EVIDENCE.md#to-crossing-qualification-panel"
    _require(
        isinstance(record, dict) and set(record) == fields
        and record["id"] == "D-P9-021"
        and record["decided_on"] == "2026-11-13"
        and record["status"] == "Accepted"
        and record["evidence"] == panel and record["panel_record"] == panel
        and record["panel_required_under_current_policy"] is True,
        "D-P9-021 handling identity or panel authority drifted",
    )
    for field, expected in (
        ("authority", "25ae2100cc9124bbf71540351e8604eae308384f2340de87b8a011e31b284cb1"),
        ("decision", "fd2d48e2be4c607a5211278dd82a781d6aea60dd4afc72e8174389b2532f33ad"),
        ("exclusions", "5d35cca284e51a8d1d0a1f4cdbcba5591714a978150beea9dadcb0bf7b8f8e74"),
    ):
        value = record[field]
        _require(
            isinstance(value, str)
            and hashlib.sha256(value.encode("utf-8")).hexdigest() == expected,
            "D-P9-021 " + field + " authority or boundary drifted",
        )


def _validate_dp9_021_qualification(evidence: str, record: dict) -> None:
    """Keep actual fixed-scope results distinct from wider acceptance."""
    heading = "D-P9-021 Four-assembly handling and test results — 2026-11-13"
    panel = _section(evidence, heading)
    _require(
        record["id"] == "D-P9-021"
        and evidence.count("## " + heading + "\n") == 1
        and evidence.count('<a id="to-crossing-qualification-panel"></a>') == 1
        and hashlib.sha256(_semantic_markdown(panel).encode("utf-8")).hexdigest()
        == "2e4a464935b2f643ab912f737ab99eb8fb4a2b0bcf497504340c01990e8ddca7",
        "D-P9-021 handling, result evidence or exclusions drifted",
    )


def _validate_dp9_022_decision(record, fields):
    """Bind exact ZY handling authority without construction acceptance."""
    panel = "reference/current/PHASE_EVIDENCE.md#to-zy-handling-panel"
    _require(
        isinstance(record, dict) and set(record) == fields
        and record["id"] == "D-P9-022"
        and record["decided_on"] == "2026-11-13"
        and record["status"] == "Accepted"
        and record["evidence"] == panel and record["panel_record"] == panel
        and record["panel_required_under_current_policy"] is True,
        "D-P9-022 handling identity or panel authority drifted",
    )
    for field, expected in (
        ("authority", "459b13885f390dcfcad2cd0078369d0383189ffb3714570f9e201ae88ea9f8b2"),
        ("decision", "fdc7497f0f358ccbbdceba23c117f2d3ce6a8745d8db37673f412e1883129159"),
        ("exclusions", "59f07dca22bf7a2e3a421a0baa27beda56b10db98e86be9bff12298dbc936ea1"),
    ):
        value = record[field]
        _require(
            isinstance(value, str)
            and hashlib.sha256(value.encode("utf-8")).hexdigest() == expected,
            "D-P9-022 " + field + " authority or boundary drifted",
        )


def _validate_dp9_022_handling(evidence: str, record: dict) -> None:
    """Preserve exact input/output scope, limits and pending qualification."""
    heading = "D-P9-022 ZY handling — 2026-11-13"
    panel = _section(evidence, heading)
    _require(
        record["id"] == "D-P9-022"
        and evidence.count("## " + heading + "\n") == 1
        and evidence.count('<a id="to-zy-handling-panel"></a>') == 1
        and hashlib.sha256(_semantic_markdown(panel).encode("utf-8")).hexdigest()
        == "e609ef4f455c0a05dd763fec49ab643684bfeb252a13c878fa8a549906c35724",
        "D-P9-022 handling, output or acceptance boundaries drifted",
    )


def _validate_dp9_030_readiness(evidence: str, record: dict) -> None:
    """Bind the ZY-only readiness authority and stop after one attempt."""
    heading = (
        "D-P9-030 ZY check of the replacement FreeCAD host profile "
        "— 2026-11-28"
    )
    panel = _section(evidence, heading)
    _require(
        record["id"] == "D-P9-030"
        and evidence.count("## " + heading + "\n") == 1
        and evidence.count('<a id="to-zy-replacement-readiness-panel"></a>') == 1
        and hashlib.sha256(
            _semantic_markdown(panel).encode("utf-8")
        ).hexdigest()
        == "ed5348b0dd9372cd609ddb8c9d8658a7ea175e31ffd102518a4edb1d1372b274",
        "D-P9-030 readiness authority or boundaries drifted",
    )


def _validate_dp9_031_construction(evidence: str, record: dict) -> None:
    """Bind the reviewed host profile and one construction run."""
    heading = "D-P9-031 X2-Y ZY construction on GitHub — 2026-11-28"
    panel = _section(evidence, heading)
    _require(
        record["id"] == "D-P9-031"
        and evidence.count("## " + heading + "\n") == 1
        and evidence.count('<a id="to-zy-native-construction-panel"></a>') == 1
        and hashlib.sha256(_semantic_markdown(panel).encode("utf-8")).hexdigest()
        == "3c6213c12761041a67e70b17c0492f9059a21bba89a329d90c15c2cb4435c3b2",
        "D-P9-031 construction authority or boundaries drifted",
    )


def _validate_dp9_032_b8_gui(evidence: str, record: dict) -> None:
    """Keep the exact B8 host, runs and publication authority."""
    heading = "D-P9-032 B8 GUI checks on GitHub — 2026-12-02"
    panel = _section(evidence, heading)
    _require(
        record["id"] == "D-P9-032"
        and evidence.count("## " + heading + "\n") == 1
        and evidence.count('<a id="rea-b8-hosted-validation-panel"></a>') == 1
        and _blockquote_paragraphs(panel) == [record["authority"]]
        and hashlib.sha256(
            _semantic_markdown(panel).encode("utf-8")
        ).hexdigest()
        == "20485016a5f03d0fc4141a37f0535862f5329470b95961b44bcaf8c4e1959e98",
        "D-P9-032 B8 GUI authority or boundaries drifted",
    )


def _validate_dp9_033_b8_file_check(evidence: str, record: dict) -> None:
    """Bind the B8 file check and further test authority to the exact panel."""
    heading = "D-P9-033 B8 evidence file check on GitHub — 2026-12-02"
    panel = _section(evidence, heading)
    _require(
        record["id"] == "D-P9-033"
        and evidence.count("## " + heading + "\n") == 1
        and evidence.count('<a id="rea-b8-evidence-file-panel"></a>') == 1
        and _blockquote_paragraphs(panel) == [record["authority"]]
        and hashlib.sha256(
            _semantic_markdown(panel).encode("utf-8")
        ).hexdigest()
        == "3e056c7f84dc7e7ac103c818317e1df4ce016c7573013a7572979b2188fdac78",
        "D-P9-033 B8 file check authority or boundaries drifted",
    )


def _validate_dp9_036_transition_budgets(evidence: str, record: dict) -> None:
    """Preserve the measured workload, approved limits and pending exit."""
    heading = "D-P9-036 Limits for the transition test on Track 2 — 2026-12-03"
    anchor = '<a id="transition-performance-budget-panel"></a>'
    panel = _section(evidence, heading)
    _require(
        record["id"] == "D-P9-036"
        and evidence.count(anchor) == 1
        and f"{anchor}\n\n## {heading}\n" in evidence
        and _blockquote_paragraphs(panel) == [record["authority"]]
        and hashlib.sha256(_semantic_markdown(panel).encode("utf-8")).hexdigest()
        == "f87bbac0d27759f1d22b6a1192d5b8956caacbd9fdd7f2c7d2ee4d9278ecbd73",
        "D-P9-036 scope or provisional limits drifted",
    )


def _validate_dp9_037_exit6_acceptance(evidence: str, record: dict) -> None:
    """Preserve the exact performance exit acceptance and its limits."""
    heading = "D-P9-037 Phase 9B Exit 6 acceptance panel — 2026-12-04"
    anchor = '<a id="phase-9b-exit-6-acceptance-panel"></a>'
    panel = _section(evidence, heading)
    _require(
        record["id"] == "D-P9-037"
        and evidence.count("## " + heading + "\n") == 1
        and evidence.count(anchor) == 1
        and f"{anchor}\n\n## {heading}\n" in evidence
        and _blockquote_paragraphs(panel) == [
            "Do you approve formally closing 9B-6 on that basis "
            "and opening the decision PR?",
            record["authority"],
        ]
        and record["authority"] == "I do",
        "D-P9-037 exact owner authority or panel route drifted",
    )
    _require(
        hashlib.sha256(_semantic_markdown(panel).encode("utf-8")).hexdigest()
        == "19ab7f897f978ee57b77103d98caa6924607b04b64627b347d9e9b0b46fcd3b4",
        "D-P9-037 accepted evidence or bounded conditions drifted",
    )


def _validate_phase9b_exit_decision_panels(
    evidence: str, records: list[dict],
) -> None:
    """Preserve the recent bounded Phase 9B exit decisions."""
    for index, heading, anchor_id, panel_digest in (
        (
            23, "D-P9-038 Direct REA export under Exit 9B-1",
            "phase-9b-exit-1-rea-export-deferral-panel",
            "e947048193ff18a4adfd8ef19e68ed84e2ec6fb38ad5068df0c01888c949b645",
        ),
        (
            24, "D-P9-039 Phase 9B Exit 1 acceptance panel",
            "phase-9b-exit-1-acceptance-panel",
            "b94e13a7811528f79d53efca945046158d8c8003144c45a59aa5bb61fbb977c5",
        ),
        (
            25, "D-P9-040 Phase 9B Exit 3 acceptance panel",
            "phase-9b-exit-3-acceptance-panel",
            "7710537b6d753d05c0d00303ca018fe73fbfce3c774029ac027359c28611f604",
        ),
    ):
        record = records[index]
        anchor = f'<a id="{anchor_id}"></a>'
        panel = _section(evidence, heading)
        _require(
            heading.startswith(record["id"] + " ")
            and record["evidence"] == record["panel_record"]
            == f"reference/current/PHASE_EVIDENCE.md#{anchor_id}"
            and evidence.count("## " + heading + "\n") == 1
            and evidence.count(anchor) == 1
            and f"{anchor}\n\n## {heading}\n" in evidence
            and _blockquote_paragraphs(panel) == [_semantic_text(record["authority"])],
            record["id"] + " exact owner authority or panel route drifted",
        )
        _require(
            hashlib.sha256(
                _semantic_markdown(panel).encode("utf-8")
            ).hexdigest()
            == panel_digest,
            record["id"] + " accepted evidence or bounded conditions drifted",
        )


def _validate_dp9_019_combinations(evidence: str, record: dict) -> None:
    """Keep the source menu, wider domain and exact owner quote distinct."""
    panel = _section(evidence, "D-P9-019 REA B and C turnout scope — 2026-11-01")
    _require(
        evidence.count('<a id="rea-bc-scope-panel"></a>') == 1
        and _blockquote_paragraphs(panel) == [
            _semantic_text(paragraph)
            for paragraph in record["authority"].split("\n\n")
        ],
        "D-P9-019 exact owner instruction or panel route drifted",
    )
    rows = _structured_table_rows(
        panel, ("Crossing ratio", "REA B", "REA C"), "REA B/C combinations",
    )
    ratios = (
        "4", "4.5", "4.75", "5", "5.25", "5.5", "5.75", "6",
        "6.25", "6.5", "7", "7.5", "8", "9", "10", "12",
    )
    _require(list(rows) == ["1:" + ratio for ratio in ratios],
             "REA B/C source selector combinations drifted")
    common_b = {"5.5", "6", "6.5", "7", "7.5", "8"}
    common_c = {"8", "9", "10"}
    for ratio, row in zip(ratios, rows.values()):
        expected = [
            "Common; Pending" if ratio in common else "Pending"
            for common in (common_b, common_c)
        ]
        _require(row[1:] == expected,
                 "REA B/C combination status drifted: " + ratio)
    regions = _structured_table_rows(
        panel, ("Continuous region or input", "Source finding and necessary result"),
        "REA B/C continuous domain",
    )
    expected_regions = {
        'n < 0.5, invalid or non-finite input': (
            'c9e9ff835bd0fb5bd4a076e895cffffd4573904d358262a8c94ca2bb58a68657'
        ),
        '0.5 <= n < 1.5': (
            '4ea9b1e309abd26bcc5ecc5dc4cc4163de3c72f015cd5ed4ed97b5eec22c84a7'
        ),
        '1.5 <= n < 4': (
            '43290bec30b44a56c6beb39e72df8bebc8e9cc683207e79cd09d42503f99ed94'
        ),
        '4 <= n < H': (
            '87532124ca54a9a1cfcf3a740ea76cecbbb4f83df0d388d6ce876f4b41af4dcb'
        ),
        'n = H': (
            '609423278058bc9b58c41089f1c39330fdc1d05146572c4b1aad4052dd010bf5'
        ),
        'n > H': (
            '6e300a8ae2a7aa37b4d71324cd34271997e75c9d20e5faa34b1f091e643d2ce5'
        ),
        'n >= 20.125': (
            'db832b9e50d70ef7b9a6aaa6e7a0ac53b515e93c6258a9cfcea39822b816a1af'
        ),
    }
    _require(
        list(regions) == list(expected_regions)
        and "OTHER" in _semantic_text(panel),
        "REA B/C continuous source regions drifted",
    )
    for region, expected in expected_regions.items():
        _require(
            hashlib.sha256(
                _semantic_text(regions[region][1]).encode("utf-8"),
            ).hexdigest() == expected,
            "REA B/C source finding or qualification boundary drifted: " + region,
        )


def _validate_current_decision_register(document: dict[str, object]) -> None:
    """Keep the accepted decisions and their exact bounded authority."""
    archive = _load_json(PHASE9A_DECISIONS_PATH)
    _require(
        set(document) == set(archive)
        and document["schema_version"] == 1
        and document["current_phase"] == 11
        and document["updated_on"] == "2026-12-15",
        "Phase 11 current decision header drifted",
    )
    records = document["decisions"]
    _require(
        isinstance(records, list)
        and len(records) == 48
        and records[:2] == [
            archive["decisions"][0], archive["decisions"][11],
        ],
        "current decision chain incomplete or widened",
    )
    _validate_dp9_010_decision(records[1], set(records[0]))
    _validate_dp9_011_decision(records[2], set(records[0]))
    _validate_dp9_012_decision(records[3], set(records[0]))
    _validate_dp9_013_decision(records[4], set(records[0]))
    _validate_dgov024_decision(records[5], set(records[0]))
    _validate_dp9_014_decision(records[6], set(records[0]))
    _validate_dp9_015_decision(records[7], set(records[0]))
    _validate_dp9_016_decision(records[8], set(records[0]))
    _validate_dp9_017_decision(records[9], set(records[0]))
    _validate_dgov026_decision(records[12], set(records[0]))
    _validate_dp9_019_decision(records[13], set(records[0]))
    _validate_dp9_020_decision(records[14], set(records[0]))
    _validate_dp9_021_decision(records[15], set(records[0]))
    _validate_dp9_022_decision(records[16], set(records[0]))
    for index, identity, expected_digest in (
        (10, 'D-P9-018',
         'be3af2a2720606f2ebc0f48a2ffccd64a0466ea5c9ed022727ba5fbf0aaa5458'),
        (11, 'D-GOV-025',
         '84000ba1268c06fb705a30a91063f1ce3c4c34097106cbc8ad612da0b08d0b98'),
        (17, 'D-P9-030',
         '8b32204e2af939732a8a1e070eb685e29aed96268e4cc45ce81c825b8dab0194'),
        (18, 'D-P9-031',
         '5f3ec4cfc1644f67d1f2cc32dc4730edb93643c00bfe5c6476be25d76d163e96'),
        (19, 'D-P9-032',
         'd0ca58c1bb469a42c7fdbc253d4d106fd69c4a647cd49c9400abe956ba903f27'),
        (20, 'D-P9-033',
         '1bcc02c5520b88fcd49b09525b5b64f27b03edb1c48906bec336644531a9e480'),
        (21, 'D-P9-036',
         '921ac9bd009ad3862b847c101313c2e5c8aa668501d1b8a9e6e0a6e548615b62'),
        (22, 'D-P9-037',
         '4d95fc8f337800bfbac73c1827bea8f8e4c591a20f4b076b6e1b3c76cf19602f'),
        (23, 'D-P9-038',
         '0dca8b19a68e47de68fde17d3d49053dc19e35f88dd41dd70187d90fe869044e'),
        (24, 'D-P9-039',
         '5dbc21f480316d7266e0d69378c324e48c5663f8bcaec63cf3fbcf5377d2603b'),
        (25, 'D-P9-040',
         'a1311ab27159894369492158d1abf10cee30c2dee087b70ce940047528f8a7ae'),
        (26, 'D-P9-041',
         '9520557050e69581c555de8b39b6a3722a7c061aeb47a7f9fd159cc732cdda45'),
        (27, 'D-P10-001',
         '3f1179596e9446155fba473000d9fcc8c78dac9dae0a2dfa6ffcc673c01cb37d'),
        (28, 'D-P10-002', '7e82321b9a33d23283f7daadb14a953325f4801373c2235be2230dcfb8f8206d'),
        (29, 'D-P10-003', 'bdec8414faa4462c19dd45abe316b7f5857175455c6559e2b37675c1afe936f5'),
        (30, 'D-P10-004', '78ff8615b6905f6154aa4e5be90e08de3d8e028d62f02b7e13c4362dc342d497'),
        (31, 'D-P10-005', '474bf6466258489a667a7f0af3b95b7587a99227edd2f895e052d0ca8c407f07'),
        (32, 'D-P10-006', '54563a9462dd1e8e2a7ab60bbf07c175b552bbec86b6557e9675157d0ec63638'),
        (33, 'D-P10-007', 'd8dd8841ea12eb1acf634027ec790a0b198f04608b82cdd021ce5fdba05b461c'),
        (34, 'D-P10-008', 'dd0f3dad66f96ed20009bd2101f78e573a0395128a50f1bb77c76c87e6d5f1e1'),
        (35, 'D-P10-009', 'b6b9cb338fe956e16bfbc04f1c91a663985fdf0a9ecb2096d985bb1641e56286'),
        (36, 'D-P10-010', '00a2d801b5be580e9eb952eafe5a6c96f0ac2ee3432775be9065f9488716212f'),
        (37, 'D-P10-011', 'eaef3a64ae275ba9ee5a007063a5b0dad516576b0470b4b466518b85fef579e0'),
        (38, 'D-P10-012', 'e7012c939fd48b4f5c2b8778cc0a1997f320821580665cf7f7a8b09bce7289f3'),
        (39, 'D-GOV-028', 'ddf6187aa7940f760cc936efc1af3f2c8e12bab2e74b26b5109dcb864786d53b'),
        (40, 'D-GOV-029', 'c320b2521bd3660f1361861f259b3f2a59c8756854404ce98102100e404d801a'),
        (41, 'D-GOV-030', 'ac3b8719c66dd11d026e6bcaf4fe2a2027701246b0911c7fe3e31c93fa6c5feb'),
        (42, 'D-GOV-031', '83c8fe2e4277fc246603774f617c648fa18162d1d2490f3ec9d2c74904d886b4'),
        (43, 'D-GOV-032', '5d2369c438dcd935ad6a590c3f3c866f7a56af253c68faec41a634b2a3642f2f'),
        (44, 'D-GOV-033', 'bd6d82f52500a40fa2d0d12984b02f069d3a4a64e25e4b37caddfd915bbf656f'),
        (45, 'D-P11-001', 'e7995ddb3539987fcf706db0858621298c2b4a846da78bb5e0dc295bb12c6a7b'),
        (46, 'D-P11-002', 'dc2122c5ba0942eaf13264b74cb15118ab94152283f0617d1b70679efe22a82d'),
        (47, 'D-P11-003', '29b0fa2832fa7dac230cc190d6b5a8733bc561a2071a2ddd8f7adbab55d79024'),
    ):
        encoded = json.dumps(
            records[index], ensure_ascii=False, sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")
        _require(
            hashlib.sha256(encoded).hexdigest() == expected_digest,
            identity + " exact authorised decision drifted",
        )


def _validate_phase9a_closeout(evidence: str) -> None:
    """Keep the closeout reference-only and preserve all continuing duties."""
    panel = _section(evidence, DP9_010_HEADING)
    _require(
        evidence.count('<a id="phase-9a-closeout-panel"></a>') == 1
        and "\n\n".join(_blockquote_paragraphs(panel))
        == EXPECTED_DP9_010_AUTHORITY,
        "D-P9-010 exact panel authority drifted or was relocated",
    )
    flat = _semantic_text(panel)
    for clause in (
        "D-P9-010 closes Phase 9A at 4/4 for the frozen reference-only scope",
        "All four criteria and their accepted limits stay unchanged",
        "It adds no product behaviour and opens no subsequent phase",
        "The subsequent D-P9-011 decision owns Phase 9B opening",
        "69ef5be79922f694c9019bbd3e33b919c882235e",
        "9960de8c1ef6a4cf16a9e267ab9e7f5c74962b88",
        "37892920877", "37893672265", "98/98",
        "68 identities, nine review receipts and 11 final inputs that the "
        "project keeps",
        "The complete D-P9-007 criteria stay unchanged",
        "nine views that the owner reviewed stay applicable",
        "They do not validate independent prototype dimensions or physical fit",
        "This is not external organisational independence",
        "Proceed with bounded conditions",
        "All risk states, severities, owners, deadlines, treatments and "
        "controls stay unchanged",
        "No risk closes",
        "45 roots", "156,133 entries and 8,585,174,023 bytes",
        "All 68 critical identities", "All 45 strict checksum checks passed",
        "The reviewer did not independently calculate hashes for their "
        "complete contents again",
        "1,708 entries", "1,726 entries",
        "udisksctl unmount command completed without force",
        "Physical separate storage stays unverified",
        "This is not a restore of the October 9 set",
        "monthly restore passed on 2026-10-07",
        "next monthly drill is due by 2026-11-07",
        "new alignment worktree is outside the earlier 45-root snapshot",
        "This record claims no subsequent file inside an earlier packet",
        "two October 1 intermediate Ruff-cache states stay unavailable",
        "S1-07 through S1-13 and S1-15",
        "S1-14 stays optional comparison evidence under D-P9-005",
        "production tolerances and package rights stay unresolved for "
        "production",
        "113-entry register and 119 derived, reference-only lineage records "
        "stay unchanged",
        "Vertical-rail and planar-seat adaptations, edge contact and "
        "deliberate overlap keep their declared meanings",
        "This record claims no measured whole-surface distribution or "
        "independently derived absolute base/seat overlap magnitude",
        "L1 repair limits stay exhausted at 2/2 and terminal correction at 1/1",
        "All inherited Phase 8 limits stay",
        "Both B14/B15 identities",
        "all comparison, adapter, caller, removal and legacy-retirement "
        "conditions stay",
        "D-P6-008 stays Deferred — unmet",
        "mandatory before Phase 10 beta acceptance",
        "TERM-R04 stays open",
        "Output stays private-development and project status stays unknown",
        "Publish a draft PR with a PASS result from CI for its exact head. Do "
        "not merge",
        "accepts no physical fit, preload, retention, manufacturing "
        "capability, production package, output, rights, performance result "
        "or release",
        "changes no geometry, numerical tolerance, package bytes, canonical "
        "dimension or 113-entry register",
    ):
        _require(clause in flat, "D-P9-010 closeout boundary drifted: " + clause)
    for exit_id, decision in (
        ("9A-1", "D-P9-006"), ("9A-2", "D-P9-008"),
        ("9A-3", "D-P9-009"), ("9A-4", "D-P9-004"),
    ):
        rows = [_cells(line) for line in panel.splitlines()
                if line.startswith("| " + exit_id + " |")]
        _require(
            len(rows) == 1 and _semantic_text(rows[0][1]) == decision,
            "D-P9-010 accepted-exit mapping drifted",
        )


def _validate_phase9b_closeout(evidence: str, record: dict) -> None:
    """Bind the Phase 9B closeout to its owner's decision and six exits."""
    target = "reference/history/phase-closeouts/PHASE9B_CLOSEOUT.md"
    anchor_id = "phase-9b-closeout-panel"
    anchor = f'<a id="{anchor_id}"></a>'
    authority = "Okay, let's go for phase 9B closeout"
    _require(
        record["id"] == "D-P9-041"
        and record["evidence"] == record["panel_record"]
        == f"{target}#{anchor_id}"
        and record["authority"] == authority
        and evidence.count(anchor) == 1
        and f"{anchor}\n\n## Owner decision\n" in evidence
        and _blockquote_paragraphs(_section(evidence, "Owner decision"))
        == [authority],
        "D-P9-041 exact owner authority or panel route drifted",
    )
    decisions = (
        "D-P9-039", "D-P9-012", "D-P9-040", "D-P9-017", "D-P9-015",
        "D-P9-037",
    )
    for number, decision in enumerate(decisions, start=1):
        prefix = f"| 9B-{number} |"
        rows = [line for line in evidence.splitlines()
                if line.startswith(prefix)]
        cells = _cells(rows[0]) if len(rows) == 1 else []
        _require(
            len(cells) == 3,
            f"D-P9-041 Exit 9B-{number} mapping invalid or duplicated",
        )
        _require_links(
            cells[1],
            ((decision, "../../current/PHASE_EVIDENCE.md"
              f"#phase-9b-exit-{number}-acceptance-panel"),),
            f"D-P9-041 Exit 9B-{number} acceptance route drifted",
        )


def _validate_phase10_opening(evidence: str, record: dict) -> None:
    """Bind Phase 10 opening authority and current exit status."""
    heading = "D-P10-001 Phase 10 opening panel"
    anchor = f'<a id="{PHASE10_OPENING_ANCHOR}"></a>'
    target = f"reference/current/PHASE_EVIDENCE.md#{PHASE10_OPENING_ANCHOR}"
    authority = "$tracktemplate-continue open phase 10"
    _require(
        record["id"] == "D-P10-001"
        and record["evidence"] == record["panel_record"] == target
        and record["authority"] == authority
        and evidence.count(anchor) == 1
        and f"# Phase 10 Opening Record\n\n{anchor}\n\n## {heading}\n" in evidence
        and _blockquote_paragraphs(direct_section_content(evidence, heading))
        == [authority],
        "D-P10-001 exact owner authority or panel route drifted",
    )
    exits = direct_section_content(evidence, "Phase 10 exit conditions")
    rows = [_cells(line) for line in exits.splitlines() if line.startswith("|")]
    accepted_exits = {
        1: PHASE10_EXIT1_STATUS,
        2: PHASE10_EXIT2_STATUS,
        3: PHASE10_EXIT3_STATUS,
        4: PHASE10_EXIT4_STATUS,
        5: PHASE10_EXIT5_STATUS,
    }
    expected = [
        (f"10-{number}", criterion, accepted_exits.get(number, "Pending"))
        for number, criterion in enumerate(EXPECTED_PHASE10_CRITERIA, 1)
    ]
    _require(
        rows[:2] == [
            ["Exit", "Criterion from the accepted plan", "Status"],
            ["---", "---", "---"],
        ]
        and [tuple(_semantic_text(cell) for cell in row) for row in rows[2:]]
        == expected,
        "Phase 10 criteria or pending exit conditions drifted",
    )
    _require_links(
        rows[2][2], (("D-P10-005", f"#{PHASE10_EXIT1_ANCHOR}"),),
        "Exit 10-1 acceptance status route drifted",
    )
    _require_links(
        rows[3][2], (("D-P10-003", f"#{PHASE10_EXIT2_ANCHOR}"),),
        "Exit 10-2 acceptance status route drifted",
    )
    _require_links(
        rows[5][2], (("D-P10-006", f"#{PHASE10_EXIT4_ANCHOR}"),),
        "Exit 10-4 acceptance status route drifted",
    )
    _require_links(
        rows[6][2], (("D-P10-011", f"#{DP10_011_ANCHOR}"),),
        "Exit 10-5 acceptance status route drifted",
    )


def _validate_dp10_002_acceptance(evidence: str, record: dict) -> None:
    """Bind Exit 10-3 acceptance to the owner's exact reviewed scope."""
    anchor = f'<a id="{PHASE10_EXIT3_ANCHOR}"></a>'
    target = f"reference/current/PHASE_EVIDENCE.md#{PHASE10_EXIT3_ANCHOR}"
    panel = direct_section_content(evidence, DP10_002_HEADING)
    _require(
        record["id"] == "D-P10-002"
        and record["evidence"] == record["panel_record"] == target
        and record["authority"] == DP10_002_AUTHORITY
        and evidence.count(anchor) == 1
        and f"{anchor}\n\n## {DP10_002_HEADING}\n" in evidence
        and _blockquote_paragraphs(panel) == [DP10_002_AUTHORITY],
        "D-P10-002 exact owner authority or panel route drifted",
    )
    _require(
        hashlib.sha256(_semantic_markdown(panel).encode("utf-8")).hexdigest()
        == "ea49de7ec5e3b882fa3de55dbb0385fccc5cc1c1b041bcb1d9534446aae000b9",
        "D-P10-002 accepted evidence or bounded conditions drifted",
    )


def _validate_dp10_003_acceptance(evidence: str, record: dict) -> None:
    """Bind Exit 10-2 acceptance to the owner's exact reviewed scope."""
    anchor = f'<a id="{PHASE10_EXIT2_ANCHOR}"></a>'
    target = f"reference/current/PHASE_EVIDENCE.md#{PHASE10_EXIT2_ANCHOR}"
    panel = direct_section_content(evidence, DP10_003_HEADING)
    _require(
        record["id"] == "D-P10-003"
        and record["evidence"] == record["panel_record"] == target
        and record["authority"] == DP10_003_AUTHORITY
        and evidence.count(anchor) == 1
        and f"{anchor}\n\n## {DP10_003_HEADING}\n" in evidence
        and _blockquote_paragraphs(panel) == [DP10_003_AUTHORITY],
        "D-P10-003 exact owner authority or panel route drifted",
    )
    _require(
        hashlib.sha256(_semantic_markdown(panel).encode("utf-8")).hexdigest()
        == "a3bbd9533cc3b3e1fd372fef6032f639c5dc120eeb51345b6d114e3e1c8bf0d0",
        "D-P10-003 accepted evidence or bounded conditions drifted",
    )


def _validate_dp10_004_export_scope(evidence: str, contract: str, record: dict) -> None:
    """Bind the new source rule without moving prior decisions or exit status."""
    anchor = f'<a id="{DP10_004_ANCHOR}"></a>'
    target = f"reference/current/PHASE_EVIDENCE.md#{DP10_004_ANCHOR}"
    panel = direct_section_content(evidence, DP10_004_HEADING)
    _require(
        record["id"] == "D-P10-004"
        and record["evidence"] == record["panel_record"] == target
        and record["authority"] == DP10_004_AUTHORITY
        and evidence.count(anchor) == 1
        and f"{anchor}\n\n## {DP10_004_HEADING}\n" in evidence
        and _blockquote_paragraphs(panel) == [DP10_004_AUTHORITY],
        "D-P10-004 exact owner authority or panel route drifted",
    )
    section = direct_section_content(contract, DP10_004_CONTRACT_HEADING)
    for content, expected, label in (
        (panel, "e2e94cd94650238bcd2aa614dfc1e91100304bb005add796df9c6faebcae5b2b", "panel"),
        (section, "a10d0b5f613c061fef6603ff00693f1891f098633ba5372009f03025dcdb725f", "contract"),
    ):
        _require(
            hashlib.sha256(_semantic_markdown(content).encode("utf-8")).hexdigest()
            == expected,
            f"D-P10-004 bounded export {label} drifted",
        )


def _validate_dp10_005_acceptance(evidence: str, record: dict) -> None:
    """Bind Exit 10-1 acceptance to the exact seven-command scope."""
    anchor = f'<a id="{PHASE10_EXIT1_ANCHOR}"></a>'
    target = f"reference/current/PHASE_EVIDENCE.md#{PHASE10_EXIT1_ANCHOR}"
    panel = direct_section_content(evidence, DP10_005_HEADING)
    _require(
        record["id"] == "D-P10-005"
        and record["decided_on"] == "2026-12-11"
        and record["status"] == "Accepted"
        and record["panel_required_under_current_policy"] is True
        and record["evidence"] == record["panel_record"] == target
        and record["authority"] == DP10_005_AUTHORITY
        and evidence.count(anchor) == 1
        and f"{anchor}\n\n## {DP10_005_HEADING}\n" in evidence
        and _blockquote_paragraphs(panel) == [DP10_005_AUTHORITY],
        "D-P10-005 exact owner authority or panel route drifted",
    )
    _require(
        hashlib.sha256(_semantic_markdown(panel).encode("utf-8")).hexdigest()
        == "3983b8add911971c39ddf4743b64272808d1a15625fe71d56779a75c418799dc",
        "D-P10-005 accepted evidence or bounded conditions drifted",
    )


def _validate_dp10_006_acceptance(evidence: str, record: dict) -> None:
    """Bind Exit 10-4 acceptance to the exact reviewed matrix."""
    anchor = f'<a id="{PHASE10_EXIT4_ANCHOR}"></a>'
    target = f"reference/current/PHASE_EVIDENCE.md#{PHASE10_EXIT4_ANCHOR}"
    panel = direct_section_content(evidence, DP10_006_HEADING)
    _require(
        record["id"] == "D-P10-006"
        and record["decided_on"] == "2026-12-12"
        and record["status"] == "Accepted"
        and record["panel_required_under_current_policy"] is True
        and record["evidence"] == record["panel_record"] == target
        and record["authority"] == DP10_006_AUTHORITY
        and evidence.count(anchor) == 1
        and f"{anchor}\n\n## {DP10_006_HEADING}\n" in evidence
        and _blockquote_paragraphs(panel) == [DP10_006_AUTHORITY],
        "D-P10-006 exact owner authority or panel route drifted",
    )
    _require(
        hashlib.sha256(_semantic_markdown(panel).encode("utf-8")).hexdigest()
        == "1a7a710f7bd6d806c4dc87109098f4fcecd3a90f334ef3562253a9a9d266e14b",
        "D-P10-006 accepted evidence or bounded conditions drifted",
    )


def _validate_dp10_007_feature_freeze(evidence: str, record: dict) -> None:
    """Bind the freeze to the seven-command source and owner authority."""
    anchor = f'<a id="{PHASE10_FEATURE_FREEZE_ANCHOR}"></a>'
    target = f"reference/current/PHASE_EVIDENCE.md#{PHASE10_FEATURE_FREEZE_ANCHOR}"
    panel = direct_section_content(evidence, DP10_007_HEADING)
    _require(
        record["id"] == "D-P10-007"
        and record["decided_on"] == "2026-12-12"
        and record["status"] == "Accepted"
        and record["panel_required_under_current_policy"] is True
        and record["evidence"] == record["panel_record"] == target
        and record["authority"] == DP10_007_AUTHORITY
        and evidence.count(anchor) == 1
        and f"{anchor}\n\n## {DP10_007_HEADING}\n" in evidence
        and _blockquote_paragraphs(panel) == [_semantic_text(DP10_007_AUTHORITY)]
        and DP10_007_SOURCE in panel,
        "D-P10-007 exact owner authority, source or panel route drifted",
    )
    _require(
        hashlib.sha256(_semantic_markdown(panel).encode("utf-8")).hexdigest()
        == "198455a41644e45012cb9e819164ffbc4937be38d50a54a622d6a2a76a61f8f3",
        "D-P10-007 accepted evidence or bounded conditions drifted",
    )


def _validate_dp10_008_apply_diagnostic(evidence: str, record: dict) -> None:
    """Bind the approved host and diagnostic boundaries to the owner record."""
    anchor = 'phase-10-dp6-edit-diagnostic-host-panel'
    heading = "D-P10-008 Host for the Apply-to-visible-update diagnostic"
    target = f"reference/current/PHASE_EVIDENCE.md#{anchor}"
    marker = f'<a id="{anchor}"></a>'
    panel = direct_section_content(evidence, heading)
    _require(
        evidence.count(marker) == 1
        and f"{marker}\n\n## {heading}\n" in evidence
        and record["evidence"] == record["panel_record"] == target
        and _blockquote_paragraphs(panel) == [_semantic_text(record["authority"])],
        "D-P10-008 exact owner authority or panel route drifted",
    )
    _require(
        hashlib.sha256(_semantic_markdown(panel).encode("utf-8")).hexdigest()
        == "143bc54dfad204f8328231f07e2238759af7111b4344f32fdb8398ca10491ac4",
        "D-P10-008 host pins, evidence or diagnostic boundaries drifted",
    )


def _validate_dp10_009_edit_response(evidence: str, record: dict) -> None:
    """Bind acceptance to the tested edit and keep the separate beta gate."""
    marker = f'<a id="{DP10_009_ANCHOR}"></a>'
    target = f"reference/current/PHASE_EVIDENCE.md#{DP10_009_ANCHOR}"
    panel = direct_section_content(evidence, DP10_009_HEADING)
    _require(
        evidence.count(marker) == 1
        and f"{marker}\n\n## {DP10_009_HEADING}\n" in evidence
        and record["id"] == "D-P10-009"
        and record["evidence"] == record["panel_record"] == target
        and record["authority"] == DP10_009_AUTHORITY
        and _blockquote_paragraphs(panel) == [DP10_009_AUTHORITY],
        "D-P10-009 exact owner authority or panel route drifted",
    )
    _require(
        hashlib.sha256(_semantic_markdown(panel).encode("utf-8")).hexdigest()
        == "d7f61497b96597884a82a44a01be7ae81634c9b5e6aacf6e5039f40dca66ce64",
        "D-P10-009 measured acceptance or bounded conditions drifted",
    )


def _validate_dp10_010_beta_addon(evidence: str, record: dict) -> None:
    """Keep the exact Addon host scope and separate beta gate."""
    marker = f'<a id="{DP10_010_ANCHOR}"></a>'
    target = f"reference/current/PHASE_EVIDENCE.md#{DP10_010_ANCHOR}"
    panel = direct_section_content(evidence, DP10_010_HEADING)
    _require(
        evidence.count(marker) == 1
        and f"{marker}\n\n## {DP10_010_HEADING}\n" in evidence
        and record["id"] == "D-P10-010"
        and record["evidence"] == record["panel_record"] == target
        and record["authority"] == DP10_010_AUTHORITY
        and _blockquote_paragraphs(panel) == [DP10_010_AUTHORITY],
        "D-P10-010 exact owner authority or panel route drifted",
    )
    _require(
        hashlib.sha256(_semantic_markdown(panel).encode("utf-8")).hexdigest()
        == "8e34ff029e5ada237a2833cfe02c9989d9283fdfde1aa86193c61a7ddd33b409",
        "D-P10-010 Addon identity or bounded conditions drifted",
    )


def _validate_dp10_011_beta_acceptance(evidence: str, record: dict) -> None:
    """Keep acceptance tied to the exact manually installed beta."""
    marker = f'<a id="{DP10_011_ANCHOR}"></a>'
    target = f"reference/current/PHASE_EVIDENCE.md#{DP10_011_ANCHOR}"
    panel = direct_section_content(evidence, DP10_011_HEADING)
    _require(
        evidence.count(marker) == 1
        and f"{marker}\n\n## {DP10_011_HEADING}\n" in evidence
        and record["id"] == "D-P10-011"
        and record["evidence"] == record["panel_record"] == target
        and record["authority"] == DP10_011_AUTHORITY
        and _blockquote_paragraphs(panel) == [DP10_011_RECOMMENDATION, DP10_011_AUTHORITY],
        "D-P10-011 exact owner authority or panel route drifted",
    )
    _require(
        hashlib.sha256(_semantic_markdown(panel).encode("utf-8")).hexdigest()
        == "6ab05e9305e591b95dadeb35ceb000df79e94834093316be009a23da9188c376",
        "D-P10-011 beta acceptance or bounded conditions drifted",
    )


def _validate_phase10_closeout(archive: str, record: dict) -> None:
    """Bind Phase 10 closeout to the exact authority, exits and conditions."""
    marker = f'<a id="{DP10_012_ANCHOR}"></a>'
    target = f"reference/{DP10_012_ROUTE}"
    _require(
        record["id"] == "D-P10-012"
        and record["evidence"] == record["panel_record"] == target
        and record["authority"] == DP10_012_AUTHORITY
        and archive.count(marker) == 1
        and f"{marker}\n\n## Owner decision\n" in archive
        and _blockquote_paragraphs(_section(archive, "Owner decision"))
        == [DP10_012_AUTHORITY],
        "D-P10-012 exact owner authority or panel route drifted",
    )
    decisions = (
        ("D-P10-005", PHASE10_EXIT1_ANCHOR),
        ("D-P10-003", PHASE10_EXIT2_ANCHOR),
        ("D-P10-002", PHASE10_EXIT3_ANCHOR),
        ("D-P10-006", PHASE10_EXIT4_ANCHOR),
        ("D-P10-011", DP10_011_ANCHOR),
    )
    for number, (decision, anchor) in enumerate(decisions, start=1):
        prefix = f"| 10-{number} |"
        rows = [line for line in archive.splitlines() if line.startswith(prefix)]
        cells = _cells(rows[0]) if len(rows) == 1 else []
        _require(
            len(cells) == 3,
            f"D-P10-012 Exit 10-{number} mapping invalid or duplicated",
        )
        _require_links(
            cells[1], ((decision, f"../../current/PHASE_EVIDENCE.md#{anchor}"),),
            f"D-P10-012 Exit 10-{number} acceptance route drifted",
        )
    _require(
        hashlib.sha256(_semantic_markdown(archive).encode("utf-8")).hexdigest()
        == "46cbe5cd7f5c4dd6c4abb4c0478a09b687232bfe123f252768d039c3aba8e8b2",
        "D-P10-012 accepted evidence or bounded conditions drifted",
    )


def _validate_phase11_opening(evidence: str, record: dict) -> None:
    """Preserve the opening decision and verify current RC exit credit."""
    preamble = _document_preamble(evidence, "Phase 11 Opening Record")
    _require(
        PHASE11_CURRENT_STATUS in _semantic_text(preamble)
        and DP10_009_STATUS in _semantic_text(preamble),
        "Phase 11 opening status drifted",
    )
    _require(
        ("Phase 10 closeout", f"../{DP10_012_ROUTE}")
        in MARKDOWN_LINK_RE.findall(preamble),
        "current evidence does not route to the frozen Phase 10 closeout",
    )
    heading = "D-P11-001 Phase 11 opening panel"
    anchor = f'<a id="{PHASE11_OPENING_ANCHOR}"></a>'
    target = f"reference/{PHASE11_OPENING_ROUTE}"
    panel = direct_section_content(evidence, heading)
    _require(
        record["id"] == "D-P11-001"
        and record["evidence"] == record["panel_record"] == target
        and evidence.count(anchor) == 1
        and f"{anchor}\n\n## {heading}\n" in evidence
        and _blockquote_paragraphs(panel) == [record["authority"]],
        "D-P11-001 exact owner authority or panel route drifted",
    )
    _require(
        hashlib.sha256(_semantic_markdown(panel).encode("utf-8")).hexdigest()
        == "12ff836a9845692af1e137c62c269f75ad7e60d5b2c8dbc8765293dbe7187282",
        "D-P11-001 opening limits or panel evidence drifted",
    )
    exits = direct_section_content(evidence, "Phase 11 exit conditions")
    _require_links(
        exits,
        (("accepted plan", "https://github.com/Richard-Gnitnub/tracktemplate/blob/"
          "d5a3db45ab68a192e3d37f9fad5deb9f66f7de81/reference/PROJECT_PLAN.md#L1089-L1099"),),
        "Phase 11 release-candidate gate source drifted",
    )
    rows = [_cells(line) for line in exits.splitlines() if line.startswith("|")]
    expected = [
        [f"11-{number}", criterion, "Evidenced" if number == 5 else "Pending"]
        for number, criterion in enumerate(EXPECTED_PHASE11_CRITERIA, 1)
    ]
    _require(
        rows[:2] == [
            ["Exit", "Criterion from the accepted plan", "Status"],
            ["---", "---", "---"],
        ] and rows[2:] == expected,
        "Phase 11 criteria or pending exit conditions drifted",
    )


def _validate_rc1_installation(evidence: str, record: dict) -> None:
    """Bind 11-5 to the reviewed direct installation and its limits."""
    heading = "D-P11-003 Phase 11 Exit 5 acceptance panel"
    marker = f'<a id="{PHASE11_EXIT5_ANCHOR}"></a>'
    target = f"reference/{PHASE11_EXIT5_ROUTE}"
    panel = direct_section_content(evidence, heading)
    _require(
        record["id"] == "D-P11-003"
        and record["evidence"] == record["panel_record"] == target
        and evidence.count(marker) == 1
        and f"## {heading}\n\n{marker}\n" in evidence
        and _blockquote_paragraphs(panel) == [record["authority"]]
        and hashlib.sha256(_semantic_markdown(panel).encode("utf-8")).hexdigest()
        == "afadde6d9b99376f4dbfd0951f843acc58ee6ff0d323ded806e1993f8a69ae20",
        "D-P11-003 direct installation authority or panel drifted",
    )
    for title, receipt in (
        ("RC1 installation and recovery",
         "54d09d2013d282c8666ab43ce53a20038a97ac6987fbb504ca782674772a7504"),
        ("S1 chair and rail in the installed RC1 Addon",
         "b7bb741958a8ac6a09132215ede7b25d9a2faec70b5f5ed0104d01ac032d2326"),
    ):
        _require(
            receipt in direct_section_content(evidence, title),
            "D-P11-003 evidence receipt missing or changed: " + title,
        )


def _validate_rc1_input(evidence: str) -> None:
    """Check the proposed payload against its recipe, separate from gate credit."""
    section = direct_section_content(evidence, "Proposed RC1 qualification input")
    text = _semantic_text(section)
    recipe = ROOT / "tools" / "development_addon" / "beta_candidate.json"
    pin = _load_json(recipe)
    _require(
        hashlib.sha256(recipe.read_bytes()).hexdigest()
        == "c04c1df950254d7c56e5955b630f00d07b176b91759a6e1e5ada30ff4e6c8e44"
        and f"unchanged Addon {pin['package_version']}" in text
        and f"source commit {pin['protected_source_commit']}" in text
        and f"fixture commit {pin['fixture_commit']}" in text
        and f"manifest SHA-256 is {pin['manifest_sha256']}" in text
        and f"all {pin['payload_count']} files agreed with the manifest" in text,
        "Proposed RC1 input differs from the reviewed Addon recipe",
    )
    rows = _structured_table_rows(
        section,
        ("Exit", "Existing evidence and limits", "Evidence still necessary"),
        "RC1 qualification evidence",
    )
    _require(
        "Phase 11 stays Open at 0/7. All seven exits are Pending." in text
        and list(rows) == [
            f"[11-{i}](#phase-11-exit-conditions)"
            for i, _ in enumerate(EXPECTED_PHASE11_CRITERIA, 1)
        ]
        and all(prior and gap for _, prior, gap in rows.values()),
        "RC1 comparison must retain evidence and gaps for all pending exits",
    )


def _validate_rc1_package(evidence: str, record: dict, recipe: bytes) -> None:
    """Bind the internal repair package independently of the original beta."""
    heading = "D-P11-002 Internal RC1 package"
    anchor = "phase-11-rc1-package-panel"
    marker = f'<a id="{anchor}"></a>'
    target = f"reference/current/PHASE_EVIDENCE.md#{anchor}"
    panel = direct_section_content(evidence, heading)
    _require(
        record["id"] == "D-P11-002"
        and record["evidence"] == record["panel_record"] == target
        and evidence.count(marker) == 1
        and f"## {heading}\n\n{marker}\n" in evidence
        and _blockquote_paragraphs(panel) == [record["authority"]]
        and hashlib.sha256(_semantic_markdown(panel).encode("utf-8")).hexdigest()
        == "a7c1c8108feeaa715bfe33e7047132e30fc3d3db42bdeffa99eac9ea999ea36e",
        "D-P11-002 internal package authority or panel drifted",
    )
    _require(
        hashlib.sha256(recipe).hexdigest()
        == "232cab8b4945ac397f73bd9fadbb503f7c51f1a284aa1adffd91de0b6dc33d0e",
        "D-P11-002 package recipe drifted",
    )
    pin = json.loads(recipe)
    for key in ("protected_source_commit", "fixture_commit", "manifest_sha256"):
        _require(pin[key] in panel, f"D-P11-002 package identity missing: {key}")


def _validate_phase9b_holding(evidence: str) -> None:
    """Keep opening authority and the current bounded exit status."""
    preamble_section = direct_section_content(
        evidence, "Phase 9B Opening Record", level=1,
    )
    preamble = _semantic_text(preamble_section)
    closeout_link = (
        "../history/phase-closeouts/PHASE9B_CLOSEOUT.md#phase-9b-closeout-panel"
    )
    _require(
        ("Phase 9B closeout", closeout_link)
        in MARKDOWN_LINK_RE.findall(preamble_section),
        "Phase 9B opening record lost its closeout link",
    )
    for clause in (
        "Phase 9A is closed at 4/4 under D-P9-010 for its frozen reference-only scope",
        PHASE9B_CURRENT_STATUS,
    ):
        _require(clause in preamble, "Phase 9B opening status drifted: " + clause)
    panel = _section(evidence, DP9_011_HEADING)
    _require(
        evidence.count('<a id="phase-9b-opening-panel"></a>') == 1
        and _blockquote_paragraphs(panel) == [EXPECTED_DP9_011_AUTHORITY],
        "D-P9-011 exact panel authority drifted or was relocated",
    )
    flat = _semantic_text(panel)
    for clause in (
        "Phase 9B opening at 0/6. All six exits stay Pending",
        "existing six criteria and production conditions stay",
        "69ef5be79922f694c9019bbd3e33b919c882235e",
        "does not change the frozen Phase 9A acceptance or accept any Phase "
        "9B result",
        "Proceed with bounded conditions",
        "No risk closes or changes owner, deadline, treatment or control",
        "reviewed recovery limits and conditions",
        "Do not merge. This cycle selects no product implementation",
        "Opening accepts no physical fit, preload, retention, manufacturing "
        "capability, production package, output, rights, numerical tolerance, "
        "performance result or release",
        "D-P6-008 stays Deferred — unmet. TERM-R04 stays open",
        "113-entry register and legacy-retirement conditions stay",
        "Output stays private-development and project status stays unknown",
    ):
        _require(clause in flat, "D-P9-011 opening boundary drifted: " + clause)
    exits = _section(evidence, "Phase 9B exit conditions")
    flat = _semantic_text(exits)
    rows = [_cells(line) for line in exits.splitlines() if line.startswith("|")]
    _require(
        "All six criteria stay unchanged." in flat
        and "D-P9-012 accepts Exit 9B-2 on 2026-10-11." in flat
        and "D-P9-015 accepts Exit 9B-5 on 2026-10-13." in flat
        and "D-P9-017 accepts Exit 9B-4 on 2026-10-13." in flat
        and "D-P9-037 accepts Exit 9B-6 on 2026-12-04." in flat
        and "D-P9-039 accepts Exit 9B-1 on the reviewed export routes." in flat
        and "D-P9-040 accepts Exit 9B-3 for the turnout software in the test conditions." in flat
        and PHASE9B_CURRENT_STATUS in flat
        and rows[:2] == [
            ["Phase 9B exit", "Original exit", "Exact criterion"],
            ["---", "---:", "---"],
        ]
        and [tuple(_semantic_text(cell) for cell in row)
             for row in rows[2:]] == list(EXPECTED_PHASE9B_EXITS),
        "Phase 9B current criteria or accepted-exit status drifted",
    )
    _require_links(
        exits,
        (("D-P9-012", "#phase-9b-exit-2-acceptance-panel"),
         ("D-P9-015", "#phase-9b-exit-5-acceptance-panel"),
         ("D-P9-017", "#phase-9b-exit-4-acceptance-panel"),
         ("D-P9-037", "#phase-9b-exit-6-acceptance-panel"),
         ("D-P9-039", "#phase-9b-exit-1-acceptance-panel"),
         ("D-P9-040", "#phase-9b-exit-3-acceptance-panel"),
         ("D-P9-041", closeout_link)),
        "Phase 9B exit conditions acceptance route drifted",
    )


def _validate_dp9_012_admission(evidence: str) -> None:
    """Keep the bounded evidence, exclusions and publication limit."""
    panel = _section(evidence, DP9_012_HEADING)
    _require(
        evidence.count('<a id="phase-9b-exit-2-acceptance-panel"></a>') == 1
        and _blockquote_paragraphs(panel) == [EXPECTED_DP9_012_AUTHORITY],
        "D-P9-012 exact panel authority drifted or was relocated",
    )
    _require(
        hashlib.sha256(_semantic_text(panel).encode("utf-8")).hexdigest()
        == "781662ce0b7a2afe75a069573e9c68f842e5b387ffd5b0b0e824b9f191b135c1",
        "D-P9-012 accepted evidence or bounded conditions drifted",
    )
    _require_links(
        panel,
        (("Phase 7", "../history/phase-closeouts/PHASE7_CLOSEOUT.md"),
         ("Phase 8", "../history/phase-closeouts/PHASE8_CLOSEOUT.md"),
         ("PR #154", "https://github.com/Richard-Gnitnub/tracktemplate/pull/154"),
         ("PR #155", "https://github.com/Richard-Gnitnub/tracktemplate/pull/155"),
         ("PR #160", "https://github.com/Richard-Gnitnub/tracktemplate/pull/160"),
         ("current register", "risks.json")),
        "D-P9-012 accepted evidence or risk route drifted",
    )
    # The derived evidence view must match the same six accepted plan rows.
    view = _section(evidence, "Current owner view")
    plan = _section(_read(PLAN_PATH), "Current owner view")
    view_rows = [line for line in view.splitlines() if line.startswith("|")]
    plan_rows = [line for line in plan.splitlines() if line.startswith("|")]
    _require(
        [_semantic_text(row) for row in view_rows]
        == [_semantic_text(row) for row in plan_rows],
        "Phase 9B evidence owner view differs from the accepted plan view",
    )
    _require_links(
        view,
        (("D-P9-010", "../history/phase-closeouts/PHASE9A_CLOSEOUT.md"
          "#phase-9a-closeout-panel"),
         ("D-P9-040", "#phase-9b-exit-3-acceptance-panel"),
         ("D-P9-018", "#lms-chair-record-and-templot-development-panel"),
         ("D-P10-001", f"#{PHASE10_OPENING_ANCHOR}"),
         ("D-P10-002", f"#{PHASE10_EXIT3_ANCHOR}"),
         ("D-P10-003", f"#{PHASE10_EXIT2_ANCHOR}"),
         ("D-P10-005", f"#{PHASE10_EXIT1_ANCHOR}"),
         ("D-P10-006", f"#{PHASE10_EXIT4_ANCHOR}"),
         ("D-P10-009", f"#{DP10_009_ANCHOR}"),
         ("D-P10-011", f"#{DP10_011_ANCHOR}"),
         ("D-P10-012", f"../{DP10_012_ROUTE}"),
         ("D-P11-001", f"#{PHASE11_OPENING_ANCHOR}"),
         ("D-P11-003", f"#{PHASE11_EXIT5_ANCHOR}"),
         ("D-P9-019", "#rea-bc-scope-panel")),
        "Phase 9B evidence owner-view route drifted",
    )


def _validate_dp9_013_policy(evidence: str) -> None:
    """Bind approved policy, retained boundaries and its own evidence panel."""
    panel = _section(evidence, DP9_013_HEADING)
    _require(
        evidence.count('<a id="phase-9b-core-export-policy-panel"></a>') == 1
        and "\n\n".join(_blockquote_paragraphs(panel))
        == EXPECTED_DP9_013_AUTHORITY,
        "D-P9-013 exact panel authority drifted or was relocated",
    )
    _require(
        hashlib.sha256(_semantic_text(panel).encode("utf-8")).hexdigest()
        == "2295f6a219542df7c2dec263751276e99bef89eec6e37b946764c0883b6f8876",
        "D-P9-013 policy or bounded conditions drifted",
    )
    _require_links(
        panel,
        (("architecture", "../ARCHITECTURE.md"
          "#d-p9-013-core-generate-complete-output-set"),
         ("successor contract", "../contracts/core-layout-export-set.md"),
         ("current register", "risks.json"),
         ("file tests", "../../tests/validate_core_export_atomic_files.py"),
         ("application tests", "../../tests/validate_core_export_atomic.py"),
         ("qualified FreeCAD test", "../../tests/freecad_validate_core_export_atomic.py")),
        "D-P9-013 policy or risk route drifted",
    )


def _validate_dp9_013_architecture(architecture: str) -> None:
    """Keep atomic visibility bounded without changing Entry/Exit authority."""
    section = direct_section_content(
        architecture, "D-P9-013 Core Generate full output set", level=4,
    )
    _require(
        hashlib.sha256(_semantic_text(section).encode("utf-8")).hexdigest()
        == "daba65c789d3925bfd048747123fa235ed9745fff8945cb07907d28060074b96",
        "D-P9-013 architecture policy boundary drifted",
    )
    _require_links(
        section,
        (("D-P9-013", "current/PHASE_EVIDENCE.md"
          "#phase-9b-core-export-policy-panel"),
         ("successor contract", "contracts/core-layout-export-set.md")),
        "D-P9-013 architecture authority route drifted",
    )


def _phase9a_historical_record(evidence: str) -> str:
    """Select the dated pre-closeout payload for its retained assertions."""
    heading = "# Phase 9A Opening and Phase 9B Holding Record"
    _require(
        evidence.count(heading) == 1,
        "Phase 9A retained pre-closeout record is missing or duplicated",
    )
    return heading + evidence.split(heading, 1)[1]


def _validate_phase9a_preservation(evidence: str, risks: bytes) -> None:
    """Keep the archived pre-closeout record and all live risk duties."""
    retained = _phase9a_historical_record(evidence)
    # Reverse only the archival link relocation, never historical prose.
    retained = retained.replace(
        "](../../current/gate-decisions.json)", "](gate-decisions.json)",
    ).replace(
        "](../../current/risks.json)", "](risks.json)",
    )
    retained = MARKDOWN_LINK_RE.sub(
        lambda match: "[{}]({})".format(
            match.group(1),
            match.group(2).replace("../../", "../", 1)
            .replace("PHASE9A_GATE_DECISIONS.json", "gate-decisions.json")
            .replace("PHASE9A_RISKS.json", "risks.json"),
        ),
        retained,
    )
    _require(
        hashlib.sha256(retained.encode("utf-8")).hexdigest()
        == "f0be01f3804593381671f3a323db9dde7bd79a475fc7f3e0cc4ca86071f1cbcd",
        "Phase 9A retained pre-closeout evidence changed beyond link relocation",
    )
    expected_risks = (
        "7cf2cd877b93a42d9ffdb936870d52617af87c6f6781dd2ad00a86c7d4a8e76c"
    )
    _require(
        hashlib.sha256(risks).hexdigest() == expected_risks
        and _load_json(RISKS_PATH)["risks"] == _live_risks_after_dp10_009(
            json.loads(risks)["risks"], _load_json(PHASE5_RISKS_PATH)["risks"],
        ),
        "Phase 9A archived or live risk duties changed",
    )


def _validate_phase9_holding(evidence: str) -> None:
    """Keep the bounded 9A opening and inherited limits active."""
    preamble = _semantic_text(direct_section_content(
        evidence,
        "Phase 9A Opening and Phase 9B Holding Record",
        level=1,
    ))
    for clause in (
        "Phase 9A is Open at 4/4 under D-P9-009",
        "Phase 9A is not closed",
        "Phase 9B is Not started at 0/6",
        "This record gives no product acceptance",
        "D-P8-006",
        "all four original exits Evidenced and owner-accepted",
    ):
        _require(clause in preamble, "Phase 9 split status drifted: " + clause)
    _require(
        '<a id="phase-9-programme-alignment-panel"></a>' in evidence,
        "D-P9-001 evidence panel anchor drifted",
    )
    _require(
        '<a id="phase-9a-opening-panel"></a>' in evidence,
        "D-P9-002 opening panel anchor drifted",
    )
    flat = _semantic_text(evidence)
    for clause in (
        "D-P9-003",
        "keeps all nine initial requirements in four Phase 9A and six "
        "Phase 9B exits",
        "D-P9-004",
        "This decision accepts no S1 definition, package, production output, "
        "risk closure or release",
        "Phase 9B stays Not started",
        "This cycle includes no chair implementation",
        "D-P6-008 stays in full",
        "mandatory before Phase 10 beta acceptance",
        "Beta acceptance is blocked while it remains unmet",
        "The 24 live risks keep their owners, deadlines, treatments and control effectiveness",
        "No risk disposition changes",
        "TERM-R04 remains open",
        "No wider migration-family completion, performance result, production output, release or legacy-path removal is accepted",
        "Project status remains unknown",
    ):
        _require(clause in flat, "Phase 9 split boundary drifted: " + clause)
    split_panel = _semantic_text(direct_section_content(
        evidence, "D-P9-001 terminology and programme alignment panel — 2026-10-03",
    ))
    _require(
        "The previous local candidates f1c06e2 and 3480aea and their "
        "BLOCKED review are failed evidence only. They were not merged. "
        "This decision gives them no retrospective acceptance" in split_panel,
        "D-P9-001 failed-candidate boundary drifted",
    )
    opening = _semantic_text(_section(
        evidence, "D-P9-002 Phase 9A opening panel — 2026-10-03",
    ))
    for clause in (
        "851ef81a7f950c1a5425191e051e9cf7207585b9",
        "938c4de1389c7afc252d4acee9202f464626cbc8",
        "four Phase 9A criteria below stay Pending",
        "independent read-only reviewer checked the opening",
        "all 24 live risks",
        "Proceed with bounded conditions",
        "Open only Phase 9A at 0/4 with all four exits Pending",
        "Keep Phase 9B Not started at 0/6 with all six exits Pending",
        "Keep D-P6-008 Deferred — unmet, TERM-R04 open",
        "private-development output",
        "project status unknown",
        "Accept no product implementation, exit, package, output, "
        "performance result, risk closure, release or legacy removal",
        "next product work needs a separate bounded assignment",
    ):
        _require(clause in opening, "D-P9-002 opening limit drifted: " + clause)
    _require(
        "history/phase-closeouts/PHASE8_CLOSEOUT.md#phase-8-closeout-panel"
        in evidence
        and "gate-decisions.json" in evidence
        and "risks.json" in evidence,
        "Phase 9 holding lost canonical evidence routing",
    )


def _validate_dgov023_qualification(evidence: str) -> None:
    """Bind the exact host proof, restore limit and acceptance exclusions."""
    anchor = '<a id="freecad-1-1-4-coin4-0-10-qualification-panel"></a>'
    _require(
        evidence.count(anchor) == 1,
        "D-GOV-023 qualification panel anchor drifted",
    )
    panel = _semantic_text(_section(
        evidence, "D-GOV-023 exact FreeCAD 1.1.4 host qualification — 2026-10-07",
    ))
    for clause in (
        "linux-x86_64-flatpak-freecad-1.1.4-py3.13.15-qt6.11.2-coin4.0.10",
        "e63d66825c4daf9adb09283488c2bc2ace92ed8b24bcf81666933226ed082fd4",
        "fe192771c0992ad873e6a9ccc6e4f087c76314ce5ced165650cc7ea045a6bbaa",
        "CPython 3.13.15, PySide6/Qt 6.11.2, OpenCASCADE 7.8.1 and SIM Coin 4.0.10",
        "PASS 93/93",
        "PASS 52/52",
        "PASS 19/19",
        "23 isolated sessions",
        "92/93",
        "qualified GUI opened a copied FCStd and checked nine object identities",
        "9d1e4936bef0e483cccb97fc2902e48838e9ce51e6d178e0be172f307e90660e",
        "beb9d13bbb74cf2d8fabecd1ca737473acf3a98bb724323349368b354e9eda0f",
        "The reviewer was distinct from the implementation author",
        "The October 7 drill proves restoration of the October 4 set, not later live changes",
        "separate physical storage is unverified",
        "The new host receives no Phase 6 performance or B0 authority",
        "Phase 9A Open at 0/4 and Phase 9B Not started at 0/6",
        "No S1 definition, physical fit, production/package or rights status",
        "Output remains private-development and project status remains unknown",
    ):
        _require(
            clause in panel,
            "D-GOV-023 qualification panel drifted: " + clause,
        )


def _validate_phase7_opening(evidence: str) -> None:
    """Bind the opening quote and first assignment to bounded authority."""
    panel = _section(evidence, "Phase 7 opening panel")
    opening = _load_json(PHASE7_DECISIONS_PATH)["decisions"][1]
    _require(
        '<a id="phase-7-opening-panel"></a>\n\n'
        '## Phase 7 opening panel' in evidence
        and _blockquote_paragraphs(panel)
        == [_semantic_text(opening["authority"])],
        "D-P7-001 exact owner instruction drifted or was relocated",
    )
    flat = _semantic_text(panel)
    for clause in (
        "main_circle_centre and its necessary pure helper calculation",
        "must route the B16 Generate/Replace caller",
        "Before product implementation, integrate the exact-green opening "
        "alignment",
        "Before product implementation, synchronise clean protected main",
        "Preserve 0/4 and all four criteria",
        "Preserve the frozen Phase 3 three-function contract and development "
        "comparison route",
        "Give this task no D-P6-008 acceptance credit",
        "Stop the product task for a wider caller closure, changed railway "
        "semantics, or an unresolved compatibility decision",
        "Also stop for unavailable mandatory proof or a repair outside "
        "the accepted scope",
        "Do not replace the task with station migration, new state or UI, "
        "a generic routing framework, or a performance investigation",
        "Keep B14 and B15 unchanged. Do not remove a legacy path",
        "later product pull request needs another owner decision for "
        "integration",
    ):
        _require(
            clause in flat,
            "D-P7-001 bounded first assignment drifted: " + clause,
        )


def _validate_dgov019_qualification(evidence: str) -> None:
    """Bind the exact functional host qualification and its exclusions."""
    heading = "D-GOV-019 qualification panel for the current FreeCAD stack"
    panel = _section(evidence, heading)
    record = _load_json(PHASE7_DECISIONS_PATH)["decisions"][2]
    _require(
        '<a id="freecad-1-1-3-py31315-qt6112-qualification-panel"></a>'
        in evidence
        and _blockquote_paragraphs(panel)
        == [_semantic_text(record["authority"])],
        "D-GOV-019 exact owner instruction drifted or was relocated",
    )
    flat = _semantic_text(panel)
    for clause in (
        "980402adf2e3021739594f34eb1df7af6e4402db",
        "linux-x86_64-flatpak-freecad-1.1.3-py3.13.15-qt6.11.2",
        "e6bcddd5025c49f8b47122b4172dc09f9afeff64fdb1cab83214b7de3e28f121",
        "c8bae9a419fcddf1f40c046b064be3b8b98144734b1828428f6a2a944312dd29",
        "fe192771c0992ad873e6a9ccc6e4f087c76314ce5ced165650cc7ea045a6bbaa",
        "4da4797cdce707e1db7bc25720ac5e1f56818c087621f3737ea5482b0ed53c18",
        "CPython 3.13.15",
        "PySide6/Qt 6.11.2",
        "OpenCASCADE 7.8.1",
        "SIM Coin 4.0.8",
        "runtime guard does not report the Flatpak app or runtime commits",
        "No user FreeCAD deployment duplicates the system app",
        "No mask or hold for the app or runtime is present",
        "project did not change the unrelated NVIDIA pins",
        "source fixture SHA-256 stayed "
        "0a655275f30aa75c6c5de61e99ca675a832870fe705bfa3b8b448ef38002ab8c",
        "Unsupported, future, conflicting, corrupt and exact change-back cases",
        "3b0641cdfa0c97389daa17b4541772a5883d5e04c0479b4287b787476e28b0a2",
        "051f84d1fc03c9a96660faeb5cffabc7d2954fba5c7c2d96ba993de3a121bb06",
        "a4231dc47b0999b113cb2491be440f5065813d12af6a9336018acd8fbe19ccac",
        "temporary profile status did not start with qualified",
        "assessment did not repeat the command",
        "prefetch for the earlier stack stays cached only",
        "qualification cycle did not change the platform-transition candidate "
        "or run B0",
        "repair accounting stays 2/2",
        "adds functional compatibility only",
        "does not add this profile to the three profiles",
        "D-P6-008 stays in full",
        "Phase 7 stays Open at 0/4 with all four exits Pending",
        "Output stays private-development",
        "project status stays unknown",
        "no risk disposition changes",
        "sole Documentation Review",
        "separate independent qualification reviewer",
    ):
        _require(
            clause in flat,
            "D-GOV-019 qualification boundary drifted: " + clause,
        )


def _validate_dp7_002_acceptance(evidence: str) -> None:
    """Bind Exit 4 admission to the exact owner decision and conditions."""
    heading = "Phase 7 Exit 4 admission panel — 2026-09-27"
    panel = _section(evidence, heading)
    record = _load_json(PHASE7_DECISIONS_PATH)["decisions"][3]
    _require(
        '<a id="phase-7-exit-4-admission-panel"></a>' in evidence
        and _blockquote_paragraphs(panel)
        == [
            _semantic_text(paragraph)
            for paragraph in str(record["authority"]).split("\n\n")
        ],
        "D-P7-002 exact owner instruction drifted or was relocated",
    )
    flat = _semantic_text(panel)
    for clause in (
        "2aaa0d0cd860a0256abc92e4e1e24c6f218899ee",
        "ac831721b56064a27485737197e580b7f4294897",
        "/root/dp7_002_independent_risk",
        "Proceed with bounded conditions",
        "product composition stays modular-only",
        "development-only comparison oracle keeps the dual-route comparison",
        "inherited B15 GUI host stays a temporary compatibility path",
        "Phase 10 integration owner must remove that host",
        "named Phase 7–9 evidence",
        "no later than the beta gate",
        "B14 and B15 keep their accepted hashes",
        "PR-10 stays Open/Partial",
        "PR-18 stays Open/Effective for current scope",
        "Every per-family analytical, GUI, exact-output, performance, "
        "comparison and retirement condition stays in full",
        "Future dual paths and unowned patches get no acceptance",
        "D-P6-008 stays Deferred — unmet",
        "Output stays private-development",
        "project status stays unknown",
    ):
        _require(
            clause in flat,
            "D-P7-002 bounded condition drifted: " + clause,
        )


def _validate_dp7_003_acceptance(evidence: str) -> None:
    """Bind Exit 2 admission to the exact owner decision and conditions."""
    heading = "Phase 7 Exit 2 admission panel — 2026-09-27"
    panel = _section(evidence, heading)
    record = _load_json(PHASE7_DECISIONS_PATH)["decisions"][4]
    _require(
        '<a id="phase-7-exit-2-admission-panel"></a>' in evidence
        and _blockquote_paragraphs(panel)
        == [
            _semantic_text(paragraph)
            for paragraph in str(record["authority"]).split("\n\n")
        ],
        "D-P7-003 exact owner instruction drifted or was relocated",
    )
    flat = _semantic_text(panel)
    for clause in (
        "b03f0ac82e2f6096f54f55ba3ce11983d643f6bb",
        "dca04042acec432cc33bc41b0a5773fe955bab4c",
        "/root/phase7_exit2_admission_audit",
        "Proceed with bounded conditions",
        "51dc8cc1b3803b870649cb6292fbb1ae6bfbd5dc10733c1e5611892cdaa4e088",
        "3ac26e395a8d4eacb1ae6108c12986932fbce94bb2f8d398ee0ec80c0706a848",
        "2aaa0d0cd860a0256abc92e4e1e24c6f218899ee",
        "ac831721b56064a27485737197e580b7f4294897",
        "schema 16, 25 selected functions and 40 caller identities",
        "geometry, station mapping, identities, sequence and metadata",
        "All 15 related Phase 7 tests with the qualified host profile",
        "station values, platform inputs, object identities, shapes, dimensions, persistence and history",
        "Each subsequent Phase 7 product change must have applicable evidence of equal results before integration",
        "This decision gives no acceptance to a subsequent product change",
        "PR-10 stays Open/Partial",
        "PR-18 stays Open/Effective for current scope",
        "D-P6-008 stays Deferred — unmet",
        "Applicable test results are necessary before this decision can accept stored state or export bytes",
        "No risk disposition changes",
        "Output stays private-development",
        "project status stays unknown",
    ):
        _require(
            clause in flat,
            "D-P7-003 bounded condition drifted: " + clause,
        )


def _validate_dp7_004_acceptance(evidence: str) -> None:
    """Bind Exit 3 admission to the exact owner decision and conditions."""
    heading = "Phase 7 Exit 3 admission panel — 2026-09-27"
    panel = _section(evidence, heading)
    record = _load_json(PHASE7_DECISIONS_PATH)["decisions"][5]
    _require(
        '<a id="phase-7-exit-3-admission-panel"></a>' in evidence
        and _blockquote_paragraphs(panel)
        == [
            _semantic_text(paragraph)
            for paragraph in str(record["authority"]).split("\n\n")
        ],
        "D-P7-004 exact owner instruction drifted or was relocated",
    )
    flat = _semantic_text(panel)
    selected_scope = "schema 16, 25 selected functions and 40 caller identities"
    _require(
        flat.count(selected_scope) == 2,
        "D-P7-004 bounded condition drifted: " + selected_scope,
    )
    for clause in (
        "c5a29e817ddc81588378eb419617fff39b3ef0cf",
        "03117e102e8a8b38dac4163e3a3932a2c2273e3d",
        "/root/phase7_exit3_20260927_audit",
        "ADMISSION_READY",
        "2aaa0d0cd860a0256abc92e4e1e24c6f218899ee",
        "ac831721b56064a27485737197e580b7f4294897",
        selected_scope,
        "alignment, station, straight route, handedness, platform and "
        "multiple-track calculation family",
        "PRs #88 and #89 changed governance only",
        "All 25 API functions are identities from "
        "tracktemplate.domain.alignment",
        "0da53a6ce2113e4fc3b256c5d5e5c20d0e0595154a0e1993b81d4a70dcc41958",
        "be7d9396bbbd39cb4e01e8ff21eebc29247fb6eb",
        "import statements name only bisect, math and dataclass from "
        "dataclasses",
        "module imports no FreeCAD, Qt, compatibility, bridge or adapter "
        "module",
        "compatibility and host routes select Core functions through the "
        "public API",
        "domain module does not import those routes",
        "retained adapters do not create a reverse adapter import",
        "All 15 related Phase 7 tests with the qualified host profile",
        "Phase 3 route test and the complete transition validation profile",
        "tests in standalone Python block FreeCAD and Qt imports",
        "independent source-and-test reviews have PASS results",
        "This decision accepts Exit 3 only for the product work in PR #87 "
        "and previous Phase 7 product pull requests",
        "Each subsequent Phase 7 product change must have applicable "
        "evidence of dependency direction and equivalent results before "
        "integration",
        "This decision gives no acceptance to a subsequent product change",
        "51dc8cc1b3803b870649cb6292fbb1ae6bfbd5dc10733c1e5611892cdaa4e088",
        "3ac26e395a8d4eacb1ae6108c12986932fbce94bb2f8d398ee0ec80c0706a848",
        "every adapter and caller condition, and all removal gates stay in "
        "full",
        "PR-10 stays Open/Partial",
        "PR-18 stays Open/Effective for current scope",
        "D-P6-008 stays Deferred — unmet",
        "No risk disposition changes",
        "Exit 1 stays Pending",
        "Output stays private-development",
        "project status stays unknown",
    ):
        _require(
            clause in flat,
            "D-P7-004 bounded condition drifted: " + clause,
        )


def _validate_dp7_005_acceptance(evidence: str) -> None:
    """Bind Exit 1 admission to the exact owner decision and proof limits."""
    heading = "Phase 7 Exit 1 admission panel — 2026-09-27"
    panel = _section(evidence, heading)
    record = _load_json(PHASE7_DECISIONS_PATH)["decisions"][6]
    _require(
        '<a id="phase-7-exit-1-admission-panel"></a>' in evidence
        and _blockquote_paragraphs(panel)
        == [
            _semantic_text(paragraph)
            for paragraph in str(record["authority"]).split("\n")
        ],
        "D-P7-005 exact owner instruction drifted or was relocated",
    )
    flat = _semantic_text(panel)
    for clause in (
        "aae7f5f3388ef1abaa1ef673988a1d5c992f0cfc",
        "f1bcbce0f6099c8dd20ec90e8150318288a21844",
        "/root/exit1_lifecycle_evidence",
        "/root/exit1_export_evidence",
        "Proceed with bounded conditions",
        EXPECTED_PHASE7_EXIT_CONDITIONS[0],
        "tracktemplate.api.run_core_layout_export through an explicit adapter",
        "71 qualified cases and paired GUI proof have PASS results",
        "17/17 PASS",
        "zero differences after permitted normalisation",
        "selected plain-line export journey",
        "does not prove all prepared plans or platform arrangements",
        "Raw output files are not all byte-identical",
        "D-P7-003 and D-P7-004 decisions retain their accepted scope through PR #87",
        "PR #91 has its own applicable equivalence and dependency evidence",
        "PR-10 stays Open/Partial and PR-18 stays Open/Effective for current scope",
        "D-P6-008 keep the deferred, unmet performance obligation",
        "mandatory pre-Phase-10-beta gate",
        "B14/B15 comparison identities remain frozen",
        "inherited B15 host and development-only comparison oracle remain",
        "Every adapter and caller condition and every removal gate remain in force",
        "No legacy path is removed",
        "Output stays private-development and project status stays unknown",
        "accepts no wider migration-family completion, performance result, production output or release state",
        "Phase 7 reaches 4/4 but remains Open",
        "separate owner decision is necessary to close it or open Phase 8",
    ):
        _require(
            clause in flat,
            "D-P7-005 bounded condition drifted: " + clause,
        )


def _validate_decisions(plan: str) -> None:
    current_document = _load_json(PHASE6_DECISIONS_PATH)
    document = _load_json(PHASE5_DECISIONS_PATH)
    phase4_document = _load_json(PHASE4_DECISIONS_PATH)
    expected_document_fields = {
        "schema_version",
        "current_phase",
        "updated_on",
        "decisions",
    }
    _require(
        set(current_document) == expected_document_fields,
        "current decision-register fields changed",
    )
    _require(
        current_document["schema_version"] == 1,
        "unsupported current decision schema",
    )
    _require(
        current_document["current_phase"] == 6
        and current_document["updated_on"] == "2026-09-05",
        "current decision register is not for Phase 6",
    )
    _require(
        set(document) == expected_document_fields,
        "frozen Phase 5 decision-register fields changed",
    )
    _require(
        document["schema_version"] == 1
        and document["current_phase"] == 5
        and document["updated_on"] == "2026-08-01",
        "frozen decision register is not the Phase 5 closeout state",
    )
    _require(
        set(phase4_document) == expected_document_fields,
        "frozen Phase 4 decision-register fields changed",
    )
    _require(
        phase4_document["schema_version"] == 1
        and phase4_document["current_phase"] == 4,
        "frozen decision register is not for Phase 4",
    )
    expected_fields = {
        "id",
        "decided_on",
        "status",
        "decision",
        "authority",
        "exclusions",
        "evidence",
        "panel_required_under_current_policy",
        "panel_record",
    }
    phase6_records = current_document["decisions"]
    _require(
        isinstance(phase6_records, list)
        and len(phase6_records) == len(EXPECTED_PHASE6_DECISION_IDS)
        and all(isinstance(record, dict) for record in phase6_records),
        "current decision register has an unexpected record count or shape",
    )
    phase6_by_id: dict[str, dict[str, object]] = {}
    for record in phase6_records:
        _require(set(record) == expected_fields, "current decision fields changed")
        decision_id = record["id"]
        _require(
            isinstance(decision_id, str) and decision_id not in phase6_by_id,
            "duplicate current decision ID",
        )
        _require(
            record["status"] == "Accepted"
            and record["panel_required_under_current_policy"] is True,
            "current Level 3 decision status or panel requirement drifted",
        )
        panel_record = str(record["panel_record"])
        panel_path_text, separator, panel_anchor = panel_record.partition("#")
        panel_path = ROOT / panel_path_text
        _require(panel_path.is_file(), "current panel record path is missing")
        _require(
            separator and 'id="{}"'.format(panel_anchor) in _read(panel_path),
            "current panel record anchor is missing",
        )
        _require(
            record["evidence"] == panel_record,
            "current decision evidence does not match its panel",
        )
        phase6_by_id[decision_id] = record
    _require(
        set(phase6_by_id) == EXPECTED_PHASE6_DECISION_IDS,
        "current decision IDs drifted",
    )

    for decision_id, expected in EXPECTED_PHASE6_DECISIONS.items():
        (
            expected_date,
            expected_decision,
            expected_panel_record,
            expected_authority_sha256,
            expected_exclusions_sha256,
        ) = expected
        record = phase6_by_id[decision_id]
        _require(
            record["decided_on"] == expected_date,
            decision_id + " decision date drifted",
        )
        _require(
            record["decision"] == expected_decision,
            decision_id + " decision wording drifted",
        )
        _require(
            record["evidence"] == expected_panel_record
            and record["panel_record"] == expected_panel_record,
            decision_id + " evidence or panel routing drifted",
        )
        for field in ("authority", "exclusions"):
            value = record[field]
            _require(
                isinstance(value, str) and bool(value.strip()),
                decision_id + " lacks " + field,
            )
            expected_digest = (
                expected_authority_sha256
                if field == "authority"
                else expected_exclusions_sha256
            )
            actual_digest = hashlib.sha256(
                value.encode("utf-8")
            ).hexdigest()
            _require(
                actual_digest == expected_digest,
                decision_id + " " + field + " digest drifted",
            )

    _validate_phase7_decision_carryforward(
        _load_json(PHASE7_DECISIONS_PATH), phase6_by_id,
    )
    _validate_phase8_decision_opening(
        _load_json(PHASE8_DECISIONS_PATH), phase6_by_id,
    )
    _validate_phase9_decision_holding(
        _load_json(PHASE9A_DECISIONS_PATH), phase6_by_id,
    )

    _require(
        EXPECTED_STE_LIFECYCLE_PLAN_ROW in _section(plan, "Owner decisions"),
        "project-plan D-GOV-015 decision row drifted",
    )
    _require(
        EXPECTED_TDMP_PLAN_ROW in _section(plan, "Owner decisions"),
        "project-plan D-GOV-017 decision row drifted",
    )
    current_records = document["decisions"]
    _require(
        isinstance(current_records, list),
        "Phase 5 decisions must be a list",
    )
    _require(
        len(current_records) == len(EXPECTED_PHASE5_DECISION_IDS)
        and all(isinstance(record, dict) for record in current_records),
        "Phase 5 decision register has an unexpected record count or shape",
    )
    current_by_id: dict[str, dict[str, object]] = {}
    for current_record in current_records:
        _require(
            set(current_record) == expected_fields,
            "current decision fields changed",
        )
        decision_id = current_record["id"]
        _require(
            isinstance(decision_id, str)
            and decision_id not in current_by_id,
            "duplicate current decision ID",
        )
        _require(
            current_record["status"] == "Accepted",
            "unaccepted current decision",
        )
        _require(
            re.fullmatch(
                r"\d{4}-\d{2}-\d{2}",
                str(current_record["decided_on"]),
            )
            is not None,
            "current decision date is not ISO formatted",
        )
        _require(
            current_record["panel_required_under_current_policy"] is True,
            "Phase 5 Level 3 decision lost its panel requirement",
        )
        for field in ("decision", "authority", "exclusions", "evidence"):
            _require(
                isinstance(current_record[field], str)
                and bool(current_record[field].strip()),
                "{} lacks {}".format(decision_id, field),
            )
        current_evidence_path = (
            ROOT / str(current_record["evidence"]).split("#", 1)[0]
        )
        _require(
            current_evidence_path.is_file(),
            "Phase 5 decision evidence path is missing",
        )
        _require(
            str(current_record["evidence"]).startswith(
                "reference/history/phase-closeouts/PHASE5_CLOSEOUT.md#"
            ),
            "Phase 5 decision does not route to its frozen closeout",
        )
        panel_path_text, separator, panel_anchor = str(
            current_record["panel_record"]
        ).partition("#")
        panel_path = ROOT / panel_path_text
        _require(panel_path.is_file(), "current panel record path is missing")
        _require(
            separator
            and 'id="{}"'.format(panel_anchor) in _read(panel_path),
            "current panel record anchor is missing",
        )
        current_by_id[decision_id] = current_record

    _require(
        set(current_by_id) == EXPECTED_PHASE5_DECISION_IDS,
        "Phase 5 decision IDs drifted",
    )
    opening_record = current_by_id["D-P5-001"]
    _require(
        "Phase 5 is open at 0/4" in str(opening_record["authority"])
        and "No renderer or exit is accepted"
        in str(opening_record["exclusions"]),
        "Phase 5 opening authority or exclusions drifted",
    )
    continuation_record = current_by_id["D-GOV-004"]
    _require(
        continuation_record["decision"] == EXPECTED_CONTINUATION_DECISION
        and continuation_record["authority"]
        == EXPECTED_CONTINUATION_AUTHORITY
        and continuation_record["exclusions"]
        == EXPECTED_CONTINUATION_EXCLUSIONS,
        "D-GOV-004 continuation authority or exclusions drifted",
    )
    renderer_record = current_by_id["D-P5-002"]
    _require(
        renderer_record["decision"]
        == (
            "Accept Coin and the demonstrated B16 Entry/Exit "
            "transition-editing behaviour."
        )
        and "0f437f9de8c81f773a50e4b03c1ad6efd8a34169"
        in str(renderer_record["authority"])
        and "All four exact Phase 5 exits are evidenced"
        in str(renderer_record["authority"])
        and "pending a separate closeout decision"
        in str(renderer_record["authority"])
        and "No automatic Addon startup"
        in str(renderer_record["exclusions"])
        and "Phase 5 closeout or Phase 6 opening"
        in str(renderer_record["exclusions"])
        and "Reopen this decision and PR-14"
        in str(renderer_record["exclusions"]),
        "D-P5-002 renderer authority or exclusions drifted",
    )
    closeout_record = current_by_id["D-P5-003"]
    _require(
        closeout_record["decision"] == "Close Phase 5."
        and "Phase 5 is closed at 4/4"
        in str(closeout_record["authority"])
        and "fixed-path Phase 6 administrative holding records are "
        "established at 0/5, "
        "Not started, unopened and unauthorised"
        in str(closeout_record["authority"])
        and "non-overwriting independent backup"
        in str(closeout_record["authority"])
        and "Phase 6 is not opened"
        in str(closeout_record["exclusions"])
        and "D-P5-002 and retired PR-14 reopen trigger"
        in str(closeout_record["exclusions"])
        and "does not authorise publication or merge"
        in str(closeout_record["exclusions"]),
        "D-P5-003 closeout authority or exclusions drifted",
    )

    records = phase4_document["decisions"]
    _require(isinstance(records, list), "decisions must be a list")
    by_id: dict[str, dict[str, object]] = {}
    for record in records:
        _require(isinstance(record, dict), "each decision must be an object")
        _require(set(record) == expected_fields, "decision fields changed")
        decision_id = record["id"]
        _require(
            isinstance(decision_id, str) and decision_id not in by_id,
            "duplicate decision ID",
        )
        _require(
            record["status"] == "Accepted",
            "unaccepted decision in frozen Phase 4 register",
        )
        _require(
            re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(record["decided_on"])) is not None,
            "decision date is not ISO formatted",
        )
        for field in ("decision", "authority", "exclusions", "evidence"):
            _require(
                isinstance(record[field], str) and bool(record[field].strip()),
                "{} lacks {}".format(decision_id, field),
            )
        evidence_path = ROOT / str(record["evidence"]).split("#", 1)[0]
        _require(evidence_path.is_file(), "decision evidence path is missing")
        panel_required = record["panel_required_under_current_policy"]
        _require(isinstance(panel_required, bool), "panel requirement must be boolean")
        if panel_required:
            _require(
                isinstance(record["panel_record"], str)
                and bool(record["panel_record"].strip()),
                "required panel record is missing",
            )
        panel_record = record["panel_record"]
        if isinstance(panel_record, str):
            panel_path_text, separator, anchor = panel_record.partition("#")
            panel_path = ROOT / panel_path_text
            _require(panel_path.is_file(), "panel record path is missing")
            if separator:
                _require(
                    'id="{}"'.format(anchor) in _read(panel_path),
                    "panel record anchor is missing",
                )
        by_id[decision_id] = record

    _require(
        set(by_id) == EXPECTED_PHASE4_DECISION_IDS,
        "Phase 4 decision IDs drifted",
    )
    _require(
        by_id["D-P4-005"]["panel_required_under_current_policy"] is True,
        "supported-migration decision lost its panel requirement",
    )
    _require(
        by_id["D-GOV-002"]["panel_required_under_current_policy"] is True,
        "three-level governance decision lost its panel requirement",
    )
    _require(
        by_id["D-GOV-003"]["panel_required_under_current_policy"] is True,
        "CI enforcement decision lost its panel requirement",
    )
    _require(
        by_id["D-P4-007"]["panel_required_under_current_policy"] is True,
        "bounded Phase 4 resumption lost its panel requirement",
    )
    _require(
        by_id["D-P4-008"]["panel_required_under_current_policy"] is True,
        "Phase 4 exit-ownership transfer lost its panel requirement",
    )
    _require(
        "6/6 evidenced" in str(by_id["D-P4-008"]["authority"])
        and "not closed" in str(by_id["D-P4-008"]["exclusions"]),
        "Phase 4 exit transfer lost its closeout boundary",
    )
    _require(
        by_id["D-P4-009"]["panel_required_under_current_policy"] is True,
        "Phase 4 closeout lost its panel requirement",
    )
    _require(
        "Phase 4 is complete" in str(by_id["D-P4-009"]["authority"])
        and "Phase 5 remains 0/4 and Not started"
        in str(by_id["D-P4-009"]["exclusions"]),
        "Phase 4 closeout lost its later-phase boundary",
    )
    _require(
        by_id["D-P4-003"]["panel_required_under_current_policy"] is False,
        "development-only route retirement became a Level 3 gate",
    )
    decision_section = _section(plan, "Owner decisions")
    decision_flat = " ".join(decision_section.split())
    _require(
        "history/phase-closeouts/PHASE4_GATE_DECISIONS.json"
        in decision_section,
        "Phase 4 decision summary does not route to the frozen register",
    )
    _require(
        "history/phase-closeouts/PHASE5_GATE_DECISIONS.json"
        in decision_section
        and "registers own their historical decisions below" in decision_flat,
        "the frozen Phase 5 decision-register ownership is missing",
    )
    _require(
        "decision register" in decision_flat
        and "history/phase-closeouts/PHASE6_GATE_DECISIONS.json"
        in decision_section
        and "history/phase-closeouts/PHASE7_GATE_DECISIONS.json"
        in decision_section
        and "history/phase-closeouts/PHASE8_GATE_DECISIONS.json"
        in decision_section
        and "current decision register" in decision_flat
        and "contains the full text of D-P6-008. It also contains decisions "
        "D-P9-010 to D-P9-022, D-P9-030 to D-P9-033 and D-P9-036 to D-P9-041. "
        "It contains decisions D-GOV-024 to D-GOV-026 and D-GOV-028 to D-GOV-033. "
        "It contains decisions D-P10-001, D-P10-002, and D-P10-003. "
        "It also contains decisions D-P10-004 to D-P10-012. It also contains D-P11-001 to D-P11-003."
        in decision_flat,
        "Phase 7 closeout or current decision-register ownership is missing",
    )
    plan_ids = set(
        re.findall(
            r"^\| (D-[A-Z0-9-]+|TT-DOC-\d{3}) \|",
            decision_section,
            re.MULTILINE,
        )
    )
    _require(
        plan_ids
        == set(by_id)
        | EXPECTED_PHASE5_DECISION_IDS
        | EXPECTED_PHASE6_DECISION_IDS
        | {"D-P7-001", "D-GOV-019", "D-P7-002", "D-P7-003", "D-P7-004", "D-P7-005", "D-P7-006", "D-P8-001", "D-GOV-020", "D-GOV-021", "D-GOV-022", "D-P8-002", "D-P8-003", "D-P8-004", "D-P8-005", "D-P8-006"}
        | {"D-P9-001", "D-P9-002", "D-P9-003", "D-P9-004",
           "D-P9-005", "D-P9-006", "D-P9-007", "D-P9-008", "D-P9-009",
           "D-P9-010", "D-P9-011", "D-P9-012", "D-P9-013", "D-P9-014", "D-P9-015", "D-P9-016", "D-P9-017", "D-P9-018", "D-P9-019", "D-P9-020",
           "D-P9-021", "D-P9-022", "D-P9-030", "D-P9-031", "D-P9-032",
           "D-P9-033", "D-P9-036", "D-P9-037", "D-P9-038", "D-P9-039", "D-P9-040",
           "D-P9-041", "D-P10-001", "D-P10-002", "D-P10-003", "D-P10-004",
           "D-P10-005", "D-P10-006", "D-P10-007", "D-P10-008", "D-P10-009",
           "D-P10-010", "D-P10-011", "D-P10-012", "D-GOV-023",
           "D-GOV-024", "D-GOV-025", "D-GOV-026", "D-GOV-028", "D-GOV-029", "D-GOV-030",
           "D-GOV-031", "D-GOV-032", "D-GOV-033", "D-P11-001", "D-P11-002",
           "D-P11-003"},
        "project-plan decisions differ from the current and frozen registers",
    )


def _validate_product_vision(vision: str) -> None:
    """Validate Product Vision meaning in the sections that own each clause."""
    required_vision_headings = {
        "Product definition",
        "Vision and execution authority",
        "Canonical and derived authority",
        "Normal design experience",
        "On-demand exact geometry and production",
        "Product horizons",
        "Migration completion",
        "Present-programme non-goals",
        "Product acceptance journey",
    }
    vision_headings = set(re.findall(r"^## (.+)$", vision, re.MULTILINE))
    _require(
        required_vision_headings <= vision_headings,
        "Product Vision lacks required governing sections",
    )

    preamble = _document_preamble(vision, "TrackTemplate Product Vision")
    authority_paragraph = _require_paragraph(
        preamble,
        (
            "This document says what TrackTemplate is and what the current "
            "programme is trying to establish. ARCHITECTURE.md owns the "
            "technical invariants, PROJECT_PLAN.md owns live phase and exit "
            "status, and CAPABILITY_MATRIX.md records bounded repository "
            "evidence. Product vision directs work; it does not independently "
            "authorise a feature, phase exit, migration family, output clearance "
            "or release."
        ),
        "Product Vision lost its local direction-without-authority clause",
    )
    _require_links(
        authority_paragraph,
        (
            ("ARCHITECTURE.md", "ARCHITECTURE.md"),
            ("PROJECT_PLAN.md", "PROJECT_PLAN.md"),
            ("CAPABILITY_MATRIX.md", "CAPABILITY_MATRIX.md"),
        ),
        "Product Vision authority links or destinations drifted",
    )

    definition = direct_section_content(vision, "Product definition")
    _require_paragraph(
        definition,
        (
            "Templot is the closest product analogy because both products centre "
            "on parametric model-railway templates rather than generic drawing "
            "primitives. The analogy communicates the intended railway breadth "
            "and template-led way of working. It does not claim file-format "
            "compatibility, identical interaction, shared implementation, "
            "transferred rights or feature parity at the current repository state."
        ),
        "Product Vision lost its bounded Templot analogy",
    )
    _require_paragraph(
        definition,
        (
            "TrackTemplate's distinction is that FreeCAD is the host product "
            "boundary. The normal result is an installable TrackTemplate Workbench "
            "backed by the modular tracktemplate package, FreeCAD documents and "
            "transactions, FreeCAD-native selection and task-panel workflows, and "
            "explicit use of FreeCAD/OpenCASCADE where exact geometry is required. "
            "The accepted legacy macro remains comparison and migration evidence; "
            "it must not be a runtime dependency of the completed Addon."
        ),
        "Product Vision lost its FreeCAD-native migration boundary",
    )

    authority = direct_section_content(
        vision,
        "Vision and execution authority",
    )
    _require(
        _numbered_items(authority)
        == [
            (1, "this canonical product vision;"),
            (2, "accepted architectural invariants;"),
            (3, "the current authorised programme;"),
            (4, "the active phase and its exact exit criteria;"),
            (5, "current risks, findings and repository evidence;"),
            (6, "one selected bounded work item;"),
            (7, "one explicit delegated assignment; and"),
            (8, "independent evidence and acceptance."),
        ],
        "Product Vision authority hierarchy or ordering drifted",
    )
    _require_paragraph(
        authority,
        (
            "Every agent assignment must support a bounded work item that closes "
            "an evidenced finding or advances an active exit criterion, advances "
            "the current authorised programme and thereby helps establish this "
            "vision. A later horizon may inform an extension point, but it cannot "
            "authorise present implementation."
        ),
        "Product Vision lost its assignment trace or future-authority polarity",
    )

    current_programme = direct_section_content(
        vision,
        "Current programme: TrackTemplate Core migration",
        level=3,
    )
    _require_paragraph(
        current_programme,
        (
            "The current programme faithfully converts the accepted legacy macro "
            "into a modular, tested, maintainable, installable and operational "
            "FreeCAD Addon. It preserves accepted behaviour, geometry, workflows, "
            "persistence and production outputs while moving authority into the "
            "modular package."
        ),
        "Product Vision lost its current Core-migration clause",
    )
    future_programme = direct_section_content(
        vision,
        "Subsequent programme: TrackTemplate Layout Editor",
        level=3,
    )
    _require_paragraph(
        future_programme,
        (
            "These capabilities are future until separately authorised. Recording "
            "their direction does not add an implementation task or alter a "
            "current exit."
        ),
        "Product Vision lost its future Layout Editor non-authority clause",
    )
    _require(
        vision.index("### Current programme: TrackTemplate Core migration")
        < vision.index("### Subsequent programme: TrackTemplate Layout Editor")
        < vision.index("## Migration completion"),
        "Product Vision current/future programme ordering drifted",
    )
    migration = direct_section_content(vision, "Migration completion")
    _require_paragraph(
        migration,
        (
            "Completion of one phase or one capability family is not "
            "macro-migration completion. Layout Editor features are not "
            "prerequisites for Core migration."
        ),
        "Product Vision lost its migration-completion boundary",
    )


def _validate_exit4_sequence_deferral(
    architecture: str,
    modularisation: str,
) -> None:
    """Keep the bounded closure separate from the migration and retirement controls."""
    _require(
        "8. **Migration is incremental.** The existing implementation remains "
        "the comparison path until each replacement proves output equivalence "
        "and a measured resource improvement." in architecture,
        "D-P6-008 changed architecture invariant 8",
    )
    sequence_section = direct_section_content(architecture, "Migration sequence")
    sequence = _semantic_text(sequence_section)
    for clause in (
        "expand only after correctness and performance checks pass for the "
        "previous slice",
        "D-P6-008 gave an exception to step 6 for the bounded Entry/Exit edit",
        "D-P10-009 gives acceptance for the measured time of this edit",
        "The D-P6-008 improvement condition for this edit is no longer necessary "
        "before beta acceptance",
        "Keep the usual correctness and performance checks for each slice",
        "Invariant 8 and the legacy-retirement conditions stay in effect",
        "Use one owner decision to complete a phase and a different decision "
        "to start the next phase",
    ):
        _require(
            clause in sequence,
            "D-P6-008 architecture sequence exception drifted: " + clause,
        )
    _require_links(
        sequence_section,
        (("PROJECT_PLAN.md", "PROJECT_PLAN.md"),
         ("current/PHASE_EVIDENCE.md", "current/PHASE_EVIDENCE.md"),
         ("PRODUCT_VISION.md", "PRODUCT_VISION.md"),
         ("D-P6-008", "history/phase-closeouts/PHASE6_CLOSEOUT.md"
          "#phase-6-exit-4-deferral-panel"),
         ("D-P10-009", f"current/PHASE_EVIDENCE.md#{DP10_009_ANCHOR}")),
        "D-P6-008 architecture sequence exception drifted: closure route",
    )
    stage_section = direct_section_content(
        modularisation, "Stage M4: deferred geometry seam", level=3,
    )
    stage = _semantic_text(stage_section)
    for clause in (
        "Exit condition: the architecture produces a measured resource "
        "improvement without hiding cost or reducing validation",
        "D-P6-008 gave an exception to the sequence for the bounded Entry/Exit edit",
        "D-P10-009 gives acceptance for the measured time of this edit",
        "The D-P6-008 improvement condition for this edit is no longer necessary "
        "before beta acceptance",
        "gives the checks for each slice and the legacy-retirement conditions",
        "The exit condition for Stage M4 stays in effect. Implementation of Stage M5 "
        "requires a different owner decision",
    ):
        _require(
            clause in stage,
            "D-P6-008 Stage M4 sequence exception drifted: " + clause,
        )
    _require_links(
        stage_section,
        (("PERFORMANCE_SOP.md", "PERFORMANCE_SOP.md"),
         ("D-P6-008", "history/phase-closeouts/PHASE6_CLOSEOUT.md"
          "#phase-6-exit-4-deferral-panel"),
         ("D-P10-009", f"current/PHASE_EVIDENCE.md#{DP10_009_ANCHOR}"),
         ("architecture", "ARCHITECTURE.md#migration-sequence")),
        "D-P6-008 Stage M4 sequence exception drifted: closure route",
    )


def _validate_architecture_direction(architecture: str) -> None:
    """Validate each D-GOV-005 clause as one structured architecture record."""
    section = direct_section_content(
        architecture,
        "Accepted Level 3 product-direction decisions",
    )
    _require_paragraph(
        section,
        (
            "D-GOV-005 records the following architectural clauses. They govern "
            "direction; their acceptance does not claim that a shared renderer, "
            "wider exact geometry, another migrated family or a future Layout "
            "Editor capability is implemented."
        ),
        "architecture lost its direction-not-delivery clause",
    )
    expected_rows = {
        "D-GOV-005-A — canonical authority": (
            "Versioned railway intent, identities, topology, analysis decisions, "
            "production intent and accepted definitions are canonical. Coin nodes, "
            "ViewProvider state, transient/generated Part geometry, caches, previews, "
            "exports, reports and manifests are derived and replaceable.",
            "Existing schemas and accepted family boundaries are unchanged.",
        ),
        "D-GOV-005-B — presentation pipeline": (
            "Canonical state feeds railway geometry and analysis, then an immutable "
            "presentation snapshot, then a batched Coin representation.",
            "The accepted B16 Entry/Exit scene remains the only demonstrated slice; "
            "no shared renderer is claimed.",
        ),
        "D-GOV-005-C — normal editing view": (
            "Routine editing is fast Coin-based 2D or pseudo-2D with rails and "
            "sleepers/timbers, construction information and optional chair, analysis "
            "and warning layers, without a Part dependency.",
            "The current centreline fixture does not yet implement the complete "
            "normal view.",
        ),
        "D-GOV-005-D — exact geometry": (
            "Exact geometry is explicit, on demand, derived, safe to delete and "
            "regenerate, and not automatically rebuilt for ordinary selection or "
            "editing.",
            "Accepted transient geometry remains limited to the Phase 6 Entry/Exit "
            "evidence.",
        ),
        "D-GOV-005-E — display modes": (
            "Register only genuinely distinct FreeCAD display modes owned by that "
            "ViewProvider. Detail, construction and analysis choices normally remain "
            "internal layer switches or presets. Invalid restored modes fail closed "
            "or recover through the accepted lifecycle without becoming canonical "
            "state.",
            "No current ViewProvider is replaced and no display-mode migration is "
            "implemented by this decision.",
        ),
        "D-GOV-005-F — presentation performance": (
            "Batch rails, sleeper/timber faces and chair markers; avoid one FreeCAD "
            "object per sleeper/chair and one transform per chair; separate static "
            "geometry from dynamic overlays/labels; do not rebuild the complete scene "
            "graph for selection-only changes.",
            "Numerical budgets and a product-wide renderer remain unaccepted.",
        ),
        "D-GOV-005-G — product horizons": (
            "TrackTemplate Core migration is the current programme; TrackTemplate "
            "Layout Editor is a subsequent programme.",
            "Future extension direction does not alter an active phase or authorise "
            "Layout Editor implementation.",
        ),
    }
    rows = _structured_table_rows(
        section,
        (
            "Clause",
            "Accepted direction",
            "Implementation boundary retained",
        ),
        "architecture D-GOV-005 record",
    )
    _require(
        list(rows) == list(expected_rows),
        "architecture D-GOV-005 clause set or ordering drifted",
    )
    for clause, expected in expected_rows.items():
        expected_cells = [
            _semantic_markdown(cell)
            for cell in (clause, *expected)
        ]
        _require(
            rows.get(clause) == expected_cells,
            "architecture {} semantic record drifted".format(
                clause.split(" — ", 1)[0]
            ),
        )
    recovery_section = direct_section_content(
        architecture,
        "D-P6-003 cross-process recovery authority",
        level=4,
    )
    recovery_semantic = _semantic_text(recovery_section)
    for required_clause in (
        "strict add-only, journal-free monotonic-completion protocol",
        "Recovery authority is constructive, not destructive",
        "unpublished payloads in anonymous, creation-bound descriptors",
        "Before publication, failure is abandoned only by closing those owned "
        "anonymous descriptors",
        "not opened, parsed, modified, deleted or used to permit or block "
        "final-set completion",
        "when exactly one exact regular member exists, preserve it unchanged "
        "and add only its missing exact counterpart",
        "on a mismatch, symbolic link, non-regular member, collision, replay, "
        "substitution, inconsistency or ambiguous observation, fail closed "
        "without further mutation",
        "The first successful final link permanently ends rollback",
        "no published final may thereafter be unlinked, renamed, rewritten, "
        "truncated, replaced",
        "Authenticating or verifying a pathname does not create authority to "
        "delete it",
        "POSIX pathname deletion has no expected-inode atomic condition",
        "A later invocation may add only an absent exact counterpart",
        "success may be reported only after the complete final pair is "
        "independently revalidated as exact",
        "Unsupported host or filesystem primitives fail closed",
        "diagnostics describe the state actually retained",
        "recoverable=True requires an independently revalidated exact "
        "zero-member, partial or complete destination",
        "any surviving published final on a failed invocation sets "
        "cleanup_complete=False",
        "Content equivalence establishes compatibility for reuse or "
        "completion only; it never establishes ownership, deletion or "
        "replacement authority",
        "one collision outcome: a lone exact regular final member may be "
        "completed instead of rejected",
        "That policy applies per final member",
        "Exit 3 remains Pending",
    ):
        _require(
            required_clause in recovery_semantic,
            "architecture D-P6-003 recovery contract drifted",
        )
    export_section = direct_section_content(
        architecture,
        "6. Export adapter",
        level=3,
    )
    _require(
        "Commit the complete output set atomically or, for an explicitly "
        "accepted bounded protocol, complete it monotonically under that "
        "protocol's named invariants" in _semantic_text(export_section)
        and "without claiming authority over foreign or published state"
        in _semantic_text(export_section),
        "architecture export commit contract drifted",
    )


def _validate_capability_matrix(matrix: str) -> None:
    """Validate accepted-source, Addon and future status in local matrix units."""
    preamble = _document_preamble(matrix, "TrackTemplate Capability Matrix")
    _require(
        ("D-P11-003", PHASE11_EXIT5_ROUTE) in MARKDOWN_LINK_RE.findall(preamble)
        and "Phase 11 stays Open at 1/7. RC1 stays internal-qualification-only."
        in _semantic_text(preamble),
        "D-P11-003 capability matrix installation scope drifted",
    )
    preamble_flat = _semantic_text(preamble)
    for fragment, diagnostic in (
        (
            "compares the accepted legacy baseline with the modular B16 checkpoint",
            "capability matrix lost its local accepted-source and PR-status clause",
        ),
        (
            "TT-DOC-001 panel reconciled it on 2026-08-15",
            "capability matrix lost its local accepted-source and PR-status clause",
        ),
        (
            "f03818d71bce06c5cfb85da84d8f3f230e08b47c",
            "capability matrix lost its local accepted-source and PR-status clause",
        ),
        (
            "frozen Phase 1 inventory",
            "capability matrix lost its local accepted-source and PR-status clause",
        ),
        (
            "Phase 5 closeout",
            "capability matrix lost its local accepted-source and PR-status clause",
        ),
        (
            "Phase 6 evidence",
            "capability matrix lost its local accepted-source and PR-status clause",
        ),
        (
            "D-P6-002 accepts the bounded transient-object exit",
            "capability matrix lost its bounded decision boundary",
        ),
        (
            "D-P6-005 accepts only the bounded private-development exporter "
            "failure-safety claim",
            "capability matrix lost its bounded decision boundary",
        ),
        (
            "Neither decision grants output clearance",
            "capability matrix lost its bounded decision boundary",
        ),
        (
            "Addon column describes the modular tracktemplate implementation",
            "capability matrix lost its local Addon-status authority clause",
        ),
        (
            "not an installable or production-ready Addon claim",
            "capability matrix lost its local Addon-status authority clause",
        ),
        (
            "PROJECT_PLAN.md owns formal phase status",
            "capability matrix lost its local Addon-status authority clause",
        ),
    ):
        _require(
            fragment in preamble_flat,
            diagnostic + ": " + fragment,
        )

    _require(
        ("proposed RC1 input", "current/PHASE_EVIDENCE.md#phase-11-rc1-qualification-input")
        in MARKDOWN_LINK_RE.findall(preamble)
        and "limits the beta to the seven Workbench commands and their tested inputs" in preamble_flat,
        "capability matrix lost the seven-command beta scope or RC1 evidence route",
    )
    rows = _structured_table_rows(
        direct_section_content(matrix, "Matrix"),
        (
            "Capability",
            "Legacy macro baseline",
            "Current Addon",
            "Canonical state",
            "Coin presentation",
            "Exact geometry",
            "Export",
            "Persistence",
            "Accepted fixture or evidence",
            "Classification",
        ),
        "capability matrix",
    )
    expected_rows = (
        (
            "Straight track",
            "C — bounded straight/station workflow",
            "P — B16 straight routes, station calculations and checks of connected tracks",
            "P — alignment and station data",
            "A",
            "A",
            "A",
            "P — B16 test of connected tracks",
            "[Phase 1 workflow inventory](phase-evidence/PHASE1_INVENTORY.md#"
            "release-critical-workflow-coverage-inventory), [straight/station "
            "series](benchmarks/2026-07-20-b14-straight-station-workflow-series.md), [Phase "
            "7 station mapping contract](contracts/phase7-station-mapping.md), [Phase 7 "
            "straight-route contract](contracts/phase7-straight-route.md), [Phase 7 "
            "connected-route contract](contracts/phase7-connected-straight-validation.md), "
            "[D-P7-005](history/phase-closeouts/PHASE7_CLOSEOUT.md#"
            "phase-7-exit-1-admission-panel)",
            "Partial",
        ),
        (
            "Curves",
            "C — bounded curve/easement create, edit and output oracles",
            "P — B16 alignment calculations, Entry/Exit and export of the prepared SET-001 "
            "curved plain line",
            "P — alignment data and transition-state v1",
            "P — transition centreline only",
            "P — transition centreline and prepared SET-001 solids",
            "P — SET-001 formats and separate Entry/Exit DXF",
            "P — previous B16 test and transition records",
            "[Phase 1 workflow contract](contracts/phase1-workflow-coverage.json); [Phase 5 "
            "closeout](history/phase-closeouts/PHASE5_CLOSEOUT.md); [Phase 6 "
            "evidence](history/phase-closeouts/PHASE6_CLOSEOUT.md), [D-P7-005](history/"
            "phase-closeouts/PHASE7_CLOSEOUT.md#phase-7-exit-1-admission-panel), [Installed "
            "exports](current/PHASE_EVIDENCE.md#exit-10-4-offline-validation-matrix)",
            "Partial",
        ),
        (
            "Euler transitions",
            "C — accepted B14/B15 calculation and workflow evidence",
            "C — `Create Transition`, `Edit Transition` and `Validate Transition` for Entry/"
            "Exit in the test conditions",
            "C — signed transition-state v1 boundary",
            "C — accepted bounded centreline view",
            "C — transient exact centreline",
            "P — private-development DXF only",
            "C — bounded transition records and the saved 360 mm Exit",
            "[Transition pilot](contracts/phase1-transition-pilot.json); [Phase 5 "
            "closeout](history/phase-closeouts/PHASE5_CLOSEOUT.md); [Phase 6 "
            "evidence](history/phase-closeouts/PHASE6_CLOSEOUT.md), [D-P10-005](current/"
            "PHASE_EVIDENCE.md#phase-10-exit-1-acceptance-panel), [First start](current/"
            "PHASE_EVIDENCE.md#phase-10-private-addon-first-start)",
            "Partial",
        ),
        (
            "Multiple parallel tracks",
            "C — fixed two-track fixture",
            "P — B16 alignment preparation and straight routes. Entry/Exit tests on Track 2 "
            "in SET-001",
            "P — alignment and transition records",
            "P — representative pair only",
            "P — transition records only",
            "P — Track 2 DXF in the test",
            "P — transition records",
            "[Workflow coverage contract](contracts/phase1-workflow-coverage.json), [Phase "
            "5 closeout](history/phase-closeouts/PHASE5_CLOSEOUT.md#"
            "representative-multi-object-selection-and-edit-tranche), [Phase 7 preparation "
            "contract](contracts/phase7-track-preparation.md), [Phase 7 connected-route "
            "contract](contracts/phase7-connected-straight-validation.md), "
            "[D-P7-005](history/phase-closeouts/PHASE7_CLOSEOUT.md#"
            "phase-7-exit-1-admission-panel), [D-P9-037](current/PHASE_EVIDENCE.md#"
            "phase-9b-exit-6-acceptance-panel)",
            "Partial",
        ),
        (
            "General track widening",
            "P — B14 source contains a general track/platform-widening route; "
            "no dedicated accepted general-widening fixture was found",
            "A — spacing-transition evidence does not establish general widening",
            "A for general widening",
            "A for general widening",
            "A for general widening",
            "A",
            "A for general widening",
            "[B14 oracle](../AdvancedTurnout.FCMacro); [Phase 1 workflow "
            "inventory](phase-evidence/PHASE1_INVENTORY.md#"
            "release-critical-workflow-coverage-inventory)",
            "Partial",
        ),
        (
            "Spacing-matched Entry/Exit transitions",
            "C — accepted spacing-matched secondary plain-line Entry/Exit fixture",
            "P — fixture-only accepted Entry/Exit slice",
            "P — transition-state v1 records derived from start/curve/finish "
            "spacing",
            "P — bounded transition centreline pair only",
            "P — transient transition centrelines only",
            "P — private-development DXF only",
            "P — bounded transition records only",
            "[Phase 4 closeout](history/phase-closeouts/PHASE4_CLOSEOUT.md#"
            "exact-family-support-enablement); [Phase 5 closeout](history/"
            "phase-closeouts/PHASE5_CLOSEOUT.md#"
            "representative-multi-object-selection-and-edit-tranche); "
            "[Phase 6 evidence](history/phase-closeouts/PHASE6_CLOSEOUT.md#"
            "phase-6-exits-2-and-3-evidence-admission-panel)",
            "Partial",
        ),
        (
            "Turnouts",
            "C — bounded REA C10 lifecycle oracle",
            "P — `Create B8 Turnout` and `Build B8 Reference Turnout` for the straight "
            "Normal B8",
            "P — B8 record and previous TO-001 tests",
            "U",
            "P — 16 rail parts and 32 timbers in the B8 reference model",
            "P — previous TO-001 SVG and CSV. Direct REA B/C production export stays "
            "outside the scope",
            "P — previous TO-001 and B8 models",
            "[Workflow coverage contract](contracts/phase1-workflow-coverage.json); "
            "[turnout series](benchmarks/"
            "2026-07-20-b14-standalone-turnout-workflow-series.md), [Phase 8](history/"
            "phase-closeouts/PHASE8_CLOSEOUT.md#phase-8-exit-conditions), "
            "[D-P10-005](current/PHASE_EVIDENCE.md#phase-10-exit-1-acceptance-panel), [B8 "
            "solids](current/PHASE_EVIDENCE.md#b8-rail-and-timber-solids), "
            "[D-P9-038](current/PHASE_EVIDENCE.md#phase-9b-exit-1-rea-export-deferral-panel)",
            "Partial",
        ),
        (
            "Crossovers",
            "C — bounded XO-001 geometry and lifecycle evidence",
            "P — `Selected Export XO-001` for the prepared cutting profile and linked solid",
            "P — XO-001 identities and topology",
            "U",
            "P — prepared XO-001 solid",
            "P — XO-001 formats only",
            "P — previous XO-001 tests",
            "[Crossover feasibility contract](contracts/phase1-crossover-feasibility.json); "
            "[workflow coverage contract](contracts/phase1-workflow-coverage.json), [Phase "
            "8](history/phase-closeouts/PHASE8_CLOSEOUT.md#phase-8-exit-conditions), "
            "[Installed exports](current/PHASE_EVIDENCE.md#"
            "exit-10-4-offline-validation-matrix)",
            "Partial",
        ),
        (
            "Sleepers and turnout timbers",
            "C — bounded automatic crossover-timbering evidence",
            "P — timber decisions in TO-001 and XO-001. The B8 reference model has 32 timbers",
            "P — timber identities and positions",
            "U",
            "P — B8 reference timbers",
            "U — separate timber output",
            "P — previous TO-001, XO-001 and B8 tests",
            "[Timbering contract](contracts/phase1-crossover-timbering.json); [Phase 1 "
            "workflow inventory](phase-evidence/PHASE1_INVENTORY.md#"
            "release-critical-workflow-coverage-inventory), [D-P9-012](current/"
            "PHASE_EVIDENCE.md#phase-9b-exit-2-acceptance-panel), [D-P10-005](current/"
            "PHASE_EVIDENCE.md#phase-10-exit-1-acceptance-panel), [B8 solids](current/"
            "PHASE_EVIDENCE.md#b8-rail-and-timber-solids)",
            "Partial",
        ),
        (
            "Chair analysis",
            "C — bounded logical analysis, invalidation and persistence evidence",
            "P — previous TO-001 and XO-001 tests of input changes and reuse",
            "P — chair decisions and identities",
            "U",
            "—",
            "P — SVG and CSV tests kept the chair records in the document. The files "
            "contain no chair solids",
            "P — TO-001 and XO-001 records",
            "[Chair persistence contract](contracts/"
            "phase1-chair-analysis-persistence.json); [chair invalidation "
            "contract](contracts/phase1-chair-analysis-invalidation.json), "
            "[D-P9-012](current/PHASE_EVIDENCE.md#phase-9b-exit-2-acceptance-panel)",
            "Partial",
        ),
        (
            "Procedural chairs and support components",
            "P — five-box bodies are legacy gap evidence, not the production "
            "oracle",
            "P — package checks and reference assemblies. The `Build B8 Reference Turnout` "
            "command uses 98 chairs from the supplied model",
            "P — chair-definition package v1",
            "U",
            "P — B8 and C10 reference assemblies",
            "U — no production clearance",
            "P — package data and the saved B8 reference model",
            "[Chair package fixture](../tests/fixtures/chair-definition-v1-contract.json); "
            "[architecture boundary](ARCHITECTURE.md#"
            "chair-definition-and-procedural-geometry-contract), [D-P9-040](current/"
            "PHASE_EVIDENCE.md#phase-9b-exit-3-acceptance-panel), [B8 solids](current/"
            "PHASE_EVIDENCE.md#b8-rail-and-timber-solids), [Placement limits](current/"
            "PHASE_EVIDENCE.md#offline-chair-placement-coverage-for-exit-9b-3)",
            "Partial",
        ),
        (
            "Platforms",
            "P — substantial B14 source exists; the accepted inventory retains "
            "physical platform and wider-workflow gaps",
            "P — B16 input checks and calculations for platform alignment, length, position "
            "and height",
            "A",
            "A",
            "A",
            "A",
            "A",
            "[B14 oracle](../AdvancedTurnout.FCMacro), [Phase 1 workflow "
            "inventory](phase-evidence/PHASE1_INVENTORY.md#"
            "release-critical-workflow-coverage-inventory), [Phase 7 platform-core "
            "contract](contracts/phase7-platform-core.md), [Phase 7 platform-input "
            "contract](contracts/phase7-platform-input-validation.md), [D-P7-003](history/"
            "phase-closeouts/PHASE7_CLOSEOUT.md#phase-7-exit-2-admission-panel)",
            "Partial",
        ),
        (
            "Formation boards",
            "P — substantial B14 source exists; no dedicated accepted "
            "formation-board migration fixture was found",
            "A",
            "A",
            "A",
            "A",
            "A",
            "A",
            "[B14 oracle](../AdvancedTurnout.FCMacro); [Phase 1 inventory]"
            "(phase-evidence/PHASE1_INVENTORY.md)",
            "Partial",
        ),
        (
            "SVG",
            "C — fixed plain-line selected and Generate-path output oracles",
            "P — installed SET-001 and XO-001 commands",
            "P — prepared records",
            "—",
            "P — cutting profiles",
            "P — five SET-001 files with CSV off and one XO-001 file with CSV on",
            "—",
            "[Workflow coverage contract](contracts/phase1-workflow-coverage.json); "
            "[selected-export series](benchmarks/"
            "2026-07-19-b14-ordinary-track-selected-export-series.md), [SET-001](current/"
            "PHASE_EVIDENCE.md#installed-set-001-svg-export), [XO-001](current/"
            "PHASE_EVIDENCE.md#installed-xo-001-svg-and-step-exports)",
            "Partial",
        ),
        ("DXF",),
        (
            "STL",
            "C — fixed plain-line legacy output oracle",
            "P — installed SET-001 and XO-001 commands",
            "P — prepared records",
            "—",
            "P — prepared solids",
            "P — SET-001 and XO-001 binary STL files",
            "—",
            "[Workflow coverage contract](contracts/phase1-workflow-coverage.json); "
            "[create-time export series](benchmarks/"
            "2026-07-19-b14-ordinary-track-create-time-export-series.md), [SET-001](current/"
            "PHASE_EVIDENCE.md#installed-set-001-stl-export), [XO-001](current/"
            "PHASE_EVIDENCE.md#installed-xo-001-stl-export)",
            "Partial",
        ),
        (
            "STEP",
            "C — fixed plain-line legacy output oracle",
            "P — installed SET-001 and XO-001 commands",
            "P — prepared records",
            "—",
            "P — prepared solids",
            "P — SET-001 and XO-001 solids. The FAIL result for the LMS STEP reload stays",
            "—",
            "[Workflow coverage contract](contracts/phase1-workflow-coverage.json); "
            "[create-time export series](benchmarks/"
            "2026-07-19-b14-ordinary-track-create-time-export-series.md), [SET-001](current/"
            "PHASE_EVIDENCE.md#installed-set-001-step-export), [XO-001](current/"
            "PHASE_EVIDENCE.md#installed-xo-001-svg-and-step-exports), [LMS limits](current/"
            "PHASE_EVIDENCE.md#lms-chair-record-and-templot-development-panel)",
            "Partial",
        ),
        (
            "Calibrated map or image reference layers",
            "U",
            "F",
            "F",
            "F",
            "—",
            "U",
            "F",
            "[Product vision](PRODUCT_VISION.md#"
            "subsequent-programme-tracktemplate-layout-editor); no accepted "
            "implementation fixture found",
            "Future",
        ),
        (
            "FreeCAD sketch reference layers",
            "U",
            "F",
            "F",
            "F",
            "—",
            "U",
            "F",
            "[Product vision](PRODUCT_VISION.md#"
            "subsequent-programme-tracktemplate-layout-editor); no accepted "
            "implementation fixture found",
            "Future",
        ),
        (
            "Complete-template placement and rotation",
            "U for the Layout Editor meaning",
            "F",
            "F",
            "F",
            "—",
            "U",
            "F",
            "[Product vision](PRODUCT_VISION.md#"
            "subsequent-programme-tracktemplate-layout-editor); existing "
            "turnout host placement is a different bounded legacy workflow",
            "Future",
        ),
        (
            "Connected placement, extension, attach and detach",
            "U for the Layout Editor meaning",
            "F",
            "F",
            "F",
            "—",
            "U",
            "F",
            "[Product vision](PRODUCT_VISION.md#"
            "subsequent-programme-tracktemplate-layout-editor); no accepted "
            "connected-layout fixture found",
            "Future",
        ),
        (
            "Constituent template geometry editing",
            "U",
            "F",
            "F",
            "F",
            "F where later validation requires it",
            "U",
            "F",
            "[Product vision](PRODUCT_VISION.md#"
            "subsequent-programme-tracktemplate-layout-editor); no accepted "
            "implementation fixture found",
            "Future",
        ),
        (
            "Fixed-end fitting and connected-layout solving",
            "U",
            "F",
            "F",
            "F",
            "F where later validation requires it",
            "U",
            "F",
            "[Product vision](PRODUCT_VISION.md#"
            "subsequent-programme-tracktemplate-layout-editor); no accepted "
            "solver fixture found",
            "Future",
        ),
    )
    _require(
        list(rows) == [row[0] for row in expected_rows],
        "capability matrix capability set or ordering drifted",
    )
    for expected_row in expected_rows:
        capability = expected_row[0]
        if capability == "DXF":
            dxf = rows[capability]
            dxf_flat = [_semantic_text(cell) for cell in dxf]
            for index, fragment in (
                (1, "fixed plain-line selected and Generate-path output oracles"),
                (2, "installed SET-001 and XO-001 commands and a separate Entry/Exit writer"),
                (3, "prepared records and bounded transition intent"),
                (5, "transient transition centreline"),
                (6, "deterministic output"),
                (6, "supported-model failure safety"),
                (6, "owner-accepted under D-P6-005"),
                (6, "bounded private-development Entry/Exit route only"),
                (6, "Separate installed tests for SET-001 and XO-001"),
            ):
                _require(
                    fragment in dxf_flat[index],
                    "capability matrix DXF boundary drifted: " + fragment,
                )
            _require(
                dxf_flat[1].startswith("C —")
                and dxf_flat[2].startswith("P —")
                and dxf_flat[3].startswith("P —")
                and dxf_flat[4] == "—"
                and dxf_flat[5].startswith("P —")
                and dxf_flat[6].startswith("P —")
                and dxf_flat[7] == "—"
                and dxf_flat[9] == "Partial",
                "capability matrix DXF classification drifted",
            )
            _require_links(
                dxf[8],
                (
                    (
                        "Workflow coverage contract",
                        "contracts/phase1-workflow-coverage.json",
                    ),
                    (
                        "frozen Phase 6 evidence",
                        "history/phase-closeouts/PHASE6_CLOSEOUT.md#"
                        "phase-6-exit-3-supported-model-evidence-admission-panel",
                    ),
                    ("SET-001", "current/PHASE_EVIDENCE.md#set-001-dxf-export-in-the-workbench"),
                    ("XO-001", "current/PHASE_EVIDENCE.md#installed-xo-001-dxf-export"),
                ),
                "capability matrix DXF evidence routing drifted",
            )
            continue
        expected_cells = [
            _semantic_markdown(cell)
            for cell in expected_row
        ]
        _require(
            rows.get(capability) == expected_cells,
            "capability matrix structured row drifted: " + capability,
        )

    evidence_limits = direct_section_content(
        matrix,
        "Evidence limits and maintenance",
    )
    _require_paragraph(
        evidence_limits,
        (
            "C never widens the evidence named in its cell. In particular, the "
            "accepted Coin and transient exact-geometry results cover the B16 "
            "Entry/Exit transition slice, not a shared renderer, complete curve "
            "family or whole layout. A legacy C does not mean that the capability "
            "has migrated."
        ),
        "capability matrix lost its legacy-to-Addon evidence limit",
    )
    _require_paragraph(
        evidence_limits,
        (
            "The spacing-matched Entry/Exit row is confined to the accepted "
            "bounded centreline, transition-record and private-development DXF "
            "slice. It does not establish general track widening, a shared "
            "renderer, complete rail, sleeper/timber or chair presentation, "
            "manufacturing geometry, output equivalence, production clearance or "
            "any Phase 6 exit beyond D-P6-002's bounded transient-object "
            "acceptance."
        ),
        "capability matrix lost its spacing-transition evidence limits",
    )
    _require_paragraph(
        evidence_limits,
        "Core Generate SET-001 and Selected Export XO-001 each use one format "
        "at a time. CSV is optional. Keep the dependency manifest with SET-001.",
        "capability matrix lost its Workbench export or reference-model limits",
    )
    _require_paragraph(
        evidence_limits,
        "Output keeps private-development status. Project status stays unknown. "
        "The B8 model has reference-only status. The chair tests give no "
        "clearance for physical fit, production or publication.",
        "capability matrix lost its Workbench export or reference-model limits",
    )


def _blockquote_paragraphs(section: str) -> list[str]:
    """Return semantic paragraphs from Markdown blockquotes in one section."""
    paragraphs: list[str] = []
    lines: list[str] = []
    for line in section.splitlines():
        if line.startswith(">"):
            content = line[1:].lstrip()
            if content:
                lines.append(content)
            elif lines:
                paragraphs.append(_semantic_text("\n".join(lines)))
                lines = []
        elif lines:
            paragraphs.append(_semantic_text("\n".join(lines)))
            lines = []
    if lines:
        paragraphs.append(_semantic_text("\n".join(lines)))
    return paragraphs


def _validate_current_governance_evidence(current_evidence: str) -> None:
    """Validate D-GOV-005 state and D-GOV-004 non-regression in its panel."""
    _require(
        '<a id="product-vision-and-execution-governance-panel"></a>'
        in current_evidence,
        "current evidence lost the D-GOV-005 panel anchor",
    )
    section = direct_section_content(
        current_evidence,
        "Product vision and execution governance panel",
    )
    _require_paragraph(
        section,
        (
            "Decision and repository state: This Level 3 governance decision "
            "applies to accepted main at "
            "61237508b0c1fefedcf740afd230e5e563acab3e, the merge commit for PR "
            "#30. PR #30 is therefore merged, not pending. Draft PR #31 and its "
            "bounded transition-DXF branch remain separate, unaccepted Phase 6 "
            "implementation. This governance branch was created from accepted "
            "main and does not alter, rebase, ready or merge that work. Phase 6 "
            "remains current at 0/5, and this panel admits no new phase-exit evidence."
        ),
        "current evidence lost its local repository, PR or Phase 6 state clause",
    )
    quoted = _blockquote_paragraphs(section)
    expected_quoted = [
        _semantic_text(
            "D-GOV-005 — Adopt the TrackTemplate product vision and vision-led "
            "execution model"
        ),
        _semantic_text(
            "PRODUCT_VISION.md owns product purpose, the current TrackTemplate "
            "Core migration, the later Layout Editor horizon and "
            "migration-completion meaning. Architecture adopts D-GOV-005-A "
            "through D-GOV-005-G for canonical state, immutable snapshots, "
            "batched Coin presentation, lightweight normal editing, on-demand "
            "exact geometry, ViewProvider-owned display modes, presentation "
            "performance and product horizons. Work selection follows vision → "
            "architecture → programme → phase → evidence → bounded item → "
            "assignment → independent evidence and acceptance. The Chief of "
            "Staff and literal $tracktemplate-continue workflow apply that "
            "selection and accountability model."
        ),
        _semantic_text(
            "Vision supplies direction. It does not define a bounded scope or "
            "give task authority. D-GOV-004 continues to own literal "
            "continuation invocation and its one-cycle Level 1/2 execution "
            "limit. This decision changes no Phase 6 criterion or exit status. "
            "It implements no shared renderer, ViewProvider, exact-geometry "
            "expansion, output, persistence, or railway calculation. It "
            "authorises no Layout Editor feature. It accepts no pull request, "
            "migration completion, output clearance, package, release, or "
            "phase exit."
        ),
        _semantic_text("Draft PR #31 remains separate and unaccepted."),
    ]
    _require(
        quoted == expected_quoted,
        "current evidence D-GOV-005 authority block drifted or gained a "
        "competing record",
    )


def _validate_ste_lifecycle_panel(current_evidence: str) -> None:
    """Bind the D-GOV-015 panel to its exact bounded lifecycle."""
    anchor = '<a id="d-gov-015-simplified-ste-lifecycle"></a>'
    _require(
        current_evidence.count(anchor) == 1,
        "current evidence lost or duplicated the D-GOV-015 panel anchor",
    )
    section = _section(
        current_evidence,
        "D-GOV-015 simplified STE lifecycle",
    )
    owner_view = direct_section_content(
        section,
        "Owner view",
        level=3,
    )
    rows = _structured_table_rows(
        owner_view,
        ("Field", "Current result"),
        "D-GOV-015 owner view",
    )
    expected_rows = {
        "Current state": (
            "The interrupted implementation changed three paths at "
            "checkpoint `ac5a7d7ae8c6bf72069b802ebe9e929faf27e789`. This "
            "checkpoint supplies bounded implementation evidence. Its "
            "authorised protected-main baseline is "
            "`54176f5ae0fea1f72743f856fd9251a53d7e1dbf`. The checkpoint is "
            "not accepted project state."
        ),
        "What changed": (
            (
                'D-GOV-015 adopts one Documentation Review lifecycle. Its sequence '
                'is author → freeze scope → one Documentation Review → optional '
                'exact reviewed correction once → one final deterministic '
                'validation → complete or owner stop. The existing Issue 9 '
                'retrieval and cache stay.'
            )
        ),
        "What now works": (
            (
                'Git includes the complete document in its first review. After '
                'acceptance, Git includes only changed complete logical units. One '
                'review gives one of three complete verdicts. Exact corrections use'
                ' frozen preimages. The review-state register keeps document '
                'identities. Final validation examines the source, frozen review '
                'scope, receipt, state, and final bytes for unreviewed changes.'
            )
        ),
        "Limitations/findings": (
            (
                'The tool cannot prove that a declared reviewer identity identifies'
                ' the reviewer who did the work. The author and reviewer must be '
                'different persons or agents. Review evidence in ignored files must'
                ' have independent preservation before its next use. Final '
                'validation does not judge linguistic conformance. The current '
                'backup condition must have proof before Documentation Review.'
            )
        ),
        "Owner decision": (
            (
                'Accept D-GOV-015. The bounded scope contains only the lifecycle, '
                'agreement of canonical documents and skills, and Level 3 record. '
                'It authorises one review, its exact corrections once where '
                'applicable, and final deterministic validation. If all necessary '
                'checks give a PASS result for the exact candidate, one draft pull '
                'request is permitted. D-GOV-017 later makes final validation the '
                'last operation for review of governance prose. Merge authority is '
                'excluded.'
            )
        ),
        "Next action": (
            (
                'Development validation that fails closed comes first. The author '
                'must freeze the exact candidate and its frozen review scope. '
                'Before the one Documentation Review starts, independent '
                'preservation is necessary. Each resulting review file must have '
                'preservation before the next dependent operation. D-GOV-017 later '
                'prevents another review after the one final deterministic '
                'validation. If all necessary checks give a PASS result for the '
                'exact candidate, publish one draft pull request.'
            )
        ),
    }
    _require(
        set(rows) == set(expected_rows),
        "D-GOV-015 owner-view fields drifted",
    )
    for label, expected in expected_rows.items():
        _require(
            rows[label] == [label, _semantic_markdown(expected)],
            "D-GOV-015 owner-view row drifted: " + label,
        )

    participants = direct_section_content(
        section,
        "Participants and reviewed evidence",
        level=3,
    )
    participant_rows = _structured_table_rows(
        participants,
        ("Participant", "Role and independence"),
        "D-GOV-015 participants",
    )
    expected_participants = {
        "owner:tracktemplate-project-owner": (
            "Project owner, panel chair, and decision owner. The owner supplied "
            "the exact lifecycle, baseline, checkpoint, exclusions, completion "
            "route, draft-pull-request authority, and no-merge limit."
        ),
        "agent:openai-codex-primary": (
            "Change owner and presenter. This agent recovered, corrected, "
            "aligned, and validated the candidate. It cannot independently "
            "accept its own implementation or linguistic conformance."
        ),
        "agent:aquinas-lifecycle-risk-panel": (
            "QA/risk reviewer. This delegated reviewer examined the checkpoint, "
            "current implementation, tests, recovery controls, and alignment "
            "without mutation or linguistic Documentation Review. The reviewer "
            "is independent of implementation changes but shares the agent team "
            "and workspace. It is not an external organisational review."
        ),
    }
    _require(
        set(participant_rows) == set(expected_participants),
        "D-GOV-015 panel participants drifted",
    )
    for participant, expected in expected_participants.items():
        _require(
            participant_rows[participant]
            == [participant, _semantic_markdown(expected)],
            "D-GOV-015 participant role drifted: " + participant,
        )
    reviewed_evidence = _require_paragraph(
        participants,
        (
            "The panel reviewed the exact protected-main baseline and recovery "
            "checkpoint, the three-path lookup implementation, lifecycle fixture, "
            "and empty document-level state. It also reviewed the Engineering "
            "Policy, validation owner, recovery policy, current risks, source and "
            "retrieval procedure, and the development-validation results in this "
            "panel."
        ),
        "D-GOV-015 panel lost its linked evidence-reviewed record",
    )
    _require_links(
        reviewed_evidence,
        (
            ("lookup implementation", "../../../tools/ste100_lookup.py"),
            ("lifecycle fixture", "../../../tests/validate_ste100_retrieval.py"),
            ("empty document-level state", "../../ste-review-state.json"),
            (
                "Engineering Policy",
                "../../ENGINEERING_POLICY.md#true-gates-and-safetyrisk-panels",
            ),
            (
                "validation owner",
                "../../VALIDATION.md#validation-of-the-retrieval-contract",
            ),
            ("recovery policy", "../../RECOVERY_AND_BACKUP.md"),
            ("current risks", "PHASE6_RISKS.json"),
            (
                "source and retrieval procedure",
                "../../external/asd-ste100/README.md",
            ),
        ),
        "D-GOV-015 panel evidence links drifted",
    )

    dissent = direct_section_content(
        section,
        "Dissent, unknowns, and exceptions",
        level=3,
    )
    _require_paragraph(
        dissent,
        (
            "The QA/risk reviewer recorded no dissent from the bounded "
            "recommendation. The accepted backup device is not currently "
            "mounted, so independent preservation for this gate remains unknown. "
            "The tool also cannot authenticate the declared reviewer identity. "
            "The same-team and shared-workspace review is an independence "
            "limitation, not an external organisational review. There is no "
            "exception to the single-review lifecycle, preservation condition, "
            "owner-stop rule, Phase 6 limit, or hard exclusions."
        ),
        "D-GOV-015 panel lost dissent, unknowns, or exceptions",
    )

    conditions = direct_section_content(
        section,
        "Bounded conditions and accountable owners",
        level=3,
    )
    condition_rows = _structured_table_rows(
        conditions,
        ("Condition", "Accountable owner", "Deadline and current result"),
        "D-GOV-015 bounded conditions",
    )
    expected_conditions = {
        (
            "Make the Git identity controls stronger. Add tests that show "
            "invalid source, frozen review scope, receipt, state, "
            "correction, and mutation inputs fail closed."
        ): (
            "agent:openai-codex-primary",
            (
                'Before candidate freeze — completed. Both bounded and complete '
                'development validation must give a PASS result for the exact '
                'candidate.'
            ),
        ),
        (
            "Commit the exact candidate. Push that commit."
        ): (
            "agent:openai-codex-primary",
            "Before Documentation Review — candidate freeze is pending.",
        ),
        (
            "Make the accepted device for independent preservation "
            "available."
        ): (
            "owner:tracktemplate-project-owner",
            "Before independent preservation of the frozen review scope "
            "and Documentation Review — pending.",
        ),
        (
            "Preserve the frozen review scope on the accepted device. Then "
            "preserve each review result, receipt, and proposal for accepted "
            "state."
        ): (
            "agent:openai-codex-primary",
            (
                'Before the next operation for which each file is necessary — '
                'preservation is pending.'
            ),
        ),
        (
            "Keep the author and reviewer independent. Give the sole "
            "linguistic verdict. If exact corrections apply, give all exact "
            "replacement wording."
        ): (
            "Independent Documentation Reviewer",
            "Once, after preservation of the frozen review scope and "
            "before any correction — pending.",
        ),
        (
            (
                'Apply only the exact corrections that the review authorises, once.'
                ' Do one final deterministic validation. Report any failure to the '
                'owner.'
            )
        ): (
            "agent:openai-codex-primary",
            "After the sole Documentation Review. Under D-GOV-017, final "
            "validation ends review of the governance document.",
        ),
    }
    _require(
        set(condition_rows) == set(expected_conditions),
        "D-GOV-015 bounded conditions or accountable ownership drifted",
    )
    for condition, (owner, deadline) in expected_conditions.items():
        _require(
            condition_rows[condition]
            == [condition, _semantic_markdown(owner), _semantic_markdown(deadline)],
            "D-GOV-015 condition owner or deadline drifted: " + condition,
        )

    panel = _semantic_text(section)
    for fragment in (
        "exact 54176f5ae0fea1f72743f856fd9251a53d7e1dbf to "
        "ac5a7d7ae8c6bf72069b802ebe9e929faf27e789 delta changes only "
        "tools/ste100_lookup.py, tests/validate_ste100_retrieval.py, and "
        "reference/ste-review-state.json",
        "keeps 66 existing functions unchanged",
        "removes 17 functions for the retired author-worklist design",
        "adds 44 lifecycle-specific functions",
        "1,645 additions and 1,205 deletions, for net growth of 440 lines",
        "No generic workflow state, grants, uses, completions, telemetry, or "
        "ontology machinery remains",
        "tracked Python parsing passed for 189 files",
        "focused ASD-STE100 retrieval validator passed",
        "CI standalone profile passed all 60 validators",
        "This evidence preceded alignment and trust-control hardening",
        "The negative tests prove rejection of self-review, tampered source, "
        "scope, receipt, state, and final bytes. They also reject invalid "
        "corrections, a hostile Git environment, fsmonitor, text conversion, "
        "replacement objects, and unreviewed final mutation",
        "candidate still requires the preservation conditions before review",
        "After alignment and trust-control hardening, tracked Python parsing "
        "passed for 189 files",
        "governance mutation validator rejected all 328 mutations",
        "CI standalone profile passed all 60 validators",
        "No FreeCAD or GUI validation applies",
        "One independent Documentation Reviewer owns the sole linguistic verdict",
        "D-GOV-017 later prevents a separate final review of governance prose",
        'Continue with bounded conditions',
        "Report a preservation failure to the owner. Do the same if the "
        "author and reviewer are not independent. Report any source, frozen "
        "review scope, receipt, or state failure to the owner. Do the same "
        "for a failure in controlled meaning, exact Git identity, or final "
        "bytes",
        "Do not do a second Documentation Review",
        "On 2026-08-31, owner:tracktemplate-project-owner accepts the exact "
        "authority and exclusions",
        "earlier section about the author's assurance stays historical "
        "evidence of the retired workflow",
        "Phase 6 stays at 2/5",
        "Exits 1, 4, and 5 stay Pending",
        "Project status stays unknown",
        "No risk disposition changes",
        "no authority to start D-GOV-014 again or change aa6c506",
        "no authority for a second framework for documentation assurance. It "
        "also gives no authority for a second Documentation Review",
        "D-GOV-017 later supersedes only the D-GOV-015 clause that makes "
        "another review of governance prose necessary during publication",
        "A PASS result from final validation ends that review cycle",
        "CI and publication can examine the final bytes. They cannot start "
        "another review of prose",
    ):
        _require(
            _semantic_text(fragment) in panel,
            "D-GOV-015 evidence panel drifted: " + fragment,
        )


def _validate_tdmp_lifecycle_panel(current_evidence: str) -> None:
    """Bind D-GOV-017 to the whole lifecycle and its narrow authority."""
    anchor = '<a id="d-gov-017-whole-technical-document-lifecycle"></a>'
    _require(
        current_evidence.count(anchor) == 1,
        "current evidence lost or duplicated the D-GOV-017 panel anchor",
    )
    section = _section(
        current_evidence,
        "D-GOV-017 whole technical-document lifecycle",
    )
    owner_view = direct_section_content(section, "Owner view", level=3)
    rows = _structured_table_rows(
        owner_view,
        ("Field", "Current result"),
        "D-GOV-017 owner view",
    )
    _require(
        set(rows)
        == {
            "Current state",
            "What changed",
            "What now works",
            "Limitations/findings",
            "Owner decision",
            "Next action",
        },
        "D-GOV-017 owner-view fields drifted",
    )
    owner_flat = _semantic_text(owner_view)
    for fragment in (
        "3641e93e521b44464deb1a8b192f285c8943f6d9",
        "project owner records the governance prose as written, reviewed, and "
        "validated",
        "exact candidate after correction has a pushed exact Git identity "
        "and its own independent preservation",
        (
            'Repository integration did not yet make it the current controlled '
            'baseline'
        ),
        "one bounded cycle under the D-GOV-015 authoring controls",
        "No later documentation, quality, publication, wording, or semantic "
        "review applies",
        "Continuous integration can examine the exact final bytes",
        "Do not do another review",
        "Keep the D-GOV-015 authoring controls and sole Documentation Review "
        "authoritative",
        "no subject, terminology, verdict, validation, acceptance, publication, "
        "supersession, retirement, deletion, or merge authority",
        (
            'When applicable authority authorises repository integration, use '
            'the usual workflow'
        ),
    ):
        _require(
            fragment in owner_flat,
            "D-GOV-017 owner view drifted: " + fragment,
        )

    participant_rows = _structured_table_rows(
        direct_section_content(
            section,
            "Participants and independence",
            level=3,
        ),
        ("Participant", "Role and independence"),
        "D-GOV-017 participants",
    )
    _require(
        set(participant_rows)
        == {
            "owner:tracktemplate-project-owner",
            "agent:openai-codex-primary",
            "agent:hume-governance-design",
            "agent:kepler-lifecycle-gap-audit",
            "agent:meitner-validation-surface",
            "agent:tdmp-final-quality-review",
            'Another Documentation Review that started in error',
        },
        "D-GOV-017 participant roles drifted",
    )

    dissent = _semantic_text(
        direct_section_content(
            section,
            "Dissent, unknowns, and exceptions",
            level=3,
        )
    )
    for fragment in (
        "No unresolved dissent stays",
        "Repository integration did not yet occur. The current "
        "controlled baseline has no identity yet",
        "project owner records the necessary review as complete and gives "
        "no authority for another review",
        "separate preservation packet identify the exact candidate after "
        "correction",
        "There is no exception or waiver to D-GOV-015",
        "exception to the governance budget",
    ):
        _require(
            fragment in dissent,
            "D-GOV-017 dissent, unknown, or exception record drifted: "
            + fragment,
        )

    conditions = _structured_table_rows(
        direct_section_content(section, "Bounded conditions", level=3),
        ("Condition", "Accountable owner", "Deadline"),
        "D-GOV-017 bounded conditions",
    )
    expected_conditions = {
        (
            "Keep the TDMP in the Engineering Policy. Add no second policy "
            "owner, document database, or workflow for linguistic review."
        ): (
            "Technical Author Lead",
            "Before candidate freeze and throughout the lifecycle.",
        ),
        (
            "Keep subject meaning and terminology with their applicable "
            "canonical owners."
        ): (
            "Technical Author Lead and applicable subject or terminology "
            "owner",
            "Before candidate freeze and throughout the lifecycle.",
        ),
        (
            (
                'Commit a clean exact candidate after correction. Push that commit.'
                ' Use independent preservation for its exact bytes. The earlier '
                'preservation packet does not satisfy this condition for changed '
                'bytes.'
            )
        ): (
            "Project owner, Technical Author Lead, and independent "
            "reviewer of preservation",
            'Before usual repository integration.',
        ),
        (
            (
                "Apply the project owner's necessary adjustment. Do one final "
                'deterministic validation. A PASS result from final validation ends'
                ' review of the governance document. Do not do another review.'
            )
        ): (
            "Technical Author Lead and validation owner",
            "Before integration of the controlled baseline.",
        ),
        (
            (
                'Do not do a later documentation, quality, publication, wording, or'
                ' semantic review of the governance prose. A general quality review'
                ' can examine only source or tests with their own changes.'
            )
        ): (
            "Technical Author Lead, validation owner, quality reviewer, "
            "and integration owner",
            "After the sole Documentation Review and throughout "
            "completion.",
        ),
        (
            (
                'Let CI examine only the exact final bytes. Do not let CI start a '
                'review, correction, new interpretation, or wording improvement.'
            )
        ): (
            "Validation and integration owners",
            "During final validation and integration.",
        ),
        (
            (
                'Record acceptance only for the exact content that had its sole '
                'review and a PASS result from final validation. Then use usual '
                'repository integration to make that content current.'
            )
        ): (
            "Project owner and repository integration owner",
            "Before use of the current controlled technical document.",
        ),
        (
            (
                'Preserve the failed candidate whose cycle is complete, untouched '
                'legacy prose, and necessary history.'
            )
        ): (
            "Technical Author Lead",
            "Throughout this cycle and the later lifecycle.",
        ),
    }
    _require(
        set(conditions) == set(expected_conditions),
        "D-GOV-017 bounded conditions drifted",
    )
    for condition, expected_owner_and_deadline in expected_conditions.items():
        _require(
            tuple(conditions[condition][1:]) == expected_owner_and_deadline,
            "D-GOV-017 condition owner or deadline drifted: " + condition,
        )

    risk_rows = _structured_table_rows(
        direct_section_content(section, "Safety and risk panel", level=3),
        ("Risk", "Assessment", "Result"),
        "D-GOV-017 risk panel",
    )
    _require(
        set(risk_rows)
        == {
            "PR-12 — fragmented or stale direction",
            "PR-13 — repository or evidence loss",
            "PR-22 — authority transfer or self-acceptance",
        },
        "D-GOV-017 risk panel changed its bounded risks",
    )
    for risk, disposition in (
        (
            "PR-12 — fragmented or stale direction",
            "The disposition does not change.",
        ),
        (
            "PR-13 — repository or evidence loss",
            "The disposition does not change.",
        ),
        (
            "PR-22 — authority transfer or self-acceptance",
            "The disposition does not change.",
        ),
    ):
        _require(
            disposition in risk_rows[risk][2],
            "D-GOV-017 changed a risk disposition: " + risk,
        )

    panel = _semantic_text(section)
    for fragment in (
        "material governance deficiency",
        'second TDMP document can copy that ownership',
        "This is Level 3",
        'governance budget authorises this exception',
        "No product source or railway behaviour changes",
        "No FreeCAD or GUI validation applies",
        (
            'Development validation used the Python parser to examine all 189 '
            'Python and macro files'
        ),
        'The 60-test standalone CI profile gave a PASS result',
        "rejected all 343 mutations that the controls must reject",
        'kept 337 independent protections',
        "The STE cache stays bound to the accepted source",
        "00edbb331e5972b565a9fa70b3d85aa20754bce4",
        "52054d6bb857e38009f79f48d2896b4a1f6e583a",
        "bd5375e2af7b003bf2e2dc5a5fb457a59ad7396ffa0784915859f6c26d04cfab",
        "b525e3d9d3c55f5f685c2afe38af992181d9656c43de5b61a82971a576338c0e",
        "Its BLOCKED result uses schema 2",
        "28 findings",
        "no proposal for accepted state",
        "D-GOV-016 was not current authority",
        'Continue with bounded conditions',
        "3641e93e521b44464deb1a8b192f285c8943f6d9",
        "c4375ba2fbb6bb7ec9653f0e17738a51251a418365aa1d0c93604b9373d66466",
        "6b337142bbabd0b4224791bb6c6686a401d3bb1ae48aeb4933504a87d8790bfb",
        "project owner records the necessary review of governance prose as "
        "complete",
        "Complete the project owner's necessary adjustment. Do the bounded "
        "final deterministic validation once",
        "A PASS result from final validation ends review of the governance "
        "document",
        "Do not do another review",
        "general quality review can apply only to source or tests with their "
        "own changes",
        "Continuous integration can examine the exact final bytes",
        "cannot start a Documentation Review, correction, new interpretation "
        "of meaning, or wording improvement",
        "Another Documentation Review started in error. It stopped "
        "before a verdict, result, or proposal for accepted state",
        "made no tracked change",
        "D-GOV-015 stays authoritative",
        "Phase 6 stays at 2/5",
        "Exits 1, 4, and 5 stay Pending",
        "Project status stays unknown",
        "No risk disposition changes",
        "no second workflow for linguistic review",
        "no product, railway, FreeCAD, GUI, persistence, export, schema, "
        "API, or performance authority. It gives no production, "
        "physical-output, packaging, release, tagging, legacy-retirement, "
        "deletion, or merge authority",
    ):
        _require(
            _semantic_text(fragment) in panel,
            "D-GOV-017 evidence panel drifted: " + fragment,
        )
    for prohibited in (
        "fresh post-validation non-linguistic quality and publication review",
        "must give a passing result for the exact validated candidate",
        "still requires one independent Documentation Reviewer under D-GOV-015",
    ):
        _require(
            _semantic_text(prohibited) not in panel,
            "D-GOV-017 reintroduced a later governance-prose review: "
            + prohibited,
        )


def _validate_product_direction(current_evidence: str) -> None:
    """Require localised vision, architecture and evidence-map boundaries."""
    _validate_product_vision(_read(PRODUCT_VISION_PATH))
    _validate_architecture_direction(_read(ARCHITECTURE_PATH))
    _validate_exit4_sequence_deferral(
        _read(ARCHITECTURE_PATH), _read(MODULARISATION_PATH),
    )
    _validate_capability_matrix(_read(CAPABILITY_MATRIX_PATH))
    _validate_current_governance_evidence(current_evidence)


def _validate_finite_documentation_completion(
    plan: str,
    current_evidence: str,
) -> None:
    """Protect D-GOV-018 without changing historical review verdicts."""
    anchor = '<a id="d-gov-018-finite-documentation-completion"></a>'
    _require(
        current_evidence.count(anchor) == 1,
        "D-GOV-018 evidence anchor is missing or duplicated",
    )
    panel = _semantic_text(_section(
        current_evidence, "D-GOV-018 finite documentation completion"
    ))
    for concept in (
        (
            'authorises one set of exact corrections after the sole review. '
            'This includes BLOCKED'
        ),
        (
            'keeps the initial linguistic verdict and completed lifecycle as '
            'different results'
        ),
        "Validation cannot prove linguistic conformance",
        (
            'rejection of replacement reviews and new cycles for the same '
            'document paths before the initial cycle is complete'
        ),
        "Keep Cycle 3 closed",
        "No risk disposition changes",
        "It adds no product behaviour or accepted phase exit",
        (
            'Before you claim completion of the Git final-validation command, '
            'use it against committed content'
        ),
    ):
        _require(
            concept in panel,
            "D-GOV-018 evidence boundary drifted: " + concept,
        )
    rows = [
        line for line in plan.splitlines()
        if line.startswith("| D-GOV-018 |")
    ]
    _require(len(rows) == 1, "D-GOV-018 plan row is missing or duplicated")
    row = _semantic_text(rows[0])
    _require(
        "history/phase-closeouts/PHASE6_CLOSEOUT.md#d-gov-018-finite-documentation-completion"
        in rows[0],
        "D-GOV-018 plan evidence link drifted",
    )
    for concept in (
        "2026-09-05",
        (
            'authorises one set of exact corrections after the sole review. '
            'This includes a BLOCKED verdict'
        ),
        (
            'Record the locked state for the content. Validate it. Finish the '
            'cycle'
        ),
        'Preserve the initial verdict',
        (
            'Review only complete logical units that changed. Do not expand the'
            ' repair into unchanged legacy prose'
        ),
        'Phase 6 stays at 2/5',
    ):
        _require(
            concept in row,
            "D-GOV-018 plan boundary drifted: " + concept,
        )


def _validate_fixed_paths() -> None:
    redirect = _read(REDIRECT_PATH)
    _require(
        "owns no live status or evidence" in redirect,
        "old Phase 4 path is not retired",
    )
    _require(
        "../history/phase-closeouts/PHASE4_CLOSEOUT.md" in redirect,
        "old Phase 4 path does not redirect to the frozen closeout",
    )
    _require(
        "../current/PHASE_EVIDENCE.md" in redirect,
        "old Phase 4 path does not identify the fixed current record",
    )
    _require(
        "phase evidence" in redirect,
        "old Phase 4 path does not identify the current phase evidence",
    )


def _validate_ci_workflow() -> None:
    workflow = _read(CI_PATH)
    _require("pull_request_target:" not in workflow, "unsafe CI trigger is enabled")
    _require("permissions:\n  contents: read" in workflow, "CI lacks least permissions")
    _require("persist-credentials: false" in workflow, "checkout credentials persist")
    _require("tools/validate_python_syntax.py" in workflow, "CI omits syntax parsing")
    _require(
        "tools/run_standalone_validators.py --profile ci" in workflow,
        "CI omits the explicit clean-checkout standalone matrix",
    )
    for evidence_control in (
        "id: standalone",
        "always() && steps.standalone.outcome != 'skipped'",
        (
            "uses: actions/upload-artifact@"
            "ea165f8d65b6e75b540449e92b4886f43607fa02"
        ),
        (
            "name: standalone-validation-"
            "${{ github.event.pull_request.head.sha || github.sha }}"
        ),
        "path: benchmark-output/standalone-validation/",
        "if-no-files-found: error",
    ):
        _require(
            evidence_control in workflow,
            "CI standalone-output retention drifted: " + evidence_control,
        )
    pins = re.findall(r"uses: actions/[a-z-]+@([0-9a-f]{40})", workflow)
    _require(len(pins) == 3, "official CI actions must be pinned to three full SHAs")
    _require("timeout-minutes:" in workflow, "CI job lacks a timeout")


def main() -> None:
    plan = _read(PLAN_PATH)
    current_evidence = _read(PHASE6_CLOSEOUT_PATH)
    phase7_closeout = _read(PHASE7_CLOSEOUT_PATH)
    phase8_evidence = _read(PHASE8_CLOSEOUT_PATH)
    phase9_closeout = _read(PHASE9A_CLOSEOUT_PATH)
    phase9_holding = _phase9a_historical_record(phase9_closeout)
    phase4_closeout = _read(PHASE4_CLOSEOUT_PATH)
    phase5_closeout = _read(PHASE5_CLOSEOUT_PATH)
    _validate_plan_shape(plan)
    _validate_phase9_exit_allocation(plan, phase9_holding)
    _validate_phase9_research_boundaries(
        phase9_holding,
        _read(ROOT / "reference" / "LICENSING_BOUNDARIES.md"),
        _read(ROOT / "reference" / "PROVENANCE.md"),
    )
    _validate_phase9_terms(_read(TERMINOLOGY_PATH))
    _validate_exit_conditions(
        plan,
        phase4_closeout,
        phase5_closeout,
        current_evidence,
    )
    _validate_performance_direction_sources(
        _read(PERFORMANCE_SOP_PATH),
        _read(TERMINOLOGY_PATH),
        current_evidence,
    )
    _validate_risks(plan)
    _validate_decisions(plan)
    _validate_phase6_closeout(
        plan, current_evidence, phase7_closeout,
    )
    _validate_phase7_opening(phase7_closeout)
    _validate_dgov019_qualification(phase7_closeout)
    _validate_dp7_002_acceptance(phase7_closeout)
    _validate_dp7_003_acceptance(phase7_closeout)
    _validate_dp7_004_acceptance(phase7_closeout)
    _validate_dp7_005_acceptance(phase7_closeout)
    _validate_phase7_closeout(phase7_closeout)
    _validate_phase8_opening(phase8_evidence, plan)
    _validate_phase8_historical_owner_view(phase8_evidence)
    _validate_dp8_002_acceptance(phase8_evidence)
    _validate_dp8_003_acceptance(phase8_evidence)
    _validate_dp8_004_acceptance(phase8_evidence)
    _validate_dp8_005_acceptance(phase8_evidence)
    _validate_phase8_closeout(phase8_evidence)
    _validate_phase9_holding(phase9_holding)
    _validate_phase9a_preservation(
        phase9_closeout, PHASE9A_RISKS_PATH.read_bytes(),
    )
    _validate_phase9a_closeout(phase9_closeout)
    _validate_phase9b_closeout(
        _read(PHASE9B_CLOSEOUT_PATH),
        _load_json(CURRENT_DECISIONS_PATH)["decisions"][26],
    )
    _validate_phase10_opening(
        _read(CURRENT_EVIDENCE_PATH),
        _load_json(CURRENT_DECISIONS_PATH)["decisions"][27],
    )
    _validate_dp10_002_acceptance(
        _read(CURRENT_EVIDENCE_PATH),
        _load_json(CURRENT_DECISIONS_PATH)["decisions"][28],
    )
    _validate_dp10_003_acceptance(
        _read(CURRENT_EVIDENCE_PATH),
        _load_json(CURRENT_DECISIONS_PATH)["decisions"][29],
    )
    _validate_dp10_004_export_scope(
        _read(CURRENT_EVIDENCE_PATH),
        _read(ROOT / "reference/contracts/core-layout-export-set.md"),
        _load_json(CURRENT_DECISIONS_PATH)["decisions"][30],
    )
    _validate_dp10_005_acceptance(
        _read(CURRENT_EVIDENCE_PATH),
        _load_json(CURRENT_DECISIONS_PATH)["decisions"][31],
    )
    _validate_dp10_006_acceptance(
        _read(CURRENT_EVIDENCE_PATH),
        _load_json(CURRENT_DECISIONS_PATH)["decisions"][32],
    )
    _validate_dp10_007_feature_freeze(
        _read(CURRENT_EVIDENCE_PATH),
        _load_json(CURRENT_DECISIONS_PATH)["decisions"][33],
    )
    _validate_dp10_008_apply_diagnostic(
        _read(CURRENT_EVIDENCE_PATH),
        _load_json(CURRENT_DECISIONS_PATH)["decisions"][34],
    )
    _validate_dp10_009_edit_response(
        _read(CURRENT_EVIDENCE_PATH),
        _load_json(CURRENT_DECISIONS_PATH)["decisions"][35],
    )
    _validate_dp10_010_beta_addon(
        _read(CURRENT_EVIDENCE_PATH),
        _load_json(CURRENT_DECISIONS_PATH)["decisions"][36],
    )
    _validate_dp10_011_beta_acceptance(
        _read(CURRENT_EVIDENCE_PATH),
        _load_json(CURRENT_DECISIONS_PATH)["decisions"][37],
    )
    _validate_phase10_closeout(
        _read(PHASE10_CLOSEOUT_PATH),
        _load_json(CURRENT_DECISIONS_PATH)["decisions"][38],
    )
    _validate_phase11_opening(
        _read(CURRENT_EVIDENCE_PATH),
        _load_json(CURRENT_DECISIONS_PATH)["decisions"][45],
    )
    _validate_rc1_installation(
        _read(CURRENT_EVIDENCE_PATH),
        _load_json(CURRENT_DECISIONS_PATH)["decisions"][47],
    )
    _validate_rc1_input(_read(CURRENT_EVIDENCE_PATH))
    _validate_phase9b_holding(_read(CURRENT_EVIDENCE_PATH))
    _validate_dp9_012_admission(_read(CURRENT_EVIDENCE_PATH))
    _validate_dp9_013_policy(_read(CURRENT_EVIDENCE_PATH))
    _validate_dp9_013_architecture(_read(ARCHITECTURE_PATH))
    _validate_current_decision_register(_load_json(CURRENT_DECISIONS_PATH))
    _validate_rc1_package(
        _read(CURRENT_EVIDENCE_PATH),
        _load_json(CURRENT_DECISIONS_PATH)["decisions"][46],
        (ROOT / "tools/development_addon/rc1_candidate.json").read_bytes(),
    )
    _validate_dp9_019_combinations(
        _read(CURRENT_EVIDENCE_PATH),
        _load_json(CURRENT_DECISIONS_PATH)["decisions"][13],
    )
    _validate_dp9_020_publication(
        _read(CURRENT_EVIDENCE_PATH),
        _load_json(CURRENT_DECISIONS_PATH)["decisions"][14],
    )
    _validate_dp9_021_qualification(
        _read(CURRENT_EVIDENCE_PATH),
        _load_json(CURRENT_DECISIONS_PATH)["decisions"][15],
    )
    _validate_dp9_022_handling(
        _read(CURRENT_EVIDENCE_PATH),
        _load_json(CURRENT_DECISIONS_PATH)["decisions"][16],
    )
    _validate_dp9_030_readiness(
        _read(CURRENT_EVIDENCE_PATH),
        _load_json(CURRENT_DECISIONS_PATH)["decisions"][17],
    )
    _validate_dp9_031_construction(
        _read(CURRENT_EVIDENCE_PATH),
        _load_json(CURRENT_DECISIONS_PATH)["decisions"][18],
    )
    _validate_dp9_032_b8_gui(
        _read(CURRENT_EVIDENCE_PATH),
        _load_json(CURRENT_DECISIONS_PATH)["decisions"][19],
    )
    _validate_dp9_033_b8_file_check(
        _read(CURRENT_EVIDENCE_PATH),
        _load_json(CURRENT_DECISIONS_PATH)["decisions"][20],
    )
    _validate_dp9_036_transition_budgets(
        _read(CURRENT_EVIDENCE_PATH),
        _load_json(CURRENT_DECISIONS_PATH)["decisions"][21],
    )
    _validate_dp9_037_exit6_acceptance(
        _read(CURRENT_EVIDENCE_PATH),
        _load_json(CURRENT_DECISIONS_PATH)["decisions"][22],
    )
    _validate_phase9b_exit_decision_panels(
        _read(CURRENT_EVIDENCE_PATH),
        _load_json(CURRENT_DECISIONS_PATH)["decisions"],
    )
    _validate_dgov024_panel(_read(CURRENT_EVIDENCE_PATH))
    _validate_dp9_014_policy(
        _read(CURRENT_EVIDENCE_PATH), _read(ROOT / "reference/ARCHITECTURE.md"),
    )
    _validate_dp9_014_contract(
        _load_json(ROOT / "reference/contracts/selected-export-set.json"),
    )
    _validate_dp9_015_admission(_read(CURRENT_EVIDENCE_PATH))
    _validate_dp9_017_admission(_read(CURRENT_EVIDENCE_PATH))
    _validate_dp9_004_admission(phase9_holding)
    _validate_dp9_005_evidence_model(phase9_holding)
    _validate_dp9_006_admission(phase9_holding)
    _validate_dp9_007_criteria(phase9_holding)
    _validate_dp9_008_admission(phase9_holding)
    _validate_dp9_009_admission(phase9_holding)
    _validate_dp9_009_validation(_read(VALIDATION_PATH))
    _validate_dp9_007_validation(_read(VALIDATION_PATH))
    _validate_dgov023_qualification(phase9_holding)
    _validate_ste_lifecycle_panel(current_evidence)
    _validate_tdmp_lifecycle_panel(current_evidence)
    _validate_finite_documentation_completion(plan, current_evidence)
    _validate_product_direction(current_evidence)
    _validate_fixed_paths()
    _validate_ci_workflow()
    print("Project dashboard and current-record validation passed")


if __name__ == "__main__":
    main()
