# Phase 9B Opening Record

Status: **Phase 9A is closed at 4/4 under D-P9-010 for its frozen reference-only
scope. Phase 9B is Open at 3/6 under D-P9-012, D-P9-015 and D-P9-017. Only Exits 9B-2, 9B-4 and 9B-5 are Evidenced and owner-accepted. Exits 9B-1, 9B-3 and 9B-6 stay Pending.**

The [Phase 9A closeout](../history/phase-closeouts/PHASE9A_CLOSEOUT.md),
[decisions](../history/phase-closeouts/PHASE9A_GATE_DECISIONS.json) and
[risk snapshot](../history/phase-closeouts/PHASE9A_RISKS.json) preserve its history.
The [project plan](../PROJECT_PLAN.md) owns current phase and exit status.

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
| Current state | Phase 9A stays closed at 4/4 under [D-P9-010](../history/phase-closeouts/PHASE9A_CLOSEOUT.md#phase-9a-closeout-panel). Phase 9B is Open at 3/6 under [D-P9-012](#phase-9b-exit-2-acceptance-panel), [D-P9-015](#phase-9b-exit-5-acceptance-panel) and [D-P9-017](#phase-9b-exit-4-acceptance-panel). Only Exits 9B-2, 9B-4 and 9B-5 are Evidenced and owner-accepted. Exits 9B-1, 9B-3 and 9B-6 stay Pending. |
| What changed | [D-P9-019](#rea-bc-scope-panel) adds all REA B and C turnout sizes to Phase 9B for completion before Phase 10. [D-P9-018](#lms-chair-record-and-templot-development-panel) records the completed LMS chair development model as the owner's "prototype". More LMS chair development is paused until after Phase 11. |
| What now works | The LMS chair that the project keeps has three parts: a complete casting, a key and a rail. Its native checks and FreeCAD reload give PASS results. Independent review gives PASS WITH FINDINGS for the native development model. |
| Limitations/findings | The full LMS validation suite gives a FAIL result because STEP reload gives a FAIL result. STEP output is not qualified. Physical fit, production and rights clearance are not accepted. All previous acceptance limits and all 24 risk duties stay. <br><br>D-P6-008 stays Deferred — unmet. TERM-R04 stays open. Output stays private-development. Project status stays `unknown`. |
| Owner decision | D-P9-019 makes the shared turnout/crossover engine necessary before the remaining chair coverage. Make all chairs in the Templot source for private modelling and TrackTemplate development. Keep the source geometry and provenance. This direction accepts no phase exit and gives no public distribution authority. |
| Next action | Preserve the corrected C10 baseline and the fixed TO-001/XO-001 regression tests. Extend one shared turnout/crossover engine before the remaining chair coverage. Make and validate the Templot chairs through the TrackTemplate path that the project uses. Record source coverage and unresolved geometry accurately. Preserve the LMS model and its evidence with a FAIL result. Keep each new B/C combination Pending until the necessary evidence has PASS results. |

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

All six criteria stay unchanged. Only Exits 9B-2, 9B-4 and 9B-5 are Evidenced — owner-accepted.
[D-P9-012](#phase-9b-exit-2-acceptance-panel) accepts Exit 9B-2 on 2026-10-11.
[D-P9-015](#phase-9b-exit-5-acceptance-panel) accepts Exit 9B-5 on 2026-10-13.
[D-P9-017](#phase-9b-exit-4-acceptance-panel) accepts Exit 9B-4 on 2026-10-13.
Exits 9B-1, 9B-3 and 9B-6 stay Pending.

| Phase 9B exit | Original exit | Exact criterion |
| --- | ---: | --- |
| 9B-1 | 1 | Each release-candidate production format has deterministic repeat evidence for representative inputs. Preserved B14/B15 behaviour has legacy/new equivalence evidence. New procedural chair geometry uses accepted 9A definition and independent engineering evidence under D-P9-005. It does not use five-box equality. |
| 9B-2 | 2 | Timber and chair decisions and record identities stay stable across edit, save/reopen, validation and export across migrated Core trackwork. |
| 9B-3 | 6, package clearance | Each chair and support family necessary for the agreed TrackTemplate Core release candidate is complete across migrated trackwork. The accepted S1 package has an explicit licence. It has no dependency with `NC`, `NOASSERTION`, reference-only or unknown status. It has no dependency that is incompatible with the `project-cleared` commercial/publication path. The same applicable rights gate controls each other package. Before production, publication, redistribution or commercial clearance, each output-affecting Templot-derived input needs one of three dispositions. These are independent confirmation, replacement by project-cleared evidence, or an explicit compatible rights and provenance disposition. After an input change, each affected definition, geometry, pilot and output check of the final production package must give a PASS result. |
| 9B-4 | 7 | Representative output manifests reproduce the complete package/dependency classification. They cannot claim `project-cleared` if an applicable input is replaced by a restricted or unresolved source. |
| 9B-5 | 8 | Export failure cannot replace only part of an accepted output set or corrupt the editable model. |
| 9B-6 | 9 | Editing and end-to-end performance meet the provisional budgets derived from measured baselines. |

## Continuing duties and risks

[D-P6-008](../history/phase-closeouts/PHASE6_CLOSEOUT.md#phase-6-exit-4-deferral-panel)
stays in full in the [current decision register](gate-decisions.json). Its
unchanged bounded Entry/Exit improvement obligation remains mandatory
before Phase 10 beta acceptance. Richard keeps accountability and delivery
ownership until a named Phase 10 integration owner takes responsibility.
Independent review and Richard's acceptance remain mandatory. An
improvement on another workload cannot satisfy this obligation. Beta
acceptance is blocked while it remains unmet.

The 24 [live risks](risks.json) keep their owners, deadlines, treatments and
control effectiveness. PR-13 keeps the backup and restore cadence. PR-09
keeps output private-development. PR-10 and PR-18 keep the duplication and
removal gates. PR-15 and QA-R04 keep the performance duty.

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


## Compatibility output panel — 2026-11-20

<a id="runtime-compatibility-output-handling-panel"></a>

**Decision:** D-P9-023 records the owner's approval for publication of the specified outputs in `Richard-Gnitnub/tracktemplate`.
This Level 3 decision changes publication authority only.
The governance work records that authority. It does not change the product.

The manifest with owner approval has 157,516 bytes and SHA-256
`0dc9d0d13eeb9722e6d3e9e9d4c7ecdf14131fe1e8724be65bfd2ab726a2930b`.
Its bounded scope contains 160 "screenshots": one from the `gui-readiness` test and 159 from the host matrix.
It also contains 24 result records and 24 "conditional safe failure diagnostics".
These are permitted outputs. Their byte sizes and hashes are not yet known.
Missing outputs cannot give a `PASS` result.

Keep GitHub Actions evidence for 30 days. Use independent preservation.
Use only the base with previous owner approval, `b14-default-base-regenerated.FCStd`.
That base has 636,344 bytes and SHA-256
`0a655275f30aa75c6c5de61e99ca675a832870fe705bfa3b8b448ef38002ab8c`.
Do not publish "working documents, exports, private data and credentials". Do not publish unlisted outputs.
This decision gives no third-party permission or `project-cleared` status.

**Panel:** Richard is the project owner and panel chair. `/root` presents the change.
The independent reviewer, `to001_heel_quality`, examined the host matrix, bounded output scope and resource proposal before the owner decision.
The reviewer did not author those records. The reviewer shares the agent environment and filesystem.
The preserved review gives `PASS_PROPOSAL_FOR_OUTPUT_HANDLING_DECISION` and records no findings.

The panel recommendation is **Proceed with bounded conditions**.
The owner's current statement gives approval for the specified outputs and keeps the conditions below.
The panel records no unresolved finding.

| Due risk | Condition, owner and deadline |
| --- | --- |
| PR-06, PR-07, PR-21 | The change owner and independent reviewer must check exact input and output identities before transfer. Keep source classifications and notices. |
| PR-13 | The change owner must preserve evidence and failures independently. An independent reviewer must check preservation before dependent execution or cleanup. The monthly restore duty stays open. |
| PR-22 | The change owner must do checks of the software that makes the evidence. An independent reviewer must examine the frozen source, tests, input scope and limits before execution. |

No risk closes. The current assessments of control effectiveness stay the same.

**Test conditions:** The prior owner instruction gives authority to prepare and do bounded compatibility tests on GitHub for the observed host profile.
D-P9-023 adds only the specified publication authority.
Keep the `gui-readiness` test and independent result review before the full host matrix starts.
The full job has one shared 7200-second deadline for fixture generation, 57 native entries and 22 GUI groups.
It has no additional deadline for each entry or session.
The existing 4096 MiB FreeCAD limit, 256 MiB display limit, zero swap, CPU limits and task limits stay the same.

Keep the 8192 MiB host reserve and 540-second installation limit.
The `gui-readiness` limits stay 90 seconds for FreeCAD and 190 seconds for the display.
The full display limit stays 7300 seconds. The outer job limit stays 8400 seconds.
The 7200-second limit does not prove that the complete matrix can finish.

Complete "producer review and readiness" under the current workflow.
The tests need the applicable authority and conditions before they start.
The owner decision does not supply missing source, review or test evidence.
Keep the current compatibility contract unchanged until the owner accepts the host profile.
The owner's limits stay: "Runtime admission and ZY remain blocked."

**Programme limits:** Phase 9B stays `Open` at 3/6. Exits 9B-1, 9B-3 and 9B-6 stay `Pending`.
D-P6-008 stays `Deferred — unmet`. LMS stays paused.
No acceptance for physical fit, production, performance, release or a phase exit follows.
Keep the historical repair records and finite documentation limits.

**Proof/provenance:** The preserved compatibility records and current decision receipt contain the evidence.
The structured decision contains the owner's exact statement.

| Record | SHA-256 |
| --- | --- |
| `compatibility-gui-output-handling-proposal-v2.json` | `0dc9d0d13eeb9722e6d3e9e9d4c7ecdf14131fe1e8724be65bfd2ab726a2930b` |
| `matrix-output-scope-independent-review.json` | `1dd7af474a531efadd3224d087f25649337ac73a46f598a9a53efdf4e2b5c739` |
| `owner-authority.json` | `4df837f868864f616c793ad8c1a2c9e19ea79a842660702c786f833de00be1f3` |
| `owner-decision.json` | `1ae5142f40708bc01b00bf1232e6360e1a43121a62faec4cca7f48eeceb87e6a` |

## Compatibility owner instruction — 2026-11-20

<a id="runtime-compatibility-standing-instruction-panel"></a>

**Decision:** D-P9-024 records the owner's "explicit standing request" for the bounded compatibility work.
This Level 3 decision gives authority for the specified Git operations. It does not change the product or its accepted host profile.
The [decision register](gate-decisions.json) preserves the owner's instruction.

The owner gives authority for `git commit` and `git push` on `agent/runtime-compatibility-qualification`.
This authority includes subsequent `git commit` and `git push` operations in the same bounded scope.
Make the necessary pull requests. When necessary, change them.

A merge is permitted for "eligible Level 1/2 changes" after the necessary reviews and checks give PASS results.
For a pull request that contains Level 3 work, the applicable authority for the merge stays necessary.
The owner's instruction is: "Do not request permission again for routine actions covered by it."

With the applicable authority and the [D-P9-023 conditions](#runtime-compatibility-output-handling-panel), start with `gui-readiness` on GitHub.
Continue the subsequent steps that have the necessary authority and evidence.
After independent review, report the result from the "bounded runtime-compatibility qualification".
At a "repository stop condition" or when new authority is necessary, stop for an owner decision.
The owner's instruction is: "Runtime admission and ZY resumption still require my explicit approval."

**Panel:** Richard is the project owner and panel chair. `/root` reports the change.
The independent reviewer, `/root/producer_review`, examined the stop conditions for publication and the tests.
The reviewer did not author this canonical record.

The reviewer authored the `gui-readiness` software. The reviewer and implementing agent use the same workspace.
Different independent source and result reviews are necessary for that software.
The panel recommendation is **Proceed with bounded conditions**. The panel records no unresolved authority finding.

| Risk | Condition, owner and deadline |
| --- | --- |
| PR-06, PR-07, PR-21 | Before each data movement, the change owner and independent reviewer must preserve the D-P9-023 input and output scope. |
| PR-13 | The change owner must complete independent preservation. Before dependent tests or cleanup, an independent reviewer must examine that evidence. The ["Restore drill"](../RECOVERY_AND_BACKUP.md#backup-and-restore-acceptance) condition stays `Open`, with the same deadline. |
| PR-22 | The change owner must complete the necessary checks. An independent reviewer must examine the frozen source, inputs and limits before tests start. |

No risk status changes. The assessments of control effectiveness stay the same.
Keep the "evidence-handling conditions" and "execution limits" from the owner's instruction.
Keep its review requirements and recovery conditions.
Apply the same repair limits and preserve the "prior repair history". The previous `2/2` record stays the same.
Use the D-P9-019 repair authority only in its bounded scope. The limits in the documentation workflow stay the same.

**Programme limits:** Phase 9B stays `Open` at 3/6. Exits 9B-1, 9B-3 and 9B-6 stay `Pending`.
D-P6-008 stays `Deferred — unmet`. LMS stays `paused`.
This instruction gives no acceptance for physical fit, production, product performance, release or a phase exit.
It does not change the rights state.

**Proof/provenance:** The base commit is `5cdcb7f6b9926fe1178de13984ed8a91ec63f6a6`.
The file `owner-standing-instruction.json` has SHA-256 `d193c34674fa4eb09de4ccaad6a6ddfbf1a930fdd50f369652f33204e2daa19a`.
It preserves the owner's instruction that `/root` supplied. It supplies no API evidence for independent review of the instruction.
The previous authority for the "bounded runtime-compatibility qualification" and D-P9-023 stay the same.
The review receipt, `execution-stop-condition-independent-review.json`, has SHA-256 `53a53d6967574d4b22bcc0208e6abecc67c9e0b7d58411a5dd9ac14a65492661`.

## Compatibility tests stopped — 2026-11-20

<a id="runtime-compatibility-readiness-stop-panel"></a>

This Level 2 record reports a test result. It gives no new authority.

| Item | Result |
| --- | --- |
| Current state | The "bounded runtime-compatibility qualification" stopped because mandatory evidence is missing. The full host matrix did not start. |
| What changed | The [first compatibility test on GitHub](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/44783029665) has a FAIL result. It used commit `33d76895d236cded67c302c0b48faebf26c9d238`, with `attempt` set to `1`. |
| What now works | The [CI test with standalone Python](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/44779702342) at that commit gives PASS results for all 201 validators. This does not qualify the host profile. |
| Limitations/findings | The `seal`, `archive` and `publish` operations gave FAIL results. GitHub reports `"artifacts": []`. The initial diagnostic from `seal` is not available. The cause of the `seal` result is not known. |
| Owner decision | [D-P9-024](#runtime-compatibility-standing-instruction-panel) makes a decision from the project owner necessary at a "repository stop condition". There is no new decision from the project owner in the decision register. |
| Next action | Preserve the available evidence and source files for the stopped work. Report the missing evidence to the project owner. Do not start a new compatibility test or the full host matrix. |

The `run` and cleanup steps reported `success`. Their step status does not supply the mandatory host profile and cleanup results or measured values against the specified limits.
The file `readiness-source.png`, result records and diagnostics from the test on GitHub are not available with their initial bytes for independent review.
The [validation instructions](../VALIDATION.md#validation-harness-readiness) make complete evidence necessary before the full test starts.
The test did not start again.

**Independent review:** `/root/assessment_prepare` gives `NOT_READY_MISSING_MANDATORY_EVIDENCE`.
The reviewer did not write `tools/hosted_compatibility_readiness.py` or `tests/hosted_compatibility_readiness_suite.py`. The reviewer wrote `tools/compatibility_readiness_transport.py`, which moves the evidence.
This is not an independent review of that software.
The implementing agent and reviewers use the same workspace.

`/root/producer_review` did a test without FreeCAD and found a different problem.
The software that moves evidence can reject its own diagnostic for a FAIL result.
This finding does not show the cause of the `seal` FAIL result. No repair for that FAIL result occurred.

**Independent preservation:** The snapshot `runtime-compatibility-readiness-stop-20261120` contains the available command output, metadata, reviews and source files for the stopped work.
It contains 1,781 files plus its manifest. The manifest has SHA-256 `97b25460227bc6e509200a7c50e9e9deea471fa9a885246539ba3702a961a5e3`.

The independent reviewer compared the file set, bytes, hashes and file modes in the snapshot with the manifest. These checks gave a PASS result.
It does not contain the missing evidence from the test on GitHub. The previous repair records stay preserved.

**Proof/provenance:** Records are in `tmp/runtime-compatibility-qualification/autonomous-qualification-20261120/readiness-33d/` in the task worktree.

| Record | SHA-256 |
| --- | --- |
| `actual-run.log` | `64a13197938773f9021cd4f1c08d92a8aee7ca540932b02268270a741c84a514` |
| `actual-artifact-inventory.json` | `c48cd41fcc3a648f2f4909206bee6e3d3352dc0d2174ba648f2c5f55587ed9eb` |
| `actual-result-independent-review-01.json` | `6f5e5c6748d457d13bd3f9db821f52e8c5c6141d6a2f9c2a2c73eceb4c60e249` |
| `actual-result-independent-review-inventory-supplement.json` | `569d976e8537c148154d0c842e373234006d1c53379467239f5e36280446a7e1` |
| `actual-failure-source-audit-01.json` | `5718afd30840632d580a50b0b31d90b89826c7834b822178ebfb8ccea7e7e215` |
| `stop-preservation-independent-review.json` | `69c88e6c58df464df918c1bb92fcd8c9f32c89ff9fc571b2f9a73badb2ba0bec` |

Independent review of all source files for the full host matrix is not complete. Those files do not have acceptance for the full host matrix.
The project owner's instruction stays: "Runtime admission and ZY resumption still require my explicit approval." Phase 9B stays `Open` at 3/6.
The phase exit and risk status, rights state, and product performance status stay the same.

## Compatibility test repair — 2026-11-20

<a id="runtime-compatibility-readiness-repair-panel"></a>

**Decision:** D-P9-025 records the owner's instruction after the [compatibility test stopped](#runtime-compatibility-readiness-stop-panel).
This Level 3 decision authorises the "bounded investigation and evidence-preservation repair" specified in D-P9-024.
It then authorises "fresh hosted readiness" with the same bounded scope and limits.
The [decision register](gate-decisions.json) preserves the complete owner statement.

| Owner view | Current information |
| --- | --- |
| Current state | The owner authorises the specified repair work and a new `gui-readiness` test on GitHub. The previous test stays FAIL. |
| What changed | The owner supplies the decision necessary at the recorded D-P9-024 stop. |
| What now works | The instruction authorises the specified work. It supplies no result from the repair or a new test. |
| Limitations/findings | Run `44783029665` has no available initial diagnostic from `seal` or complete mandatory evidence. The instruction does not supply that evidence. |
| Owner decision | Use the repository skills. Find the cause of the `seal` failure. Make the smallest correction that the findings show is necessary. Preserve the original failure and all available evidence. |
| Next action | Complete the necessary validation and "independent review" before the new `gui-readiness` test. After an independent reviewer gives a PASS result for complete evidence from that test, continue only the "qualification steps already authorised". |

Keep the [D-P9-023 bounded scope](#runtime-compatibility-output-handling-panel), identities of the host profiles and limits.
Keep the mandatory evidence, the requirements for output and independent preservation.
Keep the evidence from GitHub for 30 days.
The project authority in D-P9-024 includes the necessary `git commit` and `git push` operations and changes to pull requests.
The owner's instruction is: "Continue without routine permission requests."

**Stop conditions:** The owner gives these conditions:

> Stop if the applicable repair allowance is exhausted, mandatory evidence remains unavailable after fresh readiness, or the work requires wider authority.

Keep the previous repair records. The previous `2/2` record stays the same, with no repairs available.
This decision gives no new repair count. It does not change any previous count.
Use D-P9-019 only in its bounded scope. The same requirements limit the number of reviews and corrections to technical documents.

**Panel:** Richard is the project owner and panel chair. `/root` supplies the instruction and owns its technical meaning.

After the owner instruction, `/root/output_producer` examined the applicable project authority and repair limits.
Then it wrote this record.
That agent previously wrote the software that produces the output.
It uses the same worktree as the implementing agents.
Its assessment of project authority gives no acceptance for repair software or a test result.

An independent reviewer must examine the repair and evidence from the new test.
The panel recommendation is **Proceed with bounded conditions**. This assessment of project authority has no unresolved finding.

| Risk | Condition, owner and deadline |
| --- | --- |
| PR-06, PR-07, PR-21 | Before inputs or outputs move, the change owner and independent reviewer must check the unchanged D-P9-023 bounded scope. |
| PR-13 | The change owner must preserve the original failure, all available evidence and previous repair records. Before tests that use this evidence or cleanup, an independent reviewer must check the preserved evidence. |
| PR-22 | Before the new test, an independent reviewer must examine the repair's exact candidate, validation results and conditions for the test. Before the "qualification steps" continue, an independent reviewer must examine complete evidence from that test. |

No risk closes. No assessment of control effectiveness changes.
Preservation in this bounded scope does not complete the monthly restore test.
The previous test with a FAIL result does not qualify the host profile. A new test cannot change that previous result.

**Programme limits:** The owner's instruction stays: "Runtime admission and ZY resumption still require my explicit approval."
Phase 9B stays `Open` at 3/6. Exits 9B-1, 9B-3 and 9B-6 stay `Pending`.
D-P6-008 stays `Deferred — unmet`. LMS stays paused.
This decision gives no other project authority for publication.
It does not change the rights state.
It gives no acceptance for physical fit, production, product performance, release or a phase exit.

**Proof/provenance:** The base commit is `b08d4d3ceffecd25b3acd0b5964ea9ef20668315`.
The file `owner-repair-instruction.json` has 1,356 bytes and SHA-256 `b15f392eca38bf1b4f6ecc15947efec41cef2fccbf9b89202b8cb37657f38b21`.
It preserves the owner's instruction that `/root` supplied. It supplies no API evidence for independent review of the instruction.
The file is in `tmp/runtime-compatibility-qualification/readiness-repair-20261120/` in the task worktree.
The previous failure records and independent preservation stay in the [stop record](#runtime-compatibility-readiness-stop-panel).

## New compatibility test stopped — 2026-11-20

<a id="runtime-compatibility-fresh-readiness-stop-panel"></a>

This Level 2 record reports a test result. It gives no new authority.

| Item | Result |
| --- | --- |
| Current state | The D-P9-025 stop condition applies because mandatory evidence is not available after the new `gui-readiness` test. The full host matrix did not start. |
| What changed | [Run 44819325835](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/44819325835) gives FAIL at commit `ceda757f084bd0d0229e8cff1afb0fe9b50bf4de`, with `attempt` set to `1`. |
| What now works | [Standalone CI](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/44814954553) gives PASS results for all 205 validators at that commit. Three tests in these validators correctly did not run. This does not qualify the host profile. |
| Limitations/findings | The `acquire`, `archive` and `publish` steps gave FAIL results. The `run` and `seal` steps did not run. GitHub reports `"artifacts": []`. |
| Owner decision | The [D-P9-025 stop conditions](#runtime-compatibility-readiness-repair-panel) show that an owner decision is necessary before more repair or one more compatibility test. |
| Next action | Preserve all available evidence. Report the stop to the project owner. Without that decision, do not repair. Without that decision, do not do the test again. Without that decision, do not start the full host matrix. |

The review shows 21 mandatory files that are missing from steps that started.
Diagnostic output that the `acquire`, `archive` and `publish` steps wrote is not available. Their causes are `CANNOT_VERIFY`.
The last step to send evidence gave a FAIL result because `compatibility-readiness-final.tar` was missing.
The cleanup step reports `success`, but its records from the test are missing. This step status does not prove cleanup or resource use in the limits.

**Independent review:** `/root/assessment_prepare` reports `STOP_MISSING_MANDATORY_EVIDENCE_AFTER_FRESH_READINESS`.
That reviewer wrote the software that sends evidence. `/root/producer_review` independently examined the cause and stop condition.
The second reviewer wrote the GUI test software, and that software did not change. These result reviews do not accept the software that these reviewers wrote.
The two reviewers use the same task worktree.

**Independent preservation:** The approved USB contains copies of all available evidence and the two reviews.
The new snapshot, `fresh-readiness-44819325835`, contains 22 files with 321,156 bytes, plus its manifest.
An independent reviewer compared the file set, bytes, hashes, file types and file modes. These checks gave PASS results.
The missing evidence is not available. This bounded preservation does not complete the restore test that is necessary each month.

The [previous test](#runtime-compatibility-readiness-stop-panel) stays FAIL. The previous repair records and `2/2` record do not change.
The owner's instruction stays: "Runtime admission and ZY resumption still require my explicit approval."
Phase 9B stays `Open` at 3/6. No phase exit, risk status, rights state or product performance status changes.

**Proof/provenance:** Records are in `tmp/runtime-compatibility-qualification/readiness-repair-20261120/` in the task worktree.

| Record | SHA-256 |
| --- | --- |
| `fresh-readiness-44819325835/actual-independent-review.json` | `00d03e6fc8ed140ad8410d5cb812a029cb96e210e8d7c8039f97afe7106cfd63` |
| `fresh-readiness-44819325835-cause-stop-independent-review.json` | `2b37540ed0599d357ec43b87b04d82d13be52c518d6a670cb0d0c24bc1216bfd` |
| `fresh-readiness-stop-preservation-manifest.json` | `90b41a17fb0a111297221995b1345c3353d1394d493607d7c97701bc6ca6948b` |
| `fresh-readiness-stop-independent-preservation-readback.json` | `1b88f1189ebebe2b85749c158990fbd9e2d34fb334b1c75c6292033b15e7f7d6` |

## One compatibility test on GitHub — 2026-11-21

<a id="runtime-compatibility-acquisition-diagnostic-panel"></a>

**Decision:** D-P9-026 records project authority for the "separate acquisition-only entry" and one test on GitHub only.
The [decision register](gate-decisions.json) preserves the full project owner instruction.
This Level 3 change adds project authority for that test after the [stopped test](#runtime-compatibility-fresh-readiness-stop-panel).
It does not authorise the stopped tests to qualify the host profile to start again.

| Item | Result |
| --- | --- |
| Current state | The project owner authorises work to prepare the diagnostic. The new test has no result. |
| What changed | After the necessary independent reviews, CI and checks of independent preservation give PASS results, `/root` can start the single test. No new approval from the project owner is necessary. |
| What now works | For the previous work to prepare the diagnostic, independent reviews and CI for standalone Python have PASS results. These results do not qualify a host profile. |
| Limitations/findings | Tests 44783029665 and 44819325835 keep their FAIL results. The 21 missing items of initial evidence stay missing. The previous `2/2` repair evidence does not change. |
| Owner decision | Prepare the "separate acquisition-only entry". Get an independent review. Then freeze the exact candidate. Before the test starts, record its full commit SHA. Keep PR #288 as a draft pull request. |
| Next action | Complete the necessary independent reviews, CI and independent preservation for the exact candidate. Then do the one test. Then get an independent review of its evidence. |

**Conditions:** Use one "first-attempt Ubuntu 24.04 X64 job, serial and without retry".
The limits are 540 seconds for installation, 60 seconds for "acquisition" and 1800 seconds for the full "job".
Keep the "approved base", input identities, ["handling scope"](#runtime-compatibility-output-handling-panel) and "resource limits".

Keep the "separate diagnostic artifact" for 30 days. Complete "cleanup". Get an independent review of the evidence. Use independent preservation for the evidence.
If you cannot obey a necessary condition or more project authority is necessary, stop before the test.

The project owner's instruction is: "Stop before GUI execution, sealing, fixture generation or matrix execution, regardless of the acquisition result."
The project owner's instruction is: "Successful acquisition establishes non-reproduction only; it does not explain the earlier failures or qualify the runtime."

The new test cannot supply the missing initial evidence. It does not change the recorded number of repairs.
The project owner's instruction is: "Runtime admission and ZY remain blocked."

**Safety/risk panel:** Richard is the project owner and panel chair. `/root` owns the change and supplies the controlled meaning.
`/root/diagnostic_authority_author` examined the project owner instruction, previous independent reviews, preserved evidence and applicable project authority before it wrote this canonical record.
That agent wrote no software or tests. The agents use the same worktree.
The independent reviewers for this assessment are in the same agent group.

Independent quality review and security/recovery review of the new software are necessary.
The panel recommendation is **Proceed with bounded conditions**. The panel gives no different recommendation about this project authority.
The causes of the previous FAIL results stay unknown because the initial diagnostics are missing.

| Risk | Condition, owner and deadline |
| --- | --- |
| PR-06, PR-07, PR-21 | Before data move, `/root` and the independent reviewer must validate that the input identities did not change. They must also validate that the "handling scope" did not change. |
| PR-13 | Before the test starts, `/root` must preserve the exact candidate and evidence. An independent reviewer must validate that independent preservation. After the test, get an independent review of its evidence. Then use independent preservation for that evidence. |
| PR-22 | Before the test starts, `/root` must get the necessary independent reviews and CI results. Record the full commit SHA for the test. After the test, an independent reviewer must examine the result and its limitations. |

All risks keep their recorded status. No assessment of control effectiveness changes.
Bounded independent preservation does not complete the test in [Backup and restore acceptance](../RECOVERY_AND_BACKUP.md#backup-and-restore-acceptance).
[The recorded project authority for Git](#runtime-compatibility-standing-instruction-panel) applies. PR #288 stays a draft pull request. Do not merge it.

Phase 9B stays `Open` at 3/6. Exits 9B-1, 9B-3 and 9B-6 stay `Pending`.
D-P6-008 stays `Deferred — unmet`. LMS stays paused.
No rights state changes. The project owner accepts no production, product performance, release or phase result.

**Proof/provenance:** The base commit for this work is `3474c3b1a649a2a5158b8811a7e5a92ff2ac081a`.
The project owner instruction is in `owner-instruction.txt` in `tmp/runtime-compatibility-qualification/acquisition-diagnostic-20261121/` in the task worktree.

It has 1245 bytes and SHA-256 `71b317be170dd7541f8a4deea759182ca6cecf6ff693a1c79d363dda4bc96b33`.
`/root` supplied this instruction. This canonical record supplies no API evidence for independent review of that instruction.

Independent reviews of the previous work to prepare the diagnostic are in `tmp/runtime-compatibility-qualification/diagnostic-preparation-20261120/`.
They give PASS results for commits `8d83e99a3687d65a81a30ee3f0d22cc3c8558987` and `3474c3b1a649a2a5158b8811a7e5a92ff2ac081a`.
[CI evidence for 44840687278](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/44840687278) gives PASS results for all 205 validators at the second commit.
Three tests correctly did not run. Their diagnostics give "private 556b archive unavailable".
The independent preservation evidence and `usb-unmount.json` are in `tmp/runtime-compatibility-qualification/diagnostic-closeout-20261121/`.

These previous results are not sufficient for the necessary independent reviews, CI or independent preservation of the new exact candidate.

## Compatibility decision D-P9-027 — 2026-11-21

<a id="runtime-compatibility-transport-refusal-panel"></a>

This Level 3 decision authorises the reviewed repair and one more test on GitHub.
The [decision register](gate-decisions.json) preserves the exact project owner instruction.
The new authority is different from [D-P9-026](#runtime-compatibility-acquisition-diagnostic-panel).

| Item | Result |
| --- | --- |
| Current state | [Test 44889308906](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/44889308906) gives FAIL. Its independent review gives `STOP_EVIDENCE_INCOMPLETE`. The test's GitHub API record has no items in `artifacts`. Twenty-four mandatory files from the test are missing. |
| What changed | The project owner authorises the reviewed repair and only one more test with the "separate acquisition-only entry". The previous `2/2` repair evidence does not change. D-P9-026 used its one permitted test. |
| What now works | Tests in standalone Python show that a different diagnostic can stay available when `archive` and `publish` give FAIL results. Independent review of the repair gives PASS. These results apply to the reviewed `proposal.patch` only. |
| Limitations/findings | The cause of the previous test's FAIL result stays unknown. The repair gives a `reason_code` from a specified set. It does not supply missing initial evidence. The initial diagnostic keeps its FAIL result. |
| Owner decision | Apply the reviewed repair. Use D-P9-027 and the new project owner instruction for the new test. Keep the conditions below. |
| Next action | Get independent review, CI and independent preservation for the exact candidate. When these checks give PASS results, record its full commit SHA. Then do the one more test. |

The `acquire` step of test 44889308906 reports `success`.
The `archive` and `publish` steps give FAIL results.
The step status does not give complete evidence for "non-reproduction".
The initial evidence for "cleanup", use within the "resource limits" and records kept for 30 days is missing.
The independent review and independent preservation of all available evidence give PASS results for their bounded scope.
These results do not change the FAIL result of the test.

**Conditions:** Keep the [D-P9-026 test conditions](#runtime-compatibility-acquisition-diagnostic-panel).
Use one "first-attempt Ubuntu 24.04 X64 job, serial and without retry".
The limits stay 540 seconds for installation, 60 seconds for "acquisition" and 1800 seconds for the full "job".
Keep the "approved base", exact input identities, "handling scope" and "resource limits".

Keep the diagnostic evidence for 30 days. Complete "cleanup".
Get an independent review of the result. Use independent preservation for the evidence.

This decision adds one test only. It does not authorise any previous test to start again.
Keep the previous FAIL results, 21 missing items of initial evidence and `2/2` repair evidence.
Keep the D-P9-026 result. Its one permitted test is complete (`1/1`).

After the new test, stop. Do not do the test again. This decision authorises no more repairs.
If you cannot obey a condition, stop before the test.

The D-P9-026 owner instruction applies: "Stop before GUI execution, sealing, fixture generation or matrix execution, regardless of the acquisition result."
"Runtime admission and ZY remain blocked."
The [recorded project authority for Git](#runtime-compatibility-standing-instruction-panel) applies.
Keep PR #288 as a draft pull request. Do not merge it.

**Safety/risk panel:** Richard is the project owner and panel chair. `/root` owns the change and supplies the controlled meaning.
`/root/diagnostic_preservation_plan` wrote `proposal.patch`.
`/root/diagnostic_authority_author/sole_documentation_review` gave independent quality review and security/recovery review before it wrote this canonical record.
`/root/final_source_rebind` gave PASS for independent preservation of the result and reviewed repair.

The agents use the same worktree. The panel recommendation is **Proceed with bounded conditions**.

The PR-06, PR-07, PR-13, PR-21 and PR-22 conditions in D-P9-026 apply to the new candidate and result.
The named owners and deadlines stay. All 24 risk duties stay. No risk status or assessment of control effectiveness changes.
This independent preservation does not complete the test in [Backup and restore acceptance](../RECOVERY_AND_BACKUP.md#backup-and-restore-acceptance).

Phase 9B stays `Open` at 3/6. Exits 9B-1, 9B-3 and 9B-6 stay `Pending`.
D-P6-008 stays `Deferred — unmet`. LMS stays paused.
No rights state changes. The project owner accepts no production, product performance, release or phase result.

**Proof/provenance:** The previous test used commit `a05049ba3e3ab9b34ed907039d4e73547689e6e4`, with `attempt` set to `1`.
The records below are in `tmp/runtime-compatibility-qualification/acquisition-diagnostic-20261121/` in the task worktree.

| Record | SHA-256 |
| --- | --- |
| `hosted-diagnostic/independent-outcome-review.json` | `3386b414e51692fc62be91b1fa14ad3de74047499640176d86e92410fde901fe` |
| `result-preservation-review/independent-result-preservation-readback.json` | `f8f0c816cf1ce13104515c5594e20011659a8d61e26fd1a5ebc08e3c0aef39fe` |
| `transport-refusal-proposal-20261121/proposal.patch` | `4d10d7716acbc98f5fd5271fe97a8794d91a52f23847672ed3706620a45b4715` |
| `transport-refusal-independent-review/independent-source-review.json` | `4becd329b728d5048cb3e811893412a1dd40384ce442546b921cb5d1e00a7146` |
| `offline-proposal-independent-readback-corrected.json` | `0d4023d2586b42dac3710ec3d59d9e81c54b9ad605b3ab36b9ae2ec669fb697a` |

The review records 11 tests in `focused` and 50 regression tests. The independent reviewer also did a test of the `private-path` diagnostic. These tests give PASS results.
The baseline test correctly gives FAIL.
The review also preserves a `fixture-or-harness-defect` from its first regression test. The corrected regression test gives PASS.

The tests use local copies and simulated GitHub step results. They do not show that GitHub can send and receive the diagnostic evidence. They do not identify the previous test's cause.
The checks cannot show whether software with the same access changed a permitted value before the tool made the diagnostic file.

The new project owner instruction is in `owner-instruction.txt` in `tmp/runtime-compatibility-qualification/transport-refusal-repair-20261121/`.
It has 119 bytes and SHA-256 `f4f3e129f36b1544ace05dcfbeb8cb53e453462e43df422fb8adb9da0b217a74`.
`approved-proposal-context.json` in that directory records the controlled meaning that `/root` supplied.
This canonical record supplies no API evidence for independent review of the instruction.

## Preservation of compatibility diagnostic evidence — 2026-11-21

<a id="runtime-compatibility-partial-preservation-panel"></a>

**Level 2 result:** Permitted initial files now stay available when a content check rejects a different file.
Rejected bytes stay private. The repair does not change them.
`transport/member-refusals.json` gives only permitted filenames and specified values for each content check with a FAIL result.
If a content check rejects a file, evidence status stays `FAIL`. Mandatory evidence checks do not change.

The same proof in standalone Python gives a FAIL result before the repair and a PASS result after it.
The proof uses a simulated private path. The two diagnostic files preserve permitted bytes.
The last diagnostic stays `FAIL`.
Independent quality review and security/recovery review give PASS results.
The 62 tests in standalone Python also give PASS results.

[Test 44903313796](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/44903313796) keeps its FAIL result. Twenty-four mandatory files stay missing.
Its rejected filename stays unknown. This repair supplies evidence for subsequent diagnosis. It does not qualify a host profile.

The latest project owner instruction is: "Codex lets go and get over this problem, you're doing great".

This record is for work to prepare the repair. The [recorded Git authority](#runtime-compatibility-standing-instruction-panel) applies.
A project owner decision is necessary before one more test on GitHub. PR #288 stays a draft pull request.

The previous `2/2` repair history, D-P9-026 `1/1` and D-P9-027 `1/1` do not change.
Phase 9B stays `Open` at 3/6. "Runtime admission and ZY remain blocked."

**Proof/provenance:** The proof and independent review are in `tmp/runtime-compatibility-qualification/private-path-resolution-20261121/` in the task worktree.

## Compatibility decision D-P9-028 — 2026-11-21

<a id="runtime-compatibility-partial-diagnostic-panel"></a>

This Level 3 decision authorises one more test with the "separate acquisition-only entry".
The [decision register](gate-decisions.json) preserves the project owner instruction: "I agree Codex, whatever resource nessecary to overcome this issue".
The owner accepts the reviewed test below. No increase in the "resource limits" is necessary.

| Item | Result |
| --- | --- |
| Current state | [Test 44903313796](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/44903313796) stays FAIL with 24 mandatory files missing. D-P9-027 used its one permitted test. |
| What changed | D-P9-028 authorises one new test. The previous `2/2` repair history and D-P9-026 and D-P9-027 `1/1` results do not change. |
| What now works | Tests in standalone Python show that the [repair](#runtime-compatibility-partial-preservation-panel) preserves permitted initial files when a content check rejects another file. Independent review, CI and independent preservation give PASS results for the prepared commit below. |
| Limitations/findings | The previous rejected filename and cause stay unknown. The new test has no result. |
| Owner decision | Do the reviewed test once, with the conditions below. Keep PR #288 as a draft pull request. Do not merge it. |
| Next action | Complete the necessary reviews, CI and independent preservation for the exact candidate. Record its full commit SHA. Then do the one test. |

Keep the [D-P9-026 conditions](#runtime-compatibility-acquisition-diagnostic-panel): one "first-attempt Ubuntu 24.04 X64 job, serial and without retry".
Keep the limits of 540 seconds for installation, 60 seconds for "acquisition" and 1800 seconds for the full "job".
Keep the approved base, exact input identities, [handling scope](#runtime-compatibility-output-handling-panel), mandatory evidence and "resource limits".
Keep the diagnostic evidence for 30 days. Complete "cleanup". Get an independent review of the result and use independent preservation.

Stop after the one test, regardless of its result. Do not do it again or make more repairs under this decision.
Stop before GUI execution, sealing, fixture generation, readiness or matrix execution.
If a necessary condition cannot be met, stop before the test.
Successful "acquisition" shows "non-reproduction" only. It does not explain previous failures or qualify the host profile.
"Runtime admission and ZY remain blocked."

**Safety/risk panel:** Richard is the project owner and panel chair. `/root` owns the change and supplies the controlled meaning.
`/root/partial_evidence_author` completed independent quality review and security/recovery review of the prepared change. This agent did not write the reviewed software or tests.
The agents share one team and worktree. The recommendation is **Proceed with bounded conditions**.

The PR-06, PR-07, PR-13, PR-21 and PR-22 conditions, owners and deadlines in D-P9-026 apply to the new exact candidate and result.
All 24 risk duties and recorded risk statuses stay. The [recorded Git authority](#runtime-compatibility-standing-instruction-panel) applies.
Phase 9B stays `Open` at 3/6. All previous exclusions stay. This decision accepts no host profile or phase result.

**Proof/provenance:** The prepared commit is `b14b0454a90809274d9c170dc3c20defca220ed1`.
The accepted `proposed-hosted-scope.json` has 3912 bytes and SHA-256 `70701dbf1c16df9f79df30a154d5dd2e60fe94e03313bd602116cfa38fe362cd`.
It is in `tmp/runtime-compatibility-qualification/private-path-resolution-20261121/` with its reviews and evidence.
These previous PASS results do not replace the necessary checks of the new exact candidate.

The new `owner-instruction.txt` is in `tmp/runtime-compatibility-qualification/partial-preservation-diagnostic-20261121/`.
It has 66 bytes and SHA-256 `e52cf467250d8a8c7e43742c2066760e565e22f906890d4ba8776e352dfb30db`.
`approved-proposal-context.json` in that directory records the controlled meaning from `/root`.


## Compatibility decision D-P9-029 — 2026-11-21

<a id="runtime-compatibility-installer-repair-panel"></a>

This Level 3 decision records the project owner instruction: "excellent, please carry that out, unlimited repair resource granted".
The [decision register](gate-decisions.json) owns the complete bounded authority.

| Item | Result |
| --- | --- |
| Current state | [Test 44921692213](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/44921692213) stays FAIL. It preserved 23 of 24 mandatory files. The checks rejected `operational/installer-output.log` with `private-path`. |
| What changed | D-P9-029 authorises the necessary repairs to the installation commands and their tests. No maximum number of repairs applies before the one permitted test on GitHub. Each repair needs evidence. The documentation profile does not change. |
| What now works | The preserved files give PASS results for "acquisition" and "cleanup". Output from a previous installation contains a diagnostic from `flatpak`. |
| Limitations/findings | The rejected file is not available. The previous diagnostic does not show the contents of the rejected file or the causes of previous FAIL results. |
| Owner decision | Correct the installation commands that cause the diagnostic. Preserve the complete permitted output without changes. Then do one test with the "separate acquisition-only entry". |
| Next action | Show the repair with preserved output and simulated commands in standalone Python. Complete independent review, CI and independent preservation for the exact candidate. Record its full commit SHA before the test. |

Keep the [D-P9-026 conditions](#runtime-compatibility-acquisition-diagnostic-panel): one "first-attempt Ubuntu 24.04 X64 job, serial and without retry".
Keep the limits of 540 seconds for installation, 60 seconds for "acquisition" and 1800 seconds for the full "job".
Keep all input identities, [D-P9-023 limits](#runtime-compatibility-output-handling-panel), mandatory evidence and "resource limits".
Keep this condition from the controlled meaning: "do not purchase new paid compute, hosting or storage services/subscriptions for this task". Do not weaken the checks of output. Do not replace mandatory initial output with changed text.

The test must stop before "GUI execution", "sealing", "fixture generation", "readiness" or "matrix execution".

Keep its evidence for 30 days. Complete "cleanup". Complete independent review of the result. Complete independent preservation.

If the result is FAIL or not complete, stop after independent preservation and independent review. Do not do the test again. Do not make more repairs with this authority.

If independent review gives PASS for complete evidence, continue only with the steps that [D-P9-024](#runtime-compatibility-standing-instruction-panel) authorises.
Each step needs its applicable conditions. A PASS result for "acquisition" shows "non-reproduction" only.

**Safety/risk panel:** Richard is the project owner and panel chair. `/root` owns the change and controlled meaning.
`/root/partial_evidence_author` supplied programme advice independently and did not make the proposed product change.
The agents are in the same team and worktree. The panel recommendation is **Proceed with bounded conditions**.

The D-P9-026 risk conditions, risk owners and deadlines apply. All conditions and recorded statuses for the 24 risks stay.

Preserve all previous FAIL results, the `2/2` repair record and D-P9-026, D-P9-027 and D-P9-028 `1/1` results.
The recorded Git authority applies. Keep PR #288 as a draft pull request. Do not merge it.
"Runtime admission and ZY remain blocked." Phase 9B stays `Open` at 3/6. All previous acceptance exclusions stay.

**Proof/provenance:** The records are in `tmp/runtime-compatibility-qualification/installer-environment-repair-20261121/`.
`owner-instruction.txt` has 68 bytes and SHA-256 `7220f8f3cca48e3bfaa3dcf1e908139b04674d90016d003ec67e609c09aeaff5`.
`approved-proposal-context.json` records the controlled meaning from `/root`.
The accepted `proposed-hosted-scope.json` has 4489 bytes and SHA-256 `1daa6a9548ad90125e613dcdc49ea0a5627ecdb812254d0a56bc3deb2281a604`.

## `gui-readiness` version diagnostic — 2026-11-27

[Test 44932059978](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/44932059978) gave a `FAIL` result.
Its `run_attempt` was `1`.
Its source commit was `31bb9d34544f53d2f3e8275b1df851f063658fab`.
The GUI test and cleanup gave `PASS` results.
The `seal` command gave `EvidenceError: renderer version differs`.

The independent reviewer validated the two files from GitHub.
Each of these files contains the 47 necessary files from the test.
The 47 files include `logs/seal.log`. This file contains the error.
The rejected `GL_VERSION` value, `readiness-source.png`, and `result.json` are not available.
The cause of the version difference is unknown.

The change adds a diagnostic to `logs/seal.log`.
The diagnostic gives the exact rejected `GL_VERSION` value only if the value is permitted in the diagnostic.
For other rejected values, the diagnostic gives `withheld`.
The `seal` command continues to reject these values.

A test in standalone Python used sample values.
The test validated the diagnostic in the two files that the test made.
In this test, the result from `complete` stayed `FAIL`.

The project owner gave this instruction.

> I authorise bounded renderer diagnosis and safe capture of the rejected OpenGL version. Make the smallest repair the evidence supports and get independent review. Keep existing limits. Runtime admission and ZY stay blocked.

The [D-P9-023 limits](#runtime-compatibility-output-handling-panel) stay the same.
The previous `FAIL` results stay.
The result of `2/2` for the previous repairs stays the same.
The [applicable condition](#runtime-compatibility-readiness-repair-panel) makes a project owner decision necessary before a new test.
The full host matrix stays `Blocked`.

The files for the independent review and independent preservation are in
`tmp/runtime-compatibility-qualification/post-d29-readiness-preparation-20261121/`.
The file for the independent review is `hosted-readiness/independent-outcome-review.json`.
Its SHA-256 is `3a5a67dc598037f3897c6c28f0ebf9b44f0cf35376efcd3e10f92c964a26db8a`.

## Version check for `gui-readiness` — 2026-11-27

[Test 46063204234](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/46063204234) used commit `93baaaf4561b807a21057e33da1bd9d2f98c6128`.
The independent review gave a `PASS` result for the diagnostic.
The `gui-readiness` result stays `FAIL`.
The two files from GitHub contain all 47 necessary files from the test.
The independent reviewer compared the copies on a separate device with the files from GitHub.
The files and the copies were the same.

The `seal` command rejected `4.6 (Compatibility Profile) Mesa 26.2.7 (git-b69adc2adf)`.
In a separate check, the same rule accepted the value without ` (git-b69adc2adf)`.
The value from test `44932059978` is unknown.

The new version check accepts ` (git-[0-9a-f]{10})` after the `Mesa` version.
This part of the value is optional.
The other checks stay the same.

In a test in standalone Python, the new version check accepted the value from test `46063204234`.
The check rejected incorrect values in the test in standalone Python.

The project owner gave this instruction.

> I authorise the smallest fix to accept the Mesa git suffix. Get independent review, then run one hosted readiness after CI and preservation pass. Keep existing limits. No retry or matrix. Runtime admission and ZY stay blocked.

The [D-P9-023 limits](#runtime-compatibility-output-handling-panel) stay the same.
The previous `FAIL` results and the `2/2` result for previous repairs stay the same.
The full host matrix stays `Blocked`.

The file for the independent review is
`tmp/runtime-compatibility-qualification/renderer-hosted-diagnostic-93baaaf/hosted-readiness/independent-outcome-review.json`.
Its SHA-256 is `016bf7ebdf5f1bc29522ff01eda2078c4ec9f2eeedde77baac4f6992165e6204`.

## Change to `primary_download` — 2026-11-27

The `gui-readiness` result from commit `c0e82cec038dd363e92bf0ae10c071841f89e326` is `FAIL`.
The GUI, `seal` and cleanup checks gave `PASS` results.
The `primary_download` step gave `Found 0 artifact(s)` 0.22 seconds after GitHub gave the file its ID.
The cause is unknown. [Test 46066942635](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/46066942635)

Independent reviewers compared each file from GitHub with its copy.
The SHA-256 values were the same.
The independent review file is `tmp/runtime-compatibility-qualification/mesa-suffix-readiness/hosted-readiness/independent-outcome-review.json`.
Its SHA-256 is `e29e2e17251df763bdb3bea63bdc197777696781e6b50a309fccfed50e02766d`.

The project owner gave this instruction for the repair to `primary_download`.

> cool, I authorise the repair

The step waits for two seconds. The time limit of 60 seconds includes these two seconds.
Then it uses `actions/download-artifact` one time with the ID from `primary_upload`.
For each of the two files from GitHub, the test compares the byte size and SHA-256 with the values for its source file.

The previous `FAIL` results and the `2/2` result for the previous repairs stay the same.
The [D-P9-023 limits](#runtime-compatibility-output-handling-panel) stay the same.
Approval from the [project owner](#runtime-compatibility-readiness-repair-panel) is necessary before a new `gui-readiness` test starts.
The full host matrix stays `Blocked`.

The repair does not change this instruction from the project owner.

> Runtime admission and ZY remain blocked.

## Evidence checks for the host matrix — 2026-11-27

The `seal` command checks the necessary files in `diagnostic-private` for each completed `native` test.
The Phase 5 check compares the diagnostic from `rpc_server.py` with the applicable source file.
The `seal` command preserves the permitted diagnostic bytes.
For a Phase 5 test with this diagnostic, the result stays `FAIL`.

Two tests in standalone Python gave FAIL results for commit `49c35018db23ce924f9e8f8f55f73bf2e3bd1eaa`.
The `seal` command accepted the evidence when `n24-report.txt` for `native-24` was missing.
For the Phase 5 selection test, the `seal` command rejected the diagnostic for the FAIL result.

The `gui-readiness` result for commit `49c3501` stays `PASS`.
The source check for the host matrix rejects the source hashes from that test because `compatibility_evidence_output.py` changed.

The project owner gave this instruction.

> I authorise the smallest fixes to the Native 24 and Phase 5 evidence paths. Get independent review, then run the one authorised matrix once existing checks pass. Keep existing limits. No retry. Runtime admission and ZY stay blocked.

The [D-P9-023 limits](#runtime-compatibility-output-handling-panel) stay the same.
The `2/2` result for the previous repairs stays the same.

## B15 load check for `native-07` — 2026-11-27

The host matrix result for `a68b9aa` stays `FAIL`.
The independent review shows seven `PASS` results, one `FAIL` result, and 72 `NOT_RUN` results. [Host matrix test 46079529039](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/46079529039)

The file `guard/stdout` for `native-07` contains two lines that start with `TRACKTEMPLATE_MATRIX_ENTRY=`.
The cause of the two lines is unknown.
The file `guard/stderr` contains `The frozen B15 definitions could not load.`.
The file does not show the Python error that caused this output.

The test in standalone Python 3.13.16 gave `Diagnostic B15 console argument differs`.
Without `show_empty=True`, `ast.dump` in Python 3.13.16 does not include `keywords=[]` in the output for this argument.
The new check includes `keywords=[]` in that output to keep the accepted SHA-256 value.
The B15 file and the conditions that the file must meet stay the same.
The same test gave a `PASS` result after the change.

For the specified B15 load error in `native-07`, the launcher adds a diagnostic to `guard/stderr`.
Tests in standalone Python showed that the diagnostic contains only permitted codes and that the launcher gives the same Python error.

The project owner gave this instruction.

> I authorise bounded Native 07 diagnosis and safe capture of the B15 load exception. Preserve the failure, make the smallest fix the evidence supports, and get independent review. No matrix retry. Runtime admission and ZY stay blocked.

The `2/2` result for the previous repairs stays the same.
The limits stay the same. [D-P9-023 limits](#runtime-compatibility-output-handling-panel)
The evidence from the host matrix and the independent preservation records are in `tmp/runtime-compatibility-qualification/matrix-qualification-a68b9aa/`.

## Hosted check for `native-07` — 2026-11-28

The project owner gave this instruction.

> I authorise one hosted check limited to Native 07 once existing checks pass. Keep existing limits. Independently review and preserve the result. No retry or full matrix. Runtime admission and ZY stay blocked.

With the `native07-check` control, the workflow selects only the `native-07` test from the approved host matrix.
The check uses the same approved input file, host profile and process limits as the host matrix.
The time limit for this test is 900 seconds.
Before the check starts, the independent review, validation and preservation must each give a `PASS` result for the exact source.

The launcher starts the test one time.
If the launcher starts again during this check, it writes a record and stops before a second test starts.
The GitHub workflow does the cleanup and evidence checks for `native-07`.

For a `PASS` result, the output must contain each of these lines one time.

- One entry line with the prefix `TRACKTEMPLATE_MATRIX_ENTRY=`.
- `Phase 3 transition routing FreeCAD smoke test passed`.
- `TRACKTEMPLATE_MATRIX_ENTRY_COMPLETE`.

The workflow keeps the permitted evidence files from the test.
The workflow compares the byte count and SHA-256 hash of each of the two files from GitHub with its source.
The result must have independent review and independent preservation.

The previous host matrix result stays `FAIL`.
The `2/2` result for the previous repairs stays the same.
The review, output and preservation conditions stay the same. [D-P9-023 limits](#runtime-compatibility-output-handling-panel)

## Initial controls check for `native-07` — 2026-11-28

The initial controls check gave a `FAIL` result.
The `native-07` test did not start. [Test 46132725944 on GitHub](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/46132725944)

The two evidence files from GitHub gave no diagnostic for the error in the initial controls check.
The cause of the error is unknown.

A local test used a specified error in the initial controls check.
The workflow gave the same `FAIL` result.
The two evidence files from the local test also had no diagnostic for the error.

After the change, the workflow keeps a permitted error code in `logs/seed.log`.
The workflow includes `logs/seed.log` in the evidence files only if its bytes are the same as the bytes of a permitted diagnostic.
If the last step can read the permitted error code, that step shows the code in its output.
The workflow keeps the full error only in `compatibility-matrix-private/seed.txt` when it can use that file.

The same local test after the change showed the permitted error code in the two evidence files.
The bytes in each copy were the same as the source bytes.
The workflow result stayed `FAIL`.

The project owner gave this instruction.

> I authorise bounded diagnosis and safe capture of the initial controls-check error. Preserve the failure, prove the smallest fix offline and get independent review. No retry or full matrix. Runtime admission and ZY stay blocked.You have unlimted repair resources to get over this issue.

The previous host matrix result stays `FAIL`.
The `2/2` result for the previous repairs stays the same.
The review, output and preservation conditions stay the same. [D-P9-023 limits](#runtime-compatibility-output-handling-panel)

## Launcher for `native-07` — 2026-11-28

The `native-07` check on GitHub gave a `FAIL` result.
The launcher started the test one time.
When the launcher started again, it wrote `TRACKTEMPLATE_NATIVE07_REENTRY_REFUSED` and stopped before the test started again.
The error from the test is unknown. [Test 46139895022 on GitHub](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/46139895022)

In `Application::processFiles`, FreeCAD uses `loadModule` for a `.py` file.
If `loadModule` gives `Base::PyException`, FreeCAD uses `runFile` for the same file.
For a `.FCMacro` file, FreeCAD uses `runFile` directly. [FreeCAD source](https://github.com/FreeCAD/FreeCAD/blob/4fd3bf320d9566a27e60069fc8387448aaa3a094/src/App/Application.cpp#L2804-L2818)

For this check, the launcher file is `entry.FCMacro`.
The launcher adds the directory of the test to `sys.path`.
The launcher starts the test as `__main__`.
If the launcher starts again during this check, it stops before the test starts again.

For an error in the test, the launcher writes a permitted diagnostic to `stderr`.
The launcher uses `SystemExit(1)` for the same error.
The `seal` command rejects evidence with this diagnostic.

Before the change, a test in standalone Python gave `ModuleNotFoundError` for a file in the same directory.
After the change, the same test found the file.
For a specified error, the test showed the permitted diagnostic and `SystemExit(1)`.

The project owner gave this instruction.

> please carry out the repair

The result for the previous repairs is `2/2`.
The project owner also gave this instruction.

> Runtime admission and ZY stay blocked.

## Launcher and cleanup checks for the host matrix — 2026-11-28

The full host matrix gave 7 `PASS` results, 1 `FAIL` result and 72 `NOT_RUN` results.
The result for the full host matrix stays `FAIL`. [Test 46079529039 on GitHub](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/46079529039)

On GitHub, the `native-07` check with commit `243b03bb1923f317eb32a804c083bff8b321906a` gave a `PASS` result.
FreeCAD used `entry.FCMacro` to start the test one time.
The independent review included the test output, the cleanup results and the two files from GitHub.
An independent review gave a `PASS` result for the evidence on a different device. [Test 46144664431 on GitHub](https://github.com/Richard-Gnitnub/tracktemplate/actions/runs/46144664431)

The full host matrix uses the same launcher for `native-07`.
The `seal` command makes sure that the test output shows one start.
If the launcher gives a diagnostic for an error, the `seal` command rejects the evidence.
For a `PASS` result, the test output must contain `Phase 3 transition routing FreeCAD smoke test passed` one time.

The `guard/stderr` file from the test on GitHub contained 0 bytes.
The `guard/stderr` file can contain 0 bytes.
The file must have type `S_IFREG` and `st_nlink=1`.
The `seal` command rejects a symbolic link.

In the two tests on GitHub, `systemctl stop` returned `5`.
The output from each `systemctl show` command contains `ActiveState=inactive`, `SubState=dead` and `Job=`.
For `.service`, the output also contains `MainPID=0`, `ControlPID=0` and `ControlGroup=`.

If `deadline_cancellation_exit` is `5`, `guard/deadline-clearance.json` must contain the two results.
The `Id` data must agree with `watchdog` in `guard/result.json`.
The `seal` command makes sure that each result contains the correct data.
The `seal` command also makes sure that process cleanup is complete.

The tests in standalone Python gave `PASS` results for the launcher and the cleanup checks.
The `seal` command rejects evidence if an applicable result is missing or if `ActiveState=active`.

The project owner gave this instruction.

> Next, carry the proven launcher into the full matrix and resolve its timer-cleanup check before seeking matrix approval. Runtime admission and ZY modelling remain blocked

The previous `FAIL` results and the `2/2` result for the previous repairs stay the same.
A new full host matrix test must have approval from the project owner.
The host profile, process limits and data conditions stay the same. [D-P9-023 limits](#runtime-compatibility-output-handling-panel)
