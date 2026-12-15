# TrackTemplate Capability Matrix

Status: **Current repository-evidence map for the product plan. It gives no
phase, migration-family, output-clearance, or release acceptance.**

This matrix compares the accepted legacy baseline with the modular B16
checkpoint for the Addon. The TT-DOC-001 panel reconciled it on 2026-08-15.
The panel used protected `main` at
`f03818d71bce06c5cfb85da84d8f3f230e08b47c`. It also used the frozen Phase 1
inventory, Phase 5 closeout, and Phase 6 evidence. D-P6-002 accepts the
bounded transient-object exit. D-P6-005 accepts only the bounded
private-development exporter failure-safety claim. Neither decision grants
output clearance.

PR #84 was the last pull request in the repository evidence for the previous version of this matrix.
Protected `main` was `365cc49684f40ddfa3ac586112425d30ae6292c6` at that time.
For Phase 7, that version included only the specified B16 calculations and callers.

The Addon column describes the modular `tracktemplate` implementation, not an
installable or production-ready Addon claim. [PROJECT_PLAN.md](PROJECT_PLAN.md)
owns formal phase status.

The RC1 check on 2026-12-14 used protected `main` at
`08ac34eb2993329b6eef35d262cdf31c0e1d2613`.
[D-P10-007](current/PHASE_EVIDENCE.md#phase-10-beta-feature-freeze-panel)
limits the beta to the [seven Workbench commands](current/PHASE_EVIDENCE.md#phase-10-exit-1-acceptance-panel)
and their tested inputs. Previous B16 tests and reference models give
evidence only for the specified test conditions. They add no Workbench commands.

[D-P10-011](current/PHASE_EVIDENCE.md#phase-10-beta-exit-acceptance-panel)
accepts manual installation of Addon `0.1.0` on the specified host profile
for Flatpak FreeCAD `1.1.4 R45039`. The [proposed RC1 input](current/PHASE_EVIDENCE.md#phase-11-rc1-qualification-input)
was this Addon. The initial check compared the files in the Addon with the files on protected `main`.
For [RC1 tests only](current/PHASE_EVIDENCE.md#phase-11-rc1-package-panel),
D-P11-002 identifies the copy with the correction to the Transition display mode.

In [D-P11-003](current/PHASE_EVIDENCE.md#phase-11-exit-5-acceptance-panel), Richard accepts Exit 11-5 for installation and operation in the test conditions. The D-P11-002 Addon operated without access to the worktree after the “Direct installation” procedure.
Phase 11 stays Open at 1/7. RC1 stays `internal-qualification-only`.

## Status vocabulary

- **C — current:** present and evidenced for the stated bounded scope.
- **P — partial:** some implementation or evidence exists, but the named
  capability is incomplete or narrower than the product capability.
- **A — absent:** no implementation for that capability exists on the audited
  accepted modular source.
- **F — future:** belongs to the subsequent Layout Editor programme.
- **U — unknown:** the inspected repository evidence does not settle the cell.
- **—:** not applicable to that capability.

The final classification is a planning summary, not acceptance. A row may be
`Partial` because a strong legacy oracle exists while the Addon implementation
is absent.

## Matrix

| Capability | Legacy macro baseline | Current Addon | Canonical state | Coin presentation | Exact geometry | Export | Persistence | Accepted fixture or evidence | Classification |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Straight track | C — bounded straight/station workflow | P — B16 straight routes, station calculations and checks of connected tracks | P — alignment and station data | A | A | A | P — B16 test of connected tracks | [Phase 1 workflow inventory](phase-evidence/PHASE1_INVENTORY.md#release-critical-workflow-coverage-inventory), [straight/station series](benchmarks/2026-07-20-b14-straight-station-workflow-series.md), [Phase 7 station mapping contract](contracts/phase7-station-mapping.md), [Phase 7 straight-route contract](contracts/phase7-straight-route.md), [Phase 7 connected-route contract](contracts/phase7-connected-straight-validation.md), [D-P7-005](history/phase-closeouts/PHASE7_CLOSEOUT.md#phase-7-exit-1-admission-panel) | Partial |
| Curves | C — bounded curve/easement create, edit and output oracles | P — B16 alignment calculations, Entry/Exit and export of the prepared SET-001 curved plain line | P — alignment data and transition-state v1 | P — transition centreline only | P — transition centreline and prepared SET-001 solids | P — SET-001 formats and separate Entry/Exit DXF | P — previous B16 test and transition records | [Phase 1 workflow contract](contracts/phase1-workflow-coverage.json); [Phase 5 closeout](history/phase-closeouts/PHASE5_CLOSEOUT.md); [Phase 6 evidence](history/phase-closeouts/PHASE6_CLOSEOUT.md), [D-P7-005](history/phase-closeouts/PHASE7_CLOSEOUT.md#phase-7-exit-1-admission-panel), [Installed exports](current/PHASE_EVIDENCE.md#exit-10-4-offline-validation-matrix) | Partial |
| Euler transitions | C — accepted B14/B15 calculation and workflow evidence | C — `Create Transition`, `Edit Transition` and `Validate Transition` for Entry/Exit in the test conditions | C — signed transition-state v1 boundary | C — accepted bounded centreline view | C — transient exact centreline | P — private-development DXF only | C — bounded transition records and the saved 360 mm Exit | [Transition pilot](contracts/phase1-transition-pilot.json); [Phase 5 closeout](history/phase-closeouts/PHASE5_CLOSEOUT.md); [Phase 6 evidence](history/phase-closeouts/PHASE6_CLOSEOUT.md), [D-P10-005](current/PHASE_EVIDENCE.md#phase-10-exit-1-acceptance-panel), [First start](current/PHASE_EVIDENCE.md#phase-10-private-addon-first-start) | Partial |
| Multiple parallel tracks | C — fixed two-track fixture | P — B16 alignment preparation and straight routes. Entry/Exit tests on Track 2 in SET-001 | P — alignment and transition records | P — representative pair only | P — transition records only | P — Track 2 DXF in the test | P — transition records | [Workflow coverage contract](contracts/phase1-workflow-coverage.json), [Phase 5 closeout](history/phase-closeouts/PHASE5_CLOSEOUT.md#representative-multi-object-selection-and-edit-tranche), [Phase 7 preparation contract](contracts/phase7-track-preparation.md), [Phase 7 connected-route contract](contracts/phase7-connected-straight-validation.md), [D-P7-005](history/phase-closeouts/PHASE7_CLOSEOUT.md#phase-7-exit-1-admission-panel), [D-P9-037](current/PHASE_EVIDENCE.md#phase-9b-exit-6-acceptance-panel) | Partial |
| General track widening | P — B14 source contains a general track/platform-widening route; no dedicated accepted general-widening fixture was found | A — spacing-transition evidence does not establish general widening | A for general widening | A for general widening | A for general widening | A | A for general widening | [B14 oracle](../AdvancedTurnout.FCMacro); [Phase 1 workflow inventory](phase-evidence/PHASE1_INVENTORY.md#release-critical-workflow-coverage-inventory) | Partial |
| Spacing-matched Entry/Exit transitions | C — accepted spacing-matched secondary plain-line Entry/Exit fixture | P — fixture-only accepted Entry/Exit slice | P — transition-state v1 records derived from start/curve/finish spacing | P — bounded transition centreline pair only | P — transient transition centrelines only | P — private-development DXF only | P — bounded transition records only | [Phase 4 closeout](history/phase-closeouts/PHASE4_CLOSEOUT.md#exact-family-support-enablement); [Phase 5 closeout](history/phase-closeouts/PHASE5_CLOSEOUT.md#representative-multi-object-selection-and-edit-tranche); [Phase 6 evidence](history/phase-closeouts/PHASE6_CLOSEOUT.md#phase-6-exits-2-and-3-evidence-admission-panel) | Partial |
| Turnouts | C — bounded REA C10 lifecycle oracle | P — `Create B8 Turnout` and `Build B8 Reference Turnout` for the straight Normal B8 | P — B8 record and previous TO-001 tests | U | P — 16 rail parts and 32 timbers in the B8 reference model | P — previous TO-001 SVG and CSV. Direct REA B/C production export stays outside the scope | P — previous TO-001 and B8 models | [Workflow coverage contract](contracts/phase1-workflow-coverage.json); [turnout series](benchmarks/2026-07-20-b14-standalone-turnout-workflow-series.md), [Phase 8](history/phase-closeouts/PHASE8_CLOSEOUT.md#phase-8-exit-conditions), [D-P10-005](current/PHASE_EVIDENCE.md#phase-10-exit-1-acceptance-panel), [B8 solids](current/PHASE_EVIDENCE.md#b8-rail-and-timber-solids), [D-P9-038](current/PHASE_EVIDENCE.md#phase-9b-exit-1-rea-export-deferral-panel) | Partial |
| Crossovers | C — bounded XO-001 geometry and lifecycle evidence | P — `Selected Export XO-001` for the prepared cutting profile and linked solid | P — XO-001 identities and topology | U | P — prepared XO-001 solid | P — XO-001 formats only | P — previous XO-001 tests | [Crossover feasibility contract](contracts/phase1-crossover-feasibility.json); [workflow coverage contract](contracts/phase1-workflow-coverage.json), [Phase 8](history/phase-closeouts/PHASE8_CLOSEOUT.md#phase-8-exit-conditions), [Installed exports](current/PHASE_EVIDENCE.md#exit-10-4-offline-validation-matrix) | Partial |
| Sleepers and turnout timbers | C — bounded automatic crossover-timbering evidence | P — timber decisions in TO-001 and XO-001. The B8 reference model has 32 timbers | P — timber identities and positions | U | P — B8 reference timbers | U — separate timber output | P — previous TO-001, XO-001 and B8 tests | [Timbering contract](contracts/phase1-crossover-timbering.json); [Phase 1 workflow inventory](phase-evidence/PHASE1_INVENTORY.md#release-critical-workflow-coverage-inventory), [D-P9-012](current/PHASE_EVIDENCE.md#phase-9b-exit-2-acceptance-panel), [D-P10-005](current/PHASE_EVIDENCE.md#phase-10-exit-1-acceptance-panel), [B8 solids](current/PHASE_EVIDENCE.md#b8-rail-and-timber-solids) | Partial |
| Chair analysis | C — bounded logical analysis, invalidation and persistence evidence | P — previous TO-001 and XO-001 tests of input changes and reuse | P — chair decisions and identities | U | — | P — SVG and CSV tests kept the chair records in the document. The files contain no chair solids | P — TO-001 and XO-001 records | [Chair persistence contract](contracts/phase1-chair-analysis-persistence.json); [chair invalidation contract](contracts/phase1-chair-analysis-invalidation.json), [D-P9-012](current/PHASE_EVIDENCE.md#phase-9b-exit-2-acceptance-panel) | Partial |
| Procedural chairs and support components | P — five-box bodies are legacy gap evidence, not the production oracle | P — package checks and reference assemblies. The `Build B8 Reference Turnout` command uses 98 chairs from the supplied model | P — chair-definition package v1 | U | P — B8 and C10 reference assemblies | U — no production clearance | P — package data and the saved B8 reference model | [Chair package fixture](../tests/fixtures/chair-definition-v1-contract.json); [architecture boundary](ARCHITECTURE.md#chair-definition-and-procedural-geometry-contract), [D-P9-040](current/PHASE_EVIDENCE.md#phase-9b-exit-3-acceptance-panel), [B8 solids](current/PHASE_EVIDENCE.md#b8-rail-and-timber-solids), [Placement limits](current/PHASE_EVIDENCE.md#offline-chair-placement-coverage-for-exit-9b-3) | Partial |
| Platforms | P — substantial B14 source exists; the accepted inventory retains physical platform and wider-workflow gaps | P — B16 input checks and calculations for platform alignment, length, position and height | A | A | A | A | A | [B14 oracle](../AdvancedTurnout.FCMacro), [Phase 1 workflow inventory](phase-evidence/PHASE1_INVENTORY.md#release-critical-workflow-coverage-inventory), [Phase 7 platform-core contract](contracts/phase7-platform-core.md), [Phase 7 platform-input contract](contracts/phase7-platform-input-validation.md), [D-P7-003](history/phase-closeouts/PHASE7_CLOSEOUT.md#phase-7-exit-2-admission-panel) | Partial |
| Formation boards | P — substantial B14 source exists; no dedicated accepted formation-board migration fixture was found | A | A | A | A | A | A | [B14 oracle](../AdvancedTurnout.FCMacro); [Phase 1 inventory](phase-evidence/PHASE1_INVENTORY.md) | Partial |
| SVG | C — fixed plain-line selected and Generate-path output oracles | P — installed SET-001 and XO-001 commands | P — prepared records | — | P — cutting profiles | P — five SET-001 files with CSV off and one XO-001 file with CSV on | — | [Workflow coverage contract](contracts/phase1-workflow-coverage.json); [selected-export series](benchmarks/2026-07-19-b14-ordinary-track-selected-export-series.md), [SET-001](current/PHASE_EVIDENCE.md#installed-set-001-svg-export), [XO-001](current/PHASE_EVIDENCE.md#installed-xo-001-svg-and-step-exports) | Partial |
| DXF | C — fixed plain-line selected and Generate-path output oracles | P — installed SET-001 and XO-001 commands and a separate Entry/Exit writer | P — prepared records and bounded transition intent | — | P — prepared profiles and transient transition centreline | P — deterministic output and supported-model failure safety owner-accepted under D-P6-005 for the bounded private-development Entry/Exit route only. Separate installed tests for SET-001 and XO-001 | — | [Workflow coverage contract](contracts/phase1-workflow-coverage.json) and [frozen Phase 6 evidence](history/phase-closeouts/PHASE6_CLOSEOUT.md#phase-6-exit-3-supported-model-evidence-admission-panel), [SET-001](current/PHASE_EVIDENCE.md#set-001-dxf-export-in-the-workbench), [XO-001](current/PHASE_EVIDENCE.md#installed-xo-001-dxf-export) | Partial |
| STL | C — fixed plain-line legacy output oracle | P — installed SET-001 and XO-001 commands | P — prepared records | — | P — prepared solids | P — SET-001 and XO-001 binary STL files | — | [Workflow coverage contract](contracts/phase1-workflow-coverage.json); [create-time export series](benchmarks/2026-07-19-b14-ordinary-track-create-time-export-series.md), [SET-001](current/PHASE_EVIDENCE.md#installed-set-001-stl-export), [XO-001](current/PHASE_EVIDENCE.md#installed-xo-001-stl-export) | Partial |
| STEP | C — fixed plain-line legacy output oracle | P — installed SET-001 and XO-001 commands | P — prepared records | — | P — prepared solids | P — SET-001 and XO-001 solids. The FAIL result for the LMS STEP reload stays | — | [Workflow coverage contract](contracts/phase1-workflow-coverage.json); [create-time export series](benchmarks/2026-07-19-b14-ordinary-track-create-time-export-series.md), [SET-001](current/PHASE_EVIDENCE.md#installed-set-001-step-export), [XO-001](current/PHASE_EVIDENCE.md#installed-xo-001-svg-and-step-exports), [LMS limits](current/PHASE_EVIDENCE.md#lms-chair-record-and-templot-development-panel) | Partial |
| Calibrated map or image reference layers | U | F | F | F | — | U | F | [Product vision](PRODUCT_VISION.md#subsequent-programme-tracktemplate-layout-editor); no accepted implementation fixture found | Future |
| FreeCAD sketch reference layers | U | F | F | F | — | U | F | [Product vision](PRODUCT_VISION.md#subsequent-programme-tracktemplate-layout-editor); no accepted implementation fixture found | Future |
| Complete-template placement and rotation | U for the Layout Editor meaning | F | F | F | — | U | F | [Product vision](PRODUCT_VISION.md#subsequent-programme-tracktemplate-layout-editor); existing turnout host placement is a different bounded legacy workflow | Future |
| Connected placement, extension, attach and detach | U for the Layout Editor meaning | F | F | F | — | U | F | [Product vision](PRODUCT_VISION.md#subsequent-programme-tracktemplate-layout-editor); no accepted connected-layout fixture found | Future |
| Constituent template geometry editing | U | F | F | F | F where later validation requires it | U | F | [Product vision](PRODUCT_VISION.md#subsequent-programme-tracktemplate-layout-editor); no accepted implementation fixture found | Future |
| Fixed-end fitting and connected-layout solving | U | F | F | F | F where later validation requires it | U | F | [Product vision](PRODUCT_VISION.md#subsequent-programme-tracktemplate-layout-editor); no accepted solver fixture found | Future |

## Evidence limits and maintenance

`C` never widens the evidence named in its cell. In particular, the accepted
Coin and transient exact-geometry results cover the B16 Entry/Exit transition
slice, not a shared renderer, complete curve family or whole layout. A legacy
`C` does not mean that the capability has migrated.

The spacing-matched Entry/Exit row is confined to the accepted bounded
centreline, transition-record and private-development DXF slice. It does not
establish general track widening, a shared renderer, complete rail,
sleeper/timber or chair presentation, manufacturing geometry, output
equivalence, production clearance or any Phase 6 exit beyond D-P6-002's
bounded transient-object acceptance.

The [tests with the installed Addon](current/PHASE_EVIDENCE.md#exit-10-4-offline-validation-matrix)
used different commits. Each result applies only to the tested Addon,
host profile, input and export software. The
[Docker test](current/PHASE_EVIDENCE.md#oci-in-job-routine-admission-panel)
includes only XO-001 SVG with CSV on. The effect of the
[Coin diagnostics](current/PHASE_EVIDENCE.md#edit-transition-and-coin-findings)
on the preview is unknown.

`Core Generate SET-001` and `Selected Export XO-001` each use one format
at a time. CSV is optional. Keep the [dependency manifest](current/PHASE_EVIDENCE.md#phase-10-set001-export-identity-panel)
with SET-001.

Output keeps private-development status. Project status stays
`unknown`. The [B8 model](current/PHASE_EVIDENCE.md#build-b8-reference-turnout-in-the-workbench)
has `reference-only` status. The chair tests give no clearance for physical
fit, production or publication.

Update this matrix only from accepted repository evidence. Use `U` when a
source search or general product description cannot establish a tested
capability. Keep phase/exit changes in [PROJECT_PLAN.md](PROJECT_PLAN.md),
tranche evidence in [current/PHASE_EVIDENCE.md](current/PHASE_EVIDENCE.md), and
future programme scope in [PRODUCT_VISION.md](PRODUCT_VISION.md).
