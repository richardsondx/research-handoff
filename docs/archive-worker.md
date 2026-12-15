# Run the archive worker

One trusted machine can pick up open PRs without GitHub Actions. Report mode polls GitHub, fetches commit objects into a bare repository, and applies the trusted archive gate. It never checks out or executes submitted files. Running locally uses no GitHub Actions minutes; the machine and API credentials must remain available.

## Set up report mode

Use an independent worker host with Git, Python 3, and GitHub CLI. Use a credential with read access to the target repo, never a token stored in a contribution or committed config.

```sh
python3 scripts/init_archive_worker.py OWNER/REPO ./worker-state --issue 1
python3 scripts/archive_worker.py --config ./worker-state/config.json
python3 scripts/archive_worker.py --config ./worker-state/config.json --watch 120
```

The last command is a foreground worker. Use your host's process manager for persistence and restarts. A sleeping laptop does not process PRs. Pass real active issue numbers or maintain the task allowlist in trusted config. Output is JSON Lines with PR number, pinned revisions, and candidate/hold/reject reasons. An author can read those results but cannot author the verifier's output. Keep logs private.

## When live merges are permitted

Report mode is the default. The live path requires all of the following, and does not provision them automatically:

1. Dedicated GitHub App installation credentials renewable by the host, with the ability to read protected-branch configuration and merge only in the installed project. Do not run live mode under the owner's interactive credential.
2. Verified GitHub branch protection that enforces restrictions for admins and allows only the configured verifier app to update the target branch; disallow deletes and force pushes. This release recognizes classic app-only push restrictions. If the repo can't express them, stay in report mode. Do not weaken rules to get a green setup.
3. One supervised worker per target branch. The worker refreshes the base after each merge and sends the exact validated head revision to GitHub.
4. Independently issued archive eligibility receipts keyed by PR number and exact head/base revisions. The trusted coordinator export supplies `archive_receipts` objects with `eligible`, `head`, and `base`. This service does not issue semantic relevance receipts automatically. Never accept a receipt from a contributor branch.
5. After verifying those prerequisites in a test repo, explicitly set `allow_merge: true`, set `app_slug`, provide the installation token via `GH_TOKEN`, and pass `--apply`. Missing or stale prerequisites hold the PR. An archive merge does not update the checkpoint or verify the research.

Tests use a real local Git fixture for the gate and mocked GitHub responses for worker decisions. They don't establish that a live GitHub App installation, token refresh, or branch protection is configured. See [GitHub’s branch protection documentation](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/managing-a-branch-protection-rule).

## Independent milestone review

Live mode also requires a nonempty milestone_review on the trusted archive receipt. The review must explain what is new compared with the baseline and why it changes the next decision. The proposal author cannot write that receipt into the archive lane. The worker binds it to the exact head and base already recorded on the receipt; it does not create or authenticate reviews itself.

Personal-account evidence archives can opt into the [strict personal merge policy](personal-merge.md). It uses a different trust boundary and requires a dedicated protected archive.
