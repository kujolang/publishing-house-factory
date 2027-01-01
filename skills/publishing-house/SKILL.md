---
name: publishing-house
description: Plan a local Publishing House edition, trace a claim and compare sealed corrections without publishing.
---

Run from the installed factory. Read AGENTS.md, SECURITY.md and docs/AGENT-SETUP.md.

1. Use `python3 src/factory.py plan FILE` to inspect local inputs without inference. The authored example is examples/library/brief.json. A v1 run uses a provider. Confirm disclosure and account permissions before any provider work.
2. Inspect an existing run with `python3 src/factory.py inspect RUN` or the read-only house_inspect tool. Report actual status, uncovered pieces and checksum. For pending states inspect the indicated recovery command. Never replay a failed call automatically.
3. Use house_trace with run and claim for locations. Open exact excerpts only locally with `explain-claim RUN CLAIM` where permitted. Matching text does not establish truth.
4. For an authorized correction use `revise RUN NEW_BRIEF` and compare with `diff OLD NEW`. The house_diff tool omits copy. Preserve the original package and obtain fresh independent review.
5. Use `verify RUN` and report the manifest checksum. Default exports omit private text. Never infer approval, send mail, transfer drafts or publish.
