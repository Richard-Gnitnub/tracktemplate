# Phase 11 Opening Record

Status: **Phase 10 is Complete at 5/5 under D-P10-012. Phase 11 is Open at 1/7 under D-P11-003. Under D-P10-009, the D-P6-008 improvement condition for the tested Entry/Exit edit is no longer necessary.**

The [project plan](../PROJECT_PLAN.md) gives the current phase status.
The [Phase 10 closeout](../history/phase-closeouts/PHASE10_CLOSEOUT.md#phase-10-closeout-panel) gives the owner's decision.
The [Phase 9B closeout](../history/phase-closeouts/PHASE9B_CLOSEOUT.md#phase-9b-closeout-panel)
and the Phase 9B records below give the accepted results and their limits.

<a id="phase-11-opening-panel"></a>

## D-P11-001 Phase 11 opening panel

Richard starts Phase 11 at 0/7 on 2026-12-14. All seven exits are Pending.

> Cool, $tracktemplate-continue. I approve opening Phase 11 at 0/7. Record the Level 3 decision, get independent review, merge once CI passes and sync main. Keep #408 separate. No FreeCAD run yet.

Richard was the panel chair and made the decision. Codex (`/root`) gave
the evidence to the panel. The independent reviewer `/root/p11_risk`
examined the evidence and risks. The panel recommendation is
**Proceed with bounded conditions**. No panel member gave a different
recommendation. There is no new exception.

The panel used protected `main` at `c0043716577b5ec0e48e1f949a59c8574579a703`.
It examined the five accepted exits in the
[Phase 10 closeout](../history/phase-closeouts/PHASE10_CLOSEOUT.md#phase-10-closeout-panel),
the [CI results](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/49380419428)
and the [XO-001 results](#oci-in-job-routine-admission-panel).
The panel did not change the control effectiveness for any of the
[24 risks](risks.json). All risk owners and deadlines stay the same.

| Condition | Owner and deadline |
| --- | --- |
| Keep the seven Workbench commands and the change limits in [D-P10-007](#phase-10-beta-feature-freeze-panel). Keep the [beta limits](#phase-10-beta-exit-acceptance-panel), Flatpak compatibility, previous evidence and B15 for comparison and rollback. | Integration and QA owners, before each change. |
| Keep the Docker test in [D-GOV-033](#oci-in-job-routine-admission-panel) for XO-001 SVG with CSV on. Keep its limits and requirements for evidence. | Validation owner, before each test. |
| The last record of a complete restore is for 2026-10-07. The deadline for the next complete restore was 2026-11-07. The drill on 2026-11-30 included only selected worktrees. | Recovery owner, PR-13. The [restore drill](../RECOVERY_AND_BACKUP.md#backup-cadence-and-retention) for the complete scope is still necessary. Do the drill each month and again at the Phase 11 gate. |
| Do all necessary tests. Repeat the performance tests. Make sure that two assemblies of the Addon give the same result. Check the rights for the exact version. | QA and release owners, before acceptance of the version proposed for release. |

The version for release and its test results are still unknown.

After CI gives a PASS result for the specified commit, merge only the opening record.
Do not include issue #408 in this work. Do not start FreeCAD or the test matrix.

This decision gives no authority for a change to the scope or for a migration.
Keep the previous routes. Do not supply the Docker image or release the Addon.

## Phase 11 exit conditions

The seven criteria below are from the
[accepted plan](https://github.com/Richard-Gnitnub/tracktemplate/blob/d5a3db45ab68a192e3d37f9fad5deb9f66f7de81/reference/PROJECT_PLAN.md#L1089-L1099).

| Exit | Criterion from the accepted plan | Status |
| --- | --- | --- |
| 11-1 | Zero known correctness, data-loss, document-corruption, migration-corruption, or production-export defects in supported workflows. | Pending |
| 11-2 | Zero open blocker/critical defects; any accepted lesser issue is documented with impact and workaround. | Pending |
| 11-3 | No release-critical workflow is represented only by an unperformed test. | Pending |
| 11-4 | All required automated, FreeCAD headless, real-GUI, persistence, exact-output, rollback, and performance checks pass. | Pending |
| 11-5 | The artifact installs and runs from its documented package without relying on the development checkout. | Evidenced |
| 11-6 | Version, source commit, build inputs, artifact checksum, validation evidence, and known limitations are traceable. | Pending |
| 11-7 | The user explicitly accepts the evidence and authorises creation/publication of the release candidate. | Pending |

<a id="phase-11-rc1-qualification-input"></a>

## Proposed RC1 qualification input

The proposal for RC1 on 2026-12-14 uses the unchanged Addon `0.1.0` in
[D-P10-010](#phase-10-beta-addon-admission-panel). It keeps the
[seven Workbench commands](#phase-10-beta-feature-freeze-panel) and their limits.
Phase 11 stays Open at 0/7. All seven exits are Pending.

The [assembly inputs](../../tools/development_addon/beta_candidate.json)
identify the source commit `953d33ce368a8be4a273eb15c70e6970361c1922`
and the fixture commit `d30d2569e945c64646ee6f3dfd9d97bf28cd8ff7`.
The installed manifest identifies the fixture commit. The manifest SHA-256 is
`6109fd3f469db01c809812251cb1cea5327ce9d6a95e431349118f4521bacf5f`.
The byte sizes and hashes for all 158 files agreed with the manifest.

Of these files, 157 were the same on protected `main` at
`08ac34eb2993329b6eef35d262cdf31c0e1d2613`. Only the compatibility contract
in the Addon includes the host profile for Flatpak FreeCAD `1.1.4 R45039`.
For the saved host data, the evaluator gave `qualified` with this contract
and `unqualified` with the [repository contract](../contracts/phase1-compatibility.json).
The proposal keeps manual installation and the two Flatpak commits in D-P10-010.

The [Phase 10 export tests](#exit-10-4-offline-validation-matrix)
used previous Addons. For all four XO-001 formats and SET-001 SVG, STL and STEP,
157 of the 158 files were the same as in the Addon for RC1. Only the compatibility contract was different.

The [SET-001 DXF test](#set-001-dxf-export-in-the-workbench) used 154 files from `c11e195`.
The proposed Addon has four more files and six files with changes.
The changes include the host profile, human interface and export software.
These file checks give no RC1 test result.

| Exit | Existing evidence and limits | Evidence still necessary |
| --- | --- | --- |
| [11-1](#phase-11-exit-conditions) | [D-P10-006](#phase-10-exit-4-acceptance-panel) keeps the failures, diagnostics and decision on the Edit menu. | Check each supported workflow for the defects in 11-1. Show that there are no known defects of these types. |
| [11-2](#phase-11-exit-conditions) | None of the 21 open GitHub issues had a blocker or critical label. The [24 open risks](risks.json) are in the risk register. | Examine each defect. Close all blockers and critical defects. Record the effect and workaround for each lesser issue that the owner accepts. |
| [11-3](#phase-11-exit-conditions) | [D-P10-005](#phase-10-exit-1-acceptance-panel) gives the tests and inputs for each command. The [Docker test](#oci-in-job-routine-admission-panel) includes only XO-001 SVG with CSV on. | Identify an applicable test result for each workflow necessary for release. Include the real GUI and supported upgrades of legacy documents. |
| [11-4](#phase-11-exit-conditions) | The [Phase 10 matrix](#exit-10-4-offline-validation-matrix) gives results for the specified sources, hosts and inputs. The [Track 2 limits](#phase-9b-exit-6-acceptance-panel) apply only to cold journeys. [D-P10-009](#phase-10-entry-exit-response-acceptance-panel) applies to one Entry/Exit edit. | Get PASS results for the full matrix, with automated, FreeCAD headless, real GUI, persistence and cache checks. Compare the exact output for each format. Check failures, rollback and cleanup for each format. Do the cold and warm tests for Edit and for Edit through export again. Record the medians and ranges. Check the applicable performance limits. |
| [11-5](#phase-11-exit-conditions) | The [first start](#phase-10-private-addon-first-start) showed the menu and opened a copy of the 360 mm Exit. The [operator guide](../OPERATOR_GUIDE.md) refers to previous tests. These tests include the [Addon Manager upgrade](#two-routes-for-addon-installation). | Make the necessary changes to the instructions for this Addon. Check the instructions. Show that a clean installation operates without the development checkout. Identify the [B8 inputs](#build-b8-reference-turnout-in-the-workbench) that the user supplies. Check the external chair package and S1 fixture without development data or saved shapes. Keep the [chair limits](#phase-9b-exit-3-acceptance-panel). |
| [11-6](#phase-11-exit-conditions) | [PR #394](https://github.com/Richard-Gnitnub/tracktemplate/pull/394) gave the same manifest as the beta. [PR #411](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/49385390712) gave 238 standalone PASS results for the same Git tree as the commit on `main` in this check. | Freeze the version, source, schema, public API and distribution procedure. Compare the results of two clean assemblies of the Addon. Record the inputs, package checksum, results, limitations and release notes. Check output sources, rights, licences, notices and dependency manifests for this version. |
| [11-7](#phase-11-exit-conditions) | [D-P10-011](#phase-10-beta-exit-acceptance-panel) accepts the beta only. | Richard must accept the evidence and give explicit authority to make and publish RC1. |

The [package file](../../tools/development_addon/package.xml) names the
Workbench `TrackTemplate (Development)`. The version for release stays unknown.

The Addon does not contain the [source record](../PROVENANCE.md)
or the [licensing policy](../LICENSING_BOUNDARIES.md). The user must have
access to these two documents from the links in [NOTICE.md](../../NOTICE.md).

Keep B15 for comparison and rollback. The [restore drill](../RECOVERY_AND_BACKUP.md#backup-cadence-and-retention)
for the complete scope in PR-13 stays necessary. Do the drill each month
and again at the Phase 11 gate.

The [Phase 11 plan](https://github.com/Richard-Gnitnub/tracktemplate/blob/d5a3db45ab68a192e3d37f9fad5deb9f66f7de81/reference/PROJECT_PLAN.md#L1063-L1099)
gives the full requirements. This check used no new assembly of the Addon or FreeCAD test.
The check gives no authority for execution, output clearance, publication or release.

## RC1 defects and workflow coverage for Exits 11-1 to 11-3

The offline check on 2026-12-15 used the [input for RC1](#phase-11-rc1-qualification-input)
and protected `main` at `b5a9003d55c8523349ffea98e033348f0d21df1a`.
The [seven commands](#phase-10-exit-1-acceptance-panel) have previous test results.
Of the previous FreeCAD tests, only the [manual first start](#phase-10-private-addon-first-start) used this Addon.
FreeCAD showed the menu and opened a 360 mm Exit. The test did not use the commands.

**11-1 and 11-2.** The check found no evidence of a known open error of the types in
[11-1](#phase-11-exit-conditions). It found no open blocker or critical error in these workflows.
The check included the results and 20 of the 21 open GitHub issues. It did not include issue #408.
The [24 risks](risks.json) keep their status.

The check found no “accepted lesser issue” in these workflows.
The effect of the diagnostics in the table is unknown.
Before the owner accepts a “lesser issue”, record its effect and a workaround that the tests show is correct.

| Finding | Effect and disposition |
| --- | --- |
| [Edit Transition](#reviewed-edit-transition-and-coin-result) | The [operator guide](../OPERATOR_GUIDE.md#transitions) does not tell the user to select the preview. The [test](../../tests/freecad_gui_validate_development_transition_editor.py) opened Edit, selected a preview element with the API and opened Edit again. In the offline [selection check](../../tracktemplate/freecad_composition.py) for Entry and Exit, Apply was available for one simulated preview element with the correct identity. Apply was not available for the full object or two elements. After FreeCAD opened the file again, the Coin method `setDisplayMode` rejected two requests with empty strings. The effect on the preview is unknown. |
| [Exports](#exit-10-4-offline-validation-matrix) | The XO-001 SVG test gave five `hasher mismatch` messages. The checks of the paths and the CSV file gave PASS results. The bytes in the SET-001 SVG, STL and STEP files were different from those in the previous output. The checks of the page, mesh and bounds are not sufficient to show that the output is equivalent. Compare the geometry. |
| Previous FAIL results | Keep the [closed finding about the Edit menu](#edit-transition-and-coin-findings) and the record of the difference in the host profile. Keep the six FAIL results before export. The corrected SET-001 STL, XO-001 SVG and XO-001 STL tests gave PASS results. The [FAIL result for LMS STEP](#lms-chair-record-and-templot-development-panel) does not apply to these workflows. |
| Issues | #213 and #215 are about resources and the previous human interface. #187 and #216 are about physical fit and the selection of chairs. #220, #230 and #266 are about tests. The other 13 issues are about proposals, research or documentation. None of the 20 issues shows an error in this Addon. |

**11-3.** The [238 standalone checks](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/49481373482)
gave PASS results on the same Git tree. The [14 workflow families](../contracts/phase1-workflow-coverage.json)
include station, spacing, host, timber, crossover and chair tests.
Keep the [previous evidence and limits](../CAPABILITY_MATRIX.md#matrix) for these workflows.
Use the checks in the table for RC1 qualification.
It is not necessary to examine the closed finding about the Edit menu again.
It is not necessary to do the tests again with the versions that gave FAIL results.

| Workflow | Tests to do again on RC1 | Missing evidence |
| --- | --- | --- |
| [Create and Edit Transition](#create-transition-in-the-workbench) | Use Create Transition to make a 420 mm Exit. Do a check of Undo and Redo. Use Edit Transition to change the length to 360 mm. Use Save As. Open the file again. Do a check of the identity and length. | Include Entry. Use the mouse to select the preview element. Start Edit Transition again to read the selection. Before and after you open the file again, examine the identity, Apply and the geometry that FreeCAD shows. |
| [Validate Transition](#validate-transition-in-the-workbench) | In the same test, make sure that Validate Transition is available only when you select the transition. Include checks before selection and after you remove the selection. | Use the corrected menu to start Validate Transition. Do a check of the centreline, the active document and the cleanup. The previous test gave 359.997 mm for the file with SHA-256 prefix `0cd0280b5ed3`. The first start used the file with prefix `55c166fd3b33`. |
| [Create B8](#create-b8-turnout-in-the-workbench) and [Build B8](#build-b8-reference-turnout-in-the-workbench) | Use the same straight Normal B8 and the two specified inputs. Do a check of application cancellation. Make sure that the source data do not change. | The previous Create test cancelled the directory selection. Complete Build from the new record. After Save, open the file again. Make sure that the file contains 98 chairs, 16 rail parts and 32 timbers. |
| [Core Generate SET-001](#set-001-dxf-export-in-the-workbench) | With CSV off, do a check of five DXF files, five SVG files, one STL file and two STEP files. | In each [manifest](../../tracktemplate/adapters/freecad/set001_export.py), examine the hashes for the installed files, the export software and the output files. The [STEP test with CSV on](../../tests/validate_set001_export_route.py) used standalone Python. Use the installed Addon to do the STEP test with CSV on. |
| [Selected Export XO-001](#installed-xo-001-svg-and-step-exports) | In the document tree, select XO-001 Integrated Cutting Profile. Examine the warning and the confirmation. Use SVG with CSV on. Use DXF, STL and STEP with CSV off. | Compare the five closed SVG paths at 1:1, the CSV entries, the DXF lines and the linked solid. Examine the diagnostics. The [Docker test](../../tools/stage_xo001_svg_workbench.py) uses a different Addon manifest. |

Use [one format at a time](#phase-9b-exit-1-acceptance-panel) with the same document state.
For each format in 11-4, do the exact output checks. Do the tests for errors in each format.
Include changes to the source, errors in the export software and [publication without replacement](#phase-9b-exit-5-acceptance-panel).
After an error, make sure that the software restores the previous state.
Do a check of cleanup for each format.

The [Phase 4 fixture](../history/phase-closeouts/PHASE4_CLOSEOUT.md#phase-4-closeout-panel)
applies only to `plain-line-spacing-matched-transition-intent` on copies.
The [migration test](../../tests/freecad_validate_phase4_plain_line_transition_migration.py)
uses the checkout and its host contract. Before you claim that the upgrade is available,
make sure that the family and host profile have approval.
Do the [detection, assessment and migration checks](../VALIDATION.md) again with B14,
synthetic B15 and mixed inputs. Do the migration test in headless FreeCAD and in the GUI.

Make sure that the source stays the same.
Make sure that the migration uses one transaction.
Do a check of the identity, Undo and Redo.
After Save, open the file again to examine the data.
Make sure that the software rejects a duplicate identity.
After the simulated B14 write error, make sure that the software restores the previous state.

An Addon update gives no evidence of document migration.

Keep the legacy chair bodies as a reference when you compare the results.
The [Phase 9A results](../history/phase-closeouts/PHASE9A_CLOSEOUT.md#phase-9a-closeout-panel)
for the chair definitions and the assisted S1 pilot have `reference-only` status.
The clean installation check with the external package and S1 stays with 11-5.

Exits 11-1 to 11-3 stay Pending. This check did not start FreeCAD or change project authority.

## RC1 Transition and straight B8 checks

On 2026-12-15, Richard authorised three local tests for the
[11-3 workflows](#rc1-defects-and-workflow-coverage-for-exits-11-1-to-11-3).
Each test used FreeCAD `1.1.4 R45039` one time with limits of 4 GiB and 5 minutes.
The first and third tests used the [Addon for the RC1 tests](#phase-11-rc1-qualification-input) without changes.
The second test used a copy with one change to the display mode method.

**Transitions.** The first two tests gave PASS results for **Create Transition**, **Undo** and **Redo**.
In each test, the test software used the mouse in [Clarify Selection](../OPERATOR_GUIDE.md#transitions) to select the centreline.
The test software then started **Edit Transition** again.
The length changed from 420 mm to 360 mm for Exit and from 420 mm to 300 mm for Entry.

After FreeCAD opened each file again, the transition had its initial identity and the new length.
The test software used the API to select the full transition object.
**Validate Transition** reported 359.997 mm for Exit and 299.998 mm for Entry.
FreeCAD closed the two temporary documents in each test.

The first test gave a PASS result with four `unknown-coin-view-mode` errors.
The independent review of this test gave `PASS WITH FINDINGS`.
The [previous Phase 10 test](#reviewed-edit-transition-and-coin-result) recorded two empty strings.

For an empty string, the [changed method](../../tracktemplate/presentation/transition_coin_viewprovider.py)
uses the mode from `getDefaultDisplayMode()`. It rejects other unknown values.
The second test gave no Coin errors.
For each of the six images, the bytes were the same as in the first test.
The Addon in the first and third tests does not include this change.

**Straight B8.** The third test gave a PASS result. It used **Create B8 Turnout** and then
[**Build B8 Reference Turnout**](#build-b8-reference-turnout-in-the-workbench) on the new turnout.
When the test selected **Cancel** in the Qt directory dialog, FreeCAD did not make a document.

The test then supplied the directory path.
**Build B8 Reference Turnout** made a different document.
The data for the source turnout and the two input files did not change.
After FreeCAD opened `B8Reference.FCStd` again, the model had 98 chairs, 16 rail parts and 32 timbers.
All 138 shape files were the same as those in the reference model with SHA-256 prefix `773671671bd7`.

**Independent reviews.** All three tests gave PASS results for the cleanup checks.
The logs include the messages from GTK and Qt when FreeCAD started.
The USB backup includes the test results and the independent reviews.
The SHA-256 prefixes for the independent reviews, in the same sequence as the tests, are
`109dc78f6175`, `a29bf7d03b7c` and `1f14fffc3dce`.
Exit 11-3 stays Pending.

## D-P11-002 Internal RC1 package

<a id="phase-11-rc1-package-panel"></a>

On 2026-12-15, Richard gave approval for the change to the Addon for RC1 tests only.
Richard selected “Commit and integrate the repair, then update the RC1 package.”
Richard wrote

> lets do that

Richard was the panel chair and made the decision. Codex gave the evidence to the safety/risk panel.
The independent QA reviewer `/root/rc1_scope` examined the inputs and the risks.

The panel recommendation was **Proceed with bounded conditions**.
No one gave a different recommendation. All previous conditions stay the same.
The decision does not change the controls or control effectiveness for the [24 risks](risks.json).
The risk owners and deadlines stay the same.

For RC1 tests after this decision, use the [new inputs](../../tools/development_addon/rc1_candidate.json).
Their status is `internal-qualification-only`.
Do not use the [initial inputs](#phase-11-rc1-qualification-input) for these tests.
Keep the [approved beta](#phase-10-beta-addon-admission-panel) for rollback.

The Addon version stays `0.1.0`. The seven commands and the host profile for the Addon stay the same.

| Input | Identity |
| --- | --- |
| Source from [PR #414](https://github.com/Richard-Gnitnub/tracktemplate/pull/414) | `05eed03cf8e78135e3ddaf0c9314e018c6d160d2` |
| Git fixture with the FreeCAD host profile for the Addon only | `e3ac67357ee44cc39b643ab1bac360dd0bf6bc1f` |
| Necessary SHA-256 for the manifest | `2351fb3fd9b49963108650e5ac66569c40d662a7b1719309c742536de66926eb` |

The [second Transition test](#rc1-transition-and-straight-b8-checks) used a copy of the beta with the correction to the display mode.
Of the 158 files, only `transition_coin_viewprovider.py` changed.
The B8 test used the beta. These two tests did not use the new manifest.

| Owner | Condition |
| --- | --- |
| Integration | Before you make the Addon, make sure that [CI](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/49499431343) gave a PASS result for the specified commit. Make sure that protected `main` and the specified commit have the same Git tree. |
| Packaging | Use [the host profile for the beta](../../tools/development_addon/beta_candidate.json) with [`recreate_fixture`](../../tools/verify_beta_addon_candidate.py). Use [the tool](../../tools/build_development_addon.py) two times, each time in a different empty directory. Before you use the Addon, make sure that each manifest has the specified SHA-256. Compare all 158 files in each Addon with the files in the corrected test copy. Keep a copy of the Addon and the two manifests for independent preservation. |
| QA | Before a FreeCAD test, make sure that the two Flatpak commits are the same as in D-P10-010. Make sure that Richard gave approval for that test. |
| Recovery | The deadline for the full [PR-13 restore drill](../RECOVERY_AND_BACKUP.md#backup-cadence-and-retention) was 2026-11-07. Do the drill at this time. Do the drill again at the Phase 11 gate. |
| QA and rights | Before release, complete the [checks for Phase 11](#phase-11-exit-conditions). Include installation, product performance and the rights state for the specified version. |

Phase 11 stays Open at 0/7. This decision gives no approval to start FreeCAD,
publish RC1, change the host profile in the repository or accept a phase exit.

## RC1 installation and recovery

On 2026-12-15, two local tests on FreeCAD `1.1.4 R45039` gave PASS results after independent review.
Each test ran one time with limits of 4 GiB and 5 minutes.
The [PR-13 drill](../RECOVERY_AND_BACKUP.md#december-2026-restore-drill) completed the monthly restore.
The drill at the Phase 11 gate stays necessary.

**Exit 11-5.** The [direct installation](../OPERATOR_GUIDE.md#direct-installation) used the
[D-P11-002 Addon](#phase-11-rc1-package-panel).
The installed manifest and all 158 files agreed with those in the two Addon assemblies.
A different file test put the beta in `Mod` again after replacement.
The initial test could not move a read-only test directory. The test with a writable copy gave a PASS result.

For the first start, FreeCAD used a different profile with test preferences.
FreeCAD had no access to the development checkout.
The selector activated **TrackTemplate (Development)**. The menu showed **Edit Transition**.
FreeCAD read one Exit with identity `SET-001/curve-track/2/transition/exit` and length 359.9999999962357 mm.
The saved state and the document bytes did not change.

The logs contain the GTK and Qt messages from the two FreeCAD tests.
The cleanup checks gave PASS results for the two FreeCAD tests. The operator profile did not change.
The USB copy includes the two independent reviews. The receipt for the two tests has SHA-256
`54d09d2013d282c8666ab43ce53a20038a97ac6987fbb504ca782674772a7504`.

**External inputs.** In standalone Python, the installed Addon read the [B8 model and plan](../OPERATOR_GUIDE.md#straight-b8-reference-turnout).
The S1 test used only `s1-assembly-reference-package.json` and `s1-assembly-reference-manifest.json` as inputs.
The Addon read and wrote the same five chair components without the development checkout or saved shapes.
It rejected a different manifest. Production stayed blocked.

The [clean installation requirement](https://github.com/Richard-Gnitnub/tracktemplate/blob/d5a3db45ab68a192e3d37f9fad5deb9f66f7de81/reference/PROJECT_PLAN.md#L1077-L1079)
also includes the [assisted S1 pilot](../phase-evidence/S1_PILOT_PLAN.md#bounded-exit-9a-3-acceptance-under-d-p9-009).
The S1 test did not construct the S1 chair or examine it with the A0 rail.
At the end of this test, Exit 11-5 was Pending.

## S1 chair and rail in the installed RC1 Addon

**The S1 test for Exit 11-5 gave a PASS result in standalone Python.** On 2026-12-15, the [installed Addon](#rc1-installation-and-recovery)
made all five parts of the [S1 chair from D-P9-009](../phase-evidence/S1_PILOT_PLAN.md#bounded-exit-9a-3-acceptance-under-d-p9-009).
The test used Python `3.12.3` with the external package and its manifest.
The installed Addon had no access to the Git worktree, source evidence or files with FreeCAD shapes.

The initial test for `49c72c2` gave an error because `ChairBaseResearchResult` has no `role`.
The corrected test gave the same results for the installed Addon and `49c72c2`.
At 1:1 and 1:76.2, the test compared 491 vertices, 968 edges and 487 faces.

A different test used the [rail checks](../../tests/validate_phase9a_chair_rail_interface.py) and the
[A0 rail](../phase-evidence/S1_PILOT_PLAN.md#s1-reference-comparison-criteria-under-d-p9-007).
The test examined nine relations between 24 different points and eight planes.
All 36 checks gave 0 for each value in `residuals_mm` and `model_residuals_mm`.

The 12 areas where the chair touched the rail agreed with the specified values.
The inner jaw touched the bottom of the rail head along an edge.
The key and the outer jaw kept their specified overlap.
The Addon rejected a change to the rail dimension `rail_web_face_top_from_rail_bottom_mm`.
The test found a shorter seat. In a different check, it found that the key had no `positive-top-ridge`.

An independent review gave a PASS result.
The file `summary.json` with the test results has SHA-256 `b7bb741958a8ac6a09132215ede7b25d9a2faec70b5f5ed0104d01ac032d2326`.

Six of the 25 files in the previous FreeCAD test changed. These include the FreeCAD adapter `chair_model_exact.py`.
The [previous FreeCAD result](../phase-evidence/S1_PILOT_PLAN.md#bounded-exit-9a-3-acceptance-under-d-p9-009) is applicable only to the software and inputs from that test.
The S1 test for RC1 used no FreeCAD process. The result gives no approval for physical fit or production.
The [decision](#phase-11-exit-5-acceptance-panel) records acceptance only for installation and operation in the test conditions.

## D-P11-003 Phase 11 Exit 5 acceptance panel

<a id="phase-11-exit-5-acceptance-panel"></a>

On 2026-12-15, Richard accepted [Exit 11-5](#phase-11-exit-conditions).
The [D-P11-002 Addon](#phase-11-rc1-package-panel) operated without access to the worktree.
Phase 11 stays Open at 1/7. The other six exits stay Pending.

> Cool, $tracktemplate-continue. Merge #416 and sync main. I approve closing Exit 11-5 on the reviewed evidence. Record the Level 3 decision, then tell me the next outcome for Phase 11. No FreeCAD run yet.

Richard was the panel chair and made the decision. Codex gave the evidence to the safety/risk panel.
The independent quality reviewer `/root/exit115_risk` examined the evidence and the risks.
The reviewer was in the same group of agents as Codex but did not make these changes.
The panel recommendation was **Proceed with bounded conditions**.

No one recommended a different decision. All previous conditions stay the same.

The safety/risk panel used protected `main` at `dfb06c6aba91717628a1151903bfa629f6d9320b`.
[PR #416](https://github.com/Richard-Gnitnub/tracktemplate/pull/416) changed only the technical documents after the tests at `24c1705`.
The [operator guide](../OPERATOR_GUIDE.md#direct-installation) gives the steps from the test.

- Both assemblies and the [direct installation](#rc1-installation-and-recovery) had the same manifest and the same 158 files.
- At the initial start, Flatpak FreeCAD `1.1.4 R45039` used different user data with the values for this test.
  FreeCAD showed the Workbench and read the file with the 360 mm Exit. The file did not change.
- The installed Addon used the external B8 and [S1 inputs](#s1-chair-and-rail-in-the-installed-rc1-addon) in standalone Python.
  The S1 test used no files with FreeCAD shapes. The test did not construct the chair in FreeCAD.

For PR-19 and QA-R05, this evidence is only for the “Direct installation” procedure and operation in this test.
The test did not use Addon Manager or replace a previous version of the Addon.
All [24 risks](risks.json) stay Open. The control effectiveness, risk owners and deadlines stay the same.

| Owner | Condition and deadline |
| --- | --- |
| Packaging and QA | Before each test, make sure that the manifest, the host profile and the external inputs are correct. Keep the beta for rollback. Keep B15 to compare the results. |
| Workflow owners and QA | Before acceptance of 11-3 and 11-4, complete the applicable [workflow and output checks](#rc1-defects-and-workflow-coverage-for-exits-11-1-to-11-3). Include rollback, cleanup and product performance. |
| Packaging and rights | Before acceptance of 11-6, make sure that the version, source commit, assembly inputs and hashes for the Addon are correct. Also make sure that the evidence, limitations and rights state for this Addon are correct. |
| Recovery | For PR-13, do the next [restore drill](../RECOVERY_AND_BACKUP.md#december-2026-restore-drill) by 2027-01-15. Do this test again at the Phase 11 gate. |

RC1 stays `internal-qualification-only`. The S1 chair stays `reference-only`.
This decision gives no approval to start FreeCAD, publish RC1 or change the seven commands.
It gives no approval for physical fit, production output or a migration.

## RC1 output tests for Exits 11-3 and 11-4

On 2026-12-15, each of the nine tests in the table gave a PASS result after independent review.
The results apply to `Core Generate SET-001` and `Selected Export XO-001`. Exits 11-3 and 11-4 stay Pending.

The local tests used the installed [D-P11-002 Addon](#phase-11-rc1-package-panel) in FreeCAD `1.1.4 R45039`.
Each test used a copy of the input for that command and one type of output.
The test software simulated the selection of the directory and supplied the path.
The tests did not include manual selection of the directory.
The limits for each test were 4 GiB and five minutes.

| Command input | File type | CSV | Total files | SHA-256 of the independent review receipt |
| --- | --- | --- | --- | --- |
| SET-001 | STEP | On | 4 | `bb8c57a40db1578803ce2df7f58d1a71a8714a22df08b38a562f08333e7dea9a` |
| SET-001 | STEP | Off | 3 | `ebe5bb51c88fa2d5b347808048c1bee09046e89a495914c488551dc93975f92b` |
| SET-001 | STL | Off | 2 | `59f68bfeef25e16f8983f85479a8b9a820a8ebf71a137f7ae8a37bd5aca4d5bf` |
| SET-001 | DXF | Off | 6 | `e00b433ab9ea797e8e648f162f0af1df032b2f2bdfebcf5ccac2f11d54ff412a` |
| SET-001 | SVG | Off | 6 | `a933ca9a2dd1c9f5e177d6521c233ee0ff893e6843c4259170ae3629c56c9d94` |
| XO-001 | SVG | On | 2 | `816b02c17050a686ea1e2a83878fb70dbfea9e0e93c26d3a4d16420b79b4bbf0` |
| XO-001 | DXF | Off | 1 | `f0a28fc24216412140e77814451941a90d81499816ee714f242b9a8be36689a7` |
| XO-001 | STL | Off | 1 | `90b65fd3a601d1813e50f758d69c0d40d79b9c260547f169d9023da67d6ad718` |
| XO-001 | STEP | Off | 1 | `d167e2f34f262802cbae164f647ecb05b37eceac89d4f4f093a5a5f72339d935` |

The nine PASS results included 19 files with shape data, five SET-001 manifests and two CSV files.
In each test, the command made all the files available in one directory operation.
The checks of the file hashes and cleanup gave PASS results.
The source, the previous output and the usual FreeCAD files `user.cfg` and `system.cfg` did not change.

The USB copy includes the results, the GTK and Qt diagnostics and the independent reviews.
The file `results.json` for the nine tests in the table has SHA-256
`e3b5fc79b859885314f347a29bb75576c32b7df6d50132315f7a964e7f503537`.

**Core Generate SET-001.** The checks of the ten items in `dependencies` gave PASS results for each `Core_Dependency_Manifest.json`.
With CSV off, the command did not prepare CSV entries or write a CSV file.

- FreeCAD read the two STEP files again in each STEP test. For each file, the value of `solids` was 2. The check `shape.isValid()` gave `True` for each file.
  Only the dates and times in `FILE_NAME` were different from those in the [Phase 10 files](#installed-set-001-step-export).
  The CSV file showed `Success` for the two STEP files. It showed `Skipped` for the `CuttingProfile` item and the two centrelines.
- For the STL file, the value of `facets` was 8,392. All 419,684 bytes were the same as in the [Phase 10 STL file](#installed-set-001-stl-export).
- Only the temporary object IDs were different from those in the [five DXF files](#set-001-dxf-export-in-the-workbench) and the [five SVG files](#installed-set-001-svg-export).

**Selected Export XO-001.** Each test used the document tree to select `XO-001 Integrated Cutting Profile`.
The tests included checks of the warning about chairs and the confirmation dialog.
The value of `default_cancel` was `true` (**Cancel**).

- The [SVG file](#installed-xo-001-svg-and-step-exports) had five closed paths at a scale of 1:1.
  The tests included a check of `Export date and time` and a check of `Full export path`.
  All other data in the two CSV entries agreed with the Phase 10 data.
  The test software recorded five `hasher mismatch` diagnostics. The cause is unknown.
- The 2,331 `LINE` items in the [DXF file](#installed-xo-001-dxf-export) had the same shape data and sequence as the Phase 10 items.
- For the [STL file](#installed-xo-001-stl-export), the value of `facets` was 9,320. All 466,084 bytes were the same as in the Phase 10 file.
- FreeCAD read the [STEP file](#installed-xo-001-svg-and-step-exports) again. The value of `solids` was 3.
  Only the date and time in `FILE_NAME` were different from those in the Phase 10 file.

**First STEP test for XO-001.** The output and cleanup checks gave PASS results.
The test software then gave a FAIL result with the diagnostic `A FreeCAD session is active`.
It did not identify the process.
The independent review identified a `fixture-or-harness-defect` in the diagnostic data.
The first review result stays `BLOCKED` (SHA-256 prefix `ca734d849dfa`).

Richard gave approval for one more test with a different `FreeCADCmd` process active.
This process operated at the same time as the Workbench. No process from the test stayed active.
The table gives the result of this second test. The cause of the first FAIL result is unknown.

**Checks without FreeCAD.** All 32 checks gave PASS results.
In each check, the command made no new files available. It kept the previous output and removed the temporary files.

- Ten checks for SET-001 STEP and STL included file errors, changes to the input and an output directory that was already there.
  For the independent reviews, the SHA-256 prefixes for STEP were `02960a08bd9f` with CSV on and `c0f6508ab266` with CSV off.
  For STL, the SHA-256 prefix was `16b201ea67b5`.
- For the other six tests in the table, six checks simulated errors in the functions that write the output files.
  Two checks used changes to the SET-001 input. Four checks simulated errors during the XO-001 source check.
  In six checks, the test made the output directory before the command used `renameat2`.
  In four checks, the test removed the XO-001 selection. The independent review has SHA-256
  `a031d34acb4a84e0a1f1817c4f29572c0ce26b46ad6d7bccba844fa6ef4e0f19`.

**Exit assessment.** Under [D-P11-003](#phase-11-exit-5-acceptance-panel), the applicable checks of “rollback, cleanup and product performance” are necessary before acceptance of each exit.

- **11-3.** All seven commands have GUI test results.
  The [Transition and B8 tests](#rc1-transition-and-straight-b8-checks) used manifests different from the RC1 manifest.
  All 158 files in the corrected Transition copy agreed with the files in RC1. For B8, only `transition_coin_viewprovider.py` was different.

  The [migration test](#rc1-defects-and-workflow-coverage-for-exits-11-1-to-11-3) applies only to copies of one family of documents.
  The evidence does not show that this migration is available in RC1 on the specified host profile.

- **11-4.** The 32 checks do not show that FreeCAD can put an `App.Document` in its previous condition after an error.
  For the [RC1 assessment](#phase-11-rc1-qualification-input), it is necessary to compare this version with the applicable test results.
  These include results for “automated, FreeCAD headless, real GUI, persistence and cache checks”.

  The time for an output test does not give the time for Edit or for Edit through Export.
  The medians and ranges for more than one cold journey and more than one warm cycle are necessary.
  The [Track 2 limits](#phase-9b-exit-6-acceptance-panel) apply only to the cold journeys.

## RC1 migration and Transition persistence in `FreeCADCmd`

On 2026-12-15, one local test used the installed [RC1 Addon](#phase-11-rc1-package-panel) in FreeCAD `1.1.4 R45039`.
The [test software](../../tools/rc1_headless.py) at `e932dae` gave four PASS results.
The independent review gave the same results for detection, assessment, migration and Transition persistence.

The [migration test](../../tests/freecad_validate_phase4_plain_line_transition_migration.py) used copies of B14, synthetic B15 and mixed documents.
Only `plain-line-spacing-matched-transition-intent` was in scope.
The software added the Entry and Exit records in one transaction for each of the three types of document.
The checks of identity, `Undo` and `Redo` gave PASS results. The software rejected duplicate identities.
After FreeCAD saved and opened each copy again, the records agreed with the data before `Save`.

A simulated error during the second write to a different B14 copy left that copy and its history unchanged.
All source files stayed unchanged.

The limits were 4 GiB and five minutes.
The command to stop the timer and service gave code `5`. The message for the service included `not loaded`.
The timer and service both had `ActiveState=inactive`. FreeCAD closed all test documents. No test process stayed active.
The independent review has SHA-256 `566da4c88b37f165da949c66cac632c4d8cf07f0c9f58e092f1f3fd3fdfb59e4`.

The [GUI test](#rc1-migration-in-the-freecad-gui) gives the result for the same migration in FreeCAD.
Exits 11-3 and 11-4 stay Pending. This result gives no approval to migrate a user's document.

## RC1 migration in the FreeCAD GUI

On 2026-12-15, the independent review of the [migration test](../../tests/freecad_validate_phase4_plain_line_transition_migration.py) gave **PASS WITH FINDINGS**.
One local test at `93128e6` used the installed [RC1 Addon](#phase-11-rc1-package-panel) in FreeCAD `1.1.4 R45039`.
The value of `window_visible` was `true`. The limits were 4 GiB and five minutes.

The test software used the same 44 `assert` statements as in `FreeCADCmd`.
For each copy of a B14, synthetic B15 or mixed document, one `Undo` removed the Entry and Exit records.
One `Redo` put the Entry and Exit records back. The Addon rejected duplicate identities.
After `Save`, FreeCAD opened each copy again. The data agreed with the data before `Save`.

A simulated error during the second write to a different B14 copy left that copy and its history unchanged.
All source files stayed unchanged. FreeCAD closed all test documents. No test process stayed active.
After the command to stop the timer and service gave code `5`, the two values of `ActiveState` were `inactive`.

**Finding for Exit 11-4.** The command output contained 33 errors with the text `<class 'NameError'>: name 'Gui' is not defined`.
In a test without FreeCAD, `runpy.run_path` used a temporary `__main__`.
This `__main__` did not contain `Gui`. The command output does not show which FreeCAD operations had this error.
The cause and the effect on the GUI are unknown.

The tests apply only to `plain-line-spacing-matched-transition-intent` on copies.
They do not show that an operator can start a migration from the Workbench.

The independent review has SHA-256 `e125910bcc5fd28b13ec8d1ab2c5393b3ef9c751abc8833aeff6b845c3048da8`.

## Exit 11-4 test with the corrected launcher

On 2026-12-15, the independent review gave **PASS** for one local [migration test](../../tests/freecad_validate_phase4_plain_line_transition_migration.py) in FreeCAD `1.1.4 R45039`.
The [launcher](../../tools/freecad_bridge/transition_migration.py) in [PR #422](https://github.com/Richard-Gnitnub/tracktemplate/pull/422) at `07c30f6` supplied `Gui` to the temporary `__main__`.
The 164 inputs included the same [RC1 Addon](#phase-11-rc1-package-panel). The value of `window_visible` was `true`.

The test used copies of the B14 file and of two files that `_write_synthetic_source` made (B15 and B14 with B15).
All 44 `assert` checks were the same as in the [initial test](#rc1-migration-in-the-freecad-gui) and gave PASS results.
None of the 33 previous `Gui` errors occurred again.
The command output contained the two diagnostics `Failed to load module "xapp-gtk3-module"` and `Qt: Session management error: Could not open network socket`.
The test did not change any source file. No test process stayed active.

This result is only for `plain-line-spacing-matched-transition-intent` on copies. Exit 11-4 stays Pending.
The independent review has SHA-256 `d08c47feeaaf0831848e0a5dd4b67885471c8857e2ac1878c5656e870d5dcd09`.

## Exit 11-4 check after a SET-001 DXF error

On 2026-12-16, the independent review gave **PASS** for one local [“real-GUI” test of “rollback”](#phase-11-exit-conditions) in FreeCAD `1.1.4 R45039`.
The test used the installed [RC1 Addon](#phase-11-rc1-package-panel) and a copy of the [SET-001 input](#rc1-output-tests-for-exits-11-3-and-11-4) with SHA-256 prefix `82b896b3`.
The test software supplied the directory. It recorded `[]` for `selection_before` and `null` for `preselection_before`.

With `Include CSV inventory` off, `Core Generate SET-001` wrote two DXF files to a temporary directory.
The test software simulated an `OSError` after the command wrote the second file.
FreeCAD showed `not-published`. The command made no new files available.

The five previous DXF files and their manifest kept the same bytes and identities.
For the two temporary `App.Document` objects, `temporary_documents_closed` was `true`. The command removed the temporary directory.

After the error, `ActiveDocument` was the source `App.Document`.
The source file and the data for each object and its `ViewObject` did not change.
The checks of `UndoCount`, `UndoNames`, `RedoCount` and `RedoNames` showed no change.
The command was available after the error. For `RailwayCurveSettings`, the result of `getEditorMode("Label")` did not include `ReadOnly`.

After the error, the test software did not change the source `App.Document` or use `Save`.
It did not use `openDocument` again. The result is only for this error. Exit 11-4 stays Pending.
The independent review has SHA-256 `be7e3aabf0b20871d26898b60531ee5ad74a3633cd825c9d42aea90fd45c81ee`.

## Exit 11-4 check with a directory at the path for SET-001 DXF output

On 2026-12-16, the independent review gave **PASS** for one local [“real-GUI” test](#phase-11-exit-conditions) of [“publication without replacement”](#phase-9b-exit-5-acceptance-panel) in FreeCAD `1.1.4 R45039`.
The installed [RC1 Addon](#phase-11-rc1-package-panel) was the same as in the [previous test of a DXF error](#exit-11-4-check-after-a-set-001-dxf-error).
This test used a copy of the same input.
The test software supplied the path for `Select Core Generate output folder`. It recorded `[]` for `selection_before` and `null` for `preselection_before`.

With `Include CSV inventory` off, `Core Generate SET-001` wrote five DXF files and their manifest to a temporary directory.
The test software used the two end points of each of the 6,296 `LINE` items in sequence to calculate the hashes.
These hashes agreed with those for the [previous DXF output](#rc1-output-tests-for-exits-11-3-and-11-4).
The ten items in `dependencies` agreed with those in the previous manifest.

The test software then made the output directory and put `competing.txt` in it.
The command used `renameat2` one time. The result was `EEXIST` (17).
FreeCAD showed `not-published`. The command made no new files available.

The output directory and `competing.txt` kept their identities. The bytes in `competing.txt` did not change.
The five previous DXF files and their manifest kept the same bytes and identities.
For the five `temporary_document` entries in `writer_calls`, `temporary_documents_closed` was `true`. The command removed the temporary directory.

After the error, `ActiveDocument` was the source `App.Document`.
The source file and the selection did not change. The data for each item in `Objects` and its `ViewObject` did not change.
The checks of `UndoCount`, `UndoNames`, `RedoCount` and `RedoNames` showed no change.
The command was available. For `RailwayCurveSettings`, the result of `getEditorMode("Label")` did not include `ReadOnly`.

After the error, the test software did not change the source `App.Document` or use `Save`.
It did not use `openDocument` again.
The result is only for this error. Exit 11-4 stays Pending.
The independent review has SHA-256 `d46a94311332ba423285c971ddfcec99f7be44cb8a2ab4279e7c9c7a047b6441`.

## Exit 11-4 check when the source changes after the command writes the SET-001 DXF files

On 2026-12-16, the independent review gave **PASS** for one local [“real-GUI” test](#phase-11-exit-conditions) in FreeCAD `1.1.4 R45039`.
The test used the installed [RC1 Addon](#phase-11-rc1-package-panel) and a copy of the [SET-001 input](#rc1-output-tests-for-exits-11-3-and-11-4) with SHA-256 prefix `82b896b3`.
The test software supplied the output directory. It recorded `[]` for `selection_before` and `null` for `preselection_before`.

With `Include CSV inventory` off, `Core Generate SET-001` wrote five DXF files to a temporary directory.
The test software used the two end points of each of the 6,296 `LINE` items in sequence to calculate the hashes.
These hashes agreed with those for the [previous DXF output](#rc1-output-tests-for-exits-11-3-and-11-4).
The five names in the `temporary_document` entries were not in the result of `app.listDocuments()`.
Then the test software changed `RailwayTrackCentreline_00.Placement`.
This change moved the `T01` centreline by +1 mm along X.

The diagnostic included `the prepared document changed during export.` FreeCAD showed `not-published`.
The command did not write a new manifest.
The command made no new files available and removed the temporary directory.
The five previous DXF files, their manifest and `previous.txt` kept the same bytes and identities.

After the error, `ActiveDocument` was the source `App.Document`. The centreline kept its new position.
The only entry for `Undo` was `SET-001 source change`. There was no entry for `Redo`.
The input file and the selection did not change.

The command was available. For `RailwayCurveSettings`, the result of `getEditorMode("Label")` did not include `ReadOnly`.
The test software did not use `Undo` or `Save`. It did not use `openDocument` again.

The result is only for this change at this step. Exit 11-4 stays Pending.
The independent review has SHA-256 `3ee34f8d79c80d11cf5b0074e5180107172d68941e04aafb3cc96651c40a3e4a`.

## B15 in `validate_phase9b_p_dependent_recalculation.py`

The [validator](../../tests/validate_phase9b_p_dependent_recalculation.py) uses `_legacy_code` to get the B15 bytecode for `is_any_generated_output`, `is_generated_group` and `remove_all_generated_outputs`.
The validator uses this result again only if the B15 path and all file bytes stay the same.
In one test, the validator used `_legacy_module` 132 times for the B15 file.
Each time, `_legacy_module` used `ModuleType` to make a new `_dependent_legacy_witness`.
The validator used `ast.parse` only one time for the B15 file.

On 2026-12-15, we did the local tests in three paired blocks. We started standalone Python `3.12.3` for each test.
All six tests gave the same PASS result. We measured the times only for this validator.

| Version | Median of `wall` in s (minimum to maximum) | Median of `cpu` in s (minimum to maximum) |
| --- | ---: | ---: |
| `f7d42c7` | 63.04 (61.71 to 63.82) | 63.03 (61.68 to 63.80) |
| With the change | 1.28 (1.20 to 1.30) | 1.25 (1.18 to 1.27) |

## B15 in `validate_rea_trackwork_workflow.py`

The [validator](../../tests/validate_rea_trackwork_workflow.py) uses B15 bytecode again only if the path and all file bytes stay the same.
For each of the 27 tests, [`checked_b15_source`](../../tests/validate_phase9b_rea_bc_consumers.py) made sure that the SHA-256 value of the B15 file was correct.
For each test, `build_railway_module` used `ModuleType` to make a new fixture. The validator used `ast.parse` only one time for the B15 file.

We did the local tests (2026-12-15) in three paired blocks. We started standalone Python `3.12.3` for each test of the validator.
All six tests of the validator gave the same 27 PASS results. We measured the times only for this validator.

| Version | Median of `wall` in s (minimum to maximum) | Median of `cpu` in s (minimum to maximum) |
| --- | ---: | ---: |
| `c6e3ab7` | 50.89 (50.58 to 50.90) | 50.87 (50.57 to 50.89) |
| With the change | 21.12 (21.04 to 21.12) | 21.08 (21.01 to 21.08) |

## B15 in `validate_rea_straight_consumers.py`

The [validator](../../tests/validate_rea_straight_consumers.py) uses B15 bytecode again only if the path, file bytes and selection of `ast.FunctionDef` items stay the same.
In the seven tests, the number of times that `ast.parse` read the B15 source decreased from 22 to 3.
With the change, `_straight_code` used `ast.parse` one time for `actual_functions` and one time for `railway_module`.
The [`station_fixture_source`](../../tests/validate_phase7_straight_route.py) fixture also used `ast.parse` one time.
The validator used `checked_b15_source` 12 times to make sure that the SHA-256 value was correct.

We did the local tests (2026-12-15) in three paired blocks. We started standalone Python `3.12.3` for each test of the validator.
All six tests of the validator gave the same seven PASS results. We measured the times only for this validator.

| Version | Median of `wall` in s (minimum to maximum) | Median of `cpu` in s (minimum to maximum) |
| --- | ---: | ---: |
| `9c9401a` | 49.34 (47.82 to 56.26) | 46.86 (45.13 to 48.96) |
| With the change | 27.88 (26.41 to 35.56) | 27.62 (26.32 to 34.29) |

## B14 and B15 in `validate_phase7_straight_route.py`

The [validator](../../tests/validate_phase7_straight_route.py) uses bytecode again only if the path, file bytes, `FUNCTION_NAMES` and `CONSTANT_NAMES` stay the same.
The validator used `load` 27 times for B14 and one time for B15.
For these files, the number of times that `load` used `ast.parse` decreased from 56 to 2.
In each version, the validator also used `ast.parse` four times for these files.

We did the local tests (2026-12-15) in three paired blocks. We started standalone Python `3.12.3` for each test of the validator.
All six tests gave the same PASS result for `117 legacy cases`. We measured only this validator.

| Version | Median of `wall` in s (minimum to maximum) | Median of `cpu` in s (minimum to maximum) | Median of `ru_maxrss` in KiB |
| --- | ---: | ---: | ---: |
| `2040430` | 39.78 (38.45 to 40.03) | 36.62 (35.85 to 37.09) | 239124 |
| With the change | 9.39 (7.63 to 9.86) | 8.43 (7.53 to 9.15) | 243548 |

## Test of `validate_phase9a_chair_rail_interface.py`

In the [test with standalone Python](../../tests/validate_phase9a_chair_rail_interface.py), `request_rejections` supplied 32 different inputs for the same package.
For each input, `prepare_chair_rail_research` did a check of the assembly and rejected the input.

For these 32 inputs, the validator used `construct_chair_inner_jaw` and `construct_chair_outer_jaw` one time each.
In version `42556f0`, the validator did each of these operations 32 times.
The validator uses the result of each operation again only if all input values for the operation stay the same.

We did the local tests (2026-12-15) in three paired blocks. We started standalone Python `3.12.3` for each test of the validator.
All six tests gave the same PASS result. We measured only this validator.

| Version | Median of `wall` in s (minimum to maximum) | Median of `cpu` in s (minimum to maximum) | Median of `ru_maxrss` in KiB |
| --- | ---: | ---: | ---: |
| `42556f0` | 30.95 (30.63 to 30.98) | 30.95 (30.62 to 30.97) | 41680 |
| With the change | 18.15 (17.56 to 18.22) | 18.15 (17.56 to 18.22) | 42232 |

## Test of `validate_phase9b_chair_l1_model.py`

In the [test with standalone Python](../../tests/validate_phase9b_chair_l1_model.py), `request_rejections` supplied 32 different inputs for the same L1 package.
For these inputs, the validator used `construct_chair_l1_inner_jaw` one time.
In version `c75bc6a`, the validator did this operation 32 times.
The validator uses the result again only if all input values for the operation stay the same.
The validator used `construct_chair_l1_outer_jaw` 32 times in each version.

We did the local tests (2026-12-15) in three paired blocks. We started standalone Python `3.12.3` for each test of the validator.
All six tests gave the same PASS result with the same 45 JSON keys and their codes in `rejections`. We measured only this validator.

| Version | Median of `wall` in s (minimum to maximum) | Median of `cpu` in s (minimum to maximum) | Median of `ru_maxrss` in KiB |
| --- | ---: | ---: | ---: |
| `c75bc6a` | 25.44 (25.41 to 25.68) | 25.43 (25.40 to 25.67) | 36408 |
| With the change | 11.52 (11.50 to 11.89) | 11.52 (11.49 to 11.89) | 37456 |

## Test of `validate_phase9b_chair_s1j.py`

In the [test with standalone Python](../../tests/validate_phase9b_chair_s1j.py), `request_rejections` supplied 32 different inputs for the same S1J package (`tracktemplate:test:synthetic-research-s1j`).
For each input, `prepare_chair_s1j_model_research` did a check of the assembly and rejected the input.

For these 32 inputs, the validator used `construct_chair_inner_jaw` one time and `construct_chair_outer_jaw` one time.
In version `0c3605b`, the validator did each of these operations 32 times.
The validator uses the result of each operation again only if all input values for the operation stay the same.

We did the local tests (2026-12-15) in three paired blocks. We started standalone Python `3.12.3` for each test of the validator.
All six tests gave the same PASS result. The value of `rejections` was 61 in each test. We measured only this validator.

| Version | Median of `wall` in s (minimum to maximum) | Median of `cpu` in s (minimum to maximum) | Median of `ru_maxrss` in KiB (minimum to maximum) |
| --- | ---: | ---: | ---: |
| `0c3605b` | 23.22 (23.05 to 23.76) | 23.22 (23.05 to 23.75) | 40424 (40404 to 40500) |
| With the change | 11.00 (10.97 to 11.31) | 11.00 (10.97 to 11.31) | 41044 (40836 to 42316) |

## Test of `validate_phase9a_chair_model_scale.py`

In the [test with standalone Python](../../tests/validate_phase9a_chair_model_scale.py), `request_rejections` supplied 32 different inputs for the same package (`tracktemplate:test:synthetic-research-assembly`).
For each input, `prepare_chair_model_research` did a check of the assembly and rejected the input.

For these 32 inputs, the validator used `construct_chair_inner_jaw` one time and `construct_chair_outer_jaw` one time.
In version `730bb3c`, the validator did each of these operations 32 times.
The validator uses the result of each operation again only if all input values for the operation stay the same.

We did the local tests (2026-12-15) in three paired blocks. We started standalone Python `3.12.3` for each test of the validator.
All six tests gave the same PASS result. We measured only this validator.

| Version | Median of `wall` in s (minimum to maximum) | Median of `cpu` in s (minimum to maximum) | Median of `ru_maxrss` in KiB (minimum to maximum) |
| --- | ---: | ---: | ---: |
| `730bb3c` | 21.82 (21.45 to 22.02) | 21.82 (21.44 to 21.98) | 42372 (42188 to 42804) |
| With the change | 9.60 (9.23 to 9.74) | 9.60 (9.22 to 9.74) | 43540 (43396 to 44720) |

## B15 in `validate_chair_analysis_reuse.py`

The [validator](../../tests/validate_chair_analysis_reuse.py) used [`_frozen_calculation`](../../tests/validate_chair_analysis_signature.py) to make 30 fixtures.
For each fixture, `_load_calculation` made sure that the hash of the B15 file bytes was equal to `B15_SHA256`.
The validator uses B15 bytecode again only if the path, file bytes and `CALLERS` stay the same.
Each fixture has a new `namespace` with new items of type `types.FunctionType`.

For these 30 fixtures, the number of times that the validator used `ast.parse` for B15 decreased from 30 to 1.
In each version, the validator also used `ast.parse` for B15 one time in `validate_presentation_and_wrappers` and one time in `validate_binding`.

We did the local tests (2026-12-15) in three paired blocks. We started standalone Python `3.12.3` for each test of the validator.
All six tests gave the same PASS result. We measured only this validator.

| Version | Median of `wall` in s (minimum to maximum) | Median of `cpu` in s (minimum to maximum) | Median of `ru_maxrss` in KiB (minimum to maximum) |
| --- | ---: | ---: | ---: |
| `ee32563` | 19.31 (19.30 to 19.33) | 19.31 (19.30 to 19.33) | 241788 (241732 to 241880) |
| With the change | 3.37 (3.27 to 3.42) | 3.34 (3.24 to 3.42) | 241056 (240740 to 241648) |

## B15 in `validate_hosted_native_geometry.py`

The [validator](../../tests/validate_hosted_native_geometry.py) uses [`_straight_code`](../../tests/validate_rea_straight_consumers.py) for two selections of B15 bytecode.
For each selection, `_straight_code` uses the bytecode again only if the path, file bytes and `names` stay the same.
In each version, `checked_b15_source` did seven checks of the hash of the B15 file bytes.

The number of times that `_straight_code` used `ast.parse` for B15 decreased from six to two.
In each version, [`station_fixture_source`](../../tests/validate_phase7_straight_route.py) also used `ast.parse` three times for B15.

We did the local tests (2026-12-16) in three paired blocks. We started standalone Python `3.12.3` for each test of the validator.
All six tests of the validator gave the same 79 PASS results. We measured only this validator.
In one paired block, the value of `wall` increased by 0.13 s.

| Version | Median of `wall` in s (minimum to maximum) | Median of `cpu` in s (minimum to maximum) | Median of `ru_maxrss` in KiB (minimum to maximum) |
| --- | ---: | ---: | ---: |
| `a3a2e60` | 27.77 (26.65 to 28.02) | 26.93 (24.41 to 27.09) | 243776 (243560 to 243804) |
| With the change | 23.08 (20.39 to 28.15) | 21.46 (20.21 to 26.33) | 245608 (245080 to 248176) |

## Local tests with `run_regression_pipeline.py`

[`run_regression_pipeline.py`](../../tools/run_regression_pipeline.py) starts `run_standalone_validators.py` with `--workers 2` and `--profile ci` for `standalone-contracts`.
The [test](../../tests/validate_regression_pipeline.py) makes sure that all three validation profiles use this command after `validation-preflight-and-ruff` and `python-syntax`.

We measured the `standalone` validation profile with standalone Python `3.12.3` (2026-12-16).
The first test stopped before the end. The table gives the results of the four subsequent tests.
The values from `os.getloadavg()` changed during the tests.

In each of these four tests, the same 239 validators gave PASS results.
For each validator, we made sure that the hash of its command output was equal to `output_sha256`.
The median of `wall` decreased by 308.11 s. The medians of `cpu` and `sampled_tree_peak_kib` increased.

| Version | Test | `wall` in s | `cpu` in s | `sampled_tree_peak_kib` in KiB |
| --- | ---: | ---: | ---: | ---: |
| `5f9a345` | 1 | 554.04 | 542.05 | 460364 |
| `5f9a345` | 2 | 683.16 | 597.06 | 447016 |
| With `--workers 2` | 1 | 341.94 | 609.10 | 754512 |
| With `--workers 2` | 2 | 279.05 | 549.58 | 754456 |

## Exit 11-6 tests with `NOASSERTION`

In the [tests](../../tests/validate_licensing_controls.py), we used `" NOASSERTION"`, `"NOASSERTION "` and `"\tnoAssertion\n"` for `package_license` and `license_expression`.
We did the tests with `require_project_cleared=False` and with `require_project_cleared=True`.

Before the change, [`validate_dependency_manifest.py`](../../tools/validate_dependency_manifest.py) gave no errors in the 18 tests.
After the change, it rejected the status `project-cleared` in all 18 tests.

These tests give no approval for production output.
[Exit 11-6](#phase-11-exit-conditions) is Pending.

## Exit 11-4 tests of the sentinel for `standalone-contracts`

In one [test](../../tests/validate_regression_pipeline.py), only the command contained `TRACKTEMPLATE_STANDALONE_VALIDATION=`.
In a second test, only a diagnostic contained it.
In the two tests, `return_code` was `0`.

Before the change, [`run_regression_pipeline.py`](../../tools/run_regression_pipeline.py) started the next step in the two tests.
After the change, it gave `missing-success-sentinel` and stopped before the next step.
With the correct sentinel and a PASS result, it started the next step.

We did these tests without FreeCAD.
[Exit 11-4](#phase-11-exit-conditions) is Pending.

## Exit 11-4 differences between the SET-001 STEP files

We [compared](../../tools/check_set001_step_evidence.py) the STEP files from the [two RC1 tests](#rc1-output-tests-for-exits-11-3-and-11-4) with the Phase 7 files in `20260927T111528813133Z-pair/modular/create-time-export-success`.
For each RC1 file, we used the Phase 7 file with the same filename.
The results were the same with CSV on and off.

In each RC1 file, all 12,605 `CARTESIAN_POINT` items were the same as those in the Phase 7 file.
In 32 of the 10,510 `DIRECTION` items, one value was different.
The maximum value of `absolute_delta` was `1E-15`.
The only other differences were the date and time in `FILE_NAME`.

The [tests](../../tests/validate_set001_step_evidence.py) do not give a tolerance for these differences.
These results do not show that the shapes are the same.
We did not start FreeCAD.
[Exit 11-4](#phase-11-exit-conditions) is Pending.

## Exit 11-6 tests with `NC`

In the [tests](../../tests/validate_licensing_controls.py), we used 6 examples for `package_license` in a package manifest.
We used the same 6 examples for `license_expression` in a package manifest and an output manifest.
In these 36 tests, each input with `license_expression` had `output_affecting=True`.
The examples included `NC` and `CC-BY-NC-SA-4.0`.

We did 18 tests with `--require-project-cleared` and the same 18 tests without it.
Before the change, [`validate_dependency_manifest.py`](../../tools/validate_dependency_manifest.py) gave no errors in the 36 tests.
After the change, it rejected the status `project-cleared` in all 36 tests.

The status in the [S1 manifest](../manifests/s1-chair-pilot.dependency-manifest.json) stays `unknown`.
These tests give no approval for production output.
[Exit 11-6](#phase-11-exit-conditions) is Pending.

## Exit 11-4 differences in the SET-001 STEP files from B14

The B14 files from 2026-07-19 had the [32 differences in `DIRECTION`](#exit-11-4-differences-between-the-set-001-step-files).
We used the 2 STEP files in `success_output` from each of the 3 [`Generate` tests](../benchmarks/2026-07-19-b14-ordinary-track-create-time-export-series.md).
For each of the 3 [`Export selected production items` tests](../benchmarks/2026-07-19-b14-ordinary-track-selected-export-series.md), we used the 2 STEP files in `overwrite_export`.
We [compared](../../tools/check_set001_step_evidence.py) each file from `success_output` with each file from `overwrite_export` that had the same filename.

In all 18 pairs, the same 32 `DIRECTION` items had different values.
The values from `success_output` were the same as those from Phase 7.
The values from `overwrite_export` were the same as those from RC1 with CSV on and off.

In each B14 pair, the date in `FILE_NAME` was the same.
The time in `FILE_NAME` was different.
The only other differences were two numbers in `#7 = PRODUCT`.
In the [tests](../../tests/validate_set001_step_evidence.py), we did a check of the two numbers in each file.
For `Curve_Set_001_Track_Template_Compound.step`, the two numbers changed from 1 to 5.
For `Curve_Set_001_Combined_Solid_Assembly.step`, the two numbers changed from 2 to 6.

These results do not show the cause of the differences or that the shapes are the same.
We did not start FreeCAD.
[Exit 11-4](#phase-11-exit-conditions) is Pending.

# Phase 10 Opening Record

<a id="phase-10-opening-panel"></a>

## D-P10-001 Phase 10 opening panel

Richard starts Phase 10 at 0/5 on 2026-12-04.
Phase 11 stays `Not started`.

> $tracktemplate-continue open phase 10

The panel used protected `main` at
`1a65cc1756d2df584ee32957b832e0a68ae69ed4` and the six Phase 9B exit decisions.
Richard is the project owner and panel chair. `/root` presented the decision.
`/root/phase10_opening_panel` did the independent review of the evidence and
risks. The panel recommends **Proceed with bounded conditions**.
All panel members agree.

| Condition | Owner and deadline |
| --- | --- |
| Keep the six Phase 9B acceptance limits and all 24 live risk duties. | The owners in the [live risk register](risks.json), at the deadlines in that register. |
| D-P6-008 stays Deferred — unmet. Supply the improvement evidence and obtain independent review before beta acceptance. | Richard is the owner of D-P6-008 and must accept the result. Richard keeps the delivery task until he gives that task to a named Phase 10 integration owner. |
| Keep the output, rights, licence and legacy retirement requirements. | The applicable risk and acceptance owners, before each claim or change. |

The panel recommends one internal Workbench startup check as the first task.
The check uses an isolated FreeCAD profile and a modular package from a specified Git revision.
The check shows if TrackTemplate starts from the Workbench selector.
It also shows if TrackTemplate uses only the modular package and makes no changes to documents.
Before implementation, the work needs a scope and evidence requirements.
The opening decision gives authority for this record.
The applicable authority controls product changes, test execution, beta
packaging, production clearance, publication, legacy removal and release.

## Phase 10 exit conditions

The five criteria below are from the
[accepted plan](https://github.com/Richard-Gnitnub/tracktemplate/blob/d5a3db45ab68a192e3d37f9fad5deb9f66f7de81/reference/PROJECT_PLAN.md#L1054-L1061).

| Exit | Criterion from the accepted plan | Status |
| --- | --- | --- |
| 10-1 | All agreed release-candidate capabilities run through modular source; no unowned production path depends on historical monkey patches. | Evidenced — owner-accepted 2026-12-11 under [D-P10-005](#phase-10-exit-1-acceptance-panel) |
| 10-2 | The Workbench loads the authoritative package; any retained launcher contains composition/startup only, and the Addon artifact cannot drift from source. | Evidenced — owner-accepted 2026-12-04 under [D-P10-003](#phase-10-exit-2-acceptance-panel) |
| 10-3 | Clean install, first run, normal workflow, save/reopen, and upgrade paths pass. | Evidenced — owner-accepted 2026-12-04 |
| 10-4 | Full automated, headless, GUI, export, and performance matrices have no untriaged failure. | Evidenced — owner-accepted 2026-12-12 under [D-P10-006](#phase-10-exit-4-acceptance-panel) |
| 10-5 | The beta is feature-complete; subsequent changes are limited to release blockers, defects, evidence, and documentation. | Evidenced — owner-accepted 2026-12-14 under [D-P10-011](#phase-10-beta-exit-acceptance-panel) |

## Standalone CI with two validators at a time

The CI job does all standalone validation with the
[runner](../../tools/run_standalone_validators.py). With `--workers 2`, a
maximum of two validators operate at the same time. The manifest gives
the results in the sequence of the validator filenames. The runner
keeps the complete command output for each validator. If a validator
gives a FAIL result, the runner completes the other validators. With the
`local` profile, the runner does one validator at a time.

For this test, compare each validator identity and result with the
evidence from a job that uses one validator at a time. Make sure that
the byte size and SHA-256 value of each output file agree with the
manifest. Record the total validation time and the CPU time for the
validator commands. Record the maximum memory use and identify the
scope of each memory value. The CI job uses the `change_impact` data
only for the report.

## Issue 390 OCI readiness check

Richard gives approval for one readiness check in GitHub Actions. Use the
FreeCAD 1.1.4 AppImage in an OCI image. Do the check one time on one Ubuntu 24.04
X64 runner. Do a check of the runtime, the software renderer, the resource
limits and cleanup.

Keep the [Flatpak result](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/49150617168).
Keep the readiness report for 30 days in GitHub Actions. Use independent
preservation for a copy of the readiness report. This approval applies only to
this check. Do not make export files.


## Issue 390 XO-001 test

Richard gives approval for one OCI test of XO-001 in GitHub Actions.
Use the OCI image and limits from the
[OCI readiness result](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/49268324658).
Use the XO-001 input from the
[Flatpak test](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/49150617168).
Compare the SVG and CSV files with the files from the Flatpak test.

Get an independent review. Keep the evidence for 30 days in GitHub Actions.
Use independent preservation for the evidence.
This approval applies only to this test.

### Issue 390 test changes

The [OCI test](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/49273353728)
stopped before it made the SVG and CSV files.
An independent review checked the byte size and SHA-256 of the
[result file](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/49273353728/artifacts/16744720157).

The report can identify the step and the type of error in `open-reviewed-source`.
The file check uses `artifact-id` to get the file from GitHub.
The check compares the file from GitHub with the local file.

The `OCI Docker smoke` check starts a container and uses a command in it.
The check examines the limits and cleanup. It compares the local result file
with the copy from GitHub.

The local tests simulate errors. A person starts `OCI Docker smoke` manually.
The owner's approval is necessary before a person starts `OCI Docker smoke`
or repeats the OCI test.

### Issue 390 `xo001-menu` check

Use the [XO-001 file](#issue-390-xo-001-test) and the
[OCI test conditions](#issue-390-oci-readiness-check).
After selection, the test gets the `QMenu.actions()` result.
Then it reads each `QAction.text()` result.
It stops before `Selected Export` starts.

The result file identifies the step and the type of error.
The test closes the XO-001 document.
It makes sure that the input file and the previous output have no changes.
Keep only the result file in GitHub Actions for 30 days.
Keep a copy as specified in [Recovery and Backup](../RECOVERY_AND_BACKUP.md#data-that-the-independent-backup-must-cover).

## Issue 266 OCI image file

Richard gives approval for one GitHub Actions task with `build-export` in
[issue 266](https://github.com/Richard-Gnitnub/tracktemplate/issues/266).
Use Ubuntu 24.04 for Linux amd64 and the
[inputs for the OCI image](#issue-390-oci-readiness-check).
The time limit for assembly and cleanup is 570 s. This time includes
25 s for cleanup. The time limit for the GitHub Actions task is 30 min.

The task does a check of the OCI manifest and of the data in `config` and
`layers`. The task uses the OpenPGP public key to make `image.oci.tar.gpg`.
GitHub Actions keeps `image.oci.tar.gpg` and `result.json` for 24 h.
Keep the OpenPGP private key on the operator's computer.

After you get the two files, use the private key to get `image.oci.tar`.
Do a check of `image.oci.tar`. Use
[independent preservation](../RECOVERY_AND_BACKUP.md#data-that-the-independent-backup-must-cover)
for `image.oci.tar` and `result.json`.

The task does not start FreeCAD.

### Issue 266 image for the XO-001 test

The following data identify the `linux/amd64` OCI image for the test in
[D-GOV-028](#oci-xo001-confirmation-panel). The test uses `Selected Export`
to make SVG and CSV files.

| Item | Value |
| --- | --- |
| `manifest_digest` | `sha256:d19f8297d15a718b76a34376a500e2b22bc66359933752914383413414746a35` |
| `config_digest` | `sha256:17d7de307b7b0a715f3b762aa7acd070f2a72c114dbc3e0bfcc172be3aa693a2` |
| `image.oci.tar` | 1,059,739,136 bytes, SHA-256 `f0e02c9ab7984f957ed9c0e100ad4d5d091337ee21b81cbae39bdc4e9c53494b` |

The [GitHub Actions task](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/49329094416)
for [PR #402](https://github.com/Richard-Gnitnub/tracktemplate/pull/402)
completed the check and cleanup. An independent reviewer did a check of
the manifest, the data in `config`, and all three `layers` on the USB
copy. The operator's computer and the USB drive each have a copy of
`image.oci.tar`. The two files have the same SHA-256 value.

The [issue 390 test](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/49312760649)
gave the same cutting paths and CSV data as the Flatpak test. The issue
390 test used a different image.

<a id="oci-xo001-confirmation-panel"></a>

## D-GOV-028 OCI test for XO-001

On 2026-12-14, Richard gives authority for one XO-001 `Selected Export` test.
Use the [specified OCI image](#issue-266-image-for-the-xo-001-test).
Make SVG files with the CSV option on.
The review recommends **Proceed with bounded conditions**.

Before the test, get an independent review of the launcher on protected
`main`. Use the exact Git commit from the review. Run one job on GitHub
Ubuntu 24.04 X64. Use only the first attempt.

Use a 30 min limit for the job. Use a 570 s limit for image preparation.
This limit includes 25 s for cleanup. Use a 60 s limit to get the fixture.
Use limits of one CPU, 128 tasks, 4 GiB of memory and 300 s for FreeCAD.
Set swap to zero. Keep the existing limits for display isolation and
available host memory. Use the fixture, Addon and comparison from the
[issue 390 result](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/49312760649).

| Risk control | Owner and time |
| --- | --- |
| Use only the encrypted archive in [artifact 16775053967](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/49329094416/artifacts/16775053967). Keep its existing retention time. Give only the GitHub job on protected `main` the temporary key for this archive. Keep the original private key on the operator's computer. Remove the temporary key and the setting for the exact commit after the test. | CI tooling owner, before and after the test. |
| Do a check of the archive, manifest, configuration and layers. After Docker loads the image, compare its ID with the configuration digest. Stop if a check fails. Use only the retained image. | CI tooling and validation owners, before FreeCAD starts. |
| Do the existing runtime, renderer and effective profile checks before the export. Check the five closed SVG cutting paths and the two CSV rows. Check that publication completes in one operation. Do the cleanup checks. Check that the artifact from GitHub is identical to the original. Keep the permitted evidence in GitHub Actions for 30 days. Keep a separate copy. Keep evidence of failures. | Independent QA reviewer, before accepting the result. |

Phase 11 stays Not started. Use a separate owner decision for usual use
in GitHub Actions. Keep Flatpak desktop compatibility.

<a id="oci-xo001-routine-admission-panel"></a>

## D-GOV-029 GitHub OCI use for XO-001

[D-GOV-031](#oci-in-job-qualification-panel) replaces the image delivery
route. A separate owner decision is necessary before usual use on GitHub
Actions. Keep the test result in this record.

On 2026-12-14, Richard gives approval for usual use of the
[specified Linux amd64 OCI image](#issue-266-image-for-the-xo-001-test)
on GitHub Actions for XO-001. Use `Selected Export` in SVG format with
the CSV option on. Keep the fixture, Addon, comparison and limits in
[D-GOV-028](#oci-xo001-confirmation-panel).

Richard is the project owner. Codex gave Richard the evidence. An
independent QA reviewer did a check of the result. The review recommends
**Proceed with bounded conditions**.

The [confirmation test](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/49341252893)
used protected `main` at `525ee384704841af03fcf17a964074bf87a1c74f`.
The selected image matched the retained manifest and configuration.
The FreeCAD test took 101.453 s. All five SVG cutting paths and both CSV
rows matched the [issue 390 result](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/49312760649)
within its comparison rules. The runtime, renderer, profile, cleanup and
artifact checks gave PASS results. The reviewer checked the
[result artifact](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/49341252893/artifacts/16785845096)
and the copies on the operator's computer and the USB drive.

| Risk control | Owner and time |
| --- | --- |
| Use an approved method that restricts access to the exact archive. Check its size, hash, manifest, configuration and layers. Check the loaded image ID. Stop if a check fails. Codex removed the temporary key and the setting for the exact commit after the confirmation test. The project owner has yet to approve a method for usual use. | CI tooling and provenance owners, before usual use. |
| Get an independent review of the launcher on protected `main`. Keep the runtime, renderer, profile and containment checks. Use the existing fixture and export checks. Run one job at a time. Use only the first attempt. | Validation and QA owners, before usual use and when the launcher changes. |
| Check cleanup and get the exact artifact from GitHub. Keep the permitted evidence in GitHub Actions for 30 days. Keep a separate copy. Keep evidence of failures. | QA and recovery owners, after each run. |

A further confirmation test is not necessary for this scope. This
decision does not start a run. Phase 11 stays Not started. Keep Flatpak
desktop compatibility.

<a id="oci-public-delivery-panel"></a>

## D-GOV-030 Public access to the specified OCI image

[D-GOV-031](#oci-in-job-qualification-panel) removes the authority to
supply the image. Keep this record and its evidence.

On 2026-12-14, Richard gives approval for public access to the
[specified Linux amd64 OCI image](#issue-266-image-for-the-xo-001-test).
This approval applies if the checks for distribution give PASS results.
Use one method to supply the image for FreeCAD checks on GitHub.
Keep the execution authority for each workload and the limits in
[D-GOV-029](#oci-xo001-routine-admission-panel).

Codex checked the archive. Independent reviewers examined the available
evidence about rights. The archive and the three image layers match the
retained SHA-256 values. The checks for distribution have yet to give
PASS results.

| Finding and control | Owner and time |
| --- | --- |
| The base layer contains Ubuntu logos. The image also contains added Ubuntu packages. Check the rights to supply the exact image with these logos. [Canonical policy](https://canonical.com/legal/intellectual-property-policy) | Provenance owner, before public access. |
| The FreeCAD layer contains the Conda build of OpenH264. Cisco's patent terms apply only to the binary that Cisco supplies. Check which rights apply to public access to the Conda build. [OpenH264 terms](https://www.openh264.org/faq.html) | Provenance owner, before public access. |
| Supply the notices and the matching source that each applicable licence requires. The [FreeCAD release](https://github.com/FreeCAD/FreeCAD/releases/tag/1.1.4) supplies the FreeCAD source. The image also contains Ubuntu and Conda packages. | Provenance and release owners, before public access. |

After the checks for distribution give PASS results, use the
[existing validation release](https://github.com/Richard-Gnitnub/tracktemplate/releases/tag/validation-l1-current-source-b53cc4e)
to supply the archive. Use the same archive for each approved workload.
Check the asset ID, size and SHA-256. Keep the checks of the OCI manifest,
configuration and layers. After Docker loads the image, check its ID
before FreeCAD starts.

The image is available on the operator's computer and the USB drive.
Phase 11 stays Not started.

<a id="oci-in-job-qualification-panel"></a>

## D-GOV-031 OCI build and qualification in one GitHub Actions job

On 2026-12-14, Richard removes the authority to supply the image in
[D-GOV-030](#oci-public-delivery-panel). Use the existing Dockerfile and build
tools for [issue 266](https://github.com/Richard-Gnitnub/tracktemplate/issues/266).
Build the image, do the test and remove the container and image in the same
GitHub Actions job. Do not send the image or its layers outside the job.
Do not keep the image or its layers after the job.

Richard gives authority for one XO-001 `Selected Export` test. Use SVG
with CSV on. Use one Ubuntu 24.04 X64 job on protected `main`. Get an
independent review for the exact change. Make sure all required checks pass
before you merge the change. Check the exact reviewed launcher on protected
`main` before you start the job. Use only the first attempt.

Use a 30 min limit for the job and 570 s for image preparation. The 570 s
limit includes 25 s for cleanup. Use a 60 s limit to get the fixture. Limit FreeCAD
to one CPU, 128 tasks, 4 GiB of memory and 300 s. Set swap to zero. Keep the
limits for display isolation and available host memory.

Use the fixture, Addon and comparison from the
[issue 390 result](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/49312760649).
The [D-GOV-029 result](#oci-xo001-routine-admission-panel) supplies comparison
evidence. The new test gives evidence about the build in the same job.

| Risk control | Owner and time |
| --- | --- |
| Check the specified image inputs and the image ID from the build. Stop if a check fails. Remove the steps that supply images outside a job. Keep their evidence. | CI tooling and validation owners, before FreeCAD starts. |
| Check the runtime, renderer and profile that FreeCAD uses before export. Check that the five SVG cutting paths are closed. Check the two CSV rows. Check that publication completes in one operation. | Validation owner, during the test. |
| Check cleanup. Get the exact result artifact from GitHub and compare it with the original. Keep permitted results in GitHub Actions for 30 days. Keep a separate copy. Keep evidence of failures. | Independent QA and recovery owners, before accepting the result. |

Give Richard the bounded decision for usual hosted use after an independent
reviewer confirms the test passed. Keep Flatpak desktop compatibility.
Phase 11 stays Not started.

<a id="oci-deployment-approval-retirement-panel"></a>

## D-GOV-032 Removal of OCI deployment approval

On 2026-12-14, Richard gives authority to remove GitHub deployment approval
from the XO-001 OCI test workflow. Remove the environment setting
`OCI266_REVIEWED_HEAD`. Keep the [one test in D-GOV-031](#oci-in-job-qualification-panel)
and its evidence. A separate owner decision is necessary before usual use
on GitHub Actions.

GitHub reported that the [test](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/49371256786)
waited for approval. The GitHub approval API showed no request to approve.
GitHub used this approval to supply the encrypted image. The test job
builds the image from the specified inputs. GitHub still required deployment
approval for this test. [Issue 408](https://github.com/Richard-Gnitnub/tracktemplate/issues/408)
describes this problem.

| Risk control | Owner and time |
| --- | --- |
| Use protected `main`. Make sure the GitHub Actions request specifies the same commit SHA as the worktree. Make sure Git reports no changes and no untracked files. Keep the required checks. | CI tooling and validation owners, before FreeCAD starts. |
| Check the accepted owner decision for usual use in the decision register. Use the limits in that decision for the tests. | CI tooling owner, before a test for usual use. |
| Keep the runtime checks, limits and evidence controls in D-GOV-031. Keep previous results and failures. | Validation and evidence owners, during and after the test. |

Keep Flatpak desktop compatibility. Phase 11 stays Not started.

<a id="oci-in-job-routine-admission-panel"></a>

## D-GOV-033 Approval of usual OCI tests for XO-001

On 2026-12-14, Richard gives authority for usual use of `Selected Export`
for XO-001 on protected `main`. Use SVG with CSV on. Build the image with
the tested Docker procedure. Do the build, test and cleanup in the same
GitHub Actions job.

An independent reviewer checked the [test in D-GOV-031](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/49371256786)
at commit `c7e93cf4a04f0ebbf3d5bc50347544943ebcfb99`. Five closed SVG paths and
two CSV rows agreed with the reference results under the specified checks.
The [result file from GitHub](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/49371256786/artifacts/16800319324)
was the same as the result from the job. A separate copy is on the USB drive
with the review receipt. The recommendation is **Proceed with bounded conditions**.

| Risk control | Owner and time |
| --- | --- |
| Use protected `main`. Make sure the GitHub Actions request specifies the same commit SHA as the worktree. Make sure Git reports no changes and no untracked files. Keep the required checks. | CI tooling and validation owners, before FreeCAD starts. |
| Use the specified inputs and limits in [D-GOV-031](#oci-in-job-qualification-panel). Check the runtime, renderer and profile before export. Use only the first attempt. | CI tooling and validation owners, before and during the test. |
| Remove the container and image in the job. Keep permitted results in GitHub Actions for 30 days. Compare the exact result file from GitHub with the result from the job. Keep a separate copy. Keep evidence of failures. | CI tooling, the independent reviewer and the recovery owner, during and after the test. |

Do not send the image or its layers outside the job. Do not keep the image
or its layers after the job. Use the workflow in
[D-GOV-032](#oci-deployment-approval-retirement-panel) for the tests.
This decision gives no authority to repeat the test in D-GOV-031.
Keep Flatpak desktop compatibility. Phase 11 stays Not started.

<a id="phase-10-beta-exit-acceptance-panel"></a>

## D-P10-011 Phase 10 Exit 5 acceptance panel

On 2026-12-14, Richard gave acceptance for Exit 10-5. This acceptance applies
only to manual installation of the Addon in this record. Use the
[seven Workbench commands in D-P10-007](#phase-10-beta-feature-freeze-panel).
Keep the input and output limits for those commands. Phase 10 is Open at 5/5.
Use a separate decision to close Phase 10.

**Codex**

> I recommend accepting the seven-command beta for manual installation of the pinned Addon `0.1.0` on the approved Flatpak FreeCAD `1.1.4 R45039` profile, within the tested limits.

**Richard**

> I agree with your reccomendation, proceede.

Richard was the panel chair and made the decision. Codex gave the evidence
to the panel. The independent reviewer `/root/beta_exit_risk` examined
the evidence and risks. The panel recommendation is **Proceed with bounded conditions**.
The panel recorded no disagreement. The risk review receipt has SHA-256 `cd09689c73518b6d5597253832753942da25a6fcf2f9991fcbd0ed65b360c9d6`.

The panel used protected `main` at `3fc4d192dc73a6423cb8380f9c26ee9a0e5f02db`.
[D-P10-010](#phase-10-beta-addon-admission-panel) gives authority for the Addon and its exact
host profile. Use the 158-file Addon `0.1.0` with manifest SHA-256
`6109fd3f469db01c809812251cb1cea5327ce9d6a95e431349118f4521bacf5f`.
Use the exact host profile for Flatpak FreeCAD `1.1.4 R45039` in D-P10-010.

The [Addon assembly check](https://github.com/Richard-Gnitnub/tracktemplate/pull/394)
assembled the same Addon and made the same manifest. The
[operator guide](../OPERATOR_GUIDE.md) has the same content as the copy
that the independent reader examined.

The [test of the first start](#phase-10-private-addon-first-start) used
manual installation of this Addon. The Workbench started and showed its
menu. The test opened the saved 360 mm Exit. The
[previous Addon Manager test](#two-routes-for-addon-installation) gives
evidence for the previous Addon and its local Git version change.

The assembly check gives the Phase 10 evidence for PR-19. For this beta,
the operator guide and the first-start result give the QA-R05 evidence.
Keep the requirements for instructions for other uses.

[D-P10-009](#phase-10-entry-exit-response-acceptance-panel) gives the decision
on the measured time of the Entry/Exit edit. Codex did not start FreeCAD
for this decision.

| Condition | Owner and deadline |
| --- | --- |
| Check the Addon manifest against the value in D-P10-010. Compare the two Flatpak commits with their values in that decision (PR-19, QA-R03). | Phase 10 packaging and integration owners, before use. |
| Keep the operator guide and the results of the first start. Keep the limits of the evidence for the previous installation and version change (QA-R05). | Documentation and QA owners, before use of each result. |
| Use the change limits in D-P10-007 (PR-20). Keep the comparison and recovery controls. | Phase 10 integration owner, for each change. |
| Keep the performance checks and budgets. Use more than one test for performance qualification. Compare the results from two assemblies of the Addon (PR-15, PR-19, QA-R04). | Performance, QA and release owners, at the Phase 11 deadlines in the [risk register](risks.json). |

Keep the risk states and deadlines. Keep the B15 comparison and rollback
routes. Each of these operations needs its applicable authority.

- Start FreeCAD.
- Extend the host or output limits.
- Use a different installation route.
- Do a migration.
- Publish or release the Addon.
- Retire a legacy route.

Phase 11 stays Not started.

<a id="phase-10-beta-addon-admission-panel"></a>

## D-P10-010 Decision on the beta Addon and its host

On 2026-12-14, Richard gave authority for the TrackTemplate Addon and exact
host profile in this record. This authority applies only to that Addon
on FreeCAD `1.1.4 R45039`.
Exit 10-5 stays Pending.

> I approve the exact Addon-only FreeCAD 1.1.4 R45039 profile and pinned 0.1.0 package. Record the Level 3 decision. Keep beta acceptance separate. No FreeCAD run.

Richard was the panel chair and made the decision. Codex gave the evidence to the
panel. The independent reviewer `/root/beta_admission_risk` examined the
evidence and risks. The panel recommendation is **Proceed with bounded conditions**.
Richard made that recommendation his decision. The risk review receipt
has SHA-256 `46082e1fc2aa5e9659f1fa49886400208f8a761a37abe4cfb6b6aa259337c28c`.

The panel used protected `main` at `201e99ea74917216cfa3bd7be170624ae9f3c2ea`.
The [candidate record from PR #394](../../tools/development_addon/beta_candidate.json)
identifies version `0.1.0` of the Addon and its 158 files. The source commit
on protected `main` is `953d33ce368a8be4a273eb15c70e6970361c1922`.
The assembly procedure uses fixture commit `d30d2569e945c64646ee6f3dfd9d97bf28cd8ff7`. The manifest has SHA-256
`6109fd3f469db01c809812251cb1cea5327ce9d6a95e431349118f4521bacf5f`.

Use this Addon only with the [seven Workbench commands in the feature freeze](#phase-10-beta-feature-freeze-panel).
Keep the limits for inputs and outputs in that decision. The exact host
profile uses Flatpak FreeCAD `1.1.4 R45039` on Linux x86-64. The commit for
the Flatpak app is
`b7e0947f142c4e263d2cf950a7decb5a96f7243b0bf5adc9fda60d8e8d1eb811`. The KDE Platform commit is
`2c059c881e5059ea801dc963cc970b83d775de03b98e9f570b31790e1f92ab5d`.

The [check in PR #394](https://github.com/Richard-Gnitnub/tracktemplate/pull/394)
assembled the same Addon and made the same manifest. The
[first-start test](#phase-10-private-addon-first-start) gave the host data
for the check. The evaluator gave `qualified` with the contract in the Addon.
It gave `unqualified` with the [repository contract](../contracts/phase1-compatibility.json).
The panel also used the [standalone CI result](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/49182102490)
and the [reviewed operator guide](../OPERATOR_GUIDE.md). The review receipt for the check has SHA-256 `b4dbe2bef12b806d1ab4e10f8a34e929be4e62d2ab6f3b6d8370287657c76f37`.
Codex did not start FreeCAD for this decision.

The first-start evidence applies to manual installation of this Addon. The
[previous installation and version change evidence](#two-routes-for-addon-installation)
applies to the previous Addon. The test used the Addon Manager with local
Git to change version `0.0.1` to version `0.1.0`. Keep the results and limits
of the two sets of evidence.

An installation from the public catalogue needs its applicable authority.
A change to this Addon with the Addon Manager also needs its applicable authority.

| Condition | Owner and deadline |
| --- | --- |
| These checks are necessary before you use the Addon. Do a check of the manifest. Compare the two Flatpak commits with their values in this record. The evaluator examines only the host data in the contract (PR-19, QA-R03). | Phase 10 packaging and integration owners, before use. |
| Keep the operator guide. Keep the first-start result and its limits. Keep the limits of the previous installation and version change (PR-20, QA-R05). | Phase 10 documentation and packaging owners, before beta acceptance. |
| Keep the performance checks and budgets (PR-15, QA-R04). Use more than one test for performance qualification. Compare the results from two assemblies of the Addon in Phase 11 (PR-19). | The performance, QA and release owners, at the deadlines in the [risk register](risks.json). |
| Use a different decision for beta acceptance and Exit 10-5. Keep the release and recovery controls (PR-20, PR-22). | Richard and the Phase 10 integration owner, before beta acceptance. |

The assembly and compatibility checks give evidence for the Addon in this decision.
The panel recorded no disagreement. Risk statuses and deadlines stay the same.

Get the applicable authority before you change the Addon or its host profile.
Use the applicable authority for each of these operations:

- Start FreeCAD.
- Qualify a host profile with the repository contract.
- Publish or release the Addon.
- Give output clearance.
- Do a migration.
- Retire a legacy route.

Phase 10 stays Open at 4/5. Phase 11 stays Not started.

<a id="phase-10-entry-exit-response-acceptance-panel"></a>

## D-P10-009 Decision on the Entry/Exit edit time

On 2026-12-13, Richard gave acceptance for the measured time of the Entry/Exit
edit in this test.
The D-P6-008 improvement condition for this edit is no longer necessary before beta acceptance.
Exit 10-5 stays Pending.

> I approve accepting the measured responsiveness for the tested Entry/Exit edit and closing D-P6-008 now. Record the Level 3 decision using the evidence we already have. Keep beta acceptance separate. No more runs.

Richard led the panel and made the decision. Codex gave the evidence to the panel.
The panel used protected `main` at
`373756238cb5613a721a9db4a250667905669c1c`. The independent reviewer
`/root/dp6_closure_risk` examined the evidence and risks.
The recommendation is **Proceed with bounded conditions**. The panel made that recommendation its decision.
The risk review receipt has SHA-256
`74760091a0d3aa5a017bf7369deec9f02cd005ef8adad1c752f0a52b74446af2`.

The [hosted test](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/49171149025)
used source `42e471d63e82a292c9d60602fdae550c5cc60428` and the
[FreeCAD 1.1.4 profile in D-P10-008](#phase-10-dp6-edit-diagnostic-host-panel).
The test kept the Entry at 300 mm. It changed the Exit from 420 mm to 360 mm.
The numerical tolerance was `1e-8 mm`. The check showed the changed preview by
**0.078386519 s** after Apply. The time for the edit in the application was
**0.006555189 s**. The Edit, Validate, DXF and cleanup checks gave PASS results.

The independent reviewer examined the [Actions artifact](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/49171149025/artifacts/16699782465)
and its copy on a different device. The review receipt has SHA-256
`3b7bf2e3baed730ed789b2bf85c86b3fdc12c9066be022147421f5cb7ef03dde`.
Preserve the incomplete and complete diagnostic results in
[PR #392](https://github.com/Richard-Gnitnub/tracktemplate/pull/392).

The time to the preview change can be less than the time that the test
measured. This test gives one measurement. It gives no data for other edits
or for variation between tests.
Preserve the original comparison results and the record of the work that
the owner stopped in the
[Phase 6 closeout](../history/phase-closeouts/PHASE6_CLOSEOUT.md#phase-6-exit-4-deferral-panel).

| Condition | Owner and deadline |
| --- | --- |
| Keep PR-15 and QA-R04 open. Keep the usual performance checks and budgets. Keep the qualification that needs more than one test in Phase 11. | Performance and QA owners, at the deadlines in the [risk register](risks.json). |
| Keep the checks for the exact Addon, supported host, installation and instructions. Use a different decision for beta acceptance. | Richard and the Phase 10 integration owner, before beta acceptance. |
| Keep the comparison, recovery and legacy-retirement controls. | The applicable owners, before each change. |

This acceptance applies only to the Entry/Exit edit in the test conditions.
Keep the acceptance conditions for other performance work, general host
qualification, beta, release and output clearance.
Phase 10 stays Open at 4/5. Phase 11 stays Not started.

<a id="phase-10-dp6-edit-diagnostic-host-panel"></a>

## D-P10-008 Host for the Apply-to-visible-update diagnostic

On 2026-12-13, Richard gave authority to prepare this diagnostic for the
specified FreeCAD 1.1.4 host profile. Get a new owner decision before you
start FreeCAD for this diagnostic.

> I approve the pinned FreeCAD 1.1.4 build for the D-P6-008 Apply-to-visible-update diagnostic only. Record the Level 3 decision, reuse PR #50 and get independent review. No FreeCAD run yet.

Richard was the panel chair. Richard made the decision. Codex gave the
evidence from protected `main` commit
`05ee4b6259f61331205eff874f45b32a201440f3`.
The independent reviewer was `/root/dp6_scope_review`. The reviewer
examined the evidence and risks.
The recommendation is **Proceed with bounded conditions**. The panel
agrees. The risk review receipt has SHA-256
`c73319abe21fb38651dd2ac1571b013ef7c49ba87b4fa7cca1beb6447ac0d494`.

Use Flatpak FreeCAD `1.1.4 R45039` on x86_64, with CPython `3.13.16`,
Qt and PySide `6.11.3`, OpenCASCADE `7.8.1`, and SIM Coin `4.0.10`.
The FreeCAD source commit is `4fd3bf320d9566a27e60069fc8387448aaa3a094`.
The app commit is
`b7e0947f142c4e263d2cf950a7decb5a96f7243b0bf5adc9fda60d8e8d1eb811`.
The KDE Platform 6.11 commit is
`2c059c881e5059ea801dc963cc970b83d775de03b98e9f570b31790e1f92ab5d`.
The panel used the [first-start evidence](#phase-10-private-addon-first-start).
The panel compared the installed commit IDs with the IDs in the evidence.

Use the [PR #50 workload](../benchmarks/2026-08-16-phase6-freecad-1.1.3-transition-pipeline-performance.md).
Change the selected Exit from 420 mm to 360 mm. Keep the Entry at 300 mm.
Keep the full Edit, Validate and Export journey. Keep the warm reuse checks.
Keep the two calls that process GUI events. Keep the checks for state,
Undo and preview. Keep the checks for exact geometry, DXF, manifest
and cleanup.

Measure the time from the click on Apply until you can see the new
preview for the Exit. Record the time for the input events. Record the
time for the changes to the state and preview. Record the time for the
GUI events after Apply.

Show that the preview on the screen is correct for the new Exit state.
If you cannot show this, record an `INCOMPLETE` result. Record the
instrumentation overhead. Record the unattributed remainder.

| Condition | Owner and deadline |
| --- | --- |
| Freeze the test entry, source, inputs, host profile and evidence rules. Get a new owner decision under the [execution policy](../VALIDATION.md#validation-execution-location). | Richard and the Phase 10 integration owner, before a run. |
| Keep the full journey. Keep the PR #50 checks. Get an independent review of the diagnostic result (PR-15, QA-R03, QA-R04). | Performance and QA owners, before using a result. |
| Use the specified host profile for this diagnostic only (PR-20). Keep the [performance evidence host rules](../PERFORMANCE_SOP.md#phase-6-performance-host-boundary). | Richard and the Phase 10 integration owner, for this decision. |

Keep the risk states and control effectiveness. Keep the results and
stopped directions in the [Phase 6 record](../history/phase-closeouts/PHASE6_CLOSEOUT.md#d-gov-011-completed-materiality-prerequisite).
Use the applicable decisions for host admission, performance comparisons
and product changes. Use the applicable decisions for budgets and release.
D-P6-008 stays Deferred — unmet.
Phase 10 stays Open at 4/5. Exit 10-5 stays Pending.

<a id="phase-10-beta-feature-freeze-panel"></a>

## D-P10-007 Phase 10 beta feature freeze panel

Richard approves the beta feature freeze on 2026-12-12.
The freeze applies to the [seven Workbench commands](#phase-10-exit-1-acceptance-panel)
and their tested inputs. The source is protected `main` at
`d5446124b4ca3e50c83d23bbcf36f89a97370bd3`. Phase 10 is Open at 4/5.
Exit 10-5 stays Pending.

> I approve freezing the seven-command beta feature scope at `d544612` within the reviewed limits. Record the decision under the repository’s Level 3 process. Limit follow-up changes to release blockers, defects, evidence and documentation. Keep Exit 10-5 pending and bring beta acceptance back to me once the outstanding checks are complete.

Richard was the panel chair and made the decision. Codex presented the
evidence. An independent QA reviewer examined the scope and risks.
The recommendation is **Proceed with bounded conditions**.
The risk review receipt has SHA-256
`2542b01b6650e187c838326a38463965589ebdd72cf19c53e8e6d7ba192cc279`.

The panel examined the [command results](#phase-10-exit-1-acceptance-panel)
and the results in the [Exit 10-4 matrix](#phase-10-exit-4-acceptance-panel).
It also examined the [installation and upgrade results](#phase-10-exit-3-acceptance-panel).
Use these results only for the tested Addon and host profile.
The panel found no problem that prevents the feature freeze.
Keep the test limits and all requirements for the [open risks](risks.json).

| Condition | Owner and deadline |
| --- | --- |
| Limit follow-up changes to release blockers, defects, evidence and documentation. Use the seven commands and their tested input and export limits (PR-20). | Richard and the Phase 10 integration owner, for each follow-up change. |
| Supply improvement evidence for the Entry/Exit workload in D-P6-008 (PR-15, QA-R04). An independent reviewer must examine the evidence. D-P6-008 stays Deferred — unmet. | Richard is responsible for this work until he assigns it to a named Phase 10 integration owner. He accepts the result before beta acceptance. |
| Identify the exact beta Addon. Check the procedure for reproducible assembly. Identify the supported host profile and installation routes (PR-19). | Packaging and integration owners, before beta acceptance. The Phase 11 release owner keeps the two-build comparison requirement. |
| Provide operator guidance. Get a clean-reader review of the guidance. Complete the documented installation and first-start check (QA-R05). | Documentation and packaging owners, before beta acceptance. |

Keep B15 for comparison and rollback. Direct REA B/C production export,
LMS work and the Layout Editor stay deferred. Get the applicable authority
for beta packaging, new tests, host qualification, wider output use and
publication. After you complete the checks, ask Richard for beta acceptance.

<a id="phase-10-exit-4-acceptance-panel"></a>

## D-P10-006 Phase 10 Exit 4 acceptance panel

Richard accepts Exit 10-4 on 2026-12-12 in the test conditions.
Phase 10 is Open at 4/5. Exit 10-5 stays Pending.

> You have my acceptance, use relevant skills close out the exitnin accordance with repo policies

The panel examined protected `main` at
`8b38d206ed6f17c56b860ecea1f709b57b310301`.
The merge has the same tree as the [PR #380 commit with a PASS result](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/49023088351/job/150789127968).
All 222 standalone checks gave PASS results.

Richard was the panel chair. He made the decision. Codex presented the
evidence. An independent QA reviewer examined the evidence and risks.

The recommendation is **Proceed with bounded conditions**.
The `dissent` list in the risk review receipt is empty. The receipt has SHA-256
`67e538db77ce8c5fa12a8ab3e4837858d9dd1e97f0e5178703a9a7c7b66dc95e`.

The panel examined the results in the [validation matrix](#exit-10-4-offline-validation-matrix).
It also examined the [installed XO-001 STL result](#installed-xo-001-stl-export).
The installed SET-001 and XO-001 tests give a result for each format.
The performance evidence applies to the measured workloads in
[D-P9-037](#phase-9b-exit-6-acceptance-panel).

Richard closed the earlier [Edit menu finding](#edit-transition-and-coin-findings)
after the test did not show the error. The cause of the original FAIL
result is unknown. This decision uses that owner disposition. Keep the
records of the two STL test failures, the Coin warnings and the host profile mismatch.
Keep the FAIL result for the LMS STEP reload under [D-P9-018](#lms-chair-record-and-templot-development-panel).

Use the existing control ratings, owners and deadlines for all 24
[open risks](risks.json).

| Condition | Owner and deadline |
| --- | --- |
| Use each test result only for its tested source, input, host profile, export software and workload. Keep the test limits. Keep the diagnostics and original FAIL results (PR-01, PR-12, PR-16, PR-17, QA-R03). | Phase 10 integration and QA owners, before further use of the evidence. |
| Keep the original inputs and backup copies. Keep the controls for output publication, recovery and rights (PR-07, PR-09, PR-13, PR-21). | Export, recovery and provenance owners, before a claim outside the tested output scope. |
| Supply and review the improvement evidence under D-P6-008 before beta acceptance. Keep the build, feature scope and documentation requirements (PR-15, PR-19, PR-20, QA-R04, QA-R05). | Richard is the owner of D-P6-008 until he assigns a new owner. The applicable risk owners keep their recorded deadlines. |
| Keep the B15 comparison and rollback routes. Get the necessary authority for new tests, general host qualification, output clearance, beta acceptance, release and legacy retirement. | Richard and the applicable scope owners, before each change or acceptance. |

<a id="phase-10-exit-1-acceptance-panel"></a>

## D-P10-005 Phase 10 Exit 1 acceptance panel

Richard accepts Exit 10-1 for the seven Workbench commands on 2026-12-11.
Phase 10 is Open at 3/5. Exits 10-4 and 10-5 stay Pending.

> Cool, I approve closing Exit 10-1 for the seven agreed Workbench commands. Complete the risk panel, record the decision and update the exit. Reuse the existing evidence and keep its limits. No FreeCAD run.

The panel examined protected `main` at
`8f10c17d0115332ed11759dca564110608683c48`.
The merge commit has the same files as the reviewed commit for
[PR #362](https://github.com/Richard-Gnitnub/tracktemplate/pull/362) at
`97007dadeb8e8c5a44a5fa04fb5be4b749a2f635`.
[Standalone CI](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/48835890726/job/150162411158)
gave PASS results for all 216 checks for that commit.

Richard was the panel chair and made the decision. `/root` presented the
evidence. `/root/exit101_risk_panel` examined the evidence and risks.
The reviewer did no implementation work for these commands.
The panel recommends **Proceed with bounded conditions**.
The panel members agreed.

| Workbench command | Accepted input and evidence |
| --- | --- |
| `Create Transition` | The [Create tests](#create-transition-in-the-workbench) examined Entry and Exit in standalone Python. The FreeCAD test made one 420 mm Exit and checked Undo and Redo. |
| `Edit Transition` | The [Edit command](#edit-transition-in-the-workbench) operates on Entry and Exit. The FreeCAD test changed the length of the Exit from 420 mm to 360 mm. After save and reopen, the Exit had the same identity and length. |
| `Validate Transition` | The command uses one selected Entry or Exit. In the [FreeCAD test](#validate-transition-in-the-workbench), it checked the saved 360 mm Exit. The adapter closed the temporary document. The first review gave a PARTIAL result because the command was available before selection. A different FreeCAD menu check confirmed that the command became available after selection and unavailable again after deselection. |
| `Create B8 Turnout` | The [Create B8 test](#create-b8-turnout-in-the-workbench) used a straight Normal B8. Its handing was left-hand and its orientation was facing in the direction of travel. The switch toe was at a chainage of 1500 mm from the start of the centreline. The record passed the Build source check. The test then cancelled the folder selection. |
| `Build B8 Reference Turnout` | The [Build test](#build-b8-reference-turnout-in-the-workbench) produced 98 chairs, 16 rail parts and 32 timbers with the reviewed reference inputs. The previous B8 tests give the fit and persistence evidence. |
| `Core Generate SET-001` | The command uses the prepared curved plain line. The [Workbench DXF test](#set-001-dxf-export-in-the-workbench) gave a PASS result in FreeCAD. The previous FreeCAD tests give results for SVG, STL and STEP on the previous route. The new Workbench tests for these formats used standalone Python. D-P10-004 keeps one format, the dependency manifest and the complete output set. |
| `Selected Export XO-001` | The command uses the prepared cutting outline and the solid with the same crossover identity. The independent reviewer examined the [Workbench tests](#xo-001-selected-export-in-the-workbench) in standalone Python. [PR #174](https://github.com/Richard-Gnitnub/tracktemplate/pull/174) gives the FreeCAD format results for the previous route. The selected output and optional CSV use one directory operation. |

The seven Workbench commands use the modular package. The independent
reviewer examined the Addon entry point and the source that the commands
use. Keep the B15 workflow under its current ownership for development
comparison and rollback. Keep the installation and launcher
limits in [D-P10-003](#phase-10-exit-2-acceptance-panel).

The reviewer examined all 24 entries in the [live risk register](risks.json).
The risk states and control effectiveness stay the same. The review
receipt has SHA-256
`376c8acdbbe30ad0a6f45781146e6ac7828356a549fe9afa4490cee859cb7cd2`.

| Condition | Owner and deadline |
| --- | --- |
| Use the seven commands and the inputs in this decision. Keep B15 for development comparison and rollback (PR-10, PR-18, PR-20, PR-22). | Richard and the Phase 10 integration owner, before the project increases the scope. |
| Keep the source and input limits for each result in FreeCAD and in standalone Python. Preserve the previous FAIL results and the two `unknown-coin-view-mode` diagnostics (PR-01, PR-12, PR-16, PR-17, QA-R03). | Phase 10 integration and QA owners, before the Exit 10-4 assessment. |
| Keep the export, dependency manifest, provenance and recovery controls. Keep the input and result archives (PR-07, PR-09, PR-13, PR-17, PR-21). | Export, provenance and recovery owners, before an output claim beyond the accepted use. |
| Keep D-P6-008 Deferred — unmet. Keep the Exit 10-5 feature scope decision and the existing build, documentation and release requirements (PR-15, PR-19, PR-20, QA-R04, QA-R05). | Richard and the assigned Phase 10 and 11 owners, before the applicable acceptance decision. |

The panel used the test results that the project keeps. The current
XO-001 Workbench results are from standalone Python. Each format result
applies to its tested route, host profile and limits. Exit 10-4 owns the
full validation matrix. This decision applies only to Exit 10-1 in the
stated scope. Use the applicable decisions for FreeCAD execution, runtime
qualification, migration and output clearance. Use the applicable
decisions for beta, release and retirement of the legacy comparison route.

## Workbench selection in FreeCAD

The test compared the Addon file identities with the identities from Git commit
`a259cb506cd168f821deacaca15bc1b13138262a`.
The test used a different compatibility input for the installation.
The project owner gave approval to use the host profile for this test only.

The test used a new directory for FreeCAD user data. FreeCAD started
`TrackTemplate (Development)` after one Workbench selection. The test compared
144 installed Addon files with the data in `development-addon-manifest.json`.
The test examined the paths of the Python files that FreeCAD used for the Addon.
The test results `documents_before`, `documents_after`, and `document_events`
were empty.

The previous test stopped when FreeCAD wrote Python bytecode files in the
Addon directory. For this test, the file modes let FreeCAD only read the
Addon files. The test showed the same file data and file modes after FreeCAD
stopped.

The independent review included the result, cleanup, and off-device
preservation. The review receipt has SHA-256
`9224025089e4386661cf41fef3a7d155ed65c746549c6c745ca1345d00b64745`.
This result gives evidence of the Workbench start for
[phase exits 10-2 and 10-3](#phase-10-exit-conditions).

## `Edit Transition` in the Workbench

The Addon has an `Edit Transition` command for `Entry` and `Exit` transitions
in `FreeCAD.ActiveDocument`. The command and the FCMacro use the same software
to start the `TrackTemplate transition editor`. The Addon starts the
`TrackTemplate transition editor` only with the `Edit Transition` command.

In standalone Python, the test simulated FreeCAD and the result of
`activate_transition_editing`. The test gave a PASS result for Addon operations
with `addCommand`, `show_editor`, and `deactivate`. The
[Phase 5 evidence](../history/phase-closeouts/PHASE5_CLOSEOUT.md#phase-5-coin-renderer-and-editing-acceptance-panel)
includes results from `saveAs` and `openDocument` for the previous route.

The test of the `Edit Transition` command in FreeCAD gave a PASS result.
The test used the Addon from Git commit
`4f884ae2c2eee52044936f7b71ec908f70edf822` in [PR #340](https://github.com/Richard-Gnitnub/tracktemplate/pull/340).
The project owner gave approval to use the host profile for this test only.
The memory limit was 4 GiB. The time limit was 5 min.

The test selected the installed Workbench and used `Edit Transition`.
The command changed the length of one `Exit` transition from 420 mm to 360 mm.
The value of `undo_transactions` was 1. After `saveAs` and `openDocument`,
the transition had the same identity and a length of 360 mm.
The test gave a PASS result for cleanup after `saveAs` and after `closeDocument`.

The project keeps the two previous FAIL results. The first test stopped with
an error for `__Workbench__` in `appendMenu`. The second test stopped with
`RuntimeError: Edit Transition is disabled`. The command was active in the
initial check of the test with the PASS result. The cause of the second
FAIL result is unknown. The command output from the test with the
PASS result includes two `unknown-coin-view-mode` diagnostics.

The independent review included the result, cleanup, and off-device
preservation. The review receipt has SHA-256
`c9873b2d83f3ac084a7829f8282016b058bb67ae48a8c9c3409659c4dd568cad`.
For [phase exit 10-3](#phase-10-exit-conditions), this result gives evidence
of one `Edit Transition` workflow with `saveAs` and `openDocument`.

## Addon file test in standalone Python

The test used standalone Python and a new directory for FreeCAD user data.
The first Addon had 144 files from Git commit
`a259cb506cd168f821deacaca15bc1b13138262a`. The second Addon had 145 files
from Git commit `040e29f22c85a0339de18d85910c1ef1ceace74d`.
The 145 files had the same data as the Git files for the
[`Edit Transition` test](#edit-transition-in-the-workbench).

The test put the first Addon in the `Mod` directory. The test replaced
the first Addon with the second Addon. Then the test put the first Addon
in `Mod` again. The test compared the file data with data from Git at each
of these steps. The project keeps the two Addons.

The test used two files with the same data as their sources. The sources
were the local `user.cfg` for the Workbench selection test and
`edited-transition.FCStd` from the `Edit Transition` test.
The `edited-transition.FCStd` file contains the 360 mm transition.
The test compared the SHA-256 hashes of the two files at the three steps.
The hash of each file was the same at all three steps.

The independent review gave a PASS result for the file operations
and included off-device preservation. The review receipt has SHA-256
`246f365192b2866e3ebffef2abb406611042c08e78cafdb57d533a39d3860a30`.
A FreeCAD test of the replacement Addon is necessary for
[phase exit 10-3](#phase-10-exit-conditions).

## Test of the replacement Addon in FreeCAD

One local FreeCAD test gave a PASS result after the test replaced the
Addon in the `Mod` directory. The test used the two Git commits from the
[standalone Python test](#addon-file-test-in-standalone-python).
The replacement Addon used files from Git commit
`040e29f22c85a0339de18d85910c1ef1ceace74d`.

The test used a different compatibility input for the installation.
The project owner gave approval to use the host profile for this test only.
The memory limit was 4 GiB. The time limit was 5 min.

FreeCAD started in `PartDesignWorkbench`. The initial `user.cfg` used the
same data as the file for the Workbench selection test. The values of
`AutoloadModule` and `LastModule` agreed with the initial values before
selection, after `closeDocument`, and after FreeCAD stopped. The data in
`user.cfg` changed when FreeCAD stopped.

The test selected `TrackTemplate (Development)`. The test compared
145 installed Addon files with the data in `development-addon-manifest.json`.
The test examined the paths of the Python files that FreeCAD used for the
Addon. The test found the `Edit Transition` command.

The test used `openDocument` one time with a new `edited-transition.FCStd`
file. This file had the same data as the file from the
[`Edit Transition` test](#edit-transition-in-the-workbench).
The `Exit` transition had the same identity and a length of 360 mm.
The test used `closeDocument`. The SHA-256 of the file stayed the same.
The test kept the first Addon from the standalone Python test in a
different directory from `Mod`.

The independent review included the result, cleanup, and off-device
preservation. The review receipt has SHA-256
`ac717b34353c345949f580c44331ffe96702999e29f0722a154bf8def9df98bc`.
For [phase exit 10-3](#phase-10-exit-conditions), this result gives evidence
of one FreeCAD start with the replacement Addon and one `openDocument`
operation.

## Addon files for installation

With `--package`, the tool adds `package.xml`, `TrackTemplate.svg`, and
`NOTICE.md` to the development Addon files. The tool uses the file data
from one Git commit. The test in standalone Python compared the two sets
of Addon files. The test compared the values of `freecadmin`, `freecadmax`,
and `pythonmin` with the [runtime contract](../contracts/phase1-compatibility.json).

The two tests in FreeCAD will use different directories for FreeCAD user
data. The first test will put the Addon in `Mod/tracktemplate_dev`.
The second test will use [`AddonInstaller.run`](https://github.com/FreeCAD/AddonManager/blob/937b6877239dc78ef59eeefe8099e5f14243eda1/addonmanager_installer.py)
from Addon Manager with `InstallationMethod.GIT` and a local Git repository.

Each test will start with a test Addon. Its version number will be less
than the version number of the replacement. Each test will select the
Workbench before and after it installs the replacement. After installation,
each test will use `openDocument` with a file that has the same data as
`edited-transition.FCStd`. Each test will compare the transition identity
and length with the [`Edit Transition` result](#edit-transition-in-the-workbench)
for the 360 mm transition.

The tests in FreeCAD must use the qualified host profile
`linux-x86_64-flatpak-freecad-1.1.4-py3.13.15-qt6.11.2-coin4.0.10`.
FreeCAD for this profile was not available on the test host. The two
FreeCAD tests have no result. [Phase exit 10-3](#phase-10-exit-conditions)
is `Pending`.

## Addon version check in FreeCAD

The first start in the local installation test gave a FAIL result. The
project owner gave approval for one test sequence with the installed FreeCAD 1.1.4.
FreeCAD compared the maximum version `1.1.4` in `package.xml` with its version
`1.1.4 R45039`. The Workbench was not available because the FreeCAD version
was more than the maximum value. The test sequence stopped after the first
start.

The independent review included cleanup and the SHA-256 hashes of the two
`edited-transition.FCStd` files. Each file had the same hash before and after
the test. The review included off-device preservation. The review receipt
has SHA-256
`459076c39729609c8387f2dc26d97c264a5be0a295bb535682bb65086ae6ab69`.

The change removes `freecadmax` from `package.xml`. The `freecadmin` value is
`1.1.4`. The Workbench compares the host profile data with the data in the
[runtime contract](../contracts/phase1-compatibility.json).

The tests used the FreeCAD and Addon Manager version checks without a
FreeCAD start. The two checks accepted the new `package.xml`
for `1.1.4 R45039`. The FreeCAD installation tests for the changed Addon
have no result. [Phase exit 10-3](#phase-10-exit-conditions) is `Pending`.

## First start after the Addon version repair

The project owner gave approval for one test sequence on FreeCAD
`1.1.4 R45039` with one FreeCAD process at a time. The memory limit was
4 GiB. The time limit for the sequence was 5 min. The test used the Addon
files from Git commit `e597a7f50d30cd09b207883e412293f6a3531ab2`.
The Addon version for the first start was `0.0.1`.

The first FreeCAD start gave a PASS result. The test started in the
`Part Design` Workbench and selected `TrackTemplate (Development)` one time.
The test found the `Edit Transition` command and examined the paths of
the Python files in use. The values of `AutoloadModule` and `LastModule`
agreed with the initial values.

The sequence gave a FAIL result before the second start. The test tried
to move the Addon to the `rollback` directory. The file mode of the Addon
directory prevented the move. The test result included `PermissionError`.
A test without a FreeCAD start gave the same result with the same file modes.
The sequence stopped before the Addon update, the Addon Manager tests,
and the `openDocument` operations.

The independent review included cleanup and the SHA-256 hashes of the
two `edited-transition.FCStd` files for the 360 mm transition. Each file
had the same hash before and after the test. The review included
off-device preservation of 23 files. The review receipt has SHA-256
`5b73fea6ef4d16cdb48915dc0944f083d69744815b6120e7b57a6cbaae53ab75`.
[Phase exit 10-3](#phase-10-exit-conditions) is `Pending`.

## Two routes for Addon installation

The project owner gave approval for the four FreeCAD starts after the
[first start](#first-start-after-the-addon-version-repair). The tests used
FreeCAD `1.1.4 R45039`. The approval applies to the host profile for this
test only.

The test sequence used one FreeCAD process at a time. The memory limit was
4 GiB. The time limit for the sequence was 5 min. The tests used the Addon files from Git commit
`e597a7f50d30cd09b207883e412293f6a3531ab2`.

For the first test, a new directory had the same FreeCAD user data as the
directory for the first start. The test moved Addon `0.0.1` to the
`rollback` directory and installed `0.1.0` in `Mod`. FreeCAD started
and the test selected the Workbench.

The second test used a different directory for FreeCAD user data. Addon
Manager installed `0.0.1` from a local Git repository. On the next start,
the test selected the Workbench. Addon Manager showed `UPDATE_AVAILABLE`
and installed `0.1.0` in the same Git repository in `Mod`. The test selected
the Workbench with `0.1.0` on the next FreeCAD start.

After each installation of `0.1.0`, the test used `openDocument` with a
file that had the same data as `edited-transition.FCStd`. The transition
identity, 360 mm length, and `state_sha256` value agreed with the
[`Edit Transition` result](#edit-transition-in-the-workbench). Each file
had the same SHA-256 hash before and after the test. The values of
`AutoloadModule` and `LastModule` agreed with the initial values.

Each of the four starts gave a PASS result. The measured sequence time
was 25.82 s. This result applies to the approved host profile and the
local Git route in Addon Manager.

The independent review found that the Addon Manager update used the same
Git repository in `Mod` and kept its installation record. The review
included cleanup and off-device preservation of 54 result files.
The review receipt has SHA-256
`93ee861fa68396bab4ba87607ee51652cf4bb9f87e6647aea047f3c198c45851`.
The [acceptance panel](#phase-10-exit-3-acceptance-panel) used this result.

<a id="phase-10-private-addon-first-start"></a>

## First start of the test Addon

One local FreeCAD start on 2026-12-13 gave a PASS result for the
[documented direct installation and first start](../OPERATOR_GUIDE.md#first-start).
The test used isolated FreeCAD user data. The memory limit was 4 GiB.
The time limit was 5 min. The Flatpak app commit, platform commit and
bundled stack were the same as in the
[D-P10-002 installation tests](#phase-10-exit-3-acceptance-panel).

The test Addon used Git commit
`d30d2569e945c64646ee6f3dfd9d97bf28cd8ff7`. The parent commit is
`953d33ce368a8be4a273eb15c70e6970361c1922` on protected `main`.
The compatibility contract in the Addon had one more host profile for the test.
The other 157 Addon files had the same data as the files in the parent commit.
The SHA-256 of the installed manifest was
`6109fd3f469db01c809812251cb1cea5327ce9d6a95e431349118f4521bacf5f`.

The test used the Workbench selector to activate **TrackTemplate (Development)** one time.
The Workbench used the host profile from the compatibility contract in the Addon.
The **TrackTemplate** menu had the **Edit Transition** command.

FreeCAD opened and closed one copy of the 360 mm Exit. The identity,
`state_sha256` value and length of the Exit agreed with the input. The
fixture and the FreeCAD configuration and Addon files for the usual user
session had the same data before and after the test.
The runtime guard gave proof of process cleanup.

The independent review included a check of all 20 result files on a different device.
The SHA-256 of the review receipt is
`fa6fd81f1faa2d885cd1f0eb04477f8bf3ded3777c59bad123644e26683b808e`.
The SHA-256 of the file that contains the test results is
`417a49fa61c1590752454d9003e4f32e6b71c9d51a4244e649169facc048d77e`.
The test results include a GTK module message and a Qt session message.

This result applies only to the direct first start of this test Addon on
this host profile. The project owner must give approval for host
qualification. Phase exit 10-5 stays `Pending`.

## Create Transition in the Workbench

`Create Transition` calculates one Entry or Exit transition from the input
values. The geometry inputs use `canonical-local-left-turn-v1`. The
length unit is the millimetre. The angle unit is the radian.
`FreeCADTransitionStore.create` adds one canonical record to the active
document between `openTransaction` and `commitTransaction`.

The standalone tests gave PASS results. The tests examined command
activation, input checks, and when the command uses
`FreeCADTransitionStore.create`. For Entry and Exit, the form gave the
same results as the test function `state_for_end`. The form stayed open
with invalid inputs. With `Cancel`, the command stopped before
`FreeCADTransitionStore.create`. It also stopped if the active document
or Workbench was different after the dialog.

One local FreeCAD GUI test gave a PASS result. The test used the Addon
from commit `bcb1aeed7104e6c4397d51a6eba70c9b39942d0b` and the test code
from [PR #351](https://github.com/Richard-Gnitnub/tracktemplate/pull/351)
at commit `9eb04ba5500fb5c2c38e1f623fc2c2693816ac38`. The test used
FreeCAD `1.1.4 R45039` with a host profile for this test only. The
memory limit was 4 GiB. The time limit was 5 min.

In an empty document, `Create Transition` made one 420 mm Exit
transition in one transaction. `document.undo()` removed the record.
After `document.redo()`, the document contained the record with the same
state and identity. `Edit Transition` changed the length to 360 mm in
one transaction. After `saveAs` and `openDocument`, the record had the
same identity and length.

The test output includes two `unknown-coin-view-mode` diagnostics.
The project preserves these diagnostics in the result archive. The
independent review included the record in the file, cleanup, and
off-device preservation. The review receipt has SHA-256
`26b78181f0a8bdcb7418e873b4621aeed2944ed0fb07f3a4940f79cd10d23d2e`.

The [Exit 10-1 acceptance panel](#phase-10-exit-1-acceptance-panel) gives the limits of the acceptance.

## Validate Transition in the Workbench

`Validate Transition` examines one selected Entry or Exit transition
in the active document. It uses the exact centreline check from Phase 6.
The command reports the measured centreline length for a PASS result.
If the check or cleanup gives an error, the command reports a diagnostic.

The standalone tests used the saved 360 mm Exit record from
[`Create Transition`](#create-transition-in-the-workbench).
The tests simulated FreeCAD and Part. They examined when the command
is active, which selections it accepts, and its PASS and error messages.

The tests showed that the adapter closed the temporary document after a
successful check and after a simulated geometry error. The same documents
were open before and after each check. The same document was active.
The tests also showed the diagnostic for a simulated cleanup error.

The project owner gave approval for one local FreeCAD GUI test.
The test used FreeCAD `1.1.4 R45039` and the Addon from commit
`1d96d55e2827a39187b2841127f8ef4111678ccf`.
The memory limit was 4 GiB. The time limit was 5 min.

The runtime probe gave a FAIL result for the general host profile.
The versions of Python, Qt, and PySide were different from the specified
versions. The GUI test used the host profile with approval for this test
only.

The test opened a copy of the saved 360 mm Exit file. In the GUI,
the test selected the Exit and started `Validate Transition`.
The command gave a PASS result and reported 359.997 mm.
The adapter closed the temporary document. After the check, the document
for the saved Exit was active again. The transition record and the SHA-256
hash of the test file did not change.

The command was available before the test selected the Exit. The
independent review included this finding, the result, cleanup and
off-device preservation. The review receipt has SHA-256
`98d17ba2061bf535afe4293362aaceb84a7005f45b1644e8e50f03620d1f71cc`.

The standalone tests for the selection change gave PASS results.
The command was available only when the test selected one Entry or Exit
transition record in the active document. The command was not available
when the test removed the selection or selected more than one object.
The command was also not available for an object in a different document
or an object without a transition record. The selection check did not
start the centreline check.

One local test in FreeCAD gave a PASS result. The test examined when
`Validate Transition` was available.
The test used FreeCAD `1.1.4 R45039` and the Addon from Git commit
`32a019ac3dbc2d9900d8da654289112bb472ee72`.
The test used the host profile with approval for this test only.
The memory limit was 4 GiB. The time limit was 5 min.

The test opened a copy of the saved 360 mm Exit file.
The Workbench command was not available before the test selected the Exit.
The command became available after selection.
When the test removed the selection, the command was not available.

The test did not start the command.
The active document, transition record, and SHA-256 hash of the test file
did not change during the check. The test then closed the test document.

The independent reviewer examined when the command was available.
The reviewer also examined the test file and cleanup. The off-device preservation checks gave a PASS result.
The review receipt has SHA-256
`517aea57bd8c08147646a5216752b9d42116d1db8566f514c1e38f62ed24ce73`.

The [Exit 10-1 acceptance panel](#phase-10-exit-1-acceptance-panel) gives the limits of the acceptance.

## Create B8 Turnout in the Workbench

The `Create B8 Turnout` command makes a FreeCAD object for a Normal B8
turnout in the active document. The `handing` value is `Left-hand`.
The `orientation` value is `Facing in host travel direction`.
The switch toe is at a chainage of 1500 mm from the start of the centreline.

Select one straight centreline that agrees with the
[centreline conditions](#build-b8-reference-turnout-in-the-workbench).
Select the new object to use `Build B8 Reference Turnout`.

Tests in standalone Python gave PASS results for selection and object
creation. The Build command accepted the new object in the test.
The Create command stopped when the centreline already had a turnout.
The Create command also removed the new object when the source data
changed during the write operation.

One test in the FreeCAD GUI gave a PASS result for the installed Addon from
[PR #358](https://github.com/Richard-Gnitnub/tracktemplate/pull/358) at commit
`3fce17ee482f382b2f637a0e5524da67061ccd71`.
The test used FreeCAD `1.1.4 R45039`. The host profile had approval for this
test only. The memory limit was 4 GiB. The time limit was 5 min.

The test used one straight centreline and its `Settings` object.
The test selected the centreline and used `Create B8 Turnout`.
The command made one turnout object. The `UndoCount` value increased
by one. The `TrackTemplateReaHosts` property contained the selected
centreline.

The test selected the new object and used `Build B8 Reference Turnout`.
After a check of the source data, the command used the directory
selection function one time.
The test function returned an empty path. The command stopped before it
made a turnout model. The source data did not change.
The test closed `CreateB8ProofSource`. The process cleanup check gave a
PASS result.

The [B8 solid model tests](#b8-rail-and-timber-solids) give the previous
fit and persistence evidence. The independent review and the off-device
preservation checks gave PASS results. The review receipt has SHA-256
`63fcbf4aa73a891e0076ed247c83d3568f3022badf9dd32cb8ab3036f124c386`.

## Build B8 Reference Turnout in the Workbench

The `Build B8 Reference Turnout` command uses one selected Normal B8
turnout in the active document. The turnout is straight. Its `handing` value is `Left-hand`. Its
`orientation` value is `Facing in host travel direction`.
The switch toe is at a chainage of 1500 mm from the start of the
track centreline.

The track centreline must start at X = 0 and Y = 0. It must extend
in the direction of increasing X. The command checks that the template
width is 32 mm and the timber depth is 2 mm. It rejects other turnout
or crossover records on the same track. The command checks the selected
record and track data before it makes the reference document. It checks
them again before it completes the document.

The user selects the folder with the reviewed model and
`solid-fit-plan.json`. The command checks the SHA-256 hashes of both files.
It uses the rail and timber lines and the 98 chairs from the reviewed
model. It makes 16 rail parts and 32 timbers in a separate document.
The output has `reference-only` status.

Tests in standalone Python gave PASS results. The tests showed that
the Addon starts the modular operation with one selected B8 and the
reviewed inputs. The tests prevented access to the B15 workflow.
When the user cancelled the folder selection, the command stopped.
The tests showed that the command rejected invalid track data and
changes to the source before it completed the reference document.

The previous [rail and timber comparison](#b8-reference-turnout-from-the-workbench)
and [solid model](#b8-rail-and-timber-solids) give evidence for these inputs.
The FreeCAD test for [PR #336](https://github.com/Richard-Gnitnub/tracktemplate/pull/336)
stopped before it made the model. The B15 macro was absent from the test
files. The project keeps both the result and the comparison.

One test in the FreeCAD GUI gave a PASS result for the installed
command. The test used FreeCAD `1.1.4 R45039` and the Addon from commit
`7546fdb4f79f761ddf14d9416b86ae3421e4fbf7`. The host profile had approval
for this test only. The memory limit was 4 GiB. The time limit was 5 min.

The test made a source document and selected its Normal B8 record.
The test started the command from the Workbench menu. A test function
supplied the path to the reviewed inputs folder.
The command made a separate document with 98 chairs, 16 rail parts and
32 timbers.

The source record, track data and selection had the same values before
and after the command. The two input files had the same SHA-256 hashes
before and after the test. The Addon used the modular command without loading
the B15 macro. The test closed both documents. The process cleanup
check gave a PASS result. The [solid model](#b8-rail-and-timber-solids)
record supplies the fit and save/reopen evidence.

The independent reviewer examined the result and cleanup. The off-device
preservation check gave a PASS result. The reviewer compared each copy
with its original file. The SHA-256 hashes were the same. The review receipt has SHA-256
`8f65d8fd188e074138cf1aa1bf15d1871723f4bf77e94feeddf839f6d782d78a`.

The [Exit 10-1 acceptance panel](#phase-10-exit-1-acceptance-panel) gives the limits of the acceptance.

## XO-001 Selected Export in the Workbench

The `Selected Export XO-001` command uses the prepared `XO-001` document.
Select `XO-001 Integrated Cutting Profile` in the model tree.

The command uses one file format for each operation. For DXF and SVG, the
command uses the cutting profile. For STL and STEP, it uses the solid with
the same crossover identity. Before export, the command shows the output
paths and the message about the necessary chair checks.
The selected file and the optional CSV file become available together in
one new directory.

Tests in standalone Python gave PASS results for the Workbench command,
the output paths and the complete output set. The tests simulated the
FreeCAD writer and the document. The tests examined the result when the user
cancelled the operation, when the selection changed during export, and when
the writer gave an error. The previous output stayed the same.

The [accepted Selected Export evidence](#phase-9b-exit-1-acceptance-panel)
gives the file results for the previous route. It also gives the results
of the checks after the tests saved and opened the document again.
The [Exit 10-1 acceptance panel](#phase-10-exit-1-acceptance-panel) gives the limits of the acceptance.

## SET-001 DXF export in the Workbench

One test in the FreeCAD GUI gave a PASS result for the installed Addon from
[PR #360](https://github.com/Richard-Gnitnub/tracktemplate/pull/360) at commit
`c11e195fee9d5fce21f0a52cf4638fe4e348668e`.
The result gives GUI evidence for the export route in
[D-P10-004](#phase-10-set001-export-identity-panel).
The test used FreeCAD `1.1.4 R45039`. The host profile had approval for this
test only. The memory limit was 4 GiB. The time limit was 5 min.

The test opened a copy of the prepared `SET-001` document. It used
`Core Generate SET-001` from the Workbench menu and selected DXF only.
The test supplied the path to the output directory. The command made five
DXF files and the dependency manifest available in one directory operation.
The source document and previous output did not change.

The independent reviewer compared each DXF file with its equivalent from
the previous test. The line coordinates had the same values and sequence. The reviewer examined
each file hash in the manifest. The manifest identifies the installed Addon,
the FreeCAD host and the DXF writer. A different entry gives the SHA-256 of
the B15 comparison source. The process cleanup and off-device preservation checks
gave PASS results.

The receipt for the independent review has SHA-256
`12df0eb0d2b5f9d19018bb09bc8b2bfa442bf7b62c2d4a1060458c9c8cb6860f`.
This Workbench GUI result applies to DXF only.
The [Exit 10-1 acceptance panel](#phase-10-exit-1-acceptance-panel) gives the limits of the acceptance.

## Exit 10-4 offline validation matrix

The matrix initially used protected `main` at
`a2b66b286c6da822588cbd593b570213cbf682cb`. The matrix includes results
for the seven commands in [D-P10-005](#phase-10-exit-1-acceptance-panel)
and for the applicable regression tests that the project keeps.
Use each result only with its tested source, inputs, host profile and
limits. See the [Exit 10-4 decision](#phase-10-exit-4-acceptance-panel).

| Layer | Evidence that the project keeps | Use of evidence |
| --- | --- | --- |
| Automated | [PR #363 Standalone CI](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/48847661369/job/150204385304) gave PASS results for 216 checks. The merge commit has the same tree as the commit that CI tested. | Use the PASS results for this source. |
| Headless | [D-GOV-023](../history/phase-closeouts/PHASE9A_CLOSEOUT.md#d-gov-023-exact-freecad-114-host-qualification--2026-10-07) gives 52 FreeCADCmd PASS results. The tests used FreeCAD 1.1.4 R45039, Python 3.13.15 and Qt/PySide 6.11.2. The frozen tests for Transition state, persistence, the Coin scene and Edit still use the same source. The same applies to the frozen tests for exact geometry, the exact contract and DXF. The [FreeCADCmd test](#freecadcmd-test-of-transition-persistence) gave a PASS result for the current API and Transition persistence. | Use the D-GOV-023 results for the unchanged operations on the same host profile. Use the new PASS result only for this row. |
| GUI | [D-P10-002](#phase-10-exit-3-acceptance-panel) gives the results for direct installation. It also gives the results for installation and update through the Addon Manager with local Git. See [D-P10-005](#phase-10-exit-1-acceptance-panel) for the live Transition and B8 results. | Use the applicable PASS results. This includes the PASS result for the correction to the Validate menu. See the [reviewed Edit and Coin result](#reviewed-edit-transition-and-coin-result) for the test observations and limits. |
| Export | [D-P9-039](#phase-9b-exit-1-acceptance-panel) gives evidence for the previous SET-001 and XO-001 routes. Tests on SET-001 through the installed Addon gave PASS results for [DXF](#set-001-dxf-export-in-the-workbench), [STL](#installed-set-001-stl-export), [SVG](#installed-set-001-svg-export) and [STEP](#installed-set-001-step-export). Tests on XO-001 through the installed Addon gave PASS results for [SVG and STEP](#installed-xo-001-svg-and-step-exports), [DXF](#installed-xo-001-dxf-export) and [STL](#installed-xo-001-stl-export). | Use each result only for the input, host profile and export software in its test. |
| Performance | [D-P9-037](#phase-9b-exit-6-acceptance-panel) gives results for Track 2 cold Edit and for Edit through Validate and DXF. It also gives one reference time for each format on the previous Core Generate route. The source for the measured Track 2 operations stays the same. | Use these results for the same workloads. Before a new test with the installed Addon, define the workload and the comparison. Use the applicable baseline for the comparison. If a new export time is necessary, record the time for each format during its export operation. The previous export times give a baseline. |

The subsequent Phase 10 GUI tests used FreeCAD 1.1.4 R45039, Python
3.13.16 and Qt/PySide 6.11.3. The authority applied only to those tests.
The general runtime probe found a difference from the qualified host
profile. The disposition is `environment-or-profile-defect`.

Compare the host in the evidence with the exact host profile in the
[compatibility contract](../contracts/phase1-compatibility.json).
Use the host profile that each result identifies. See the
[FreeCADCmd test](#freecadcmd-test-of-transition-persistence)
for the PASS result on the host profile from the Edit test.
The Transition diagnostic used the
[D-P10-002 host profile](#phase-10-exit-3-acceptance-panel).
Use this host profile as the comparison for the export checks with the
installed Addon.

Get the applicable authority before each new test. Qualification and
an owner decision are necessary before general use of the newer profile.
If the host changes, compare the evidence again before you use it.

### Edit Transition and Coin findings

The first [Edit Transition test](#edit-transition-in-the-workbench)
stopped because FreeCAD called `appendMenu` before it set `__Workbench__`.
This was an `implementation-defect`. After the tested correction,
FreeCAD registered the menu when it activated the Workbench.

The next test found the menu action before it created the document.
After it created the document and called `gui.updateGui()`, it checked
the same action. The test reported `RuntimeError: Edit Transition is disabled`
before it used the command. The result gives no data for the active
document and Workbench or for command availability. It gives no data
from a second search for the menu action.

The test with a PASS result read the live command state before it read
the menu action. The command and the menu action were both available at
the first check. The current Edit command is the same as the tested Edit
command. Both tests with PASS results found an available action at
the first check.

On 2026-12-12, one local test used the same sequence to make a
420 mm Exit in a new document. The test used protected `main` at
`a901856a3cc3fef610bab153c8370fb87d26f215`. The test used the same exact
host profile as the [reviewed Edit test](#reviewed-edit-transition-and-coin-result).
The memory limit was 4 GiB. The time limit was five minutes.

At the initial check, `isEnabled()` and `isVisible()` gave `True` for
the `QAction` for `Edit Transition`. The test found the same `QAction`
again. Before and after one more `gui.updateGui()` operation,
`isActive()` and `isEnabled()` gave `True`.

The test did not start `Edit Transition`. The test closed the document.
The cleanup check gave a PASS result.

The independent review gave `PASS_WITH_LIMITS`. The previous error did
not occur in this test. The cause of the previous FAIL result is unknown.
On 2026-12-12, Richard closed this finding on the evidence from this test.
The project keeps copies of the two results on the backup device.
The review receipt has SHA-256
`10b693cb5aa1eb0200ad44b403802d7c6013aeb3f012227c8479b7fd8932d369`.

The logs for Edit and Create/Edit each give a PASS result and contain
two `unknown-coin-view-mode` messages. The Coin code rejected the mode
that it received. The logs do not give the mode value or the operation
in progress when the code rejected the mode. The effect on the
visible preview is unknown.

The edit and the save gave PASS results. The check to open the document
again and the cleanup check also gave PASS results.

Keep the findings and the original evidence.

### Reviewed Edit Transition and Coin result

On 2026-12-11, one local FreeCAD test of `Edit Transition` gave a PASS
result. The test used protected `main` at
`f569d0156dc5ce6ad0572917f5d029e0bd37c6fc` after [PR #364](https://github.com/Richard-Gnitnub/tracktemplate/pull/364).
The test used the [D-P10-002 host profile](#phase-10-exit-3-acceptance-panel)
and a private FreeCAD profile for this test only. The memory limit was
4 GiB. The time limit was five minutes.

The test changed the length of the Exit from 420 mm to 360 mm. FreeCAD
kept the edit as one operation for `Undo`. When FreeCAD opened the file
again, the Exit kept its identity and its length of 360 mm. The hash of
the file stayed the same. The test gave PASS results for the removal of
the preview, the document close operation and process cleanup.

FreeCAD processed the usual GUI events before the first check. The
`Edit Transition` menu item was available before and after the test
examined the command state. The item was also available after a GUI
refresh. The correct App document, GUI document and Workbench were
active at each check. The earlier menu failure did not occur in this
test. The cause of the earlier failure is unknown.

The test opened the file again and opened the editor. When the editor
opened, `TransitionCoinViewProviderFixture.setDisplayMode` rejected two
requests with an empty string. Each rejection gave
`unknown-coin-view-mode`. After the two errors, FreeCAD showed the editor.
The test found the Coin preview node active. The source of the empty
strings is unknown.

The test recorded the view before the edit. The result does not show
the effect of the errors on the view. The test used the FreeCAD Selection
API and did not select the preview with the mouse.

A different runtime probe used no document. It gave a FAIL result because
the host profile did not match the qualified host profile. The project
keeps the FAIL result and cleanup evidence for this probe on a different
device.

The [FreeCADCmd test](#freecadcmd-test-of-transition-persistence) gives separate evidence for
Transition persistence.

The independent review gave `PASS_WITH_LIMITS`. The reviewer examined
the test result, the test limits and cleanup. The reviewer also compared
the copies on a different device with the originals. The review receipt
has SHA-256
`4da5d53d292b3804e40733113ddf695c5fb218b675c5000474b751b87d5505d7`.

### FreeCADCmd test of Transition persistence

One FreeCADCmd test gave a PASS result for the `Headless` row of Exit 10-4.
Richard authorised one test on the exact host profile from the
[Edit test](#reviewed-edit-transition-and-coin-result).
Richard authorised use of the PASS result for this row only, after
independent review. The test used protected `main` at
`392a1cbdd95391a8d3b570563af1b5c8d395cda3`.

The test used `tracktemplate.api` and checked its path in the copy of the
source. The [Phase 4 test](../../tests/freecad_validate_phase4_transition_persistence.py)
wrote a Transition document to a temporary FCStd file. FreeCAD closed the
document and opened the file again. The Transition data and identity
stayed the same. The test copy kept all 83 `assert` checks and the Phase 4
PASS sentinel.

The test used FreeCAD 1.1.4 R45039, Python 3.13.16 and Qt/PySide 6.11.3.
The Flatpak app commit begins with `b7e0947f142c`. The KDE runtime commit
begins with `2c059c881e50`. The test used a private host profile.
The memory limit was 4 GiB. The time limit was five minutes.

The test left no open documents. The process gave exit code 0. The guard
gave a PASS result for process cleanup. A separate check of the host gave
`An existing FreeCAD session is active`. The check kept no process identity.
The next check found no FreeCAD process.

A second check of the test record gave a PASS result. It did not start
FreeCAD. The cause of the first host check result is unknown. These
checks do not show that the host was idle for the full period.

The independent review gave `PASS_WITH_LIMITS`. The reviewer checked the
host profile, API path, persistence result, test limits and cleanup.
The reviewer also compared the copies on a different device with their
source files. The review receipt has SHA-256
`671064cbd4bed14f358260658ba197b3982e8d0a4d05921e30528e35636cc164`.

The previous check for an exact D-GOV-023 host gave
`BLOCKED_BEFORE_EXECUTION`. That check found no host that matched the
specified profile. It did not start FreeCAD or give a persistence result.

General host qualification stays under
[D-GOV-023](../history/phase-closeouts/PHASE9A_CLOSEOUT.md#d-gov-023-exact-freecad-114-host-qualification--2026-10-07).
See the [Exit 10-4 decision](#phase-10-exit-4-acceptance-panel).

### Installed SET-001 STL export

One Workbench test gave a PASS result for STL with the installed Addon from
commit `236576f9f8ac52d00b1b3272d69b108effcceff0`. The test used the same
copied SET-001 input as the DXF test. The test used FreeCAD 1.1.4 R45039, Python
3.13.16 and Qt/PySide 6.11.3. The project owner authorised this test on
the specified host profile only. The memory limit was 4 GiB. The time
limit was five minutes.

The test selected STL with CSV off. The command used the FreeCAD function
`Mesh.export` once. The command made the binary STL file and the dependency
manifest available in one directory operation. The STL file contains 8,392
facets. The manifest contains the SHA-256 of the STL file.
The copy of the input file and the previous output stayed the same. The
test left no open documents. The guard gave a PASS result for process cleanup.

The two previous tests stopped before the export driver started. The first
test stopped at a combined profile check. The second test stopped at the
check of `XDG_CONFIG_HOME`. The independent reviewers classified both
results as `fixture-or-harness-defect`.

The corrected launcher set the three isolated XDG paths in Flatpak before
FreeCAD started. A test without FreeCAD checked these paths. An independent
reviewer examined the correction before the final test.

The independent reviewer checked the mesh, manifest, publication and
cleanup. The reviewer compared the evidence with its copies on a different
device. The project keeps the PASS result and both FAIL results with
their review receipts.

| Result | SHA-256 of the independent review receipt |
| --- | --- |
| FAIL at the combined profile check | `7eaaa46c8d209bbdae44bf115ffbee5759e21a4107aeca0846c89dda1e0030a7` |
| FAIL at the `XDG_CONFIG_HOME` check | `1959429bdf701cb418bde4a76a185decb8ba581e8eae73f372a3e45cefbb46e9` |
| PASS for installed SET-001 STL | `29455d64d0f1a0b5882d43d59f8a0e58c9f024f9f85d0a7a4af18d645e9f4dab` |

The PASS result applies to the tested STL operation and host profile.

### Installed SET-001 SVG export

One Workbench test gave a PASS result for SVG with the installed Addon from
commit `9954b8ac4608f9837388957453904b09d91278ec`. The test used a
copy of the SET-001 input file from the DXF and STL tests. The test used
FreeCAD 1.1.4 R45039. The project owner gave approval for one test on
this host profile.
The memory limit was 4 GiB. The time limit was five minutes.

The test selected SVG with CSV off. The test used the command once. The
command used the FreeCAD function `importSVG.export` to write five SVG files.
Two files were `Curve_Set_001_Combined_Cutting_Profiles.svg` and
`Curve_Set_001_Combined_Engraving.svg`.

In each file, 1 unit in the `viewBox` was equal to 1 mm. The first two
`viewBox` values were 0. The difference between each dimension and its
reference value was less than 0.05 mm.

The command made the five SVG files and the dependency manifest available
in one directory operation. The operation prevented replacement of an
existing directory. The manifest contained the correct SHA-256 for each
SVG file.

The copy of the input file and the previous output stayed the same. The
test left no open documents. The guard gave a PASS result for process cleanup.

The independent reviewer checked the dimensions, manifest, directory
operation and cleanup. The reviewer compared the evidence with its copies
on a different device.
The independent review receipt has SHA-256
`75c05ac3350b42c8554557559a17531edd74d6dbe469544381b2d0514b7b3b86`.
The PASS result applies to the tested SVG operation and host profile.

### Installed SET-001 STEP export

One Workbench test gave a PASS result for STEP with the installed Addon from
commit `61ed1aa8a1ad42236102e7ec663be1d95a65b000`. The test used a
copy of the SET-001 input file from the DXF, STL and SVG tests. The test
used FreeCAD 1.1.4 R45039. The project owner gave approval for one test
on this host profile. The memory
limit was 4 GiB. The time limit was five minutes.

The test selected STEP with the CSV option off. The test used the command
once. The command used the FreeCAD function `Part.export` to write
`Curve_Set_001_Track_Template_Compound.step` and
`Curve_Set_001_Combined_Solid_Assembly.step`.

The test read both files with `Part.Shape().read()`. The `isValid()` check
gave a PASS result for each shape. Each shape contained two solids. For
each axis, the minimum and maximum coordinates were less than 0.05 mm
from their reference values.

The command made the two STEP files and the dependency manifest available
in one directory operation. The operation prevented replacement of an
existing directory. The manifest contained the
correct SHA-256 for each STEP file. The copy of the input file and the
previous output stayed the same. The test left no open documents. The guard
gave a PASS result for process cleanup.

The independent reviewer examined both STEP files and the results of the
shape and coordinate checks. The reviewer checked the manifest, directory
operation and cleanup. The reviewer compared the
evidence with its copies on a different device. The independent review
receipt has SHA-256
`dbf3608e5d111b80c007076afb7913aac15222e2605125ee8541bde9bf4803a6`.
The PASS result applies to the tested STEP operation and host profile.

### Installed XO-001 SVG and STEP exports

Two local tests used the same saved XO-001 document. Its SHA-256 is
`151c2f7d96cce74b5c3dad30d48e360075e87be5246e0928175d0d1ca280a061`.
Each test used the [Edit test host profile](#reviewed-edit-transition-and-coin-result).
Each test had a memory limit of 4 GiB and a time limit of five minutes.

| Format | Tested source | Reviewed result |
| --- | --- | --- |
| SVG | `099ed60fee78e414e29bd290f97ce47a95e08b45` | PASS. The test made one SVG with five closed cutting paths at 1:1 scale and a CSV inventory. The inventory identifies the cutting profile and records `Skipped` for the solid. |
| STEP | `2459d40f1934069afa5010b7e8e3d64957d628fc` | PASS. The test made one STEP file for the linked solid with CSV off. FreeCAD read three valid solids from the file. The measured bounds were within ±0.05 mm of the bounds from the source and the reference. |

Each test used a left mouse button event to select the complete cutting
profile in the model tree. The reviewers examined the confirmation and
the publication of the files in one directory operation. They also
examined process cleanup. The source and previous output stayed the
same. The reviewers compared the results with copies on a different
device.
The independent review receipts have these SHA-256 values.

- SVG `b06a5b631b4c84c802ab8106255c7b3265b2821c64939e841fbc0c37fbd6bc8b`
- STEP `34cffef5f1463a44add96e025ddc9e85046d515d11d9a14d4998476c7a1f5621`

Two earlier SVG tests stopped before export. The first test did not
find the row in the model tree. The second test stopped when the model
tree item became unavailable during the selection check. Independent
review classified both failures as `fixture-or-harness-defect`. Keep
these FAIL results, the comparison with Qt only and the diagnostics
from the tests that passed. The PASS results apply to the tested
formats, fixture and host profile.

### Installed XO-001 DXF export

One local Workbench test gave a PASS result for XO-001 DXF. The test used
protected `main` at `15426fa3a414d8426495f68c420982ae7762b13b` after
[PR #377](https://github.com/Richard-Gnitnub/tracktemplate/pull/377).
The test used the saved XO-001 document from the
[SVG and STEP tests](#installed-xo-001-svg-and-step-exports).
The DXF test used the same host profile. The memory limit was 4 GiB.
The time limit was five minutes.

The test selected the complete cutting profile in the model tree. It
made one DXF file with CSV off. The `importDXF.export` function used
`Import.writeDXFObject` one time with version 14. The test recorded the
options that the export software used.

The DXF file contains 2,331 `LINE` entities in millimetres. The ordered
coordinates and bounds have the same values as the retained reference.
The source and previous output stayed the same. The test gave PASS
results for confirmation, publication in one directory operation,
document closure and process cleanup.

The comparison in
[PR #174](https://github.com/Richard-Gnitnub/tracktemplate/pull/174)
gives the same SHA-256 for both DXF files after it replaces variable
header values and temporary object names. The historical record does
not identify the files for the DXF software, its export method or its
GUI configuration. The PASS result applies to the installed DXF
operation on the tested fixture and host profile.

The independent reviewer examined the export options, geometry and
process cleanup. The reviewer compared the results with copies on a
different device. The review receipt has SHA-256
`f3cfbad7699530b1b11bb7e16dfebf129bed350fddf1da7f5b6adddebc17df87`.

### Installed XO-001 STL export

On 2026-12-12, one test of XO-001 STL in the installed Workbench gave
a PASS result. It used protected `main` at
`8b38d206ed6f17c56b860ecea1f709b57b310301`. It used the saved XO-001
document from the [SVG and STEP tests](#installed-xo-001-svg-and-step-exports)
and the same FreeCAD build. The memory limit was 4 GiB. The time limit
was five minutes.

The test selected the complete cutting profile and used the linked solid.
It recorded one call to the installed `Mesh.export`, with an effective
export deviation of 0.1 mm. It wrote one binary STL file. CSV was off.
The `facets` value for the file is 9,320. Its SHA-256 and bounds are the
same as the retained XO-001 STL reference.

The checks of the Addon files, publication in one directory operation
and cleanup gave PASS results. The source and previous output stayed
the same.

Two earlier tests stopped before the export software wrote a file.
The first test stopped when the model tree check reached its time limit.
The cause of this failure is unknown. The second test selected the
profile. It then rejected the temporary solid before the call to
`Mesh.export`. Independent review classified both failures as
`fixture-or-harness-defect`.

In the test with a PASS result, FreeCAD added `001` to the end of the
temporary solid label. The repaired test accepted the label.

Independent review examined the file, export settings, publication,
cleanup and backup copies. The review receipt has SHA-256
`ecbcbc778e3b0d9a9e62a7e69e995b5e4e330a7c0b3e99955f30a157c1b86ea1`.
Keep the two original FAIL results. The PASS result applies to the
installed STL operation in the test conditions.

If the SET-001 DXF host or export software changes, do a check of that
result before you use it again.

Select the supported host before you start FreeCAD. Before the test,
follow the [execution-location policy](../VALIDATION.md#validation-execution-location).
Keep the LMS STEP failure in the record for
[D-P9-018](#lms-chair-record-and-templot-development-panel) during the pause.
The matrix used evidence that the project keeps and results from checks
without FreeCAD. [D-P10-009](#phase-10-entry-exit-response-acceptance-panel) gives the decision
for the measured time of the Entry/Exit edit.

<a id="phase-10-set001-export-identity-panel"></a>

## D-P10-004 SET-001 Workbench export identity panel

On 2026-12-11, Richard gives authority for a change to the dependency
manifest. The decision applies only to Workbench export of the prepared
curved plain line in `SET-001`. The
[Core Generate contract](../contracts/core-layout-export-set.md#set-001-export-from-the-workbench)
defines the new route. Exit 10-1 stays `Pending`.

> I approve. Record the installed Addon as exporter and B15 as verified source history. Keep the manifest, one format and atomic publication. Connect SET-001 to the Workbench, prove it offline and get independent review. No FreeCAD run.

The panel examined protected `main` at
`f65f261f8dd66055b987bc4fec89c71c35cbddd1`. Richard was the panel chair
and made the decision. The presenter was `/root`. The independent risk
reviewer was `/root/set001_exit_authority_review`. The presenter and
reviewer work in the same team. The reviewer wrote no product code or
documentation for this change.

The reviewer examined all 24 live risks. The panel recommendation is
**Proceed with bounded conditions**. All participants agree. Risk states
and control effectiveness stay the same. The SHA-256 of the review receipt
is `5c917a22fcb8a3e84ea45d983a669df6601bc9f0b4a6f3cb134733e054e91187`.

| Condition | Owner and deadline |
| --- | --- |
| Examine the prepared source. Record the Addon and host identities for the export. Record the frozen B15 comparison source in a different entry. Keep the limits for output and rights (PR-07, PR-09, PR-16, PR-21). | The Phase 10 export and provenance owners, before publication of the draft. |
| Keep one format in each operation. Keep the schema-1 dependency manifest and the optional CSV file. Make the complete output set available in one directory operation. Preserve the source document and previous output (PR-09, PR-13, PR-17, PR-20). | The Phase 10 export and validation owners, before publication of the draft. |
| Use the existing command and file publisher for the complete output set. Identify the installed Addon as the exporter. Keep the previous comparison route (PR-10, PR-18, PR-19). | The Phase 10 integration and packaging owners, before publication of the draft. |
| Use the [accepted evidence for each format](#phase-9b-exit-1-acceptance-panel) in its recorded scope. Test the new command in standalone Python. The independent reviewer examines the result (PR-01, PR-12, PR-22, QA-R03). | The change owner and independent reviewer, before publication of the draft. Richard makes any later execution or acceptance decision. |

Tests in standalone Python gave PASS results for the Workbench command.
Test writers supplied files for DXF, SVG, STL and STEP. The tests used one
format in each operation. They examined the file names, dependency
manifest, optional CSV file and publication of the complete output set.
The tests showed that the previous output files stay available after a
writer error.

The previous FreeCAD tests give file evidence for the previous route.
A FreeCAD GUI result for the new route stays `Pending`.

## REA workflow in `freecad_composition.py`

`TrackTemplate.FCMacro` gives `session` and `qualification` to
`launch_workflow_with_rea_editor` in `tracktemplate/freecad_composition.py`.
During `session.launch_workflow`, this function uses
`attach_rea_trackwork_panel` for `TurnoutManagerDialog`.
When `session.launch_workflow` ends, the function sets `dialog_exec` to its
initial value. It also sets this value if `session.launch_workflow` gives
an error.

The eight tests in `validate_rea_trackwork_composition.py` gave PASS
results in standalone Python. The tests examined the operation with
`CurveInputDialog` and `TurnoutManagerDialog`. The tests examined the
inputs for `b8_reference_builder` and `c925_s1_preview` and the value of
`dialog_exec` after an error.

For [phase exit 10-2](#phase-10-exit-conditions), these results give evidence
that `TrackTemplate.FCMacro` starts the REA workflow with
`tracktemplate/freecad_composition.py`. The [acceptance panel](#phase-10-exit-2-acceptance-panel)
records the decision.

<a id="phase-10-exit-2-acceptance-panel"></a>

## D-P10-003 Phase 10 Exit 2 acceptance panel

Richard accepts Exit 10-2 on 2026-12-04. Phase 10 is Open at 2/5.

> I accept exit 10-2

Richard is the project owner and panel chair. `/root` gave the panel the
evidence for the decision. `/root/phase10_exit2_panel` did the independent
review of the evidence and risks. The panel recommendation is **Proceed
with bounded conditions**.

The panel used protected `main` at
`2fddba1f8d971928e8249d879b23061530d78c79` after
[PR #348](https://github.com/Richard-Gnitnub/tracktemplate/pull/348).
The merge has the same files as the reviewed commit
`662e9a1c5c6bb66eebbb305abf8545aba403ffbd`.
[The required check](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/48596336845)
gave a PASS result for that commit.

The [Workbench selection test](#workbench-selection-in-freecad) gives
evidence that FreeCAD loads the modular package. The
[installation tests](#two-routes-for-addon-installation) gave four PASS
results for Workbench start. In the [REA workflow checks](#rea-workflow-in-freecad_compositionpy),
eight standalone tests gave PASS results. The tests examined how
`TrackTemplate.FCMacro` starts the REA workflow through the package.
The independent reviewer found the same operation for the moved function
and its callers.

The Addon build uses files from one Git commit. The panel compared all 148
files in the new Addon with the files in the reviewed commit. One file is
different from its file in the Addon for the installation tests. This file
is `tracktemplate/freecad_composition.py`. The manifest has SHA-256
`aa04bc84aa2c18cd457498e4e9b6eda2ed8878ebc29d170311075c41e4414f1d`.

| Condition | Owner and deadline |
| --- | --- |
| Apply the decision to the Workbench start in the test conditions and to the start operation of `TrackTemplate.FCMacro`. The decision also applies to the same data in the Addon and source files. The evidence for `TrackTemplate.FCMacro` at this commit is from standalone tests. | Richard and the Phase 10 integration owner, before they accept a different scope. |
| Keep the Addon, manifest and test results. PR-19 stays Open. Compare two Phase 11 builds. | The packaging and build owner keeps the Phase 10 evidence. The Phase 11 release owner compares the two builds before release. |
| Keep each condition in the [live risk register](risks.json). D-P6-008 stays Deferred — unmet. | The risk owners, at the deadlines in the register. Richard owns D-P6-008 before beta acceptance. |

This decision accepts Exit 10-2 in the bounded scope. The applicable
decisions control other exits, runtime qualification, migration, output
and release.

<a id="phase-10-exit-3-acceptance-panel"></a>

## D-P10-002 Phase 10 Exit 3 acceptance panel

Richard accepts Exit 10-3 on 2026-12-04. Phase 10 is Open at 1/5.

> I approve closing Exit 10-3 on the reviewed evidence and scope.

Richard is the project owner and panel chair. `/root` gave the panel the
evidence for the decision. `/root/exit103_panel` did the independent review
of the evidence and risks. The panel recommendation is **Proceed with bounded
conditions**. Each person on the panel agrees.

The panel used protected `main` at
`6ad4dca57d58ce6c8f9297772b92b0a2e677a132` after
[PR #347](https://github.com/Richard-Gnitnub/tracktemplate/pull/347).
The test used Addon files from Git commit
`e597a7f50d30cd09b207883e412293f6a3531ab2`.
The test host used Flatpak FreeCAD `1.1.4 R45039`, CPython `3.13.16`,
Qt and PySide `6.11.3`, OpenCASCADE `7.8.1`, and SIM Coin `4.0.10`.
The value of `app_commit` was
`b7e0947f142c4e263d2cf950a7decb5a96f7243b0bf5adc9fda60d8e8d1eb811`.
The value of `platform_commit` was
`2c059c881e5059ea801dc963cc970b83d775de03b98e9f570b31790e1f92ab5d`.

The [first start](#first-start-after-the-addon-version-repair) gives evidence
for installation in `Mod` and first use of the Workbench. The
[`Edit Transition` test](#edit-transition-in-the-workbench) gives evidence
for one workflow with `saveAs` and `openDocument`. The panel compared the
Workbench and `tracktemplate` source files for that test with the files in
the Addon for the installation tests. The files had the same data.

The [installation tests](#two-routes-for-addon-installation) gave four PASS
results. They give evidence for Addon replacement in `Mod`, installation and
replacement with local Git in Addon Manager. For each route, the test used
`openDocument` with the 360 mm file.

| Condition | Owner and deadline |
| --- | --- |
| Keep the evidence for this decision and the previous FAIL results. The cause of `RuntimeError: Edit Transition is disabled` is unknown. Keep the two `unknown-coin-view-mode` diagnostics for the Exit 10-4 review. | The Phase 10 integration and QA owners, before they review Exit 10-4. |
| Apply this decision to this host profile, the installation in `Mod`, the local Git route in Addon Manager, and the `Edit Transition` workflow. Use the applicable decisions to qualify a host profile. Apply the applicable decisions for migration of legacy files, installation from the FreeCAD Addon Index, and release. | Richard and the applicable risk owners, before they accept a different bounded scope. |
| Keep each condition in the [live risk register](risks.json). The result gives evidence for installation and replacement in the bounded scope. D-P6-008 stays Deferred — unmet. Its evidence is necessary before beta acceptance. | The risk owners, at the deadlines in the register. Richard is the owner of D-P6-008. |

This decision accepts only Exit 10-3. Exits 10-1, 10-2, 10-4, and 10-5
are `Pending`. The plan and policy give the criteria for the other Phase
10 and release decisions.

# Phase 9B Opening Record

Status: **Phase 9A is closed at 4/4 under D-P9-010 for its frozen reference-only
scope. D-P9-041 completes Phase 9B at 6/6. All six exits are Evidenced and owner-accepted within their recorded limits.**

The [Phase 9A closeout](../history/phase-closeouts/PHASE9A_CLOSEOUT.md),
[decisions](../history/phase-closeouts/PHASE9A_GATE_DECISIONS.json) and
[risk snapshot](../history/phase-closeouts/PHASE9A_RISKS.json) preserve its history.
The [project plan](../PROJECT_PLAN.md) owns current phase and exit status.
The [Phase 9B closeout](../history/phase-closeouts/PHASE9B_CLOSEOUT.md#phase-9b-closeout-panel) records the decision.
Each decision record gives the phase status on the date of that decision.

<a id="hosted-validation-policy-panel"></a>

## D-GOV-026 accepted validation execution policy — 2026-10-30

**Owner decision:** Accepted. Richard accepted D-GOV-026 as reviewed in
[PR #234](https://github.com/Richard-Gnitnub/tracktemplate/pull/234) on 2026-10-30.
The [decision register](gate-decisions.json) preserves his full acceptance
and the previous instruction to prepare the policy. The PR merge did not supply this acceptance.

**Accepted decision:** Adopt the
[validation execution policy](../VALIDATION.md#validation-execution-location).
Make GitHub execution mandatory for its specified tests.
Authorise necessary executions on GitHub within one bounded scope for tests, inputs and resources.
These executions need no individual owner decision.
Each specified local test needs a recorded owner decision that authorises local execution.

Do not start an automatic local replacement. Keep all specified failure,
repair, input-restriction, recovery and GUI evidence requirements.

The reviewed PR head is `eea8b1a160cc533223a0f6939cda47f22eadde81`.
Its [CI run 41025763875](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/41025763875)
gave PASS results for 150 validators. Independent result review gave PASS.
The merge commit is `ed2424801ff15b2f9f263cece3465c3450b73f4b`.

The source baseline for the policy draft was `0d8f3d2b16c0aeec9a05068a445614ec34c50cca`.
Its post-merge [CI run 41017516406](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/41017516406)
gave a PASS result. The policy uses test categories from existing geometry
tests and benchmarks. It invents no memory threshold.

**Safety/risk panel:** Richard is the deciding project owner. `/root` owns
the change and technical documentation. `/root/hosted_policy_controls`
implements the local launch checks. `/root/hosted_policy_risk` independently
examined the evidence, authority and risks before implementation.
The agents share one team and workspace. This is not external independence.

The independent source/security review gave a PASS result for the launch
checks and their offline evidence. The one Documentation Review returned
`APPROVED_WITH_EXACT_CORRECTIONS`. The implementing agent applied all 46 corrections.
Final document validation gave PASS at `23192c36c7d21c52b86112bbb4f1eaa0c14f021e`.
The reviewed PR head preserves those document bytes.

The recommendation is **Proceed with bounded conditions**. The panel recorded no disagreement. [Issue #213](https://github.com/Richard-Gnitnub/tracktemplate/issues/213)
and [PR #217](https://github.com/Richard-Gnitnub/tracktemplate/pull/217) support
isolation from the workstation. They do not establish a FreeCAD memory leak.
[PR #233](https://github.com/Richard-Gnitnub/tracktemplate/pull/233) and
[run 40980935631](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/40980935631)
prove only the transition test on GitHub: one native test, no skips and verified
cleanup. The test duration was 0.624 seconds.

Its observed 58.527 MiB memory maximum and 0.577604 CPU seconds are sampled lower bounds.
They do not qualify chair capacity, total resource use, GUI execution or private-input transfer.

The [risk register](risks.json) keeps every risk and duty. No risk closes.
PR-13 keeps recovery and independent-preservation duties. PR-06, PR-07,
PR-09 and PR-21 keep input, output and rights restrictions.

PR-01 keeps GUI coverage duties. PR-15 keeps performance uncertainty.
PR-22 keeps owner authority for this decision. The routing reduces workstation
exposure but proves no product performance improvement.

| Condition | Owner and deadline |
| --- | --- |
| Verify test, input, resource and repair scope. Record each tested commit, result and cleanup. | Change Validation, before each run and before reporting its result. |
| Verify the authority for remote processing and publication. Private Templot archives and generated research geometry are not admitted by this decision. | Provenance owner, before any transfer. |
| Preserve independent recovery evidence. Temporary artifacts on GitHub are insufficient as the only recovery copy. | Project owner and Change Validation, before execution and before artifact expiry. |
| Check local refusal, references to recorded owner decisions, unchanged resource guards and lightweight checks. Complete independent source/security review. | Implementation and independent Quality Review, before draft publication. |
| Complete the finite Documentation Review and deterministic validation. Present the exact draft for the owner's decision. | Technical Author Lead, before acceptance. |

The launch checks prevent unintended local execution through the usual entry
points. They do not verify that the owner gave authority or prevent direct commands.
The policy also controls those commands. This change qualifies no GitHub GUI method or private-chair input method.

**Resulting authority:** The standing execution policy applies.
Necessary GitHub executions within an authorised bounded scope need no individual owner decision.
This acceptance gives no separate authority for the owner's "L1 dispatch" or "confidential-input transfer".
It gives no additional repair, retry, limit increase or merge authority.
The current authorised L1 implementation continues on its separate branch.
Its bounded scope for tests on GitHub, necessary inputs and resource limits need owner approval before execution.
Do not do its specified tests on the workstation.

Phase 9B stays Open at 3/6. The historical 2/2 allowance remains consumed.
Frozen XO-001 evidence stays unchanged. LMS stays paused. Issue #213 pressure
monitoring stays paused.

No physical-fit, rights, production, release or phase-exit acceptance follows.
The usual governance-change budget does not apply to this Level 3 governance and safety task.

<a id="candidate-bound-documentation-exception-panel"></a>

## D-GOV-025 candidate-bound documentation exception — 2026-10-20

**Owner decision:** Richard approves one Level 3 exception for candidate
`895b2b31ece814783780053b1bcdde24fb927b5d414830af3443222f5a336617`
and original review
`5523e04fbf26155ffec3e4cb48fc477e6326ded4f75ded4fb9e23af500cfb6b9`.
The original review keeps its `BLOCKED` verdict, empty correction record
and null completion proposal.

**Permitted route:** Record the accepted meanings in the
[occurrence-specific appendix](../TERMINOLOGY.md#candidate-bound-inventory-terminology).
Obtain one late correction supplement from original reviewer
`/root/offline_verifier_implementation` for the existing 21 findings and
every recorded occurrence. Freeze the exact recipe. Qualify the local
verifier and obtain independent code review before one application.
Rebuild the preserved derived cache. Make only the specified consequential
repairs to the three validators. Record actual validation results in a
local content-hash receipt. Obtain independent result review and stop.

**Safety/risk panel:** Richard is the deciding project owner. `/root` is
the Technical Author Lead and change owner. Original author
`/root/offline_pair_measurement` challenged the proposed exception.
The owner expressly accepts that risk-challenge independence limitation.
The agents share one team and workspace. The original reviewer retains
linguistic responsibility. A separate code reviewer checks the local
verifier before application.

The recommendation is **Proceed with bounded conditions**. The panel used
the original candidate, original review, accepted factual disposition and
static audit of the ordinary STE tooling. That tooling cannot complete
this uncommitted packet. Its source, canonical review state and historical
bindings stay unchanged.

The principal risks are authority expansion and false review or validation
attribution. The [risk register](risks.json) keeps all 24 risk duties.
No risk closes. PR-09 retains the private-output limit, PR-13 retains
preservation duties, and PR-22 retains the panel duty.

| Bounded condition | Owner and deadline |
| --- | --- |
| Preserve the original candidate, review, empty correction record, source identities and failed evidence. | Technical Author Lead, before and throughout execution. |
| Keep accepted meanings, occurrence contexts and exclusions exact. Keep existing registered meanings unchanged. | Terminology and subject owners, before the supplement freezes. |
| Account for all 21 findings and every occurrence through exact corrections or explicit owner-supported dispositions. No dummy replacements or new findings search. | Original reviewer, before application. |
| Qualify the local verifier and obtain independent code review. Verify exact preimages, complete scope and preservation. | Validation owner and separate code reviewer, before application. |
| Stop on incomplete coverage, unresolved meaning, identity mismatch, unexpected validation failure, a blocking review or changes outside the permitted scope. Permit no second supplement, application or wording cycle. | Technical Author Lead, throughout execution. |

**Resulting limits:** This is local exception completion only when its
validation and result review pass. It is not linguistic `ACCEPT`, global
terminology admission or ordinary Git lifecycle completion. These companion
additions inherit no linguistic acceptance. No commit, push, PR or merge is
authorised.

The inventory, evidence, unsupported entries, LMS pause and consumed
allowances stay unchanged. Phase 9A stays closed at 4/4. Phase 9B stays Open
at 3/6. Exits 9B-1, 9B-3 and 9B-6 stay Pending. No geometry work, rights,
programme, production or exit acceptance follows.


<a id="lms-chair-record-and-templot-development-panel"></a>

## D-P9-018 LMS chair record and private Templot chair development — 2026-10-18

**Owner decision:** Record the completed LMS chair development model as the
owner's "prototype". Pause more LMS chair development until after Phase 11.
Make all chairs from the Templot geometry for private modelling
and TrackTemplate development. Adapt those chairs through the
TrackTemplate path that the project uses. This is Level 3 direction for private development, not
phase acceptance or a change to third-party rights.

**Exact owner instruction:**

> thank you codex, that was a great first go. We shall record this as a prototype. We will pause LMS chair development for now and pick it up again as a feature post phase 11. What I really want to do now is model every templot chair using templot geometry which we've already established. This is for personal use as per provenance i don't intend to widely distribute templot designs apart from my own private modelling.
>
> So, lets do that. lets build out every chair in the templot inventory. adapt into tracktemplate as previously established and then use that inventory of templot chairs to enable track template development. In the meantime I will have a think with what to do about LMS chairing/

**LMS evidence kept for this work:** The local worktree is `lms-chair-development`, at
base commit `e5b2638f22e459f555ce4d27d3c0ab1f7bcd7707`. Its directory is
`tmp/lms-chair-development`. The directory README records how the model was made
and the limitations of the model.

The native development model contains three parts: a complete casting,
a key and a reference rail. All twelve native checks give PASS results.
FreeCAD document reload also gives a PASS result. Six native viewport captures
show the model and sections. The independent review gives
**PASS WITH FINDINGS** for this bounded native result.

The full validation suite gives a **FAIL** result because STEP reload gives a FAIL result
with `BOPAlgo_InvalidCurveOnSurface`. The STEP files stay output with a FAIL result.
The native result does not change that FAIL result.

Physical fit, continuous key
insertion, preload, retention and manufacturing capability stay unproved.
The recorded native tolerance is `1.000001e-6 mm`. This is more than the
former P1 `1e-7 mm` native tolerance ceiling. The model does not prove P1
exterior equivalence. Keep the previous stopped work and all evidence with a FAIL result.

| Record kept in the directory | SHA-256 |
| --- | --- |
| `README.md` | `eacb739f3ca2efc7840505c9f614b6bbb4c834e462167f5dbe188d407e263aa1` |
| `independent-review.md` | `932b419ac52781ffbc9ee6d702f76c6aa4d92e9059bfda7d19b9cd989d9ca5b9` |
| `validation-02/result.json` | `b83103477329cd52651a8b270d09951b1e10d688c86ea7fe520f305245f34fd7` |
| `build-03/visual-proof-02/capture-result.json` | `976b7a7a6a8ba2578343f39a230f89f9f6ba1880a9133ee2365fceda1331f380` |

**Private development scope:** Use the Templot geometry
and record its exact source coverage. A chair name alone does not prove that the adapter makes the geometry. Keep a record of missing source geometry and source geometry that the adapter does not make.
Do not make geometry that the source does not contain or report the complete set as made without evidence for the claim. These chairs can help TrackTemplate development.
This direction does not make all Templot families mandatory for the Core
release candidate or change an accepted chair definition.

The [licensing boundary](../LICENSING_BOUNDARIES.md) and
[provenance owner](../PROVENANCE.md) keep source classifications, notices and
the conditions for clearance. Research data and outputs stay local,
untracked and private-development. Personal use gives no third-party
permission or positive rights finding. No public distribution is authorised.

**Safety/risk panel:** Richard is the project owner and has decision
authority. `/root` owns the development work. `/root/offline_pair_measurement`
prepares this documentation alignment and previously reviewed the LMS development model.
Read-only challenger `/root/offline_verifier_implementation` examined the new
direction.

The reviewer wrote the local S1/L1 builder, but did not write this
documentation, the Pascal tool or the generic adapter. The agents share one
team and workspace. This is not external organisational independence.

The recommendation is **Proceed with bounded conditions**.
The challenge keeps neutral chair definitions authoritative. A Pascal tool
can help local development. It is not a mandatory product runtime dependency.
Unchanged arithmetic does not prove equivalence to the complete Templot program.

The [risk register](risks.json) keeps all 24 risk states, owners, deadlines
and controls. No risk closes.

PR-09 keeps the private-output limit.
PR-13 keeps preservation duties. PR-22 keeps the independent panel duty.
Unresolved source geometry and rights stay with their owners.

| Bounded condition | Owner and deadline |
| --- | --- |
| Preserve the LMS model, output with a FAIL result and previous evidence. Keep more LMS development paused until after Phase 11. | Development owner, during this work. |
| Distinguish declared chairs, available source geometry, generated chair components and validated assemblies. Keep unsupported loose-pin modes and all FAIL results in view. Keep data and output private. | Chair-definition and provenance owners, before each development use or completion claim. |
| Record hashes for the source, source members and extracted fragments. Record the compiler, the data that control it, all global variables and inputs. | Development owner, before each generation claim. |
| Check source positions, planes and complete coverage after the adapter puts faces into groups or divides them into triangles. Record the measured differences and FAIL results. | Geometry and validation owners, before each geometry claim. |
| Complete the Documentation Review lifecycle. Preserve all exits that the plan records and rights limits. | Change owner and Technical Author Lead, before this documentation alignment becomes the controlled baseline. |

**Limits for this decision:** Phase 9A stays closed at 4/4 for its frozen reference-only
scope. Phase 9B stays Open at 3/6. Only Exits 9B-2, 9B-4 and 9B-5 are
Evidenced and owner-accepted. Exits 9B-1, 9B-3 and 9B-6 stay Pending.

All six exact criteria stay unchanged. D-P6-008 stays Deferred — unmet.
TERM-R04 stays open. Project status stays `unknown`.

This decision accepts no production package, output clearance, rights,
performance result, release or phase closeout. It gives no publication or
integration authority. Previous decisions and their evidence stay unchanged.

<a id="phase-9b-exit-4-acceptance-panel"></a>

## D-P9-017 Phase 9B Exit 4 acceptance panel — 2026-10-13

**Decision boundary:** Richard accepts only Exit 9B-4 under D-P9-016 with all
recorded limitations. The accepted source is protected `main`
`0b93551920a5da013266c06ec75dd6f664dd96f2` after
[PR #171](https://github.com/Richard-Gnitnub/tracktemplate/pull/171).
Its tree is the same as the reviewed tree at `6dd0636f89e82724f9638b9f5d4c6958512d2aa1`.
[CI run 38463966509](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/38463966509)
gave a PASS result for that exact `main` commit.

Phase 9B is Open at 3/6. Only Exits 9B-2, 9B-4 and 9B-5 are Evidenced and owner-accepted.
Exits 9B-1, 9B-3 and 9B-6 stay Pending. All six exact criteria stay unchanged.
Phase 9A stays closed at 4/4 for its frozen reference-only scope.

**Exact owner instruction:**

> As project owner, I accept Phase 9B Exit 9B-4 as Evidenced and owner-accepted under D-P9-016, with all recorded limitations preserved.
>
> Complete the necessary Level 3 alignment and publish one exact-green draft PR.
>
> Retain the completed worktree until independent preservation is proved. Do not force retirement.
>
> No new implementation, additional exit acceptance, production clearance or phase closeout.
>
> Stop for integration authority.

**Exact criterion:**

> Representative output manifests reproduce the complete package/dependency classification. They cannot claim `project-cleared` if an applicable input is replaced by a restricted or unresolved source.

**Accepted evidence:** The [D-P9-016 panel](#phase-9b-core-dependency-manifest-panel)
keeps the implementation evidence, receipt identities and source limitations.
The [output contract](../contracts/core-layout-export-set.md#dependency-manifest)
keeps the supported curved plain-line scope and excluded inputs.
This decision accepts that representative evidence. It does not extend the supported scope.

The native proof gave a PASS result for 14 cases. The real-GUI proof gave a PASS result for eight scenarios
with CSV on and off. Each completed Core output set includes schema-1 JSON.
Its ten dependency records identify canonical information, installed product
source, FreeCAD/exporters and seven inherited lineage groups.
The checks compare output hashes and preserve the editable model and previous output.

[Manifest tests](../../tests/validate_core_dependency_manifest.py) bind all seven
lineage groups to the canonical provenance register.
They reject missing lineage, false clearance claims and changed classifications.
Restricted, reference-only and unknown inputs cannot produce `project-cleared` output.
The separate [manifest clearance gate](../../tools/validate_dependency_manifest.py),
[licensing controls](../../tests/validate_licensing_controls.py) and
[package checks](../../tests/validate_phase4_chair_definition.py) keep their own boundaries.
Those separate checks do not show that Core Generate uses a chair package.
Selected export receives no new manifest requirement or acceptance.

The assessment done independently compared all 82 native and 103 GUI source hashes
with the accepted `main` commit. Both host receipts match their recorded hashes.
No new FreeCAD or real-GUI proof is necessary for this documentation alignment.
Keep `CM-SR-01`, the initial failed review, failed proofs and their classifications.
The corrected evidence does not replace that history.

**Safety/risk panel:** Richard is the project owner, panel chair and deciding
authority. `/root` supplies this alignment.
Read-only reviewer `/root/exit9b4_acceptance_risk` examined the acceptance scope,
source identities, evidence, limitations and all 24 risk records.
The reviewer did not write product source, tests or canonical prose for this change.
The agents share one team and workspace. This is not external organisational independence.

The recommendation is **Proceed with bounded conditions**.
The panel records no unresolved dissent or blocker. It identifies no critical fact that is missing.
All 24 risk states, severities, owners, deadlines, treatments and controls stay unchanged.
No risk closes. Each risk owner keeps the duties in the [current register](risks.json).

PR-09 stays Critical/Open/Partial. PR-13 stays Critical/Open/Effective for its current scope.
PR-17 stays Critical/Open/Partial.

The panel receipt is `tmp/exit9b4-acceptance-risk.json` in the primary repository,
SHA-256 `5a92fe95c199209c8e53a26adcfa83f45b47ee81a1d3b67e59276120baec9f9a`.

| Bounded condition | Owner and deadline |
| --- | --- |
| Keep this acceptance within the D-P9-016 scope, evidence and operating conditions. | Project owner and Phase 9B export owner, at admission and for each later claim. |
| Preserve all risk duties, failed evidence and existing acceptance boundaries. | Technical Author Lead and current phase owner, before and after draft publication. |
| Keep the completed worktree until independent preservation is proved. Do not force retirement. | Change owner, during this cycle and before any later retirement. |
| Complete independent review. Complete the Documentation Review lifecycle. CI must give a PASS result for the exact PR head. Publish one draft PR. Stop for integration authority. | Technical Author Lead, independent reviewer and change owner, before draft publication. |

**Preserved limitations:** Output stays private-development. Project status stays `unknown`.
Reference-only and unknown classifications stay unchanged. This decision supplies no compatible rights disposition.

Hashes of installed source files do not show the identity of Python code in memory or all host files.
A canonical signature does not show independent shape regeneration.
The qualified Linux ext4 conditions and supported failure model stay.
There is no assurance for every file system. There is no assurance against changes that another process makes at the same time to cause damage.
There is no assurance that files stay available after a system interruption
or that recovery occurs after FreeCAD stops and starts again.

Geometry, package bytes, numerical limits, the 113-entry register and legacy-retirement conditions stay unchanged.
D-P6-008 stays Deferred — unmet. TERM-R04 stays open.

This decision accepts no physical fit, preload, retention, manufacturing capability,
production package, output clearance, rights, performance result or release.
It accepts no other exit and closes no phase. Start no new implementation.
Publish one exact-green draft PR. Then stop for integration authority.

## Phase 9B Core dependency manifest panel

**Date and decision:** 2026-10-13, D-P9-016. The owner authorises the Core Generate
dependency-manifest policy and one bounded implementation towards Exit 9B-4.
The [architecture](../ARCHITECTURE.md#d-p9-016-core-generate-dependency-manifest)
owns the policy. The [output contract](../contracts/core-layout-export-set.md#dependency-manifest)
owns its implementation requirements. The [decision register](gate-decisions.json)
keeps the owner authority and exclusions.

The owner states:

> As project owner, I approve the proposed Level 3 Core Generate dependency-manifest change for Exit 9B-4.
>
> Authorise the necessary alignment and one bounded implementation under existing repository governance.
>
> Preserve all existing acceptance boundaries. Publish one exact-green draft PR, then stop.

**Outcome:** The usual Core Generate route must include one schema-1 JSON file.
That file belongs to the same full output set as the selected output files
and optional CSV.
The first bounded scope covers curved plain-line `TrackTemplateCompound`
shapes and centrelines. Missing manifest input data must stop the directory
operation with a diagnostic that the operator can see. The operation must also stop if these
data do not agree or are not in the supported bounded scope.

This restriction changes export availability.
It does not remove the committed editable Generate result.
The manifest must identify output hashes, canonical information, product
source, FreeCAD and its exporters, and applicable existing classifications.
It keeps `reference-only` and `unknown` status.
It does not change a B14 fixture copy into evidence of a new B16 Generate
operation. The Core Generate GUI proof must prove this source difference.

**Safety/risk panel:** Richard is the project owner, panel chair and deciding
authority. `/root` presents the bounded change.
Read-only reviewer `/root/after170_phase9b_choice` examined the approved policy,
API, architecture, security and provenance boundaries and all 24 risk records.
The reviewer wrote no product source, tests or canonical prose.
The reviewer previously supplied read-only programme advice.
The agents share one team and workspace. The review does not operate independently of that team.

The recommendation is **Proceed with bounded conditions**.
The receipt for the review done independently is
`tmp/core-dependency-manifest/architecture-risk-review.json`, SHA-256
`0e8e425ed888055de2c82473ed60853becf7e719bf97327b3cb6d2a6bc6352c5`.
The panel records no unresolved dissent or authority blocker.
The implementing agent must prove strict input checks and full manifest
input data for the supported bounded scope.
The implementing agent must also prove hashes of temporary output files and the specified
conditions that stop output.
Qualified FreeCAD, GUI and source review done independently must finish before the
draft PR with a PASS result from CI for its exact candidate.
This panel recommendation does not accept the product change.

All 24 risk states, severities, treatments, controls, owners and deadlines stay
unchanged in the [risk register](risks.json). No risk closes.
PR-09 stays Critical/Open/Partial. PR-13 stays Critical/Open/Effective for its
current scope. PR-17 stays Critical/Open/Partial.
The named risk owners retain their duties and deadlines.

PR-01 and QA-R03 keep wider workflow coverage.
PR-09 keeps output rights-state controls.
PR-16 keeps input and invalidation duties.
PR-17 keeps document preservation and recovery duties.
PR-13 keeps backup and restore duties.

PR-15 and QA-R04 keep performance duties.
PR-22 keeps independent acceptance.
PR-10 and PR-18 keep comparison and removal conditions.
The chair and rights-state risks keep their production evidence duties.

**Implementation evidence:** The bounded Core route records ten `dependencies`
items: canonical information, installed product source, FreeCAD/exporters and
seven existing lineage groups.
It writes the schema-1 JSON with hashes of output files in the same full
output set. CSV stays optional.
Standalone schema checks give a PASS result.
Checks of rejected data, the directory operation and previous routes also
give a PASS result.

The qualified native proof gives a PASS result for 14 cases on FreeCAD 1.1.4.
It keeps the B14 fixture copy, previous outputs and exact state of the
editable document unchanged.
It proves legacy output comparison, equal hashes of canonical information
and source across repeated operations, and save/reopen preservation.
The software rejects different, translated, rotated and reversed planned shapes
before it writes temporary output.
This proof starts from a legacy document copy.
It does not prove a new B16 Generate operation.

The receipt is
`tmp/core-export-atomic/native-runs/20261013T185758530171Z/result.json`, SHA-256
`4c06b93bc25b900e505078122aa95a026d1ec4804bccf58452e667cab3a4d4ee`.

The Core Generate GUI proof gives a PASS result for all eight scenarios on
the same qualified host profile.
The current B16 route makes curved plain-line `TrackTemplateCompound` shapes
and centrelines. The source stays B15.
Output with CSV contains 15 files. Output without CSV contains 14 files.
Each output set includes the schema-1 JSON and hashes of the output files.

The GUI proof keeps previous output, the editable model, selection,
preferences and save/reopen state unchanged.
Malformed or missing manifest input data give diagnostics that the operator can see.
No completed output file becomes available in these conditions.
The summary distinguishes CSV from JSON and states that the output rights
state stays unresolved.
The folder-open check verifies its selected path only.
It does not prove an operating-system file-manager launch.

The receipt is
`benchmark-output/freecad-bridge/phase7-core-layout-export-workflow-runs/core-dependency-manifest-2/run.json`, SHA-256
`3d19b16ad873ce845e0cb337072250063c9594436d8eff1e4dc67f4c8e3a9bdf`.

Review done independently found a missing planned-shape check, recorded as
`CM-SR-01`. Its first repair gave a PASS result for the native fixture copy
but rejected a new Generate operation.
Live GUI diagnosis identified the existing document-assignment difference.
The corrected comparison checks that initial `Shape.Placement.toMatrix().A`
values are equal. It also checks that the `exportBrepToString()` bytes from
temporary copies are equal. It changes no source shape or tolerance.

The corrected native and GUI proofs use that corrected source.
Initial failures, diagnostic evidence and classifications stay in
`tmp/core-dependency-manifest/`.
Installed-file hashes do not prove the identity of Python code in
memory or all files that FreeCAD uses.
Source hashes are equal before and after each new qualified process.

The source review done independently gives **PASS** with no open blocker.
The reviewer reconciles the corrected native and GUI proofs with the source.
The receipt is `tmp/core-dependency-manifest/source-review-final.json`, SHA-256
`2093fd17a9807e695ab98dbe590641c74d9561315aa6a7495370f220d75e23cc`.
The initial review receipt and finding remain unchanged.

**Limits and next boundary:** Phase 9A stays closed at 4/4 for its frozen
reference-only scope. Phase 9B stays Open at 2/6.
Only Exits 9B-2 and 9B-5 are Evidenced and owner-accepted.
Exits 9B-1, 9B-3, 9B-4 and 9B-6 stay Pending.
D-P6-008 stays Deferred — unmet. TERM-R04 stays open.

Railway calculations, shapes, the 113-entry register, numerical limits, selected export and frozen
B14/B15 stay unchanged. Output stays private-development.
Project status stays `unknown`.
No physical fit, preload, retention, manufacturing, rights-state, production,
performance or release acceptance follows.
The qualified Linux ext4 conditions and supported failure model stay.
There is no assurance that files stay available after a system interruption
or that recovery occurs after FreeCAD stops and starts again.

After CI gives a PASS result for the exact candidate, publish one draft PR.
Then stop. Do not merge. Do not start one more outcome.

## Current owner view
| Field | Current position |
| --- | --- |
| Current state | Phase 9A stays closed at 4/4 under [D-P9-010](../history/phase-closeouts/PHASE9A_CLOSEOUT.md#phase-9a-closeout-panel). D-P9-041 completes Phase 9B at 6/6. All six exits are Evidenced and owner-accepted within their recorded limits. Phase 10 is Complete at 5/5 under D-P10-012. Phase 11 is Open at 1/7 under D-P11-003. |
| What changed | [D-P9-040](#phase-9b-exit-3-acceptance-panel) accepts Exit 9B-3 for the turnout software in the test conditions. [D-P9-018](#lms-chair-record-and-templot-development-panel) records the completed LMS chair development model as the owner's "prototype". More LMS chair development is paused until after Phase 11. [D-P10-001](#phase-10-opening-panel) starts Phase 10. [D-P10-002](#phase-10-exit-3-acceptance-panel) accepts Exit 10-3 in the test conditions. [D-P10-003](#phase-10-exit-2-acceptance-panel) accepts Exit 10-2 in the bounded scope. [D-P10-005](#phase-10-exit-1-acceptance-panel) accepts Exit 10-1 for the seven Workbench commands. [D-P10-006](#phase-10-exit-4-acceptance-panel) accepts Exit 10-4 in the test conditions. [D-P10-009](#phase-10-entry-exit-response-acceptance-panel) records Richard’s acceptance of the measured time for the Entry/Exit edit in this test. [D-P10-011](#phase-10-beta-exit-acceptance-panel) records Richard’s acceptance of the beta for manual installation of the Addon in that decision. [D-P10-012](../history/phase-closeouts/PHASE10_CLOSEOUT.md#phase-10-closeout-panel) records the owner's decision to complete Phase 10. [D-P11-001](#phase-11-opening-panel) starts Phase 11. |
| What now works | TrackTemplate uses the same software to calculate rail, timber and chair positions from the turnout input data. The B8 assembly and the checks on B and C crossings give evidence for these positions. The LMS chair that the project keeps has three parts: a complete casting, a key and a rail. Its native checks and FreeCAD reload give PASS results. Independent review gives PASS WITH FINDINGS for the native development model. |
| Limitations/findings | The full LMS validation suite gives a FAIL result because STEP reload gives a FAIL result. STEP output is not qualified. Physical fit, production and rights clearance are not accepted. All previous acceptance limits apply. The 24 risks stay open. <br><br>This acceptance applies only to the Entry/Exit edit in the test conditions. TERM-R04 stays open. Output stays private-development. Project status stays `unknown`. |
| Owner decision | In [D-P11-003](#phase-11-exit-5-acceptance-panel), Richard accepts Exit 11-5 for installation and operation in the test conditions. The D-P11-002 Addon operated without access to the worktree after the “Direct installation” procedure. Richard accepts the turnout software in the test conditions. The remaining checks and production package clearance can occur after Exit 9B-3. Keep the source geometry and provenance. Under D-P10-009, the D-P6-008 improvement condition for the tested Entry/Exit edit is no longer necessary. |
| Next action | Keep the C10 baseline and the TO-001 and XO-001 regression tests. Keep the record of the remaining checks under [D-P9-019](#rea-bc-scope-panel). If work on the software shows that a check is necessary for a new condition, add a test. Preserve the LMS model and its evidence with a FAIL result. Compare the SET-001 STEP files with the reference geometry. Do not start FreeCAD. |

<a id="phase-9b-exit-5-acceptance-panel"></a>

## D-P9-015 Phase 9B Exit 5 acceptance panel — 2026-10-13

**Decision boundary:** Richard accepts only Exit 9B-5 under D-P9-013/D-P9-014
with all recorded limitations. The accepted source is protected `main`
`4bc8508b6f4ce4ec0056a684181e91a650da289e` after
[PR #168](https://github.com/Richard-Gnitnub/tracktemplate/pull/168).
Its tree is the same as the tree at reviewed head `00a5f2e5c8b8965ba80e7bd9b99e63510316eadc`.
[CI run 38409599795](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/38409599795)
gave a PASS result for the source at that commit.

Phase 9B is Open at 2/6. Only Exits 9B-2 and 9B-5 are Evidenced and owner-accepted.
Exits 9B-1, 9B-3, 9B-4 and 9B-6 stay Pending. All six exact criteria stay unchanged.
Phase 9A stays closed at 4/4 for its frozen reference-only scope.

**Exact owner instruction:**

> As project owner, I accept Phase 9B Exit 9B-5 as Evidenced and owner-accepted under D-P9-013/D-P9-014, with all recorded limitations preserved. Authorise the necessary Level 3 alignment and one exact-green draft PR. Do not merge or begin new implementation.

**Exact criterion:**

> Export failure cannot replace only part of an accepted output set or corrupt the editable model.

**Accepted evidence:** The independent assessment examined the recorded evidence
for the usual B16 `Core Generate` and `Export selected production items` routes.
The [D-P9-013 panel](#phase-9b-core-export-policy-panel) and
[D-P9-014 panel](#phase-9b-selected-export-policy-panel) keep the detailed proofs.
No new FreeCAD or real-GUI proof is necessary for this documentation alignment.

| Accepted duty | Evidence and limit |
| --- | --- |
| Full output and previous files | The two usual routes use the same directory operation without replacement. The qualified error conditions preserve previous output. CSV stays optional. The directory includes CSV when the operator selects it. |
| Editable state | `CoreExportDocument` keeps temporary objects outside the editable `App.Document`. The qualified errors, source identity/history checks and save/reopen evidence show that the editable state stays the same. A failed close can keep an identified temporary `App.Document`. |
| Operator decision and results | The selected route preserves the selected data and paths through the operator decision and file operations. After the final directory becomes available, results keep completed counts and paths if an error occurs. Errors before that operation report no completed files. |
| Formats and chairs | Representative SVG/DXF/STL/STEP and optional CSV checks pass. The selected real-GUI tests use SVG with CSV on and off. Live turnout and crossover chair decisions stay unchanged. |

The assessment is `tmp/after168/exit9b5-independent-assessment.json` in the primary repository,
SHA-256 `613fbb737482d448a96cf509a9619006bd2515a22e1d393f6c6ffab6e07a61a3`.
It identifies each receipt, source comparison, limitation and finding disposition.
The final independent source review has SHA-256
`0caeeb6ca2e3970151a9d9c31fa7365d93727b72ccd676b923a9d0d6adb77a83`.
The final selected validation receipt has SHA-256
`7335fe74f43388adddd78bcd7d4c633797a79cc81af411abbbe6badcf5d41743`.

The assessment uses the recorded Core evidence. It gives no new Core check of `main` at this admission.
The Core command, file adapter, `CoreExportDocument` and policy stay the same.
Subsequent changes connect the selected route and keep the previous comparison test setup.
Independent source review and affected standalone Python checks examine those changes.
The final selected FreeCAD and real-GUI proofs also use those same operations.

**Findings:** `SR-01`/`SR01-retained` is satisfied only for the usual selected route.
D-P9-014 supplies accurate operator controls and makes all selected files available together.
`selected-whole-set-retained` is satisfied only for that route by the shared directory operation without replacement.
The qualified error conditions prove that previous output stays the same.

The previous APIs that write files separately keep their limits. They receive no new acceptance.
The final independent source review records `SEL-QR-01` and `SEL-QR-02` as resolved.
Keep the first blocked review, failed proofs or proofs that were not completed and frozen B14/B15 evidence.

**Safety/risk panel:** Richard is the project owner, panel chair and deciding authority.
`/root` gives the information for this documentation alignment. `/root/selected_set_architecture_risk` challenges the evidence and all 24 risks.
That reviewer authored no retained implementation or test change.
Previous work included architecture advice, source review and the independent assessment.

The agents share one team and workspace. This is not external organisational independence.
The Technical Author Lead records the decision but does not supply acceptance authority.

The recommendation is **Proceed with bounded conditions**.
The panel receipt records `unresolved_dissent=[]`, `substantive_blockers=[]` and `critical_missing_facts=[]`.

All 24 risk states, severities, owners, deadlines, treatments and control effectiveness values stay unchanged.
No risk closes. Each risk owner keeps the duties in the [current register](risks.json).

PR-09 stays Critical/Open/Partial. PR-13 stays Critical/Open/Effective for its current scope.
PR-17 stays Critical/Open/Partial. The other workflow, recovery, rights, performance and independent acceptance duties stay.

The panel receipt is `tmp/exit9b5-admission/risk-panel-input.json`, SHA-256
`fcb5843b53a6962ebc111664f8e5c13dfa0660506eb4d8e043120433f2b26f88`.

| Bounded condition | Owner and deadline |
| --- | --- |
| Keep this acceptance within the named routes, source, evidence and operating conditions. | Project owner and Phase 9B export owner, at admission and for each subsequent claim. |
| Preserve all risk duties, historical failures, comparison paths and the different Entry/Exit authority. | Technical Author Lead and current phase owner, before draft publication and thereafter. |
| Record the two previous selected finding dispositions only for the usual route. | Phase 9B selected-export owner and Technical Author Lead, in this alignment. |
| Complete the sole Documentation Review, final validation, independent review of test changes and CI checks for the PR head. Publish one draft PR with that head. Stop. | Technical Author Lead, independent reviewer and change owner, before draft publication. |

**Preserved limitations:** Qualification applies only to the existing Linux ext4 host with an operator-controlled output directory.
Unsupported directory operations fail closed. There is no assurance for every filesystem or malicious concurrent changes.
There is no assurance that files stay available after a system interruption or recovery after FreeCAD stops and starts again.
D-P6-003/D-P6-004 and accepted D-P6-005 keep their own Entry/Exit authority.
Their pair recovery does not become authority for one of the two usual routes.

Historical GUI recipes keep their recorded host and policy limits. This cycle did not change or repeat every historical GUI recipe.
GUI restoration evidence starts at the adapter invocation. It does not accept raw selection event history before the operator decision.
The folder-action proof checks the target passed to the opener without starting the operating-system file manager.
Crossover output after save/reopen still has the recorded serialisation difference.
This decision gives no universal byte-equivalence claim or new numerical tolerance.

Geometry, package bytes, numerical limits, the 113-entry register and legacy-retirement conditions stay unchanged.
D-P6-008 stays Deferred — unmet. TERM-R04 stays open. Output stays private-development.
Project status stays `unknown`.

This decision accepts no physical fit, preload, retention,
manufacturing capability, production package, output clearance, rights, performance result or release.
It closes no phase and accepts no other exit.

**Publication boundary:** Complete only the necessary Level 3 documentation alignment and validation.
Publish one draft PR after CI gives a PASS result for its exact head.
Do not merge. Do not start new implementation.

<a id="phase-9b-selected-export-policy-panel"></a>

## D-P9-014 selected export policy panel — 2026-10-13

**Decision boundary:** Richard accepts the policy for the usual B16
`Export selected production items` route and one bounded product change
towards Exit 9B-5. This Level 3 decision changes output paths and replacement
behaviour. It accepts no phase exit.
The source at the start is protected `main`
`98f637723154b1038c161bda7456650e37edf28f` after PR #167.

**Exact owner instruction and adopted policy:**

> As project owner, I approve the Level 3 selected-export publication policy in `tmp/after167/export-outcome-review.md`. Authorise the necessary alignment and one bounded implementation for Exit 9B-5, preserving all stated limitations and existing authority. Publish one exact-green draft PR, then stop. No merge or exit acceptance.

> Adopted policy:

> As project owner, I approve the Phase 9B policy for the normal B16 “Export selected production items” route: each operation publishes its complete requested output set in a unique new directory inside the directory selected by the operator. One no-replace directory operation makes the complete set available. CSV remains optional and is part of that same set when requested. Previous output files and directories remain unchanged. The selected route no longer offers replacement of existing outputs. Authorise the necessary Level 3 alignment and one bounded implementation, including truthful preview, confirmation, results and output-folder controls for the changed paths. Preserve existing member naming rules, content requirements, selected scope, record identities and isolated-document operation. Qualify publication only on the existing qualified Linux ext4 host with an operator-controlled directory; make no durability or restart-recovery claim. Preserve frozen B14/B15 comparison paths, retained comparison APIs, Core Generate policy and D-P6-003/D-P6-004 boundaries. This decision accepts no phase exit, production output, rights, performance or release result.

The adopted policy above preserves the complete approved meaning from
`tmp/after167/export-outcome-review.md`, SHA-256
`871eac5ba50679c7b7798df0e3e63fe732443188a7a07b8e9842ac4eb9a21685`.
The [architecture](../ARCHITECTURE.md#d-p9-014-selected-complete-output-set)
owns the canonical policy for the selected operation.
The [selected API requirements](../contracts/selected-export-set.md)
own the API, operating conditions and necessary checks.
D-P9-013 continues to own Core Generate. D-P6-003/D-P6-004 keep their Entry/Exit authority.

**Gap and preserved findings:** PR #165 preserved previous file data after
usual output errors. PR #166 isolated the temporary FreeCAD objects.
Neither result made all selected output files available together.
The selected route could leave only some destination files replaced after
failed restoration.

The inherited dialog also gave an assurance that the operation could not supply.
The Phase 9B owner for the selected operation keeps both duties until
evidence shows that the new operation satisfies them. The previous results and their limits stay.

**Safety/risk panel:** Richard is the project owner, panel chair and deciding
authority. The implementing agent presents the policy and bounded change.
Independent reviewer `/root/selected_set_architecture_risk` examined all 24
risk records and the architecture, API and security conditions before implementation.
The recommendation is **Proceed with bounded conditions**, with no dissent.
The reviewer made no product, test or canonical-document changes.

The agents share one team and workspace. This is not review by a different organisation.

The receipt is `tmp/selected-export-set/architecture-risk-review.json`, SHA-256
`a0bdb8dd9459133c9864d858fd1662296119c8bee0e655a29cb62fa3510051ec`.
Its conditions specify one directory and the full set of files that the operator accepted.
They also specify accurate completed counts, optional CSV, restoration of the compatibility component and real-GUI evidence.
PR-09 keeps rights and output controls. PR-13 keeps backup, restore and
previous-output preservation duties. PR-17 keeps editable-document recovery duties.

The selected product change uses the same file adapter for the full output set and the same isolated FreeCAD adapter. It adds no different filesystem protocol.
The independent risk input gives no acceptance for the product change or phase exit.

All 24 risk states, severities, owners, deadlines, treatments and controls stay
the same in the [current register](risks.json). No risk closes.

**Implementation evidence:** The [standalone selected-set test](../../tests/validate_selected_export_set.py)
gives a PASS result for 15 application conditions and 10 GUI-policy conditions.
The retained selected and Core standalone checks also give PASS results.
The selected command makes a copy of `plan` that includes the `extra_skipped` data.
It uses the same Core command for the full output set, file adapter and isolated FreeCAD adapter. It adds no different filesystem protocol.

The [real-GUI test](../../tools/freecad_bridge/run_selected_export_set_gui.py)
gives a PASS result for SVG with CSV on or off, cancellation, a writer
error and an occupied final path. It examines the preview, confirmation and
result. It clicks the completed-directory button and records the path sent
to the opener. It does not start the operating system's file manager.

Previous output and editable-document state stay the same.
Save and reopen checks pass on FreeCAD 1.1.4.
The result is
`benchmark-output/freecad-bridge/selected-export-set-runs/20261013T122523229422Z/run.json`,
SHA-256 `e3f80743425b5e034e45fa656c00f518e0d18fdf7bf8d6a1b70728c98fcfa9a4`.

The first applicable GUI test showed a change to the selected production data between previews.
The inherited `refresh_preview` added the related solid to the selected outline.
The first independent source review gave **BLOCKED** for that defect and
missing final proofs.

The repair supplies one more inherited preview
before the final paths become visible. The operation stops if the selected data
still change. The original GUI assertion stays the same and now passes.
The failed test and first review remain in `tmp/selected-export-set/`.

The [chair continuity test](../../tests/freecad_validate_chair_export_continuity.py)
also gives a PASS result on FreeCAD 1.1.4.
It preserves the exact turnout decisions for 168 chairs and the crossover
decisions for 355 chairs. Editable state, save, reopen and repeated export
checks pass. Crossover output hashes still differ after the tests apply the permitted comparison rules.
That existing serialisation limit gives no byte-equality claim.
The result is
`benchmark-output/chair-export-continuity/20261013T115656443006Z/result.json`,
SHA-256 `a5a27e6672e5a2e7b00dd014dbb454e8281f49bf62b83188364cb97a49c61517`.

The [selected-set FreeCAD test](../../tests/freecad_validate_selected_export_set.py)
gives a PASS result for eight conditions on FreeCAD 1.1.4.
It compares DXF, SVG, STL, STEP and CSV with the previous route and a
repeated operation under the same comparison rules.
Previous output, editable-document state and history stay the same.
Save and reopen checks pass. No temporary document remains.

The result preserves completed file counts after an error that occurs
after the final directory becomes available. The fixtures, frozen oracles
and tested source stay the same.
The result is
`tmp/selected-export-set/native-runs/20261013T122514824903Z/result.json`,
SHA-256 `3ef8dd4f18f03c18cdfef52678dd7b633ab50e3d358d01e203addf4c3692feb4`.
The combined evidence receipt is `tmp/selected-export-set/final-validation-receipt.json`,
SHA-256 `7335fe74f43388adddd78bcd7d4c633797a79cc81af411abbbe6badcf5d41743`.
Failed and interrupted tests remain available in that temporary evidence directory.
They give no completed evidence for the host profile.

A PASS result from the second independent source/test review is necessary before publication. Record that verdict in
`tmp/selected-export-set/quality-review-pass2.json`.

Older Phase 8, PR #165 and PR #166 GUI tests keep their recorded policy
and host limits. This cycle did not change them or repeat them as evidence for the new operation.
The Phase 8 FreeCAD 1.1.3 results remain historical.

**Limits and publication:** Phase 9A stays closed at 4/4 for its frozen
reference-only scope. Phase 9B stays Open at 1/6 under D-P9-012.
Only Exit 9B-2 is Evidenced and owner-accepted. The other five exits stay Pending.
The six exact criteria, geometry, package bytes, numerical limits, the
113-entry register and legacy-retirement conditions stay the same.

D-P6-008 stays Deferred — unmet. TERM-R04 stays open.
Output stays private-development. Project status stays `unknown`.
This decision accepts no production output, physical fit, manufacturing
capability, rights, performance or release result.

The operation is limited to the qualified Linux ext4 host and an
operator-controlled output directory. It gives no assurance that files stay
available after a system interruption. It adds no recovery after FreeCAD
stops and starts again. It gives no assurance for every filesystem or for
changes that another process makes to the directory during the operation.

Publish one exact-green draft PR after the necessary checks and independent
review. Do not merge or start another outcome.
The governance budget exception applies because this task changes output
policy authority. This panel supplies no phase-exit acceptance.

<a id="delegated-local-retirement-panel"></a>

## D-GOV-024 local retirement authority panel — 2026-10-13

Richard authorises this bounded Level 3 change.
After protected `main` contains the accepted change, Codex can make Level 2 decisions for permanent local worktree retirement.
Codex can then remove the specified worktree and branch.
The [Recovery owner](../RECOVERY_AND_BACKUP.md#delegated-local-retirement)
defines the applicable conditions. The change accepts no retirement target.

The starting source is protected `main`
`57bbacbcb19b79f3521ecea333e7c8fbe9f2e199` after PR #166 integration.
The exact approved PR head is `9526611884e368c3fe8c3b7299e4d48becea45c5`.
The merge has the same tree as that head. The primary worktree is clean and has the same commit as protected `main`.
All 60 existing worktrees and 67 branches stay.
The 52 known dirty-file identities and six IDE reference identities stay the same.

**Owner instruction:**

> Integrate pr 166, then switch to a small bit of housekeeping.
>
> Chatgpt pro reviewed the git estate and the failing worktree and branch removal see attached md file for reccomendations. Review file then implement. I agree all level 3 changes in advance to improve efficiency of this repair.

**Adopted owner addendum:**

> As project owner, I authorise the bounded Level 3 governance change needed to make eligible post-merge worktree and local branch retirement a Level 2 decision delegated to Codex.
>
> Once accepted and integrated, Codex may decide and perform permanent deletion of eligible completed local worktrees and obsolete local branches, without my approval for each target. Preserve existing identity, containment, inactivity, inventory, preservation, audit and independent-review requirements. Retain active, unique, ambiguous or insufficiently preserved material.
>
> Reconcile the canonical classification and Continue exclusions, connect retirement to the post-merge workflow, and update dependent checks. Remote branch deletion and force removal are excluded.
>
> Publish one independently reviewed draft PR with the required diff and preservation evidence. Do not merge or exercise the new retirement authority during this task.

The supplied handover has SHA-256
`90ec3bf59205e4604633c43e85d79d10bb38760b5461e0f9dac4416efb6a32a3`.
The adopted owner addendum supersedes the previous proposal to change only routing.
The previous external environment failures and GitHub refusal stay historical findings.
The current development, documentation and publication preflights pass.
They give no evidence that a retirement target is ready.

**Panel:** Richard is the decision authority. The implementing agent supplies the change for review.
A separate agent, `retirement_authority_audit`, examines risk and authority without changes to files.
Its panel recommendation is **Proceed with bounded conditions**.
The independent review is within one agent team. It is not a review by a different organisation.
The reviewer reports no disagreement about the decision.

| Risk | Challenge and retained control | Result |
| --- | --- | --- |
| PR-13 — Critical | Permanent deletion can lose local data. Current independent preservation, restore evidence, exact target checks and independent review are mandatory. If necessary evidence is missing or has a FAIL result, keep the worktree and branch. | Critical/Open/Mitigate and all backup duties stay. The decision accepts no target. |
| PR-22 — High | This bounded authority must not become authority for other destructive operations. The accepted merge, an exact Level 2 decision and independent review are mandatory. An increase to authority stays Level 3. | High/Open/Remove and its existing duties stay. |
| PR-12 — Medium | Live rules must agree. Preserve the frozen decisions and their meanings. Reconcile the canonical owners and dependent checks. | Medium/Open/Mitigate and its existing duties stay. |

The panel gives these mandatory conditions: keep primary `main`, active state, unique content and ambiguous or uniquely owned state.
Keep state without sufficient evidence of planned preservation.
If a usual Git removal command gives a Git error, keep the worktree or branch that Git did not remove.
Do not use force removal. Do not delete a branch in another repository.
Do not examine other worktrees or branches for removal.

D-GOV-022 is not available through this authority.
Current evidence does not show that no person or process uses each worktree.
It does not prove the snapshot coverage or planned preservation for each worktree.
These unknown conditions prevent removal of the applicable worktree or branch.
They do not authorise assumptions.

**Decision:** Proceed with these bounded conditions. Record the new authority
once in the [decision register](gate-decisions.json).
The Engineering Policy owns classification. Recovery owns the conditions and procedure.
Continue and Agent Workflows route the previous PR's recorded local worktree and branch
after main synchronisation and repeated IDE workspace alignment.
The safety audit stays read-only and unchanged.

Before draft publication, the change owner must complete the applicable positive and negative checks.
The change owner must also complete independent source/test review and the finite documentation lifecycle.
Necessary CI must pass for the exact draft head.
Preserve the evidence with FAIL results and the existing review limitations.
This task must not merge the new draft or remove a worktree or branch.

The owner requested this work on governance and tools. It supplies no Phase 9B exit evidence.
The governance budget can exceed the implementation budget because the task changes removal authority.
The 113-entry register, product geometry, production boundaries and all risk
duties stay unchanged. Phase 9A stays closed at 4/4 for its frozen reference-only
scope. Phase 9B stays Open at 1/6, with five exits Pending.

## Selected output keeps temporary objects in a different `App.Document` — 2026-10-13

This Level 2 result supplies evidence for phase exit 9B-5. The usual B16
`Export selected production items` route uses `CoreExportDocument` to write
each selected output in a different temporary `App.Document`.
The component does not change.
After two errors in a test of the previous software, a temporary `Part::Feature`
stayed in the `App.Document` that a person can change.
The new route keeps that object in a different `App.Document`.

The [standalone Python test](../../tests/validate_selected_export_rollback.py)
gives a PASS result for 32 conditions.
The [FreeCAD test](../../tests/freecad_validate_selected_export_document.py)
gives a PASS result on the qualified host profile for FreeCAD 1.1.4.
It compares outputs for one `TO-001` bounded scope from B15 and two B16 operations.
The `DXF`, `SVG`, `STL`, `STEP` and `CSV` results agree when the test uses the
comparison rules. Those comparison rules do not change.

Eight more tests examine completed operations, rejected conditions and errors.
They examine `App.Document` identity, object data, `UndoCount`, `RedoCount`,
`UndoNames` and `RedoNames`.
They also examine `App.ActiveDocument` and `App.activeDocument()`.
The object data stay the same after the test writes the `App.Document` to a file
and opens that file again.

If FreeCAD cannot close the temporary `App.Document`, the diagnostic identifies
that `App.Document`. It stays available. No new output becomes available, and
previous files stay the same.
For that condition, `App.listDocuments()` does not give its initial result.

The FreeCAD result is in
`tmp/selected-export-document/native-runs/20261011T173230900002Z/result.json`,
SHA-256 `99b06c54b945d0dde35caa9cea057998ec13949d10e7aa686183cb55094b6b12`.
The previous FreeCAD test for selected output also gives a PASS result.
Its result is in
`tmp/selected-export-rollback/native-runs/20261013T055057267159Z/result.json`,
SHA-256 `d10834e53865745cb1cd9c730fd2832fc0e0c091e81f801faa3c6b41b03e7bd9`.

The [test that uses `FreeCADGui`](../../tools/freecad_bridge/run_selected_export_document_gui.py)
gives a PASS result for a completed selected operation and a controlled output error.
It examines object data, `UndoCount`, `RedoCount`, `UndoNames`, `RedoNames` and
`ViewObject.Visibility`.
Those data stay the same. The test also writes the `App.Document` to a file and
opens that file again. The object data stay the same.

The test reads `App.ActiveDocument`, `App.activeDocument()`,
`Gui.Selection.getSelectionEx()` and `Gui.Selection.getPreselection()`
before and after `CoreExportDocument` operates.
It also reads the `PickedPoints` data. The data agree.
The B15 `refresh_preview()` and `confirm_selected_export_operation()` operations
can change those data before `CoreExportDocument` operates.
The test gives no assurance that the data from before
`confirm_selected_export_operation()` stay the same.

The result and four `.png` files from FreeCAD are in
`benchmark-output/freecad-bridge/selected-export-document-runs/20261013T055940671786Z/`.
The result file is `run.json`,
SHA-256 `b7917e08d9adcea9c6e2116372f085ed2998b925319ff4d8fdab811a7ff0d9cb`.
All three FreeCAD results show that the software files did not change.

The B15 command stays available for tests that compare results.
Filenames, output data, product shapes and dimensions, and the file for the
113 quantities do not change.
The [previous finding about the wording in `confirm_selected_export_operation()`](#previous-files-stay-available-after-an-output-error--2026-10-11)
stays `REQUIRED_BEFORE_EXIT` for 9B-5.

This result does not make all selected files available together.
If FreeCAD stops and starts again, this result adds no procedure for the
operation that stopped.
It gives no assurance that files stay available after a system interruption.
[D-P9-013](#phase-9b-core-export-policy-panel) continues to apply only to `Core Generate`.

Phase 9B stays `Open` at 1/6. Phase exit 9B-5 stays `Pending`.
Phase 9A stays closed at 4/4 for its frozen `reference-only` bounded scope.
All production conditions stay the same.

## Previous files stay available after an output error — 2026-10-11

This Level 2 result supplies evidence for phase exit 9B-5. The usual B16
`Export selected production items` route keeps previous file data after an
output error. This includes an error that stops the software before it can put previous
files back in their initial locations.

If the directory identity is known, the diagnostic gives the directory that
contains those files. If that identity is unknown, it gives the last known path
and reports that the current location is unknown. It does not report that the
output stayed the same when the result is unknown.

The test of the `implementation-defect` gave two `OSError` errors.
One stopped a new file operation. The other stopped the software before it
could put a previous file back. The previous software then removed the
temporary directory and that file. The new `SelectedExportFiles` component
keeps the directory if its checks do not show all previous files in their
initial locations.

A completed operation can remove its temporary files. An operation with an
error can also remove them if it puts all previous files back.

The [test with standalone Python](../../tests/validate_selected_export_rollback.py)
compares results from completed operations and file bytes with B15. It also
examines previous files, CSV on/off, rejected paths and the diagnostic after
errors. The B15 command does not change.

The [FreeCAD test](../../tests/freecad_validate_selected_export_rollback.py)
and [test that uses `FreeCADGui`](../../tools/freecad_bridge/run_selected_export_rollback_gui.py)
give PASS results on the qualified host profile for FreeCAD 1.1.4. The FreeCAD
test compares one `TO-001` bounded scope with `SVG` and `CSV`.
The comparison rules do not change. The checks show completed output,
two conditions with errors and the same data after the test writes the
`App.Document` to a file and opens it again.
The test with standalone Python examines 23 conditions.

The FreeCAD test result is in
`tmp/selected-export-rollback/native-runs/20261011T163500394902Z/result.json`,
SHA-256 `ee7d7bffc2ef2d56987e10df24dfbb29f59b24b78408ea3a73e0aa4ff84389fd`.
The result from `run_selected_export_rollback_gui.py` is in
`benchmark-output/freecad-bridge/selected-export-rollback-runs/20261011T163803576148Z/run.json`,
SHA-256 `e17ed1f98d50ec539d9ec3be5f563d9183c7ea856c63081268e518fd666afca7`.

The two results show that the software files did not change.
Four images from FreeCAD stay with the result from
`run_selected_export_rollback_gui.py`. The image after an error does not show
the full path. The test examines the full diagnostic text in the
`QMessageBox` that FreeCAD shows.

The usual launcher supplies `SelectedExportFiles`. The B15 command stays
available. The tests compare its results with the results from the B16 command.
Migration acceptance stays necessary before removal of the B15 command.

Filenames, CSV data and the data that define product shapes do not change.
The file for the 113 quantities,
[`s1-independent-engineering-evidence-map.json`](../lineage/s1-independent-engineering-evidence-map.json),
does not change. A person can continue to select replacement of previous files.

Before that replacement, the software continues to show this text:
`Destination files change only when the complete export succeeds.`
This claim is incorrect if the software cannot put previous files back.
Independent review records this finding as `REQUIRED_BEFORE_EXIT` for 9B-5.
The owner of the selected route must correct that claim before phase exit 9B-5.

This result does not make all selected files available together.
`dispatch_freecad_export` can continue to put temporary `Part::Feature`
objects in the `App.Document` that a person can change. The duty for this
operation is not complete.
The change supplies no operation to put files back after FreeCAD stops and
starts again. It gives no assurance that files stay available after a system
interruption. [D-P9-013](#phase-9b-core-export-policy-panel)
continues to be applicable only to `Core Generate`.

Phase 9B stays `Open` at 1/6. Phase exit 9B-5 and the other four phase exits
without acceptance stay `Pending`. All production conditions stay the same.

<a id="phase-9b-core-export-policy-panel"></a>

## D-P9-013 Core Generate export policy panel — 2026-10-11

**Decision boundary:** Richard accepts the Core Generate export policy and
one bounded implementation towards Exit 9B-5.
The starting source is protected `main`
`6586eda3addaf955be06b69753c906252b72adbe`.
This Level 3 decision changes output policy. It accepts no phase exit.

Phase 9B stays Open at 1/6 under D-P9-012. Only Exit 9B-2 is Evidenced and
owner-accepted. The other five exits stay Pending.
Phase 9A stays closed at 4/4 for its frozen reference-only scope.

**Exact owner instruction:**

> As project owner, I approve the proposed Phase 9B Core Generate export policy: unique collision-free folders, atomic whole-set publication, optional CSV, revised output paths and preservation of all previously published outputs.
>
> Authorise the necessary Level 3 alignment and bounded implementation.
>
> Qualify atomic publication without claiming durability or restart recovery. Preserve all other export and acceptance boundaries.

**Approved policy:** Each Core Generate export uses a different new
child directory inside the output directory that the operator selects.
All requested files pass their existing checks before one directory operation
makes the full set available at its final path.
The operation must not replace an existing final path.
The operation stops with a diagnostic if the host cannot provide this behaviour.
CSV stays optional. A requested CSV is part of that same output set.

Member filenames and content requirements stay the same, except that output
paths and CSV paths identify the new final directory.
The Core Generate controls must show this changed behaviour.
A control that permits replacement of previous outputs no longer applies to this route.
All previous output files and directories stay unchanged.
The [architecture](../ARCHITECTURE.md#d-p9-013-core-generate-complete-output-set)
and [successor contract](../contracts/core-layout-export-set.md) own the technical conditions.

**Evidence and conditions:** The existing preparation and isolated-FreeCAD
proofs below establish the previous bounded behaviour.
They do not establish that all files become available together.
The new standalone and qualified FreeCAD checks give PASS results for the
approved full-set operation in the bounded operating conditions.
The result must report completed output accurately after an error.
Once the full set is available, cleanup must preserve it.

The policy applies to the output that becomes available during an operation.
It gives no assurance that the files stay available after a system interruption.
It adds no recovery after FreeCAD stops and starts again.
The implementation is limited to the qualified Linux ext4 host and an operator-controlled
output directory. A different process can change that directory during this operation.
These checks do not prevent that change.
The implementation gives no assurance for every filesystem.

**Safety/risk panel:** Richard is the project owner, panel chair and deciding
authority. `/root` presents the policy and bounded implementation.
Fresh read-only reviewer `/root/atomic_export_review` examined all 24 risk
records, the policy and initial source and standalone evidence.
The reviewer authored no product code, tests or governance text.
The agents share one team and workspace. This is not external organisational independence.

The recommendation is **Proceed with bounded conditions**. The receipt records
no authority blocker. The implementation owner must supply qualified FreeCAD
and real-GUI evidence before source review and draft publication.
The independent source reviewer must compare the complete final source and
test diff with those proof identities before the bounded change can complete.
This risk input gives no source or phase-exit acceptance.

The independent receipt is
`tmp/phase9b-core-export-atomic/independent-risk-review.json`, SHA-256
`1ebce694d39d0a7d59120ab1bf96650f88fa366a69a1b95281f71b18f760e933`.
The qualified evidence below supplies the host checks that the risk input
requires. The publication boundary requires independent source review.

All 24 risk states, severities, owners, deadlines, treatments and controls stay
unchanged in the [current register](risks.json). No risk closes.
PR-09 stays Critical/Open/Partial. PR-13 stays Critical/Open/Effective for its
current scope. PR-17 stays Critical/Open/Partial.
The named risk owners keep their existing duties and deadlines.

PR-01 and QA-R03 keep wider workflow coverage duties. PR-16 keeps input and
invalidation duties. PR-17 keeps document preservation and recovery duties.
PR-09 keeps output rights controls. PR-13 keeps backup and restore duties.

PR-15 and QA-R04 keep performance duties. PR-22 keeps independent acceptance
control. PR-10 and PR-18 keep comparison and removal conditions.
The chair evidence and rights risks keep their production duties.

**Implementation evidence:** The [file tests](../../tests/validate_core_export_atomic_files.py)
and [application tests](../../tests/validate_core_export_atomic.py) give PASS results.
They examine complete output, preparation errors, path collisions, unsupported
operations, uncertain results and preservation after output completes.

The [qualified FreeCAD test](../../tests/freecad_validate_core_export_atomic.py)
gives PASS results for six cases.
These are success with CSV, success without CSV, a preparation error, a path
collision, an error before the directory operation and an error after it.
The comparisons preserve DXF, SVG, STL, STEP and CSV content with the existing
normalisations and the declared final-path change.
They preserve previous output and the editable document.
The retained staging and Phase 7 comparison tests also give PASS results.

The actual GUI proof uses Core Generate for those six cases.
The result shows 14 completed files with CSV and 13 without CSV.
The three errors before completed output show zero completed files.
An injected error after the full set becomes available keeps 14 completed
files and reports one additional diagnostic.
CSV and all completed files stay in the new directory.

The summary and the `Open Folder` request identify that directory.
The copied fixture stays unchanged. The editable document keeps nine objects
and gives a PASS result for save/reopen.
The checks preserve the active document, selection and preselection.
Actual summary images stay with the GUI evidence.

The qualified host profile is
`linux-x86_64-flatpak-freecad-1.1.4-py3.13.15-qt6.11.2-coin4.0.10`.
The native record is
`tmp/core-export-atomic/native-runs/20261011T152204349723Z/result.json`,
SHA-256 `413d05c49fb70eca7e0aa19a0276c09bffcffe6d8de48f142e7aea0f187e71a5`.
The GUI record is
`benchmark-output/freecad-bridge/phase7-core-layout-export-workflow-runs/20261011T152213135415Z-modular/run.json`,
SHA-256 `7f9c8d301a8b1ab0d3694e415b74fc0384b93b54d6aa8c9044f783da9e428f46`.
The retained staging record is
`tmp/core-export-staging/native-runs/20261011T152330301258Z/result.json`,
SHA-256 `af93c3baaa60fdae7febbeef79d6aeb91580cdd46574b7cf73df7ddebdbf9d87`.
The source hashes in these records match the tested candidate.

They identify the exact tested source independently of later documentation changes.
These proofs give no crash, arbitrary-interruption or performance assurance.

**Exclusions and resulting authority:** This decision authorises the necessary
Level 3 alignment and one bounded implementation.
The governance-budget exception applies because the owner changes output policy.
D-P6-003 and D-P6-004 keep their Entry/Exit conditions.
The Phase 7 comparison API, previous staging API and selected-export route keep their limits.
The six Phase 9B criteria, geometry, package bytes, the 113-entry register and
numerical limits stay unchanged.
All earlier acceptance and legacy-retirement conditions stay.

D-P6-008 stays Deferred — unmet. TERM-R04 stays open.
Output stays private-development and project status stays `unknown`.
This decision accepts no physical fit, preload, retention, manufacturing
capability, production package, output clearance, rights, performance result or release.

**Publication boundary:** Complete the bounded implementation, usual validation,
independent source review and the finite Documentation Review lifecycle.
After CI gives a PASS result for the exact PR head, publish the draft PR.
Do not merge or start another outcome. This decision closes no phase and
accepts no other exit.

<a id="phase-9b-exit-2-acceptance-panel"></a>

## D-P9-012 Phase 9B Exit 2 acceptance panel — 2026-10-11

**Decision boundary:** Richard accepts only Exit 9B-2 on the reviewed evidence
and bounded conditions. The accepted source is protected `main`
`ee63f47c64b15d159bfd3f8c9a6ea13ddd62b510` after PR #160.
CI run `38133332735` passed for that exact source.

Phase 9B is Open at 1/6. Exit 9B-2 is Evidenced and owner-accepted on
2026-10-11. Exits 9B-1 and 9B-3 through 9B-6 stay Pending.
All six exact criteria stay unchanged. Phase 9A stays closed at 4/4 for its
frozen reference-only scope.

**Exact owner instruction:**

> As project owner, I accept Phase 9B Exit 2 on the reviewed evidence and bounded conditions. Authorise the necessary Level 3 decision and repository alignment to an exact-green draft PR. Preserve all exclusions and remaining exit criteria. Do not merge or begin further development.

**Accepted evidence:** The decision uses the accepted
[Phase 7](../history/phase-closeouts/PHASE7_CLOSEOUT.md) and
[Phase 8](../history/phase-closeouts/PHASE8_CLOSEOUT.md) evidence with
[PR #154](https://github.com/Richard-Gnitnub/tracktemplate/pull/154),
[PR #155](https://github.com/Richard-Gnitnub/tracktemplate/pull/155) and
[PR #160](https://github.com/Richard-Gnitnub/tracktemplate/pull/160).
These results show that logical timber and chair decisions and
record identities stay stable in the reviewed representative migrated Core workflows.
They do not supply evidence for all configurations or one continuous GUI workflow.

| Exit 9B-2 duty | Accepted evidence and limit |
| --- | --- |
| Edit | D-P7-003, D-P7-005, D-P8-004 and D-P8-005 accept the applicable parameter, identity, timber and record evidence. PR #154 and PR #155 add chair input change, change-back, stale rejection and reversible analysis. The chair tests inject values at existing extractor boundaries. They add no editing command. |
| Save/reopen | The accepted Core lifecycle and PR #155 preserve payload, display and reuse after save/reopen. PR #160 preserves the exact current chair, timber, configuration and production-record state. |
| Validation | Accepted Core range, topology, timber and pre-production checks stay applicable. PR #160 preserves nonempty current chair state through selected production preflight and export-bound checks. This preflight does not validate final chair solids or physical fit. |
| Export | Accepted Phase 7 plain-line and Phase 8 turnout/crossover evidence stays applicable. PR #160 adds native and actual GUI selected SVG and CSV export with persistence. These outputs contain cutting outlines and records, not chair solids or every production format. |

The chair-specific proof covers the supported turnout and crossover entity
kinds. `TO-001` contains 168 chair positions, 40 timbers and eight production records.
`XO-001` contains 355 chair positions, 86 timbers and seven production records.
The qualified host profile is
`linux-x86_64-flatpak-freecad-1.1.4-py3.13.15-qt6.11.2-coin4.0.10`.
No new functional check or visual capture is necessary for this alignment.

The readiness record is `tmp/phase9b-after-160/exit9b2-readiness.json` in the
primary repository, SHA-256
`64eddabc098f55ceca5d7a00b45ba207a2f9bb2bf1a95719abcbc35bcc9a3380`.
It records the accepted source comparison, proof identities and exclusions.
The PR #160 validation receipt has SHA-256
`d8a56d8b3da3d199e8e46a8321eeb674518b5c7c0b03c10daf6bef1085d0ce52`.
Its independent quality-review receipt has SHA-256
`74b721c71903f8f488eb5351725e6d31e9705ec24a61581a8cebc21a5c29be4f`.
The GUI result has SHA-256
`7e3ef08b4b3827a4c63583b6e3b4a50ea14c1dbb3190052527791ddc69f11bd6`.
The final GUI candidate binding has SHA-256
`c1732456cb9e0a1d4614112c6c2a88db3d55b87351f18ed39685ea04f1268455`.

**Safety/risk panel:** Richard is the project owner, panel chair and accepting
authority. `/root` presents the alignment. Read-only reviewer
`/root/after158_next_outcome` examined the evidence and bounded admission.
This reviewer did not author the implementation. The reviewer previously
selected the bounded outcome and reviewed PR #160. The reviewer also examined
admission and reviewed backup evidence.

`/root/aperture_native_tests` supplied a risk assessment but authored the
PR #160 tests. That assessment supplies no independent implementation acceptance.
The agents share one team and workspace. This is not external organisational
independence.

The recommendation is **Proceed with bounded conditions**. The panel receipt records
`"unresolved_dissent": []`. All 24 risk states, severities, owners, deadlines,
treatments and controls stay unchanged. No risk closes. Each risk owner keeps
the obligations and deadline in the [current register](risks.json).

PR-01 and QA-R03 keep representative-workflow and wider coverage duties.
PR-16 keeps input-change and invalidation duties. PR-17 keeps persistence and
recovery duties. PR-09 keeps output controls. PR-13 keeps the backup and restore
interval.

PR-15 and QA-R04 keep performance duties. PR-22 keeps independent
acceptance control. PR-10 and PR-18 keep comparison and removal conditions.
The applicable chair evidence and rights risks keep their production duties.

PR-09 stays Critical/Open/Partial. PR-13 stays Critical/Open/Effective for its
current scope. PR-17 stays Critical/Open/Partial.

The independent risk receipt is
`tmp/phase9b-exit2-admission/risk-panel-input.json`, SHA-256
`3cb60bf2871d1296b6ed782a2d80ee01bbf2f0de3f3781118dce8cb0e9648e51`.
It shows all 24 duties and the bounded recommendation. The earlier
53-root snapshot, core packet and safe unmount passed their checks.
Physical separate storage stays unverified. The new alignment worktree and
later receipts are outside that earlier snapshot.

**Preserved findings and exclusions:** Keep the permitted normalisations and
observed SVG serialisation difference. This decision accepts no new numerical
tolerance or byte-equivalence claim. Warnings, `production_ready=False`, failed
evidence, support windows and legacy-removal conditions keep their meanings.
Normal per-change validation stays mandatory.

Exit 9B-5 stays Pending. The source finding that a later Core export task
failure can leave partial successful output stays unresolved.
The Phase 9B export/output owners keep that duty. This decision adds no
fault proof or implementation and gives no wider rollback acceptance.

Product geometry, package bytes, the 113-entry register and numerical limits
stay unchanged. This decision accepts no physical fit, preload, retention,
manufacturing capability, production package, output, rights, performance
result or release. D-P6-008 stays Deferred — unmet. TERM-R04 stays open.
Output stays private-development and project status stays `unknown`.
All earlier acceptance and legacy-retirement conditions stay.

**Publication boundary:** Complete only the necessary Level 3 alignment,
Documentation Review lifecycle and validation. After CI gives a PASS result for the exact PR head,
publish the draft PR. Do not merge or start further
development. This decision closes no phase and accepts no other exit.

<a id="phase-9b-opening-panel"></a>

## D-P9-011 Phase 9B opening panel — 2026-10-09

**Decision boundary:** After his acceptance of Phase 9A closeout, Richard authorises
Phase 9B opening at 0/6. All six exits stay Pending. This decision changes
only phase status. The existing six criteria and production conditions stay.

**Exact owner instruction:**

> Im happy to roll into 9b iot maintain flow.

The source stays protected `main` `69ef5be79922f694c9019bbd3e33b919c882235e`
with the accepted D-P9-010 closeout conditions. The owner instruction above
supplies separate opening authority. It does not change the frozen Phase 9A
acceptance or accept any Phase 9B result.

**Safety/risk panel:** Richard is the panel chair and decision authority. `/root` supplies this
alignment. Read-only reviewer `/root/phase9a_closeout_review` examines the
opening against the accepted closeout, six unchanged criteria and all 24 risks.
The reviewer is separate from the alignment author. The agents work in one team
and workspace. This is not external organisational independence.

The recommendation is **Proceed with bounded conditions**. No risk closes or
changes owner, deadline, treatment or control. The panel records no unresolved
dissent. The [Phase 9A closeout](../history/phase-closeouts/PHASE9A_CLOSEOUT.md#phase-9a-closeout-panel)
keeps the reviewed recovery limits and conditions. Each risk owner keeps the
deadline in the [current risk register](risks.json).

**Resulting authority:** Phase 9B is Open at 0/6. All six exits stay Pending.
The owner authorises the necessary Level 3 alignment and a draft PR.
CI must give a PASS result for its exact head.
Do not merge. This cycle selects no product implementation.

Opening accepts no physical fit, preload, retention, manufacturing capability,
production package, output, rights, numerical tolerance, performance result or release.
D-P6-008 stays Deferred — unmet. TERM-R04 stays open. All accepted limits,
the 113-entry register and legacy-retirement conditions stay. Output stays
private-development and project status stays `unknown`.

## Phase 9B exit conditions

All six criteria stay unchanged. D-P9-041 completes Phase 9B at 6/6. All six exits are Evidenced and owner-accepted within their recorded limits.
[D-P9-012](#phase-9b-exit-2-acceptance-panel) accepts Exit 9B-2 on 2026-10-11.
[D-P9-015](#phase-9b-exit-5-acceptance-panel) accepts Exit 9B-5 on 2026-10-13.
[D-P9-017](#phase-9b-exit-4-acceptance-panel) accepts Exit 9B-4 on 2026-10-13.
[D-P9-037](#phase-9b-exit-6-acceptance-panel) accepts Exit 9B-6 on 2026-12-04.
[D-P9-039](#phase-9b-exit-1-acceptance-panel) accepts Exit 9B-1 on the reviewed export routes.
[D-P9-040](#phase-9b-exit-3-acceptance-panel) accepts Exit 9B-3 for the turnout software in the test conditions.
[D-P9-041](../history/phase-closeouts/PHASE9B_CLOSEOUT.md#phase-9b-closeout-panel) completes Phase 9B.

| Phase 9B exit | Original exit | Exact criterion |
| --- | ---: | --- |
| 9B-1 | 1 | Each release-candidate production format has deterministic repeat evidence for representative inputs. Preserved B14/B15 behaviour has legacy/new equivalence evidence. New procedural chair geometry uses accepted 9A definition and independent engineering evidence under D-P9-005. It does not use five-box equality. |
| 9B-2 | 2 | Timber and chair decisions and record identities stay stable across edit, save/reopen, validation and export across migrated Core trackwork. |
| 9B-3 | 6, package clearance | Each chair and support family necessary for the agreed TrackTemplate Core release candidate is complete across migrated trackwork. The accepted S1 package has an explicit licence. It has no dependency with `NC`, `NOASSERTION`, reference-only or unknown status. It has no dependency that is incompatible with the `project-cleared` commercial/publication path. The same applicable rights gate controls each other package. Before production, publication, redistribution or commercial clearance, each output-affecting Templot-derived input needs one of three dispositions. These are independent confirmation, replacement by project-cleared evidence, or an explicit compatible rights and provenance disposition. After an input change, each affected definition, geometry, pilot and output check of the final production package must give a PASS result. |
| 9B-4 | 7 | Representative output manifests reproduce the complete package/dependency classification. They cannot claim `project-cleared` if an applicable input is replaced by a restricted or unresolved source. |
| 9B-5 | 8 | Export failure cannot replace only part of an accepted output set or corrupt the editable model. |
| 9B-6 | 9 | Editing and end-to-end performance meet the provisional budgets derived from measured baselines. |

## Continuing duties and risks

[D-P10-009](#phase-10-entry-exit-response-acceptance-panel) records Richard’s acceptance of the measured time for the
Entry/Exit edit in this test. The D-P6-008 improvement condition for this edit is no longer necessary before beta acceptance.
Keep [D-P6-008](../history/phase-closeouts/PHASE6_CLOSEOUT.md#phase-6-exit-4-deferral-panel)
and the earlier results as historical evidence.

The 24 [live risks](risks.json) stay open. PR-13 keeps the backup and restore
schedule. PR-09 keeps output private-development. PR-10 and PR-18 keep the
duplication and removal gates. PR-15 and QA-R04 keep the general performance checks.

PR-17, PR-01,
QA-R03 and PR-22 retain their recorded duties. No risk disposition changes.

TERM-R04 remains open. The Phase 8 product evidence remains bounded by its
accepted conditions. Normal per-slice comparison, dependency and recovery
checks remain mandatory for later changes. No wider migration-family
completion, performance result, production output, release or legacy-path
removal is accepted. Project status remains `unknown`.

## Chair results after input changes — 2026-10-09

This Level 2 correction supplies evidence for Exit 9B-2 and PR-16.
The [B16 function](../../tracktemplate/application/chair_analysis_signature.py)
uses input values and identities without a change to calculate `_chair_geometry_signature`.
B16 calculates chair results with the same method as B15. Previous B15 results become `Stale`.
A person must select `Analyse` before B16 can make chairs.

The [regression test outside FreeCAD](../../tests/validate_chair_analysis_signature.py)
and [FreeCAD regression test](../../tests/freecad_validate_chair_analysis_signature.py)
give PASS results. The qualified host profile is
`linux-x86_64-flatpak-freecad-1.1.4-py3.13.15-qt6.11.2-coin4.0.10`.
The copies for `XO-001` and `TO-001` contain 355 and 168 chair positions.

The tests examine inputs that stay the same, inputs that change and inputs that change back.
They also examine save/reopen and Undo/Redo. The software stops before it makes chairs
if the results in the file do not agree with the inputs.
After an incorrect input, the results in the file and Undo/Redo stay the same.
The results agree in all details with those that the frozen B15 functions calculate.

The tests supply changed records to the functions. They add no command to change records.

Phase 9B stays Open at 0/6. All six exits stay Pending.
This evidence gives no acceptance for other migration, product performance, physical fit or production output.
The accepted geometry, 113-entry register and all production conditions stay the same.

## `Analyse` preserves document state — 2026-10-09

This Level 2 change supplies evidence for Exit 9B-2 and the
[document/history requirement](../VALIDATION.md#observed-regression-obligations).
In B16, `Analyse` preserves the document when inputs, settings, recorded results
and diagnostic display are current.
The [adapter](../../tracktemplate/compatibility/transition_workflow.py) reads
rail and timber records again before it returns a copy of the recorded result.
B16 uses the B15 operation for changed settings, data that are not complete and diagnostic display repairs.
The frozen Phase 1 tests keep the earlier defect evidence.

The [test for standalone Python](../../tests/validate_chair_analysis_reuse.py) and
[FreeCAD test](../../tests/freecad_validate_chair_analysis_signature.py) give PASS results
without FreeCAD and in the qualified host profile without a visible FreeCAD window.
The copies for `XO-001` and `TO-001` contain 355 and 168 chair positions.
When `Analyse` operates again, it keeps recorded bytes, object identities, shapes and document history without changes.
This operation does not write metadata, make a display, call `recompute` or start a transaction.

Persistence preserves this result. Changed inputs keep one command with `Undo` and `Redo`.
Missing diagnostic layers cause repair through the B15 operation.

This change does not complete chair migration or correct recorded timing measurements.
For an unchanged result, the software reads rail and timber records one time.
For changed inputs, the software can read those records two times.
The recorded result gives data from the previous calculation.
When B16 uses a result again, it returns no timing measurements.

Phase 9B stays Open at 0/6, with all six exits Pending.
This evidence gives no acceptance for performance, physical fit or production output.
Geometry, the 113-entry register and all accepted boundaries stay the same.

## S1 base shape from drawing No. 4 — 2026-10-11

The project owner selected LMS drawing No. 4, `S.I./95R`, as the “provisional prototype target” for this work.
The project owner also authorised “separate nominal-base development”.
The production conditions in [S1-07 and S1-08](../phase-evidence/S1_PILOT_PLAN.md#decision-register) stay Pending.
This Level 2 change supplies evidence for Exit 9B-1 and for a subsequent assessment of inputs for Exit 9B-3.

The [software](../../tracktemplate/domain/chair_base_nominal.py) and
[FreeCAD adapter](../../tracktemplate/adapters/freecad/chair_base_nominal_exact.py)
make one `Part.Face` from specified length inputs.
Its outer shape has four straight parts and four circular corners.
For No. 4, the dimensions are `14.5 in × 8 in`, with `R1 in` through `90°` at each corner.
The drawing shows `1″R` at two top corners.

With the same value for all four corners, the calculated area agrees with `115.14 SQ INS` at the precision that No. 4 shows.
This result gives evidence for the four equal corner values. It does not supply a dimension for each corner.
The software puts the middle of the shape at `(0, 0, 0)`, with `Z=0` at all points.
This local position does not give the position of the chair in relation to a rail.

The [standalone Python test](../../tests/validate_phase9b_chair_base_nominal.py) and
[FreeCAD test](../../tests/freecad_validate_phase9b_chair_base_nominal.py) give PASS results.
Tests with the qualified host profile also give PASS results for the local No. 4 display and persistence.
The file `tmp/nominal-base/final/No4-native-visual-proof.json` contains the detailed evidence.
The base tests give PASS results without changes to their frozen reference path.

This result contains no holes or thickness.
It supplies no `ChairDefinition`, rail position, physical fit, production dimensions or changes to dimensions for production.
It gives no acceptance for a positive rights claim.
The 113-entry register and frozen Phase 9A paths stay the same.
The output stays in private-development status. Phase 9B stays Open at 0/6, with all six exits Pending.

## S1 base holes from drawing No. 4 — 2026-10-11

This Level 2 change adds three holes to the bottom of the [No. 4 base](#s1-base-shape-from-drawing-no-4--2026-10-11).
It supplies evidence for Exit 9B-1 and for a subsequent assessment of inputs for Exit 9B-3.
The [software](../../tracktemplate/domain/chair_base_nominal.py) and
[FreeCAD software](../../tracktemplate/adapters/freecad/chair_base_nominal_exact.py) make one `Part.Face` with circular holes.
The software rejects holes that touch the outer edge or a different hole.

The [standalone Python test](../../tests/validate_phase9b_chair_base_nominal.py) and
[FreeCAD test](../../tests/freecad_validate_phase9b_chair_base_nominal.py) give PASS results.
Their dimensions do not come from drawing No. 4.
The tests of the base without holes and of the frozen Phase 9A base also give PASS results.
Tests with the qualified host profile give PASS results for the local No. 4 display and persistence.
The file `tmp/nominal-apertures/final/No4-underside-native-visual-proof.json` contains the detailed evidence, source identity and input limitations.

For the two holes on one side, the local evidence uses equal distances from the middle of that side.
Drawing No. 4 gives no dimension for each distance.
The source inputs and output files stay local. Their rights state stays unknown.

The shape has no thickness or vertical surfaces at the holes. It is not a complete chair.
It gives no acceptance for physical fit or production output.
The “113-entry register”, frozen Phase 9A paths and accepted conditions stay the same.
Output stays in private-development status. Phase 9B stays Open at 0/6, with all six exits Pending.

## Core export checks before final files — 2026-10-11

This Level 2 change supplies part of the work for Exit 9B-5 after integration of PR #161.
The [new operation](../contracts/core-layout-export-staging.md) prepares all
format files in the plan and CSV before it writes a final file.
An error during this preparation changes no output from a previous operation.
The result counts only files written to their final paths.
If a later final-file write gives an error, the operation does not write the
prepared CSV to the output directory. A CSV from a previous operation stays
without a change.

The [standalone test](../../tests/validate_core_export_staging.py) and
[FreeCAD test](../../tests/freecad_validate_core_export_staging.py) examine
the changed error conditions, completed output and document preservation.
The qualified FreeCAD test gives a PASS result for DXF, SVG, STL, STEP and CSV
comparisons.

The GUI proof uses Core Generate with the accepted copied fixture.
It writes 14 files when all output operations are complete.
An injected final STEP error writes no new final files and preserves three
previous targets and an unrelated file.
The GUI shows zero completed files and 13 outputs that did not complete.
The document keeps nine objects and gives PASS results for save/reopen checks.
The Phase 7 API and its diagnostic for incomplete output stay available.

The host profile is
`linux-x86_64-flatpak-freecad-1.1.4-py3.13.15-qt6.11.2-coin4.0.10`.
The GUI record is
`benchmark-output/freecad-bridge/phase7-core-layout-export-workflow-runs/20261011T124624882644Z-modular/run.json`,
SHA-256 `b0345b70700bf52a80d1899837ced64c8d311246a29c45f9e5a5db2f6b6bbc5c`.
The native record is `tmp/core-export-staging/native-runs/20261011T124347568840Z/result.json`,
SHA-256 `cef975bab1286d434fdd7fd0967b35fa91e6edafd6d7e28cde0c9752ce2755c6`.
The two records keep their proof limits. Local source and copied-fixture checks
give PASS results. No operator document changes.

This result does not meet the complete output requirement in the
[architecture](../ARCHITECTURE.md#6-export-adapter).
An error during a later file write can keep previous final files in the
output directory. The conditions for an incomplete output set and its recovery
stay unresolved for Exit 9B-5. D-P6-003 and D-P6-004 do not change.

`dispatch_freecad_export` does not report some temporary-object cleanup errors.
Those errors stay outside the demonstrated document-preservation conditions
and stay unresolved for Exit 9B-5.
The selected-export route, geometry, numerical limits and 113-entry register
do not change. There is no new production, rights or performance acceptance.

D-P9-012 continues to apply. Phase 9B stays Open at 1/6, with five exits Pending.
Phase 9A stays closed for its frozen reference-only scope. Output stays
private-development and project status stays `unknown`.

## Core Generate uses an isolated FreeCAD object — 2026-10-11

This Level 2 result supplies part of the work for Exit 9B-5 to preserve the previous `App.Document`.
The usual Core Generate route uses an isolated temporary `App.Document` for
each task with a `format` value. It closes only the object with the identity that it owns.
An error during this work prevents file writes to output paths in `plan`.
The [contract](../contracts/core-layout-export-staging.md#isolated-objects-for-output)
owns the operation and its limits.

The test for standalone Python gives PASS results for 21 `App.Document` tests and 34 file tests.
The test with the qualified host profile for FreeCAD compares DXF, SVG, STL, STEP and CSV output with the
previous route. The previous checks that compare output and `Shape` values give PASS results.
Eight more tests examine the active condition, `App.newDocument`, `recompute`, object
removal, `App.closeDocument` and interruption. The previous `App.Document` condition, `Shape` values, object identities, `UndoCount`, `RedoCount`, `UndoNames` and `RedoNames` stay the same in these tests.
The test with `save` and `openDocument` gives a PASS result.

The test in the GUI uses Core Generate for success, an error in the last STEP task and
an error from `App.closeDocument`. It puts the previous selection in two
`App.Document` objects, `PickedPoints` and the condition from `Gui.Selection.getPreselection()` back.
It also puts a different `App.Document` back in its previous active condition.
It checks the logical selection, not the previous sequence of changes to the selection.

The error from `App.closeDocument` gives zero completed files and 13 outputs that did not
complete. There are no output files. The diagnostic identifies the temporary `App.Document`
that stays open. The test records that open object before test cleanup.
It does not claim that `App.listDocuments()` returns its previous result after this error.

The host profile is
`linux-x86_64-flatpak-freecad-1.1.4-py3.13.15-qt6.11.2-coin4.0.10`.
The FreeCAD result is
`tmp/core-export-staging/native-runs/20261011T141112296335Z/result.json`,
SHA-256 `ecadcfd70a1a952d990d8618e4565c95526d9ae832aebb0f2ba7d6e773a0d1cc`.
The GUI result is
`benchmark-output/freecad-bridge/phase7-core-layout-export-workflow-runs/20261011T141115247985Z-modular/run.json`,
SHA-256 `fb727153740caec92b77fbd08932657f8e08c799eea3f0a752b35c0d8e8fdb92`.
That GUI directory contains actual images of the result for all three tests.
The two results identify the tested source and copied fixture. No operator `App.Document` changes.

When `App.closeDocument` completes, it removes objects that a previous removal operation did not remove in this route.
The Phase 7 route used to compare output and `SelectedProductionExportDialog` keep their previous limits.
The complete output requirement and its recovery stay unresolved for Exit 9B-5.
The [accepted interruption conditions](../ARCHITECTURE.md#supported-exporter-failure-model) stay the same.

D-P9-012 continues to apply. Phase 9B stays Open at 1/6, with five exits Pending.
Phase 9A stays closed for its frozen `reference-only` scope.
Data that define product shapes, the 113-entry register and accepted numerical limits do not change.
Output stays in `private-development` status and project status stays `unknown`.
This result gives no acceptance for physical fit, rights, performance, production or the ability to make parts.

## Phase 9A historical links

These links keep earlier references available at the frozen evidence owner.

<a id="phase-9a-exit-3-acceptance-panel"></a>
[Phase 9A evidence](../history/phase-closeouts/PHASE9A_CLOSEOUT.md#phase-9a-exit-3-acceptance-panel).

<a id="phase-9a-exit-2-acceptance-panel"></a>
[Phase 9A evidence](../history/phase-closeouts/PHASE9A_CLOSEOUT.md#phase-9a-exit-2-acceptance-panel).

<a id="phase-9a-reference-comparison-criteria-panel"></a>
[Phase 9A evidence](../history/phase-closeouts/PHASE9A_CLOSEOUT.md#phase-9a-reference-comparison-criteria-panel).

<a id="phase-9a-exit-1-acceptance-panel"></a>
[Phase 9A evidence](../history/phase-closeouts/PHASE9A_CLOSEOUT.md#phase-9a-exit-1-acceptance-panel).

<a id="phase-9-chair-evidence-model-panel"></a>
[Phase 9A evidence](../history/phase-closeouts/PHASE9A_CLOSEOUT.md#phase-9-chair-evidence-model-panel).

<a id="phase-9-programme-alignment-panel"></a>
[Phase 9A evidence](../history/phase-closeouts/PHASE9A_CLOSEOUT.md#phase-9-programme-alignment-panel).

<a id="phase-9a-opening-panel"></a>
[Phase 9A evidence](../history/phase-closeouts/PHASE9A_CLOSEOUT.md#phase-9a-opening-panel).

<a id="phase-9a-research-sequencing-panel"></a>
[Phase 9A evidence](../history/phase-closeouts/PHASE9A_CLOSEOUT.md#phase-9a-research-sequencing-panel).

<a id="phase-9a-exit-4-admission-panel"></a>
[Phase 9A evidence](../history/phase-closeouts/PHASE9A_CLOSEOUT.md#phase-9a-exit-4-admission-panel).

<a id="phase-9a-2-quantity-check-repair--2026-10-03"></a>
[Phase 9A evidence](../history/phase-closeouts/PHASE9A_CLOSEOUT.md#phase-9a-2-quantity-check-repair--2026-10-03).

<a id="phase-9a-s1seat-research-proof--2026-10-03"></a>
[Phase 9A evidence](../history/phase-closeouts/PHASE9A_CLOSEOUT.md#phase-9a-s1seat-research-proof--2026-10-03).

<a id="phase-9a-key-research-proof--2026-10-03"></a>
[Phase 9A evidence](../history/phase-closeouts/PHASE9A_CLOSEOUT.md#phase-9a-key-research-proof--2026-10-03).

<a id="phase-9a-s1-baseplinth-research-proof--2026-10-04"></a>
[Phase 9A evidence](../history/phase-closeouts/PHASE9A_CLOSEOUT.md#phase-9a-s1-baseplinth-research-proof--2026-10-04).

<a id="phase-9a-s1-outer-jaw-research-proof--2026-10-04"></a>
[Phase 9A evidence](../history/phase-closeouts/PHASE9A_CLOSEOUT.md#phase-9a-s1-outer-jaw-research-proof--2026-10-04).

<a id="phase-9a-s1injaw-research-proof--2026-10-04"></a>
[Phase 9A evidence](../history/phase-closeouts/PHASE9A_CLOSEOUT.md#phase-9a-s1injaw-research-proof--2026-10-04).

<a id="reference-only-s1-assembly-proof--2026-10-07"></a>
[Phase 9A evidence](../history/phase-closeouts/PHASE9A_CLOSEOUT.md#reference-only-s1-assembly-proof--2026-10-07).

<a id="reference-only-s1-model-comparison-proof--2026-10-07"></a>
[Phase 9A evidence](../history/phase-closeouts/PHASE9A_CLOSEOUT.md#reference-only-s1-model-comparison-proof--2026-10-07).

<a id="s1-checks-with-reference-only-inputs--2026-10-07"></a>
[Phase 9A evidence](../history/phase-closeouts/PHASE9A_CLOSEOUT.md#s1-checks-with-reference-only-inputs--2026-10-07).

<a id="l1-checks-with-reference-only-inputs--2026-10-07"></a>
[Phase 9A evidence](../history/phase-closeouts/PHASE9A_CLOSEOUT.md#l1-checks-with-reference-only-inputs--2026-10-07).

<a id="freecad-1-1-4-coin4-0-10-qualification-panel"></a>
[Phase 9A evidence](../history/phase-closeouts/PHASE9A_CLOSEOUT.md#freecad-1-1-4-coin4-0-10-qualification-panel).

## Phase 8 historical links

The following anchors keep existing links navigable. Each link identifies
the frozen record that owns the evidence.

<a id="phase-8-opening-panel"></a>
[Phase 8 opening](../history/phase-closeouts/PHASE8_CLOSEOUT.md#phase-8-opening-panel).

<a id="phase-8-exit-1-acceptance-panel"></a>
[Phase 8 Exit 1](../history/phase-closeouts/PHASE8_CLOSEOUT.md#phase-8-exit-1-acceptance-panel).

<a id="phase-8-exit-2-acceptance-panel"></a>
[Phase 8 Exit 2](../history/phase-closeouts/PHASE8_CLOSEOUT.md#phase-8-exit-2-acceptance-panel).

<a id="phase-8-exit-3-admission-panel"></a>
[Phase 8 Exit 3](../history/phase-closeouts/PHASE8_CLOSEOUT.md#phase-8-exit-3-admission-panel).

<a id="phase-8-exit-4-admission-panel"></a>
[Phase 8 Exit 4](../history/phase-closeouts/PHASE8_CLOSEOUT.md#phase-8-exit-4-admission-panel).

<a id="phase-8-worktree-retirement-october-1"></a>
[October 1 preservation](../history/phase-closeouts/PHASE8_CLOSEOUT.md#phase-8-worktree-retirement-october-1).

<a id="phase-8-worktree-retirement-result"></a>
[Earlier retirement result](../history/phase-closeouts/PHASE8_CLOSEOUT.md#phase-8-worktree-retirement-result).

<a id="worktree-retirement-control-panel"></a>
[D-GOV-020 control](../history/phase-closeouts/PHASE8_CLOSEOUT.md#worktree-retirement-control-panel).

<a id="nested-freecad-retirement-control-panel"></a>
[D-GOV-021 control](../history/phase-closeouts/PHASE8_CLOSEOUT.md#nested-freecad-retirement-control-panel).

<a id="nested-freecad-mechanical-exception-panel"></a>
[D-GOV-022 exception](../history/phase-closeouts/PHASE8_CLOSEOUT.md#nested-freecad-mechanical-exception-panel).

## Preserved historical links

The following anchors keep frozen links navigable. Each link identifies the
historical record that now owns the evidence.

<a id="phase-7-opening-panel"></a>
[Phase 7 opening](../history/phase-closeouts/PHASE7_CLOSEOUT.md#phase-7-opening-panel).

<a id="phase-7-exit-1-admission-panel"></a>
[Phase 7 Exit 1](../history/phase-closeouts/PHASE7_CLOSEOUT.md#phase-7-exit-1-admission-panel).

<a id="phase-7-exit-2-admission-panel"></a>
[Phase 7 Exit 2](../history/phase-closeouts/PHASE7_CLOSEOUT.md#phase-7-exit-2-admission-panel).

<a id="phase-7-exit-3-admission-panel"></a>
[Phase 7 Exit 3](../history/phase-closeouts/PHASE7_CLOSEOUT.md#phase-7-exit-3-admission-panel).

<a id="phase-7-exit-4-admission-panel"></a>
[Phase 7 Exit 4](../history/phase-closeouts/PHASE7_CLOSEOUT.md#phase-7-exit-4-admission-panel).

<a id="freecad-1-1-3-py31315-qt6112-qualification-panel"></a>
[D-GOV-019 host qualification](../history/phase-closeouts/PHASE7_CLOSEOUT.md#freecad-1-1-3-py31315-qt6112-qualification-panel).

<a id="visible-recovery-state-workflow-migration"></a>
[Historical recovery workflow](../history/phase-closeouts/PHASE6_CLOSEOUT.md#visible-recovery-state-workflow-migration).

<a id="worktree-retirement-workflow-migration"></a>
[Historical worktree retirement workflow](../history/phase-closeouts/PHASE6_CLOSEOUT.md#worktree-retirement-workflow-migration).

<a id="phase-6-exporter-fault-model-clarification-panel"></a>
[Historical D-P6-004 decision](../history/phase-closeouts/PHASE6_CLOSEOUT.md#phase-6-exporter-fault-model-clarification-panel).

<a id="tt-doc-001-documentation-architecture-panel"></a>
[Historical TT-DOC-001 decision](../history/phase-closeouts/PHASE6_CLOSEOUT.md#tt-doc-001-documentation-architecture-panel).

## S1 hole surfaces from drawing No. 4 — 2026-10-15

This Level 2 change adds two connected surfaces in one hole.
It supplies evidence for part of Exit 9B-1.

The project owner selected alternative A: the printed `1 7/16 in` dimension gives an opening of `36.5125 mm` across its rounded top edge.
This selection applies only to the Level 2 change. The drawing does not show whether alternative A or B applies.

Alternative B extends the straight wall to the top level and applies the dimension there.
For alternative B, the calculated diameter of the opening is about `39.4952576 mm`.

The [Python software](../../tracktemplate/domain/chair_base_nominal.py) uses specified `Fraction` inputs and gives `Decimal` results.
The [FreeCAD software](../../tracktemplate/adapters/freecad/chair_base_nominal_exact.py) makes one open `Part.Shell` with two connected surfaces.
These surfaces do not make a closed volume.
The software adds no outer base surface and does not set the position of a chair.
The outline and lower openings do not change.

The [standalone Python checks](../../tests/validate_phase9b_chair_base_nominal.py) and [FreeCAD checks](../../tests/freecad_validate_phase9b_chair_base_nominal.py) on the qualified host profile give PASS results.
The checks use results calculated independently of the software.
The checks give PASS results when the software makes the same surfaces again.
The persistence checks (save/reopen) and regression tests for the frozen reference also give PASS results.
Three FreeCAD images show the two surfaces, a section and the rounded top edge.
Local evidence is in `tmp/nominal-hole-mouth/visual-proof-qualified/No4-hole-mouth-native-visual-proof.json`.

The inputs come from printed dimensions, not from measurements of a chair.
The drawing revision and the rights state for the source stay unknown.
The result is not a complete base or chair. It gives no acceptance for physical fit or production.

The numerical checks, frozen S1 geometry, canonical definitions and 113-entry register do not change.
Phase 9B stays Open at 3/6. Exits 9B-1 and 9B-3 stay Pending.

## Connected S1 bottom and hole surfaces — 2026-10-15

This Level 2 change connects the bottom surface to the surfaces of three holes from the No. 4 source.
It supplies evidence necessary for work on Exit 9B-1.

The [FreeCAD software](../../tracktemplate/adapters/freecad/chair_base_nominal_exact.py) makes one open `Part.Shell` with seven connected `Part.Face` objects.
The surfaces connect at each bottom hole edge.
The outer edge and three top openings stay open.
The surfaces do not make a closed volume.
The local No. 4 result keeps the previous dimensions, hole positions and rounded top edges.

The standalone Python checks and FreeCAD checks on the qualified host profile give PASS results.
These checks use independently calculated results.
The local No. 4 checks give PASS results for connected edges and persistence (`save_reopen`).
They also give PASS results when the software makes the same surfaces again.

FreeCAD displays show the connected surfaces.
A second display shows the result when FreeCAD cuts through two holes.
Local evidence is in `tmp/nominal-underside-shell/visual-proof-final/No4-connected-underside-native-visual-proof.json` and `tmp/nominal-underside-shell/visual-inspection-final.json`.

The previous conditions for the [chair component](#s1-base-shape-from-drawing-no-4--2026-10-11), [hole positions](#s1-base-holes-from-drawing-no-4--2026-10-11) and [alternative A](#s1-hole-surfaces-from-drawing-no-4--2026-10-15) stay the same.
The inputs use dimension values in the No. 4 source, not measured chair dimensions.
The source version and rights state stay unknown.
This result does not supply all surfaces of this chair component or chair. It gives no acceptance for physical fit or production.

The limits for the checks, frozen S1 shapes, `ChairDefinition` data and the “113-entry register” do not change.
Phase 9B stays Open at 3/6. Exits 9B-1, 9B-3 and 9B-6 stay Pending.

## S1 chairs at C10 positions — 2026-10-21

This Level 2 change supplies evidence for part of Exit 9B-3 with the conditions in [D-P9-018](#lms-chair-record-and-templot-development-panel).
The [command](../../tracktemplate/compatibility/chair_reference_preview.py) makes a different `App.Document` when a person starts it. It does not write that `App.Document` to a file.
The [software](../../tracktemplate/adapters/freecad/chair_reference_preview.py) uses the previous software for the five S1 components and makes seven `Part::Feature` items.
For the C10 input in a new file with the source data, the window title shows `37/54 S1; 17 unresolved`.

The evidence identifies all 168 chair positions. It gives a cause for each of the 17 S1 positions that the software does not show.

The [test with standalone Python](../../tests/validate_phase9b_s1_reference_preview.py) gives 177 PASS results.
The previous checks in `foundation-final.log`, `workflows-final.log`, `export-contract-final.log` and `dependency-manifest.log` also give PASS results.
The previous result from a qualified host profile for FreeCAD stays in `tmp/s1-preview/final-validation-exception-01/native-05/result.json`.

A person can see the FreeCAD window title during the [test](../../tests/freecad_validate_phase9b_s1_reference_preview.py).
The test gives PASS results for `source_unchanged`, `undo_redo`, `transaction_failure_cleanup` and `analysis_rejections`.
The `analysis_rejections` data identify the `missing` and `stale` conditions.
The file `tmp/s1-preview/engineering-repair-20261021-01/gui-01-verification.json` contains the result and identifies the clear `overview.png` and `chair-closeup.png` files.

Only the test changed in the last repair. Product software stayed the same.
The independent reviewer gives a PASS result for the source and tests in `tmp/s1-preview/engineering-repair-20261021-01/quality-review.json`.

The initial evidence with FAIL results and the `BLOCKED` quality review stay in `tmp/s1-preview/`.
The `native-04` evidence has no data for the source before and after its check with a FAIL result.

The conditions in D-P9-018 stay the same.
This result gives no acceptance for physical fit, the direction of the `S1CentralKey` component, persistence, production, export behaviour or phase exits.
This result gives no positive rights claim.

Phase 9B stays Open at 3/6. Exits 9B-1, 9B-3 and 9B-6 stay Pending.
More work on LMS chairs is not permitted until after Phase 11.

## S1J chairs at C10 positions — 2026-10-21

This Level 2 change supplies evidence for part of Exit 9B-3 with the conditions in [D-P9-018](#lms-chair-record-and-templot-development-panel).

The [command](../../tracktemplate/compatibility/chair_reference_preview.py) makes a different `App.Document` when a person starts it. It does not write that `App.Document` to a file.
The [software](../../tracktemplate/adapters/freecad/chair_reference_preview.py) makes five S1J components in seven `Part::Feature` items.
For the copied C10 input, the window title shows `4/5 S1J; 1 unresolved`.
The evidence identifies all 168 chair positions and gives a cause for each position that the software does not show.
The S1 command gives the same `37/54 S1; 17 unresolved` result.

The [S1J selection test](../../tests/validate_phase9b_s1j_reference_preview.py) gives 28 PASS results.
The [component test](../../tests/validate_phase9b_chair_s1j.py), S1 tests and previous regression tests also give PASS results.
The [FreeCAD test](../../tests/freecad_validate_phase9b_s1_reference_preview.py) gives PASS results on the qualified host profile for S1J and S1.
These results include `source_unchanged`, `undo_redo`, `transaction_failure_cleanup` and `analysis_rejections`.
The independent reviewer examined clear `overview.png` and `chair-closeup.png` images for S1J and S1.
The results and images stay in `tmp/s1j-preview/gui-s1j-02/` and `tmp/s1j-preview/gui-s1-01/`.

The checks compare only `S1JBasePlinth` and `S1JRailSeat` values with Templot data.
They give a PASS result in `tmp/s1j-preview/source-components-result.json`.
These checks do not compare the complete `S1JOuterJaw` and `S1JInnerJaw` shapes with Templot data.

Local evidence keeps `private-input-build-01` and `native-s1j-01` with FAIL results.
The `native-s1j-01` result has the failure class `environment-or-profile-defect`.
The image at `tmp/s1j-preview/gui-s1j-01/chair-closeup.png` does not show a chair.
Local evidence also keeps the initial `BLOCKED` quality review in `tmp/s1j-preview/quality-review-01.json`.

The first repair changed only `build_reference_inputs.py`. The second changed only `_images` in the FreeCAD test.
Product software stayed the same during those repairs.
The independent review gives a PASS result for the source and tests in `tmp/s1j-preview/quality-review-02.json`.

The conditions in D-P9-018 stay the same.
This result gives no acceptance for physical fit, the direction of the `S1JCentralKey` component, persistence, production, export behaviour or phase exits.
This result gives no positive rights claim.
Phase 9B stays Open at 3/6. Exits 9B-1, 9B-3 and 9B-6 stay Pending.
More work on LMS chairs is not permitted until after Phase 11.

## S1 and S1J chairs together at C10 positions — 2026-10-21

This Level 2 change supplies evidence for part of Exit 9B-3 with the conditions in [D-P9-018](#lms-chair-record-and-templot-development-panel).

The [command](../../tracktemplate/compatibility/chair_reference_preview.py) makes one new `App.Document` for S1 and S1J chairs from the same C10 input.
It does not write that `App.Document` to a file.
The [software](../../tracktemplate/adapters/freecad/chair_reference_preview.py) makes five components for each chair type.
The `App.Document` has twelve `Part::Feature` items.
The shapes of the chair components and the packages do not change.

For the copy of the C10 input, the window title shows `41/59 S1/S1J; 18 unresolved; 37/54 S1; 4/5 S1J`.
The evidence identifies all 168 chair positions.
It gives a cause for each of the 127 positions that the software does not show.

The [test with standalone Python](../../tests/validate_phase9b_s1_s1j_reference_preview.py) and the previous S1, S1J and command tests give PASS results.
The [FreeCAD test](../../tests/freecad_validate_phase9b_s1_s1j_reference_preview.py) gives PASS results on the qualified host profile.
The test also gives PASS results with the FreeCAD window open.
These results include `common_context`, `before_document_rejections`, `rollback_owned_document`, `subprecision_rejection`, `source_unchanged`, `foreign_unchanged`, `undo_redo`, `transaction_failure_cleanup` and `analysis_rejections`.
The results stay in `tmp/combined-preview/native-combined-02/` and `tmp/combined-preview/gui-combined-01/`.

The independent reviewer examined the four `overview.png` and `chair-closeup.png` files in `gui-combined-01/s1/` and `gui-combined-01/s1j/`.
The independent review gives a PASS result for the source and tests in `tmp/combined-preview/quality-review-01.json`.
Local evidence keeps the previous `native-combined-01` result and the `proof-drafting/` files.
The `native-combined-01` result is only for previous source and tests.
The previous S1 and S1J evidence, with the `native-04` limitation, does not change.

The conditions in D-P9-018 stay the same.
This result gives no acceptance for physical fit or the direction of the `S1CentralKey` and `S1JCentralKey` components.
It gives no acceptance for persistence, production, export behaviour, product performance or phase exits.
This result gives no positive rights claim.

Phase 9B stays Open at 3/6. Exits 9B-1, 9B-3 and 9B-6 stay Pending.
More work on LMS chairs is not permitted until after Phase 11.

## Remaining S1 and S1J chairs at C10 positions — 2026-10-21

This Level 2 change supplies evidence for part of Exit 9B-3 with the conditions in [D-P9-018](#lms-chair-record-and-templot-development-panel).

For the C10 test input, the [command](../../tracktemplate/compatibility/chair_reference_preview.py) now shows `59/59 S1/S1J; 0 unresolved; 54/54 S1; 5/5 S1J`.
The result identifies all 168 positions, with the 109 positions that the command does not show.
The [software](../../tracktemplate/domain/chair_placement.py) uses the `centre_point` and `local_rail_tangent` values for 18 more chairs.
It gets the direction from `gauge_face_points` and `outer_face_points` with `Fraction` values.
The previous 41 `S1Placement` and `S1JPlacement` values do not change.
The chair components, packages and source data do not change.

The [test with standalone Python](../../tests/validate_phase9b_chair_frame_recovery.py) and the [command test](../../tests/validate_phase9b_chair_frame_preview.py) give PASS results.
The S1 and S1J tests and the [test for the two chair types](../../tests/freecad_validate_phase9b_s1_s1j_reference_preview.py) give PASS results on the qualified host profile.
The test for the two chair types also gives a PASS result with the FreeCAD window open.
The tests compare source data before and after the command, `Undo` and `Redo`.
The `transaction_failure_cleanup` check gives a PASS result.
The results stay in `tmp/chair-frame-recovery/native-s1-01/`, `native-s1j-01/`, `native-combined-01/` and `gui-combined-01/`.

The independent review gives a PASS result for the source and tests.
The result stays in `tmp/chair-frame-recovery/quality-review-01.json`.
The reviewer examined the four `overview.png` and `chair-closeup.png` files in `gui-combined-01/s1/` and `gui-combined-01/s1j/`.

All previous evidence, with the `native-04` limitation and the independent review results of BLOCKED, stays available.
The conditions in D-P9-018 stay the same.
This result gives no acceptance for physical fit or the direction of the `S1CentralKey` and `S1JCentralKey` components.
It gives no acceptance for persistence, production, export behaviour, product performance or phase exits.
This result gives no positive rights claim.

Phase 9B stays Open at 3/6. Exits 9B-1, 9B-3 and 9B-6 stay Pending.
More work on LMS chairs is not permitted until after Phase 11.

## L1 chair at 4 mm/ft — 2026-10-22

This Level 2 change supplies evidence for part of Exit 9B-3 with the conditions in [D-P9-018](#lms-chair-record-and-templot-development-panel).

The [software](../../tracktemplate/application/chair_model_research.py) uses the previous L1 result with `length_basis = "full-size"`.
It multiplies each length by `5/381` for the `4 mm/ft` result.
The five chair components contain seven `Solid` shapes.
The `outer-jaw` component keeps three parts: `body`, `bevel-negative` and `bevel-positive`.
Each part is a `Solid`.

The source input keeps its `source_mark_quantum_mm` value for `8 mm/ft`.
This result does not give sufficient evidence that the shapes agree with Templot output at `4 mm/ft`.
For the C10 test input, the previous S1 and S1J results and all 59 chair positions do not change.
This change adds no chairs at the other 109 positions.

The [test with standalone Python](../../tests/validate_phase9b_chair_l1_model.py) gives a PASS result.
The [FreeCAD test](../../tests/freecad_validate_phase9b_chair_l1_model.py) gives PASS results with the qualified host profile and when a person can see the FreeCAD display.
The tests calculate values from the previous L1 result.
They compare these values with the new result.
The tests also compare source data and the condition of the `App.Document` before and after they operate.
The results stay in `tmp/l1-model-scale/standalone-l1-model-02.json`, `native-02/` and `gui-02/`.

The independent review gives a PASS result for the source and tests.
The result stays in `tmp/l1-model-scale/quality-review-02.json`.
The reviewer examined `gui-02/overview.png` and `gui-02/chair-closeup.png`.

The previous limitations for the `4 mm/ft` and `6 mm/ft` source inputs do not change.
The previous `common_edge_count = 0` result from FreeCAD for the `outer-jaw` parts stays a limitation.
All previous FAIL results and the initial quality review with a BLOCKED result stay available.
The limitations of the previous L1, S1 and S1J evidence, with the `native-04` limitation, do not change.

The conditions in D-P9-018 stay the same.
This result gives no acceptance for physical fit, persistence, production, export behaviour, product performance or phase exits.
This result gives no positive rights claim.

Phase 9B stays Open at 3/6. Exits 9B-1, 9B-3 and 9B-6 stay Pending.
More work on LMS chairs is not permitted until after Phase 11.

## L1 chair display for B16 — 2026-10-22

This Level 2 change supplies evidence for part of Exit 9B-3 with the conditions in [D-P9-018](#lms-chair-record-and-templot-development-panel).

The [software](../../tracktemplate/compatibility/transition_workflow.py) supplies `preview_l1_reference_chair` for B16.
It makes a new `App.Document` with `FileName = ""` for the previous L1 result.
The five chair components contain seven `Solid` shapes.
A person can select each chair component and change its `Visibility` value.
For the C10 test input, all 59 S1/S1J chair positions stay the same.
This change adds no chairs at the other 109 positions.

The [test with standalone Python](../../tests/validate_phase9b_l1_reference_preview.py) gives a PASS result.
The [FreeCAD test](../../tests/freecad_validate_phase9b_l1_reference_preview.py) gives PASS results with the qualified host profile and when a person can see the FreeCAD display.
The FreeCAD test gives PASS results for `Undo`, `Redo` and `transaction_rollback`.
The source data and each previous `App.Document` stay the same.
The results stay in `tmp/l1-reference-preview/standalone-01.log`, `native-04/` and `gui-02/`.

The independent review gives a PASS result for the source and tests.
The result stays in `tmp/l1-reference-preview/quality-review-03.json`.
The reviewer examined `gui-02/overview.png` and `gui-02/chair-closeup.png`.

All previous FAIL results and quality reviews with BLOCKED results stay available.
The [previous L1 limitations](#l1-chair-at-4-mmft--2026-10-22) and the S1/S1J limitations do not change.
The previous S1 `native-04` limitation does not change.
This result gives no acceptance for physical fit, persistence, production, export behaviour, product performance or phase exits.
This result gives no positive rights claim.

Phase 9B stays Open at 3/6. Exits 9B-1, 9B-3 and 9B-6 stay Pending.
More work on LMS chairs is not permitted until after Phase 11.

## S1 and S1J chairs on a C10 crossover — 2026-10-23

This Level 2 change supplies evidence for part of Exit 9B-3 with the conditions in [D-P9-018](#lms-chair-record-and-templot-development-panel).

The [software](../../tracktemplate/compatibility/transition_workflow.py) supplies `preview_s1_s1j_crossover_reference_chairs` for B16.
It uses the previous software for chair components and their positions on the C10 crossover.
The current `b4_result` with `applied = True` is necessary.

For the copied `XO-001` test input, the result contains 123 S1 chairs and 12 S1J chairs.
The other 220 positions stay without these chair components.
The software makes a new `App.Document` with `FileName = ""` for the result.
A person can select each `Part::Feature` and change its `Visibility` value.

The [test with standalone Python](../../tests/validate_phase9b_crossover_reference_preview.py) gives a PASS result.
The [FreeCAD test](../../tests/freecad_validate_phase9b_crossover_reference_preview.py) gives a PASS result with the qualified host profile.
The same test gives a PASS result when a person can see the FreeCAD display.
The source data and each previous `App.Document` stay the same.
The FreeCAD test gives PASS results for `Undo`, `Redo` and `transaction_rollback`.
The results stay in `tmp/crossover-chair-preview/`, with `native-02/`, `gui-02/` and `turnout-native-02/`.

The independent review of the source gives a PASS result.

The previous turnout result keeps its 59 S1/S1J positions and 109 other positions.
All previous FAIL results and review results of BLOCKED stay available.
The previous S1 `native-04` limitation does not change.
The [previous L1 limitations](#l1-chair-at-4-mmft--2026-10-22) and the S1/S1J limitations do not change.
This result gives no acceptance for physical fit, persistence, production, export behaviour, product performance or phase exits.
This result gives no positive rights claim.

Phase 9B stays Open at 3/6. Exits 9B-1, 9B-3 and 9B-6 stay Pending.
More work on LMS chairs is not permitted until after Phase 11.

## P chair component `PSEAT` — 2026-10-23

This Level 2 change supplies evidence for part of Exit 9B-3 with the conditions in [D-P9-018](#lms-chair-record-and-templot-development-panel).

The [software](../../tracktemplate/application/chair_research.py) uses nine lengths from a `ChairDefinition` to make the `PSEAT` chair component.
The result has one `Solid` shape with `length_basis = "full-size"`.
The inputs are Templot data with `reference-only` status.
The output stays in private-development status.

The [test with standalone Python](../../tests/validate_phase9b_chair_p_seat.py) gives a PASS result.
The [FreeCAD test](../../tests/freecad_validate_phase9b_chair_p_seat.py) gives a PASS result with the qualified host profile.
The same test gives a PASS result when a person can see the FreeCAD display.
The source data and each previous `App.Document` stay the same.
The independent review of the source and tests gives a PASS result.
The results stay in `tmp/p-slide-seat/`, with `native-02/`, `gui-02/` and `owner-repair-20261023/`.

The result is only the `PSEAT` chair component.
All previous FAIL results and review results of BLOCKED stay available.
This result gives no acceptance for chair positions, physical fit, persistence, production, export behaviour, product performance or phase exits.
This result gives no positive rights claim.

Phase 9B stays Open at 3/6. Exits 9B-1, 9B-3 and 9B-6 stay Pending.
More work on LMS chairs is not permitted until after Phase 11.

## Chair display from previous files — 2026-10-23

This Level 2 change supplies evidence for part of Exit 9B-3 with the conditions in [D-P9-018](#lms-chair-record-and-templot-development-panel).

The [software](../../tracktemplate/compatibility/transition_workflow.py) supplies `preview_private_catalogue_chair` for B16.
It reads 30 previous `FCStd` files for 29 different `label` values.
The two `CC` source files have different inputs.
The 30 results contain 951 `Part::Feature` objects in new `App.Document` objects with `FileName = ""`.

The software uses the previous shapes. It does not calculate new shapes.
The `xml_placement` and `placement_matrix` values can give different positions. The result keeps the two values.

The [test with standalone Python](../../tests/validate_phase9b_chair_catalogue.py) gives a PASS result.
The [FreeCAD test](../../tests/freecad_validate_phase9b_chair_catalogue.py) compares all 30 results with copies of their source files.
It gives a PASS result with the qualified host profile.
For `P` and `AB`, the same test gives a PASS result when a person can see the FreeCAD display.

The tests give PASS results for `Undo`, `Redo`, `transaction_rollback` and the changes to source data and shapes that the software rejects.
The source files and each previous `App.Document` stay the same.
The results stay in `tmp/private-chair-catalogue/`, with `native-03/` and `gui-02/`.

The independent review of the source and tests gives a PASS result.
The reviewer did not write this change.
The result stays in `tmp/private-chair-catalogue/quality-review-03.json`.

The software adds no chair positions.
For C10 and `XO-001`, the 109 and 220 other positions stay without these chair components.
The output stays in private-development status.

All previous FAIL results and review results of BLOCKED stay available.
The previous [S1, S1J and L1 limitations](#s1-and-s1j-chairs-on-a-c10-crossover--2026-10-23) do not change.
This result gives no acceptance for physical fit, persistence, production, export behaviour, product performance or phase exits.
This result gives no positive rights claim.

Phase 9B stays Open at 3/6. Exits 9B-1, 9B-3 and 9B-6 stay Pending.
More work on LMS chairs is not permitted until after Phase 11.

## P chair components at C10 positions — 2026-10-23

This Level 2 change supplies evidence for part of Exit 9B-3 with the conditions in [D-P9-018](#lms-chair-record-and-templot-development-panel).

The [software](../../tracktemplate/compatibility/chair_catalogue_placement.py) supplies `preview_private_catalogue_p_chairs` for B16.
For `TO-001`, it shows 22 chair components at each of 14 `P` positions.
These positions have `chair_code = 2` and `assignment_status = CHAIR_ASSIGNMENT_CONFIRMED`.
Their `prototype_timber_identifier` data are `S1`, `S2`, `S3`, `S4`, `S5`, `S6` and `S7`, with `rail_role = "stock rail"`.

The software uses the previous `P` shapes from `basic-04`.
It does not calculate new chair shapes or change their dimensions.
The software does not show the `display_rail` source component as a chair component.
The input conditions are C10 at 1:76.2, `track_gauge` of 16.5 mm, `flangeway` of 1 mm and the full `Templot556b-CL-EMGS-S4Soc-Code75-revA` data.
The `key_direction_sign` stays `0`. The `key_orientation` stays `"requires a configurable key-direction policy"`.

The [test with standalone Python](../../tests/validate_phase9b_catalogue_p_placement.py) gives a PASS result.
The [FreeCAD test](../../tests/freecad_validate_phase9b_catalogue_p_placement.py) compares all 308 component results with the source file.
It gives PASS results with the qualified host profile and when a person can see the FreeCAD display.
The tests give PASS results for `Undo`, `Redo`, `transaction_rollback` and the changes to source data and shapes that the software rejects.
The source files and each previous `App.Document` stay the same.
The results stay in `tmp/catalogue-p-placement/`, with `native-04/` and `gui-03/`.

The independent review of the source and tests gives a PASS result.
The reviewer did not write this change.
The result stays in `tmp/catalogue-p-placement/quality-review-04.json`.

The new result contains data for all 168 source positions: 14 have `P` chair components, and 154 do not.
The previous S1/S1J operation keeps its 59 positions and 109 other positions the same.
The previous [S1, S1J and L1 limitations](#s1-and-s1j-chairs-on-a-c10-crossover--2026-10-23) do not change.
All previous FAIL results and review results of BLOCKED stay available.
The output stays in private-development status.

This result gives no acceptance for physical fit, persistence, production, export behaviour, product performance or phase exits.
This result gives no positive rights claim.
Phase 9B stays Open at 3/6. Exits 9B-1, 9B-3 and 9B-6 stay Pending.
More work on LMS chairs is not permitted until after Phase 11.

## P chair components on a C10 crossover — 2026-10-23

This Level 2 change supplies evidence for part of Exit 9B-3 with the conditions in [D-P9-018](#lms-chair-record-and-templot-development-panel).

The [software](../../tracktemplate/compatibility/chair_catalogue_placement.py) supplies `preview_private_catalogue_p_crossover_chairs` for B16.
For `XO-001`, it shows 22 chair components at each of 28 `P` positions.
Each of the two turnouts has 14 of these positions.
For the software, `B4` results that agree with the source data are necessary.
The software examines the turnout identity for each position.

The software uses the previous `P` shapes from `basic-04`.
It does not calculate new chair shapes or change their dimensions.
The [C10 input conditions and `key_orientation` limitations](#p-chair-components-at-c10-positions--2026-10-23) stay the same.

The [test with standalone Python](../../tests/validate_phase9b_catalogue_p_crossover.py) gives a PASS result.
The [FreeCAD test](../../tests/freecad_validate_phase9b_catalogue_p_crossover.py) compares all 616 component results with the source file.
It gives PASS results with the qualified host profile and when a person can see the FreeCAD display.
The tests give PASS results for `Undo`, `Redo`, `transaction_rollback` and the changes to source data and shapes that the software rejects.
The source files and each previous `App.Document` stay the same.
The results stay in `tmp/catalogue-p-crossover/`, with `native-01/` and `gui-repair-01/`.

One `fixture-or-harness-defect` repair changes only the new FreeCAD test.
The independent review of the source and tests gives a PASS result.
The reviewer did not write this change.
The result stays in `tmp/catalogue-p-crossover/quality-review-02.json`.

The new result contains data for all 355 source positions: 28 have `P` chair components, and 327 do not.
The previous S1/S1J crossover operation keeps its 135 positions and 220 other positions the same.
The previous C10 turnout operations keep their 14/154 and 59/109 results the same.
The previous [S1, S1J and L1 limitations](#s1-and-s1j-chairs-on-a-c10-crossover--2026-10-23) do not change.
All previous FAIL results and review results of BLOCKED stay available.
The output stays in `private-development` status.

This result gives no acceptance for physical fit, persistence, production, export behaviour, product performance or phase exits.
This result gives no positive rights claim.
Phase 9B stays Open at 3/6. Exits 9B-1, 9B-3 and 9B-6 stay Pending.
More work on LMS chairs is not permitted until after Phase 11.

## S1J chair components at C10 positions — 2026-10-23

This Level 2 change supplies evidence for part of Exit 9B-3 with the conditions in [D-P9-018](#lms-chair-record-and-templot-development-panel).

The [software](../../tracktemplate/compatibility/chair_catalogue_placement.py) supplies `preview_private_catalogue_s1j_chairs` for B16.
For `TO-001`, it shows 17 chair components at each of five previous `S1J` positions.
The software uses the previous `S1J` shapes from `basic-04`. It does not calculate new chair shapes or change their dimensions.
It adds no positions and does not show the `display_rail` source component as a chair component.

The [C10 input conditions](#p-chair-components-at-c10-positions--2026-10-23) stay the same.
The `key_direction_sign` stays `0`.
The `key_orientation` stays `"towards the adjacent rail joint; exact direction sign requires stored joint chainage"`.

The [test with standalone Python](../../tests/validate_phase9b_catalogue_s1j_placement.py) gives a PASS result.
The [FreeCAD test](../../tests/freecad_validate_phase9b_catalogue_s1j_placement.py) compares all 85 component results with the source file.
It gives PASS results with the qualified host profile and when a person can see the FreeCAD display.
The tests give PASS results for `Undo`, `Redo`, `transaction_rollback` and the changes to source data and shapes that the software rejects.
The source files and each previous `App.Document` stay the same.
The results and files that show the FreeCAD display stay in `tmp/catalogue-s1j-placement/`, with `native-repair-01/` and `gui-01/`.

One `test-or-oracle-defect` repair changes only the new FreeCAD test.
The test keeps four previous `S1J` positions. It calculates only the `S1J` position in `plan["analytical_only"]`.
The reviewer examined the source and tests independently and gave a PASS result. The reviewer did not write this change.
The result stays in `tmp/catalogue-s1j-placement/quality-review-01.json`.

The new result contains data for all 168 source positions: five have these `S1J` chair components, and 163 do not.
The previous C10 turnout operations keep their 14/154 and 59/109 results the same.
The previous [S1, S1J and L1 limitations](#s1-and-s1j-chairs-on-a-c10-crossover--2026-10-23) do not change.
All previous FAIL results and review results of BLOCKED stay available.
The output stays in `private-development` status.

This result gives no acceptance for physical fit, persistence, production, export behaviour, product performance or phase exits.
This result gives no positive rights claim.
Phase 9B stays Open at 3/6. Exits 9B-1, 9B-3 and 9B-6 stay Pending.
More work on LMS chairs is not permitted until after Phase 11.

## Chair components across the XO-001 crossover — 2026-10-24

This Level 2 change supplies evidence for part of Exit 9B-3 with the conditions in [D-P9-018](#lms-chair-record-and-templot-development-panel).

The [software](../../tracktemplate/compatibility/chair_catalogue_placement.py) supplies `preview_private_catalogue_crossover_chairs` for B16.
It shows chair components at 163 positions in one new `App.Document` for `XO-001`.
The software does not write the `App.Document` to a file.

It shows 17 components at each of 123 `S1` positions and each of 12 `S1J` positions.
It shows 22 components at each of 28 `P` positions.
The total is 2911 component results.
The software uses the previous shapes and the previous software to put them at the same positions.

The `source_receipt` contains data for all 355 source positions.
The other 192 positions do not cause the software to add chair components.
The `source_receipt` gives their identities and source causes:

- 124 positions have `special_assignment_deferred` set to `true`.
- At 20 positions, `angle_magnitude_difference_rad` is more than `0`. The software cannot move and turn the previous chair assembly to make the two directions agree with the source directions.
- For 48 positions, the source gives a different position for the chair assembly. The output shows chair components at 28 of these different positions. It does not show chair components at the other 20 different positions.

The `key_direction_sign` stays `0`.
The previous [C10 input conditions and limitations](#p-chair-components-at-c10-positions--2026-10-23) stay the same.

The [standalone Python test](../../tests/validate_phase9b_catalogue_whole_crossover.py) gives a PASS result.
The previous `P`, `S1J` and TrackTemplate Core tests also give PASS results.
The [FreeCAD test](../../tests/freecad_validate_phase9b_catalogue_whole_crossover.py) gives a PASS result without the FreeCAD display.
It compares all 2911 component results with the previous shapes.

The same test gives a PASS result with the FreeCAD display.
It includes selection, changes to `ViewObject.Visibility`, `Undo/Redo` and checks with invalid states.
The source `App.Document` and the other test `App.Document` stay the same.
Visual inspection includes the full crossover and `S1`, `S1J` and `P` chair components on the two turnouts.
The independent review of the source and tests gives a PASS result.

Local evidence is in `tmp/whole-crossover-preview/`, with `native-01/` and `gui-02/`.

The first test with the FreeCAD display gave a FAIL result after the FreeCAD `Document::Save` operation.
This operation changed `ElementMap` data. It did not change the shape data.
A test with no chair output caused the same changes.
Before FreeCAD starts for the second test, `AutoSaveEnabled` is `false`.
The software and tests stay the same.

This result gives no acceptance for physical fit, persistence, production, export behaviour, product performance or phase exits.
The output stays in `private-development` status. This result gives no positive rights claim.
Phase 9B stays Open at 3/6. Exits 9B-1, 9B-3 and 9B-6 stay Pending.
More work on LMS chairs is not permitted until after Phase 11.

## Chair components at S8–S12 — 2026-10-24

This Level 2 change supplies evidence for part of Exit 9B-3 with the conditions in [D-P9-018](#lms-chair-record-and-templot-development-panel).

The software adds chair components at 20 positions on `S8`–`S12` for `XO-001` output in `private-development` status.
It uses ten sets of source inputs: `RH-MS-1P` to `RH-MS-5P` and `RH-TS-1P` to `RH-TS-5P`.
The software uses the previous `context_native.py` to prepare these source inputs.
The `preview_private_catalogue_crossover_chairs` operation uses `chair_pair_catalogue.py` to read the chair components.
It applies `source-paired-common-timber-frame.v1` to put them on the crossover.

The earlier [crossover check](#chair-components-across-the-xo-001-crossover--2026-10-24) used `aq_k_rad` and a value calculated from `local_rail_tangent`.
The first value is `retained_uncurved_gauge_face_angle_rad`. The second uses `target_sampled_world_midline_tangents`.
Their difference did not prove that the source chair components were incorrect.

The source check from an independent reviewer includes all 20 positions.
It includes `x_mm`, `y_mm`, `rotation_rad`, `crop_mm` and `shear_rad`.
It includes the `S12` inputs with `aq_branch` set to `closure`.
The [source check](../../tests/paired_switch_source_oracle.py) identifies the source files and their applicable parts.

The output has 183 chair assemblies and 3555 component results.
The previous 163 assemblies and all 355 source position identities stay the same.
The `source_receipt` includes the other 172 positions:

- 124 positions keep `special_assignment_deferred` set to `true`.
- 48 positions use a chair assembly at a different source position. The output now shows all 48 of these assemblies.

`key_direction_sign` stays `0`. The previous C10 limitations stay the same.

The [FreeCAD test](../../tests/freecad_validate_phase9b_catalogue_paired_crossover.py) gives PASS results with and without the FreeCAD display.
It does a check of all 3555 component results, `Undo/Redo`, `transaction_rollback`, selection and `ViewObject.Visibility`.
The source files and the other test `App.Document` stay the same.
An independent reviewer did a visual inspection of all 20 new positions and six previous groups of chair components.

These full FreeCAD tests gave PASS results before the last source repair.
That repair changes only how `CONTEXT_IDS` supplies its values. The type, values and sequence stay the same.
An independent reviewer found `remaining_ast_identical: true` for the other Python source.
The last FreeCAD check reads all ten sets of source inputs and does a check of all 20 positions.
The Python checks after the repair and the previous `validate_core_export_staging.py` test give PASS results.

The independent reviewer gives `PASS_WITH_FINDINGS` for the source and tests after the repair.
`Q-PAIR-001` is resolved. `Q-PAIR-002` stays `BACKLOG` in `tmp/paired-switch-preview/quality-review-02.json`.
This finding is about different units in `_near`. Different source checks include `rotation_rad`, `aq_k_rad` and `shear_rad`.

An independent reviewer measured distances at 80 source points. The distances from the data samples for each `rail_id` are 0.000127 to 0.006716 mm.
These results give no acceptance for physical fit. No numerical tolerance for physical fit is set.
Local evidence is in `tmp/paired-switch-preview/` and `tmp/paired-switch-context/`.

This result gives no acceptance for physical fit, persistence, production, export behaviour, product performance or phase exits.
The output stays in `private-development` status. This result gives no positive rights claim.
Phase 9B stays Open at 3/6. Exits 9B-1, 9B-3 and 9B-6 stay Pending.
More work on LMS chairs is not permitted until after Phase 11.

## CC chair components on XO-001 — 2026-10-24

This Level 2 change supplies evidence for part of Exit 9B-3 with the conditions in [D-P9-018](#lms-chair-record-and-templot-development-panel).

The [software](../../tracktemplate/compatibility/chair_catalogue_placement.py) adds `include_central_cc=True` to `preview_private_catalogue_crossover_chairs`.
It shows 12 `CC` chair assemblies at `X2-Y`, `X3-X` and `X4-A` on the two turnouts of `XO-001`.
Each new assembly supplies chair components for one `stock-rail` position and one `check-rail` position.
The software uses all 33 previous components from `CC/context-native-02`. It does not calculate new chair shapes.

The output has 195 assemblies and 3951 component results.
The previous 183 assemblies stay the same.
The 48 positions with `exclusion_kind` of `confirmed-no-separate-chair` stay the same.
The new assemblies supply chair components for 24 positions that have `special_assignment_deferred` set to `true`.
The other 100 positions have no chair components in this output.

All 355 source position identities and `original_analytical_exclusions` stay the same.
All 124 values of `special_assignment_deferred` stay `true`.

The [independent source check](../../tests/central_check_source_oracle.py) includes all 12 new assemblies.
The Templot 556b source supplies data for these positions.
The check compares each of the 396 new component positions with the previous source shapes.

In each assembly, 17 chair components use one set of `x_axis` and `y_axis` values.
The 16 `SourceFixing` components use different values.
The software uses `source-central-check-component-frames.v1`. It calculates `host_station_mm` and `travel_heading_rad` as before.

`fixing_angle_frame` is `uncurved-RH-source-before-common-host-rotation`.
The software turns the `SourceFixing` components by `travel_heading_rad`. Templot keeps `BOLTBOSS` at `0` after it turns the other components.
`templot_global_fixing_angle_parity` and `random_export_parity` stay `false`.
These checks give no acceptance for physical fit. No numerical tolerance for physical fit is set.

The [standalone Python test](../../tests/validate_phase9b_catalogue_central_check.py) gives a PASS result.
The previous crossover and TrackTemplate Core tests also give PASS results.

The [FreeCAD test](../../tests/freecad_validate_phase9b_catalogue_central_check.py) gives a PASS result without the FreeCAD display.
It compares all 3555 previous component results and all 396 new component results.
It does a check of the new components again after `Undo/Redo`.
The source `App.Document`, the other test `App.Document` and the source files stay the same.

The same test gives a PASS result with the FreeCAD display.
It includes `Undo/Redo`, selection, changes to `ViewObject.Visibility` and `transaction_rollback` checks for `CC`.
An independent reviewer did an inspection of all 12 new positions, the full crossover and the previous chair groups.

The independent review of the source and tests gives a PASS result.

Local evidence is in `tmp/central-check-preview/`, with `native-02/` and `gui-01/`.
The previous C10 limitations and `key_direction_sign` of `0` stay the same. `Q-PAIR-002` stays `BACKLOG`.

`project_status` stays `reference-only`. `intended_uses` stays `["private-development"]`.
This result gives no acceptance for persistence, production, export behaviour, product performance or phase exits.
This result gives no positive rights claim.

Phase 9B stays Open at 3/6. Exits 9B-1, 9B-3 and 9B-6 stay Pending.
More work on LMS chairs is not permitted until after Phase 11.

## CCL and CCR chair components on XO-001 — 2026-10-25

This Level 2 change supplies evidence for part of Exit 9B-3 with the conditions in [D-P9-018](#lms-chair-record-and-templot-development-panel).

The [software](../../tracktemplate/compatibility/chair_catalogue_placement.py) adds `include_check_ends=True` to `preview_private_catalogue_crossover_chairs`.
It shows eight `CCL` and `CCR` chair assemblies at `X1-Z` and `X5-B` on the two turnouts of `XO-001`.
Each new assembly supplies chair components for one `stock-rail` position and one `check-rail` position.
The software uses the previous 33 components for each of `CCL` and `CCR` from `context-native-02`. It does not calculate new chair shapes.

The output has 203 assemblies and 4215 component results.
The previous 195 assemblies and their 3951 component results stay the same.
The 48 positions with `exclusion_kind` of `confirmed-no-separate-chair` stay the same.
The new assemblies supply chair components for 16 more positions. The other 84 positions have no chair components in this output.

All 355 identities for source positions and `original_analytical_exclusions` stay the same.
All 124 values of `special_assignment_deferred` stay `true`.

The [source check](../../tests/check_end_source_oracle.py) calculates component positions and the `source_rail_code`, `source_branch`, `family`, `source_angle_rad`, `source_crop_mm`, `source_inner_shear_rad` and `source_outer_shear_rad` values for all 16 identities.
For `side="MS"`, `source_rail_code` is `1` and `source_branch` is `main_straight`.
For `side="TS"`, `source_rail_code` is `4`. Templot uses `aq3offset` with `radcurve` at `X1-Z` and `turnoutst_main` at `X5-B`.
The previous stopped exact candidate used the angle from `turnoutst_main` for the two positions with `side="TS"`. This was incorrect at `X1-Z`.

The RED tests compare values independently and gave FAIL results before the software changed.
The same tests give PASS results after the change.

The source check calculates its `stock_radius_mm`, `centre_x_mm`, `centre_y_mm`, `y_mm` and `k_rad` values directly. It does not use the product function `_rea_c10_turnout_outer_gauge_point_at_x`.
It uses the accepted `source_parameters` function and functions from `central_check_source_oracle.py` again.
These functions are the same for this source check and previous source checks. This is a limitation of its evidence.

The [software](../../tracktemplate/domain/check_end_placement.py) has `origin_mm`, `x_axis` and `y_axis` values for the assembly. Its `check_frame` values apply to the seat and key. Four `fixing_frames` give the values for the fastenings.
The [source check in the software](../../tracktemplate/compatibility/chair_check_end_placement.py) rejects hashes that are different from the previous full hashes for source files and alignment inputs.
The full output rejects other alignment inputs.

The [standalone Python test](../../tests/validate_phase9b_catalogue_check_ends.py) gives a PASS result.
The test compares the two travel directions and straight alignments. It also compares curves with `curvature` above and below 0 at radii of 600, 1200 and 2400 mm.
Other checks include curves where `curvature` changes, the ends of alignments, and `interpolate_alignment_station`.
The tests also examine source positions where `source_branch` changes, inputs with an invalid state, and changes that must give a FAIL result.

The `complete_radius_decision` tests include each of its three radius inputs as the smallest input.
They include the specified limit and `math.nextafter` values immediately below and above it.
The tests use the previous comparison rules for the values. They do not set a numerical tolerance for physical fit.
The previous crossover and TrackTemplate Core tests also give PASS results.

The [FreeCAD test](../../tests/freecad_validate_phase9b_catalogue_check_ends.py) gives a PASS result without the FreeCAD display in `native-02`.
It compares all 3951 previous component results and all 264 new component results.
It compares the 264 new component results again after `Undo/Redo`.
The test also compares 792 components in 24 more assemblies.

These tests use the two travel directions and straight alignments. They also use curves with `curvature` above and below 0 and a radius of 1200 mm.
All 32 items in `boss_cap_containment` have `complete_source_facet_bijection` of `true` and give PASS results in the previous checks.

The third test repair changes only the software that uses the FreeCAD display.
An independent reviewer compared the software that operates without the display and the other files that it uses. They stay the same.
Thus, `native-02` stays applicable to that software. It is not a new test against the file bytes after the third repair.

The full test gives a PASS result with the FreeCAD display in `gui-02`.
It includes selection, changes to `ViewObject.Visibility`, `Undo/Redo`, source checks and `transaction_rollback` checks for `CCL` and `CCR`.
The source `App.Document`, the other test `App.Document`, source files and identities of the `App.Document` items stay the same.
The test closes all `App.Document` items that it makes.

The tests repeat the checks for rejected `CCL` and `CCR` inputs and `transaction_rollback`. The test uses the previous results for rejected inputs from `freecad_validate_phase9b_catalogue_central_check.py` and `freecad_validate_phase9b_catalogue_paired_crossover.py` again.
An independent reviewer examined all 36 pairs of `.png` files. These files show all eight new assemblies and the full crossover.
Independent review gives PASS results for the source, tests, FreeCAD operation and `.png` files in this bounded scope.

The initial stopped exact candidate and its evidence for FAIL results stay the same. Its repair history stays at the `2/2` limit.
This change keeps its RED results, the `native-01` and `gui-01` FAIL results, and the diagnostic results after them.
Three repairs correct the checks where `source_branch` changes, the check for multiple `Faces` in a `boss_cap_containment` item, and test cleanup.
The project owner removed the repair limit for this change before the third repair. This decision does not reopen the initial stopped exact candidate.

`CCLCCR-SUCCESSOR-Q04` stays `BACKLOG` for the canonical owner of `tracktemplate/adapters/freecad/chair_reference_preview.py`.
In the `Part.makeBox` test, `view.fitAll()` can make the other `App.Document` active.
That change does not occur in the test with a copy of `XO-001` and items in `selection` and `preselection`.
The shared product software stays the same. The actual `XO-001` tests change `selection` and `preselection`. Those changes give the necessary FAIL results.

The `XO-001` input stays the same and stays a permanent regression test.
These results show how the software calculates component positions for work with curves that a person supplies after this change.
Different alignment inputs and output changes during edits must have a new project owner decision and tests before the software changes.

`physical_fit` stays `NOT_PROVED`. This change sets no numerical tolerance for physical fit.
The previous C10 limitations, `key_direction_sign` of `0` and limitations recorded with `fixing_angle_frame` stay the same. `Q-PAIR-002` stays `BACKLOG`.

Local evidence is in `tmp/check-end-successor/`, with `native-02/`, `gui-02/`, `source-freeze-03.json` and the `quality-review-04` records.
The source references include Templot 556b `math_unit.pas:17766–17790,26696–26820,30140–30369,31602–31824` and `heave_chairs.pas:1363–1400`.
The source check records the remaining source references and hashes. The conditions in [PROVENANCE.md](../PROVENANCE.md) and [LICENSING_BOUNDARIES.md](../LICENSING_BOUNDARIES.md) stay the same.

`project_status` stays `reference-only`. `intended_uses` stays `["private-development"]`.
This result gives no acceptance for persistence, production, export behaviour, product performance or phase exits.
This result gives no positive rights claim.

Phase 9B stays Open at 3/6. Exits 9B-1, 9B-3 and 9B-6 stay Pending.
More work on LMS chairs is not permitted until after Phase 11.

## P chair positions after a radius change — 2026-10-25

This Level 2 change supplies evidence for part of Exit 9B-3 with the conditions in [D-P9-018](#lms-chair-record-and-templot-development-panel).
It also supplies evidence for the PR-16 checks after input changes.

The new [FreeCAD test](../../tests/freecad_validate_phase9b_p_curvature_recalculation.py) changes `CurveRadius` from 600 to 900 mm and back through the FreeCAD display.
It uses `Generate` with `Replace`, makes `XO-001` again, applies B4 and uses `analyse_entity_chair_positions`.
The 14 inputs in `SOURCE_OPTIONS` stay the same. These inputs include `toe_chainage_a` and `minimum_requested_radius` of 600 mm.

The accepted software calculates `toe_chainage_b` and examines `minimum_resulting_radius`.
This sequence uses the specified operations. It gives no acceptance for automatic changes to related objects after input changes.

The [source check](../../tests/p_curvature_source_oracle.py) independently calculates chair positions from `points` in `rail_records` and `centre` in `timber_records`.
It gets only source identities from the results of `analyse_entity_chair_positions`. It does not get positions or directions from those results.

The check examines each pair of adjacent points in `rail_records`. It uses `gauge_face_points` and `outer_face_points` to calculate the directions.
This check examines the accepted `rail_records` data. It does not examine the software that calculates those data or show physical fit.
The [test in standalone Python](../../tests/validate_phase9b_p_curvature_recalculation.py) examines calculated data with known results and inputs with an invalid state. It rejects incorrect results that keep previous positions or directions.

The test in standalone Python gives PASS results for nine tests. Three checks correctly reject results that stay the same, previous positions and previous directions.
The previous tests for P chair positions and crossovers in standalone Python also give PASS results.

The FreeCAD test gives PASS results without the display in `native-02` and with the display in `gui-02`.
The two tests use the qualified host profile `linux-x86_64-flatpak-freecad-1.1.4-py3.13.15-qt6.11.2-coin4.0.10`. Each test gives the specified sentinel and process exit status 0.

For each input, the test makes 28 P assemblies with 22 components for each assembly. The tests compare all 616 component results for each input.
The two inputs with `CurveRadius` of 600 mm have 355 source positions. The input with `CurveRadius` of 900 mm has 354.

All 28 P identities stay the same. All 28 positions and directions change at 900 mm.
The test compares each result with its current source data. It also compares the `returned-600` component results with the permanent `reference-600` input.

The previous numerical tolerances stay the same. This change adds no numerical tolerance for physical fit.
The largest difference between `returned-600` and `reference-600` component positions is less than 1.84e-12 mm. The previous limit for dimensions is 1e-7 mm.

The `32 * sys.float_info.epsilon` limit applies only to directions calculated from the same source data.
The test independently records the difference between `returned-600` and `reference-600` source directions. It does not apply that limit across different source data.

The tests examine `Undo/Redo`, source data, other documents, object identities, selection and all 24 objects that `LAYER_NAMES` identifies.
The changed input also gives a PASS result for the test that changes the source during `create_private_catalogue_p_preview` and makes `transaction_rollback` necessary.
The previous objects from `preview_private_catalogue_p_crossover_chairs` stay the same after `Generate`. The source check rejects their removed `XO-001` source.

The tests use `App.closeDocument` for all documents that they make. The test with the display removes its temporary `user.cfg` file and puts the display back to its previous condition.
An independent reviewer examined the source, tests, complete `native-02` and `gui-02` results, and all 408 source hashes with their input data.
The reviewer also examined the `reference-600` and `returned-600` displays, all eight changed `chair-closeup.png` files, and the radius input display. The independent review gives a PASS result.

The test without the display uses copies of files from the display sequence. SHA-256 values identify those files.
The test uses `analyse_entity_chair_positions` again after `App.openDocument` opens each changed copy. It makes sure that `rail_records`, `timber_records`, inputs and B4 results stay the same.

The `native-01` FAIL result shows small changes in positions after `App.openDocument`. Those changes cause the accepted source check to reject previous results from `analyse_entity_chair_positions`.
The `gui-01` FAIL result shows that the previous validator makes 355 positions necessary.
One repair changes only the new test. It uses `analyse_entity_chair_positions` again after `shutil.copy2` and `App.openDocument`, and supplies 355 or 354 to the previous validator.
The test does all nine previous checks with an invalid state.

The initial tests, FAIL results and diagnostics stay the same. The test repair changes no product source or source check.

The initial `XO-001` file stays the same and stays a permanent regression test.
The software for the previous 203 assemblies and source identities stays the same. The 48 `confirmed-no-separate-chair` items and other `excluded_positions` stay the same.
The full `preview_private_catalogue_crossover_chairs` command continues to make its previous source necessary. These results do not admit other inputs to that command.

Local evidence is in `tmp/p-curvature-recalculation/`. It includes `source-freeze-03.json`, `native-02/`, `gui-02/`, `runtime-summary-01.json` and `independent-staff-review-final-02.json`.
The initial FAIL results, diagnostic FAIL results and their failure classifications from independent review stay in that directory.
The conditions in [PROVENANCE.md](../PROVENANCE.md) and [LICENSING_BOUNDARIES.md](../LICENSING_BOUNDARIES.md) stay the same.

`physical_fit` stays `NOT_PROVED`. `project_status` stays `reference-only`. `intended_uses` stays `["private-development"]`.
This result gives no acceptance for persistence, production, export behaviour, product performance or phase exits. It gives no positive rights claim.

Phase 9B stays Open at 3/6. Exits 9B-1, 9B-3 and 9B-6 stay Pending.
More work on LMS chairs is not permitted until after Phase 11.

## Automatic changes to P chair positions after a radius change — 2026-10-26

This Level 2 change supplies evidence for part of Exit 9B-3 with the authority in [D-P9-018](#lms-chair-record-and-templot-development-panel).
It also supplies evidence for the PR-16 checks after input changes.

The [new adapter](../../tracktemplate/compatibility/crossover_dependent_recalculation.py) keeps the input values and identifiers for `XO-001` when `Generate` with `Replace` changes `CurveRadius` in the canonical state.
The operator does not have to make the crossover again or manually apply B4, `create_crossover_host_integration` and `analyse_entity_chair_positions`.
The adapter uses the same functions. It keeps the initial `run_macro` function.

This change is permitted only for the radius of one `XO-001` in `SET-001` that meets the specified conditions.
The adapter examines the source before replacement. It rejects source data that do not meet its conditions before removal.
It keeps the same optional route properties and crossover edit metadata, with the same values.

For `MODE_MATCH_SPACINGS`, the input values stay the same. The calculated `entry_transition_length` and `exit_transition_length` values can change.
The `track_configs` values read from the document must be equal to the values that `_store` keeps.

The adapter calculates B4 and chair positions during the same `Generate` operation.
It also uses `create_crossover_host_integration` again when the integration is active.
It makes `ProductionSchedule` and `MaterialLengthReport` from the source data after integration, before `commitTransaction` completes that operation.
One full `Undo` gives the previous exact state. `Redo` gives the new exact state.
The private preview command is still necessary to make catalogue chairs with FreeCAD `Part` geometry.

The [standalone test](../../tests/validate_phase9b_p_dependent_recalculation.py) and eleven related regression tests give PASS results.
The new tests first show removal of `XO-001` and subsequent defects. The failure classes for these defects are in the local evidence.
The same commands and test checks then give PASS results with the repaired source.

The [FreeCAD test](../../tests/freecad_validate_phase9b_p_dependent_recalculation.py) operates the same `Generate` command at 600, 900 and 600 mm.
The test uses the qualified host profile `linux-x86_64-flatpak-freecad-1.1.4-py3.13.15-qt6.11.2-coin4.0.10`.

The full test gives PASS results without the display in `native-06` and with the display in `gui-05`.
The two processes complete execution with exit status 0 and give the specified success sentinel. All 412 source paths and SHA-256 values stay the same.
The test closes all documents that it makes. The test with the display removes its temporary `user.cfg` file and sets the display power to its previous condition.

The `native-05` test completes its checks and gives its success sentinel. Its outer process stops with exit status 143.
The FreeCAD process exit status is unknown. This process evidence does not give a full PASS result.
The validator does the full test again without source changes to get the necessary process evidence.

Each input has 28 P assemblies with 22 components for each assembly.
The two tests compare all 616 components for each input with the same source check and the frozen manual results from PR #211.
All 28 identities stay the same. All 28 positions and directions change at 900 mm.
The counts of source positions stay 355, 354 and 355.

The largest component difference between the second 600 mm result and the initial result is less than 1.74e-12 mm.
The previous dimension limit stays 1e-7 mm. The test records differences between directions from different source data independently.
The source check and its numerical tolerances stay the same.

The two tests give PASS results for full `Undo/Redo`, cancellation and regeneration with the same inputs. The nine checks with invalid source data also give PASS results.

The two tests also give PASS results for full recovery after errors from B4, `create_crossover_host_integration`, `analyse_entity_chair_positions` and the table functions. These functions write data before the errors.

The tables use the source data after integration. The previous private previews stay the same. The preview command rejects their changed source.

An independent reviewer examined all changed source and tests, the complete results and their source hashes.
The reviewer also examined the initial and second 600 mm displays, all eight views at 900 mm and the two radius input displays.
The independent review gives a PASS result. It has no open findings for the source or tests in this bounded scope.

The initial tests with FAIL results and their failure classes stay in `tmp/p-dependent-recalculation/`.
The `native-03` and `gui-03` checks give FAIL results because the `Free` flag changes when the test reads the calculated group shapes in a different sequence.
The source inspection by the independent reviewer identifies this flag as a calculated software condition, not geometry.
All other bytes from `exportBrepToString` stay the same for each of these groups.

The repaired test reads each calculated group shape in a specified sequence. Then it compares full document snapshots with the same checks.
It does not remove fields or add numerical tolerances. Other checks must reject changed marker geometry and group membership.

The `native-04` and `gui-04` checks give FAIL results at the test of the minimum radius.
The minimum input changes the selected connector. The sum of two previous results, divided by two, does not prove that an input is invalid.
The repair uses `lower-preview-pass-complete-fail` from the [accepted source contract](../contracts/phase1-crossover-feasibility.json).

That input has a toe position of 500 mm and a minimum radius of 600 mm.
The other test input gives PASS results for B4, integration and the source check for all 28 P positions at 900 mm.
The `Generate` operation at 600 mm rejects that input. It gives the previous exact state for the full document.

For each of the four rejected radius results, the difference from the accepted contract is less than its previous limit of 1e-6 mm.
That limit does not prove physical fit. The test also rejects replacement when `UndoMode` is `0`.

The same `XO-001` input stays a permanent regression test.
The software for the accepted 203 assemblies, 48 shared supports and source identities stays the same.
The full `preview_private_catalogue_crossover_chairs` command keeps its previous source conditions.
The previous CCL/CCR candidate stays stopped, with no repairs available from its previous limit of two repairs. Its evidence with FAIL results and frozen history stay the same.
The conditions in [PROVENANCE.md](../PROVENANCE.md) and [LICENSING_BOUNDARIES.md](../LICENSING_BOUNDARIES.md) stay the same.

Local evidence is in `tmp/p-dependent-recalculation/`.
It includes `source-freeze-05.json`, `native-06/`, `gui-05/`, their process records and `independent-staff-review-05-final.json`.

`physical_fit` stays `NOT_PROVED`. `project_status` stays `reference-only`. `intended_uses` stays `["private-development"]`.
This result gives no acceptance for other inputs, persistence, production, export behaviour, product performance or phase exits.
It gives no positive rights claim.

Phase 9B stays Open at 3/6. Exits 9B-1, 9B-3 and 9B-6 stay Pending.
More work on LMS chairs is not permitted until after Phase 11.

## More S1, S1J and L1 chairs for XO-001 — 2026-10-26

This Level 2 result supplies evidence for part of Exit 9B-3 with authority from [D-P9-018](#lms-chair-record-and-templot-development-panel).

The optional `include_single_rail=True` argument adds 34 assemblies to the private `XO-001` crossover view.
These assemblies are 16 L1 chairs, 14 S1 chairs and four S1J chairs.
The full view has 237 assemblies and 4,889 components. It shows 305 of the 355 source positions.
The [source adapter](../../tracktemplate/compatibility/chair_single_rail_placement.py) uses the previous catalogue geometry and preview lifecycle.

The default command behaviour stays the same. The command makes exact geometry only when the caller starts the preview.

The source adapter calculates the new component positions from the frozen Templot 556b source conditions and nominal timber stations.
The four outer stock-rail positions at X9-F use the source joint override for S1J.
The [component module](../../tracktemplate/domain/single_rail_placement.py) calculates the position and direction of each fixing that the source identifies.
The module does not make new catalogue geometry or change its dimensions or shape.
The tests do not compare the global angles of Templot fixings or Templot's random export behaviour.

The previous 203 assemblies, 48 shared supports and all canonical identities stay the same.
The canonical analytical exclusions and 124 deferred assignment flags also stay the same.
The view does not show 50 positions: 40 crossing-rail positions and ten exit or envelope positions.
More evidence is necessary for their source contexts or segment mappings. Catalogue family labels do not supply sufficient evidence.

At the switch heel, the source conditions select L1 for ten previous S1 assignments at S13, T1 and T2.
This result preserves those ten assignments in the previous 203 assemblies. The owner's decision makes this preservation necessary.
The ten differences stay necessary work for Exit 9B-3. These differences are not sufficient evidence of a physical-fit failure or a geometry defect.
This result is not sufficient evidence of full agreement with Templot family assignments.

The [standalone tests](../../tests/validate_phase9b_catalogue_single_rail.py) first give RED evidence for the missing behaviour.
The 12 tests and the related regression tests then give PASS results.
The tests compare components for the two travel directions, signed host curvature, source boundaries and invalid inputs.
The independent source check reads the frozen Pascal code and the native components that the catalogue keeps. It does not use product placement functions.

The [FreeCAD test](../../tests/freecad_validate_phase9b_catalogue_single_rail.py) uses the qualified host profile `linux-x86_64-flatpak-freecad-1.1.4-py3.13.15-qt6.11.2-coin4.0.10`.
The full test gives PASS results without the display in `native-01` and with the display in `gui-02`.
Each process completes execution with exit status 0 and gives the specified success sentinel.
All 416 source paths and 94 input bindings stay the same. Each test removes all documents that it makes from the FreeCAD session.
The GUI test also removes its temporary profile and sets the display power to its previous condition.

The two tests compare all 4,215 previous components and all 674 new components.
The largest new component difference is less than 5.09e-13 mm.
The previous numerical limits stay the same. These limits are not sufficient evidence of physical fit.
The two tests give PASS results for full `Undo/Redo`. They also validate recovery after errors that the tests cause for each of the three added families.

The GUI test also gives PASS results for selection and visibility checks on all 536 layers.
An independent reviewer examines all 34 closeups and the full overview from the GUI test. The visual inspection gives a PASS result.
The hashes of the 68 images from the GUI test agree with `gui-02/image-manifest.json`.
The images are not sufficient evidence of physical fit.

The independent review of source, tests and evidence gives `PASS_WITH_FINDING`, with no open blocker for this bounded change.
The ten previous family differences stay necessary work before Exit 9B-3.

Local evidence is in `tmp/single-rail-coverage/`.
It includes `source-freeze-01.json`, `remaining-50-01.json`, `accepted-heel-family-limitation-01.json` and `independent-staff-review-01-final.json`.
The initial RED results, classified test-fixture correction and interruption of the first GUI run stay in that directory.

`physical_fit` stays `NOT_PROVED`. `project_status` stays `reference-only`. `intended_uses` stays `["private-development"]`.
The [provenance](../PROVENANCE.md) and [licensing boundaries](../LICENSING_BOUNDARIES.md) stay the same.

This result gives no acceptance for other host inputs, physical fit, persistence, production, export behaviour, performance or phase exits.
The frozen `XO-001` regression stays the same. The stopped CCL/CCR candidate and its repair history stay the same at the `2/2` limit.
Phase 9B stays Open at 3/6. More work on LMS chairs is not permitted until after Phase 11.

## Validation before large FreeCAD tests — 2026-10-27

This Level 2 workflow change supplies the procedure for [Issue #218](https://github.com/Richard-Gnitnub/tracktemplate/issues/218).
It is part of the work for Issue #213 and Exit 9B-3.
The [validation instructions](../VALIDATION.md#validation-harness-readiness) contain the necessary checks.
The change-validation skill supplies the procedure. This change adds no policy owner or skill.

The [standalone tests](../../tests/validate_harness_readiness.py) give PASS results for 12 checks.
The checks include `__main__`, the filename without `.py`, missing input names and incorrect input values for `_near_frame`.
They also include files not in the permitted directory.
The test sequence rejects inputs with an invalid state before its subsequent test starts.
The 39 launcher tests and the tests of the test sequence also give PASS results.

The [small FreeCAD fixture](../../tests/freecad_validate_harness_readiness.py) gives a PASS result through the launcher.
The fixture uses small test inputs and does not read the Templot source archive.
It uses the qualified host profile `linux-x86_64-flatpak-freecad-1.1.4-py3.13.15-qt6.11.2-coin4.0.10`.
FreeCAD supplies the filename without `.py` as `__name__`.

The fixture uses the previous `_near_frame` function for one correct input and seven inputs with an invalid state.
It rejects all seven incorrect inputs.
The fixture also does checks of one correct file and three incorrect file conditions.
The process returns exit status 0 and the necessary success sentinel.
No process that the test started is active.

Local evidence is in `tmp/issue218/`. It includes `native-qualification-01/`, `source-independent-review-01.json` and `result-independent-review-01.json`.
Independent reviews of the source and the bounded FreeCAD result give PASS results.
The evidence for previous FAIL results and the recovery material stay preserved.

This result does not validate the 702 new XO-001 checks that use `_near_frame` or the complete 261-assembly candidate.
This work does not continue any XO-001 native test or GUI test.
The `2/2` repair limit stays the same. No more repair is permitted.

This result gives no acceptance for physical fit, production, product performance or phase exits.
It changes no rights state.
Phase 9B stays Open at 3/6. More work on LMS chairs is not permitted until after Phase 11.

## P chair component `PJAW` — 2026-10-28

This Level 2 change supplies evidence for part of Exit 9B-3 with the conditions in [D-P9-018](#lms-chair-record-and-templot-development-panel).

The [software](../../tracktemplate/application/chair_research.py) uses 13 lengths and `rail_fish_ratio` from a `ChairDefinition` to make the `PJAW` component for the source condition `loose_pin=False`.
The result contains two separate `Solid` shapes with `part_id` values of `spacer` and `body`.
The result has `face_count = 23` and `length_basis = "full-size"`.
The inputs have `reference-only` status. The output stays in private-development status.

The [geometry test](../../tests/validate_phase9b_chair_p_outer_jaw_geometry.py) and the [package test](../../tests/validate_phase9b_chair_p_outer_jaw.py) give PASS results.
The tests compare all 21 records in `faces` from the previous Templot 556b source data.
The [FreeCAD test](../../tests/freecad_validate_phase9b_chair_p_outer_jaw.py) gives a PASS result with the qualified host profile.
The result contains `"native_tests": 1`, `"skips": 0` and `"negative_controls": 11`.
All tests and controls give PASS results.

The previous controls for the FreeCAD process stay active. Cleanup gives a PASS result.
The test creates no `App.Document`. This change has no GUI test result.
Independent reviews of the source, tests and FreeCAD results give PASS results.
The evidence stays in `tmp/p-chair-outer-jaw/`.

The result does not include the complete P chair or chair positions.
PR #221, the preserved XO-001 candidate and previous evidence with a FAIL result stay unchanged.
The previous `2/2` repair limit permits no more repairs.

This result gives no acceptance for physical fit, persistence, production, export behaviour, product performance or phase exits.
It changes no rights state.
Phase 9B stays Open at 3/6. D-P9-018 does not permit more work on LMS chairs until after Phase 11.

## Assembly of P chair components — 2026-10-29

This Level 2 change supplies evidence for part of Exit 9B-3 with the conditions in [D-P9-018](#lms-chair-record-and-templot-development-panel).

The [software](../../tracktemplate/application/chair_research.py) makes one assembly from three components in one `ChairDefinition`.
The software that constructs each component stays the same.
The result contains four `Solid` shapes: `base-plinth`, `rail-seat`, `outer-jaw:spacer` and `outer-jaw:body`.

Each dimension that two components use must have the same value in the two components.
The source condition is `base.chair_inner_length_mm == seat.table_centre_from_gauge_face_mm + table_centre_from_inner_end_mm`.
The inputs have `reference-only` status. The output stays in private-development status.

The [test for standalone Python](../../tests/validate_phase9b_chair_p_assembly.py) gives a PASS result for all seven tests. It ignores no test.
The previous `S1`, `S1J`, `L1`, `PSEAT` and `PJAW` tests also give PASS results.

The [FreeCAD test](../../tests/freecad_validate_phase9b_chair_p_assembly.py) gives a PASS result for its one test. It ignores no test.
It does checks of all four shapes and 14 interfaces from the source.
It also gives PASS results for 11 checks of invalid states.
The maximum difference from the source values is `5.7e-14 mm`.
Independent reviews of the source, tests and FreeCAD results give PASS results.

The test makes no `App.Document`. This change has no GUI test result.
The previous controls for the FreeCAD process stay active. Cleanup gives a PASS result.
The evidence stays in `tmp/p-chair-structural-assembly/`. It includes the previous results with FAIL and their failure classifications.

The result includes no other chair components or chair positions. This assembly is not a complete P chair.
PR #221, the preserved XO-001 candidate and the previous `2/2` repair limit stay the same.

This result gives no acceptance for physical fit, production, product performance or phase exits.
It changes no rights state.
Phase 9B stays `Open` at 3/6. More work on LMS chairs is not permitted until after Phase 11.

## L1 selection at S13, T1 and T2 — 2026-10-28

This Level 2 result supplies evidence for chair selection and part of Exit 9B-3.
The owner authorises a change to ten previous S1 selections: four at S13, four at T1 and two at T2.
This instruction supersedes the [previous instruction](#more-s1-s1j-and-l1-chairs-for-xo-001--2026-10-26) for these ten selections only.

The optional `correct_heel_l1=True` input selects L1 through `preview_private_catalogue_crossover_chairs` for `XO-001` in private research use.
The [source adapter](../../tracktemplate/compatibility/chair_single_rail_placement.py) uses the previous L1 shapes and software that calculates component positions.
With `correct_heel_l1=False`, the command operation and canonical records from the source stay the same.
Each changed chair selection keeps its stable identity and records S1 in `original_family`.

The selection keeps 237 assemblies. The other 227 assemblies stay the same.
The `existing_shared_support_count` value stays 48.
These numbers are software results, not new FreeCAD test results.

The [Python tests](../../tests/validate_phase9b_catalogue_heel_l1.py) first give RED results for the missing behaviour.
They then give PASS results without FreeCAD.
The tests do a check of the Templot 556b source identity and its selection conditions for all ten selections.
They compare 350 sets of component position and direction data for the ten positions on seven alignment inputs, with the two travel directions.
The inputs use a straight alignment and left and right curves with radii of 600 mm, 900 mm and 1,800 mm.
The tests use independently calculated component positions.

Previous regression tests for component positions and four adapter tests also give PASS results without FreeCAD.
The adapter tests do a check of assembly identities and `model_sha256`. They also make sure that the adapter rejects invalid input values.
The independent review gives `PASS_WITH_FINDING` for the source, tests and preservation evidence.
FreeCAD checks of shapes and document operations, and `real-GUI` evidence, stay necessary before exit acceptance.

Local evidence is in `tmp/heel-l1-successor/`.
The initial RED results, correction to the new fixture and its failure classification stay preserved there.
No accepted test changes. The software that supplies values to accepted tests and all numerical tolerances stay the same.

No FreeCAD or `real-GUI` test ran for this result.
These tests do not validate shapes in FreeCAD, physical fit or the complete result from `preview_private_catalogue_crossover_chairs`.
The frozen 261-assembly candidate `bf41a7dd` and previous regression test evidence stay the same.

The [technical provenance](../PROVENANCE.md) and [licensing conditions](../LICENSING_BOUNDARIES.md) stay the same.
This result gives no production or phase exit acceptance. It gives no positive rights claim.

No repair is available from the previous `2/2` limit. Phase 9B stays Open at 3/6. More work on LMS chairs stays stopped.

## R2 exit chairs for XO-001 — 2026-10-29

This Level 2 change supplies more construction and placement evidence for Exit 9B-3.
The optional `include_r2_exit=True` argument adds four S1 assemblies to the private `XO-001` preview.
The positions are the `vee point rail` and `vee splice rail` at R2 on each turnout.
The optional operation needs the previous single-rail supplement. The initial value of `include_r2_exit` is `False`.
The operation accepts `correct_heel_l1=True` and `correct_heel_l1=False`.

The [source adapter](../../tracktemplate/compatibility/chair_single_rail_placement.py) uses the current S1 geometry and component placements.
Frozen Templot 556b source identifies R2 as a continued crossing position, not the source's named `R` return-track context.
The source station is between the rail ends. Its clearance selects S1. The station is not in the interval that selects a joint chair.
The four canonical identities, initial source records and deferred assignment flags stay the same.

The [standalone tests](../../tests/validate_phase9b_catalogue_r2_exit.py) give RED results before the product change and PASS results after the product change.
They compare the new body and fixing positions for the two travel directions and seven straight or signed-curvature conditions.
They also check source limits, invalid inputs, checks after source changes, the optional argument and previous behaviour.

The standalone tests count 241 assemblies, with 68 more components. The 48 shared supports stay the same.
This count is not a complete native preview result. It does not admit more host geometry.

Previous native and GUI evidence applies to the same S1 geometry, component transformations and preview recovery.
It does not supply four new R2 native executions. No FreeCAD, GUI or full-XO test ran for this change.
Local source, RED, regression and review evidence is in `tmp/r2-exit-coverage/`.

This exit group does not include four R1 positions and two E001 positions. This change does not include the 40 crossing positions.
The frozen 261-assembly candidate and all previous evidence with FAIL results stay the same.

The current validation tools, geometry builders, numerical tolerances and accepted tests stay the same.
This result gives no acceptance for physical fit, rights, production, performance or phase exit.
The [provenance](../PROVENANCE.md) and [licensing conditions](../LICENSING_BOUNDARIES.md) stay the same.

Phase 9B stays Open at 3/6. The previous `2/2` allowance stays consumed. LMS development stays stopped.

## R1 chairs on XO-001 — 2026-10-29

This Level 2 result supplies evidence for four more chairs and part of Exit 9B-3.
The owner authorises these four R1 positions for output in `private-development` status.
The optional `include_r1_exit=True` input adds two L1 chairs on the splice rails and two S1J chairs on the point rails.
The operation is possible only with `include_single_rail=True`. The initial value of `include_r1_exit` is `False`.
The `include_r2_exit` and `correct_heel_l1` inputs keep their previous behaviour.

The [source adapter](../../tracktemplate/compatibility/chair_single_rail_placement.py) uses the current chair shapes and calculates component positions.
Frozen Templot 556b source identifies R1 as a continued crossing position.
The joint rule first selects S1J. The subsequent clearance rule changes only the splice rail to L1.
All four positions are between the rail ends. The four canonical identities and their source records stay the same.

The [standalone tests](../../tests/validate_phase9b_catalogue_r1_exit.py) give RED results before the product change and PASS results after the product change.
The 12 tests check source identity, family selection, source limits, invalid inputs and previous behaviour.
They compare the `origin_mm`, `x_axis` and `y_axis` data for each body and every `fixing_frames` entry.
The tests use the two travel directions and seven conditions: a straight alignment and curves with radii of `±600 mm`, `±900 mm` and `±1800 mm`.
With `include_r2_exit=True`, the standalone tests count 245 assemblies. The 48 shared supports stay the same.

Previous FreeCAD and GUI evidence applies to the same chair shapes and component positions and directions.
It also gives evidence for the same `Undo`, `Redo` and `rollback` operations.
It supplies no new FreeCAD test result for the four R1 positions.
No person or tool did a FreeCAD, GUI or full-XO test for this change.
Local source evidence, RED results, regression test results and review evidence are in `tmp/r1-exit-coverage/`.
The evidence keeps the initial test error, its failure classification and the fixture correction.

This change does not include two E001 positions and 40 crossing positions.
The frozen 261-assembly candidate and all previous evidence with FAIL results stay the same.
This result gives no acceptance for physical fit, rights, production, performance or phase exit.
The [provenance](../PROVENANCE.md) and [licensing conditions](../LICENSING_BOUNDARIES.md) stay the same.

Phase 9B stays Open at 3/6. No repair is available from the previous `2/2` allowance. LMS development stays stopped.

## E001 rail ends outside the timber on XO-001 — 2026-10-29

This Level 2 result supplies source evidence for two more positions for Exit 9B-3.
The optional `classify_e001_exclusions=True` input identifies two rail ends outside the E001 timber in a preview with `private-development` status.
The initial value is `False`. Previous operations and their results stay the same with `classify_e001_exclusions=False`.

E001 is a timber for several tracks. It is not the `E` exit timber in Templot 556b.
Independent source checks show that the point and splice rails stop before the timber outline.
The existing `0.2 mm` distance limit in the chair analysis includes these rail ends as possible chair positions.
This limit stays the same.

The [source adapter](../../tracktemplate/compatibility/chair_catalogue_placement.py) examines every rail segment against the timber outline before it reports why these positions have no assembly.
The operation stops if a rail touches or goes across the outline, source records are incorrect, or the evidence changes.
The adapter does not extend a rail or select a chair family for these positions.

The [standalone tests](../../tests/validate_phase9b_catalogue_e001_exclusions.py) give RED results before implementation and PASS results after implementation.
All 11 tests and the relevant placement regression tests give PASS results.
The checks of the preserved source data also give PASS results for both E001 positions.

With all existing chair placement inputs set to `True`, the preview keeps 245 assemblies and 48 shared supports.
The `unrepresented_source_position_count` stays at 42. Two of these positions now have source evidence for their `excluded_positions` entries.
The other 40 crossing positions stay unresolved and outside this result.

Canonical identities, source assignments, original exclusions and the preview title stay the same.

Previous FreeCAD and GUI evidence applies to the same chair shapes, placement and document operations.
No person or tool did a FreeCAD, GUI or full-XO test for this change.
These checks give no result for physical fit.
Local source and test evidence, preservation audits and review evidence are in `tmp/e001-exclusions/`.

The frozen 261-assembly candidate and all previous evidence with FAIL results stay the same.
The [provenance](../PROVENANCE.md), [licensing conditions](../LICENSING_BOUNDARIES.md) and all acceptance conditions stay the same.
Phase 9B stays Open at 3/6. No repair is available from the previous `2/2` allowance. LMS development stays stopped.

## ZY chairs at X1-Z and X2-Y on XO-001 — 2026-10-29

This Level 2 result supplies evidence for part of Exit 9B-3.
The optional `crossing_zy_contexts_path` input adds four ZY assemblies for eight source positions on XO-001.
The initial input is `None`. With `None`, previous operations and their results stay the same.
For the new operation, `include_single_rail=True` and source data for `RH-X1-Z` and `RH-X2-Y` are necessary.

The [source adapter](../../tracktemplate/compatibility/chair_crossing_zy_placement.py) validates those data.
It uses the two previous `.FCStd` files, each with 33 components.
The four new assemblies add 132 components. Templot 556b is the source.
The X1-Z code `21/ZY` and X2-Y code `22/XN` stay the same.

The [tests with standalone Python](../../tests/validate_phase9b_catalogue_crossing_zy.py) give `RED` results before this change and PASS results after this change.
The [adapter tests](../../tests/validate_phase9b_catalogue_crossing_zy_adapter.py) examine the optional input, assembly groups, previous product behaviour and checks after source changes.
The 16 new tests and related regression tests give PASS results.
Source checks compare the data for the four assemblies and eight source positions with the preserved source.

With all previous inputs, the adapter tests give these results:

| Data | Result |
| --- | ---: |
| `placement_count` | 249 |
| `represented_source_position_count` | 321 |
| `existing_shared_support_count` | 48 |
| `source_paired_crossing_support_count` | 4 |
| `finite_source_exclusion_count` | 2 |
| `unresolved_source_position_count` | 32 |

The results for the two E001 positions stay the same. This change adds no assembly at the other 32 positions.

Previous FreeCAD tests give evidence for the two `.FCStd` files.
No new test used FreeCAD or its display.
The previous evidence supplies no new visual result for the four assemblies.
Local source checks, `RED` results, failure classifications and results from regression tests are in `tmp/zy-crossing/`.
The independent reviews are in the same directory.

The frozen exact candidate with 261 assemblies and its files stay the same.
The previous evidence with FAIL results also stays the same. This result gives no new acceptance.
The conditions in [PROVENANCE.md](../PROVENANCE.md) and [LICENSING_BOUNDARIES.md](../LICENSING_BOUNDARIES.md) stay the same.

[Phase 9B](../PROJECT_PLAN.md#phase-9a-and-9b-exit-conditions) stays `Open` at 3/6.
No repair is available from the previous limit of `2/2`. LMS work stays stopped.

## AA/CD/DD/EF chairs on XO-001 — 2026-10-29

This Level 2 result supplies evidence for part of Exit 9B-3.
The optional `crossing_pair_contexts_path` input adds eight assemblies for 16 source positions on XO-001.
The initial input is `None`. With `None`, previous operations and their results stay the same.
`include_single_rail=True` is necessary for the new operation. The ZY input is optional.

The [source adapter](../../tracktemplate/compatibility/chair_crossing_pair_placement.py) validates the data for `RH-X4-A`, `RH-X6-C`, `RH-X7-D` and `RH-X8-E`.
It uses four previous `.FCStd` files. In that sequence, the files contain 42, 27, 33 and 33 components.
The eight assemblies add 270 components. Templot 556b is the source.
All previous identities and codes stay the same.

The [tests with standalone Python](../../tests/validate_phase9b_catalogue_crossing_pairs.py) give `RED` results before this change and PASS results after this change.
The [adapter tests](../../tests/validate_phase9b_catalogue_crossing_pairs_adapter.py) examine previous product behaviour, assembly groups, optional inputs and checks after source changes.
All 16 new tests and 145 related regression tests give PASS results.
`actual-source-comparison.py` independently compares 56 numbers from the eight assemblies and 180 numbers from component positions.
It gives a PASS result.
The tests do not construct new chair components.

With all previous inputs, which include ZY, the adapter tests give these results:

| Data | Result |
| --- | ---: |
| `placement_count` | 257 |
| `represented_source_position_count` | 337 |
| `existing_shared_support_count` | 48 |
| `source_paired_crossing_support_count` | 12 |
| `finite_source_exclusion_count` | 2 |
| `unresolved_source_position_count` | 16 |

The previous 249 assemblies and the two E001 results stay the same.
The 16 XA/BB source positions have no new assembly.

Previous FreeCAD tests give evidence for the four files. No new test uses FreeCAD or its display.
The previous evidence supplies no new visual result for the eight assemblies.
Local source checks, `RED` results, failure classifications, test results and independent reviews are in `tmp/paired-crossing/`.

The previous exact candidate with 261 assemblies and its files stay the same.
The previous evidence with FAIL results also stays the same. This result gives no new acceptance.
The conditions in [PROVENANCE.md](../PROVENANCE.md) and [LICENSING_BOUNDARIES.md](../LICENSING_BOUNDARIES.md) stay the same.

[Phase 9B](../PROJECT_PLAN.md#phase-9a-and-9b-exit-conditions) stays `Open` at 3/6.
No repair is available from the previous limit of `2/2`. LMS work stays stopped.

## XA/BB chairs on XO-001 — 2026-10-29

This Level 2 result supplies evidence for part of Exit 9B-3.
The optional `crossing_split_contexts_path` input adds four XA/BB assemblies for 12 source positions.
The initial input is `None`. With `None`, previous operations and their results stay the same.
`include_single_rail=True` is necessary. The ZY and AA/CD/DD/EF inputs are optional.

The [source adapter](../../tracktemplate/compatibility/chair_crossing_pair_placement.py) uses the previous `RH-X3-X` and `RH-X5-B` files.
The XA file has 33 components. The BB file has 43 components.
The four assemblies add 152 components. Templot 556b is the source.

The previous 257 assemblies, identities and codes stay the same.
The `existing_shared_support_count` value stays 48.

With all previous inputs, the [adapter tests](../../tests/validate_phase9b_catalogue_crossing_splits_adapter.py) give these results:

| Data | Result |
| --- | ---: |
| `placement_count` | 261 |
| `represented_source_position_count` | 349 |
| `existing_shared_support_count` | 48 |
| `source_paired_crossing_support_count` | 20 |
| `finite_source_exclusion_count` | 2 |
| `unresolved_source_position_count` | 4 |

Four XN source positions at X3-X have no assembly. The source has no evidence for their use with XA.
The two E001 results stay the same. This change adds no chair component without source evidence.

The [tests with standalone Python](../../tests/validate_phase9b_catalogue_crossing_splits.py) give a `RED` result before the product change.
All 14 new tests and 161 related regression tests give PASS results. The `skips` value is `0`.

An independent reviewer uses `actual-source-comparison.py` to compare 28 numbers from the four assemblies and 108 numbers from component positions.
It gives a PASS result. Its maximum difference is `1.14e-13 mm`. This result supplies no evidence for physical fit.
The 126 previous files and their hashes stay the same.

Previous FreeCAD tests supply evidence for the two files. No new test uses FreeCAD or its display.
Local evidence and independent reviews are in `tmp/xa-bb-crossing/`.
The previous exact candidate with 261 assemblies and its evidence with FAIL results stay the same.
The conditions in [PROVENANCE.md](../PROVENANCE.md) and [LICENSING_BOUNDARIES.md](../LICENSING_BOUNDARIES.md) stay the same.

[Phase 9B](../PROJECT_PLAN.md#phase-9a-and-9b-exit-conditions) stays `Open` at 3/6. This result gives no new acceptance.
No repair is available from the previous limit of `2/2`. LMS work stays stopped.

## Source evidence for four XO-001 positions — 2026-10-29

This Level 2 result supplies evidence for part of Exit 9B-3.
The `classify_knuckle_exclusions` input supplies source evidence for four previous `22/XN` positions at X3-X.
Its initial value is `False`. With `False`, previous operations and results stay the same.
For `True`, the `crossing_split_contexts_path` input and its previous conditions are necessary.

The Templot 556b source with the previous source identity selects one XA assembly for each of `XO-001:A:X3-X` and `XO-001:B:X3-X`.
It selects no XN assembly there.
B15 makes four positions at the ends of parts with different names: `main-side wing knuckle` and `turnout-side wing knuckle`.
The `strictly_inside_actual_timber_outline` value is `true` for each end. Thus, the E001 method is not applicable.
The [new software](../../tracktemplate/compatibility/chair_crossing_endpoint_exclusions.py) examines the source identities and exact connections between these parts.

This change makes no new assembly or component. The 261 assemblies and all previous identities, codes and positions stay the same.
With all previous inputs, the results are:

| Data | Result |
| --- | ---: |
| `analysis_position_count` | 355 |
| `represented_source_position_count` | 349 |
| `unrepresented_source_position_count` | 6 |
| `finite_source_exclusion_count` | 2 |
| `source_endpoint_exclusion_count` | 4 |
| `unresolved_source_position_count` | 0 |
| `existing_shared_support_count` | 48 |

The four new results give no evidence that XA holds the parts at those ends.
The two E001 results stay in a different group. Their values stay the same. This result supplies no evidence for physical fit.

The [new tests](../../tests/validate_phase9b_catalogue_crossing_endpoints.py) give a `RED` result before the product change.
All ten new tests and 175 related regression tests give PASS results. The `skips` value is `0`.
The independent review gives PASS results for all four positions and 12 exact connections.
Three tests show that the software rejects changes to the previous source inputs. The 126 previous files and their hashes stay the same.

Local evidence and independent reviews are in `tmp/knuckle-exclusions/`.
This result uses evidence from previous FreeCAD tests. No new test uses FreeCAD or its display.
The previous exact candidate and all previous evidence with FAIL results stay the same.
The conditions in [PROVENANCE.md](../PROVENANCE.md) and [LICENSING_BOUNDARIES.md](../LICENSING_BOUNDARIES.md) stay the same.

[Phase 9B](../PROJECT_PLAN.md#phase-9a-and-9b-exit-conditions) stays `Open` at 3/6. This result gives no new acceptance.
No repair is available from the previous limit of `2/2`. LMS work stays stopped.

## Manual FreeCAD workflow for Issue #230 — 2026-10-29

This Level 2 work supplies test software for Issue #230 and part of Exit 9B-3.
The [manual workflow](../../.github/workflows/native-geometry-pilot.yml) uses the [Phase 6 test](../../tests/freecad_validate_phase6_transition_exact_geometry.py).
It adds no chair component or software to calculate railway data. The `assert` checks stay the same.
The [validation instructions](../VALIDATION.md#manual-freecad-test-on-github) own the limits and conditions for its use.

The [new tests](../../tests/validate_hosted_native_geometry.py) examine the launcher and workflow without FreeCAD.
Test outputs and independent reviews are in `tmp/issue230/`.
No test in this cycle starts FreeCAD or the workflow on GitHub.
Installation, process controls and the FreeCAD result on GitHub have no new evidence.

The project owner's decision is necessary before a merge. A test must have authority from the project owner in a different decision.
This change gives no acceptance for FreeCAD tests, display behaviour, physical fit, production or a phase exit.
It gives no positive rights claim.
The XO-001 candidate and all evidence with FAIL results stay the same.

[Phase 9B](../PROJECT_PLAN.md#phase-9a-and-9b-exit-conditions) stays `Open` at 3/6.
No repair is available from the previous limit of `2/2`. LMS work stays stopped.

## L1 chairs after changes to canonical state — 2026-10-30

This Level 2 result supplies evidence for part of Exit 9B-3.
The new `preview_private_catalogue_heel_l1_chairs` command calculates positions from canonical state for the ten L1 chairs at S13, T1 and T2.
It uses the previous chair component shapes, stable identities and methods to put components in position.
The `XO-001.FCStd` reference and the initial operation of the complete crossover command stay the same.
The command makes chair component shapes only when a caller uses it.
The complete crossover command has the same input limits as before this change.

The seven source and test files have the same bytes as the files in commit `155cbb0353ca59a144df697197d8a4a68a91beef`.
The [`readiness` test](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/41114880113) and [`native` test](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/41116286780) give PASS results.
Independent result reviews give PASS results.
The `Generate` operation changes the alignment radius through 600 mm, 900 mm and 600 mm.
The caller does not make the crossover again.

The `source_frame_comparisons` value is `150` for all ten identities.
The `component_comparisons` value is `138` for two chairs at the three radii: `S13-A rail 1` and `S13-B rail 3`.
These chairs supply a sample of the ten chairs.
The `successful_preview_component_placements` value is `690` for three operations.
The `rolled_back_component_placements` value is `230` before removal, with a `total_materialised_component_placements` value of `920`.

Checks of `stale_source_rejected`, `wrong_frame_rejections`, `preview_undo_redo` and `late_verification_rollback` give PASS results.
The sentinel and cleanup checks give PASS results. The `skips` value is `0`.

The tests used FreeCAD without its display.
This supplies evidence for `native_portion` in `L1-QUALIFICATION-001`. The `gui_portion` stays `OPEN`.
Evidence from the FreeCAD display is necessary for alignment, the groups in the display, selection and the active view in this L1 operation.
Previous FreeCAD display evidence for `P` chairs applies to the methods that both commands use.
It does not supply evidence for this L1 operation in the FreeCAD display.

The exact candidate for XO-001 and all previous evidence with FAIL results stay the same.
No repair is available from the previous `2/2` limit.
This result gives no acceptance for the complete crossover operation, physical fit, product performance, production or phase exit.
It gives no positive rights claim.
[Phase 9B](../PROJECT_PLAN.md#phase-9a-and-9b-exit-conditions) stays `Open` at 3/6. LMS work stays stopped.

The [evidence](https://github.com/Richard-Gnitnub/tracktemplate/releases/download/validation-l1-current-source-b53cc4e/l1-native-41116286780-reviewed-evidence.tar) contains the test results and independent reviews.
Its SHA-256 is `6061358800717ce6d1b3f460ea369a3cadfc0d3602aaaf69b434098a662a8f04`.

## Prepared L1 test for the FreeCAD display — 2026-10-31

This Level 2 work prepares one test for `L1-QUALIFICATION-001` and part of Exit 9B-3.
The [workflow](../../.github/workflows/l1-gui-validation.yml) uses the [test](../../tests/hosted_l1_gui_suite.py) through the [launcher](../../tools/hosted_l1_gui_validation.py).
Its `readiness` and `gui` steps use the same test. Each step must do its one test.

The `readiness` step opens a source file copy with the same hash as the source file. It does not construct chairs.
The `gui` step changes the radius through 600 mm, 900 mm and 600 mm for all ten L1 chairs.
It does checks of the `Generate` operation, component positions, selection and the FreeCAD display.

All 96 tests with standalone Python give PASS results. Checks of the Python source structure and Ruff checks give PASS results.
The quality review and security/recovery review give a PASS result independently for the prepared test.
The product source, ten inputs, previous exact candidate and previous evidence stay the same.
This work did not operate FreeCAD or do a display test.
The `gui_portion` of `L1-QUALIFICATION-001` stays `OPEN`.

The project owner authorises the two steps and their limits. The owner authorises test evidence that all persons can read.
The owner will merge the reviewed pull request. Recovery must give a PASS result before the first step.
Independent review must give a PASS result for `readiness` before the `gui` step starts.
Independent review of the result and `.png` files is also necessary for the second step.

The [validation policy](../VALIDATION.md#validation-execution-location) owns the conditions for the tests.
This project authority does not let the tests operate again or operate locally. It does not increase the repair limit.

Results for the prepared test, input hashes and independent reviews are in `tmp/l1-gui-preparation/`.
This work gives no acceptance for physical fit, a positive rights claim, production, product performance or phase exit.
No repair is available from the previous `2/2` limit.
[Phase 9B](../PROJECT_PLAN.md#phase-9a-and-9b-exit-conditions) stays `Open` at 3/6. LMS work stays stopped.

## Chair display correction after `view.fitAll()` — 2026-11-01

This Level 2 correction supplies evidence for `L1-QUALIFICATION-001` and part of Exit 9B-3.
The [diagnostic on GitHub](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/41304566238) gives a FAIL result at 600 mm.
The other `App.Document` for the test is active when the product examines the new `App.Document` for the chair display.
The test stops before the 900 mm test. The cause of the previous FAIL result at 900 mm stays unknown.

Independent review classifies the FAIL result at 600 mm as `implementation-defect`. Cleanup gives a PASS result.

The `_materialise_preview` method that the callers use makes its new `App.Document` active again after `view.fitAll()`.
It keeps all checks of `App.Document` identity, the `App.listDocuments()` result, `selection` and `preselection`.
The shapes and positions of the chair components stay the same. Operation without the FreeCAD display also stays the same.
Regression tests in standalone Python give PASS results for `App.setActiveDocument()`, rejected `selection`, `preselection` and `App.listDocuments()` changes, and `abortTransaction()`.
These tests do not supply evidence from the FreeCAD display.

The launcher on GitHub uses only the reviewed bytes of the corrected product file.
All other frozen product files, the initial test for the FreeCAD display, its inputs and all limits for the test stay the same.
New `readiness` evidence and independent review are necessary before that test operates again.
The `gui_portion` stays `OPEN`.

Evidence and independent reviews are in `tmp/l1-preview-activation/`.
The project owner authorises repair, review and merge for this task.
The evidence preserves the previous FAIL results and the use of the full `2/2` repair limit.
The project owner authorises more repairs for this task.

This correction gives no acceptance for physical fit, production, product performance or phase exit.
It gives no positive rights claim.
[Phase 9B](../PROJECT_PLAN.md#phase-9a-and-9b-exit-conditions) stays `Open` at 3/6. LMS work stays stopped.

## L1 chair display test on GitHub — 2026-11-01

This Level 2 result supplies the missing FreeCAD display evidence for `L1-QUALIFICATION-001` and part of Exit 9B-3.
The [`readiness` test](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/41308881938) and [complete display test](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/41309891401) give PASS results.
Independent review gives PASS results for both tests.
The initial display test, its ten inputs and all limits for the test stay the same.

The display test uses ten L1 chairs at 600 mm, 900 mm and 600 mm.
It completes three `Generate` operations, with `body_frame_comparisons=30`, `layer_visibility_selection_checks=75` and `successful_preview_component_placements=690`.
It completes one test with `skips=0` and gives the success sentinel.
An independent reviewer visually examines all 12 chair `.png` files and three `radius-input.png` files.
Checks of `App.Document` conditions, selection, `preselection`, input hashes and cleanup give PASS results.

Independent review gives `L1-LIFECYCLE-ACTIVE-01` the result `VERIFIED_REPAIRED_FOR_BOUNDED_L1_WORKFLOW`.
The display test supplies the missing evidence for `L1-ACTIVATION-RUNTIME`. The `L1-QUALIFICATION-001.gui_portion` has a PASS result.

The initial workflow for `L1-GUI-41298217983-POSTCONDITION` now gives a PASS result after the reviewed repair.
The cause of that previous FAIL result stays unknown. The evidence preserves the previous FAIL result.
These results do not prove correct operation for other callers or different times between operations.

The recorded test time is 1,150.38 seconds. The measured `memory_peak_bytes` value for FreeCAD is `2010689536`.
The `accounting` value is `sampled-lower-bound`: actual maximum values and final totals can be more than the measured values.
Cleanup gives a PASS result for FreeCAD, the display and the temporary input files.

For the host, each `total` value for `some` and `full` in `/proc/pressure/memory` increases by 1 µs.
The related totals for FreeCAD and the display stay at `0`.
The `local_pressure_guard_qualification` value stays `False`. This result gives no acceptance for product performance.

The evidence and independent reviews are in `tmp/l1-preview-activation/gui-41309891401/`.
Checks of independent preservation and recovery give PASS results for all 192 result files.
The evidence preserves the use of the full previous `2/2` repair limit. The project owner authorises more repairs for this task.

This result gives no acceptance for physical fit, production or phase exit. It gives no positive rights claim.
[Phase 9B](../PROJECT_PLAN.md#phase-9a-and-9b-exit-conditions) stays `Open` at 3/6. LMS work stays stopped.

## CC chairs on TO-001 — 2026-11-01

This Level 2 change supplies more evidence for Exit 9B-3.
The [source adapter](../../tracktemplate/compatibility/chair_turnout_check_placement.py) adds a different display of three CC assemblies on the specified `TO-001` turnout (`Left-hand`).
The display keeps private-development status. The selected source identities are `X2-Y`, `X3-X` and `X4-A`.
Each assembly holds the parts with source names `main-side stock rail` and `main-side check rail`.

The preserved Templot 556b software selects the CC type for parallel parts at these six source positions.
Each assembly has the same 33 chair components. The software turns and moves all components together, with the 16 components that attach the assembly.
The source record has `source_rail_code` equal to 1, and the software does not turn the parts as it does for `Right-hand`.
The chair shapes stay the same. The software that reads chair files, makes shapes and keeps the previous display condition stays the same.

The [tests without FreeCAD](../../tests/validate_phase9b_turnout_central_cc.py) gave `RED` before the product change and `PASS` after it.
All 14 tests give `PASS` results. They check the six source identities, component positions and directions, incorrect inputs, source changes and the API.
Seven related groups of regression tests give `PASS` results.

An agent who did not change the product froze source results before the candidate check.
The agent compared all 99 component positions and 4,746 source points with those results.
The maximum difference is `1.2710574864626038e-13 mm`. The test calculates this difference. It is not a tolerance for physical fit.

The agent also checked 2,604 source points from the complete `raw_requests` records. All six tests of incorrect results gave the required failures.
The checks use preserved chair files and three points on the alignment calculated from preserved data for `X2-Y`, `X3-X` and `X4-A`.
The checks do not use a FreeCAD document. The result supplies no evidence that FreeCAD makes or shows these assemblies correctly.

Previous FreeCAD and display evidence is applicable to the CC shapes and the software that moves them and keeps the previous display condition.
The project did no new FreeCAD, display or complete `XO-001` test for this change. New FreeCAD and display evidence for these three assemblies is not available.
Source, test and review evidence is in `tmp/to001-chair-placement/`.

The 168 source identities, `chair_code_label` values and initial `analytical_only` records stay the same.
The previous 59 S1/S1J and 14 P positions stay the same. The new route shows six more positions with three assemblies.
These routes include 79 positions. They do not make one complete turnout display.

Of the other 89 positions, 24 have `chair_code_label` equal to `""` and 65 are outside these routes.
The 65 positions include ten with codes `1P/2P` or `3P-11P`, seven with `L1` and seven with `CC`.
The other 41 positions have codes `AA`, `AB`, `BB/BC`, `CD`, `EF`, `XA`, `XN` and `ZY`.
Their number of assemblies needs source evidence.

The [provenance](../PROVENANCE.md) and [licensing conditions](../LICENSING_BOUNDARIES.md) stay the same.
This result gives no acceptance for physical fit, production, product performance or phase exit. It gives no third-party permission.
Phase 9B stays Open at 3/6. The previous `2/2` limit is fully used. LMS work stays stopped.

## Seven more chair assemblies on TO-001 — 2026-11-01

This Level 2 change supplies more evidence for Exit 9B-3.
The [source adapter](../../tracktemplate/compatibility/chair_turnout_single_rail_placement.py) supplies seven more chair assemblies with private-development status for the specified `TO-001` source (`Left-hand`).
The selected identities are `S13`, `T1` and `T2`, with `source_rail_code` equal to `2` or `4`, and `T14`, with that value equal to `2`.

The preserved Templot 556b source selects six `L1` assemblies and one `S1` assembly.
The `S1` assembly is at `T2`, with `source_rail_code` equal to `4`. Its initial `chair_code_label` stays `L1`.
The software uses 155 chair components from the preserved files again. It changes their positions and directions, but their shapes stay the same.
The source calculates positions and directions for each component that attaches an assembly.

The three new groups of [tests without FreeCAD](../../tests/validate_phase9b_turnout_single_rail.py) give PASS results after the initial FAIL results.
They examine identities in the source, source selection, positions, directions, incorrect inputs and the software that keeps the previous display condition.
Related regression tests give PASS results.
The source check uses the preserved 168-position data and the product software that reads and validates chair files.
A different tool calculates the positions from source data and compares all 155 component positions. These checks give no tolerance for physical fit.

Previous FreeCAD and display evidence is applicable to the chair shapes and the software that moves them and keeps the previous display condition.
The implementing agent did no new FreeCAD, display or full `XO-001` test for this change. FreeCAD and display evidence for these seven assemblies stays necessary before Exit 9B-3 acceptance.
The source evidence, test results with PASS or FAIL status, and independent review are in `tmp/to001-single-rail/`.

The previous 59 `S1`/`S1J` positions, 14 `P` positions and three `CC` assemblies stay the same.
The routes include 86 of the 168 source positions after this change. They do not make one full turnout display.
Of the other 82 positions, 24 have `chair_code_label` equal to `""` and these routes do not include the other 58.
The source selects `L1` for five `S1` positions: `S13` and `T1` with `source_rail_code` equal to `1` or `3`, and `T2` with `source_rail_code` equal to `3`.
This change does not correct these five `S1` selections.

The conditions in [PROVENANCE.md](../PROVENANCE.md) and [LICENSING_BOUNDARIES.md](../LICENSING_BOUNDARIES.md) stay the same.
This result gives no acceptance for physical fit, production, product performance or phase exit. It gives no third-party permission.
Phase 9B stays Open at 3/6. The frozen history for `2/2` stays the same. LMS work stays stopped.

## Five L1 corrections on TO-001 — 2026-11-01

This Level 2 change corrects five chair displays for Exit 9B-3. The output keeps its private-development status.
The source selects `L1` at `S13` and `T1` with `source_rail_code` equal to `1` or `3`, and at `T2` with that value equal to `3`.
The [turnout command](../../tracktemplate/compatibility/chair_turnout_single_rail_placement.py) uses 115 preserved L1 components at these five positions.
The chair shapes stay the same. The turnout and crossover commands use the same software to calculate positions from source data.

The workflow's S1 and S1/S1J commands do not select these five S1 displays before `_recover_positions` operates.
The S1 command selects 49 assemblies. The S1/S1J command selects 49 S1 and five S1J assemblies.
The `preview_private_catalogue_turnout_single_rail_chairs` command selects eleven L1 and one S1 assembly. The previous seven `SingleRailPlacement` values stay the same.

The initial source data and `plan` stay the same. The `T2` diagnostic stays `gauge normal is not perpendicular to the local rail tangent`.
The functions `preview_s1_reference_chairs` and `preview_s1_s1j_reference_chairs` keep their previous behaviour when the caller supplies no `source_selection_filter`.
The workflow commands always supply `exclude_turnout_heel_l1`.

The tests give FAIL results before the changes and PASS results after them.
The independent check compares five `SingleRailPlacement` values, twenty `fixing_frames` values and all 115 replacement components with preserved source evidence.
It compares 4,865 points from preserved `*.Shape.brp` files and 4,680 points from source output.
The maximum difference is `1.6077746776921858e-13 mm`. This value is not a tolerance for physical fit.

The independent check uses the workflow commands with test software for the `document` and `_host` inputs. It preserves all 168 source data items.

Previous FreeCAD and display evidence applies to the preserved shapes and the software that keeps the previous display condition.
The implementing agent did no new FreeCAD, display or full `XO-001` test for this change. FreeCAD and display evidence for these TO-001 positions stays necessary before Exit 9B-3 acceptance.
The source evidence, test results with PASS or FAIL status, and independent reviews are in `tmp/to001-heel-l1/`.

The routes still include 86 of 168 positions. The five L1 corrections add no positions.
Of the remaining 82 positions, 24 have `chair_code_label` equal to `""` and 58 have other values.

The [provenance](../PROVENANCE.md) and [licensing conditions](../LICENSING_BOUNDARIES.md) stay the same.
This result gives no acceptance for physical fit, production, product performance or phase exit. It gives no third-party permission.
Phase 9B stays Open at 3/6. The frozen history for `2/2` stays the same. LMS work stays stopped.

<a id="rea-bc-scope-panel"></a>

## D-P9-019 REA B and C turnout scope — 2026-11-01

**Owner decision:** Include all REA B and C turnout sizes in Phase 9B.
Complete this work before Phase 10. This Level 3 decision changes programme
scope and work sequence. It accepts no new railway behaviour or phase exit.
Phase 9B stays Open at 3/6.

**Exact owner instruction:**

> Add all REA B and C turnout sizes to the current Phase 9B scope, for completion before Phase 10. Record this owner decision through the existing Level 3 process. Define the combination and qualification matrix from source evidence; record evidence gaps explicitly.
>
> Finish the current C10 correction, preserve its baseline, then extend the shared turnout/crossover engine before completing the remaining chair coverage.
>
> I authorise merge after independent review and unlimited evidence-led non-documentation repair cycles within this scope. Preserve documentation limits, GitHub heavy validation, the LMS pause and production boundaries.
>
> Only seek my decision if further Level 3 authority is required.

**Scope and sequence:** Keep the current `regular` crossing and `auto-fit`
entry settings. Use the existing gauge, scale, rail profile, handing, travel
directions and supported host geometry. This decision adds no other crossing
form or mixed-size crossover. It does not extend admission of host geometry.

[PR #253](https://github.com/Richard-Gnitnub/tracktemplate/pull/253) corrects
five C10 `TO-001` positions from S1 to L1. Its reviewed head is
`be10d23006d647f3194020b861284d27df44e179`; its merge commit is
`7166baefb5e723ccaec6b885277dceb4a9dbe890`. The necessary CI checks gave PASS results for the
reviewed head and merge commit: [run 41346789746](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/41346789746)
and [run 41347942543](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/41347942543).
All 165 validators gave PASS results in each run.

The `main` worktree is clean. Its local branch and branch on GitHub are equal.
Independent review verified recovery and the preserved baseline.
The correction preserves 86 represented positions out of 168. Exact TO
native/GUI qualification stays necessary before Exit 9B-3.

Keep the fixed C10 `TO-001` and `XO-001` cases as permanent regression tests.
First, connect both live consumers to one shared calculation path with equal
C10 results. Then add specified B/C inputs through that path before the
remaining chair work. Preserve the frozen B14/B15 references and previous
native and GUI evidence.

### First shared-engine change

The first change moves the exact C10 dimension calculation into
`tracktemplate/domain/turnout.py`. The existing transition session connects
both live turnout and crossover consumers to this function. All twelve direct
callers use that shared result. The public API, stored data and size admission
stay unchanged. B14 and B15 stay unchanged comparison references.

The evidence records a test with a FAIL result before implementation. The
standalone test compares 85 input cases with both frozen references. All 170
comparisons give PASS results: 46 value cases and 39 error cases per reference.
Each value case compares all 88 ordered fields, types and exact float values.
The test also examines conversion order, diagnostic text and the function AST.

Routing checks give PASS results for twelve callers, 36 refusal cases, eight
session and rollback cases, and two cases with a wrapped crossover solver.
Six paths from the actual source show use of the shared calculation before
construction. Five existing turnout, crossover and routing suites give PASS
results. Ruff, Python parsing and the diff check give PASS results.
The agents started no FreeCAD or GUI process.

The agents classified and corrected two test-fixture defects. They preserved
the initial FAIL results. No product repair followed the first change.
Independent quality review found no blocker. Independent source review found
no difference.

Existing C10 native and GUI evidence stays applicable to this exact change.
This evidence gives no validation result for the five corrected TO chairs or
any new B/C size.

The current-register check preserves the exact owner decision, 32 combinations
and seven continuous regions. Independent review found a check that did not
examine all continuous regions. The correction preserves all source limitations.
Eight negative controls reject false qualification or a missing invalid-input
region. All nineteen negative controls give PASS results in the independent
follow-up review. Previous FAIL results and their failure-classification
supplements stay preserved.

### Source combinations and necessary evidence

Templot 556b selects the REA B and C switches independently of the crossing
ratio. Let `n` be its dimensionless `RAM` ratio in `1:n`.
The crossing angle is `atan(1/n)` radians. Other ratios are permitted in the source.
The menu is not a full list of sizes.

This table shows all 32 combinations from the sixteen crossing menu values.
`Common` identifies the nine quick-set combinations. Every row is **Pending**
for the expanded scope. This scope includes the new C10 obligations.
Existing bounded C10 evidence keeps its previous scope and results.

| Crossing ratio | REA B | REA C |
| --- | --- | --- |
| `1:4` | Pending | Pending |
| `1:4.5` | Pending | Pending |
| `1:4.75` | Pending | Pending |
| `1:5` | Pending | Pending |
| `1:5.25` | Pending | Pending |
| `1:5.5` | Common; Pending | Pending |
| `1:5.75` | Pending | Pending |
| `1:6` | Common; Pending | Pending |
| `1:6.25` | Pending | Pending |
| `1:6.5` | Common; Pending | Pending |
| `1:7` | Common; Pending | Pending |
| `1:7.5` | Common; Pending | Pending |
| `1:8` | Common; Pending | Common; Pending |
| `1:9` | Pending | Common; Pending |
| `1:10` | Pending | Common; Pending |
| `1:12` | Pending | Pending |

The `OTHER` input accepts ratios outside this table. Quarter-unit steps are
optional. Numerical input acceptance does not show that a railway layout is usable.
The inspected entry paths have a lower limit of `0.5` and no specified finite
upper ratio limit. Calculation errors and source gaps stay separate
limits.

| Continuous region or input | Source finding and necessary result |
| --- | --- |
| `n < 0.5`, invalid or non-finite input | Reject invalid input. Preserve clear diagnostics. |
| `0.5 <= n < 1.5` | The source does not execute the usual switch, closure and crossing timber loops. Full automatic chair placement has no source evidence. |
| `1.5 <= n < 4` | The source says that prototype timber information is missing for very short crossings. Custom timber and check-rail work can be necessary. |
| `4 <= n < H` | Compare each applicable calculation branch and its railway outputs. `H` is the selected switch's heel-angle ratio. |
| `n = H` | The source has a separate straight-closure branch. Compare the source condition and values on both sides. |
| `n > H` | The source gives a warning about a negative turnout-road radius and unlikely practical use. No evidence shows usable standard REA placement. |
| `n >= 20.125` | The source describes its default vee extension as improvised. This source gap also affects part of the C positive-radius region. |

The last row overlaps the heel-angle regions. The source-derived values of
`H` are approximately `18.417941404843` for B and `22.70237204880366` for C.
Use the source calculations and conditions for comparisons. Do not use these
rounded values. Keep unsupported regions visible. Resolve each source gap or
get a separate owner disposition before a full B/C claim or Phase 10.
A scope disposition does not supply missing geometry or engineering evidence.

| Calculation boundary | Necessary comparison |
| --- | --- |
| B/C switch data | B has six slide, two block-slide and two block-heel positions per side. C has seven, two and three. Compare the source counts, dimensions and selection conditions. |
| Switch timbers | Compare B `S1–S11` then `T1`, and C `S1–S13` then `T1`. Derive closure timbers and identities from the source. |
| Vee and wing timber counts | Compare each interval and boundary at `3.875`, `6.875`, `10.125`, `15.125` and `20.125`. |
| Check-rail working length | Preserve the different conditions `n <= 5.99`, `5.99 < n < 12.01` and `n >= 12.01`. |
| Wing and check extensions, crossing seats | Compare the condition at `10.01`. Keep it separate from the wing-chair count condition at `10`. |
| Timber angle | Examine applicable source conditions at `5.99` and `6.99`. These do not accept socket fit or a production mode. |
| Closure radius | Compare short entry, the source radius cap, straight closure and the negative-radius warning. The cap depends on the source profile. |

All new evidence duties below are **Pending**. Use previous evidence again only
when its full source context and tested behaviour are equivalent.

| Evidence boundary | Necessary coverage |
| --- | --- |
| Source and railway calculations | Both switches, all menu combinations, other ratios and both sides of each source boundary. Compare rails, timbers, joints, identities and chair selections independently. |
| Placement | Compare anchors, angles, crops, shears and indexed fixings. Preserve the distinction between positions, shared supports and assemblies. Empty source labels do not show shared supports. |
| Host geometry | Both existing hands and travel directions, straight and supported signed curvature, representative radii and applicable minimum-radius conditions. Preserve the different TO/XO radius contracts. |
| Canonical changes | Connect each size input to stored data and currentness checks. Compare change-back, regeneration, invalid-input refusal, rollback, Undo/Redo and save/reopen. |
| Exact geometry and GUI | Use equivalent component evidence again. Use representative native and GUI evidence from GitHub for each different new behaviour through existing validation methods. |
| Independent review | Derive expected results from preserved source or separate equations. The software that supplies expected results must not use the product's selection or placement functions. |

### Safety/risk panel and conditions

Richard is the panel chair and supplies the decision. `/root` is the change owner.
`/root/to001_heel_source` supplies the independent source assessment.
`/root/to001_heel_domain` supplies the architecture assessment and makes
the first shared-engine change.
`/root/to001_heel_quality` examines risks and source claims independently.
The challenger wrote no B/C implementation or canonical prose.

The agents are in the same team and workspace. This is not external
organisational independence.

The recommendation is **Proceed with bounded conditions**. There is no
unresolved dissent to this record of the bounded scope. Source applicability,
geometry contexts and new native/GUI coverage still have no proof. No risk closes.
No control gets a stronger effectiveness rating.

| Risk and bounded condition | Owner and deadline |
| --- | --- |
| PR-01 and QA-R03: do not use C10 evidence to make an unsupported B/C claim. Keep the full combination and evidence tables. | Railway and validation owners, before each new capability claim and before Phase 10. |
| PR-04, PR-08 and PR-21: distinguish source calculations from prototype evidence. Keep the regions with missing or improvised source information unsupported until sufficient evidence or an owner disposition exists. | Railway/source owners. The project owner decides any authority change, before affected admission or completion. |
| PR-10, PR-16, PR-17 and PR-18: use one shared engine and explicit canonical inputs. Preserve identities, old C10 documents, currentness and recovery. | Architecture, API and FreeCAD object-model owners, before each input or consumer change. |
| PR-06, PR-07 and PR-09: preserve source, package and output restrictions. Accept no rights, physical fit, rail interface, tolerance or production package through this scope decision. | Licensing/provenance owners and project owner, continuously and before any clearance claim. |
| PR-13, PR-15 and QA-R04: preserve checkpoints, failed evidence and resource controls. Keep heavy validation on GitHub. Use existing methods and representative evidence. | Recovery and Change Validation owners, before each live proof. |
| PR-12, PR-20 and PR-22: record scope once through the existing Level 3 owners. Complete the finite documentation lifecycle. | Change owner and Technical Author Lead, before controlled-baseline acceptance. |

The [risk register](risks.json) keeps all 24 risk duties. The
[validation owner](../VALIDATION.md), [testing policy](../TESTING_POLICY.md)
and [recovery owner](../RECOVERY_AND_BACKUP.md) continue to control execution.
This decision authorises merges after independent review and PASS results
from the necessary checks for the exact revision. Unlimited evidence-led
repairs apply only to non-documentation work in this scope. Documentation
limits and the historical consumed `2/2` allowance stay recorded. Neither is
reset.

### Evidence identities and acceptance limits

The assessments used `main` `817f9e3460a92006c7632a37635eca78212db8eb` and the
frozen C10 candidate. The agents started no FreeCAD or GUI process.
The source archive is `t5_files_556b_06_feb_2025.zip`, SHA-256
`2faddc9c1bc0ab3a60553f8a9ab14b9e04d7a14608f3404259cbf262f7309cf3`.
Member names below use the archive prefix `T556B_ZIPPED_FOR_UPLOAD/`.

| Source member and controlling lines | SHA-256 |
| --- | --- |
| `switch_select.pas:1749–1858`: B/C definitions | `0412d14ee0b3a7dc223031438bdd93d21aa08d629d1e987089dd9241c10f4ffb` |
| `pad_unit.pas:8718–8792,20911–20930,25362–25375`: ratios and switch selection | `c5c05b9406de434a81946fd68d8179f8f6b27fd004c8fae36977932194887fbb` |
| `math_unit.pas:3034–3059,3281–3428,3530–3621,4878–4906,22728,22841,23251,28764–28766,31255–31283`: calculations, limits and chairs | `341c6aeeb4d3136d9f85688453dbd4e4163c8543efe6ce9362aba8c505b55a65` |
| `mint_unit.lfm:131–139`: nine common combinations | `0b460971e843fc6ad43551a3a3ffc6f4ebb368dd27287aa2145faa158c7eb0f0` |
| `xing_select.pas:103–104,136–182`: other ratios and crossing forms | `f29f6921f1e03a06a664da463a39a06212559497e2bc2b4572d26bfa7c82807a` |

These records stay ignored evidence. They do not become competing
canonical owners or public source copies.

| Evidence path under `tmp/` | SHA-256 |
| --- | --- |
| `rea-bc-scope-owner/owner-decision.json` | `744e8af23e96b22efdd83cc5c4d02fe393e41e1b13743061947bb11fd12c6a97` |
| `rea-bc-scope-source/assessment.json` | `735be8e7c62da70550c5e31f3d3292d6ab1b2a0fcb63c94eb17d4adc8960a3c1` |
| `rea-bc-scope-source/source-extracts.json` | `fcffb787674d5a5bb93b76d51f6a168c02a8947297afbd6824a433a43a13d782` |
| `rea-bc-engine-assessment/assessment.json` | `89457a02e08ac8c632d221e744eb28b7b0d90b1e90d79492c60517c494f4de0e` |
| `rea-bc-scope-risk/assessment.json` | `49e594d795a0bf4dcadb0180e93ea53f53c6cc79aff7fa02768e15d30ea18bc5` |
| `rea-bc-scope-risk/authority-sequencing-supplement.json` | `09c6b8bbcf41ad0b1bbb5aadd94ab4c6e2aea10e3f99a485b093b37441810556` |
| `rea-bc-shared-engine/domain-handover.json` | `e679356a210dd99072db6290b108a59ea0fdc8ba6f3bd04bc8865c7c47c3a7a9` |
| `rea-bc-shared-engine/engine-source-review.json` | `e5f021a94ac0188aa94a195918e7bc2974ee8b49533fb7bd58ab96adb475139c` |
| `rea-bc-shared-engine/engine-quality-review.json` | `442da27e78176dc34bead96e30c3620ac3dd9ba4cb17c5471651ca01eb4ff0ca` |
| `rea-bc-shared-engine/governance-test-review-final.json` | `bad4b9fe87cfe787ccaa7332c196dd685de1e5d64823d6cf3e67024608d2ae5d` |

The governance-budget exception applies because this task changes programme
scope through Level 3. It changes no product geometry. All six exact Phase 9B
exit criteria stay unchanged. Only Exits 9B-2, 9B-4 and 9B-5 stay
Evidenced and owner-accepted. Exits 9B-1, 9B-3 and 9B-6 stay Pending.

D-P6-008 stays Deferred — unmet. TERM-R04 stays open. Project status stays
`unknown`.

The [licensing boundary](../LICENSING_BOUNDARIES.md) and
[provenance owner](../PROVENANCE.md) keep all restrictions and existing
input/output permissions. LMS development stays paused until after Phase 11
under [D-P9-018](#lms-chair-record-and-templot-development-panel).
This decision accepts no physical fit, production, rights, performance,
release, phase exit or Phase 10 entry.


<a id="rea-bc-source-geometry"></a>

## REA B/C source data — 2026-11-01

**Level 2 result for [D-P9-019](#rea-bc-scope-panel):**
`ReaTurnoutSpecification` supplies inputs to the turnout and crossover tools.
The tools return temporary `rails` and `timbers` data. They cannot make or
change FreeCAD data.

The [source inputs](../../tracktemplate/domain/rea_turnout.py) use
`source_context = "templot-556b-rea-bh-regular-auto-fit-square-on"`,
`track_gauge_mm = 16.5`, `flangeway_mm = 1.0` and `model_scale = 76.2`.
The `source_context_flags` include `force_eq = False`. This change does not
change C10 or the TO-001/XO-001 regression tests.

All 8 [source tests](../../tests/validate_phase9b_rea_bc_source.py) give PASS
results. The tests compare product results with source values from the
independent reviewer. The 88 inputs include all 32 B/C inputs from `MENU`,
values between those inputs and values at the source limits. The tests
compare 7,480 values in `dimensions` and 2,987 items in `timbers`.
They also compare 1,163 values for 6 specified items in `rails`.

All 6 [tests of the product tools](../../tests/validate_phase9b_rea_bc_consumers.py)
give PASS results. These tests examine the turnout and crossover results,
the minimum radius and inputs with an invalid state. They also show that
`CrossoverPreflightAdapter._checked_result` gives `ValueError` for the
temporary data. The tests identify their conditions.
Independent review and quality review give PASS results for this bounded
scope, with the limitations below.

The C10 test gives a PASS result with `input_cases = 85` and
`complete_observation_equalities = 170`. Python and Ruff checks give PASS
results.

Each B/C turnout from [D-P9-019](#rea-bc-scope-panel) keeps status `Pending`.
This result has no test evidence from FreeCAD or `FreeCADGui`. Persistence
of the B/C inputs and changes to those inputs have no validation evidence.
These [source diagnostics](../../tracktemplate/domain/rea_turnout.py)
in `source_gaps` stay:

- `Exit sleeper stations and the rail-length profile are not yet qualified; no R1/R2 source stations are supplied.`
- `The 60-inch module extension is an inherited product envelope, not source-derived exit sleeper evidence.`
- `Chair placement and native/GUI construction remain unqualified for this explicit source specification.`

The tools keep `crossing_suffix` empty when the source supplies no value.

Next, validate the source values identified in `source_gaps[0]` and
persistence of the B/C inputs. Then complete the corrected TO-001 tests in
FreeCAD and `FreeCADGui`. Complete the remaining chair validation. Use the
same product tools and validation.

Phase 9B stays `Open` at 3/6. This result gives no acceptance for physical
fit, production, product performance, release or a phase exit. The rights
state does not change. LMS work stays stopped until after Phase 11.
The project keeps evidence with FAIL results and the repair evidence.

<a id="rea-bc-stored-lifecycle"></a>

## REA B/C inputs and controls in FreeCAD — 2026-11-02

This Level 2 change supplies evidence for [D-P9-019](#rea-bc-scope-panel).
FreeCAD now keeps B/C inputs for turnouts and crossovers.
`ReaTurnoutGeometryAdapter` supplies the data for the two tools.
Each `ReaTrackworkIntent` keeps its identity, `source_specification` and
`host_names`. TrackTemplate makes the display from those inputs.
The change preserves the C10, TO-001 and XO-001 tests.

The [FreeCAD test on GitHub](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/41367654365)
at `1d710df7f0ea617e17aad32c24edc3d3a8c006fe` gives a PASS result.
The two tests completed, with `skips = 0`. They change a B8 turnout to
C9.25 and back to B8. They also examine a B8 crossover.

The tests compare source and product data. The result gives
`source_scalars = 425`, `timber_records = 165`, `rail_anchors = 70`,
`mapped_points = 23145` and `scene_lines = 319`.
The tests also include `canonical_reads`, `negative_controls`, `undo_redo`,
`no_op` and `save_reopen`. The `negative_controls` include inputs that the
tool must reject and recovery after a rejected change.
After the tests, `documents_remaining = 0`.

Independent result review gives PASS for the success sentinel, measured data
and process cleanup. The project preserves the previous FAIL result and the
reviewed fixture correction. After that repair, all initial `assert` checks
and geometry do not change.

The [controls in FreeCAD](../../tracktemplate/ui/rea_trackwork_editor.py)
include `Create`, `Edit selected` and `Rebuild display` in
`TurnoutManagerDialog`. This change follows the FreeCAD test. All 14 tests in `validate_rea_trackwork_editor.py`
and 7 tests in `validate_rea_trackwork_composition.py` give PASS results.
Independent review gives PASS for this scope.
The C10 controls and the items that
`ModularTransitionWorkflowSession._validate_binding` checks do not change.
A correction also preserves an attached display if a new
`FreeCADReaTrackworkStore` cannot complete an edit.

The controls and display have no validation evidence from `FreeCADGui` on
GitHub. The FreeCAD test does not supply that evidence.
The project has no specified authority to publish B/C display output as `PNG`
files. The proposed output contains `rails` and `timbers` from test inputs.
The test makes its initial FreeCAD data without an input `FCStd` file or
chair package.

All 32 B/C inputs from `MENU` keep status `Pending`.
The previous [source evidence](#rea-bc-source-geometry) does not change.
It gives results for its specified input ranges and limits.
The tests supply no evidence for unsupported source inputs or `source_gaps[0]`.
Evidence for chair validation and physical fit is also necessary.

Phase 9B stays `Open` at 3/6. This change gives no acceptance for production,
product performance, a phase exit or Phase 10. The rights state does not change.
LMS work stays stopped.

<a id="rea-bc-exit-display"></a>

## REA B/C source selection and display — 2026-11-02

This Level 2 result supplies evidence for [D-P9-019](#rea-bc-scope-panel).
The selected source data adds `E1` and `E2` to each turnout.
The source identity is `templot-556b-00-D0GAF-32mm-full-exit`.

The source of the 32 mm length is Templot 556b `gauge_unit.pas`, lines 1197–1207,
and `math_unit.pas`, line 2079.
The positions use `plain_track_unit.pas`, lines 602–633, and
`math_unit.pas`, lines 23009–23045 and 23595–23616.
The end positions of `E1` and `E2` use `math_unit.pas`, lines 31949–32113.
The turnout and crossover tools supply these positions.

The change preserves the previous `rails`, `timbers` and `connector` data.
The limits for the connected alignments do not change.
Without this selection, the tool keeps the data in `schema = 1`.
The selection uses `schema = 2`.
The tool rejects inputs with unknown source identities.

The [source tests](../../tests/validate_rea_exit_sleepers.py) examine 88 inputs
and 176 shapes for `E1` and `E2`.
They also examine `local_points` and `points` in 24 turnout conditions.
They examine crossover positions and inputs that the tools must reject.

The [FreeCAD test](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/41406647000)
at `e39c0ca9565644e75ea252d5fbbd2046cdf21a28` gives PASS.
The two tests give PASS, and all 23 values in `checks` are correct.
The result gives `skips = 0` and `documents_remaining = 0`.
The display correction after this test preserves the calculated data and this FreeCAD evidence.

The [`readiness` display test](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/41420670595)
and [full display test](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/41422292390)
give PASS at `dd6c9362457d509dc584ed8690dbb1db66736ac9`.
The full test gives `tests = 1`, `errors = 0`, `failures = 0` and `skips = 0`.
All 19 values in `checks` are correct.
The test gives `geometry_builds = 8` and 13 `PNG` files.
It changes a B8 turnout to C9.25 and back to B8.
It also makes a B8 crossover with the source data selected.

The checks include `actual_viewport_picks = 2`, two rejected inputs, `Label`, `Undo` and `Redo`.
They also examine persistence, `Rebuild display` and the previous display after a rejected change.
Independent review examines the initial results, all `PNG` files and process cleanup.
The result gives `documents_remaining = 0`.
No test process stays active.

The crossover display shows the full alignment.
Its ends are small in the display.
Their small dimensions are a limit on the evidence from the display.
The FreeCAD tests and checks of the display data supply the other evidence.

The time for the full display test is 63.457 seconds.
The maximum FreeCAD memory in the samples is 875.18 MiB.
The memory between samples can be higher.
These results give no acceptance for product performance.

The tests keep the 4 GiB FreeCAD memory limit and `memory.swap.max = 0`.
Before the test process starts, the available memory must be a minimum of 8 GiB.
The full display test keeps the 900-second FreeCAD limit.
It also keeps the different 256 MiB and 1000-second limits for the display.

The project owner authorises publication of these `PNG` files from test inputs on GitHub for 30 days.
Independent preservation keeps the initial results and reviews.
The evidence on GitHub does not include the owner decision items
"source archives", "private catalogues", "operator documents" and "geometry exports".
The evidence also contains no package inputs.

TrackTemplate preserves the FAIL results from `41408832010` and `41417125168`.
The first test does not have full diagnostics.
The initial error from its display test stays unknown.

The reviewed corrections preserve diagnostic output.
The `ViewProvider` does not set `DisplayMode` before FreeCAD supplies its values.
A change only to `Visibility` on a connected alignment does not remove display data.
Cleanup also uses `closeDocument` when a `ViewProvider` has no `Proxy`.
The display test keeps all its initial checks.
The frozen 2/2 canonical record does not change.

This evidence supplies the specified display results missing from the
[earlier evidence](#rea-bc-stored-lifecycle).
That frozen evidence does not change.
All 32 B/C inputs keep status `Pending` for full validation.
Validation evidence is also necessary for other source inputs, chairs and the corrected TO-001 tests.
The change preserves C10 and the previous TO-001/XO-001 evidence.

Phase 9B stays `Open` at 3/6.
LMS work stays stopped.
The rights state does not change.
These results give no acceptance for physical fit, numerical tolerances, production, a phase exit or Phase 10.

<a id="rea-b-source-line"></a>

## REA B with `source_closure_kind = "line"` — 2026-11-02

This Level 2 result supplies evidence for [D-P9-019](#rea-bc-scope-panel).
The turnout and crossover tools use the same source data when
`abs(k2 - k3) < 1e-12` gives `True`.
The source sets `tl = (th - h) * N`.
For `source_closure_kind = "line"`, the tools calculate `y = h + (x - heelx) * tan(k3)`.
The source is Templot 556b `math_unit.pas`, lines 3357–3435 and 9046–9061.
The change keeps the source condition and the previous limits used to compare values.

The [source checks](../../tests/validate_rea_straight_closure.py) examine `source_closure_kind = "line"`
and the source conditions on each side.
The [turnout and crossover checks](../../tests/validate_rea_straight_consumers.py) examine `Left`, `Right`, `Facing` and `Trailing`.
They also examine positive, zero and negative `curvature` inputs.
The tests independently compare 140 values, 180 items in `timbers` and 20 points from these source data.
The change preserves C10 and the previous TO-001/XO-001 evidence.

The [FreeCAD test](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/41441106280)
at `61dd31cf85ef1d2eac60c8b6dc2b8992d3000c18` gives PASS.
The two tests give PASS with `skips = 0`.
All 20 specified values in `checks` are correct.
The actual results give `mapped_points = 19026` and `line_rail_samples = 5115`.

The test examines four adjacent values at the source conditions.
It examines one turnout and the two turnouts in the crossover.
It changes the source data to B8 and back.
It also examines `Undo`, `Redo`, `save_reopen` and rejected changes.
C10 keeps its previous separate evidence.
This FreeCAD test does not operate on C10.

The [`readiness` display test](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/41443140794)
and [full display test](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/41445331398)
give PASS at the same commit.
The full test gives `tests = 1`, `errors = 0`, `failures = 0` and `skips = 0`.
All 21 values in `checks` are correct.
The result gives `geometry_builds = 8` and seven `PNG` files.

The test examines two changes inside the source limits and one rejected change outside them.
It also examines changes to the connected alignments, persistence, `Rebuild display`, `Label` and two actual selections in the display.
It changes the turnout to B8 and makes a separate crossover with `source_closure_kind = "line"`.
It does not change the B8 turnout back in this display test.

The previous [display evidence](#rea-bc-exit-display) supplies the applicable checks for `Undo` and `Redo`.
It also examines the previous display after a rejected change.
The new test does not do those checks again or remove the source selection.

Independent review examines the initial test results, all seven `PNG` files and process cleanup.
The crossover ends are small in these files.
The tests independently compare the end positions and supply separate evidence.
The FreeCAD and display results give `documents_remaining = 0`.
No test process stays active.

The time for the FreeCAD tests without the display is 19.999 seconds.
The time for the full display test is 27.504 seconds.
The maximum FreeCAD memory in the samples is 263.93 MiB for tests without the display and 775.57 MiB for the display test.
Memory between samples can be higher.

The time for the separate installation is 85.628 seconds.
The maximum memory in its samples is 5970112512 bytes.
Its `PSI` result is 22323 microseconds.
FreeCAD and the display give zero.
Installation has separate controls.
The FreeCAD memory limit does not apply to installation.

These measured results give no acceptance for product performance.

The tests keep the 4 GiB FreeCAD memory limit and `memory.swap.max = 0`.
Before each test process starts, the available memory must be a minimum of 8 GiB.
The full tests keep the 900-second FreeCAD limit.
The full display test also keeps the separate 256 MiB and 1000-second display limits.

The project owner authorises publication of one `readiness` `PNG` file and seven `PNG` files from the full test on GitHub for 30 days.
Independent preservation on USB keeps the initial results and reviews.
The evidence on GitHub does not include the owner decision items
"source archives", "private catalogues", "operator documents" and "geometry exports".
The evidence also contains no temporary `FCStd` documents.

TrackTemplate preserves the [failed test](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/41434703312).
Its fixture uses `_validate_binding` on an object without that method.
The [Testing Policy](../TESTING_POLICY.md) classifies this result as `fixture-or-harness-defect`.

The correction uses `routing_record`, the method for callers, and preserves all initial checks.
Two added tests examine `ModularCoreLayoutWorkflowSession` with `ModularTransitionWorkflowSession`.
They reject changes to `build_concentric_core` and `run_production_export`.
The [initial test after correction](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/41440316921) gives PASS.
The frozen 2/2 evidence does not change.

These results supply evidence for specified inputs, not all continuous input ranges.
All 32 B/C inputs from `MENU` keep status `Pending` for full validation.
Other source inputs that the tools cannot use stay `Pending`.
Evidence is necessary for the corrected TO-001 tests and remaining chair positions.

Phase 9B stays `Open` at 3/6.
LMS work stays stopped.
The rights state does not change.
These results give no acceptance for physical fit, numerical tolerances, production, a phase exit or Phase 10.

<a id="to-single-qualification-preparation-panel"></a>

## TO-001 tests — 2026-11-02

The project owner gives approval for "remote processing and public publication" of two exact inputs from `7fa2a5a`.
They are `s1_model` and `to_base_fixture`, the S1 model and the "synthetic base fixture".
The approval also includes one `readiness` image, six TO display images and specified diagnostic evidence.
GitHub keeps this evidence for 30 days.
Independent preservation keeps the initial results and reviews.
The decision record is `to001-handling-owner-decision.json`, SHA-256 `6a63891440b9c5ae6e5b814a4795485e50b9ccb321837891cded533c46c09398`.

Before GitHub receives these exact inputs, independent review must give evidence for the necessary rights state.
The review gives evidence for publication of `to_base_fixture` with its "source notices".
The S1 review result stays `UNKNOWN_PUBLICATION_BASIS / TRANSFER_HOLD`.
The S1 model and its display evidence stay in local evidence.

For publication, a compatible disposition is necessary for the source and data of all 17 S1 chair components.
These are the five `Part_*` components and twelve `SourceFixing*` components.
This review finds no "third-party ban".
The source licences and owner approval for "handling" do not resolve the remaining rights state.
The review record is `input-publication-basis-independent-review.json`, SHA-256 `e231247aec491dde85af9915d664cdde9ec6f00f07e8a87dfd256ce30e766d2f`.
The separate correction record preserves the initial review and verdict.

The prepared FreeCAD tests use the previous GitHub workflows and their controls.
Their specified TO-001 scope contains twelve chair assemblies: eleven L1 and one S1.
They use 59 sets of `origin_mm`, `x_axis` and `y_axis` values from the source.
They examine 270 chair components at their specified positions.
The test without the display compares the components and checks the previous state after a rejected change.

The display test examines `layer_count = 42`, selection in the display and the previous state after a rejected change.
It also closes the `preview` and checks the previous source state.
The initial FreeCAD test without the display, source fixture and product geometry do not change.
Tests that do not start FreeCAD examine input contracts, the sequence that starts the test, result checks and cleanup.
Their results give no evidence from FreeCAD with or without the display.

Independent review finds two fixture defects before the tests start on GitHub.
The tools must reject incorrect numbers in reports without `OverflowError`.
The display fixture must set the selection before it checks whether that selection stays the same.
The corrections keep the initial `assert` statements and results with `FAIL`.
The controls stop input movement to GitHub and these FreeCAD tests until independent review gives evidence for the necessary rights state.

The full FreeCAD test keeps its 4 GiB memory limit and 7200-second time limit.
The separate display keeps its 256 MiB memory limit and 7300-second time limit.
Before each test starts, the available memory must be a minimum of 8 GiB.
The `cpu_percent`, `tasks_max`, `memory.swap.max`, cleanup and independent review controls do not change.
The shorter limits for `readiness` do not change.

Phase 9B stays `Open` at 3/6.
LMS work stays stopped.
The previous 2/2 record and documentation limits do not change.
The prepared tests give no acceptance for physical fit, the rights state, production, a phase exit or Phase 10.

## D-P9-020 S1 publication — 2026-11-02

<a id="to-single-research-publication-panel"></a>

| Owner view | Current information |
| --- | --- |
| Current state | D-P9-020 is `Accepted` for the specified files and conditions below. Phase 9B stays `Open` at 3/6. |
| What changed | The project owner accepts the specified S1 "source accompaniment and research disposition". |
| What now works | The specified S1 publication has project authority under the recorded conditions. |
| Limitations/findings | Source classifications stay the same. The project did not do the FreeCAD tests with or without the display. |
| Owner decision | **Proceed with bounded conditions.** The owner decision below supplies this authority. |
| Next action | Publish only the specified files with their source and notices. Then complete the existing checks before the tests start on GitHub. |

This decision supplies the publication authority that the previous [TO-001 record](#to-single-qualification-preparation-panel) did not contain.
That record and its initial `TRANSFER_HOLD` evidence stay the same.
The [licensing boundary](../LICENSING_BOUNDARIES.md#phase-9a-reference-only-research) and [provenance record](../PROVENANCE.md#phase-9a-research-input-provenance) keep their authority.
This decision changes no production rule or source classification.

**Specified files:** The new source set has 21 files and 934827 bytes.
Its `MANIFEST.json` SHA-256 is `3686206f6e9b77af69fa33b61ce70ada0f992c58b7752f50fbbff4e69bef6369`.
The S1 model SHA-256 is `a3c8c99a67d9f18b0ee5668400a8bf94f9f39fa641a22da7477141b74cc120eb`.
The `to_base_fixture` SHA-256 is `0a655275f30aa75c6c5de61e99ca675a832870fe705bfa3b8b448ef38002ab8c`.
The previous decision keeps its other eight input identities, one `readiness` image, six TO display images and specified diagnostic evidence.

**Panel and evidence:** The project owner is the panel chair and gives the decision.
`/root` gives the information about the change, and `/root/to001_heel_domain` is the Technical Author Lead.
`/root/to001_heel_quality` supplies the independent rights and source review.
That reviewer wrote the previous source analysis but did not write the 21-file source set or the owner decision.
The review gives no independent acceptance of its own previous analysis.

The source review identifies a `GPL-3.0-or-later` route for the specified files, with source and notices.
It records no remaining condition that stops this bounded disposition.
After the owner decision, the independent review gives `PASS` for the specified publication scope.
This result changes `TO-PUB-001` to `RESOLVED_FOR_EXACT_OWNER_APPROVED_RESEARCH_PUBLICATION`.
The previous review and its verdict stay available.

| Due risk and condition | Owner and deadline |
| --- | --- |
| `PR-06`: Source access could stop while the S1 model stays available. Keep all source files and notices available with the model. | Change owner, before publication and while the model stays available. |
| `PR-07`: A reader could think that project conditions are licence conditions. Preserve "GPL recipient rights". The project's "research" status adds no licence limit. | Change owner and independent rights reviewer, before publication. |
| `PR-06` and `PR-07`: A reader could think that publication gives production acceptance. Keep the previous package and source classifications. Give no `project-cleared` status. | Change owner and project owner, at publication and each later use. |

The panel keeps the current `Effective (current scope)` assessments, subject to these conditions.
Both risks stay `Open`.
The panel records no unresolved dissent.
This decision gives no third-party permission and is not evidence of such permission.
All other requirements in [LICENSING_BOUNDARIES.md](../LICENSING_BOUNDARIES.md) stay the same.

**Owner question, exact record:**

> Approve publication of the reviewed S1 source accompaniment and its bounded research disposition? Exact scope: 21 files, 934,827 bytes; manifest SHA-256 3686206f6e9b77af69fa33b61ce70ada0f992c58b7752f50fbbff4e69bef6369. It contains the unchanged S1 neutral package/manifest, selected construction and fixing source, settings and GPL notices. Publish alongside S1 in Richard-Gnitnub/tracktemplate, preserving GPL recipient rights and source access while the model remains available. No other chair models, source archive or raw face dumps. Diagnostic retention stays 30 days. Existing production and phase boundaries remain unchanged. This extends only your previously approved publication scope.

**Owner answer, exact record:**

> Approve exact source accompaniment and research disposition

**Conditions and exclusions:** Publish all source files and notices with the S1 model in `Richard-Gnitnub/tracktemplate`.
Keep source access available while the model is available.
The 30-day diagnostic period does not end this source obligation.
Preserve the initial inputs, evidence with a `FAIL` result and reviews independently.
Do not publish the source archive, raw face dumps, other chair models or operator documents under this decision.

The previous test scope, resource limits, recovery, cleanup and independent review controls stay the same.
This decision gives no result from FreeCAD tests or acceptance for physical fit, production, a package, a release or a phase exit.
LMS work stays stopped.
The previous 2/2 record and documentation limits do not change.

**Proof/provenance:**

| Record | SHA-256 |
| --- | --- |
| `source-accompaniment-owner-approval.json` | `32ca5a3836ff20d569b34082b364846a654663fe63b746d5b412a81e8cb4a331` |
| `s1-source-accompaniment-independent-review.json` | `112ed92e48f3db7845de6f91e262e29da2939cb52638a7dc1843091bd8183a19` |
| `to001-input-publication-admission-independent-review.json` | `196e9e5c0924e7101ee4c808bf9c2bb29a5ac9bd2d726d37abb6a5a595935818` |

The initial [decision record](#to-single-qualification-preparation-panel) keeps SHA-256 `6a63891440b9c5ae6e5b814a4795485e50b9ccb321837891cded533c46c09398`.
The new decision adds publication authority. The initial decision keeps the same identity in the test controls.

## TO-001 test results and selection diagnostic

<a id="to-single-native-and-gui-result-panel"></a>

**Status:** The FreeCAD test without the display gives `PASS`.
The test with the display gives `FAIL` at the selection check.
Exit 9B-3 stays `Pending`. Phase 9B stays `Open` at 3/6.

The [FreeCAD test without the display](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/41506601704) checks 12 assemblies: 11 L1 and one S1.
It completes 59 checks for `source_frame_comparisons` and 270 checks for `component_comparisons`.
The `wrong_frame_rejections`, `rolled_back_components`, `preview_undo_redo` and cleanup checks give `PASS`.
The test uses commit `1436dcd2bbe100249745d90d759fadedfa88a31e`.
Its independent review and preservation checks give `PASS`.

The [FreeCAD test with the display](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/41514166991) makes the 12 assemblies and 42 objects for display.
It puts 270 components in their positions, with 59 `source_frame_comparisons` checks and 42 `layer_visibility_checks` checks.
It makes three of the six necessary images, then stops at the selection check.

The result record does not identify the selected `SubElementNames` value or the specified `Face` range.
The cause of the `FAIL` selection result stays unknown.
The remaining checks in the test with the display have no result.
Cleanup gives `PASS`. The project preserves the `FAIL` result, its images and independent reviews.

The Level 2 change adds specified diagnostic data to the test with the display.
It keeps the mouse operation and the conditions in `check_pick`.
After independent review checks the source, the test can use the previous result from FreeCAD without the display.
That result keeps its initial commit and test identity.

Only the specified diagnostics, their controls and tests, this evidence record and its review-state register can be different.
All other tracked files must stay the same.
Before the complete test with the display starts, the new `readiness` test on GitHub must give `PASS`.

This work adds no chair positions or evidence for physical fit.
The TO-001 routes continue to include 86 of 168 source positions.
The source records for the remaining 82 positions contain 24 `chair_code_label=""` values and 58 other values.
The empty values do not show that positions use the same support.
They also do not show that it is correct to keep these positions without a chair.

The product, the ten input files and execution limits stay the same.
The previous record shows `2/2` used repairs. That record gives no remaining repairs.
LMS work stays stopped.
This result gives no acceptance for production, a package, a rights state or a phase exit.

## TO-001 display qualification — 2026-11-03

<a id="to-single-gui-pass-panel"></a>

**Level 2 result for Exit 9B-3:** The specified TO-001 display test for twelve assemblies gives `PASS`.
The independent result review, visual inspection and preservation checks also give `PASS`.
Exit 9B-3 stays `Pending`. Phase 9B stays `Open` at 3/6.

The [readiness test](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/41549836482) and [full display test](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/41552585620) use commit `e77906f00270007d0a408b07aa20b0c19b424fbc`.
Each workflow completes one test with no skips in the qualified FreeCAD 1.1.4 profile.
The full test gives the specified success message: `Fixed TO single-rail hosted GUI validation passed`.

The test validates eleven L1 assemblies and one S1 assembly.
This includes the five corrected heel assignments.
It completes 59 `source_frame_comparisons` checks and puts all 270 components in their specified positions.
All 42 `layer_visibility_checks` checks give `PASS`.
Mouse selection identifies the specified chair component.

The test completes the controlled failure, puts the previous display back and validates all 270 `rolled_back_components`.
It completes four `source_preservation_checks` and one `preview_disposals` check.
It makes all six specified PNG files.
The last record shows no remaining documents. Process cleanup gives `PASS`.

[PR #263](https://github.com/Richard-Gnitnub/tracktemplate/pull/263) corrects the mouse target in the test.
[PR #264](https://github.com/Richard-Gnitnub/tracktemplate/pull/264) corrects the check of the selection state after FreeCAD closes the preview document.
FreeCAD removes all items from the selection during that operation.
The test validates that state and the remaining documents before it selects the other selection witness again.
These changes preserve the product geometry and the ten input files.
All previous test failures and their reviews stay preserved.

The [previous native result](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/41506601704) keeps commit `1436dcd2bbe100249745d90d759fadedfa88a31e` and its initial identity.
The independent review compares the source and shows that the evidence for construction and component positions stays applicable.
No new native test or full XO-001 test was necessary.
The display test keeps the same resource limits. The project measures installation independently and records its cleanup evidence.

The last display evidence archive has SHA-256 `3c51fd8e52f7503793ac9bd4b2e5774e7523431b987624b46bbcede91063ee13`.
The independent result review has SHA-256 `1daf0d42fb8b19026c7a47e41e190449360f025b069a095c8eaddac8930bd6d3`.
The independent preservation check has SHA-256 `c0099032664924c96caf3d5baf90b168e436c9f61a0067589ceea1c1dc6c2ab7`.
The project preserves this evidence independently of the 30-day GitHub Actions retention period.

This result adds no chair positions. The TO-001 routes continue to include 86 of 168 source positions.
Of the remaining 82 positions, 24 have `chair_code_label=""` and 58 have other values.
The empty values give no evidence for shared supports or exclusions.
Evidence for other B/C combinations and remaining chair positions stays necessary.

The result gives no acceptance for physical fit, rights, production, performance or a phase exit.
The previous `2/2` repair record stays the same. LMS work stays stopped.

## Two S1 chairs at TO-001 R2 — 2026-11-09

<a id="to-r2-source-placement-panel"></a>

**Level 2 result for Exit 9B-3:** The specified TO-001 command can add two S1 assemblies at R2.
This change continues the chair work with the authority in [D-P9-019](#rea-bc-scope-panel).
The independent source review and quality review give `PASS`.

The input `include_r2_exit=True` adds the `vee-point-rail` and `vee-splice-rail` positions on `TO-001:timber:R2`.
The input must be `True` or `False`. If the caller does not supply it, its value is `False`.
Without this input, the twelve placements, all data in the receipt and the copied context are the same as in commit `e77906f00270007d0a408b07aa20b0c19b424fbc`.

Templot 556b `math_unit.pas:29502-29515,29760-29804` selects S1 for these two positions.
The command calculates values with the previous method and uses the previous catalogue geometry and `place_left_hand_single_rail` code.
The source records keep their `AB` and `BB/BC` values and their previous exclusions.

The command validates each specified identity, owner, source configuration and host position before it changes a document.
It also validates actual rail segments in the R2 timber outline. Segments that only touch the outline are not sufficient.
These checks give no evidence for physical fit.

Before the code change, an independent reviewer calculated eight sets of coordinates.
The fixture is `tests/fixtures/phase9b-to-r2-source-frames.json`, with SHA-256 `009c1a8aaf46a7f33d1422d948c85ddcb6eda8a03abcafcb767c93f2f55ff095`.
The project did all ten new tests and all 29 previous tests. Each test gave `PASS`.

The tests compare 67 sets of coordinates and 304 component positions for fourteen assemblies.
Independent reviewers also validated the actual R2 outline with sixteen vertices and 570 rail segments.
The quality review has SHA-256 `f0b946882cc186607e10a69eee5ac21f24725998831d37cf0e0ec6919a6aae79`.
The project preserves the initial `FAIL` results and their failure classes.

The [previous TO-001 qualification](#to-single-gui-pass-panel) supplies applicable evidence for the unchanged construction and document operations.
Those FreeCAD tests keep their twelve-assembly identities and results.
The project did no FreeCAD tests for the two new R2 positions, with or without the display.
FreeCAD tests for the two R2 positions stay necessary before the project can claim those results.

With `include_r2_exit=True`, the TO-001 routes include 88 of 168 source positions.
The remaining eighty positions contain 24 empty `chair_code_label` values and 56 other values.
The empty values give no evidence for shared supports or exclusions.
Independent preservation keeps the candidate and previous evidence available. The project did not complete the necessary [monthly restore test](../RECOVERY_AND_BACKUP.md#backup-and-restore-acceptance) by its deadline. Risk `PR-13` stays open.

Phase 9B stays `Open` at 3/6. Exit 9B-3 stays `Pending`.
This result gives no acceptance for physical fit, rights, production, performance or a phase exit.
The previous `2/2` repair record stays the same. LMS work stays stopped.

## Eight S1 and L1 chairs on TO-001 — 2026-11-09

<a id="to-crossing-tail-source-placement-panel"></a>

**Level 2 result for Exit 9B-3:** The private preview command for specified TO-001 can add eight assemblies with the previous catalogue geometry and placement functions.
This change continues the work with the authority in [D-P9-019](#rea-bc-scope-panel).
The independent source review and quality review give `PASS`.

The input `include_crossing_tail=True` adds six S1 chairs on the stock rails at `X6-C`, `X7-D` and `X8-E`.
It also adds two L1 chairs on the vee rails at `X9-F`.
The input must be `True` or `False`. Its default value is `False`.
The previous [R2 input](#to-r2-source-placement-panel) stays available independently.

Templot 556b `math_unit.pas:29502-29515,29657-29665,29760-29804` controls the chair selection.
At `X9-F`, the source first selects S1J. Its subsequent clearance rule selects L1.
The command validates source conditions for joints, check rails and wing rails before it changes a document.
It also validates the finite rail segments of TO-001 in the timber outlines. These checks give no evidence for physical fit.

| `include_crossing_tail` | `include_r2_exit` | Assemblies | Sets of coordinates | Component positions |
| --- | --- | ---: | ---: | ---: |
| `False` | `False` | 12 | 59 | 270 |
| `False` | `True` | 14 | 67 | 304 |
| `True` | `False` | 20 | 93 | 418 |
| `True` | `True` | 22 | 101 | 452 |

The two catalogue models continue to contain forty components. The command uses those components again at the specified source positions.
For the same inputs, default placements and R2 placements have the same data as in commit `bbdd36c17241f800d4742bd74eee237772ebb5e9`.
The five heel corrections, source identities, raw labels and analytical exclusions stay the same.

All ten new tests and all 39 previous tests give `PASS`.
The new fixture contains 34 independently reviewed sets of coordinates and has SHA-256 `b375ed2446c815e3988da128dc54520184f8b746cda3b32fe744035f79d3ccd4`.
The check of the preserved source uses all eighteen vertices in each of the four timber outlines.
Independent quality review has SHA-256 `dcd6063a43122ed218cda5bb1578494fea49b2d3bc0ec2367d86da66a7460a42`.
The project preserves the initial `FAIL` results and their failure classes.

The [previous FreeCAD qualification for twelve chairs](#to-single-gui-pass-panel) stays applicable to the construction and document operations that did not change.
The project did no FreeCAD tests for the eight new positions, with or without the display.
Those tests stay necessary before the project can claim FreeCAD results for these positions.

With `include_crossing_tail=True` and `include_r2_exit=True`, the TO-001 routes include 96 of 168 source positions.
The remaining 72 positions contain 24 empty `chair_code_label` values and 48 other values.
The empty values give no evidence for shared supports or exclusions.
The project did not complete the necessary [monthly restore test](../RECOVERY_AND_BACKUP.md#backup-and-restore-acceptance) by its deadline. Risk `PR-13` stays open.

Phase 9B stays `Open` at 3/6. Exit 9B-3 stays `Pending`.
This result gives no acceptance for physical fit, rights, production, performance or a phase exit.
The previous `2/2` repair record stays the same. LMS work stays stopped.


## Three S1J and L1 chairs on TO-001 — 2026-11-09

<a id="to-joint-exit-source-placement-panel"></a>

**Level 2 result for Exit 9B-3:** The private preview command for specified TO-001 can add three assemblies with the previous catalogue geometry.
This change continues the work with the authority in [D-P9-019](#rea-bc-scope-panel).
The independent source review and quality review give `PASS` for this specified source-only scope.

The input `include_joint_exit=True` adds an S1J chair on the main-side stock rail at `X9-F`.
It also adds an L1 chair on the vee-splice rail and an S1J chair on the vee-point rail at `R1`.
The input must be `True` or `False`. Its default value is `False`.
The previous [R2 input](#to-r2-source-placement-panel) and [crossing-tail input](#to-crossing-tail-source-placement-panel) stay available independently.

Templot 556b `math_unit.pas:29655-29665,29752-29804` controls the source selection.
The command validates the joint interval, check-rail clearance and wing-rail clearance before it changes a document.
At R1, it validates the source calculation for the opposite rail with the previous numerical method.
Only source rails 1 and 3 are permitted in the new path for left-hand S1J. This path rejects source rails 2 and 4.
The right-hand calculations, finite-support check and catalogue construction functions stay the same.

The fourth candidate is the turnout-side stock rail at `X9-F`.
The preserved timber outline does not contain the analytical centre from the position record. This position is not available.
The initial `FAIL` result and all seventeen diagnostic sets of coordinates stay preserved.
The project did not change that centre, a tolerance or a support condition.

With `include_joint_exit=True`, the other two inputs give these results:

| `include_crossing_tail` | `include_r2_exit` | Assemblies | Sets of coordinates | Component positions |
| --- | --- | ---: | ---: | ---: |
| `False` | `False` | 15 | 72 | 327 |
| `False` | `True` | 17 | 80 | 361 |
| `True` | `False` | 23 | 106 | 475 |
| `True` | `True` | 25 | 114 | 509 |

The three new assemblies add thirteen sets of coordinates and 57 component positions.
Without the new input, all four previous results have the same data as in commit `aa1db70514f00d8ee08a6da72dd2c7509167b1a0`.
The five heel corrections, source identities, raw labels and previous analytical records stay the same.

All fourteen new tests and all 57 previous tests give `PASS`, with no skips.
The fixture contains thirteen independently reviewed sets of coordinates and has SHA-256 `04736591db0df308f2a3b7ce15146c8557fb529ffb7921e478c44bf4adf55cd9`.
The check uses the preserved TO-001 context.
It validates nine rail paths of finite length against the complete timber outlines for R1 and X9-F.
Independent quality review has SHA-256 `26ee27d069453fb8ca2b48b327ce1711766bade3c41f0c33b3c8b7257274e682`.

The [previous FreeCAD qualification for twelve chairs](#to-single-gui-pass-panel) stays applicable to construction and document operations that did not change.
The project did no FreeCAD tests for these new positions, with or without the display.
The applicable FreeCAD tests stay necessary for the new operation for left-hand S1J and for the larger groups.
The numeric comparison fixture gives no authority to send the S1J model or source package to GitHub.

With all three inputs set to `True`, the TO-001 routes include 99 of 168 source positions.
The remaining 69 positions contain 24 empty `chair_code_label` values and 45 other values.
The empty values give no evidence for shared supports or exclusions.
The project did not complete the necessary [monthly restore test](../RECOVERY_AND_BACKUP.md#backup-and-restore-acceptance) by its deadline. Risk `PR-13` stays open.

Phase 9B stays `Open` at 3/6. Exit 9B-3 stays `Pending`.
This result gives no acceptance for physical fit, rights, production, performance or a phase exit.
The previous `2/2` repair record stays the same. LMS work stays stopped.


## Three more CC chairs on TO-001 — 2026-11-09

<a id="to-central-cc-turnout-side-placement-panel"></a>

**Level 2 result for Exit 9B-3:** The private preview command for TO-001 can add three CC assemblies with the previous geometry.
This change continues the work with the authority in [D-P9-019](#rea-bc-scope-panel).
Independent reviews of the source, calculated results and quality give `PASS` for this specified check against the source.

The input `include_turnout_side=True` adds one assembly at each of `X2-Y`, `X3-X` and `X4-A`.
Each assembly is for two initial source positions: `turnout-side-stock-rail` and `turnout-side-check-rail`.
The source labels for the three assembly positions stay `XN`, `XA` and `AA`.
The other three source labels stay `CC`.
The input must be `True` or `False`. Its default value is `False`.

| Input value | Assemblies | Source positions | Component positions | Display layers |
| --- | ---: | ---: | ---: | ---: |
| `False` | 3 | 6 | 99 | 35 |
| `True` | 6 | 12 | 198 | 35 |

The new function calculates one set of position and direction values for each chair body and four sets for the components that attach the chair.
The fifteen new sets contain 105 values.
The previous three assemblies keep their positions when the command includes the new assemblies.
The previous function for right-hand chairs stays the same.
The existing function that checks support within the rail and timber limits moves to the source module that both operations use.
It uses the same operations with numbers and gives the same diagnostics.

All eighteen [new tests](../../tests/validate_phase9b_turnout_cc_turnout_side.py) and all 73 previous tests give `PASS`, with no skips.
The complete default CC result keeps the same bytes as commit `162c3e344fbaaa14198d6976bd5fbf822e6592f8`.
All eight results from `preview_private_catalogue_turnout_single_rail_chairs` also keep the same bytes as that commit.
The reviewer independently checks all six new position records and the three complete timber shapes, each defined by eighteen points.
The reviewer also checks eighteen rail paths between their start and end points and all fifteen sets of values against the preserved source evidence.
The complete set of 168 source records, initial plan and exclusions stay unchanged.

The [fixture](../../tests/fixtures/phase9b-to-central-cc-turnout-side-source-frames.json) has SHA-256 `033292c8c1f56dd6f52fc8c3cdee0f2c751aec973ba0b67ea2dd9cca0307e5f9`.
The independent review of the results calculated from the source has SHA-256 `7f5779d73d43a83e5668ab2591d9ca89925d9251fc79e7b7e75dfa945f342c15`.
The previous functions that construct the shapes and operate on documents stay in use.
The project did no FreeCAD tests for this new group, with or without the display.
Those tests stay necessary. The fixture gives no authority to send the CC model or source package to GitHub.

When all inputs that add chairs are `True`, the TO-001 routes include 105 of 168 source positions.
The independent review of the identities shows that the six new positions were not in the previous set of 99.
The remaining 63 positions contain 24 empty `chair_code_label` values and 39 other values.

The empty values give no evidence for shared supports or exclusions.
The [X9-F position without sufficient support](#to-joint-exit-source-placement-panel) is not available.
The project did not do the necessary restore test for the month by its deadline. Risk `PR-13` stays open.

Phase 9B stays `Open` at 3/6. Exit 9B-3 stays `Pending`.
This result gives no acceptance for physical fit, rights, production, performance or a phase exit.
The previous `2/2` repair record stays the same. LMS work stays stopped.


## Three CCL/CCR assemblies on TO-001 — 2026-11-09

<a id="to-check-end-source-placement-panel"></a>

**Level 2 result for Exit 9B-3:** The private command `preview_private_catalogue_turnout_check_end_chairs` puts three assemblies at their positions with the previous geometry.
This change continues the work with the authority in [D-P9-019](#rea-bc-scope-panel).
Independent source and quality reviews give `PASS` for this specified check against the source.

| Position | Source role | Chair |
| --- | --- | --- |
| `X1-Z` | `main-side-stock-rail` | `CCL` |
| `X5-B` | `main-side-stock-rail` | `CCR` |
| `X5-B` | `turnout-side-stock-rail` | `CCL` |

Each assembly is for its initial stock/check pair. The three assemblies are for six source positions.
The operation puts 99 copies of 66 source components in 68 display layers.
The two chair types use one document transaction and the previous functions that make and remove the assemblies.
The initial `ZY`, `AB` and `CC` labels stay the same.

All twelve [new tests](../../tests/validate_phase9b_turnout_check_ends.py) and all 64 previous tests give `PASS`, with no skips.
The twelve tests first gave `FAIL` because the new functions were missing. The test and fixture bytes did not change.

The independent source review compares eighteen sets of position and direction values with the source. These sets contain 126 values.
The review examines all six initial records, eighteen rail paths and two full support shapes, each with eighteen points.
All checks give `PASS`. The full set of 168 records, initial plan and exclusions stay the same.
The previous CC and right-hand results keep the same bytes as commit `b1fcb832a52faa08a110b8b7e5108b88275f0ccd`.

The [fixture](../../tests/fixtures/phase9b-to-check-end-source-frames.json) has SHA-256 `25c88cae53fc70fb114d75b3025fe19d51001e6b83ae442a7e701b880d813541`.
The independent source review has SHA-256 `ee9afe0c681042ab6ccbfb2471dd3458c971c5a8864240f55d44c6b5046621ac`.
The project did no FreeCAD tests for these three assemblies, with or without the display. Those tests stay necessary.
The previous TO-001 FreeCAD evidence stays limited to the initial twelve assemblies.
The fixture gives no authority to send the CCL/CCR models or source package to GitHub.

The command does not include the two positions in the `X1-Z` pair for `turnout-side-stock-rail` and `turnout-side-check-rail`.
The support shape does not contain the source centre for `turnout-side-check-rail`. The support check, centre and limits for values stay the same.
The command also does not include the [X9-F position without sufficient support](#to-joint-exit-source-placement-panel).

Together, these and the previous TO-001 routes include 111 of 168 source positions.
These 111 positions include all optional positions in the previous routes.
Independent review shows that the six new positions were not in the previous set of 105.
The remaining 57 positions contain 24 empty `chair_code_label` values and 33 other values.
The empty values give no evidence for shared supports or exclusions.

The project did not complete the necessary [monthly restore test](../RECOVERY_AND_BACKUP.md#backup-and-restore-acceptance) by its deadline. Risk `PR-13` stays open.

Phase 9B stays `Open` at 3/6. Exit 9B-3 stays `Pending`.
This result gives no acceptance for physical fit, rights, production, performance or a phase exit.
The previous `2/2` repair record stays the same. LMS work stays stopped.


## Five `1P` to `5P` chairs on TO-001 — 2026-11-09

<a id="to-main-block-source-placement-panel"></a>

**Level 2 result for Exit 9B-3:** The command `preview_private_catalogue_turnout_block_chairs` puts the previous `1P` to `5P` assemblies at the five `S8` to `S12` positions for `main-side-stock-rail`.
This change continues the work with the authority in [D-P9-019](#rea-bc-scope-panel).
It uses only the specified TO-001 source with `handedness="Left-hand"`.
The previous functions make the same component shapes and use the same `openTransaction` and `commitTransaction` operations.

All fourteen [new tests](../../tests/validate_phase9b_turnout_block_chairs.py) and all 96 selected previous tests give `PASS`. The commands did all these tests.
The separate `validate_phase9b_p_dependent_recalculation.py` test gives `PASS`.
The `validate_core_export_staging.py` test gives `PASS`: `CORE_EXPORT_DOCUMENT_CASES=21`, `CORE_EXPORT_OBSERVER_CASES=3` and `CORE_EXPORT_STAGING_CASES=34`.
The fourteen tests first gave `FAIL` because the new operation was missing. The test and fixture bytes stay the same.

The previous dependency check gave `FAIL` for the first new source.
The correction moves seven functions, without changes, to `chair_source_support.py`.
The checks of the assembly files are now in `tracktemplate/application`.
The check that gave `FAIL` now gives `PASS`. Eight previous route results keep the same bytes as commit `6ede48a49514046819e277291903f50a6d98231d`.

The source review compares 61 sets of position and direction values with the source, with 427 values in total.
These include five assembly positions, 36 component positions and twenty positions for the fastening components.
All these checks give `PASS` within the previous limits for differences between values. These limits do not specify physical fit.
The check uses the five initial timber outlines, each with eighteen points, and thirty full rail paths.
All 168 initial records, the initial plan and its `analytical_only` entries stay the same.

The [fixture](../../tests/fixtures/phase9b-to-lh-main-block-source-frames.json) has SHA-256 `808f672e5df7f63b67cd0e6e2e8e0b0930e646eeb23a2791f8867b38c7ac087a`.
The independent source review has SHA-256 `8be32b349aadabd1bc3fdce5061c609fd10cad5e229de6e79250859c64ecd2fa`.

The adapter tests examine all 161 component copies and `layer_count=163` with test objects in place of FreeCAD shapes.
New FreeCAD tests for these five assemblies, with and without the display, are still necessary.
The previous TO-001 FreeCAD evidence stays limited to the initial twelve assemblies.
This result gives no authority to send the files for the five assemblies or their source package to GitHub.

The source `key_direction_sign` stays `0`. A decision about its meaning is still necessary.
The assembly files keep their previous values: `retained_research_key_direction_sign=1` and `retained_research_key_offset_mm=0`. This result gives no acceptance for a rule about key direction.
The `S10` to `S12` records keep `temporary visual approximation` in `source_or_assumed_classification`.
The empty `chair_code_label` values at other positions on these timbers do not add chairs or supports for multiple positions.

Together, these and the previous TO-001 routes include 116 of 168 source positions.
The five new positions were not in the previous set of 111.
The remaining 52 positions contain 24 empty `chair_code_label` values and 28 other values.
The empty values give no evidence for supports for multiple positions or for the plan’s `analytical_only` entries.
The routes still do not include positions without sufficient evidence.

The project did not complete the restore test that is necessary each month by its deadline. Risk `PR-13` stays open.

Phase 9B stays `Open` at 3/6. Exit 9B-3 stays `Pending`.
This result gives no acceptance for physical fit, rights, production, performance or a phase exit.
The previous `2/2` repair record stays the same. LMS work stays stopped.


## One ZY assembly on TO-001 — 2026-11-09

<a id="to-zy-source-placement-panel"></a>

**Level 2 result for Exit 9B-3:** The command `preview_private_catalogue_turnout_zy_chairs` puts one previous ZY assembly at `X1-Z`.
It uses only the specified TO-001 C10 source with `handedness="Left-hand"`, with authority from [D-P9-019](#rea-bc-scope-panel).
The assembly is the support for two source positions: `straight-switch-and-closure-rail` and `curved-switch-and-closure-rail`.
The previous component shapes and preview operations stay the same.

All fourteen [new tests](../../tests/validate_phase9b_turnout_zy.py) and 41 selected previous tests give `PASS`. The commands did all these tests.
The `validate_core_export_staging.py` test gives `PASS`: `CORE_EXPORT_DOCUMENT_CASES=21`, `CORE_EXPORT_OBSERVER_CASES=3` and `CORE_EXPORT_STAGING_CASES=34`.
Seven previous route results keep the same bytes as commit `ef65e62b8b7bc73d763b74dee5367ea31cdfcc52`.
The dependency check gives `PASS`.

The initial new tests gave `FAIL` because the operation was missing.
After the new source was available, one new test counted component checks incorrectly. The previous verifier examines each compound and its child component.
The corrected test counts the two sets of 33 checks and examines failure at the last fastening component. It keeps all previous assertions.

Two failures came from the test launcher.
One did not include the test import path. The other put module entries in `sys.modules`. A previous test gives `PASS` only when these entries are not in `sys.modules`.

The corrected launcher gives `PASS` for the initial checks. These corrections change no product code or previous assertion. The evidence for the `FAIL` results stays preserved.

The source check compares thirteen sets of position and direction values with the source, with 91 values in total, and gives `PASS`.
It uses the initial timber outline with eighteen points, the two rail positions and six full rail paths.
All 168 initial records, the initial plan and its `analytical_only` entries stay the same.
The source check uses the previous limits for differences between calculated values. These limits are not limits for physical fit.
The [fixture](../../tests/fixtures/phase9b-to-zy-source-frames.json) has SHA-256 `ba36ffd49820a0a032d391e63fe0327a7df37c5a19f192cd183c13740462b7c4`.

The adapter tests use test objects, not FreeCAD shapes, to examine 33 component copies and `layer_count=35`.
The source check uses the initial sample of the host position and direction. It uses assembly metadata and does not open the assembly files.
It gives no evidence for all the values that the host calculates or for the new assembly in FreeCAD.

New FreeCAD tests for this assembly, with and without the display, are necessary. The previous TO-001 FreeCAD evidence is for the initial twelve assemblies only.
This result gives no authority to send the ZY assembly files or their source package to GitHub.

The source `key_direction_sign` stays `0`. A decision about its meaning is necessary.
The assembly files keep `retained_research_key_direction_sign=1` and `retained_research_key_offset_mm=0`.
The source keeps `temporary visual approximation` in `source_or_assumed_classification`.

Together, these and the previous routes include 118 of 168 source positions. The two new positions were not in the previous set of 116.
The remaining fifty positions contain 24 empty `chair_code_label` values and 26 other values.
The empty values give no evidence for supports for two or more positions or an assembly count.
These routes do not include positions without sufficient evidence.

Risk `PR-13` stays open. The project did not complete the restore test that is necessary each month by its deadline.

Phase 9B stays `Open` at 3/6. Exit 9B-3 stays `Pending`.
This result gives no acceptance for physical fit, rights, production, performance or a phase exit.
The previous `2/2` repair record stays the same. LMS work stays stopped.


## Four crossing assemblies on TO-001 — 2026-11-09

<a id="to-crossing-cohort-source-placement-panel"></a>

**Level 2 result for Exit 9B-3:** The command `preview_private_catalogue_turnout_crossing_chairs` uses four previous assemblies with authority from [D-P9-019](#rea-bc-scope-panel).
The specified TO-001 C10 source has `handedness="Left-hand"`.
The assemblies are `XA` at `X3-X`, `AA` at `X4-A`, `CD` at `X6-C` and `DD` at `X7-D`.
Each assembly is for two source positions. The previous component shapes and operations stay the same.

All fourteen [new tests](../../tests/validate_phase9b_turnout_crossing_chairs.py) and 55 selected previous tests give `PASS`, with no skips.
The test for TrackTemplate Core gives `PASS`: `CORE_EXPORT_DOCUMENT_CASES=21`, `CORE_EXPORT_OBSERVER_CASES=3` and `CORE_EXPORT_STAGING_CASES=34`.
Nine previous route results keep the same bytes as commit `869f21d7a1fc0265956998a6dbb70047f28a10a8`.
The dependency check gives `PASS`.
The new tests examine 135 component copies and `layer_count=137` through one operation. They use test objects, not FreeCAD shapes.

The initial new tests gave `FAIL` because the operation was missing.
The first test of the new operation found repeated identities in the new fixture.
The new fixture used data from a previous fixture that already contained `X3-X` and `X4-A`.

The corrected fixture replaces those two records and makes sure that no identity occurs more than once. The product check and all fourteen test methods stay the same.
The initial commands then give `PASS`. The evidence for the `FAIL` results stays preserved.

The source check compares fifty sets of position and direction values, with 350 values in total, and gives `PASS`.
It uses four initial source shapes with eighteen points each and 24 checks across twelve full sets of source points.
All 168 initial records, the initial plan and its `analytical_only` entries stay the same.
The [fixture](../../tests/fixtures/phase9b-to-crossing-cohort-source-frames.json) has SHA-256 `3fe86e5e6e0a565e1e151555fb9e1bca7723c176df804281486ec795c10da900`.

The source check uses four initial samples from the host and assembly metadata. It does not open assembly files.
The previous limits for calculated differences stay the same. They are not limits for physical fit.

Together, these and the previous routes include 126 of 168 source positions. The eight new positions were not in the previous set of 118.
The remaining 42 positions contain 24 empty `chair_code_label` values and eighteen other values.
The empty values give no evidence for an assembly count.

This operation does not include the whole `BB` assembly at `X5-B`. The previous check gives `FAIL` for both `outer_face_points` sets.
Neither has a part with a length greater than zero in the source shape.
This operation does not include the optional parts attached to `AA`. This result gives no evidence for Issue #254.

The source keeps `key_direction_sign=0` and `temporary visual approximation`. Their meaning stays the same.
The assemblies keep `retained_research_key_direction_sign=1` and `retained_research_key_offset_mm=0`.
New FreeCAD tests for these four assemblies, with and without the display, are necessary. The previous TO-001 FreeCAD evidence is for the initial twelve assemblies only.
This result gives no authority to send the four assembly files or their source packages to GitHub.

Risk `PR-13` stays open. The project did not complete the restore test that is necessary each month by its deadline.

Phase 9B stays `Open` at 3/6. Exit 9B-3 stays `Pending`.
This result gives no acceptance for physical fit, rights, production, performance or a phase exit.
The previous `2/2` repair record stays the same. LMS work stays stopped.


## Tests for four assemblies — 2026-11-13

<a id="to-crossing-test-preparation-panel"></a>

**Level 2 result for Exit 9B-3:** The `prepare_turnout_crossing_catalogue` function can use one specified manifest for the four assemblies from the [previous operation](#to-crossing-cohort-source-placement-panel).
The assemblies are `XA`, `AA`, `CD` and `DD` on TO-001 C10 with `handedness="Left-hand"`.
Their shapes, source positions and component identities stay the same.

All sixteen [new tests](../../tests/validate_phase9b_turnout_crossing_profile.py) give `PASS`, with `skips=0`.
They do checks of the specified manifest and make sure that `prepare_turnout_crossing_catalogue` rejects incorrect data.
`prepare_turnout_crossing_catalogue` gives the same data for all 135 components from the two manifests.
The four previous results from `prepare_turnout_crossing_catalogue` keep the same bytes. All fifteen files used in this check keep the same bytes.
`tracktemplate/application/chair_catalogue.py` stays the same.

The [`ToCrossingChairs` test](../../tests/freecad_validate_to_crossing_chairs.py) and [`ToCrossingGui` test](../../tests/freecad_validate_to_crossing_chairs_gui.py) are prepared to operate on GitHub.
They use six specified inputs and the previous component shapes.
The `ToCrossingChairs` test compares fifty sets of source position and direction values and all 135 components.
It does the `stored_compound_checks` and `stored_child_checks`. These are two different checks of the same components.

The `ToCrossingGui` test does checks of all 137 `layers`, selection, the view and `_rollback`.
The tests keep the previous limits and cleanup controls. No FreeCAD test started for this result.
The number of assemblies with a completed result from these new tests is zero.
The previous evidence for twelve other TO-001 assemblies stays preserved.

The set of files for publication approval contains 55 files with 4,928,691 bytes.
It contains six inputs for the tests and 49 source files. `TO-001-base.FCStd` has publication approval.
The project owner must give approval before anyone supplies these files or operates the tests.
The approval must include the four `.FCStd` files, manifest, source files, `.png` files and diagnostic evidence.
The `.png` files are one file from the `readiness` test and six files from `ToCrossingGui`.

The publication manifest has SHA-256 `303135d7f7f6de4bbee5ee8400bf9a9db2b8ab2e687ef3557ef140154c6b737e`.
This work gives no new publication approval.

Risk `PR-13` stays open. The [specified test](../RECOVERY_AND_BACKUP.md) has no completed result after its deadline.
Phase 9B stays `Open` at 3/6. Exit 9B-3 stays `Pending`.

This result gives no acceptance for physical fit, production, product performance or a phase exit. It gives no positive rights claim.
The previous `2/2` repair result stays the same. LMS work stays stopped.


## D-P9-021 Four-assembly handling and test results — 2026-11-13

<a id="to-crossing-qualification-panel"></a>

| Owner view | Current information |
| --- | --- |
| Current state | D-P9-021 is `Accepted` for the specified handling scope. The four assemblies have `PASS` results from FreeCAD tests, with and without the display. Phase 9B stays `Open` at 3/6. |
| What changed | The owner authorised publication and GitHub processing of the exact 55 files. The subsequent tests completed the specified checks for all four assemblies. |
| What now works | `XA` at `X3-X`, `AA` at `X4-A`, `CD` at `X6-C` and `DD` at `X7-D` have separate geometry and display evidence on the specified TO-001 C10 source. |
| Limitations/findings | This result applies only to the specified left-hand source, inputs and runtime. Physical fit, production, rights clearance and wider B/C qualification are not accepted. |
| Owner decision | The exact answer below accepts the handling scope and its conditions. It does not accept a phase exit. |
| Next action | Preserve the original evidence and keep the corresponding source available with the models. Continue only work with the authority in D-P9-019. |

**Decision and files:** This record supplies the handling authority that the [test preparation record](#to-crossing-test-preparation-panel) did not contain.
It records the existing owner decision. It does not request new authority or change the previous record.
The approved manifest contains 55 files with 4,928,691 bytes: six test inputs and 49 corresponding source files.

The six inputs are four unchanged assembly files, `four-family-manifest.json` and the previously approved synthetic TO-001 base file.
The manifest SHA-256 is `303135d7f7f6de4bbee5ee8400bf9a9db2b8ab2e687ef3557ef140154c6b737e`.
The approved scope has SHA-256 `981f1e0d4c8ea6657dfd39f6e2d401348091cdf87fcf3bda2078694ca7c08e0d`.

The owner authorised public distribution in `Richard-Gnitnub/tracktemplate` and the specified GitHub tests.
The scope includes one `readiness` image, six GUI images and the reviewed diagnostic records, including `pick_witness` and the specified failure traces.

GitHub Actions diagnostic retention stays 30 days. Keep corresponding source and notices available while the models stay available.
This obligation does not end after the diagnostic retention period.

Preserve applicable GPL recipient rights. The project's research status adds no licence restriction.
The [licensing boundary](../LICENSING_BOUNDARIES.md#phase-9a-reference-only-research) and [provenance record](../PROVENANCE.md#phase-9a-research-input-provenance) keep their authority and source classifications.
This decision gives no third-party permission and is not evidence of such permission.

**Review and owner-decision sequence:** Richard is the project owner and decision authority. `/root` presented the specified scope.
`/root/to001_heel_quality` independently reviewed authority and source evidence before the owner decision.
That reviewer did not make the 49-file source successor, projected metadata, retained models or publication manifest.

The review used previous package and API reviews. It did not repeat source derivation or establish a new engineering reference.
The review required one exact handling decision and kept the operational, recovery and independent-review conditions.

The subsequent review of the owner decision checked all 55 file identities and found no remaining binding issue.

It used the preserved question and answer plus `/root`'s record of the live response. Its conversation reader returned no events.
That limitation stays recorded. The review does not claim independent verification through the conversation API.

This sequence records the actual reviews and decision. It does not claim a new panel meeting or approval after execution.

| Due risk and condition | Owner and deadline |
| --- | --- |
| `PR-06`, `PR-07` and `PR-21`: Publication can make source obligations or previous classifications not clear. Keep the exact source, notices and lineage with the models. Give no `project-cleared` status. | Change owner and independent rights reviewer, before publication and while the models stay available. |
| `PR-13`: Evidence or original inputs can be missing. Preserve original failures and independently verify scoped copies before each dependent stage. | Change owner and independent reviewer, before that stage. The overdue monthly restore test stays necessary. |
| `PR-22`: Authors can accept their own preparation without independent review or use it as authority. Bind the exact owner answer and obtain separate control and result reviews. | Change owner and independent reviewer, before transfer, execution and use of each result. |

These conditions keep the existing controls. No risk closes and no control-effectiveness assessment changes.
The pre-decision review required the handling decision. The subsequent binding review reports no remaining finding.
Unresolved source and production questions remain outside this decision.

**Owner answer, exact record, 2026-11-13:**

> Approve exact reviewed handling scope

The preserved question and answer have SHA-256 `4ec214883965bf5d83b562b7b2bc018664694355f0e049f15ba64b322f86727f`.
The owner-decision receipt has SHA-256 `2b292f0bcbeb9d0b57ca973afb08451a8c9019f8691036c7bf11aef433df006c`.
The scope summary above omits the private locator in the original question. It is not a verbatim question.
Do not publish other chair models or full source archives under this decision.
Do not publish raw geometry dumps, exports, operator documents, private paths or credentials under this decision.

**Actual tests:** All four stages used source `1cd98446c589c03bb9b453a27a0d3b4aef38a609` and the same six approved input identities.
Each stage completed one test with no failures, errors or skips. Each original result and independent review gives `PASS`.

| Stage | GitHub run | Bounded result |
| --- | --- | --- |
| Native readiness | [43367138823](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/43367138823) | Four catalogue contracts, fifty source inputs and eight comparator controls. No component construction. |
| Full native test | [43369380474](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/43369380474) | Fifty source frames and 135 components compared. 135 stored-compound and 135 stored-child checks. Rollback and Undo/Redo pass. |
| GUI readiness | [43372189588](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/43372189588) | One empty `TOGuiReadiness` document, closed after one image. No shape construction. |
| Full GUI test | [43373643528](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/43373643528) | Four assemblies, 135 components, 137 layer visibility checks, one actual face selection and six images. All sixteen counters match. |

The full GUI test uses the separate native comparisons. The two sets of 135 stored-shape checks do not represent 270 components.
Its expected late verifier failure rolls back 135 components. Four source-preservation checks and one preview disposal give `PASS`.

The face selection records `family=XA`, `component=base_plinth`, `face_index=45`, `native_interior=true` and `selection_matches=true`.

The independent reviewer inspected all six original images. The test closed all owned documents. The inputs stayed unchanged. Cleanup removed the temporary input and working copies.
The runtime was `linux-x86_64-flatpak-freecad-1.1.4-py3.13.15-qt6.11.2-coin4.0.10`.

The full native test took 143.193 seconds. The full GUI test took 190.009 seconds.
These are test times, not whole-job times or a performance acceptance result.

The full tests kept the FreeCAD limits of 4096 MiB, CPU 100%, 128 tasks, zero swap and 7200 seconds.
The GUI display kept its separate limits of 256 MiB, CPU 25%, sixteen tasks and 7300 seconds.

The observed FreeCAD memory peaks were 966,303,744 bytes for the native test and 1,332,600,832 bytes for the GUI test.
The display peak was 15,249,408 bytes. The sampled execution counters show no swap, pressure or limit-event increase.

Sampling gives lower-bound observations. Unavailable counters after cleanup do not mean zero use.

Installation is a separate stage. The GUI installation took 93.710 seconds and had a sampled memory peak of 5,975,388,160 bytes.

That stage does not inherit the FreeCAD 4096 MiB limit. These results make no whole-job zero-pressure claim.

The project preserves the two earlier readiness failures with their `FAIL` results.
Run `43349917776` failed during public metadata acquisition before native execution. Its original log did not identify the external cause. That cause remains unresolved.
PR #276 added bounded diagnostics and early metadata admission. It limited the native installation step to nine minutes, below the approved 570-second ceiling.

Run `43360424426` failed because the test used `CatalogueChair.family`. The actual interface has `CatalogueChair.label`.
PR #277 corrected that test contract and its dependent hashes. It preserved the family-order assertion and product geometry.

The independently verified native copies include 135 file pairs and 6,539,815 bytes. The GUI copies include 180 file pairs and 20,487,133 bytes.
These are scoped preservation results. They do not complete a monthly restore or establish a new full-history restore result.
Risk `PR-13` stays open and overdue.

The source asset `741867092` keeps the 49 corresponding source files available. Its TAR SHA-256 is `4bea27d6b82644edef569afbd940d7fc485af2862301443af473ab4edf9e320e`.

**Evidence limits:** The completed target is four of four specified assemblies in both native and GUI tests.
The previous twelve-assembly TO-001 evidence stays preserved separately. The routes still represent 126 of 168 source positions. These tests add no source positions.

The remaining 42 records contain 24 empty `chair_code_label` values and eighteen other values. The whole `BB` assembly stays Pending.
Optional AA attachments and Issue #254 stay outside this result. The source key policy, source classifications and previous numerical limits do not change.

This result gives no acceptance for physical fit, production, package clearance, rights clearance, product performance, a phase exit or a release.
Phase 9B stays `Open` at 3/6. Exits 9B-1, 9B-3 and 9B-6 stay `Pending`. D-P6-008 stays `Deferred — unmet`.

The historical `2/2` repair record stays the same. D-P9-019 keeps its separate non-documentation repair authority. Documentation limits stay the same. LMS work stays stopped.

**Proof/provenance:**

| Record | SHA-256 |
| --- | --- |
| `handling-authority-independent-review.json` | `1eb22013f357f88a191fa1316b60b06846ae88499fe51d2259cc962cb7021536` |
| `prepared-handling-scope-v2-independent-review.json` | `b2ff4fe4ac33fab0d415b27b313a5e967d56e9c76594f7fe60858b0f1aa28f0e` |
| `to-crossing-handling-owner-decision-independent-review.json` | `13aed295ba53d5b99523ecf4176c0e4d174e1df066d6e5290b12b642435d83dd` |
| `native-readiness43367138823-independent-review.json` | `5c78392b8b76a11c25951f5cfa25ab1cc3807fcff9226cec3ab6b87bc134a030` |
| `native-full43369380474-independent-review.json` | `c6f33bbc2365afd64b3d2e32b824a7fd9ecb03cd81203a41dfb9bd52ded3f2c5` |
| `gui-readiness43372189588-independent-review.json` | `2433616af714044600d6b17ca25412e9f84ca531e43addfa7331f38222c2ea11` |
| `gui-full43373643528-independent-review.json` | `bb91882a6cd7efbccf2cd918141b23571c16715abd7b56ff99a8b014b191cc28` |

## Source evidence for two TO-001 positions — 2026-11-13

The `classify_knuckle_exclusions=True` operation gives two TO-001 positions at X3-X the `source-endpoint-exclusion` value.
It adds no assembly or component. If the caller does not supply `classify_knuckle_exclusions`, its value is `False`. With `False`, the previous TO output bytes stay the same. The previous XO output bytes stay the same.

For the specified TO-001 inputs with `source_hand="LH"`, Templot 556b `math_unit.pas:29843-29919` selects one XA assembly and no XN assembly at X3-X.
The [source checks](../../tracktemplate/compatibility/chair_crossing_endpoint_exclusions.py) compare six pairs of rail ends in `points`, `gauge_face_points` and `outer_face_points`. The values in each pair are equal.
The `centre_point` values of the two canonical records are equal to the rail ends. The `XN` values in `chair_code_label` and all 168 canonical records stay the same.
These checks give no evidence that XA holds the `main-side wing knuckle` or the `turnout-side wing knuckle`.

Across TO routes, 126 positions have assembly data. Two positions have the `source-endpoint-exclusion` value, and 40 stay Pending.
Of those 40 positions, 24 have empty `chair_code_label` values. Sixteen have other values.
This route has four assemblies, eight positions with assembly data, two `source-endpoint-exclusion` values and 158 remaining positions.

The validators completed fourteen [new tests](../../tests/validate_phase9b_turnout_crossing_endpoints.py) and fifty previous tests. Each test gave a PASS result.
Source checks by an independent reviewer show the two identities and no changes to the canonical records.
GitHub operations `43369380474` (native) and `43373643528` (GUI) supply evidence only for the previous assembly and document operations.
Those operations did not use `classify_knuckle_exclusions=True`.

Geometry and tolerances do not change. This result gives no acceptance for physical fit, production or a phase, and no positive rights claim.
The full BB assembly stays Pending. Phase 9B stays `Open` at 3/6. LMS work stays stopped. The historical `2/2` result stays the same.

## Source evidence for nineteen TO-001 switch positions — 2026-11-13

The `classify_switch_exclusions=True` operation gives nineteen switch positions the `source-switch-omission` value: fourteen on the P route and five on the `1P` to `5P` route.
Each specified `owner_position_id` must identify a position with assembly data in the same product operation.
For these positions, Templot 556b `switch_select.pas:1833-1835` and `math_unit.pas:29668-29728` select `null_chair`.
This selection gives no evidence that an assembly holds a rail or has physical fit.

If the caller does not supply `classify_switch_exclusions`, its value is `False`. With `False`, both routes keep their previous output bytes from `a096c285`.
The [source checks](../../tracktemplate/compatibility/chair_switch_source_exclusions.py) add no assembly or component.
All 168 canonical records, their initial values and the initial plan stay the same.

For the TO routes, 126 positions have assembly data, 21 have specified status values and 21 stay Pending.
Those 21 status values include two previous `source-endpoint-exclusion` values and nineteen `source-switch-omission` values.
Five Pending records on the `straight switch and closure rail` have empty `chair_code_label` values. Sixteen other Pending records have other values.

The validators completed fourteen [new tests](../../tests/validate_phase9b_turnout_switch_exclusions.py) and 48 previous tests. Each test gave a PASS result.
An independent reviewer checked the nineteen identities against the initial canonical records and checked that outputs with `False` stayed the same.

The previous P tests with FreeCAD, both with and without its GUI, supply evidence for 308 components. The five `1P` to `5P` assemblies keep source checks of 61 sets of position and direction values, with 427 values in total. Adapter checks are for 161 component copies and 163 entries in `specs`.
FreeCAD tests with and without its GUI stay Pending for these five assemblies. This result adds no FreeCAD or GUI test, transfers no model and gives no acceptance for physical fit.
The completed XA/AA/CD/DD tests stay the same.

Shapes, numerical tolerances and rights states do not change.
Phase 9B stays `Open` at 3/6. LMS work stays stopped. The previous `2/2` result stays the same. Risk `PR-13` stays open. Its deadline has passed.

## D-P9-022 ZY handling — 2026-11-13

<a id="to-zy-handling-panel"></a>

| Owner view | Current information |
| --- | --- |
| Current state | D-P9-022 is `Accepted` for the exact handling scope. The work to construct the assemblies stays `Pending`. Native tests and GUI tests for this scope also stay `Pending`. Phase 9B stays `Open` at 3/6. |
| What changed | The owner authorised 71 known input files, one specified new X2-Y assembly file and the specified test and failure outputs. |
| What now works | The reviewed records identify the source, inputs and conditions for the two ZY assemblies. They contain no results from tests that construct or show the assemblies. |
| Limitations/findings | The new X2-Y file has no measured identity yet. The X1-Z file has no accepted TO-001 native or GUI placement result. |
| Owner decision | Continue with the exact reviewed scope, the conditions below and the current execution authority. This decision gives no other publication authority or engineering, production or phase acceptance. |
| Next action | Complete the specified code and execution controls. Get an independent review of these items. Before you admit the new assembly file or use its qualification evidence, get actual results. |

**Approved scope:** The source manifest identifies 71 known files with 4,009,495 bytes.
Its SHA-256 is `3ff851541917e251809a5512348ae234b7499adca203bf4bde4263359d74667d`.
The reviewed plan has SHA-256 `e0ed78d50e84465988d9f55d00874c2a243ccb02207f9bdc152141467233f83d`.
The manifest is a different record and is not one of the 71 files.

The inputs include the same 49 published source files, twelve inputs to construct X2-Y and ten records for the two assemblies.
Those ten records contain the X1-Z assembly, its selected metadata, recipe and two requests.
They also contain the approved synthetic base, two numerical fixtures, notices and a source map.
Preserve the initial 71-file candidate and all evidence of preparation failures. Only the reviewed successor is approved.

Copy the X1-Z file with the same bytes. Its SHA-256 is `794a9115892a7c5e6b20021a5492705be23d8b17be3fbd78eb95c925d500af35`, with 392,792 bytes.
Construct only the new X2-Y ZY assembly at station `267.23290043721454 mm`, from the specified recipe and requests.
The new file must contain 33 components. After you construct the file, measure its actual hash and byte size.

Before you admit the file, get a `PASS` result from an independent review of the constructed assembly.
This decision gives no future hash and accepts no constructed assembly.

**Review and decision sequence:** Richard is the project owner and decision authority. `/root` gave the exact scope to the owner.
`/root/to001_heel_domain` prepared the input and source evidence for the two assemblies. `/root/rea_bc_object_model` prepared the entry to construct X2-Y.

`/root/to001_heel_quality` independently reviewed the successor, the numerical source evidence, all 71 identities and the handling plan.
The reviewer did not author those items. The specified handling review reports no remaining preparation finding.
It gives sufficient source evidence for this handling decision, not a native test result.

The owner then gave approval for the exact manifest and conditions. The panel outcome is **Proceed with bounded conditions**.
This records the actual review sequence. It does not claim that a panel met at a different time.
The paragraph below copies the first paragraph from the owner statement. The decision register preserves the complete owner statement.

> Approved: the exact reviewed ZY handling extension for 71 inputs, 4,009,495 bytes, bound to manifest SHA-256 "3ff851541917e251809a5512348ae234b7499adca203bf4bde4263359d74667d".

The owner-decision receipt has SHA-256 `00e91e606417d0f78c65e2c06aae1132213dc3c61d449087907cd0e63e298acc`.
It preserves `/root`'s transcription of the latest user statement. It claims no independent retrieval from a conversation API.

**Required tests:** The combined scope contains two assemblies and four source positions: X1-Z and X2-Y, each with its two named rails.
The native tests must compare 26 independent source frames, 182 scalar values and 66 components.
They must do checks of two assembly objects, 66 contained component shapes and 66 related child shapes in the display.
They must also do these checks:

- Save/reload and Undo/Redo.
- Failure at the last X2 child and complete rollback.
- Source preservation and unrelated objects.
- Preview disposal.

The twelve finite record/path checks use six different rail polylines. The initial 168 records, labels and key values stay the same.

The GUI tests must show the two assemblies and select an actual face in each context with its different source identity.
If the two shared context layers stay in use, do checks of the 68 visibility states. This decision gives no authority for a new layer design.
The GUI tests must do checks of a late failure and disposal. They can use the independently reviewed native shape comparisons.

The image scope is one `to-zy-readiness.png` from an empty document and five full-test images:
`to-zy-overview.png`, `to-zy-X1-selected.png`, `to-zy-X2-selected.png`, `to-zy-layer-hidden.png` and `to-zy-rollback-restored.png`.
The two selected views must show closeups of their contexts. No pane or other object can hide those contexts.

**Publication and failure outputs:** Use only the current public `Richard-Gnitnub/tracktemplate` destination and reviewed GitHub execution routes.
The usual output scope contains the one new assembly file, selected typed results, declared images and current execution, resource and cleanup records.
All eight raw face files from `PASS` results stay temporary. Publish only their permitted identities, counts and status.

If a specified generator request gives a `FAIL` or invalid result or a timeout, stop immediately.
Only the first such request's original stdout, stderr, identity and available process record are permitted at the specified paths in the approved plan.
Record their byte sizes and hashes. Do not run the remaining requests. Do not invent a missing process record.

If the native operation gives a `FAIL` or incomplete result, preserve `native-x2/components/component-results.json` and `native-x2/ZY.failure.txt` if available.
Before cleanup, preserve the inner cause and original neutral-path failure trace. This gives no authority to publish other raw output.

Keep the corresponding source and notices available while the assembly files stay available. Preserve Martin Wynne/OpenTemplot attribution and applicable GPL recipient rights.
Keep the `GPL-3.0-or-later` source notices and previous source classifications. The research classification adds no licence restriction.

GitHub Actions diagnostics stay available for 30 days. Before cleanup, an independent reviewer must validate the USB copies on a different device. The source obligation does not end after 30 days.
The [licensing boundary](../LICENSING_BOUNDARIES.md#phase-9a-reference-only-research) and [provenance record](../PROVENANCE.md#phase-9a-research-input-provenance) keep their authority.
This project decision supplies no third-party permission and gives no `project-cleared` status.

**Execution limits and necessary conditions:**

| Control | Required limit or evidence |
| --- | --- |
| Native tests and work to construct the assembly | 4096 MiB, CPU 100%, 128 tasks and zero swap. Checks before this work: 90 seconds. Full test: 7200 seconds. |
| Deadline to construct the assembly | One total 7200-second deadline applies to compilation, all eight generator calls and the native operation to construct the assembly. Each subprocess gets only the remaining time. |
| GUI display | 256 MiB, CPU 25%, sixteen tasks and zero swap. The `readiness` stage has 190 seconds. The full stage has 7300 seconds. |
| Installation and reserve | Keep the current nine-minute installation limit, 8192 MiB reserve and 140-minute job limit with time for the last checks. |
| Compiler | Before you construct the assembly, validate the hosted compiler identities. These include `fp-compiler-3.2.2`, `fp-units-rtl-3.2.2`, version `3.2.2+dfsg-32`, the driver, backend, configuration and RTL. |
| Output sizes | The entry has no maximum byte size per request. Time and resource limits are not byte limits. Preserve the current transport limits. Do not remove data from the original failure evidence. |

| Due risk and condition | Owner and deadline |
| --- | --- |
| `PR-06`, `PR-07`, `PR-21`: Keep exact source, notices, selected input identities and output restrictions. If the intended use does not agree with a known restriction, stop. | Change owner and independent rights reviewer, before transfer and while the assembly files stay available. |
| `PR-13`: Preserve all original inputs, failures and reviews. Before dependent stages and cleanup, an independent reviewer must validate the copies in this scope. | Change owner and independent reviewer, before each dependent stage. The overdue monthly restore test stays necessary. |
| `PR-22`: Keep different author and reviewer roles. Bind exact executable identities, controls, input checks, CI, integration, recovery and publication readback before execution. | Change owner and independent reviewer, before the workflow starts. Review the constructed assembly before you admit the new file. Review actual native results before GUI execution. |

These conditions preserve the current controls. No risk closes and no control-effectiveness assessment changes. The specified handling review reports no unresolved dissent.
The code and execution-control identities stay `Pending`. The owner decision supplies no missing engineering evidence.

Do not publish other chair files, the upstream archive or the full private catalogue. Do not publish operator documents, private paths, credentials or production exports.
Do not publish full native reports, intermediate assembly files or raw arrays. Only the specified records for failures above are permitted.

**Current state:** The routes have 126 represented source positions and 21 exclusions. Another 21 source positions stay unresolved.
This decision does not increase the total to 128 represented source positions.

The completed XA/AA/CD/DD four-assembly evidence stays the same. No physical-fit, production, rights-clearance, performance, release or phase-exit acceptance follows.
Phase 9B stays `Open` at 3/6. Exits 9B-1, 9B-3 and 9B-6 stay `Pending`. D-P6-008 stays `Deferred — unmet`.

LMS stays paused. The historical `2/2` record, D-P9-019 repair authority and finite documentation limits stay the same.
PR-13 stays open and overdue. Copies in this scope do not prove a complete backup of all worktrees or a monthly restore result.

**Proof/provenance:**

| Record | SHA-256 |
| --- | --- |
| `next-zy-handling-independent-review.json` | `06ffb66536e461885e501b1cc48b4e3110e717d2ee42c4fc8d02e89d7fc32461` |
| `next-x2-zy-generation-successor-independent-review.json` | `d2b75602430c6d3a1e8d79ef5581c484ce8efbcd2b23dfeef22b774c37700fd3` |
| `independent-source-review.json` | `9e9ffc2a66d92d1480f822e1db7fd89ad6036002f0c55a7d759ab0254af4f3f7` |
| `source-completion-review.json` | `069107aa90a97b5503e4abc4991667d61f3f768a26469cfc3727e57620a4e405` |

## D-P9-030 ZY check of the replacement FreeCAD host profile — 2026-11-28

<a id="to-zy-replacement-readiness-panel"></a>

The project owner gave this instruction on 2026-11-28.

> I authorise the exact replacement for ZY on GitHub only. Record the decision and get independent review. Run one ZY generation readiness check once CI and preservation pass. Keep existing limits. No retry, matrix or construction yet.

For the ZY `readiness` check, use the replacement host profile for FreeCAD 1.1.4 on GitHub.
This host profile has CPython 3.13.16, Qt and PySide6 6.11.3, OpenCASCADE 7.8.1 and SIM Coin 4.0.10.

| Package | Exact Flatpak commit |
| --- | --- |
| FreeCAD application | `b7e0947f142c4e263d2cf950a7decb5a96f7243b0bf5adc9fda60d8e8d1eb811` |
| KDE 6.11 runtime | `2c059c881e5059ea801dc963cc970b83d775de03b98e9f570b31790e1f92ab5d` |

Do one `readiness` check for `to-zy-generation` on protected `main`.
Use only run attempt 1.

Before the check starts, get an independent review of the source.
Make sure that CI gives a PASS result for the same source.
An independent reviewer must verify the separate backup before the check starts.

Use the 71 inputs that [D-P9-022](#to-zy-handling-panel) identifies.
Use the limits in that decision for processing, resources and output.

Check the Flatpak commits, the compiler and the input identities.
Start FreeCAD with no open documents.
Check the exact host profile in this session.
Check cleanup after the session.

Preserve the result.
Verify the files that GitHub Actions keeps for 30 days.
An independent reviewer must verify the result and the separate USB copy.
Stop after the reviewer verifies the result and the copy.

This decision gives no authority to repeat the check, run the host matrix, construct a model or place a model.
Use the [default compatibility contract](../contracts/phase1-compatibility.json) for other operations.

The change owner uses protected `main` `dcb326e531bde7d861ce4a316776dd00dab297e8` as the source baseline for this review.
Richard is the project owner who makes this decision.
Two independent reviewers, `zy_governance` and `zy_minimum`, checked the authority and conditions for the check.
They use the same workspace as the change owner.

The [reviewed FreeCAD check](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/46163580255) gives installation and GUI evidence for this replacement.
The project keeps the result of the [host matrix failure](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/46184398201).

The result of the ZY check and the independent review of the exact change are Pending.
The panel recommendation is **Proceed with bounded conditions**.

| Due risk | Action and owner |
| --- | --- |
| `PR-06`, `PR-07`, `PR-21` | Before transfer, the change owner and independent reviewer check the input identities, permitted outputs and source obligations in D-P9-022. |
| `PR-13` | Before the check starts, the change owner preserves the candidate and inputs. An independent reviewer verifies the separate copies. After the check, the change owner preserves the result. The independent reviewer verifies that copy before anyone uses the result. |
| `PR-22` | Before the check starts, the change owner and independent reviewer check the exact source, host profile and controls. The reviewer verifies the result after the check. |

Phase 9B is Open at 3/6. The compatibility contract lists five qualified host profiles.
The [decision register](gate-decisions.json) has the exact owner statement.

## ZY inputs on GitHub — 2026-11-28

This Level 2 change is for the `readiness` check of `to-zy-generation`.
The check is part of the work for Exit 9B-3.
The [first check](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/46190023044) stopped before FreeCAD started.
The GitHub API gave `HTTP 403`.
The values of `X-RateLimit-Limit` and `X-RateLimit-Remaining` were 60 and 0.

To get the ZY input file, the workflow uses `GITHUB_TOKEN` with `contents: read` for two `GET` operations at the GitHub API.
If the GitHub API gives a permitted `Location` value, the workflow uses that value to get the file without `GITHUB_TOKEN`.
If the `SHA-256` value of the file is different from the approved value, the workflow stops.

The project owner gives project authority for one new `readiness` check.
Before the check, get PASS results from the tests in standalone Python and from CI for the same source.
Do the tests in standalone Python without a network connection.
Get an independent review of the change. An independent reviewer must validate the recovery copy.

Use the input files and limits in [D-P9-030](#to-zy-replacement-readiness-panel).
Do the check once on protected `main` with `github.run_attempt == 1`.
Preserve the result as D-P9-030 requires.
Do not run the host matrix. Do not construct a model.

## D-P9-031 X2-Y ZY construction on GitHub — 2026-11-28

<a id="to-zy-native-construction-panel"></a>

The project owner authorises one run to construct the specified X2-Y ZY assembly.
Use the `native` stage of `to-zy-generation`.
Use the Ubuntu 24.04 runner.
Use protected `main` in `Richard-Gnitnub/tracktemplate`.
Use run attempt 1.

> I authorise the ZY-only update. Bind the tested runtime, readiness at 9343c5e and exact compiler record. Keep existing limits. Get independent review, then run construction once checks pass. No retry, matrix or general runtime admission.

Use the Flatpak commits and the exact host profile in [D-P9-030](#to-zy-replacement-readiness-panel).
The [`readiness` check for run 46195550960](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/46195550960) gave a PASS result at commit `9343c5e22cac26a5829e66a560f35d776ab6b553`.
The independent review and preservation checks also give PASS results.
Use the default compatibility contract for other operations.

Use the same 71 inputs.
Check that the archive and manifest have the approved identities.
Keep the limits, output rules and source obligations in [D-P9-022](#to-zy-handling-panel).
Before you construct the assembly, check the exact host profile.
Use the approved geometry inputs.
Do the same geometry operations.

Get `evidence/compiler-readiness.json` from GitHub Actions artifact `15283268276` for run `46195550960`.
Before you use the file, check the identities of the artifact and the file.
The file has 221,459 bytes. Its SHA-256 value is `402997c0026a1b0cefaa6612eafcb531fc6fbdeceed2e02f47392369b6a49f66`.
Before you construct the assembly, check the installed compiler against this file.
Keep the original time limit for the readiness artifact in GitHub Actions.

Before the run, get an independent review of the change.
This review must examine how the exact new commit uses the readiness evidence.
Get a PASS result from CI for that commit.
An independent reviewer must check the recovery copy and the controls for the run.

After the run, get an independent review of the result.
An independent reviewer must check the separate copy on the USB device.
Keep the evidence from the construction run in GitHub Actions for 30 days.

**Safety/risk panel**

Richard is the project owner. He made the decision.
The change owner is `/root`.
`/root/authority_audit` did an independent review of the evidence and authority in the same workspace.
The panel reviewed the preserved readiness result, the refusal from the offline check at `9343c5e` and the construction scope.
The construction check at `9343c5e` needs the previous host profile.
The evidence contains this refusal.

The recommendation is **Proceed with bounded conditions**.
The independent reviewer found no conflict in this bounded decision.
The construction result is Pending.
The risk register and control assessments stay the same.

| Due risk | Action and owner |
| --- | --- |
| `PR-06`, `PR-07`, `PR-21` | Before transfer, the change owner and independent reviewer check the input identities, output rules and source obligations in D-P9-022. |
| `PR-13` | Before the run, the change owner preserves the exact source, inputs and controls. Before the run, an independent reviewer checks these copies. After the run, an independent reviewer checks the separate copy of the result. |
| `PR-22` | Before the run, the change owner and independent reviewer check the exact source, CI, readiness evidence, compiler record and controls for the run. |

Stop after this run.
Do not run it again.
Do not run the host matrix.
Do not place the assembly.
General host qualification and model admission stay Pending.
Phase 9B stays Open at 3/6. Exit 9B-3 stays Pending.

## REA B8 rail ends — 2026-12-02

This Level 2 result gives evidence for Exit 9B-3.
[D-P9-019](#rea-bc-scope-panel)

For REA B8 on a straight centreline, the caller can select
`templot-556b-b8-normal-free-end`.
With this input, the turnout operation returns temporary geometry.
The geometry uses the eight rail ends from Templot 556b.
The previous module limit includes the full E2 timber.
[Shared turnout adapter](../../tracktemplate/compatibility/rea_turnout.py)

Five tests in standalone Python give a `PASS` result.
The tests calculate source values with a different method.
They compare the eight rail ends with these values.
The tests check the optional E1 and E2 timbers and the host limit.
The tests check the turnout and crossover results when the caller does not
select the new input.
[Tests for the rail ends](../../tests/validate_rea_b8_rail_ends.py)

## REA B8 rail-end selection — 2026-12-02

This Level 2 result gives evidence for Exit 9B-3.
[D-P9-019](#rea-bc-scope-panel)

For REA B8 on a straight centreline, a person can select
**Normal B8** in **Rail ends**.
The document contains the profile identity in version 3 of the source
intent record.
The display uses the rail ends that TrackTemplate calculates.
[Turnout controls](../../tracktemplate/ui/rea_trackwork_editor.py)

Five tests in standalone Python give a `PASS` result.
The tests compare the eight rail ends before and after they read a copy of
the document data.
They also examine versions 1 and 2 and the **Inherited** selection.
If an error occurs during a change, the tests make sure that the document
data and display stay the same.
The FreeCAD GUI check stays Pending.
[Tests for the rail-end selection](../../tests/validate_rea_b8_rail_end_editor.py)

## D-P9-032 B8 GUI checks on GitHub — 2026-12-02

<a id="rea-b8-hosted-validation-panel"></a>

The project owner gives authority to use the specified FreeCAD replacement for B8 on GitHub.
The owner gave this instruction in reply to the test conditions for `REA-B8-RAIL-END-GUI-001`.

> I approve

Use `rea-b8-rail-ends` on `agent/b8-rail-end-editor` in `Richard-Gnitnub/tracktemplate`.
Use GitHub Actions with Ubuntu 24.04 X64.
Start the `readiness` test one time.
Only after all the `readiness` checks below give PASS results, start the `gui` test one time.
Use `github.run_attempt == 1` for each test.

Use FreeCAD 1.1.4 with CPython 3.13.16, Qt and PySide6 6.11.3,
OpenCASCADE 7.8.1 and SIM Coin 4.0.10.
Use `xcb` as the Qt platform. Use `llvmpipe` for OpenGL.

| Package | Exact Flatpak commit |
| --- | --- |
| FreeCAD application | `b7e0947f142c4e263d2cf950a7decb5a96f7243b0bf5adc9fda60d8e8d1eb811` |
| KDE 6.11 runtime | `2c059c881e5059ea801dc963cc970b83d775de03b98e9f570b31790e1f92ab5d` |

Use the public inputs and test limits in `hosted-check-scope-draft.json`.
The SHA-256 of this record is `baef62b3937ba41158ccba7ddcd0f47c9410d6939569443fd5b987317c0c88f8`.
Check the exact source and input identities. Use no external or private inputs.
Before each test starts, check that at least 8192 MiB of memory is available.
Use zero swap. Use `timeout-minutes: 45` for each test.
The installation limit is 570 seconds.

| Process | Memory, CPU and task limits | `readiness` time limit | `gui` time limit |
| --- | --- | ---: | ---: |
| FreeCAD | 4096 MiB, 100%, 128 tasks | 90 seconds | 900 seconds |
| Display | 256 MiB, 25%, 16 tasks | 190 seconds | 1000 seconds |

Check for `tests = 1` and `skips = 0` in each result.
The `readiness` test opens one empty document. Its result must show `geometry_builds = 0`.
The `gui` test uses one straight B8 turnout. Its result must show `geometry_builds = 4`.

Use the [test and evidence controls](../../tools/hosted_l1_gui_validation.py) for these checks.

1. After the test selects **Normal B8**, compare all eight rail ends.
2. Use `saveAs` to write the document.
3. Use `closeDocument` to close the document.
4. Use `openDocument` to open the document again.
5. Select **Rebuild display**.
6. Compare all eight rail ends again.
7. Select **Inherited**.
8. Compare the data and display with their initial values.

Keep `b8-rail-end-readiness-panel.png`, `b8-rail-ends-restored.png`
and the permitted results and diagnostics in GitHub Actions for 30 days.
Do not publish the temporary FreeCAD document, source archives, operator documents,
exports or private inputs.

### Safety and risk panel

Richard is the project owner who makes the decision. The change owner gives
 the limits of the work. An independent reviewer checks the limits and evidence before each test starts.
Use the [B8 editor result](#rea-b8-rail-end-selection--2026-12-02),
the [replacement host evidence](#to-zy-replacement-readiness-panel)
and the record that gives the test conditions for this assessment.
The panel recommendation is **Proceed with bounded conditions**.
The B8 GUI result is Pending.

| Due risk | Action and owner |
| --- | --- |
| `PR-06`, `PR-07`, `PR-21` | Before each test starts, the change owner and independent reviewer check the exact inputs and permitted outputs. |
| `PR-13` | Before each test starts, the change owner preserves the candidate and inputs. The independent reviewer checks the copy on the other device. After each test, the reviewer checks the result and its copy on the other device. |
| `PR-22` | Before each test starts, the change owner and independent reviewer check the exact source, host profile and controls. Check the CI PASS result for that source. Before `gui` starts, the independent reviewer checks the `readiness` PASS result for that source. The reviewer checks preservation of that result. |

If a necessary check gives a FAIL result, stop.
If cleanup is incomplete, stop.
If necessary evidence is missing, stop.
Keep the evidence for FAIL results.
This decision gives no authority to repeat a test or use a host matrix.
It gives no authority for host-profile qualification, output clearance or phase acceptance.
Phase 9B stays Open at 3/6. Exit 9B-3 stays Pending.

## D-P9-033 B8 evidence file check on GitHub — 2026-12-02

<a id="rea-b8-evidence-file-panel"></a>

The project owner gave this instruction for the B8 change and tests.

> perfect, lets do that

In [GitHub Actions test `46919426686`](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/46919426686),
the FreeCAD `readiness` test gave a PASS result.
GitHub Actions did not find the primary file ID 220 milliseconds after it completed the primary `upload-artifact` operation.
The cause of this failure is not known.
An independent reviewer verified that a subsequent copy for the same ID had the SHA-256 in the `upload-artifact` record.
The published summary shows `INCOMPLETE`.
The job did not verify the primary file or complete the necessary cleanup checks.
Keep the initial result, the copies on the other device and the independent reviews.

For `rea-b8-rail-ends`, when the primary `upload-artifact` step gives a `success` result, wait for two seconds.
When the wait gives a `success` result, use the same `artifact-id` for the `download-artifact` step.
Keep the [inputs, limits and evidence checks in D-P9-032](#rea-b8-hosted-validation-panel).

### Safety and risk panel

The panel recommendation is **Proceed with bounded conditions**.
Before the change owner starts a test, an independent reviewer checks the source and validation evidence.
Before each test, make sure that CI gives a PASS result for the exact source.
Before each test, an independent reviewer checks the backup copy on the other device.
Start one new `readiness` test on GitHub. Use `github.run_attempt == 1`.
After `readiness`, an independent reviewer checks the result and the copy on the other device.
When all `readiness` checks give PASS results, start `gui` one time at the same commit.
Use `github.run_attempt == 1` for `gui`.
After `gui`, an independent reviewer checks the result and the copy on the other device.
Apply the stop conditions and exclusions in D-P9-032.
Phase 9B stays Open at 3/6. Exit 9B-3 stays Pending.

## REA B8 rail ends on GitHub — 2026-12-02

<a id="rea-b8-hosted-rail-end-result"></a>

This result gives evidence for the straight B8 turnout.
The limits of [D-P9-032](#rea-b8-hosted-validation-panel) apply.
Exit 9B-3 stays Pending.

[CI `46923183700`](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/46923183700)
gave 198 PASS results at `6326808b720bc310ba97ce895bdf5033fbd099e4`.
The [`readiness` test `46925094576`](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/46925094576)
and the [`gui` test `46926367981`](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/46926367981)
gave PASS results at the same commit. Each test had `run_attempt` 1.

The `gui` test compared all eight rail ends with the specified source data before `saveAs`.
This check gave a PASS result.
The test used `saveAs`, `closeDocument`, `openDocument` and **Rebuild display**.
After the test selected **Rebuild display**, all eight positions were the same as before `saveAs`.
After the test selected **Inherited**, the turnout data and display
were the same as before the test selected **Normal B8**.

Each `download-artifact` step used the `artifact-id` from its `upload-artifact` step.
The checks of `evidence.tar` and `publication.tar` gave PASS results.
Cleanup gave a PASS result.
The independent review and independent preservation gave PASS results for each test.

The [initial result `46919426686`](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/46919426686)
keeps its `INCOMPLETE` status. The project keeps its evidence and independent reviews.

<a id="transition-performance-budget-panel"></a>

## D-P9-036 Limits for the transition test on Track 2 — 2026-12-03

Richard accepts limits of **60 ms for Edit** and **160 ms from Edit to the end of Export**.
Use these limits for the `wall_ms` measurements in this test only. Exit 9B-6
stays Pending. Phase 9B stays Open at 3/6.

The test on GitHub used `Entry` and `Exit` on Track 2 in the `SET-001` fixture.
The test used FreeCAD 1.1.4 and commit `a85d631026850d99e94c040f16029415dc5cb48f`.
The `TrackTemplate transition editor` was open at the start of the measurements.
The test changed `Exit` from 420 mm to 360 mm. The `Entry` value stayed at 300 mm.
`Validate` used 0.05 for `exact_chord_error_mm` and 64 for `exact_maximum_segments`.

The measurement stopped when `Export` gave a result. `Export` made a DXF file and its manifest.

| Wall time | Limit for this test | Maximum from three processes |
| --- | ---: | ---: |
| Edit | 60 ms | 58.113370 ms |
| Edit to the end of Export | 160 ms | 156.165223 ms |

Each of the three processes gave a PASS result for `Validate`, `Export` and cleanup.
The limits apply only to the cold journeys. The measurements for the limits do
not include setup, `readiness` or warm cycles. The project has no approved limit
for the nine measured warm cycles.

Richard was the project owner. The implementing agent collected the evidence.
An independent reviewer examined the limits, the evidence and the risks.
The panel recommendation was **Proceed with bounded conditions**.
The risk review result agrees with the panel recommendation.

Richard used the measurements from the three processes to set the limits.
The check against the limits uses the same measurements. The evidence gives
results for one GitHub system and one Core workflow.

> Approved

This decision applies to the two limits. PR-15 and QA-R04 stay Open.
D-P6-008 stays Deferred — unmet. Before a decision on Exit 9B-6, examine which
tests are necessary for that exit. This decision gives no authority for a new
test or for general use of the host profile.

The [measurement test on GitHub](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/47279680172)
gave a PASS result on the first attempt. The `artifact_id` in the review is `15815013272`.
The `evidence.tar` file has SHA-256 `1d7bc6fcac0e21e8a08aace5cef85b9d87091cc5344569e8c7f1c16ab4e5c6f8`.
The independent review of the measurement result gave a PASS result. The checks
of copies on different devices gave PASS results. The independent review file
has SHA-256 `1d5662af2edeb7927894f9a9915863a9cff49b5f89bed9fac07c415e2698da57`.

## Core Generate format controls

In the `Core Generate` window, the user can select one type of export file.
When the user selects a type, the other check boxes become unavailable.
When the user selects the same check box again, the window shows no selection.
The user can then select any available type.

If the settings select only one type and that type is available, the
window keeps the selection. The window shows no selection for new settings,
settings with more than one selected type, or settings with an unavailable
selected type. If export is off, the user can make the model without output
files. If export is on, the user must select one type.

One operation makes the selected output files and the dependency JSON file
available together. The CSV file stays optional. The tests without FreeCAD
give `PASS` results. One check on GitHub is necessary for the controls and
one DXF export (see the [validation policy](../VALIDATION.md#validation-execution-location)).
Each measurement is for its recorded test. Exit 9B-6 stays Pending.

## Core Generate DXF workflow check

The DXF test stopped at `route-load` before it opened the `Core Generate`
window. The fixture and cleanup checks gave `PASS` results. An independent
review found the same result and no differences between the copies of the
evidence.
[GitHub run `47344273690`](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/47344273690)

A test without FreeCAD used the unchanged B15 source and the B16 adapters.
One adapter used a B16 function for `validate_production_export_request`.
The other adapter stopped because the function was different from the B15
function. The adapter that sets the function now gives an error if a
`Core Generate` export request contains more than one type of file.

One DXF test on GitHub is necessary to examine the check boxes and the
output files.

<a id="phase-9b-exit-6-acceptance-panel"></a>

## D-P9-037 Phase 9B Exit 6 acceptance panel — 2026-12-04

Richard accepts Exit 9B-6 as Evidenced and owner-accepted. The Track 2
transition test in the `SET-001` fixture supplies the evidence for this
acceptance. The exact criterion stays unchanged.

> Do you approve formally closing 9B-6 on that basis and opening the decision PR?

Richard gave this answer on 2026-12-04.

> I do

The test used the FreeCAD 1.1.4 build in D-P9-036 and commit
`a85d631026850d99e94c040f16029415dc5cb48f`. The transition editor was open
at the start of the measured time. The measured time stopped at the end
of `Export`. The three processes ran on one GitHub system.
Each process gave a `PASS` result for validation, DXF output and cleanup.
[GitHub run `47279680172`](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/47279680172)

| Wall time | D-P9-036 limit | Maximum from three processes |
| --- | ---: | ---: |
| Edit | 60 ms | 58.113370 ms |
| Edit to the end of Export | 160 ms | 156.165223 ms |

Richard used these cold results to set the two limits. The same results
show that the test meets the limits. The processes also gave nine results
from warm cycles. These nine results have no approved limit. The code for
the measured Track 2 workflow is the same at protected `main`
`8c33e4cb67d38676e656864ecb2d6bc7ed253527`.

The `Core Generate` tests measured one type of file at a time.
The tests give one time for each of the four types of file. Use each time
as the value to decrease in future performance work.
[GitHub run `47294594134`](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/47294594134)

| Type of file | Wall time |
| --- | ---: |
| DXF | 4.741 s |
| SVG | 5.471 s |
| STL | 5.062 s |
| STEP | 6.834 s |

The DXF test after these measurements validated operation of the check
boxes and the DXF output files.
[GitHub run `47349183768`](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/47349183768)

Richard is the project owner and panel chair. The independent reviewer
`checkbox_independent_review` examined the evidence and risks. The reviewer
did not author this record. The reviewer agrees with the panel recommendation
**Proceed with bounded conditions**.

The reviewed cold results are sufficient for this exit. New tests can
compare times for the same workflow or measure different workflows.
The [risk register](risks.json) keeps PR-15 and QA-R04 Open.
D-P6-008 stays Deferred — unmet. Richard must accept evidence that meets
D-P6-008 before Phase 10 beta acceptance.

Phase 9B is Open at 4/6 under D-P9-012, D-P9-015, D-P9-017 and D-P9-037.
Only Exits 9B-2, 9B-4, 9B-5 and 9B-6 are Evidenced and owner-accepted.
Exits 9B-1 and 9B-3 stay Pending. All six criteria stay unchanged.

This decision uses the reviewed results. The results give no performance
values for all types of file on the current build. The decision gives no
authority for a new test. The decision gives no authority for general use
of the host profile, output clearance or a release.

Open one draft pull request for this decision. CI validates the exact `HEAD`
of the branch. Stop for integration authority after CI gives a `PASS` result.

## B8 heel chairs in the REA editor

The **Preview B8 heel chairs** control is for a straight, left-hand
**Normal B8** turnout in the facing direction. The switch toe must be at
1500 mm along the host. The rail and timber guides must agree with the
guides in the selected file.
[REA editor](../../tracktemplate/ui/rea_trackwork_editor.py)

TrackTemplate compares the hash of the selected file with the recorded hash
of the 20-chair FreeCAD file. If the hashes agree, TrackTemplate reads six
shapes directly from the selected file. A separate document shows the four
chairs at S9 and S10 with the rail and timber guides. The new document uses
the chair positions from the earlier fit. An independent review examined
that fit. The source file and turnout stay unchanged.

Nine tests without FreeCAD give `PASS` results. The current calculations
give the same points as the earlier fit record for all 30 rail guides and
32 timber guides. The editor test in FreeCAD and the save/reopen check
of the new document stay Pending. Exit 9B-3 stays Pending.

## B8 heel chair preview in FreeCAD — 2026-12-04

The first test opened a separate document with `Preview B8 heel chairs`
in the REA editor. The test gave a `FAIL` result after it opened the saved
file again. When `saveAs` changes the filename, FreeCAD sets the document
label to the filename without the extension. The first test used the
earlier label for its check. The project keeps the first result and its
evidence.
[FreeCAD source](https://github.com/FreeCAD/FreeCAD/blob/4fd3bf320d9566a27e60069fc8387448aaa3a094/src/App/Document.cpp#L1670-L1680)

The corrected test used the same editor control and gave a `PASS` result.
The test opened the saved file again and found four chairs, 132 solids
and two guides. For each of the six objects, the maximum difference
between its initial position and its position in the saved file was 0 mm.
The source turnout and the 20-chair file stayed unchanged. The cleanup
check gave a `PASS` result.

The test limits were 4 GiB of memory and five minutes. The check of the
result copy on a separate device gave a `PASS` result. Exit 9B-3 stays
Pending.

## B8 S11 and T1 chair positions in the REA editor

The **Preview B8 S11–T1 chairs** control uses the rail geometry of a
**Normal B8** turnout on a straight alignment. The turnout uses the
**Left-hand** and **Facing in host travel direction** options. It calculates
the positions of four L1 chairs on S11 and four on T1. If the selected L1
file has the recorded hash, a new document shows the eight chairs
with the lines for the rails and timbers. The source turnout stays unchanged.

The tests without FreeCAD check the eight chair positions. These tests
also check the positions of the four groups of parts that attach each
chair to its timber. The tests include a change of alignment position and
direction.

A test in FreeCAD must check the fit of the chairs. It must also check
the document after FreeCAD writes the file and opens it again.
Exit 9B-3 stays `Pending`.
[Tests without FreeCAD](../../tests/validate_b8_heel_closure.py)

## B8 S11 and T1 in FreeCAD — 2026-12-04

One local test used **Preview B8 S11–T1 chairs** in the REA editor.
Each chair base was fully in the area between the lines for its timber.
Each of the eight points for the rails was on its chair seat.
The checks of these positions and of clearance between the chairs gave
`PASS` results.

FreeCAD wrote the file and opened it again. The file contained eight chairs
with 184 shapes of type `Solid`. The file also contained two objects with
the lines for the rails and timbers. The source turnout and the L1 file
did not change. The cleanup check gave a `PASS` result. The project keeps
the result on two devices.

Clearance between the chairs and solid rails stays `UNVERIFIED`.
Exit 9B-3 stays `Pending`.

## B8 chairs from T2 to T10 in FreeCAD — 2026-12-04

The **Preview B8 T2–T10 chairs** control made a new document with
32 S1 chairs, two L1 chairs and two S1J chairs. The S1J chairs are on
the two closure rails at T10.

The first check without FreeCAD showed key material in the rail model
at depths of more than 0.005 mm. The control moves a copy of the
Code 75 rail 0.00867 mm in the direction of the keys. The control uses
the copy to cut the keys. It uses the same rail paths, joints, timber
positions and source files.

The FreeCAD checks of all 36 chair bases and 16 rail seats gave `PASS`
results. At each of these positions, the rail foot touched its seat on an area
of more than 2.36 mm². The intersection volume of the rail and chair
shapes was 0 mm³. FreeCAD wrote the file and opened it again.
The file contained 634 shapes of type `Solid`. Cleanup gave a `PASS` result. The
project keeps the result on two devices.

The checks with solid rails used only these 16 positions.
Exit 9B-3 stays `Pending`.

## B8 chair positions from S11 to T10

The command `preview_b8_heel_and_closure_chairs` uses the selected turnout record to calculate the rail and timber lines.
It prepares one FreeCAD document for 44 chair positions.
One object contains the rail lines. One object contains the timber lines.
The command uses the initial key shape at S11 and T1 and the new key shapes at T2–T10.

Tests without FreeCAD found the same 44 chair positions as the earlier commands.
One test changed the host settings. The command stopped before it made a document.

The FreeCAD test gave a `PASS` result.
FreeCAD wrote one file and opened it again.
The test found the same 44 chair positions, 818 solids and two objects for the lines after FreeCAD opened the file.
The test found no change to the source turnout or to the three copies of the chair files.

The project keeps the file and test evidence.
The project used the data on a different device to make an identical file.

Exit 9B-3 stays `Pending`.

## B8 chair positions from S11 to X5-B

The command `preview_b8_heel_and_closure_chairs` can include 16 chair assemblies from X1-Z to X5-B.
It reads the assemblies from the reviewed FreeCAD file.
The command compares the rail and timber lines in the file with the lines for the selected turnout.
It also checks for space between the two chair groups along the host alignment.

Tests without FreeCAD used data for 60 chair positions, 1,344 solids and two objects for the lines.
The checks gave a `PASS` result with this data.
One test simulated opening a file with a different chair label. The check gave the expected error.

The FreeCAD test gave a `PASS` result.
FreeCAD made one document, wrote the file and opened it again.
The test found the same 60 chair positions, 1,344 solids and two objects for the lines.
The test found space between the two chair groups.
The source turnout and the four input files stayed the same.
The cleanup checks gave a `PASS` result.

Exit 9B-3 stays `Pending`.

## B8 chair positions from S1 to X5-B

The command `preview_b8_heel_and_closure_chairs` can include the 20 chair assemblies from S1 to S10.
It reads the assemblies from the reviewed FreeCAD file.
The ends of the rail and timber lines have the same positions in the 20-chair and 60-chair files.
The space between the switch and closure chair groups along the host alignment is more than 5.228 mm.

Tests without FreeCAD used data for 80 chair positions, 1,876 solids and two objects for the lines.
The checks gave a `PASS` result with this data.

The five-minute limit stopped the FreeCAD test with a `FAIL` result.
FreeCAD wrote a file with 118 objects before the test stopped.
The test gave no result for the check that opens the file again and compares its objects.
The cleanup check gave a `PASS` result.

The project used the data on a separate device to make identical copies of the file and test records.

A second FreeCAD test opened an exact copy of the file from the first test.
The test found 80 chair positions, 1,876 solids and two objects for the lines.
The comparisons of geometry and position gave `PASS` results.
The test file stayed the same.
The cleanup check gave a `PASS` result.

The project used the data on a different device to make identical copies of the test records.

Exit 9B-3 stays `Pending`.

## B8 chair positions from S1 to X9

The command `create_b8_crossing_tail_preview` uses the 80-chair file from the previous FreeCAD test.
It adds 14 chairs from X6-C to X9.
The project uses the previous fit records for these chairs.
Checks without FreeCAD found more than 6.505 mm of space between the X5-B and X6-C chairs along the host alignment.

The FreeCAD test gave a `PASS` result.
FreeCAD wrote a new file and opened it again.
The test found 94 chair positions, 2,178 solids and two objects for the lines.
The geometry and position checks gave `PASS` results.
The source file stayed the same.
The cleanup check gave a `PASS` result.

The project used the data on a different device to make identical copies of the file and test records.

Exit 9B-3 stays `Pending`.

## B8 chair positions from J2 to X9

The command `create_b8_switch_front_preview` uses the 94-chair file from the previous FreeCAD test.
It adds two S1 chairs at J1 and two S1J chairs at J2.
Tests without FreeCAD found contact at all four rail seats.
The space between the J1 and S1 chairs was more than 6.587 mm along the host alignment.

FreeCAD wrote one file and opened it again.
The test found 98 chair positions, 2,256 solids and two objects for the rail and timber lines.
The geometry and position checks gave `PASS` results.
The input file stayed the same.
The cleanup check gave a `PASS` result.

The project used the data on a different device to make identical copies of the file and test records.

Exit 9B-3 stays `Pending`.

## B8 rail and timber solids

The function `add_b8_solid_context` uses the 98-chair file from the previous FreeCAD test.
It adds 16 rail parts and 32 timbers in two objects.
The rail parts use the saved paths and joints.
The timbers use the shapes from the saved file.

Checks without FreeCAD gave `PASS` results for the shape of each timber and the fit at the specified rail seats.
The checks also gave `PASS` results for the planed switch toes and the two joints between the closure rails and the wing rails.

The FreeCAD test gave a `PASS` result.
FreeCAD wrote one file and opened it again.
The file contained 98 chairs, 16 rail parts, 32 timbers and two objects for the guide lines.
The checks of rail ends, solid volumes, geometry and positions gave `PASS` results.
The input file stayed the same.
The cleanup check gave a `PASS` result.

A test used data on a different device to make copies of the output file and the test files.
The copies had the same data as the original files.

The output file has `reference-only` status.
Exit 9B-3 stays `Pending`.

## C9.25 T4 S1 preview

The REA B/C editor has a command to show one S1 chair at T4 on the main-side
stock rail. The command reads the stored data for a straight left-hand facing
C9.25 turnout with the 32 mm full exit profile. It checks the turnout data
before it makes a separate preview from the reviewed S1 model.

Tests in standalone Python checked the chair frame and three indexed fixing
frames against values from Templot5 revision 556b and the Code 75 rail dimensions.
The tests checked the editor command and showed that it stopped when the
turnout data changed. The [B8](#b8-rail-and-timber-solids) and
[C10](#s1-chairs-at-c10-positions--2026-10-21) records give earlier results.

The standalone Python results give evidence for
[Exit 9B-3](../PROJECT_PLAN.md#phase-9a-and-9b-exit-conditions).

One [hosted FreeCAD GUI test](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/47537493249)
gave a `PASS` result on attempt 1 with the specified FreeCAD 1.1.4 runtime.
The workflow commit was `2e8536c77aa4bbcd999a5b1d1dc3a5963042c57b`.
The application commit was `aa2f2e24e89f79e8fdfa7b9398590336050389a1`.

The editor made one T4 S1 preview with 17 solids and three indexed fixing groups.
FreeCAD reopened the saved turnout and rebuilt its display. The preview left
the saved file and turnout data unchanged.
The test stayed within the resource limits. The cleanup checks gave `PASS`
results. No documents stayed open.

GitHub keeps the [result artifact](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/47537493249/artifacts/15939847946)
for 30 days. The artifact contains one result record.
An independent reviewer checked the result. A second reviewer checked the copy
on a separate device.
The archive SHA-256 is `666dcbe4de0d0b73265088ebc3e322fabb3e4263ab5868c3baced639f9dfca14`.

## C12 BC chair position at X7-C

The shared REA workflow uses the stored data for a straight left-hand facing
C12 turnout with the full exit profile. The workflow prepares the BC chair
position at X7-C. The wing-chair timbers start at A. X7-C is the third of these
timbers. The source assigns chair code 26 to rail 3 with rail 2 as its companion.
The seat identifier is `BCSEAT`.

Tests in standalone Python compared the two rail stations with values from
Templot5 revision 556b. The tests checked that both wing flares span X7-C.
The workflow stopped when a rail guide was too short or the host data changed.
The tests found no change to the stored turnout or document history.

This result gives placement evidence for
[Exit 9B-3](../PROJECT_PLAN.md#phase-9a-and-9b-exit-conditions).
The [fit test](#c12-bc-chair-fit-at-x7-c) gives evidence for the BC model.

## C12 BC chair fit at X7-C

The fit test in standalone Python gave a `PASS` result for the BC chair at
X7-C. The test used the stored position on the straight left-hand facing C12
turnout. It used the base, two seats, six jaws and two keys from Templot5
revision 556b. It used the fixing shapes from the B8 checks at four positions.
The saved gauge faces set the position of the Code 75 rail sections.

Each of the four rails had at least 1.79 mm² of calculated contact with a
chair seat. The bottom surface of the chair base was at least 0.41 mm inside
the timber edges. The test put the greatest possible overlap between a rail
and a chair part below 0.010 mm. The limit was 0.05 mm. The rail paths and
timber position stayed the same.

The two earlier attempts stopped at rail-guide checks. The local files in
`tmp/c12-bc-offline/` contain those results and the `PASS` result.
This test gives fit evidence for
[Exit 9B-3](../PROJECT_PLAN.md#phase-9a-and-9b-exit-conditions).
The [local FreeCAD result](#c12-bc-chair-preview-and-save-and-reopen-at-x7-c)
gives preview and save and reopen evidence.

## C12 BC chair preview and save and reopen at X7-C

One local FreeCAD 1.1.4 GUI test gave a `PASS` result for the BC chair at X7-C.
The test used the reviewed fit geometry and application commit `a208877`.
It used the shared workflow on a straight left-hand facing C12 turnout with
the full exit profile.

The separate preview document had 43 solids, four fixing groups and two
guide layers. Each fixing group had four solids. FreeCAD opened the saved
turnout again and rebuilt its display. The preview had the same shapes and
positions after FreeCAD opened it again. The saved turnout and its data
were the same after the preview.

The project owner gave authority for one local test with the guard.
The guard set a 4 GiB memory limit and a time limit of five minutes.
The test time was 28 seconds. The maximum memory use was 708.1 MiB.
The guard gave a `PASS` result for cleanup. An independent reviewer checked both saved files
and the copy of the evidence on a separate device. The result manifest SHA-256
is `8c9edc089381d2169fcedd85c5b3d08c95d0492f3491e84be59885cda8eb2e7e`.

The [first hosted test](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/47551496626)
and the [second hosted test](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/47559596940)
stopped during compiler setup. Their results stay available.
The local result gives preview and persistence evidence for this position
under [Exit 9B-3](../PROJECT_PLAN.md#phase-9a-and-9b-exit-conditions).

## Offline chair placement coverage for Exit 9B-3

This comparison uses evidence for four turnout sizes and the C10 crossover
in the [REA B/C scope](#source-combinations-and-necessary-evidence).
A timber station gives the location of a chair. The rail and the chair type
identify the placement at that station. One assembly can hold more than one
rail. Before using placement evidence again, compare the rail roles, rail
separation, angle, timber support and fixing positions.

### Placements with existing evidence

| Case | Existing evidence | Remaining placement checks |
| --- | --- | --- |
| Straight left-hand facing B8, Normal rail ends | The [saved model](#b8-rail-and-timber-solids) has 98 checked assemblies. There are 4 at J1–J2, 20 at S1–S10, 8 at S11 and T1, 36 at T2–T10, 16 at X1-Z–X5-B and 14 at X6-C–X9. | Check changed rail or chair interfaces in other contexts. |
| C10 TO-001 | The reviewed [model](../../examples/to-001/NOTICE.md) has 122 assemblies for 142 of 168 source rail positions. The source review gives the reasons why the other 26 positions do not have separate chairs. The review records zero unresolved positions for this saved model. | The original analysis has the earlier deferred results. Use the fitted parts again where their interfaces and positions are the same. |
| C10 XO-001 | The [source comparison](#source-evidence-for-four-xo-001-positions--2026-10-29) lists 355 rail positions. The 261 assemblies represent 349 positions. The source comparison gives six source exclusions. The combined FreeCAD test completed the comparisons for the 237 baseline assemblies. It stopped at the first comparison for an additional assembly. | The 24 additional assemblies need a combined `PASS` result for the geometry and document checks. Use the previous checks of frames and individual assemblies where they apply. The project did the two permitted repairs on the [frozen candidate](#l1-selection-at-s13-t1-and-t2--2026-10-28). A new decision from the project owner is necessary before more repairs on that candidate. |
| Straight left-hand facing C9.25, full exit | The [T4 S1 chair on the main-side stock rail](#c925-t4-s1-preview) has a hosted FreeCAD `PASS` result. The test checked the preview and opened the saved turnout again. | Other placements in this source case. |
| Straight left-hand facing C12, full exit | The local FreeCAD test of the [X7-C BC chair](#c12-bc-chair-preview-and-save-and-reopen-at-x7-c) gave a `PASS` result. It checked the preview and checked both saved files after it opened them again. The source assigns chair code 26 to rail 3 with rail 2 as the companion. The [fit test](#c12-bc-chair-fit-at-x7-c) found seat contact on four rails. | Other placements in this source case. |

Each turnout half of XO-001 has these 12 additional assemblies. On the
straight closure rail they are ZY at X1-Z and X2-Y. On the turnout wing rail
they are XA at X3-X and AA at X4-A. On the vee point rail they are BB at
X5-B, CD at X6-C, DD at X7-D and EF at X8-E. At R1 there is an S1J on the
vee point rail and an L1 on the splice rail. At R2 there is an S1 on each
of these two rails.

The FreeCAD comparison stopped because the test input had no `origin_mm`
value. The later offline test gave a `PASS` result for 702 frame comparisons
on these 24 assemblies. Use the separate
[L1 display evidence](#l1-chair-display-test-on-github--2026-11-01) for the
10 corrected heel placements.

### Named C9.25 and C12 gaps

This table lists the positions for comparison. The approach and
switch rows apply to both stock rails.

| Area | C9.25 | C12 |
| --- | --- | --- |
| Approach | J1 S1 and J2 S1J, two per timber. | Same timber labels and chair types. |
| Switch stock rails | S1–S7 P, S8–S9 block slide, S10–S12 block heel. There are 24 placements. | Same timber labels and chair types. |
| Paired crossing supports | X4-A AA, X5-B BB, X6-C DD, X7-D DD and X8 EF. | X5-A AA, X6-B AB, X8-D DD, X9 DD and X10 EF. The X7-C BC has proof. |
| Main-side check rail | X1-Z CCL. X2-Y, X3-X and X4-A CC. X5-B CCR. | X2-Z CCL. X3-Y, X4-X, X5-A and X6-B CC. X7-C CCR. |
| Turnout-side check rail | X1-Z CCR. X2-Y, X3-X and X4-A CC. X5-B CCL. | X2-Z CCR. X3-Y, X4-X, X5-A and X6-B CC. X7-C CCL. |
| Exit sleepers | E1 and E2 S1 on the main-side stock rail and the vee point rail. The [fit tests with Python](#s1-chair-fit-on-e1-and-e2) gave a PASS result at all four positions with rail guides across the full width of both sleepers. | Same sleeper labels, chair types and fit results. |

The table identifies 47 C9.25 placements and 49 C12 placements for comparison.
The two check rail chairs at C12 X7-C need separate placement evidence.

The source clearance rules also give these candidate chair types. Before
using a candidate chair, make sure its position is within the actual length
of the rail. Rail numbers in this table come from the source.

| Area | C9.25 candidates | C12 candidates |
| --- | --- | --- |
| Heel and first closure | S13 and T1 L1 on rails 1–4. T2 S1 on rails 1 and 4, L1 on rails 2 and 3. | Same timber labels and chair types. |
| Main closure | T3–T12 S1 on rails 1–4. T4 rail 1 has placement evidence. | T3–T14 S1 on rails 1–4. |
| Last closure | T13 L1 on rail 2, S1 on rails 1, 3 and 4. | T15 L1 on rail 2, S1 on rails 1, 3 and 4. |
| Front of crossing | Compare the ZY selection at X2-Y and XA at X3-X. | Compare the ZY selection at X2-Z and X3-Y, and XA at X4-X. |
| Tail | X9 L1 on rail 2 and S1 on rail 3. | X11 L1 on rails 2 and 3. |

Other rail positions still need a source assignment. At each remaining
intersection of a rail and a timber, identify the chair, shared support or
source exclusion. This check is necessary to calculate the total number of
remaining placements.

### Changes in crossing placement

The [source fixture](../../tests/fixtures/phase9b-rea-bc-source.json) has
data for the railway calculations for all 32 menu combinations and the
boundaries in this table. The table shows the evidence and the remaining
checks for the regular square-on source case on the shared path.

| Ratio | Paired support or position to examine |
| --- | --- |
| 1:6.875 | The [source and guide tests](#changes-to-the-crossing-tail-timbers) show the source chair types and the positions of the rail guides at X8 and X9. The [fit tests with Python](#chair-fit-at-x8-and-x9-at-16875) gave a PASS result for the eight chairs on the two vee rails. The [test of the TrackTemplate operation](#test-of-the-tracktemplate-operation-at-x8-and-x9) examined the chair positions. The test also examined the positions of the parts that attach the chairs to the timbers.<br><br>The [FreeCAD test](#freecad-test-at-x8-and-x9) gave a PASS result for the chairs and the parts that attach the chairs to the timbers. FreeCAD opened each file again and rebuilt the turnout view. |
| From 1:10 to below 1:10.01 | The calculated span of the wing rails increases above 1:10. The short wing rails still end before X6-C. Check BB at X5-B and CD at X6-C. Check that the placement operation rejects BC at X6-C. |
| From 1:10.01 to below 1:10.125 | The longer wing rails change the chair type at X5-B to AB and at X6-C to BC. The [C 1:10.01 test](#rea-crossing-chair-change-at-11001) gives a PASS result for the fit and the positions of the fixings for these two chairs. Before you use this evidence at a different ratio, do the [placement comparison](#offline-chair-placement-coverage-for-exit-9b-3). The check rail at X5-B changes from a flare to a parallel section. X6-C has a new position for a flared check rail. |
| 1:10.125 | The timber labels for A, B, C and D become X5-A, X6-B, X7-C and X8-D. The [crossing checks](#crossing-checks-at-110125) give the chair types and the positions of their fixings. The [tests with Python](#rail-heads-and-closure-timbers-at-110125) give the rail head positions at X1 and X11. They also give the new distance between the closure timbers. The [chair fit checks](#chair-fit-at-x1-and-x11) show that the rail feet touch the chair seats at X1 and X11. These checks also give the clearance of the fixings.<br><br>The [FreeCAD test](#freecad-test-at-x1-and-x11) gave PASS results for the chairs and fixings at X1 and X11. FreeCAD opened the B and C turnout files again. The checks gave PASS results. |
| 1:15.125 | The [source and guide tests](#changes-to-the-crossing-tail-timbers) show the source chair types and the positions of the rail guides at X12 and X13. Label X12 replaces X11. The [chair fit tests](#chair-fit-at-x12-and-x13-at-115125) gave a PASS result for the L1 chairs at X13. The tests gave a FAIL result for the C10 EF chair at X12. The [test of the TrackTemplate operation](#test-of-the-tracktemplate-operation-at-x12-and-x13) gave a PASS result for the EF chair at X12 and the L1 chairs at X13.<br><br>The [FreeCAD test](#freecad-test-at-x12-and-x13) gave a PASS result for both turnouts. FreeCAD opened each file again. The test used the TrackTemplate `Rebuild` operation in each document. |

Compare positions where check rail lengths or timber counts change at
the other [source boundaries](#source-combinations-and-necessary-evidence).
Check the check rail positions at X1-Z and X2-Y just above 1:5.99. Also
check the positions at X1 and X2-Z at 1:12.01. Existing rail and timber
tests give the input geometry.

A change in hand, travel direction, host curvature or crossover half can
change the chair frame or rail support. Check the placements with such
changes.

The map uses the Templot5 revision 556b [source record](../PROVENANCE.md#local-reference-snapshot).
The source comparison uses these lines of `math_unit.pas` for chair
selection, 26648–26795, 29475–29727 and 29752–30067. The source results
identify expected placements. The existing FreeCAD results identify the
placements with FreeCAD evidence. The
[exit criterion](../PROJECT_PLAN.md#phase-9a-and-9b-exit-conditions)
controls exit acceptance and package clearance.

| Evidence record | SHA-256 |
| --- | --- |
| C9.25 and C12 source selection comparison | `066fe43d43ae79513f46b434e1feafad0257bcccd5d64bd055a88d6f630ad928` |
| TO-001 final source reconciliation | `0cd4b8091ea87b9d145c7ffab6bb9545f2185a2b1898c5fd6d1afb48f236e2b0` |
| XO-001 retained native result | `d75edbdbceeabf8e737cf0f10681f269cf2d581b59e1444f788d93ff53b04ae3` |

## REA crossing chair change at 1:10.01

The REA workflow calculates two chair positions from the turnout data in the
document. The calculation applies to a straight left-hand facing B or C
turnout with the full exit profile. Its range is 1:10 to below 1:10.125.
The source uses different timber identifiers at 1:10.125.

| Timber | 1:10 to below 1:10.01 | 1:10.01 to below 1:10.125 |
| --- | --- | --- |
| X5-B | BB at the flares of both wing rails. | AB at the parallel parts of both wing rails. |
| X6-C | CD on the vee rails. | BC at the flares of both wing rails. |

The standalone Python tests compare the stations for the timber and the
companion rail with the [source fixture](../../tests/fixtures/phase9b-rea-bc-source.json).
The tests use both switches at ratios below, at, and above 1:10.01.
At 1:10.000001, the value of `wing_chair_span` increases. The ends of both
wing rails are on the approach side of X6-C. The turnout data and document
history were the same before and after the calculation.

The workflow makes a check of the rail guides at the two timbers. X5-B is
between the ends of each vee gauge face. The vee outer faces start at the
nose outside the timber. The workflow stops if a necessary rail guide is
missing or too short. It also stops if the source data changes during the
calculation.

This result gives [placement evidence](#changes-in-crossing-placement) for
Exit 9B-3. It gives the chair type, source rails, and position for each chair.

A FreeCAD test used a straight left-hand facing C 1:10.01 turnout. The test
removed material from two AB chair components at X5-B. The test gave PASS
results for the fit at all eight rails and four fixing groups on each chair.
FreeCAD opened the saved turnout and the saved chair preview again.
The independent review gave a PASS result for the test.

The function `build_rea_crossing_chair_parts` checks the rail and timber
guides. It uses the same input data to remove material from the two AB
chair components. A standalone Python test found the same face data for
the operations that remove the material. The function kept the other
84 solids in the test. These solids include all BC parts and all fixings.

A second FreeCAD test used commit `e2dfdfe` and the same C 1:10.01 inputs.
The test used the function `build_rea_crossing_chair_parts` once for AB at
X5-B and BC at X6-C. Each chair had 43 solids and four groups of fixings.
The rails touched all eight seats. The test gave a PASS result for the
changes to the two AB chair components. The areas of their mating
surfaces were the same as before.

FreeCAD opened the saved turnout and the saved chair preview again.
The 14 objects in the saved preview had the same geometry as in the
first FreeCAD test. FreeCAD closed all test documents.

Independent review gave PASS results for this test and for the copy
on the separate device. The review receipt has SHA-256
`5dddcf2630cea08da1010599a055224f7f509b83acde492b68e228b6760064b5`.
The reviewed input and result files stay in local storage. See the
[project plan](../PROJECT_PLAN.md#phase-9a-and-9b-exit-conditions) for the
status of Exit 9B-3.

## Crossing checks at 1:10.125

The checks give evidence of the chair and fixing positions for Exit 9B-3.
The tests use a straight left-hand facing turnout with the full exit
profile. For both switches, the tests use ratios below, at and above
1:10.125.

At 1:10.125, the number of `crossing wing front` timbers changes from
three to four. The number of `crossing vee` timbers changes from six to
seven. For the four chairs in the table, `owner_rail_code` is 3 and
`companion_rail_code` is 2.

The tests compare the parts of the guides that extend along the same
parts of the two timbers. The tests also compare the centres of the
fixings that have the same index. The tests use the timber and rail 3 as
references. All distances in the table are in millimetres.

| Chair and timber at 1:10.125 | Earlier C case | Components with the same `request_id` | Maximum lateral difference of guides | Maximum change in fixing centres |
| --- | --- | ---: | ---: | ---: |
| AA at X5-A | 1:10, X4-A | 7 of 10 | 0.00437 | 0.00318 |
| AB at X6-B | 1:10.01, X5-B | 8 of 10 | 0.01536 | 0.01348 |
| BC at X7-C | 1:10.01, X6-C | 6 of 10 | 0.02702 | 0.02481 |
| DD at X8-D | 1:10, X7-D | 4 of 8 | 0.04121 | 0.03882 |

Both switches give the same local guide and fixing positions for these
chairs at 1:10.125 to the precision of the checks. Each of the four
chairs uses four fixing groups. Use the earlier fixing geometry with
the new positions. Use the earlier geometry for each component that
has the same `request_id`.

In the plane of the timber, the AB and BC fixings stay between the
timber edges. The minimum distance to the timber edge is 0.56 mm for
AB and 0.49 mm for BC. The minimum distance is more than 0.60 mm for
AA and more than 0.57 mm for DD.

The offline tests show that the rails touch the seats of all four
chairs. For AA at X5-A, the tests use the WP grip from C10 in the
1:10.125 position. For AA, BC and DD, the calculations show an overlap
of less than 0.05 mm.

When the test uses the 1:10.01 WQ cut for AB, the overlap is more than
0.05 mm. The test of the 1:10.01 VQ cut does not give a result for
clearance. The two new AB cuts at X6-B keep the mating areas. The
calculations show an overlap of 0.04901 mm or less with these cuts.

Before this change, the function
`prepare_rea_crossing_chair_positions` stopped with an error at
1:10.125. The software now uses the reviewed rail and timber guides for
the straight left-hand facing C turnout at 1:10.125 with the full exit
profile. It uses the C10 WP grip for AA and the two new cuts for AB.

A test with standalone Python uses the exact input files. It examines
the AA replacement and the input for each of the two AB cuts. The test
shows that the rail and timber guides, the saved turnout data and all
64 fixing solids are the same before and after the test. The reviewed
input files stay in local storage.

A FreeCAD test used commit `9285dae` and the same C 1:10.125 inputs.
The test used the shared builder for AA at X5-A, AB at X6-B, BC at X7-C
and DD at X8-D. The rails touched the chairs at all 14 positions. The
test gave a PASS result for the fit and for all 64 fixing solids. The
rail and timber guides and the fixing positions stayed the same.

For the two vee rails at AA, FreeCAD measured the overlap. The reviewed
results give an upper limit for the depth of this overlap.

FreeCAD opened the saved turnout and the saved chair preview again.
The test checked the C10 AA grip and the two AB cuts in the saved
preview. FreeCAD closed all test documents. The independent review gave
PASS results for the test and the copy of the evidence on a different
device. The review receipt has SHA-256
`ff749f497f4ca154482b0f91936cf952547a1005d236a23cdf5b8cc70041159f`.

### Rail heads and closure timbers at 1:10.125

The tests used Python and data for B and C turnouts with the full exit
profile. Both turnouts were left-hand facing on a straight track
centreline. The crossing ratios were 1:10.124999, 1:10.125 and 1:10.125001.
At 1:10.125, the first crossing timber is X1 and the last is X11.
The source changes the label of the previous first crossing timber from
X1-Z to X2-Z.

In plan view, both edges of each of the four rail heads extend across
the full 4 mm width of each timber. The minimum distance from these
edges to the ends of the timbers is more than 7.1 mm.
Rails 1 and 4 are stock rails at both timbers.
Rails 2 and 3 are closure rails at X1. At X11, rail 2 is the vee splice
rail and rail 3 is the vee point rail. The source gives these chair types.

| Timber | Rail 1 | Rail 2 | Rail 3 | Rail 4 |
| --- | --- | --- | --- | --- |
| X1 | S1 | L1 | S1J | S1 |
| X11 | S1J | L1 | S1J | S1J |

The first closure timber T1 stays in the same position for each switch.
At 1:10.125, the last closure timber changes from T12 to T11 for B and
from T14 to T13 for C. The table gives the number of closure timbers and
the distance between adjacent centres in millimetres.

| Switch | Number at 1:10.124999 | Number at 1:10.125 | Distance at 1:10.124999 (mm) | Distance at 1:10.125 (mm) |
| --- | ---: | ---: | ---: | ---: |
| B | 12 | 11 | 9.693667 | 9.663034 |
| C | 14 | 13 | 9.551614 | 9.514249 |

At all three ratios, the distance between the centre of the last closure
timber and the centre of the first crossing timber is 8.333333 mm.
The same rails extend across X1 and X11 at 1:10.125 and 1:10.125001.
The number of closure timbers is the same at these two ratios.

From 1:10.124999 to 1:10.125, the centre of T11 for B moves 0.306 mm
in the direction of T1. The centre of T13 for C moves 0.448 mm in the
same direction. Compare the new chair positions before you use earlier
placement evidence.

The tests give the positions of the rail heads in plan view.
An independent review gave a PASS result. The review receipt has SHA-256
`27fc4f8ba8b82f88e1fbe037bf8644d77821ecf9db3eddcd2b1f414db95fab94`.

### Chair fit at X1 and X11

The tests with Python used data for straight left-hand facing B and C
turnouts at 1:10.125 with the full exit profile. The tests used the same
rail and timber guides as the tests of the rail heads. The data included
the curved rails at X1 in the C turnout. At X11, the tests used the
lengths of the vee rails in both turnouts.

The tests used the Code 75 rail section and the S1, L1 and S1J geometry
from earlier models. Earlier tests of these models gave PASS results.

In the tests, the rail feet touched the seats of all 16 chairs. Each
chair base touched its timber.

The tests checked the 208 solids in the fixings. Each of these solids
had more than 0.083 mm of clearance from the rails. In plan view, each
solid was inside its timber outline. The distance to the timber edges
was more than 0.105 mm.

The distance between adjacent chairs on each timber was more than
0.50 mm. The tests calculated the maximum possible depth of overlap
between a rail and a chair part. This depth was less than 0.0013 mm.
The limit for the depth was 0.05 mm.

An independent review gave a PASS result. The review receipt has SHA-256
`31e48909beabc0be8573ef592d5e175220d76176faed17011836db783b7a5485`.

#### Test of the TrackTemplate operation at X1 and X11

The test with Python gave a PASS result for the B and C turnouts at
1:10.125. The caller used `end_chairs=True` in
`prepare_rea_crossing_chair_parts` to select X1 and X11. The test used
the rail and timber data and the S1, L1 and S1J parts from the fit tests.

The test compared the positions and directions for 16 chairs and 52
groups of parts with the values from the fit tests. Each group contains
parts that attach a chair to a timber. The test checked the source parts
for all 208 solids in these groups.

The rail data, the timber data and the turnout data in the document
stayed the same. The tests of the chair pairs on C 1:10.01 and C 1:10.125
also gave PASS results.

An independent review gave a PASS result. The review receipt has SHA-256
`f2c3003c8c3d6219610812c3e6e7ef970df794f6e13707c0fecd939a999a3dfc`.

Python simulated the FreeCAD operations that import the parts and put
them in position. The FreeCAD test below uses the same input files.

#### FreeCAD test at X1 and X11

One local FreeCAD test gave a PASS result on commit `7edb4d6`.
The test used the TrackTemplate operation for X1 and X11. It used the
same turnout data as the B and C fit tests at 1:10.125. The limits
for the FreeCAD process were 4 GiB of memory and five minutes.

The first test required one solid in each chair part. It rejected the
S1J outer jaw before it saved either turnout. The jaw contains three
solids. The corrected test used the existing check for parts with
more than one solid. The project keeps the first result.

The test checked eight chairs in each turnout. Each turnout document
contained 148 named chair parts with 168 solids. Of these, 104 solids
were in the 26 groups of parts that attach the chairs to the timbers.
The test used the fit results above.

The test added the parts to the test documents and saved both files.
FreeCAD opened each file again and rebuilt its turnout view. The test
checked the parts and their positions again. The rail and timber
guides stayed the same. FreeCAD closed all test documents.

An independent review gave a PASS result for both saved files and the
copies on a different device. The review receipt has SHA-256
`11cc611a86082d5c29f0af4dfef21c4634ce2820a3061563445b885959d47829`.
This result gives evidence for the specified X1 and X11 placements
under [Exit 9B-3](../PROJECT_PLAN.md#phase-9a-and-9b-exit-conditions).

### Changes to the crossing tail timbers

Python tests compared the B and C turnouts at 1:6.875 and 1:15.125.
For each 1:n ratio, the tests also used n minus 0.000001 and n plus
0.000001. The tests used the same hand, direction and exit profile as
the 1:10.125 tests. The tests compared the TrackTemplate rail guides
with the timber positions from the Templot 556b source.

| Crossing ratio | Timber change | Chair selection on the two vee rails |
| --- | --- | --- |
| 1:6.875 | The last crossing timber changes from X8 to X9 at the boundary. | Below the boundary, the source selects L1 for the splice rail and S1J for the point rail at X8. At the two other ratios, the source selects S1 in place of S1J for the point rail at X8. It selects S1J for each rail at X9. |
| 1:15.125 | At the boundary, label X12 replaces X11. X13 is the new last crossing timber. | Below the boundary, the source selects one EF chair on the point rail at X11 for both rails. At the two other ratios, the source selects the EF chair at X12 for both rails. At X13, the source selects L1 for each rail. |

In all 20 comparisons, the guides for both vee rail heads are across
the full width of the timber. The guides for both stock rail heads
are also across the full width. For chair fit, refer to the
[X8 and X9 tests](#chair-fit-at-x8-and-x9-at-16875) and the
[X12 and X13 tests](#chair-fit-at-x12-and-x13-at-115125).

An independent review gave a PASS result for the source and guide tests.
The review receipt has SHA-256
`5274276e2cd8fba1474f8db9db80f5c7c81354016a4049273de5d98a361c93f5`.

#### Chair fit at X8 and X9 at 1:6.875

The Python fit tests gave a PASS result for the eight chairs on the
two vee rails of the B and C turnouts. The tests used the reviewed
S1, L1 and S1J models. They used the rail guides and timber positions
from the source and guide tests. The tests used the same Code 75 rail
section as the 1:10.125 tests.

The tests compared the local rail and chair positions and directions
at each timber. The differences between the two turnouts were less
than the numerical tolerance. The tests used the B fit results for
the C turnout. The contact tests used the parts of the rail guides
available in the two turnouts.

For the S1J chair on the point rail at X9, the tests used the previous
results for contact at the seat and base. The tests also used the
previous clearance of its fixings from the point rail. For clearance,
the tests used the chair positions from the source and the rail
positions from the saved guides. The new tests examined the clearance
from the other rails and adjacent chairs.

The rail feet touched all eight chair seats. Each chair base touched
its timber. In plan view, the outlines of the timbers were around all
104 fixing solids. The clearance from the fixing solids to the rails
was more than 0.083 mm. The tests calculated a maximum overlap depth
of less than 0.0026 mm between the chair parts and the rails. The
overlap limit was 0.05 mm.

An independent review gave a PASS result. The review receipt has SHA-256
`dcb4d6642de9b2e3ea16ebe59a4bc9f103496b0fb3c058f7b98eef027bed3229`.

Tests in FreeCAD are necessary to examine the shapes of these assemblies.
The tests must also examine each turnout after FreeCAD writes its
document to a file and opens the file again.

#### Test of the TrackTemplate operation at X8 and X9

The Python test gave a PASS result for the B and C turnouts at
1:6.875. The test used the TrackTemplate operation for the chairs at
the ends of the crossing. The test used the rail and timber guides
and the S1, L1 and S1J files from the fit tests.

For each turnout, the test compared data for four chairs on the vee
splice and point rails at X8 and X9. The test compared the rail and
timber identities and the positions and directions of the chair parts.
The test also compared the order of the parts in 13 groups. These
parts attach the chairs to the timbers. The test examined the source
data for all 52 solids in these groups.

The operation rejected inputs with changes to the files, rail and
timber guides, chair positions, or order of the parts in the groups.
The test at X1 and X11 at 1:10.125 gave the same result as before.
The tests of the chair pairs on C 1:10.01 and C 1:10.125 also gave
the same results as before.

An independent review gave a PASS result. The review receipt has SHA-256
`9b03c4669b3ce9fc4ab2218faf38f8131febdb5d3ea600318a955319b1d5a2ff`.

Python simulated the FreeCAD operations that import the parts and put
the parts in position. The next test examined the part shapes and
checked both files in FreeCAD.

#### FreeCAD test at X8 and X9

One local FreeCAD test gave a PASS result on commit `f34e129`.
The test used the same rail and timber guides and the same source files
as the B and C fit tests at 1:6.875. The limits for the FreeCAD process
were 4 GiB of memory and five minutes.

The test checked four chairs in each turnout. Each turnout document
contained 74 named chair parts with 84 solids. Of these, 52 solids
were in the 13 groups of parts that attach the chairs to the timbers.

The test added the parts to temporary documents and wrote each
document to a file. FreeCAD opened each file again. The test rebuilt
the turnout view in each document. The test checked the parts and
their positions again. The rail and timber guides stayed the same.
FreeCAD closed all test documents.

An independent review gave a PASS result for both files and the
copies on a different device. The review receipt has SHA-256
`0d40ca4f2273121fd1453f0efa5f0545683316141c14a7cb9d13f361558ae95f`.
This result gives evidence for the specified X8 and X9 placements
under [Exit 9B-3](../PROJECT_PLAN.md#phase-9a-and-9b-exit-conditions).

#### Chair fit at X12 and X13 at 1:15.125

The tests with Python examined the fit of the chairs on the B and C
turnouts at 1:15.125. The tests used the rail and timber guides from
the source and guide tests. The tests used the L1 chairs and the C10
EF chair.

The tests at X13 gave a PASS result for all four L1 chairs. The
rail feet touched the chair seats. The chair bases touched the
timbers. In plan view, the edges of the timbers were around all 64
solids that attach the chairs to the timbers. The clearance from
these solids to the rails was more than 0.083 mm. The maximum
overlap depth between the chair parts and the rails was less than
0.001 mm.

The test of the C10 EF chair at X12 gave a FAIL result in each
turnout. The feet of both vee rails touched the seats of the
shared chair. The overlap between the key on the splice side and
the rail was at least 0.078 mm deep. The overlap limit was 0.05 mm.
An EF chair with geometry for the 1:15.125 crossing is necessary
at X12.

The project keeps these test results. Tests in FreeCAD are necessary
for these placements. An independent review gave a PASS result for
the evidence. The review receipt has SHA-256
`ac15dec7ebb64130c45430c9f85c6e01092e101a2894b53d212760730bc5f66d`.
These results give evidence for the specified placements under
[Exit 9B-3](../PROJECT_PLAN.md#phase-9a-and-9b-exit-conditions).

#### Test of the TrackTemplate operation at X12 and X13

The software calculated the shape of the EF chair from the source data
for 1:15.125. The fit tests with Python gave a PASS result for this
chair on the B and C turnouts. The feet of both vee rails touched the
chair seats. The overlap depth for each key was less than the 0.05 mm
limit. Each EF chair has 16 solids that attach the chair to the timber.
The clearance from these solids to the rails was more than 0.608 mm. The independent
fit review receipt has SHA-256
`4993ca3ce518f600e5409f726c5e0d12ad915b3e125a319d245d02d39bf9ac3f`.

The test with Python used the TrackTemplate operation for the ends
of the crossing on the B and C turnouts at 1:15.125. For each turnout,
the test checked one shared EF chair at X12 and two L1 chairs at X13.
The test compared the names and positions of 79 parts on each turnout.
Of these parts, 48 solids in 12 groups attach the chairs to the
timbers. The test used the fit results for the EF and L1 chairs. The
test checked the rail and timber guides. The document and its data
stayed the same.

The test simulated the FreeCAD operations that make and put the parts
in position. The FreeCAD test below checked the parts and the saved
turnout files. The independent review receipt has SHA-256
`9bc83de7024eaaeadc59ed72a87d4ae540a303c8a020f2df07776bc147c60d4a`.

#### FreeCAD test at X12 and X13

One local FreeCAD test gave a PASS result on commit `e773fb1`.
The test used the same rail and timber guides and chair data as
the fit tests for the B and C turnouts at 1:15.125. The limits for
the FreeCAD process were 4 GiB of memory and five minutes.

The test checked one EF chair at X12 and two L1 chairs at X13
in each turnout. Each document contained 79 named chair parts.
Of these parts, 48 solids in 12 groups attach the chairs to the
timbers.

The test added the parts to temporary documents. FreeCAD wrote each
document to a file and closed the document. FreeCAD opened each file
again. The test used the TrackTemplate `Rebuild` operation in each
document. The test then checked the names, shapes and positions of
the chair parts again. The rail and timber guides stayed the same.
FreeCAD closed all test documents.

An independent review gave a PASS result for both files and the
copies on a different device. The review receipt has SHA-256
`5581b5c2d2472e9d3a4d1f7827543108d3eb22b90392e6a0995a61179db493a3`.
This result gives evidence for the specified X12 and X13 placements
under [Exit 9B-3](../PROJECT_PLAN.md#phase-9a-and-9b-exit-conditions).

## S1 chair fit on E1 and E2

The tests with Python gave a PASS result for eight S1 chair positions
with rail guides that extend across the full width of E1 and E2.
The tests used straight left-hand facing C9.25 and C12 turnouts with
the 32 mm full exit profile. On each turnout, the tests examined one
position on the main-side stock rail and one on the vee point rail at
each sleeper.

The previous S1 fit tests showed that the rail feet touch the chair seats.
They also showed that the chair bases touch the sleepers. The tests at E1
and E2 used these results and examined the changed rail and timber
positions.

The tests also examined the positions of three groups of parts that attach
each chair to its sleeper. The tests examined the clearance of all 96 solids
in these groups.

Both initial `Normal` rail ends in the Templot source are at the centre
of E2. See the [tests at the Normal rail ends](#normal-rail-ends-at-e2).

An independent review gave a PASS result. The review receipt has
SHA-256
`b63bc872492a25558cff5aa6774e6c820b8cd31e86a4398a808ddc338a0ed329`.
These results give evidence for the specified positions under
[Exit 9B-3](../PROJECT_PLAN.md#phase-9a-and-9b-exit-conditions).

### Normal rail ends at E2

The tests with Python gave a PASS result for four S1 chairs at E2
on the same C9.25 and C12 turnouts. The tests used the initial
`Normal` ends in the Templot source. The ends of the main-side stock
rail and the vee point rail were at the centre of E2.

Each rail foot touched the chair seat over at least 1.181 mm².
The tests used the chair bases, timbers and other rails from the
previous tests. The previous clearance limits are applicable to the
48 solids that attach the chairs to the timbers.

Each test gave a FAIL result when the rail end was before the chair
seat.

The `Normal` option in TrackTemplate is for B8. The C9.25 and C12
tests used the guides to calculate the area where each rail foot
touches its chair seat. These results give evidence for the specified
rail ends under
[Exit 9B-3](../PROJECT_PLAN.md#phase-9a-and-9b-exit-conditions).

An independent technical review gave a PASS result.
The review receipt has SHA-256
`5699a4d666270c751ddc21449c61f8c5f767f74ee16002ec8a8fe4aaebee1d59`.

<a id="phase-9b-exit-1-rea-export-deferral-panel"></a>

## D-P9-038 Direct REA export under Exit 9B-1

This Exit 9B-1 assessment does not include direct export of REA B/C
source records for production. [D-P9-019](#rea-bc-scope-panel) continues
to apply to REA B/C modelling. Exit 9B-3 continues to apply to chairs and
supports. Phase 9B is Open at 4/6. Exits 9B-1 and 9B-3 stay Pending.

Richard made this decision on 2026-12-04.

> Cool, defer direct REA B/C export from 9B-1. Keep REA modelling and 9B-3 in scope. Record the decision, then use the existing evidence to pin the production S1 definition. No runs.

The panel used protected `main` at
`aade14894c7378dc51584844c176de542f3ab2d5`. It examined the reviewed
scope with SHA-256
`a84a2afbc78c33f2272f7183b21697b6c6474fd31697644fb3eda0280c6836bc`.

For Core Generate, the assessment uses curved plain line in `SET-001`.
It uses one format for each operation. For Selected Export, the
assessment uses the cutting and solid records of the legacy
`XO-001` example. Both routes keep their checks that prevent direct
export of REA source records for production.

Richard is the project owner and panel chair. `/root` presented the
decision. `/root/rea_deferral_risk_review` did the independent review
of the decision and risks. The participants are members of the same
team. The panel recommends **Proceed with bounded conditions**.
All members of the panel agree. All conditions apply.
The panel record has SHA-256
`fca6fd7245e45172efe995887316ac46a14a91e5900d50c0a6a65df92989c80f`.

| Risk | Condition, owner and deadline |
| --- | --- |
| PR-01 and QA-R03 | Before the Exit 9B-1 assessment, the export and phase owners apply this decision only to direct export from REA source records. |
| PR-06, PR-07, PR-09 and PR-21 | Before a claim for production, the export and provenance owners keep the checks for REA source records and the output conditions. |
| PR-02, PR-03 and PR-04 | The chair-definition owner keeps the reference and fit evidence. Before acceptance, the owner identifies the production definition and its independent engineering evidence. |
| PR-22 | The project owner makes any later Level 3 decision on REA production export or exit acceptance. |

The risk states and control effectiveness stay the same. This
decision gives no authority for tests, publication, production
output, chair package acceptance, a release or exit acceptance.

<a id="phase-9b-exit-1-acceptance-panel"></a>

## D-P9-039 Phase 9B Exit 1 acceptance panel

Richard accepts Exit 9B-1 for the reviewed `SET-001` Core Generate
and legacy `XO-001` Selected Export routes. Phase 9B is Open at 5/6.
Exit 9B-3 stays Pending. Production S1 stays under Exit 9B-3.
Direct REA B/C production export stays outside this acceptance
under [D-P9-038](#phase-9b-exit-1-rea-export-deferral-panel).
[D-P9-019](#rea-bc-scope-panel) continues to apply to REA B/C modelling.

Richard made this decision on 2026-12-04.

> I approve closing 9B-1 on the reviewed SET-001 and XO-001 export routes. Keep production S1 under 9B-3 and direct REA B/C export deferred. Record the decision. And thats it, i wont here anymore of this until we measure real world chairs post release candidate

The panel used protected `main` at
`aade14894c7378dc51584844c176de542f3ab2d5` and the reviewed scope
with SHA-256
`a84a2afbc78c33f2272f7183b21697b6c6474fd31697644fb3eda0280c6836bc`.

The `SET-001` evidence includes tests with the same curved plain-line
input and a comparison with B14/B15. The
[export tests](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/47294594134)
use one format at a time and cover DXF, SVG, STL and STEP. After the
final change to the format controls, the
[DXF test](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/47349183768)
gave the same payload and geometry results.

[PR #174](https://github.com/Richard-Gnitnub/tracktemplate/pull/174)
records equivalent output from the previous and current Selected
Export routes for the `XO-001` cutting and solid records. The tests
use each format again with the same document state. The document
keeps its data when the tests save it and open it again. The
evidence for equivalent output applies only to the same document state.

These inputs contain no new procedural chair geometry. The chair
evidence condition in D-P9-005 continues to apply to production S1.
Richard stops further work to measure chairs until the project measures
chairs after the release candidate. The release conditions continue
to apply.

Richard is the project owner and panel chair. `/root` presented the
decision. `/root/exit9b1_risk_panel` did the independent review of the
evidence and risks. The participants are members of the same team.
The panel recommends **Proceed with bounded conditions**. All members
of the panel agree. The panel record has SHA-256
`31641a7d2790914ddda9ad17b1aef7d89e08c83f545def06cd50690eb9e9c4f2`.

| Risk | Condition, owner and deadline |
| --- | --- |
| PR-01 and QA-R03 | Before a broader claim, the export and phase owners keep the exact routes, inputs, formats and repeat limits. |
| PR-09 and PR-17 | Before use, the export, provenance and workflow owners keep the source, manifest, publication, recovery and persistence controls. |
| PR-02, PR-03, PR-04, PR-06, PR-07 and PR-21 | Before production acceptance, the chair and provenance owners keep the S1 engineering evidence and package duties under Exit 9B-3. |
| PR-22 | Richard makes any later Level 3 decision. This acceptance applies only to the two reviewed routes. |

Risk states and control effectiveness stay the same. This decision
gives no authority for additional work, tests, production clearance,
a release or Phase 9B closure.

## B8 reference turnout from the Workbench

The `Build B8 reference turnout` action uses the selected Normal B8.
The reviewed turnout is straight, left-hand and facing. The toe is
at a chainage of 1500 mm from the start of the host centreline.
The operator selects the directory with the verified chair file
and fit plan.

The action checks the rail and timber positions and the timber
depth of 2 mm. TrackTemplate uses the 98 chairs and the reviewed
rail and timber data to make a separate reference document.
The [previous FreeCAD result](#b8-rail-and-timber-solids) used
the same data for 16 rail parts and 32 timbers.

The tests with Python gave PASS results for the action, selection
of the input and the source checks. The positions of 3765 rail
segments and 576 timber segments agree with the reviewed file.
The tests reject changes to those positions or to the timber depth.
The tests also check what occurs when the operator cancels input
selection or the source turnout changes. Create, Edit and Rebuild
continue to show the rail and timber lines.

An independent reviewer gave a PASS result for the tests with
Python. The review receipt has SHA-256
`a6710a7e09d1694e77459457e2e5a4c5c2141d333cdfc1d4bdb1607d1c3f4a84`.
The FreeCAD test of the action is pending. It will build, save and
open the new document again. This work supplies evidence for
[Exit 9B-3](../PROJECT_PLAN.md#phase-9a-and-9b-exit-conditions).

<a id="phase-9b-exit-3-acceptance-panel"></a>

## D-P9-040 Phase 9B Exit 3 acceptance panel

Richard accepts Exit 9B-3 for the turnout software in the test conditions. Phase 9B is Open at 6/6. To close Phase 9B, the owner must give a separate decision.
Richard made this decision on 2026-12-04.

> Cool, well I'm, I'm, I can accept some risk  because sometimes you need to, to keep the project moving. So in this instance I've seen enough evidence that the engine works and as we go through the development cycle, if we identify more areas that require more coverage to define and control edge cases, then of course we will create more tests. But right now I'm fine and happy with the tests that we've created and all the coverage. And there is enough evidence to now close this exit

The panel used protected `main` at
`16cc156730c25813312e0e2228186f1336f68c5e`.
The [coverage map](#offline-chair-placement-coverage-for-exit-9b-3) records
the tests and their limits. The [B8](#b8-rail-and-timber-solids) and
C10 TO-001 assemblies give evidence for the turnout software.
The B and C checks give evidence for changes in chair position or type
at 1:6.875, 1:10.125 and 1:15.125. The calculation tests examine the
32 combinations in the menu. The assembly checks apply to their test
conditions only.

Richard is the project owner and panel chair. `/root` presented the decision.
`/root/exit3_risk_review` did the independent review of the evidence and risks.
The panel recommends **Proceed with bounded conditions**. All panel members agree.

| Risk | Condition, owner and deadline |
| --- | --- |
| PR-01 and QA-R03 | The railway and validation owners keep the records for C9.25, C12 and XO-001. Before they make a claim for more conditions, they must get evidence for those conditions. If work on the software shows that a check is necessary for a new condition, add a test. |
| PR-02, PR-03, PR-04, PR-06, PR-07, PR-08 and PR-21 | The chair and provenance owners complete the applicable engineering evidence and package clearance before production or publication. D-P9-005, D-P9-020 and D-P9-038 keep their limits. |
| PR-22 | To close Phase 9B, Richard must give a separate decision. |

This decision changes the sequence in [D-P9-019](#rea-bc-scope-panel).
The remaining REA B/C work continues.
The package clearance requirements apply before production or publication.
All risk states and controls stay in effect.
