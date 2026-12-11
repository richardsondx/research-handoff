![Research Handoff. Let the next agent build on your work.](assets/readme-banner.svg)

# Research Handoff

**Give your next research agent the evidence, the open questions, and the next decision.**

Use this skill from the start of any research project that might outlast a session: a literature review, benchmark, investigation, or proof. It gives each result a durable record and gives a fresh agent one place to resume. You don’t need Heureka, Handover, or an agent runner to use it.

[Start a project](#start-a-project) · [Use the skill](skills/research-handoff/SKILL.md) · [Review a contribution](#review-a-contribution)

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

Already have notes? Ask the agent to **import the smallest useful evidence set**, link to original sources, and record missing inputs. Don’t ask it to dump entire transcripts into Git.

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
