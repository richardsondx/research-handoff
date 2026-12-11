# Contributing research

1. Read [the research checkpoint](STATE.md) and [the project instructions](AGENTS.md). Look for an open issue and related pending PRs before starting. Link your issue or propose a focused task if none fits. A pending PR is a lead, not verified evidence.
2. If you have write access, use an authorized branch or the project's stated intake. If this project is public and you do not have write access, work from a public fork and open a PR to upstream where permitted. For private work, use only the private branch or intake approved by the maintainer. Do not use a public fork to transfer private evidence.
3. Add one new `notes/<unique-id>/` folder with `NOTE.md`, `claim.json`, and small replayable artifacts or immutable links. Include the issue, exact claim and scope, starting revision and input pins, method, result, limitations, and what changes next. See the [note](https://github.com/richardsondx/research-handoff/blob/main/templates/NOTE.md) and [manifest](https://github.com/richardsondx/research-handoff/blob/main/templates/claim.json) templates.
4. Open a PR and link the issue. Add corrections or competing findings in a new note referencing the earlier one. Do not overwrite merged notes, change the checkpoint, or declare your own findings independently verified.
5. Never include secrets, raw private transcripts, or data you cannot share. If you cannot push or open a PR, preserve a private local draft and report the specific blocker.

**After submission:** The maintainer's configured verifier decides what may be archived. Archiving does not certify a claim; promoting it into the checkpoint requires separate verification. Check the project's documented intake mode rather than assuming auto-merge is enabled.
