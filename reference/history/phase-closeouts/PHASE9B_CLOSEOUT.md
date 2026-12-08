# Phase 9B closeout

<a id="phase-9b-closeout-panel"></a>

## Owner decision

[D-P9-041](../../current/gate-decisions.json) completes Phase 9B at 6/6
within the limits of its accepted exits. Richard made this decision on 2026-12-04.
Phase 10 stays `Not started`.

> Okay, let's go for phase 9B closeout

## Accepted exits

| Exit | Decision | Accepted result |
| --- | --- | --- |
| 9B-1 | [D-P9-039](../../current/PHASE_EVIDENCE.md#phase-9b-exit-1-acceptance-panel) | SET-001 Core Generate and the legacy XO-001 Selected Export from the review. Direct REA B/C production export stays outside this acceptance under D-P9-038. |
| 9B-2 | [D-P9-012](../../current/PHASE_EVIDENCE.md#phase-9b-exit-2-acceptance-panel) | Timber and chair decisions and identities in the test workflows. |
| 9B-3 | [D-P9-040](../../current/PHASE_EVIDENCE.md#phase-9b-exit-3-acceptance-panel) | The turnout software in the test conditions. The remaining checks and production package clearance can occur after this exit. |
| 9B-4 | [D-P9-017](../../current/PHASE_EVIDENCE.md#phase-9b-exit-4-acceptance-panel) | The Core Generate dependency manifest in the test conditions. |
| 9B-5 | [D-P9-015](../../current/PHASE_EVIDENCE.md#phase-9b-exit-5-acceptance-panel) | Core Generate and Selected Export failure checks in the Linux ext4 conditions in D-P9-015. |
| 9B-6 | [D-P9-037](../../current/PHASE_EVIDENCE.md#phase-9b-exit-6-acceptance-panel) | The measured SET-001 Track 2 test under the D-P9-036 limits. |

## Safety/risk panel and conditions

Richard is the project owner and panel chair. `/root` gave the evidence to
the safety/risk panel and prepared the closeout documents.
`/root/phase9b_closeout_panel` did the independent review of the evidence and
risks. The safety/risk panel recommends **Proceed with bounded conditions**.
All members agree.

| Condition | Owner and deadline |
| --- | --- |
| Keep the limits of all six exits and the records of the REA B/C checks. If a check is necessary for a new condition, add a test. | Railway and validation owners, before a claim that includes more conditions. |
| Keep the requirements for production S1, other chair packages, source provenance and output rights. | Chair and provenance owners, before applicable production or publication. |
| D-P6-008 stays Deferred — unmet. The owner must accept the improvement evidence for D-P6-008 before Phase 10 beta acceptance. PR-15 and QA-R04 stay Open. | Richard and the named Phase 10 integration owner, before beta acceptance. |
| Keep all 24 risk duties, TERM-R04, the LMS pause and the legacy retirement conditions. | The owners in the [live risk register](../../current/risks.json), at the deadlines in that register. |

## Source records

The panel used protected `main` at `16cc156730c25813312e0e2228186f1336f68c5e`
and the checked local D-P9-040 record. The SHA-256 of the D-P9-040
checksum manifest is
`7d883fde36c205bcc622bbb62621c83b4e0db6dde07e85a90c12a07c8aa28652`.
The SHA-256 values for all six files agreed with the manifest.

The [Phase 9B evidence](../../current/PHASE_EVIDENCE.md) and
[decision register](../../current/gate-decisions.json) stay at the same
paths. The [procedure for repository records](../../ENGINEERING_POLICY.md#existing-repository-records)
controls a later move. The risk register SHA-256 is
`7cf2cd877b93a42d9ffdb936870d52617af87c6f6781dd2ad00a86c7d4a8e76c`.
The panel used the retained engineering evidence.
