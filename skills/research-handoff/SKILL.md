---
name: research-handoff
description: Start or resume a research project in a versioned evidence repository so independent agents can contribute without losing prior work. Use when work spans sessions, agents, or unpublished findings.
---

# Research Handoff

A clean checkout should answer: What are we trying to establish? What has actually been checked? What is the next decision-changing calculation? What must never be shared?

## Start
1. Confirm owner and visibility. Default unpublished work to private. Verify remote ownership and visibility before transferring any notes. Never copy chat exports, credentials, or unrelated private material. Put public code and publishable results in their existing home.
2. Create `AGENTS.md`, `README.md`, `STATE.md`, `references.md`, and `notes/`. Use relative paths and pinned dependency commits. State the verdict criterion and current evidence scope before choosing the next task.
3. Separate original evidence from summaries. Keep reproducible artifacts alongside immutable notes or link to a pinned revision with a checksum. Mark unavailable artifacts explicitly. A report of a result is not a reproduction.

## Resume and contribute
1. Read `STATE.md` and its cited notes. Verify any inputs your result depends on. Continue an existing probe if possible; otherwise state the decision that distinguishes the new probe from prior work.
2. Claim a numbered probe in an issue or existing coordinator ledger, naming the owner, base revision, deliverable, and expiry. If no coordinator is reachable, use a unique branch and note ID; do not claim the official probe number. Independent reviews of the same calculation are allowed but aren't new probes.
3. On a separate feature branch, add `notes/<unique-id>/NOTE.md` and supporting files. State the question, base commit and dependencies, method and replay command, result, scope, contrary evidence, and next decision. Link corrections and rebuttals as new notes with `supersedes` or `disputes`; never delete or rewrite merged notes. Open a PR. Preserve both sides of conflicting claims.
4. Reviewer checks provenance, runs the smallest faithful control, and records whether the result changes the next decision. Examples: a failed proof shortcut can retire a route; a finite control cannot certify a continuum claim. Only the checkpoint maintainer updates `STATE.md` and the official count after review. Use non-force pushes and rebase before proposing edits. If enforcement is available, protect main and require note-addition checks; do not claim these settings are active without verification.
5. If blocked by a missing instrument, open a linked repair task, preserve the original probe, test a repair on a known control, then retry the same probe. Don't count repairs or reviews as completed distinct research. If the route is blocked, record the exact blocker and evaluate an independent route before declaring the campaign blocked.

## Sanity check
Hand a fresh worker only the repo URL and a goal. It should identify the current next task, reproduce a supported result, and open a non-overwriting contribution. Test two agents adding a note each, then test a contradictory note and a stale checkpoint proposal. Versioned memory does not itself run or restart agents.

## Review guard
When using the bundled checker, run `python3 scripts/check_notes.py origin/main HEAD` on the proposed branch after fetching. It fails on stale branches and edits, deletions or renames of existing notes. It checks Git history, not mathematical truth or who authored a change. The reviewer still owns checkpoint and count changes.

## Optional automation setup

Start with the [dry-run gate](../../docs/dry-run-gate.md), using code from a trusted revision and a coordinator-maintained task list. Archive candidates and verified claims are separate. Do not accept author-provided verification status. Do not enable auto-merge unless the owner opts in, branch permissions prevent contributor bypass, and a separate verifier can authenticate receipts and recheck both revisions at merge time. The bundled gate never merges or provisions GitHub settings.

## Choose the role before writing

Follow [Start or join](../../docs/start-or-join.md). If acting for the owner, reuse the intended repo or create a remote only within authorized ownership and visibility; default unpublished work to private. Add a visible contribution CTA, explain the active intake mode, and test the path an agent will actually use. Do not replace existing project instructions. If acting as an outside contributor, follow upstream policy and use a public fork where allowed; do not administer upstream or transport private material. Review open PRs before claiming work and before submitting. Save and link a scoped evidence note before finishing substantive work, or preserve a private draft if submission is blocked. Never label unconfigured automation live.

## Research-note admission

Add a research note only for a new result that changes the next research decision: a checked finding that advances a milestone, a faithful counterexample that retires a route, or an independently validated instrument that unlocks a specific blocked calculation. State the pinned prior baseline, the new evidence, and the decision it changes. If you cannot name all three, keep the run in transient working notes; do not open a research-evidence PR for routine replays, setup, restatements, or speculative brainstorming alone. Preserve scoped negative results when they genuinely rule something out. A structural gate pass does not establish this scientific bar.
