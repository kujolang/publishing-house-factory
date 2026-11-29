# Publishing House Factory performance hardening, round two

## Repository and baseline

Branch `main` in `kujolang/publishing-house-factory`. Baseline `0a23810fffa872103c3e0b4ac92b0567d02c56f0`. Verified implementation `8262cd22a00fff4cea185991fe01c884976cb16e`.

Local editorial packaging and human review using the pinned Publishing House operator and canonical Kujo tools.

The previous main SHA and the second-pass baseline both passed 15 tests, with seven real-tool tests using synthetic proposals, and Markdown checks.

## Finding and change

| ID | Priority | Finding | Implemented |
| --- | --- | --- | --- |
| PERF-2 | P2 | Verification hashed the complete retained tree and sorted rows before discovering that paths or hashes differed from the sealed manifest. | Validate manifest identities first and check entries during the bounded descriptor-backed walk. Reject unlisted artifacts before reading their bytes. Continue hashing and matching the complete inventory on success. |

## Measurement

The same macOS x86-64 host ran before and after workloads using Node 26.12.1 and Python 3.10.5.

Seven alternating iterations per revision verified a sealed article with an unlisted 60 MiB file under the first scanned package root. Both revisions returned the same unlisted-file error. The median moved from 722.2 ms (range 418.6–1,065.0 ms) to 1.6 ms (range 1.2–2.4 ms). This measures rejected packages.

## Compatibility and security

Manifest formats, legacy byte-count omissions, success checksums, package writer ordering and external-effect denial remain compatible. If multiple entries differ, the streaming verifier can report the first discrepancy in traversal order.

Existing dependency pins, environment settings and sibling contracts remain compatible.

## Audit scope

| Checklist phases | Evidence |
| --- | --- |
| 0, 10, 11 | Repository instructions, architecture and primary code paths, prior audit, npm or native source pins, and the existing verification workflow. |
| 2, 3, 4, 16 | Inspected repeated work and resource cost in the affected path. Kept deterministic evidence and public handlers used by existing runs. |
| 5, 6, 15 | Read campaign stage caching, immutable tool receipts, source validation, leases, process output and CLI. The change targets package verification, independent of provider execution, canonical scheduler and editorial schema. |
| 7, 8, 9 | Inspected failure behavior, resource bounds and the authority and byte-binding checks described above. |
| 1, 12, 13, 14, 17, 18 | Baseline and equivalent fixtures, focused implementation, regression and repository verification. Measurements use offline fixtures. |

## Verification

Regression coverage rejects an unlisted artifact without invoking the fingerprinter, then verifies the valid package. The real-tool integration suite still validates successful package sealing from synthetic proposals.

Passed `python3 -m unittest discover -s tests -p test_contracts.py` and `npm run verify`. `git diff --check` passed.
