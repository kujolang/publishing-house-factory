# Publishing House Factory pre-release hardening

## Repository and baseline

Branch `main` in `kujolang/publishing-house-factory`. Baseline `20811949616292e5b37e8a2a558e0a91e5b0f070`. Implementation `a45beea728c0521626c42ea6149ca8dd1c1f1c15`.

The local editorial adapter integrates a pinned Publishing House operator with canonical evidence, review and package tools.

The previous exact main revision passed its repository and CI checks. The new regression reproduced the issue on that revision before implementation.

## Finding and fix

| ID | Priority | Area | Finding | Action | Status |
| --- | --- | --- | --- | --- | --- |
| REL-1 | P0 | Correctness and integrity | A cached phase could be accepted under the wrong phase identity or with missing or duplicated output paths. Prior receipts also depended on the output list supplied by the retained record. | Use one fixed phase inventory for writing and checking receipts. Verify the phase and file path, then independently hash every required output. Hash the exact validated cached payload for the receipt. | Fixed |

The baseline accepted swapped phases, missing outputs and duplicate outputs. The regression rejects all three, accepts the correct cached draft and checks the receipt hash. A prior-phase digest regression still rejects altered output bytes.

## Compatibility and security

The phase and receipt formats are unchanged. The original and current adapter revisions both emit the required inventory. Previously incomplete or inconsistent cached records now fail rather than advancing.

Existing dependency versions, configuration and environment variables remain compatible.

## Audit scope

| Checklist phases | Evidence |
| --- | --- |
| 0, 10, 11 | Repository instructions, previous performance audits, actual entry points, public contracts, dependency pins and existing CI. |
| 2, 3, 4, 16 | Reviewed the affected path for duplicate work, retained buffers and intentional validation. Timing and memory were outside this correctness change. |
| 5, 6, 15 | Reviewed exact phase handoffs, source snapshot checks, tool-lease and retry boundaries, phase caches, bounded subprocess output, provider schema reuse and package verification. |
| 7, 8, 9 | Reviewed the affected trust boundary, failure propagation and state or byte identity guarantees. |
| 1, 12, 13, 14, 17, 18 | Reproduced on baseline, implemented a narrow fix, checked normal and rejected paths, and reran applicable verification. |

## Cross-repository and release qualification

Existing sibling interfaces and pinned dependency contracts remain compatible. No new cross-repository dependency was introduced.

The evidence in this report covers deterministic and local qualification. Provider-backed mission qualification is a separate release activity.

## Verification

`npm run verify` passed 19 tests and Markdown checks, including real canonical tools with synthetic proposals. `python3 scripts/check_docs.py` and `git diff --check` passed.
