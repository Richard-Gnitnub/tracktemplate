# Phase 10 closeout

<a id="phase-10-closeout-panel"></a>

## Owner decision

[D-P10-012](../../current/gate-decisions.json) records Richard's decision
on 2026-12-14. Phase 10 is Complete at 5/5. The project owner gave
acceptance for all five exits in the conditions in this record.
Phase 11 stays Not started at 0/7.

> I approve merging #396 and formally closing Phase 10 at 5/5. Phase 11 opening stays separate.

## Accepted exits

| Exit | Decision | Accepted result |
| --- | --- | --- |
| 10-1 | [D-P10-005](../../current/PHASE_EVIDENCE.md#phase-10-exit-1-acceptance-panel) | The seven Workbench commands use the TrackTemplate package in the test conditions. Keep the input and output limits. |
| 10-2 | [D-P10-003](../../current/PHASE_EVIDENCE.md#phase-10-exit-2-acceptance-panel) | The Workbench uses the TrackTemplate package as the source of product behaviour. The launcher only starts the package. Keep B15 for rollback and to compare results. |
| 10-3 | [D-P10-002](../../current/PHASE_EVIDENCE.md#phase-10-exit-3-acceptance-panel) | The tests used manual installation in `Mod`. The previous tests used the Addon Manager with local Git to install and replace the Addon. The tests showed that FreeCAD can open the saved 360 mm Exit again. |
| 10-4 | [D-P10-006](../../current/PHASE_EVIDENCE.md#phase-10-exit-4-acceptance-panel) | The validation matrix gives the results in the test conditions. Keep the previous failures and diagnostics. |
| 10-5 | [D-P10-011](../../current/PHASE_EVIDENCE.md#phase-10-beta-exit-acceptance-panel) | Use manual installation of Addon `0.1.0` on the host profile for Flatpak FreeCAD `1.1.4 R45039` in D-P10-010. The Addon has 158 files. Use the seven Workbench commands in the feature freeze. |

## Safety and risk review

Richard was the panel chair and made the decision. Codex gave the evidence
to the panel. The independent reviewer `/root/phase10_closure_risk`
examined the evidence and risks. The panel recommendation is
**Proceed with bounded conditions**. No panel member gave a different recommendation.
The risk review receipt has SHA-256 `88d2e336b0faae95487254486987abc2be0214ebb2a41dc453c24c35a977ba08`.

The panel used protected `main` at `65205b9d1ec8823f99694c1cd11d2e6b52969cba`.
The merge for [PR #396](https://github.com/Richard-Gnitnub/tracktemplate/pull/396)
put D-P10-011 on `main`. The reviewers examined commit
`91f302c2771d61bc33fcfc7fbf8a89beabfd7551`. All 227
[standalone checks](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/49239950801)
gave PASS results. The panel used the accepted evidence from the five exits. Codex did not start FreeCAD
for this decision.

[D-P10-010](../../current/PHASE_EVIDENCE.md#phase-10-beta-addon-admission-panel)
identifies the Addon and both Flatpak commits. The Addon manifest has
SHA-256 `6109fd3f469db01c809812251cb1cea5327ce9d6a95e431349118f4521bacf5f`.
[D-P10-009](../../current/PHASE_EVIDENCE.md#phase-10-entry-exit-response-acceptance-panel)
records Richard's decision on the measured time of the tested Entry/Exit edit.

| Condition | Owner and deadline |
| --- | --- |
| Check the Addon manifest and the two Flatpak commits before use. Keep the operator guide and the evidence from the first start. Keep the limits of the previous Addon Manager tests (PR-19, QA-R03, QA-R05). | Packaging, documentation and QA owners, before use. |
| Use the change limits in [D-P10-007](../../current/PHASE_EVIDENCE.md#phase-10-beta-feature-freeze-panel). Keep the source and output limits. Keep the routes for rollback and to compare results. Keep the requirements in all 24 risk records. | The applicable owners, before each change and at the deadlines in the [risk register](../../current/risks.json). |
| Do the restore drill each month. Do the Phase 11 restore drill at its gate (PR-13). | Recovery owner, at the deadlines in the [recovery policy](../../RECOVERY_AND_BACKUP.md#backup-cadence-and-retention). |
| Keep the usual performance checks and budgets. Use more than one test for performance qualification. Compare the results from two assemblies of the Addon (PR-15, PR-19, QA-R04). | The performance, QA and release owners, at the Phase 11 deadlines. |

## Recovery and retained records

The panel examined the date and scope of the backup. The copy of the
archive from the first start is on a different device. Its SHA-256 is
`417a49fa61c1590752454d9003e4f32e6b71c9d51a4244e649169facc048d77e`.
The restore drill on 2026-11-30 included selected worktrees for retirement.

The most recent record of a restore of the complete declared scope is for
2026-10-07. The time limit for the next monthly restore was 2026-11-07.
The records show no complete restore after the drill on 2026-10-07. PR-13 stays Open.

Keep the paths to the [Phase 10 evidence](../../current/PHASE_EVIDENCE.md)
and the [decision register](../../current/gate-decisions.json).
Get the applicable authority to move the evidence. The risk register has
SHA-256 `ddd84e960c60a17e4bf4b63728cc448b7462a9bf956f8ef39e2f6c5f9423bb64`.

Use a different owner decision to open Phase 11. Get the applicable
authority before you do these operations.

- Change the host, installation or output limits.
- Start FreeCAD.
- Do a migration.
- Publish or release the Addon.
- Retire a legacy route.
