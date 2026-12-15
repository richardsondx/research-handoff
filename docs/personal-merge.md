# Personal repository archive merges

Use this opt-in worker only on a dedicated evidence archive. The default live policy is still exclusive-app. Report mode never publishes status or merges. GitHub's native auto-merge switch is unnecessary. The worker calls the [merge API](https://docs.github.com/en/rest/pulls/pulls#merge-a-pull-request) after checking eligibility.

**Do not require this status on a general code repository.** The archive gate accepts append-only evidence proposals only. Provision a separate trusted route for maintenance changes before requiring this status on a branch, or it will block those changes too. Validate on a disposable personal repository first. Keep owner recovery access and an audit trail of any policy changes.

## Trust boundary

The personal policy assumes trusted administrators, stable protection during each merge, an independent receipt issuer, and a dedicated status publisher. It does not guarantee exclusive writes. GitHub may allow another authorized person to merge a reviewed green commit. Commit statuses attach to a SHA, can remain green after a receipt is withdrawn, and do not bind a PR number. The worker rechecks the PR and GitHub approval and requires a trusted external receipt on each run. Revoke an outstanding approval and invalidate its status when withdrawing authorization. Do not use this lane if exclusive app authority is mandatory.

GitHub's merge endpoint pins the head. The worker requires that head to have exactly one parent, the reviewed base. Under [strict up-to-date checks](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches), advancing the base to a different descendant makes that head stale. No intervening commit can be its ancestor. Force pushes, deletion and admin exemptions must remain disabled. Squash changes locally onto current main before review. Any rebase requires fresh approval and receipts.

## Installation

1. Use a personal archive with classic branch protection available on its plan, merge commits enabled, and same-repository PRs. Start with the [report worker](archive-worker.md). Run from a pinned trusted checkout on an independent host. Keep configuration, receipts and token renewal outside the contributor checkout.
2. Install a dedicated GitHub App for that archive only. Grant repository administration read for protection, contents and pull requests read/write for merge, and commit statuses read/write. Supply a renewable installation token through GH_TOKEN. Reserve the status context exclusively for the verifier. Never give the credential to PR code.
3. Configure classic protection on the default branch. Enforce for admins, disable force pushes and deletions, require at least one approval, dismiss stale approvals, allow no review bypass. Require strict up-to-date status checks with context `research-handoff/archive` bound to the numeric App ID. Use the branch protection API checks field with app_id if the UI has no prior check. Keep other required checks. Do not replace existing rules blindly.
4. Add these fields to the trusted report configuration, replacing the example identifiers. Use reviewer account IDs from the independent reviewer roster.

```json
{
  "merge_policy": "personal-strict",
  "app_slug": "archive-verifier",
  "app_id": 12345,
  "trusted_reviewer_ids": [67890],
  "allow_merge": false
}
```

5. Run the following from the toolkit checkout. The first command checks repository policy only. The second scans the queue without writes. Neither verifies the App token or authorizes a proposal.

```sh
python3 scripts/archive_worker.py --config /trusted/config.json --check-policy
python3 scripts/archive_worker.py --config /trusted/config.json
```

6. The independent coordinator supplies active_tasks and archive_receipts. A receipt under the decimal PR number key needs the existing eligible, head, base and milestone_review fields plus repo (full owner/name), branch, pr (integer), reviewer_id and review_id (integers). Bind the receipt to the exact SHA pair and the latest decisive approval by the allowlisted independent reviewer. The worker rejects self-approval, dismissed or superseded reviews, mismatched commits and review lists of 100 or more. Independence beyond account identity remains the coordinator's responsibility.
7. Only after a disposable live rehearsal set allow_merge true and run with `--apply --watch 120` under supervision. The worker posts its success status after the gate and receipt checks. It waits for a clean GitHub state, rechecks the review and protection, then requests a head-pinned merge. Other pending checks may require another poll. If a base advances, rebase and repeat review. A hold never authorizes a fallback merge.

Local tests use real Git parent relationships and mocked HTTP responses. They cannot establish that a live installation has the required permissions or that a particular plan supports the policy.
