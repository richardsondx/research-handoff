import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import archive_worker as w

BASE="1"*40
HEAD="2"*40
P={"restrictions":{"users":[],"teams":[],"apps":[{"slug":"verifier"}]},
   "enforce_admins":{"enabled":True},"allow_force_pushes":{"enabled":False},
   "allow_deletions":{"enabled":False}}
PR={"number":1,"state":"open","draft":False,"mergeable":True,"head":{"sha":HEAD},
    "base":{"sha":BASE,"ref":"main","repo":{"full_name":"person/project"}}}

class WorkerTests(unittest.TestCase):
    def setUp(self):
        self.cfg={"repo":"person/project","branch":"main","mirror":".","app_slug":"verifier",
                  "active_tasks":{},"archive_receipts":{"1":{"head":HEAD,"base":BASE,"eligible":True,"milestone_review":"Independently replayed a route-closing witness"}}}
        for name,response in (("call","true"),("commit",None),("archive_git",{"verdict":"archive_candidate"})):
            m=patch.object(w,name,return_value=response)
            mocked=m.start()
            if name=="commit":
                mocked.side_effect=[BASE,HEAD]
            self.addCleanup(m.stop)

    def test_report_does_not_write(self):
        with patch.object(w,"api") as api:
            self.assertEqual(w.entry(self.cfg,PR)["verdict"],"archive_candidate")
            api.assert_not_called()

    def test_missing_receipt_holds(self):
        self.cfg["archive_receipts"]={}
        with patch.object(w,"api") as api:
            self.assertEqual(w.entry(self.cfg,PR,True)["verdict"],"hold")
            api.assert_not_called()

    def test_unverified_boundary_blocks(self):
        with patch.object(w,"api",return_value={}) as api:
            with self.assertRaises(w.Block): w.entry(self.cfg,PR,True)
            self.assertEqual(api.call_count,1)

    def test_stale_head_blocks(self):
        newer=dict(PR,head={"sha":"3"*40})
        with patch.object(w,"api",side_effect=[P,newer]) as api:
            with self.assertRaises(w.Block): w.entry(self.cfg,PR,True)
            self.assertEqual(api.call_count,2)

    def test_checked_proposal_merges_with_expected_head(self):
        with patch.object(w,"api",side_effect=[P,PR,{"merged":True,"sha":"4"*40}]) as api:
            self.assertEqual(w.entry(self.cfg,PR,True)["verdict"],"merged")
            args=api.call_args.args
            self.assertEqual(args[1],"PUT")
            self.assertEqual(args[2]["sha"],HEAD)

if __name__=="__main__": unittest.main()
