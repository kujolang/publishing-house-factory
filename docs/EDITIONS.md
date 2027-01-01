# Produce and correct an edition

## First copy without a model

Use the versions in [setup](../README.md#start-here). Install Git, Python 3.10 or later and Node 26.12.1 through 26.x. From the factory checkout run the first three commands online. The authored example can then run without a network connection.

```sh
npm ci
npm run setup
npm run doctor
python3 src/factory.py plan examples/library/brief.json
python3 src/factory.py run examples/library/brief.json
npm start
```

Read the final JSON object on stdout. Progress goes to stderr. Use its run value in place of OLD below. Open the Factory Floor at http://127.0.0.1:4382, select that run and choose a passage. The dark panel shows a preserved excerpt. Choose another use to see how the same claim reads elsewhere. The map records what the author declared. A reader must still check meaning.

```sh
python3 src/factory.py revise OLD examples/library/corrected.json
python3 src/factory.py diff OLD NEW
python3 src/factory.py explain-claim NEW count
python3 src/factory.py inspect NEW
python3 src/factory.py verify NEW
```

Use the second run ID for NEW. The fictional register changed from 42 to 24. Nine passages change. Eight retain their dependencies. The invitation and listening chapter can reuse four files when compiler, style, language, credit and block identities match. The entire book, navigation, script cues, review request and inventory are rebuilt. The original edition remains available. Check the [actual before and after text](qualification/correction.json).

[Desktop desk](qualification/desk-1440.png) · [Mobile desk](qualification/desk-390.png) · [Reader exercise](qualification/reader-check.md)

## Bring your manuscript

Copy examples/library into a new working directory outside the repository. Keep source files below the JSON file. Change the title, source and credit, then edit copy.md and the matching sidecar. Use a separate directory for each client. Don't invent a public URL for unpublished work. No workflow downloads a URL.

| Input | What it controls |
| --- | --- |
| [Community commission](../examples/library/brief.json) | Eight pieces from one fictional register. Each blank-line-separated Markdown block has one sidecar entry in order. |
| [One article](../examples/library/technical.json) | The technical pack with only the article selected. Use select to name individual outputs in reading order. Add posts with new piece IDs. |
| [Illustrated guide](reading.json) | Two chapters from [editable copy](reading.md), one local PNG, source notes, HTML and EPUB. |
| [Spanish draft](../examples/library/es.json) | Language-specific copy and qualifications with a retained English source. A language reviewer still needs to judge fidelity. |
| [Conflict](../examples/library/conflict.json) | Expected failure before generation. Resolve the discrepancy with the source owner or remove the affected claim. |

Use `schema` equal to `kujo.publishing-house-factory.brief/v2`. Read the [executable contract](../src/editions.py) alongside the examples.

- A commission has title, locale, pack, manuscript, sources, claims and blocks. Optional intent values are commission, import, update, correction, rewrite, abridgment, adaptation, translation and issue. These describe human editorial work. For a new version use revise with its parent. Supply the rewritten or translated text. For an issue, group sections from multiple reviewed articles into one email piece and attach the original sources. Each case study requires explicit consent.
- The pack is community, technical, guide or a relative file starting with ./ under the commission directory. Copy an existing [pack](../packs/community.json) to change terminology or publication rules. The client object overrides house defaults. The options object applies last. Overrides can change name, spelling, voice, purpose and audience or lower channel limits. Mandatory disclosures, forbidden promises, allowed roles and exact sourcing cannot be relaxed through overrides. Voice and spelling guide judgment. They do not rewrite supplied text.
- The JSON sidecar is at most 256,000 bytes. Supply up to ten UTF-8 sources of 100,000 bytes each, 100 claims, eight excerpts per claim, 400 blocks, 50 pieces and a 500,000-byte manuscript. Use lowercase IDs with digits and hyphens. Use unique stable IDs for blocks, even across pieces. Keep a blank line between blocks, including around fenced code. Use headings through level three, dash lists, block quotes, inline code, local anchors and HTTPS links. Raw HTML, image syntax, tables, mixed lists and unsupported headings require editing. Use the assets field for figures. This is a bounded Markdown subset. The input file remains byte-exact, including CRLF. Rendered copy uses canonical line spacing.
- A source records origin, edition, capture date, credit, rights, uses and disclosure. Set rights to owned, licensed or public-domain only when justified. Record optional expires and embargo dates. Use local to prohibit full evidence export. Export and hosted allow local evidence export. Authored production does not call a hosted provider. A declaration does not establish ownership.
- A claim holds text, qualification, kind and one or more supporting excerpts. Valid kinds are quotation, paraphrase, inference and calculation. A quotation and its qualification must appear together. For ambiguous excerpts set start to a zero-based Unicode code-point offset in the decoded text, counting both CR and LF. End is exclusive. The packet keeps source bytes, context and SHA-256. Conflicting evidence blocks compilation. A calculation has two integer operands present in the source, units, period and operation sum, difference or percent. Percent divides the first operand by the second and multiplies by 100. Review the denominator and scope.
- Insert a claim with two braces on either side of its ID, for example `{{count}}`. The compiler inserts both the wording and its qualification. Declare factual blocks as fact. Other kinds are heading, instruction, note, code and opinion. An unmapped fact fails. Digits outside claim spans are flagged for inspection. Text without digits may still assert facts. When a limit is tight, remove the claim or write a separate qualified version. Never trim a qualification just to fit.
- Each block belongs to one piece and channel. Choose article, email, post, landing, chapter or script. Email requires one subject and one preheader. Start each chapter with a level-one heading. Field values also include title, body, caption, alt and cta. The limit counts rendered Unicode characters, including inter-block spacing and figure descriptions. Platforms can apply different counting rules. Use at most ten local PNG figures, each under 2 MB and 4096 pixels per side. Provide a caption, credit, rights and alt text or mark the figure decorative and use empty alt text.
- The edition ID hashes sorted, compact UTF-8 JSON containing the normalized graph, parent, policy, input digests and compiler identity. contentId excludes ancestry, commission identity and intent. File and manifest digests cover exact bytes. Run timestamps and absolute local references can change the manifest hash. Never compare only titles or use contentId for approval.

## Read the package

Open .runtime/runs/NEW/output/pieces. Each piece has Markdown and HTML. Email also includes plain text. The script JSON contains ordered cues, evidence spans and source rights. It is a local editorial handoff. It has no timing or renderer authority and is not a VideoOps input contract. Use contents.html for chapter navigation or edition.epub in a reader. EPUBCheck and the optional browser smoke test are described in [qualification](QUALIFICATION.md). The basic compiler uses Python’s standard library.

The input folder preserves the source and manuscript. Phases record operator receipts. BluePencil records both authored reviews as unverified. GalleyPack binds the manuscript, piece index and frozen manifest. VersionSeal requests exact review. The canonical approval_required pause does not certify a factual claim, a review or a human decision. No destination is enabled.

## Review and recovery

Use `feedback NEW feedback.json` through the factory CLI to record attributable local feedback. Supply the exact packageSha256, distinct reviewer and writer IDs, scope primary, adaptations or language, covered pieces, eight dimensions, findings and verdict pass, revise or blocked. Use [this sample](../examples/feedback.json) with real identifiers, judgments and evidence. Feedback is supplemental. A local ID is a self-declaration. The factory cannot authenticate a person. A disputed piece stays uncovered. Make a new edition to resolve findings. View prior findings beside the new passage. A changed passage requires rechecking even when the diff looks correct.

The CLI, Floor and MCP show the missing reviews for each piece. Articles and chapters need a `primary` review. Other channels need `adaptations`. Translations and editions marked for language review also need a separate `language` pass. A later pass cannot clear a dispute on the same edition.

Use `withdraw NEW SHA256 "Reason" --source register` to record a local withdrawal and affected blocks. This prevents new review or export of that edition. It cannot recall existing copies. Keep the archived run for evidence and start a fresh edition. Use `cancel RUN` to request a stop at the next safe boundary. An in-flight call may still consume usage. Inspect `reconcile RUN` before `resume RUN`. A matching immutable tool record can recover a lost receipt. An ambiguous record, stale lease or changed compiler requires inspection. Never delete a lease while the owner may be running. Exit code 1 covers a blocked, cancelled or invalid request. Argument errors use 2.

## Portable review

```sh
python3 scripts/build-verifier.py /tmp/house-check.pyz
python3 src/factory.py export NEW /tmp/house-full --mode full
python3 src/factory.py export NEW /tmp/house-summary
python3 src/factory.py export BLOCKED /tmp/house-diagnostic --mode diagnostic
python3 -I -S /tmp/house-check.pyz /tmp/house-full BUNDLE_SHA256
```

Use a new directory for each export. Transfer the trusted verifier separately. Check its hash, then supply the specific export digest through a trusted channel. The default summary excludes all text, so it cannot substantiate any quotation. A diagnostic contains only limited run state. Full export requires explicit source and asset permissions and includes the complete original commission and manuscript, even when only one channel is selected. Never use a selection to redact private work. Legacy packages do not declare export rights and support summary export only. Local feedback stays outside the immutable campaign.

## Provider and inspection commands

The original v1 CLI and Codex example remain available. Create a v1 brief from an idea with `init PATH "Idea" --audience "Readers" --source ID FILE HTTPS_URL`. Repeat --source for each public source. Paths are relative to PATH. Plan before dispatch. Run needs explicit permission to send that material to its provider. Offline use needs only a v2 commission.

Use `PUBLISHING_PROVIDER=ollama PUBLISHING_MODEL=qwen3.5:4b` with an installed model and a trusted local Ollama server. PUBLISHING_ENDPOINT defaults to http://127.0.0.1:11434. Use `consult NEW report` for optional local-only social editor advice. Choose another piece to route to the pack's specialist. Advice cannot alter the work or replace an independent review. A v1 run can request local proposals for every phase. Large source packets can exceed the local context budget. There is no fallback to Codex.

PUBLISHING_ROLES is a comma-separated allowlist. PUBLISHING_MAX_CALLS, PUBLISHING_DEADLINE and PUBLISHING_TIMEOUT default to 18 attempts, 3600 seconds overall and 480 seconds per call. PUBLISHING_MAX_TOKENS reserves local context capacity across calls, up to 524288 total and 32768 per call. A tight budget may halt work before dispatch. Hosted monetary cost is unknown. Hosted runs refuse a supplied PUBLISHING_MAX_COST or token ceiling because strict enforcement is unavailable. Preserve the configured policy for resume. Cache hits require matching role, provider, model, task, schema, data and digests. The two main model review loops allow two revisions each. Rejected source extractions have their own two-repair allowance.

Start a read-only stdio client with `python3 src/inspection_mcp.py`. The three queries house_inspect, house_trace and house_diff share verified identifiers with the CLI. They omit raw copy. See the [inspection skill](../skills/publishing-house/SKILL.md).

### Solo owner

After an independent agent has supplied attributable feedback, run
`python3 src/factory.py solo-review RUN --owner "Owner name" --agent editor-id`.
Repeat --agent for multiple reviewers. This read-only check requires full piece and scope coverage by the named reviewers, verifies BluePencil history, and rejects owner or writer conflicts, dissent and withdrawal. The operator declares agent identity. Local names are not authentication. The result remains approval_required with publication disabled. Only the human owner can authorize the exact launch package in Product Launch Factory.
