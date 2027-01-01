# Editorial upgrade qualification

Development ledger only. Run `python3 scripts/acceptance.py` for inventory integrity and add `--strict` for release qualification. Review each evidence artifact for substantive coverage. The checker verifies structure, hashes and revision scope, and cannot judge prose.

## Frozen baseline

Start from clean main 733ef1d, Node 26.12.1, Python 3.10.5, macOS x86-64, Kujo 1.12.0. Use the commits in sources.lock.json. The retained run 20261113-065550-16f495f8 verified against c5859546f37719a02ac2c90d131fa3eaeabc465223d190f8523303a94c394250 including GalleyPack validation. The original six-piece example and CMS package/v1 verifier remain compatibility fixtures. A provider login is optional for installation.

Benchmark budgets set before implementation. Compare seven alternating pairs after warmup. Investigate median regressions over 20% and 10 ms on legacy operator ticks, pins, inventory verification and atomic writes. Preserve bytes and refusal semantics. On the fictional two-chapter library fixture measure planning, correction, export and verification separately from Kujo startup. Target under one second each for pure local compilation and indexing, and under 500 ms to list 100 runs from 1,000 folders. Report missed targets and noise.

## Boundaries

The operator owns phase and retry state. The separate fixture paths for governance, daily desk, commissioning, evidence dossier, primary piece, asset production, editorial review, adaptation, format production, approval/publication and post-publication are calibration inputs. They do not grant authority in a factory run. The seven production phases map to commissioning through format production. StoryDesk owns intake. Dossier owns source records, BluePencil owns review records, GalleyPack owns artifact records and VersionSeal owns the approval request. PressWire stays inactive in the factory. Dispatch and Agents SDK are installed for the canonical layout. The original adapter uses Codex directly. The CMS consumer at bd6c75b reads the pinned standalone common.py and only accepts the legacy package contract.

The pinned agent validator covers 23 roles, 23 skills and 18 calibration cases. These checks establish catalog consistency only.

## Baseline reproduction and authored slice

Clean clone 733ef1d passed npm ci, setup, doctor without login and 19 tests including real tool integration. Its location inside .runtime caused check_docs.py to skip the entire checkout. Run that check from a non-excluded working directory. The operator tests require publication directories. With disposable empty profile roots and the pinned checkout all six tests passed. The eleven-kit golden path needs assetworks, readersignal and kujo-skills at the workflow install-lock revisions in a separate --repos layout. With those pins, init then golden-path verified 11 workflows, 38 agent receipts and 46 record references without external effects. Unmodified factory installs intentionally lack those extra fixture dependencies.

The first authored library run 20270101-052057-e79c5c08 and correction 20270101-052126-89556489 reached approval_required. Nine passages changed, eight stayed identical. The two BluePencil entries are unverified. No reviewer approved anything. Run the integration test against current sources for fresh evidence.

## Book and language checks

The library and illustrated guide each passed EPUBCheck 5.4.0 with zero errors and warnings. The reader exercise used epub.js 0.3.93 inside offline Chromium with 16 and 25.6 pixel text. It navigated both chapters in each book by TOC. The first illustrated run exposed a width mismatch in the reader. Explicit image width and block layout removed the overflow. Both sizes then decoded the 1600 pixel image, exposed its alternative text and kept the content within the viewport. This is a reader smoke test, not an accessibility certification. Manual screen reader and Spanish editorial judgments are pending.

Run `sh scripts/setup-books.sh` once with Java 17, then `java -jar .runtime/epubcheck-5.4.0/epubcheck.jar FILE.epub`. Install optional reader test packages with `npm install --prefix .runtime/reader --ignore-scripts playwright@1.57.0 epubjs@0.3.93` and use `node scripts/read-book.mjs FILE.epub .runtime/reader/check` on these two-chapter examples with Chrome installed. Only use the test reader on locally compiled examples.

The illustrated guide uses the repository's own Factory Floor screenshot. Its sources are relative to docs/reading.json. The Spanish draft examples/library/es.json reached the review pause with the pilot scope intact. The contradictory evidence example examples/library/conflict.json must fail before generation.
