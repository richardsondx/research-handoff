#!/usr/bin/env python3
"""Plan or initialize local Research Handoff scaffolding without overwriting files."""
import argparse
import json
from pathlib import Path

TEMPLATES=Path(__file__).resolve().parents[1]/"templates"
CONTRIBUTION={
    "public": "Contributions are welcome. Pick an open research issue, check related PRs, "
              "then open a focused PR from your fork or an authorized branch. "
              "See [Contributing](CONTRIBUTING.md).",
    "private": "If you already have access, pick an open research issue, check related PRs, "
               "and submit on your own branch or the maintainer's private intake. "
               "See [Contributing](CONTRIBUTING.md). This is not a public invitation.",
}

def initialize(root,title,goal,visibility,apply=False):
    root=Path(root).expanduser().resolve()
    visibility_line=("Publication is limited to material already cleared for public sharing."
                     if visibility=="public" else
                     "Private research workspace. Do not publish notes or grant access without authorization.")
    spec={
        "README.md": f"# {title}\n\n{goal}\n\n{visibility_line}\n\n"
                     "Start at [the current checkpoint](STATE.md).\n\n"
                     "## Contribute\n\n"+CONTRIBUTION[visibility]+"\n",
        "AGENTS.md": (TEMPLATES/"AGENTS.md").read_text(),
        "STATE.md": (TEMPLATES/"STATE.md").read_text().replace(
                    "- Exact research goal and verdict criterion:",
                    f"- Research goal: {goal}\n- Verdict criterion: not yet set."),
        "CONTRIBUTING.md": (TEMPLATES/"CONTRIBUTING.md").read_text(),
        "references.md": "# References\n\nPin sources and inputs by revision or checksum.\n",
    }
    if root.exists() and not root.is_dir():
        raise ValueError("target must be a directory")
    report={"directory":str(root),"visibility_intent":visibility,"created":[],
            "planned":[],"preserved":[],"manual":[],
            "remote_configured":False,"auto_merge_configured":False}
    if apply: root.mkdir(parents=True,exist_ok=True)
    for name,data in spec.items():
        path=root/name
        if path.exists() or path.is_symlink():
            report["preserved"].append(name)
            continue
        if not apply:
            report["planned"].append(name)
            continue
        try:
            with path.open("x",encoding="utf-8") as f: f.write(data)
        except FileExistsError:
            report["preserved"].append(name)
        else:
            report["created"].append(name)
    if "README.md" in report["preserved"]:
        report["manual"].append("Add the Contribute link to the existing README without replacing it.")
    if "AGENTS.md" in report["preserved"]:
        report["manual"].append("Integrate Research Handoff rules into the existing AGENTS.md without replacing them.")
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory")
    p.add_argument("--name",required=True)
    p.add_argument("--goal",required=True)
    p.add_argument("--visibility",choices=CONTRIBUTION,default="private")
    p.add_argument("--apply",action="store_true")
    a=p.parse_args()
    if not a.name.strip() or not a.goal.strip():
        p.error("name and goal must not be empty")
    print(json.dumps(initialize(a.directory,a.name,a.goal,a.visibility,a.apply),indent=2))

if __name__=="__main__":
    main()
