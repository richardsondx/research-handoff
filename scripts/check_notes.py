#!/usr/bin/env python3
"""Check append-only notes against an explicit trusted base commit."""
import subprocess
import sys

if len(sys.argv) not in (2, 3):
    sys.exit("usage: check_notes.py BASE [HEAD]")
base, head = sys.argv[1], sys.argv[2] if len(sys.argv) == 3 else "HEAD"
def resolve(ref):
    return subprocess.check_output(
        ["git", "rev-parse", "--verify", "--end-of-options", ref + "^{commit}"],
        text=True,
    ).strip()
base, head = resolve(base), resolve(head)
if subprocess.run(["git", "merge-base", "--is-ancestor", base, head]).returncode:
    sys.exit("Stale proposal: rebase onto the supplied base before review.")
raw = subprocess.check_output(
    ["git", "diff", "--no-renames", "--name-status", "-z", base, head, "--", "notes/"]
).split(b"\0")
blocked = [path for status, path in zip(raw[::2], raw[1::2]) if status != b"A"]
if blocked:
    for path in blocked:
        print("Existing note changed: " + repr(path), file=sys.stderr)
    sys.exit(1)
print("Append-only check passed.")
