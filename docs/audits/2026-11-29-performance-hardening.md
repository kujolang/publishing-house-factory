# Publishing House Factory performance hardening

## Scope and baseline

Repository `kujolang/publishing-house-factory`, branch `main`. Baseline `ae259a3eeaee2f5a0edb7a5fb68835f9d3a7ccb0`. Verified code `72cb8daeb352e7f454b9e15a6d8437d14113163a`.

A local editorial workflow with the canonical Publishing House Operator and pinned StoryDesk, Dossier, BluePencil, GalleyPack and VersionSeal tools.

After `npm ci --ignore-scripts` and `npm run setup`, the aligned main checkout passed `npm run verify` (14 tests, including seven real-tool tests with synthetic proposals, and Markdown checks). Before and after measurements used the same macOS x86-64 host with Node 26.12.1 and Python 3.10.5.

## Finding and change

| ID | Priority | Area | Evidence | Action | Status |
| --- | --- | --- | --- | --- | --- |
| PERF-1 | P2 | Operator tick pacing | The phase loop slept a fixed 1.05 seconds after each tick to protect canonical receipt IDs, even if the receipt used an earlier second. | Derive the wait from the canonical receipt timestamp. Block explicitly if the wall clock moves backward during pacing. | Fixed |

The deterministic regression checks a quarter-second wait, a phase that crosses the receipt boundary and a blocked outcome. The real-tool suite verifies canonical phase and package behavior with synthetic proposals.

## Performance

4 alternating invocations per revision ran four synthetic operator ticks with 200 ms of simulated work per tick. The median moved from 5,060.7 ms (range 5,038.2–5,065.3 ms) to 3,936.2 ms (range 3,815.2–3,954.0 ms). Both revisions finished every phase with four distinct receipt seconds.

## Compatibility and security

Tick receipt IDs still have one-second UTC resolution and process scope. Phase order, leases, recovery, receipt records, attempt ceilings, tool and provider boundaries, package schemas and publication denial stay compatible.

Existing dependency pins, configuration files and environment variables remain compatible.

## Coverage

| Checklist phases | Evidence |
| --- | --- |
| 1, 17, 18 | Aligned baseline, focused implementation and equivalent before and after workload. See verification below. |
| 0, 10, 11 | Read the setup, security and architecture guides. Inspected the pinned canonical operator tick implementation, local adapter, npm and source locks, and CI. |
| 2, 3, 4, 16 | Traced phase pacing, bounded listing and file hashing, and exact campaign reuse. The existing independent package validation remains necessary. |
| 5, 6, 15 | Reviewed tool-free schemas, per-role source context, proposal replay, retained receipts and the compact local status response. No token estimates were inferred. |
| 7, 8, 9 | Reviewed canonical lease, receipt uniqueness, fail-closed recovery and the exact-version human review pause. |
| 12, 13, 14 | Added deterministic clock coverage and ran the real-tool synthetic integration suite. The regression uses a controlled clock rather than a timing threshold. |

## Verification and limits

Passed `python3 -m unittest discover -s tests -p test_contracts.py` and `npm run verify`. `git diff --check` passed.

The timing fixture models work per tick. Real provider latency, provider execution, human editorial approval and publication were outside its scope. Sibling repositories can continue using their existing interfaces.
