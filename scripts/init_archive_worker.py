#!/usr/bin/env python3
"""Create a local, report-only worker workspace. Does not modify GitHub."""
import argparse
import json
import os
import subprocess
from pathlib import Path
from archive_worker import REPO, BRANCH

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("repo")
p.add_argument("directory")
p.add_argument("--branch",default="main")
p.add_argument("--issue",type=int,action="append",default=[])
a = p.parse_args()
if not REPO.fullmatch(a.repo) or not BRANCH.fullmatch(a.branch) or any(i<1 for i in a.issue):
    p.error("use owner/repo, a simple branch name, and positive issue numbers")
os.umask(0o077)
root=Path(a.directory).expanduser().resolve()
root.mkdir(mode=0o700,parents=True,exist_ok=False)
mirror=root/"objects.git"
subprocess.run(["git","init","--bare","--quiet",str(mirror)],check=True)
config={"repo":a.repo,"branch":a.branch,"mirror":str(mirror),"allow_merge":False,
        "active_tasks":{f"https://github.com/{a.repo}/issues/{i}":{"active":True}
                        for i in a.issue},"archive_receipts":{}}
path=root/"config.json"
with path.open("x") as f:
    json.dump(config,f,indent=2)
    f.write("\n")
print(path)
