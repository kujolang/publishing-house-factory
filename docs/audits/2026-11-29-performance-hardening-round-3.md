# Publishing House Factory performance hardening, round three

## Repository and baseline

Branch `main` in `kujolang/publishing-house-factory`. Baseline `1c3b171d1338ce644e0c3beb5c653ce2e46a52af`. Implementation `ee47ea66e102b4c56773ea683e94bbb9cb166c41`.

Local editorial campaigns use the pinned canonical operator and independently versioned Kujo tools.

The preceding main revision passed the full repository verification. Its focused checks were repeated before the third pass.

## Finding and change

| ID | Priority | Finding | Implemented |
| --- | --- | --- | --- |
| PERF-3 | P2 | Dependency verification spawned one Git process for the checkout root, one for its commit and one for worktree status on every pinned dependency. | Read checkout root and HEAD from one `git rev-parse` invocation and retain the independent status check. |

## Measurement

The same macOS x86-64 host ran both revisions with Node 26.12.1 and Python 3.10.5.

Seven alternating checks per revision verified the same ten pinned local repositories. Each check used 30 Git subprocesses before and 20 after. Median 1,045.9 ms (range 937.8–1,118.8 ms) before and 797.3 ms (range 675.4–1,045.7 ms) after.

## Compatibility and security

The checks still require the exact checkout root and pinned commit, reject symlink directories and require a clean checkout including untracked files. Provider and editorial formats stay compatible.

Existing dependency pins, environment variables, configuration and sibling contracts remain compatible.

## Audit scope

| Checklist phases | Evidence |
| --- | --- |
| 0, 10, 11 | Repository instructions, prior audits, runtime source, public contracts, package pins and CI. |
| 2, 3, 4, 16 | Repeated work and allocations in the affected execution path. Retained distinct authority and integrity checks. |
| 5, 6, 15 | Reviewed initialization, advance and doctor reuse of dependency checks, phase leases, tool receipts, source pinning, provider boundaries and package verification. |
| 7, 8, 9 | Checked the affected failure paths, byte identity, resource ceilings and relevant locking or state assumptions. |
| 1, 12, 13, 14, 17, 18 | Prior exact baseline and rerun coverage, targeted regression tests and equivalent measured workloads. |

## Verification

A real temporary Git checkout proves correct identity and rejects a nested checkout, wrong commit and untracked file. All real-tool editorial integration cases ran with synthetic proposals.

Commands include `npm run verify`, `python3 scripts/check_docs.py`, and `git diff --check`.
