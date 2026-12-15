import copy
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import archive_worker as w

class Personal(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.git = lambda *args: subprocess.check_output(
            ["git","-C",tmp.name,*args], text=True).strip()
        self.git("init","-q","--bare")
        tree = self.git("hash-object","-w","-t","tree","/dev/null")
        self.new = lambda *parents: self.git("-c","user.name=test","-c","user.email=test@example.org",
                                            "commit-tree",tree,"-m","fixture",*parents)
        self.base = self.new()
        self.head = self.new("-p",self.base)
        self.repo = "owner/project"
        self.receipt = dict(eligible=True,head=self.head,base=self.base,review_id=20,
                            reviewer_id=3,repo=self.repo,branch="main",pr=1,milestone_review="Replay checked")
        self.cfg = dict(repo=self.repo,branch="main",mirror=tmp.name,active_tasks={},
                        merge_policy="personal-strict",app_id=9,app_slug="verifier",trusted_reviewer_ids=[3],
                        archive_receipts={"1":self.receipt})
        self.pr = dict(number=1,state="open",draft=False,mergeable=True,mergeable_state="blocked",
                       user={"id":2},head=dict(sha=self.head,repo=dict(full_name=self.repo)),
                       base=dict(ref="main",sha=self.base,repo=dict(full_name=self.repo)))
        self.policy = dict(enforce_admins=dict(enabled=True),allow_force_pushes=dict(enabled=False),
                           allow_deletions=dict(enabled=False),required_status_checks=dict(strict=True,
                           checks=[dict(context=w.pm.CONTEXT,app_id=9)]),required_pull_request_reviews=dict(
                           required_approving_review_count=1,dismiss_stale_reviews=True))
        self.reviews = [dict(id=20,user=dict(id=3),state="APPROVED",commit_id=self.head)]
        self.writes = []
        real = w.call
        def fetch(args):
            if "fetch" in args:
                self.git("update-ref","refs/handoff/base",self.base)
                self.git("update-ref","refs/handoff/pr-1",self.pr["head"]["sha"])
                return ""
            return real(args)
        for name,fn in [("call",fetch),("api",self.api),("archive_git",lambda *args:dict(verdict="archive_candidate"))]:
            m=patch.object(w,name,fn)
            m.start()
            self.addCleanup(m.stop)

    def api(self,path,method="GET",payload=None):
        if method!="GET":
            self.writes.append((method,path,payload))
        if path.endswith("/branches/main"): return dict(protected=True)
        if "/statuses?" in path: return []
        if path.endswith("/protection"): return self.policy
        if "/reviews?" in path: return self.reviews
        if path.endswith("/pulls/1"): return copy.deepcopy(self.pr)
        if path.endswith("/statuses/"+self.head):
            self.pr["mergeable_state"]="clean"
            return payload
        if path.endswith("/merge"): return dict(merged=True,sha="3"*40)
        if path=="repos/"+self.repo:
            return dict(owner=dict(type="User"),default_branch="main",full_name=self.repo,allow_merge_commit=True)
        raise AssertionError(path)

    def run_entry(self):
        return w.entry(self.cfg,copy.deepcopy(self.pr),True)

    def test_pinned(self):
        self.assertEqual(self.run_entry()["verdict"],"merged")
        self.assertEqual([x[0] for x in self.writes],["POST","PUT"])
        self.assertEqual(self.writes[-1][2]["sha"],self.head)

    def test_review(self):
        for change in [dict(state="DISMISSED"),dict(commit_id=self.base),dict(state="CHANGES_REQUESTED")]:
            self.reviews.append(dict(self.reviews[0],**change))
            with self.assertRaises(w.Block): self.run_entry()
            self.reviews.pop()
        self.pr["user"]["id"]=3
        with self.assertRaises(w.Block): self.run_entry()
        self.assertFalse(self.writes)

    def test_multiple_commits(self):
        self.receipt["head"]=self.pr["head"]["sha"]=self.new("-p",self.head)
        with self.assertRaisesRegex(w.Block,"one commit"): self.run_entry()
        self.assertFalse(self.writes)

    def test_policy(self):
        for key in self.policy:
            with self.subTest(key=key):
                saved=self.policy[key]
                self.policy[key]={}
                with self.assertRaises(w.Block): self.run_entry()
                self.policy[key]=saved
        self.cfg["app_id"]=11
        with self.assertRaises(w.Block): self.run_entry()
        self.assertFalse(self.writes)

    def test_moving_base(self):
        def race(*args): self.pr["base"]["sha"]="a"*40
        with patch.object(w.pm,"publish_status",race):
            with self.assertRaises(w.Block): self.run_entry()
        self.assertFalse(self.writes)

    def test_pending_checks(self):
        with patch.object(w.pm,"publish_status"):
            with self.assertRaises(w.Block): self.run_entry()
        self.assertFalse(self.writes)

    def test_no_duplicate_status(self):
        cfg=dict(repo=self.repo,app_slug="verifier")
        self.assertTrue(w.pm.has_status(cfg,self.head,lambda path:[
            dict(context=w.pm.CONTEXT,state="success",creator=dict(login="verifier[bot]"))]))

    def test_untrusted_receipt(self):
        self.receipt["reviewer_id"]=99
        with self.assertRaises(w.Block): self.run_entry()
        self.assertFalse(self.writes)
