"""Personal repository policy. No PR code or contributor-supplied configuration."""
from dry_run_gate import require

CONTEXT = "research-handoff/archive"


def personal(cfg):
    mode = cfg.get("merge_policy", "exclusive-app")
    require(mode in ("personal-strict", "exclusive-app"), "unknown merge policy")
    return mode == "personal-strict"


def check_policy(cfg, api):
    repo, branch = cfg["repo"], cfg["branch"]
    info = api(f"repos/{repo}")
    require(info["owner"]["type"] == "User" and info["full_name"].lower() == repo.lower()
            and info["default_branch"] == branch and info["allow_merge_commit"] is True,
            "personal mode requires a personal repo with merge commits on its default branch")
    require(api(f"repos/{repo}/branches/{branch}").get("protected") is True,
            "target branch is not protected")
    app_id = cfg.get("app_id")
    reviewers = cfg.get("trusted_reviewer_ids")
    require(type(app_id) is int and app_id > 0 and isinstance(reviewers, list) and reviewers
            and all(type(i) is int and i > 0 for i in reviewers),
            "configure app_id and trusted_reviewer_ids")
    policy = api(f"repos/{repo}/branches/{branch}/protection")
    for key, value in (("enforce_admins", True), ("allow_force_pushes", False),
                       ("allow_deletions", False)):
        require((policy.get(key) or {}).get("enabled") is value, "unsafe protection: "+key)
    checks = policy.get("required_status_checks") or {}
    require(checks.get("strict") is True and
            [c.get("app_id") for c in checks.get("checks", [])
             if c.get("context") == CONTEXT] == [app_id],
            "require strict archive status from configured App")
    reviews = policy.get("required_pull_request_reviews") or {}
    require(reviews.get("required_approving_review_count", 0) >= 1
            and reviews.get("dismiss_stale_reviews") is True
            and not any((reviews.get("bypass_pull_request_allowances") or {}).values()),
            "require approval, stale dismissal and no review bypass")


def check_review(cfg, pr, receipt, api):
    repo, num = cfg["repo"], pr["number"]
    reviewer = receipt.get("reviewer_id")
    require(receipt.get("repo") == repo and receipt.get("branch") == cfg["branch"]
            and receipt.get("pr") == num and type(reviewer) is int
            and reviewer in cfg["trusted_reviewer_ids"] and reviewer != pr["user"]["id"]
            and type(receipt.get("review_id")) is int and receipt["review_id"] > 0,
            "missing, untrusted or self-issued personal receipt")
    require(pr["head"]["repo"]["full_name"].lower() == repo.lower(),
            "personal archive status requires a same-repository proposal")
    reviews = api(f"repos/{repo}/pulls/{num}/reviews?per_page=100")
    require(isinstance(reviews, list) and len(reviews) < 100,
            "review history too long for automatic verification")
    decisions = [r for r in reviews if r["user"]["id"] == reviewer and
                 r["state"] in ("APPROVED", "CHANGES_REQUESTED", "DISMISSED")]
    require(decisions and decisions[-1]["state"] == "APPROVED"
            and decisions[-1]["id"] == receipt["review_id"]
            and decisions[-1]["commit_id"] == pr["head"]["sha"],
            "trusted approval missing, superseded, dismissed or stale")


def publish_status(repo, head, api):
    result = api(f"repos/{repo}/statuses/{head}", "POST",
                 {"state": "success", "context": CONTEXT,
                  "description": "Pinned archive gate and independent receipt passed"})
    require(result.get("state") == "success" and result.get("context") == CONTEXT,
            "archive status not confirmed")


def has_status(cfg, head, api):
    statuses = api(f"repos/{cfg['repo']}/commits/{head}/statuses?per_page=100")
    for status in statuses:
        if (status["context"] == CONTEXT and
                status["creator"]["login"] == cfg["app_slug"] + "[bot]"):
            return status["state"] == "success"
    require(len(statuses) < 100, "status history exceeds automatic scan limit")
    return False
