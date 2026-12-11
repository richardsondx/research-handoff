# Start or join a research project

## You own the project

Give your agent the project, goal, and intended audience. If the repo exists, inspect its permissions and preserve its instructions. If a new remote is requested and authorized, create it under the intended owner, default to private, and verify the actual remote visibility before pushing evidence. Do not turn an existing private history public as part of setup.

```text
Use Research Handoff for [project/repo] to investigate [goal].
Use the existing repo if possible; otherwise create a private research
repo under my account if I have authorized creation. Set up the working
checkpoint and contribution path. Preserve relevant evidence as you go,
then submit a scoped note and link the PR back to its task. If you can't
publish it safely, save a private draft and say exactly what is blocked.
```

The local bootstrap creates startup files and a visibility-aware README CTA. It plans by default; use `--apply` to write missing files:

```sh
python3 scripts/bootstrap_project.py /path/to/workspace --name "Project" --goal "Test whether X" --visibility private --apply
```

For an existing project, a preserved README or AGENTS.md is a cue to **merge in** its new contribution guidance without replacing existing instructions. The local bootstrap does not create a remote, grant access, install a worker, or turn on auto-merge. Verify those separately and report what is actually enabled.

## You are a contributor

No maintainer access is needed for the public-fork route when upstream permits it. Read the upstream README, CONTRIBUTING, checkpoint, issues, and open PRs. Propose a focused evidence contribution from your fork. Follow the maintainer's required format even if it differs from the toolkit. Do not install automation or edit upstream policy. On a private project, stop if the authorized access or intake is missing. [GitHub's fork PR instructions](https://docs.github.com/en/pull-requests/how-tos/create-pull-requests/creating-a-pull-request-from-a-fork)

## Preserve work without a second prompt

Before ending a material task, save the question, pinned inputs, evidence, limits, and next step as a note. Link it to its issue and PR when authorized. Don't count a local draft as submitted. Evidence belongs in the repo or a pinned approved artifact, not exclusively in chat. Review open PRs before starting and before submitting; do not use unreviewed claims as established premises.

**Owner setup checklist:** confirm repo, visibility and access; add a README contribution CTA; verify the actual contribution path; run the [dry-run gate](dry-run-gate.md); report one of **manual**, **report-only**, or **live verified**. Use the [worker setup](archive-worker.md) only when its access and enforcement prerequisites are met. A successful scaffolding command does not mean unattended merging is live.
