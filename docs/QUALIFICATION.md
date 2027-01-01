# Editorial upgrade qualification

**Release recommendation — hold for independent human review.** Seventeen of eighteen criteria passed. Criterion 12 still needs an independent reader’s judgment on the [cross-format exercise](qualification/reader-check.md). The model flagged the planted error and also challenged three faithful passages. The review mechanisms, separate provider sessions and refusal of stale feedback passed. No person has confirmed meaning across all five formats or the Spanish translation. Nothing was approved for publication.

The ledger records the tested code revision e29cb09. Three regression tests cover review scope. The Spanish article shows both language and primary review outstanding. The corrected radio script requires adaptation review. Desktop and mobile checks passed at 1440 and 390 pixels. Earlier live runs, upstream fixtures and before-and-after comparisons have their own IDs below. To reproduce technical checks, use npm run verify. For the release gate use npm run qualify. A nonzero result while human review is outstanding is intentional.

Run `python3 scripts/acceptance.py` for inventory integrity and add `--strict` for release qualification. Review each evidence artifact for substantive coverage. The checker verifies structure, hashes and revision scope, and cannot judge prose.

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

## Production evidence

The [request and proposal digests](qualification/provider-receipts.json) distinguish local and hosted work. On macOS the installed qwen3.5:4b model produced a structured commissioning proposal in 259.852 seconds, with 1096 input and 312 output tokens reported. It did not generate a full campaign. A separate local Copy Chief exercise found the deliberate error and also produced false positives. See the [calibration comparison](qualification/reader-review.md). A local social editor consultation on the corrected post returned three suggestions without changing any sealed output. Budget ceilings apply separately to advisory work.

The original checkout reported a configured login but failed the hosted call. A clean, isolated installation used the documented existing-account login option. The unchanged VideoOps brief then ran with Codex. The first evidence proposal contained a non-verbatim excerpt. The adapter rejected it. A bounded repair after resume passed exact matching. Primary review passed. Copy Chief requested changes twice for incomplete setup instructions, then passed version three. Eleven actual provider calls produced the review candidate 20270101-053018-e19ae6aa. Its verified package SHA-256 is 7d3946bc4c75cb49d929f728700bcdbd29e46d83130711c278c23ae7714c5d7e. These receipts span initial execution at 652e1e2 and recovery at f21e6da. Hosted cost is unknown. Neither model type can authorize publication.

## Correction and portability

After setup, run `sandbox-exec -p '(version 1) (allow default) (deny network*)' python3 scripts/offline.py` on macOS with sandbox-exec. Elsewhere disable network access after installation and run `python3 scripts/offline.py`. The test calls the actual CLI, requires zero calls and two pending editorial judgments, verifies both packages, compares nine corrections and eight unchanged blocks, checks reuse, exports full and redacted copies and runs the separate Python zipapp in isolated mode with an empty home. It rejects an extra file in each copy. Integration tests separately cover mutation and deletion.

The [correction record](qualification/correction.json) includes the original package identities, changed text, stable passages and standalone verifier digest. The four byte-reused files are HTML and Markdown for the invitation and listening chapter. No previous review is inherited. The [reading desk](qualification/desk-1440.png) and [narrow viewport](qualification/desk-390.png) are local Chrome captures, not physical-device tests. Reproduce with `python3 scripts/check-floor.py NEW .runtime/reader/desk` after installing the optional browser tooling.

## Compatibility and maintenance

- A disposable CMS at bd6c75b ran ecosystem/scripts/verify-publishing-house.test.mjs with CMS_PUBLISHING_FACTORY_FIXTURE pointing to a separate 639b6c3 checkout containing the retained run. The native test passed without skips. It imported exactly one draft across a rename, service restart, second editor and prior-draft adoption. The public slug returned 404. No production CMS was used.
- Recheck with `node scripts/check-cms.mjs ../cms 20261113-065550-16f495f8 NEW` where NEW is a public authored test run. This optional compatibility test requires that CMS checkout and retained campaign. It creates its own copies and uses the actual CMS reader. v1 with unchanged bytes passes. A changed article and a v2 submission are refused. No implicit conversion runs.
- `sh scripts/upgrade-check.sh` installed the v0.1.1 Git object e1588f5 separately and generated a synthetic editorial campaign through canonical tools. The old, current and old verifiers returned the same digest cac9eb48661382e2f1b33341305fa28c5c9ef3b3ffb4154a853fb27040421245 on macOS. The script does not migrate the original home. Ubuntu [CI 53095373759](https://github.com/kujolang/publishing-house-factory/actions/runs/53095373759) also passed. To upgrade, keep the previous checkout and runtime, install a second copy and verify a copy of your archived package. To roll back, return to the old checkout with its original home. Old readers do not accept v2.
- Use [the hardening log](audits/edition-hardening.md) for the concrete follow-up defects and regression cases. The read-only MCP and CLI share inspection functions. The stored pack role identifies the appropriate specialist, not proof that a model ran. Read provider receipts to distinguish calls, authored work and fixtures.

## Measurements

[Raw samples and environment](qualification/bench.json) come from `python3 scripts/benchmark.py 20270101-053309-27015678` on the original workstation. Substitute your corrected library run ID. Keep Git history through fdc0c63. The comparison loads that repository verifier and the current verifier in one process. It alternates seven pairs after a warmup. Both must return the same stored digest.

| Check | Median |
| --- | ---: |
| Previous verification, 38 files | 15.347 ms |
| One-pass verification, same package | 6.681 ms |
| List 100 of 1,000 run directories | 36.882 ms |
| Verified detail and comparison | 37.642 ms |
| Library plan | 3.412 ms |
| Compile copy and book | 21.488 ms |
| Compare editions | 16.789 ms |
| Full export and verification | 90.932 ms |

The verifier compares both inventories before hashing retained bytes once. Median time fell 56.5% for this workload. This is local verification only. Other workloads include four simulated ticks, a sparse unexpected 60 MiB file, pin checks and atomic JSON writes. Their raw first invocation, warm samples and traced Python memory are included. The simulated clock omits real waiting and the memory metric excludes child processes. No model-speed or clean-machine timing claim follows.

## Evidence index

[47 named tests, run IDs, file hashes, upstream proof and reader measurements](qualification/checks.json) · [Earlier Ubuntu verification and rollback](https://github.com/kujolang/publishing-house-factory/actions/runs/53096371668) · [Acceptance inventory](acceptance.json)

For the fictional commissioned edition compare the [article](qualification/article.md), [email](qualification/letter.txt), [short post](qualification/report.md), [landing copy](qualification/visit.html), [radio cues](qualification/radio.json), [chapter](qualification/counting.md) and [EPUB](qualification/edition.epub). The [Spanish version](qualification/spanish.md) remains a draft. Inspect the [illustrated guide](qualification/illustrated.epub) at [100%](qualification/reader-100.png) and [160%](qualification/reader-160.png). All are local review candidates.

Run the agent catalog check from .runtime/deps with `python3 -B kujo-agents/scripts/validate_publishing_house.py`. For the optional eleven-kit proof, create a separate dependency layout with the factory pins plus assetworks, readersignal and kujo-skills at the exact commits in kujo-workflows/docs/publishing-house/install-lock.json. Run the operator binary twice with the same disposable --state and --repos arguments, first with init, then with golden-path --out followed by an unused output directory. Never run the fixtures against production destinations. The operator tests also assume four publication roots. The proof used empty profile directories within an isolated layout, never live sites.
