# Publishing House Factory performance hardening, round four

## Repository and baseline

Branch `main` in `kujolang/publishing-house-factory`. Baseline `780acda23ef52c723e5c0cd7e053d476f046bc92`. Implementation `57de86e9335ab549f1d046323b458f4a715ffa12`.

The preceding main revision passed repository verification and GitHub CI. The focused baseline tests were repeated locally before editing. Measurements used the same macOS x86-64 host and Node 26.12.1 or Python 3.10.5. Python memory figures use tracemalloc.

## Finding and change

| ID | Priority | Finding | Implemented |
| --- | --- | --- | --- |
| PERF-4 | P1 | Each structured campaign write assembled a full Unicode serialization and a second full encoded byte buffer before opening the atomic temporary file. | Serialize structured records through the standard buffered UTF-8 text writer, retaining atomic replacement and the established formatting. |

## Measurement

Seven alternating writes per revision used a 901,572-byte Unicode request and a 562,912-byte inventory. Every write matched the previous serialization byte for byte. For the Unicode request, peak traced allocation fell from 2,810,786 to 281,793 bytes. Median 8.4 ms (range 7.8–11.3 ms) before and 9.7 ms (range 8.2–10.6 ms) after. For the wide inventory, peak traced allocation fell from 3,366,965 to 57,562 bytes. Median 28.8 ms (range 26.7–31.3 ms) before and 32.0 ms (range 29.8–35.9 ms) after. The improvement is peak allocation, with a measured latency cost.

## Compatibility and security

Exact UTF-8, pretty indentation and newline serialization are preserved. The regression confirms that a serialization failure after partial output leaves the prior file intact and removes the temporary file.

Existing configuration, environment settings, dependency pins and sibling interfaces remain compatible.

## Audit scope

| Checklist phases | Evidence |
| --- | --- |
| 0, 10, 11 | Repository guides and prior audits, runtime implementation, pinned dependencies and verification workflows. |
| 2, 3, 4, 16 | Traced repeat work, file access and memory through the measured path before changing it. |
| 5, 6, 15 | Review proposal request and dossier size, immutable package receipts, replay validation, buffered local I/O and the pinned canonical operator. No provider execution or editorial schema changes were required. |
| 7, 8, 9 | Inspected mutation handling, file bounds, byte identity and relevant publication or authority checks. |
| 1, 12, 13, 14, 17, 18 | Exact baseline, focused implementation, behavioral regression and equivalent before-and-after workloads. |

## Verification

`npm run verify` passed all 18 tests, including real Kujo integrations using synthetic proposals, plus Markdown checks. `python3 scripts/check_docs.py` and `git diff --check` passed.
