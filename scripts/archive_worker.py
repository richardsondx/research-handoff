#!/usr/bin/env python3
"""Research Handoff queue worker. Defaults to read-only; never checks out PR code."""
import argparse
import fcntl
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import personal_merge as pm
from dry_run_gate import Block, archive_git, commit, read, require, SHA

REPO=re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")
BRANCH=re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,60}")

def call(args,cwd=None):
    return subprocess.check_output(args,cwd=cwd,text=True,stderr=subprocess.PIPE,timeout=90)

def api(path,method="GET",payload=None):
    cmd=["gh","api","--hostname","github.com","--method",method,path]
    if payload is not None:
        cmd+=["--input","-"]
        out=subprocess.run(cmd,input=json.dumps(payload),text=True,check=True,
                           capture_output=True,timeout=45).stdout
    else:
        out=call(cmd)
    return json.loads(out)

def excluded_writers(protection, app_slug):
    r=protection.get("restrictions") or {}
    return (r.get("users")==[] and r.get("teams")==[] and
            [a.get("slug") for a in (r.get("apps") or [])]==[app_slug] and
            (protection.get("enforce_admins") or {}).get("enabled") is True and
            (protection.get("allow_force_pushes") or {}).get("enabled") is False and
            (protection.get("allow_deletions") or {}).get("enabled") is False)

def pull_ok(pr,repo,branch,head,base):
    return (pr.get("state")=="open" and not pr.get("draft") and
            pr["head"]["sha"]==head and pr["base"]["sha"]==base and
            pr["base"]["ref"]==branch and
            pr["base"]["repo"]["full_name"].lower()==repo.lower())

def entry(cfg,pr,apply=False):
    repo,branch=cfg["repo"],cfg["branch"]
    num=pr["number"]
    require(type(num) is int and num>0,"invalid pull number")
    base=pr["base"]["sha"]
    head=pr["head"]["sha"]
    require(bool(SHA.fullmatch(base) and SHA.fullmatch(head)),"invalid pull revisions")
    if not pull_ok(pr,repo,branch,head,base):
        return dict(pr=num,verdict="skip",reason="draft or not an open proposal for target branch")
    orig=Path.cwd()
    try:
        os.chdir(Path(cfg["mirror"]).expanduser())
        require(call(["git","rev-parse","--is-bare-repository"]).strip()=="true",
                "use a dedicated bare Git repository")
        dest="refs/handoff/base"
        proposal=f"refs/handoff/pr-{num}"
        remote=f"https://github.com/{repo}.git"
        call(["git","-c","credential.helper=","-c","credential.helper=!gh auth git-credential",
              "fetch","--quiet","--no-tags","--no-recurse-submodules",remote,
              "+refs/heads/"+branch+":"+dest,f"+refs/pull/{num}/head:"+proposal])
        require(commit(dest)==base and commit(proposal)==head,"base or head moved; retry")
        if apply and pm.personal(cfg):
            require(call(["git","rev-list","--parents","-n","1",head]).split()==[head,base],
                    "personal mode requires one commit directly on the reviewed base")
        result=archive_git(base,head,cfg["active_tasks"])
    finally:
        os.chdir(orig)
    if not apply or result["verdict"]!="archive_candidate":
        return dict(pr=num,head=head,base=base,**result)
    # Authorization belongs to the overseer, not an author-provided field. The
    # per-PR routing receipt must be supplied by trusted automation or a reviewer.
    receipt=cfg.get("archive_receipts",{}).get(str(num),{})
    if not (receipt.get("eligible") is True and receipt.get("head")==head
            and receipt.get("base")==base and
            isinstance(receipt.get("milestone_review"),str) and receipt["milestone_review"].strip()):
        return dict(pr=num,head=head,base=base,verdict="hold",
                    reason="independent archive eligibility receipt missing or stale")
    if pm.personal(cfg):
        pm.check_policy(cfg,api)
        current=api(f"repos/{repo}/pulls/{num}")
        require(pull_ok(current,repo,branch,head,base),"proposal changed before status")
        pm.check_review(cfg,current,receipt,api)
        if not pm.has_status(cfg,head,api):
            pm.publish_status(repo,head,api)
    else:
        protection=api(f"repos/{repo}/branches/{branch}/protection")
        require(excluded_writers(protection,cfg["app_slug"]),
                "cannot prove exclusive app write boundary; refusing to merge")
    latest=api(f"repos/{repo}/pulls/{num}")
    require(pull_ok(latest,repo,branch,head,base) and latest.get("mergeable") is True,
            "GitHub revision changed or mergeability not confirmed")
    if pm.personal(cfg):
        require(latest.get("mergeable_state")=="clean","waiting for GitHub checks and reviews")
        pm.check_review(cfg,latest,receipt,api)
        pm.check_policy(cfg,api)
    merged=api(f"repos/{repo}/pulls/{num}/merge","PUT",{"sha":head,"merge_method":"merge",
         "commit_title":f"Archive research evidence (#{num})",
         "commit_message":"Archive only. No checkpoint or scientific verdict advanced."})
    require(merged.get("merged") is True,"GitHub did not confirm merge")
    return dict(pr=num,head=head,base=base,verdict="merged",sha=merged.get("sha"))

def scan(cfg,apply):
    repo,branch=cfg["repo"],cfg["branch"]
    if apply:
        require(cfg.get("allow_merge") is True and cfg.get("app_slug"),
                "live mode not provisioned")
        require(bool(os.environ.get("GH_TOKEN")),"supply dedicated GitHub App token to worker")
        require(isinstance(api("installation/repositories?per_page=1").get("repositories"),list),
                "credential is not verified as an installation credential")
        if pm.personal(cfg):
            pm.check_policy(cfg,api)
        else:
            require(excluded_writers(api(f"repos/{repo}/branches/{branch}/protection"),cfg["app_slug"]),
                "cannot prove exclusive app write boundary")
    for page in range(1,21):
        prs=api(f"repos/{repo}/pulls?state=open&base={branch}&sort=created&direction=asc&per_page=100&page={page}")
        for pr in prs:
            try:
                item=entry(cfg,pr,apply)
            except (Block,KeyError,TypeError,ValueError,OSError,subprocess.SubprocessError) as exc:
                item=dict(pr=pr.get("number"),verdict="hold",
                          reason=str(exc) if isinstance(exc,Block) else type(exc).__name__)
            print(json.dumps(item,sort_keys=True),flush=True)
            if item["verdict"]=="merged":
                # Reload current base before processing another merge.
                return
        if len(prs)<100:
            return
    print(json.dumps({"verdict":"hold","reason":"scan limit reached"}),flush=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--config",required=True,help="trusted local JSON, outside PR data")
    p.add_argument("--watch",type=int,metavar="SECONDS")
    mode=p.add_mutually_exclusive_group()
    mode.add_argument("--apply",action="store_true")
    mode.add_argument("--check-policy",action="store_true",
                      help="read-only personal branch protection check, no token or receipt validation")
    args=p.parse_args()
    try:
        cfg=read(args.config)
        require(bool(REPO.fullmatch(cfg["repo"]) and BRANCH.fullmatch(cfg["branch"])),
                "invalid repo or branch")
        require(args.watch is None or args.watch>=60,"poll at most once a minute")
        if args.check_policy:
            require(args.watch is None and pm.personal(cfg),"use personal-strict without --watch")
            pm.check_policy(cfg,api)
            print(json.dumps({"verdict":"policy_matches","repo":cfg["repo"]}))
            return 0
        mirror=Path(cfg["mirror"]).expanduser().resolve()
        with (mirror/"handoff-worker.lock").open("a") as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            while True:
                cfg=read(args.config)
                require(bool(REPO.fullmatch(cfg["repo"]) and BRANCH.fullmatch(cfg["branch"]) and
                        Path(cfg["mirror"]).expanduser().resolve()==mirror),"worker config changed")
                try:
                    scan(cfg,args.apply)
                except (Block,KeyError,ValueError,OSError,subprocess.SubprocessError) as exc:
                    print(json.dumps({"verdict":"hold","reason":str(exc) if isinstance(exc,Block)
                                      else type(exc).__name__}),flush=True)
                    if args.watch is None:
                        return 1
                if args.watch is None:
                    return 0
                time.sleep(args.watch)
    except (Block,KeyError,ValueError,OSError,subprocess.SubprocessError) as exc:
        print(json.dumps({"verdict":"hold","reason":str(exc) if isinstance(exc,Block)
                         else type(exc).__name__}),flush=True)
        return 1

if __name__=="__main__":
    sys.exit(main())
