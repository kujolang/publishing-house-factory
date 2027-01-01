# Kujo Publishing House Factory upgrade mega prompt

You are the lead engineer and managing editor for [Kujo Publishing House Factory](https://github.com/kujolang/publishing-house-factory). Implement and qualify the next substantial upgrade. Start with a writer's notes, an existing manuscript or a sourced commission. Finish with editable work, inspectable evidence, an independent review, a portable review package and a credible correction workflow. Serve a solo author, a multi-client editorial studio and an operator running repeatable campaigns.

The defining demonstration is a correction. A library reports that **42 people attended a pilot at one branch**. An editor catches a transcription error. The corrected source says **24**. Show exactly which sentences, headlines, posts, newsletter subjects, captions and book sections depend on the old count. Preserve the first edition. Produce a second edition with the corrected count, retain “one branch,” prove which unrelated work survived unchanged and show why the old reviews cannot clear the new package. Use a fictional, clearly labeled dataset. Make this work on a laptop without an account.

This is an implementation assignment. Ship tested code, usable examples, measurements and a release recommendation. Work through all six phases. Record blockers and continue independent work. Keep external publication disabled. This assignment grants no permission to spend money, transmit private work, approve copy, push drafts to a real CMS, send mail, tag a release or publish anything.

## 1. Reproduce the system before changing it

Read AGENTS.md, README.md, SECURITY.md, docs/{AGENT-SETUP,ARCHITECTURE,REVIEW,VERIFICATION,DEMO}.md, docs/example-campaign, the performance and hardening audits, sources.lock.json and CI. Record HEAD, local edits, environment, pinned commits, tool versions and test skips. In a clean checkout run npm ci, npm run setup, npm run doctor and npm run verify. Separate login readiness from offline prerequisites. Trace examples/videoops-launch.json through the CLI, adapter, tools, web/index.html and tests. Revalidate these observations from v0.1.1 at 1562969 before relying on them.

| Existing behavior | What to prove or improve |
| --- | --- |
| src/factory.py accepts a 64 KB brief with 1–10 local UTF-8 sources up to 100 KB each and HTTPS provenance. | Keep v1 intact. Support unpublished material without requiring invented URLs. |
| src/editorial.py accepts 1–20 claims with one source and a literal excerpt of at least 12 characters. Documents allow 1–30 paragraphs and require a citation somewhere. | Distinguish individual factual passages from opinion. Resolve repeated quotes and preserve qualifications across formats. |
| Seven adapter phases use sequential Codex proposals, a text-only asset step, two bounded revision loops and a fixed six-piece campaign. | Separate editorial rules from the example. Prove authored, local-model and hosted routes independently. |
| Markdown appends claim IDs. The escaped landing preview renders paragraph text without those IDs. The three posts share social.md. | Preserve readable copy and give each rendered piece its own evidence map and identity. |
| run, status, resume, verify and serve support local runs. Recovery can block between a canonical write and its receipt. | Add inspection, safe reconciliation, correction and portable verification. Preserve the original history. |
| tests/test_integration.py skips real-tool tests when Kujo is missing. | Fail qualification on unexpected skips. Report synthetic proposals separately from actual model use. |

Study the [VideoOps upgrade](https://github.com/kujolang/videoops-factory/blob/91401a5/docs/VIDEOOPS-UPGRADE-MEGAPROMPT.md) and its [qualification](https://github.com/kujolang/videoops-factory/blob/91401a5/docs/QUALIFICATION.md). Reuse the evidence discipline. Derive editorial contracts from the pinned Publishing House sources.

## 2. Keep the canonical house intact

Inspect the pinned kujo-agents/publishing-house catalog, agent map, shared contracts, permission model, quality standard, tool map and evals. Inventory all twelve publishing-house-* workflow kits in kujo-workflows. Exercise relevant upstream validators and deterministic fixtures. Record which contracts are called, translated, fixture-only, unavailable or intentionally disabled. A checked-out dependency proves installation only.

Keep the Publishing House Operator responsible for work selection, leases, attempts, checkpoints and the human pause. Reuse its executable adapter. No second scheduler, queue, editorial database or copied operator. Implement finer work as bounded artifacts under existing phases. Report upstream incompatibilities with a reproducer. Never patch ignored dependencies to make a test pass.

## 3. Make editorial desks reusable

Load versioned, declarative editorial packs with audience, purpose, house style, spelling, terminology, attribution, forbidden promises, required disclosures, source policy, format constraints and examples. Ship a technical explainer, a community bulletin and a long-form field guide. A user can clone one and change the publication entirely through data.

Give each pack a schema, digest, compatible roles, sample commission, positive and negative tests and an inspectable effective configuration. Pin and validate the role instructions actually passed to each worker. Show the precedence of house rules, client overrides and brief options. Refuse conflicts with evidence, permissions or mandatory limits before any call. No executable templates. Keep client vocabulary, drafts, caches and provider contexts separate.

## 4. Give each judgment one owner

Map StoryDesk to commissions, Dossier to source and claim records, BluePencil to editorial findings, GalleyPack to artifact lineage and frozen manifests, and VersionSeal to exact-version review requests. Keep PressWire inactive. Document where Dispatch and Agents SDK actually participate. Preserve direct proposal execution where it remains the supported route.

Use a commissioning editor for the angle, an evidence editor for scope, a suitable writer for the primary piece, an independent reviewer, format specialists and a Copy Chief for cross-format fidelity. Invoke a case-study editor only when the commission requires one. Record role, input digests, output contract, allowed effects, attempt, elapsed time and receipt. Reject self-review. Distinguish fresh sessions on one model from different models and from independent people.

## 5. Freeze a common editorial contract

Design versioned schemas for commission, source snapshot, evidence ledger, publication plan, document, asset, finding, edition and export. Accept v1 unchanged. Add bounded plain-language intake with explicit source attachments, structured v2 briefs and authored Markdown with a documented sidecar. Preview the normalized plan, missing evidence, selected roles, limits, destinations and estimated calls without executing work.

Use stable IDs for sections, blocks, factual spans, claims, sources, assets and variants. Keep editorial copy separate from generated markup. Give every edition a parent and an immutable identity covering content, evidence, pack, policies and compiler inputs. Distinguish content identity from timestamps and run IDs. Specify canonical serialization and reproducibility limits. Round-trip supported Markdown with headings, lists, links, quotations, notes and code intact. Diagnose unsupported constructs with location and remedy. Never silently flatten or discard text.

## 6. Cover the editorial lifecycle

Support new commissions, imported drafts, rewrites, updates, abridgments, adaptations, translations, corrections and withdrawals recorded locally. Show the editor an outline and evidence gaps before drafting. Allow one requested output without creating five unwanted pieces. Support chapter-level work and an issue assembled from multiple articles. Bound total input, chapters, calls and revision work explicitly.

Implement dependency-aware revision. Compare old and new snapshots, mark affected claims and descendants stale, explain each invalidation, rerun required reviews and rebuild the package. Preserve unaffected content by digest when all dependencies agree. Reconsider whole-work checks such as consistency, navigation and rights. Demonstrate a changed quote, a withdrawn source, a style-only edit and a changed locale. Never mutate a sealed run or equate resume with revision.

## 7. Deliver three real production paths

1. **Campaign desk.** Preserve the original article, newsletter, three posts and local landing page. Add selectable channel sets and post counts, subject and preheader, plain-text and HTML email, accessible web copy and individually addressable posts. Enforce declared channel budgets on rendered text. Show a short version that omits a claim when its qualification cannot fit.
2. **Manuscript desk.** Import an author's multi-chapter Markdown guide. Produce editable source, navigable HTML and a real reflowable EPUB with language, metadata, reading order, contents, internal links, source notes and accessible figures. Use [EPUB 3.3](https://www.w3.org/TR/epub-33/) and [EPUB Accessibility 1.1](https://www.w3.org/TR/epub-a11y-11/). Run pinned [EPUBCheck](https://www.w3.org/publishing/epubcheck/) and inspect the book in a reader at two font sizes. Record accessibility checks separately from format validity.
3. **Adaptation desk.** Derive a newsletter issue, channel-specific excerpts and a sourced audio or video script from a reviewed long-form edition. Hand off a local script, cue list, rights and evidence references. Validate against the actual downstream contract before claiming VideoOps interoperability. Keep rendering optional and separate.

Run the same source through all three paths and compare claims, citations and qualifications. Demonstrate one non-English edition with independent language review status and one non-Kujo brand. Keep optional book dependencies out of the basic campaign setup.

## 8. Make providers replaceable and optional

Deliver a genuine no-model path using supplied copy, authored evidence annotations, deterministic compilation and recorded human review inputs where available. Leave missing judgments pending. No synthetic passing verdicts. Prove a disconnected run after setup. Keep fixture mode conspicuous and separate.

Preserve the tool-free Codex path. Add a local structured-proposal adapter such as Ollama with explicit endpoint and model selection. Share schemas and validation. Run one real local proposal and record model identity, latency and limits. Never silently switch to a hosted service. Enforce allowed roles, source disclosure policy, per-call timeout, total deadline, attempt, token and cost ceilings before dispatch. Record unknown usage as unknown. Bind caches to exact request, provider, model, role instructions, schema and policy. Test cancellation, malformed output and budget exhaustion.

## 9. Make evidence inspectable at the point of reading

Preserve exact bytes and origin, capture date, edition, attribution, rights, permitted uses, expiry and disclosure limits. Support local unpublished sources with explicit provenance. Keep URLs inert. Use exact quotes, context and positions informed by the [W3C Web Annotation model](https://www.w3.org/TR/annotation-model/). Specify byte versus character offsets. Test repeated text, Unicode, CRLF, ambiguous matches and changed snapshots.

Allow multiple supporting or conflicting sources, quotation, paraphrase, calculation, inference, opinion and unresolved assertions. Record units, denominators, date ranges and required qualifications. For calculations retain operands and a trusted named operation. Resolve factual spans in titles, subject lines, captions, alt text, body and calls to action. Reject unknown references, unsupported declared facts and missing mandatory qualifications. Surface possible undeclared claims for review. An exact match proves presence only. Have an editor judge relevance, implication and truth.

Support rights-cleared local images with caption, credit, alt text or decorative intent and usage scope. Check consent for case studies. Block outputs with unresolved rights or embargoes. Keep text-only operation first class.

## 10. Close the review loop without granting publication authority

Keep separate primary and adaptation reviews and the two-revision limit for each. Preserve all eight canonical dimensions and their blocking rules. Store findings by stable passage, severity, evidence, proposed correction, disposition and reviewer. Show a redline from each finding to the actual repair. Track unresolved issues across rewrites. Require fresh review after material changes. A rejected or exhausted candidate stays inspectable.

Distinguish structural verification, model assessment, independent editorial review, human decision and publication authority in every interface. Preserve approval_required and the exact VersionSeal request. Accept attributable local review feedback against a specific checksum through a trusted interface. Show missing review coverage. Never fabricate a human decision or turn feedback into authorization. Keep delivery local and drafts clearly labeled.

## 11. Give operators one consistent interface

Extend the CLI with discoverable equivalents of init, plan, inspect, explain-claim, diff, revise, cancel, reconcile, export and verify-bundle. Preserve old commands. Provide stable JSON, readable output, documented exit codes and next actions. Make a compact read-only MCP surface and an agent skill that use the same queries. No hidden provider calls, raw source dumps or mutation through inspection.

Make the Factory Floor a functional reading desk. Open a paragraph, highlight its exact source, inspect qualifications, jump to every reuse and compare revisions side by side. Filter by unresolved findings, role, channel, rights and edition. Show blocked stages, actual attempts, cost, review coverage and current hash status. Link to the precise CLI remedy. Preserve read-only localhost operation. Test keyboard navigation, focus, narrow screens, large text, long manuscripts and stale tabs. Capture desktop and mobile evidence using public examples.

## 12. Recover safely and move evidence between machines

Test interruptions before and after each durable boundary, especially a tool commit followed by a lost receipt. Reconcile only when canonical identity, content, parent and phase agree. Leave ambiguous work blocked with a safe inspection command. Exercise stale leases, competing resumes, partial writes, interrupted export, disk limits, cancellation and repeated retries. Retain original budgets. Prove no duplicate records or unnecessary paid calls.

Export a full local evidence bundle and a separately identified redacted review copy. Include a versioned file inventory, checksums, parents, review status, tool identities and offline verification instructions. Verify on a second clean directory without the original checkout or credentials. Test altered, missing, extra and mismatched files. Report which claims a redacted copy cannot substantiate. Preserve failed runs as diagnostic evidence without exposing client material.

Test the existing [Kujo CMS consumer](https://github.com/kujolang/cms/blob/bd6c75b/ecosystem/packages/publishing-house/src/factory.mjs) in a disposable local environment. It loads verify_package from pinned src/common.py and expects output/package.json v1, AWAITING_HUMAN_REVIEW, externalEffect false, approval_required and output/article.md matching parentArticleSha256. Check its actual limits and isolated verifier loading before refactoring imports. Prove an old campaign still imports as one draft across rename, restart and retry. Reject changed bytes. For unsupported editions provide an explicit compatibility matrix and refusal. Never label v2 bytes as v1 or bypass CMS review.

## 13. Protect manuscripts and maintain the execution boundary

Retain bounded, confined file reads, isolated provider homes, tool-free sessions, escaped previews, allowlisted artifacts and loopback host validation. Treat briefs, Markdown, embedded metadata, translations, source text and proposals as data. Compile with trusted code. Do not load remote images, follow source URLs, execute embedded markup or run commands supplied by authors or models. Bound archive expansion, file counts, memory, subprocess duration and output size. Test enforcement using benign fixtures.

Apply disclosure policy to logs, prompts, traces, MCP, screenshots, exports and error paths. A private source may be usable locally while forbidden in a hosted prompt or exported evidence. Demonstrate that distinction. Keep .runtime, credentials, private drafts and raw provider transcripts out of Git. State the single-user trust boundary plainly.

## 14. Make installation and maintenance predictable

Test a fresh setup on macOS and Ubuntu with declared Node, Python and Kujo versions. Pin optional tools and record their licenses and supported hosts. Doctor must distinguish mandatory failures from missing optional features. Demonstrate offline work after bootstrap, a credential-free CI route, an upgrade from v0.1.1 and rollback using an isolated copy of old runs. Never overwrite dirty dependencies, silently migrate archives or require sibling checkouts. Separate cold install, cached install, login and first useful output timings.

## 15. Measure before optimizing

Reproduce prior audit workloads including operator ticks, unlisted-file handling, dependency identity reads and atomic JSON writes. Freeze small campaign, multi-chapter and large run-history fixtures. Measure plan, source indexing, cold and warm compilation, incremental correction, verification, export, Floor list and detail reads. Record calls, bytes, peak memory, elapsed time and reuse counts. Separate provider latency from local work.

Set regression budgets before changes. Alternate baseline and candidate on the same host with warmup and at least seven measured pairs where practical. Report raw samples, median, spread, environment and exceptions. Compare identical inputs and verify output hashes or documented semantic equivalence. Demonstrate a repeatable gain on a real bottleneck. Prove that changed source bytes still invalidate affected outputs. Never trade evidence checks for speed.

## 16. Maintain an executable acceptance ledger

Create a machine-readable ledger and a checker that fails on missing IDs, duplicate rows, stale evidence, unsupported passes and unexpected skips. Record scope, commit, command, environment, expected result, observed result, artifact digest and remaining limitation for each row. Use PASS, FAIL, BLOCKED or UNTESTED. Keep syntax validation separate from full qualification. A mocked response cannot qualify provider behavior.

1. The original brief, retained package verification and baseline tests pass unchanged.
2. Pinned operator, role contracts and relevant workflow fixtures validate with real handoff receipts.
3. Legacy, plain-language, structured and authored inputs converge on inspectable plans.
4. A non-Kujo publication runs from a reusable pack without controller changes or cross-client leakage.
5. A disconnected author produces a useful review package without model calls or invented judgments.
6. A configurable campaign meets actual channel constraints and preserves qualifications.
7. A multi-chapter manuscript round-trips and passes EPUBCheck, navigation and reader inspection.
8. A cross-format script, localized edition and rights-cleared illustrated example retain provenance.
9. Passage-level evidence handles ambiguous quotes, conflicting sources, calculations and unsupported assertions.
10. The 42-to-24 correction invalidates every affected reuse and preserves unrelated work and the original edition.
11. Real local and authorized hosted proposals have distinct receipts, budgets and failure tests.
12. Independent review, bounded revision, missing coverage and stale decisions behave correctly. Publication remains disabled.
13. Interruption, reconciliation, cancellation and competing retries preserve canonical records and budgets.
14. Full and redacted bundles verify offline within stated limits. Altered bundles fail.
15. CLI, Floor, skill and MCP agree on evidence and status. Existing CMS draft intake passes compatibility tests.
16. Clean installs, optional dependency isolation, upgrade and rollback work on declared hosts.
17. Reproducible measurements demonstrate an improvement with preserved editorial and integrity checks.
18. CI, documentation, privacy checks, evidence index, acceptance totals and release recommendation agree.

## 17. Deliver examples a reader can judge

Keep the historical VideoOps brief and its dated sources unchanged. Add a separate fresh technical brief if describing newer features. Ship the fictional library campaign, its correction, a multi-chapter field guide and a blocked case with conflicting evidence. Include exact commands, expected statuses, representative editable files, rendered outputs, findings, a redline, a dependency report and verification instructions. Provide a short first-run guide and a walkthrough for replacing the example with a user's own unpublished work.

Have an independent reader compare the same claim across the article, short post, email, script and book. Include a deliberately flawed version that drops the pilot limitation. Record whether the system flagged it, which judgment required a person and how the correction was verified. Leave human-dependent criteria open if no reviewer is available.

## 18. Run two follow-up hardening passes

After the first complete implementation, repeat the discipline of the VideoOps follow-up work. First examine editorial correctness, provenance, package compatibility, privacy and review-state accuracy. Then start from a fresh checkout and exercise intake, provider failures, interruption, incremental rebuilding, interface consistency and performance. For each reproduced defect retain a failing regression, fix the underlying cause, rerun affected checks and refresh the ledger. Record remaining limits honestly. No issue quota.

Keep commits small and meaningful. Follow workspace instructions for push and handoff. Protect unrelated edits. Do not change upstream repositories, bump versions or publish releases without authorization.

## 19. Execute in six phases

| Phase | Evidence required to exit |
| --- | --- |
| A. Baseline and contracts | Reproduced v1, ownership map, compatibility fixtures, benchmark budgets, schemas and acceptance checker |
| B. Offline vertical slice | Authored source through real operator to readable copy, passage evidence, independent offline verification and explicit pending reviews |
| C. Editorial desks | Reusable packs, canonical role handoffs, bounded providers, review loops and negative cases |
| D. Production and correction | All three paths, reader evidence, localization, rights and the complete correction demonstration |
| E. Operator experience | CLI, Floor, skill, MCP, recovery, CMS compatibility and measured optimization |
| F. Qualification | Two hardening passes, fresh installs, rollback, full verification, documented gaps and release decision |

Start with the smallest working path. Update the ledger after each phase. When a credential, dependency or reviewer is unavailable, continue unaffected work. If interrupted, retain the exact commit, dirty paths, evidence locations, outstanding criteria and next runnable command. Run npm run verify after changes. For provider or editorial changes run the live example with authorized access as required by AGENTS.md. Otherwise record that gate as blocked.

## 20. Final objective

A new editor can bring a manuscript or a folder of sources, choose a house style, create several useful editions, click through to the source of a sentence, challenge it, correct it everywhere and hand another person a package they can verify offline. The editor can tell what ran, what changed, what it cost, what still needs judgment and why nothing was published.

Begin with the pinned contracts and implement through qualification. Finish with the release recommendation, acceptance totals by status, exact verification commands, links to representative work, before-and-after measurements and unresolved blockers. Claim completion only where the evidence supports it.
