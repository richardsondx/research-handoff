# Research Handoff

A reusable skill for passing research between agents without restarting from zero.

- Install or point your agent at [the skill](skills/research-handoff/SKILL.md).
- Bootstrap a new project with the [checkpoint](templates/STATE.md) and [note](templates/NOTE.md) templates. Keep the research in a separate repository.
- To review a proposal: fetch, then run `python3 scripts/check_notes.py origin/main HEAD` from the project repository (copy the script there first). This is a manual review check unless you wire it into your own required checks.
- Handover provides reasoning and discovery; Heureka and Forge generate and test candidate moves. This skill preserves evidence, scope, and the next calculation across handoffs. It does not schedule or run workers.

**First prompt:** “Read the project’s AGENTS.md and STATE.md. Verify the inputs for the next task, then contribute on a separate branch.”