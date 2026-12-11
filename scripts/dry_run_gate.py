#!/usr/bin/env python3
"""Read-only Research Handoff gate. No GitHub writes, no PR code execution."""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

class Block(ValueError):
    pass

NOTE = re.compile(r"notes/([a-z0-9][a-z0-9-]{0,79})/([a-zA-Z0-9_.\-/]+)\Z")
SHA = re.compile(r"[0-9a-f]{40}|[0-9a-f]{64}")
LIMIT = 256 * 1024

def require(ok, message):
    if not ok:
        raise Block(message)

def git(*argv):
    return subprocess.check_output(["git", *argv], stderr=subprocess.PIPE)

def commit(ref):
    return git("rev-parse", "--verify", "--end-of-options", ref+"^{commit}").decode().strip()

def pairs(rows):
    obj = {}
    for k,v in rows:
        require(k not in obj, "duplicate JSON key")
        obj[k] = v
    return obj

def parse(raw):
    require(len(raw)<=LIMIT, "metadata too large")
    return json.loads(raw, object_pairs_hook=pairs)

def read(path):
    with Path(path).open("rb") as f:
        return parse(f.read(LIMIT+1))

def nonempty(x):
    return isinstance(x,str) and bool(x.strip())

def checked_diff(base, head):
    require(subprocess.run(["git","merge-base","--is-ancestor",base,head],
                           capture_output=True).returncode==0, "stale base or Git error")
    raw=git("diff","--no-ext-diff","--no-textconv","--raw","--no-abbrev","--no-renames",
            "-z",base,head,"--").split(b"\x00")
    rows=[]
    for header,path in zip(raw[::2],raw[1::2]):
        oldmode,newmode,oldblob,newblob,status=header.decode().split()
        rows.append({"path":path.decode("ascii"),"status":status,"mode":newmode})
    return rows

def blob(head,path):
    ref=head+":"+path
    require(int(git("cat-file","-s",ref))<=LIMIT, "metadata too large")
    return git("cat-file","blob",ref)

def archive(changes, manifests, active):
    """Check all changed paths before reading author-controlled manifests."""
    require(isinstance(active,dict),"trusted task map required")
    require(bool(changes), "empty proposal")
    groups={}
    for change in changes:
        path=change["path"]
        m=NOTE.fullmatch(path)
        require(m and all(s and not s.startswith(".") for s in m[2].split("/")),
                "path outside a permitted note: "+repr(path))
        require(change["status"]=="A" and change["mode"]=="100644",
                "only new ordinary files may enter archive: "+repr(path))
        groups.setdefault(m[1],set()).add(m[2])
    reasons=[]
    for ident, files in groups.items():
        prefix="notes/"+ident+"/"
        # All files in a submitted note must be new; the Git adapter also checks
        # the directory did not already exist on base.
        missing={"NOTE.md","claim.json"}-files
        if missing:
            reasons.append(ident+": missing "+", ".join(sorted(missing)))
            continue
        note=manifests(prefix+"claim.json")
        keys={"task","claim","decision","scope","inputs"}
        if isinstance(note,dict) and "milestone" not in note:
            reasons.append(ident+": no decision-changing milestone declared")
            continue
        keys.add("milestone")
        require(isinstance(note,dict) and set(note)==keys,
                ident+": claim.json must have exactly "+", ".join(sorted(keys)))
        require(all(nonempty(note[k]) for k in keys-{"inputs","milestone"}), ident+": empty claim field")
        milestone=note["milestone"]
        fields={"kind","baseline","new_result","decision_delta","evidence","replay"}
        require(isinstance(milestone,dict) and set(milestone)==fields and
                all(nonempty(milestone[k]) for k in fields),
                ident+": incomplete milestone")
        require(milestone["kind"] in {"checked_finding","route_retired","instrument_unblocks"},
                ident+": choose a supported milestone kind")
        require(milestone["evidence"] in files-{"NOTE.md","claim.json"},
                ident+": milestone evidence must be a new artifact in this note")
        require(milestone["new_result"].strip().casefold()!=milestone["baseline"].strip().casefold(),
                ident+": declared result repeats the baseline")
        inputs=note["inputs"]
        require(isinstance(inputs,dict) and inputs and all(nonempty(k) and
                isinstance(v,str) and SHA.fullmatch(v) for k,v in inputs.items()),
                ident+": inputs must pin named objects to full Git IDs or SHA-256")
        task=active.get(note["task"])
        if not isinstance(task,dict) or task.get("active") is not True:
            reasons.append(ident+": task is not confirmed active by coordinator")
    return {"verdict":"hold" if reasons else "archive_candidate",
            "notes":sorted(groups),"reasons":reasons,
            "limits":"Structural and milestone-declaration checks only. Novelty, relevance, secrets, and scientific truth are not certified."}

def archive_git(base, head, active):
    changes=checked_diff(base,head)
    checked={}
    def manifest(path):
        if path not in checked:
            checked[path]=parse(blob(head,path))
        return checked[path]
    # Detect additions into a previously merged directory, even if all files are new.
    prefixes=set()
    for row in changes:
        match=NOTE.fullmatch(row["path"])
        if match:
            prefixes.add("notes/"+match[1]+"/")
    for prefix in prefixes:
        require(not git("ls-tree", "-r", "-z", base, "--", prefix),
                "note directory already exists on base: "+prefix)
    return archive(changes,manifest,active)

def receipt_status(registry, current, trusted_reviewers):
    """Review a trusted coordinator export; this does not authenticate its signer."""
    require(isinstance(registry,dict) and isinstance(current,dict), "invalid trusted export")
    require(isinstance(trusted_reviewers,list) and all(nonempty(r) for r in trusted_reviewers),
            "reviewer identities must come from trusted configuration")
    output={}
    for cid, row in registry.items():
        require(nonempty(cid) and isinstance(row,dict), "invalid receipt")
        pins=row["inputs"]
        require(isinstance(pins,dict) and pins and all(nonempty(k) and
                isinstance(v,str) and SHA.fullmatch(v) for k,v in pins.items()),
                "receipt needs pinned inputs")
        require(all(nonempty(row[k]) for k in ("author","reviewer","scope","method","evidence"))
                and isinstance(row["claim_sha256"],str)
                and re.fullmatch(r"[0-9a-f]{64}",row["claim_sha256"]), "incomplete receipt")
        changed=sorted(k for k,v in pins.items() if current.get(k)!=v)
        if current.get("claim:"+cid)!=row["claim_sha256"]:
            changed.append("claim:"+cid)
        if row["reviewer"]==row["author"] or row["reviewer"] not in trusted_reviewers:
            status="untrusted_receipt"
        elif row["verdict"]!="pass":
            status="not_verified"
        elif changed:
            status="stale_for_current_inputs"
        else:
            status="reusable_in_recorded_scope"
        output[cid]={"status":status,"affected_inputs":changed,"scope":row["scope"]}
    return {"claims":output,"limits":"Caller must authenticate registry, current inputs, and reviewer identities; claim dependencies must be listed explicitly."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="cmd", required=True)
    a=sub.add_parser("archive")
    a.add_argument("--base",required=True,help="expected full base commit")
    a.add_argument("--head",required=True,help="expected full proposal commit")
    a.add_argument("--base-ref",required=True,help="locally fetched trusted base ref")
    a.add_argument("--tasks",required=True,help="trusted coordinator JSON outside proposal")
    r=sub.add_parser("receipts")
    for arg in ("registry","current-inputs","trusted-reviewers"):
        r.add_argument("--"+arg,required=True)
    args=p.parse_args()
    try:
        if args.cmd=="archive":
            require(SHA.fullmatch(args.base) and SHA.fullmatch(args.head)
                    and commit(args.base)==args.base and commit(args.head)==args.head,
                    "use full, resolved commit IDs")
            require(commit(args.base_ref)==args.base,"base ref moved; refresh and recheck")
            result=archive_git(args.base,args.head,read(args.tasks))
            require(commit(args.base_ref)==args.base,"base ref moved during check")
            rc=0 if result["verdict"]=="archive_candidate" else 2
        else:
            result=receipt_status(read(args.registry),read(args.current_inputs),
                                  read(args.trusted_reviewers))
            rc=0 if all(x["status"]=="reusable_in_recorded_scope"
                        for x in result["claims"].values()) else 2
    except (ValueError, OSError, subprocess.CalledProcessError, KeyError, TypeError) as exc:
        result={"verdict":"reject","reason":str(exc)}
        rc=1
    print(json.dumps(result,sort_keys=True))
    return rc

if __name__=="__main__":
    sys.exit(main())
