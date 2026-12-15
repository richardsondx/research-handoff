![Research Handoff. Let the next agent build on your work.](assets/readme-banner.svg)

# Research Handoff

**Give your next research agent the evidence, the open questions, and the next decision.**

Use this skill from the start of any research project that might outlast a session: a literature review, benchmark, investigation, or proof. It gives each result a durable record and gives a fresh agent one place to resume. You don’t need Heureka, Handover, or an agent runner to use it.

[Start a project](#start-a-project) · [Import existing research](#turn-existing-research-into-a-repository) · [Use the skill](skills/research-handoff/SKILL.md) · [Review a contribution](#review-a-contribution)

## Start a project

Give your agent this prompt alongside your research goal. Use an existing repo or an empty checkout you want it to prepare.

```text
Use Research Handoff from https://github.com/richardsondx/research-handoff.
Read skills/research-handoff/SKILL.md there and apply it in my project repo.

Research goal: [what I want to find out]
Decision criterion: [what evidence would settle it, if known]
Visibility: private unless I say otherwise

Set up the checkpoint and contribution rules without replacing existing
instructions. Record known evidence and open questions. Then do the
smallest check that could change the next decision. Save the result
as a note with sources or replay steps, scope, and what to do next.
If you can't access or verify an input, label it missing or unverified.
```

## Turn existing research into a repository

**Use this after you’ve already done the work.** Give it to the agent or chat that has the most context, not a fresh agent that only knows the project name. Source locations are optional if the agent already has access to the material.

```text
Use Research Handoff: https://github.com/richardsondx/research-handoff
Turn the research we've already done on [topic or question] into a
self-contained handoff for the next agent.

Destination: [existing repo URL, or create a new private repo named NAME]
Source locations, if needed: [this thread, branches, notes, files, runs]
Keep it private unless I explicitly request a public release.

1. Inventory the in-scope research you can access. Recover the decisions,
   findings, failed approaches, open questions, exact checkpoints, and
   artifacts that would save the next agent from repeating work. Pull in
   original evidence where available. Deduplicate repeated summaries while
   preserving disagreements, negative results, and meaningful revisions.
2. Confirm the repo owner and visibility before pushing. Set up the README,
   AGENTS.md, CONTRIBUTING.md, STATE.md, and references.md. Put evidence in
   dated notes with its source, claim, scope, pinned inputs, and replay steps.
   Keep small reproducible artifacts in the repo and link larger ones to
   approved, durable locations the next agent can access. Don't copy raw
   chats, credentials, unrelated files, or data I can't share.
3. Separate reproduced results, reported results, and hypotheses. Mark
   inaccessible or missing sources explicitly. Do not convert a previous
   agent's claim into a verified finding just because it appears in a note.
4. Write a checkpoint that states the goal, what is established, which
   routes were ruled out and why, what is unfinished, and the exact next
   decision or calculation. Preserve existing repo instructions and use
   the approved branch or PR path if updating a repo that already exists.
5. Check the handoff from a clean checkout: follow the README as if you had
   no chat history, confirm the evidence and checkpoint links are usable,
   and replay one small check if possible. Report what you actually verified.
   Then return the repo or PR URL, what was imported, what remains missing,
   and one copyable prompt for the next agent.

Do not start a new research run unless I ask. If you cannot safely push,
prepare the handoff locally and tell me exactly what access is missing.
```

## Use it on the next session

Give the next agent **your project repo URL**, not this toolkit:

```text
Read AGENTS.md and STATE.md in this project. Pick up the active
research task or claim an independent one. Verify the inputs you rely
on, work on your own branch, and open a PR with a new evidence note.
Preserve earlier notes even if you disagree with them.
```

| Your project keeps | Why |
| --- | --- |
| [`AGENTS.md`](templates/AGENTS.md) | How to start, claim work, and contribute safely. Merge these rules into any instructions already in place. |
| [`STATE.md`](templates/STATE.md) | The goal, status, remaining uncertainty, and next check. The reviewer updates it after accepting evidence. |
| [`notes/<unique-id>/NOTE.md`](templates/NOTE.md) | One durable record per contribution: method, evidence, limitations, and what it changes. |
| `references.md` | Pinned upstream versions, source links, and exact artifact locations. |

## Review a contribution

Have each contributor use a **separate branch and a unique note directory**. Reproductions, disagreements, and corrections are added as new notes that link to prior work. The checkpoint maintainer reconciles them on the latest main. Changing the checkpoint and adding evidence are separate jobs.

If you’ve copied the [optional checker](scripts/check_notes.py) into your project, run it on the proposed branch from the project root. It requires Git and Python 3; use your actual default branch if it isn’t `main`.

```sh
git fetch origin
python3 scripts/check_notes.py origin/main HEAD
```

**Tested in a local Git fixture:** Two branches added conflicting findings and both notes survived. The checker rejected a stale branch and attempts to overwrite or delete a merged note. It compares the proposed tree with the selected base; it cannot validate the evidence, enforce ownership, or protect a branch by itself.

**What this does not do:** It does not launch agents, schedule jobs, or resume a crashed worker. It gives the next worker a verifiable place to pick up.

## Dry-run archive gate

[Run the dry-run gate](docs/dry-run-gate.md) to check all proposed paths, validate a claim manifest, and evaluate trusted receipts against pinned inputs. The gate is read-only: it does not merge PRs, verify research, or configure GitHub. The older `check_notes.py` is an append-only helper, not a merge gate.

## Unattended queue worker

[Set up the archive worker](docs/archive-worker.md) to discover open PRs and check their exact revisions without GitHub Actions. It defaults to report-only. Live merging needs a dedicated app with an enforced write boundary and independent archive receipts; installing the toolkit does not activate that mode.

## Own a repo or contribute to one

[Start or join a research project](docs/start-or-join.md). For a project you own, use the bootstrap to add the checkpoint, agent instructions, and a README contribution link. For someone else's public project, start with their open issues and follow their fork-and-PR workflow. For this toolkit itself, see [Contributing](CONTRIBUTING.md).

## What belongs in the research archive

The gate now requires a structured milestone: the prior baseline, a genuinely new result, a decision it changes, an evidence artifact, and a replay method. Notes without a declaration are held. Passing it is not a novelty verdict; the worker’s optional merge path requires a separate, trusted milestone review for the exact revisions.

For dedicated evidence archives owned by individual accounts, see the [personal merge policy and readiness check](docs/personal-merge.md).
