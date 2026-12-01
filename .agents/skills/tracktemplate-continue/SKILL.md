---
name: tracktemplate-continue
description: Do one authorised TrackTemplate development cycle from repository evidence. The cycle integrates one previous Level 1 or Level 2 pull request. It delivers one authorised result as a draft with successful CI for its exact head, or stops on clean main. Only the project owner's literal `$tracktemplate-continue` command activates this skill. Natural-language equivalents do not activate it. This skill excludes Level 3 acceptance, release, tags, destructive history changes, and merge of the new draft.
---

# TrackTemplate continue

## Purpose

Only a project-owner command with the literal `$tracktemplate-continue`
invocation activates this skill. Acceptance, discussion, quotation, and
natural-language requests do not activate it. Resume an incomplete authorised
operation under its existing decision.

Integrate one eligible previous pull request. Synchronise protected `main`.
Deliver the highest-value authorised result as one draft with successful CI
for its exact head, or stop successfully on clean protected `main`.
An unfinished item alone is insufficient. Select work that advances the
current authorised programme and an exact active phase criterion.

## When to report

Apply the [instruction for reports](../../../reference/AGENT_WORKFLOWS.md#when-to-report)
during all of this cycle.

## Authority for one cycle

The invocation supplies routine Git authority to integrate one previous
Level 1 or Level 2 pull request. Select and implement one authorised Level 1
or Level 2 result, including reversible engineering choices supported by
accepted architecture. Delegate one new draft and exact-head CI monitoring to
[`$tracktemplate-publish`](../tracktemplate-publish/SKILL.md). After the
previous merge and main synchronisation, assess retirement within
[D-GOV-024](../../../reference/RECOVERY_AND_BACKUP.md#delegated-local-retirement).
Codex has removal authority only after protected `main` contains that
accepted change and all its conditions pass.

The invocation excludes Level 3 gates, phase or release acceptance, renderer
acceptance, supported migration, production-output or chair clearance,
licensing or provenance decisions, tags, releases, protection bypass, and
wider product scope. These exclusions also apply.

- Force push, history rewrite, remote branch deletion or force removal
- Local branch deletion or destructive operations outside the integrated
  [D-GOV-024 authority](../../../reference/RECOVERY_AND_BACKUP.md#delegated-local-retirement).

Stop for an unresolved product or user-experience choice. Use repository-owned
facts.

[D-GOV-004](../../../reference/history/phase-closeouts/PHASE5_CLOSEOUT.md#repository-driven-continuation-authority-panel)
owns literal invocation and one-cycle Level 1/2 limits.
[D-GOV-005](../../../reference/history/phase-closeouts/PHASE6_CLOSEOUT.md#product-vision-and-execution-governance-panel)
owns vision-led selection and reconciliation. It does not invoke this skill or
widen execution authority.

## Align the operator workspace

Before the first checkout, branch, or worktree mutation, use
[`$tracktemplate-ide-workspace-alignment`](../tracktemplate-ide-workspace-alignment/SKILL.md).
Report the complete arrangement before mutation. Preserve dirty, unique,
unpushed, or active state. The IDE skill supplies no Git authority. Never infer
a branch from a run-configuration name or window name.

## Examine and integrate the previous pull request

Before the first GitHub query or integration action, run
`.venv/bin/python tools/development_toolchain_preflight.py --stage publication`.
Stop if the result is not PASS.

1. Identify the previous work's change level and authority. Check the local
   worktree, branch, HEAD, upstream, remote default branch, and associated PR.
   Stop for unrelated changes or unclear ownership.
2. Record the PR's exact head SHA, target, scope, review, mergeability, and
   checks. Before the merge, record its local worktree and branch identity from Git.
   If the worktree or branch is missing, record that state.
   If you cannot examine local Git state, record that limitation.
   Do not invent a worktree or branch identity.
3. Integrate only authorised Level 1 or Level 2 work targeting protected
   `main` with a clean local tree. Require each necessary exact-head check to
   pass and every change request and conflict to be resolved. Use normal
   protection. Mark an eligible draft ready and merge through the usual
   merge-commit route. Do not delete the branch. Examine the merge commit.
   Stop if a condition changes.

Skip integration if there is no previous PR or it is already merged. In all
cases fetch, switch to `main`, and fast-forward to the protected remote.
Make sure that local `main` is clean and exactly current. Do this before
authority reconstruction or branch creation.
Stop if synchronisation needs merge, rebase, reset, or bypass.

After synchronisation, do the IDE comparison again. Verify the canonical IDE
project contains clean, exact protected `main`. Use named persistent worktrees
for active work. Keep `/tmp` worktrees for accounted, disposable review or
integration only.
If the physical PyCharm window is unavailable, report the limitation and name
which project-path and branch-indicator confirmations the owner must make.

### Assess the previous local candidate

After the previous merge, make sure that local `main` is clean and equal to protected `main`.
Do the IDE workspace alignment again. Then examine only the previous PR's recorded local worktree and branch.
Identify the Codex task's primary checkout separately from the shell working
directory before rechecking backups. Retain the candidate if it is the current
task's primary checkout or is otherwise in use.
Use [D-GOV-024](../../../reference/RECOVERY_AND_BACKUP.md#delegated-local-retirement)
and the [worktree retirement procedure](../../../reference/RECOVERY_AND_BACKUP.md#worktree-retirement).
Recovery owns the conditions, evidence, commands and the Level 2 decision.
This skill supplies no wider removal authority.

After main synchronisation, examine the recorded worktree, branch and HEAD again.
Keep the primary worktree, also when it was a feature directory before its use for `main`.
Do not examine other worktrees or branches for removal. Do not delete a branch during the merge.
If the accepted change or any necessary evidence is missing, keep the worktree and branch.
If you cannot examine local Git state, report `assessment unavailable`.
If the worktree is missing or its retirement is complete, do not try to remove it again.

Before removal, complete the exact Level 2 decision, evidence and independent review.
Examine the identity again directly before removal.
If a usual Git removal command gives a Git error, keep the worktree or branch that Git did not remove.
Do not use force removal. Do not delete a branch in another repository.
Do not invoke D-GOV-022 through this route.
Before you select the next result, record the disposition that Recovery specifies.
If necessary evidence is missing, keep the worktree and branch. Do not use a different removal procedure.

## Reconstruct repository authority

After synchronisation and before branch creation, follow the
[authority order](../../../reference/AGENT_WORKFLOWS.md#session-continuity).
Include the [Product Vision](../../../reference/PRODUCT_VISION.md),
[Project Plan](../../../reference/PROJECT_PLAN.md), latest related staff
review, and a bounded recent PR history, usually three to six completed items.
Use source, callers, and tests as implementation evidence. Plan headings,
review findings, branch names, and test expectations give no new authority.

Reuse existing records for the same decision, candidate, inputs, and
conditions. Refresh changed scope and current Git, checkout, review, or CI
facts before acting. Use [`$tracktemplate-context-recovery`](../tracktemplate-context-recovery/SKILL.md)
when resuming interrupted work.

## Select one result or stop

Classify each credible candidate as `exit-closing`, `necessary-enabling`,
`maintenance`, or `governance-or-tooling`. Name the exit gap, accepted
requirement, risk, or dependency it reduces. Select the smallest coherent
high-value result. Exclude optional maintenance and self-selecting findings.

Trace the delegated task through its bounded work item, finding or active exit,
authorised programme, and Product Vision. Before delegation or branch creation,
record the result, exact criterion and gap evidence, authorised level,
regression risk, bounded files, necessary validation and independent
acceptance evidence, non-goals, and excluded claims.

Before substantial repetition, identify changed evidence, testable hypothesis,
authority or method, environment or fixture, independently found defect, or a
narrower task with different evidence. Without a change, stop and report the
blocker. Route authorised investigation or governance work to a suitable agent.
For a hosted rerun, use
[`$tracktemplate-change-validation`](../tracktemplate-change-validation/SKILL.md)
to state what changed, what observation would distinguish the remaining
causes, and which decision it would inform.

Use [`$tracktemplate-chief-of-staff`](../tracktemplate-chief-of-staff/SKILL.md)
when no result clearly advances the phase, two recent items failed to reduce
a named gap, work is maintenance, governance or tooling, findings compete,
evidence grew without clarifying a decision, the previous review generated
the proposal, or a loop is suspected. Its brief is advisory. Check it against
repository authority and use existing Level 1/2 authority where applicable.
Stop for unresolved choices or Level 3 authority. If no worthwhile authorised
result remains, stop successfully on clean protected `main`.

## Make one bounded change

Before the first implementation mutation, run
`.venv/bin/python tools/development_toolchain_preflight.py --stage development`.
Stop without a PASS. After selection, create one fresh descriptive `agent/`
branch for this result.

Use [`$tracktemplate-technical-lead`](../tracktemplate-technical-lead/SKILL.md)
for cross-layer or cross-specialist work, visible FreeCAD behaviour, material
transaction, persistence, selection, performance or rollback effects, or
coordinated implementation. Use applicable specialists directly for an
isolated single-specialist edit. Inspect actual callers and tests. Make the
smallest coherent change and reuse regression infrastructure. Exclude optional
simplification.

Give each delegate its allowed files, level, evidence, non-goals, and criterion.
Reconcile claimed, present, validated, and independently accepted work against
exact files and proof. The implementer cannot be the sole acceptance authority.

## Validate and review

Governance documents use the Technical Author Lead procedure. The one
Documentation Review, permitted adjustment, and final deterministic validation
complete that procedure. CI can examine final bytes. It cannot start another
review, correction, reinterpretation, or wording pass. Use
[`$tracktemplate-technical-author-lead`](../tracktemplate-technical-author-lead/SKILL.md)
for new or materially changed canonical prose and one review of the frozen
scope. Do not read the external PDF during a usual continuation cycle.

For source and tests, use
[`$tracktemplate-change-validation`](../tracktemplate-change-validation/SKILL.md)
for proportionate final checks, failure records and classification. Use the
[validation-document boundary](../../../reference/VALIDATION.md#document-boundary).
Only if its durable validation contract changes, include
`reference/VALIDATION.md` in the work. Cover regression and lifecycle for
affected document and ViewProvider behaviour.

Give final source and raw proof to a different read-only
[`$tracktemplate-quality-review`](../tracktemplate-quality-review/SKILL.md).
Use a fresh reviewer, sub-agent or session when available. Disclose any lack of
independence. Classify findings `BLOCKER`, `REQUIRED_BEFORE_EXIT`, `BACKLOG`, or
`OPTIONAL`. Return only `BLOCKER` findings for technical repair. Do not repair
the other dispositions in this cycle. If another finding prevents safe
publication, stop and report it without changing disposition or scope.

Use at most two total source/test repair-and-review passes, including exact-head
CI blockers. After each repair, rerun the original proof and affected final
checks. Before publication, get another different read-only staff review of
the complete repaired source.

Stop after two failed passes of the same proof, a faulty technical premise,
repair without reduced uncertainty, a scope expansion, an unresolved choice,
a Level 3 boundary, unavailable necessary infrastructure, or unresolved
architectural disagreement. Preserve validation and accepted oracles. Reconcile
proof with the exact active exit and preserve limits on product, programme,
phase, output and migration claims.

## Publish one draft

After final validation and staff review without blockers, freeze the exact
reviewed paths and content. Delegate one commit set, one branch push, one
draft PR and exact-head CI monitoring to
[`$tracktemplate-publish`](../tracktemplate-publish/SKILL.md) for that state.
The publisher returns CI failures without edits or repairs.

Preserve and classify exact-head CI failures. A publication `BLOCKER` must
have evidence for safe repair within the result. Count it in the same two
passes and repeat the affected validation and independent review. Stop when
passes are exhausted, the cause is environmental or external, or the repair
exceeds scope. For a governance-document CI failure, preserve the evidence.
Then stop for the owner. Keep the document's completed review and wording.

Stop with the new draft after required CI passes at its exact head. Ready
conversion and merge of that draft belong outside this invocation.

## Owner acceptance pack

After a successful implementation cycle, use the canonical
[Technical Documentation Profile](../../../reference/ENGINEERING_POLICY.md#tt-doc-001-tracktemplate-technical-documentation-profile).
The owner view presents canonical records through **Current state**,
**What changed**, **What now works**, **Limitations/findings**,
**Owner decision**, and **Next action**.

Validation and staff-review results belong below it with the exact criterion,
formal status, inspection route and visual evidence, preserved behaviour,
exit or risk contribution, draft PR, and necessary owner decision. Distinguish
claimed, present, validated, and independently accepted work. Include
representative GUI screenshots when available. Keep pixel counts, hashes, and
logs as supporting proof.

Stop for owner input for a product or user-experience choice, Level 3 authority,
formal phase, renderer, migration, output or release acceptance, acceptance of
visible product behaviour, or a blocker you cannot safely remove.

## Recovery

Recheck external and local state. Resume at the first incomplete operation and
avoid duplicate merge, branch, commit, or PR actions. Report the previous
integration and merge commit, selected classification and contribution, exact-head
local and remote checks, review and draft, phase reconciliation, and open authority
boundaries and claim limits. If the cycle stops after integration, report the
clean stop with no new work item.
