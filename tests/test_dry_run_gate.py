import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

GATE=Path(__file__).resolve().parents[1]/"scripts"/"dry_run_gate.py"
TASK="https://github.com/example/research/issues/1"

class Gate(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir=Path(self.tmp.name)
        self.git("init","-q","-b","main")
        self.git("config","user.name","Fixture")
        self.git("config","user.email","fixture@example.invalid")
        self.write("notes/old/NOTE.md","archived")
        self.write("STATE.md","trusted")
        self.write("scripts/dry_run_gate.py","trusted")
        self.git("add",".")
        self.git("commit","-qm","base")
        self.base=self.git("rev-parse","HEAD").strip()
        self.git("switch","-qc","contribution")
        self.tasks=self.jsonfile("tasks.json",{TASK:{"active":True}})

    def git(self,*args):
        return subprocess.check_output(["git",*args],cwd=self.dir,text=True,stderr=subprocess.PIPE)

    def write(self,path,text):
        p=self.dir/path
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text(text)
        return p

    def jsonfile(self,name,value):
        return str(self.write(name,json.dumps(value)))

    def note(self,d="fresh",**overrides):
        self.write(f"notes/{d}/NOTE.md","Summary")
        data={"task":TASK,"claim":"the bound passed","decision":"choose the next test",
              "scope":"one finite grid","inputs":{"baseline":self.base}}
        self.write(f"notes/{d}/result.json",'{"result": "exact"}')
        data["milestone"]={"kind":"checked_finding","baseline":"prior unresolved result",
            "new_result":"exact finite bound","decision_delta":"retire numerical-only branch",
            "evidence":"result.json","replay":"python check.py"}
        data.update(overrides)
        self.jsonfile(f"notes/{d}/claim.json",data)

    def run_gate(self,*args):
        p=subprocess.run([sys.executable,str(GATE),*args],cwd=self.dir,capture_output=True,text=True)
        return p.returncode,json.loads(p.stdout)

    def archive(self):
        self.git("add","--","notes","scripts","STATE.md")
        self.git("commit","-qm","proposal")
        head=self.git("rev-parse","HEAD").strip()
        return self.run_gate("archive","--base",self.base,"--head",head,"--base-ref","main","--tasks",self.tasks)

    def test_clean(self):
        self.note()
        self.assertEqual(self.archive()[1]["verdict"],"archive_candidate")

    def test_missing_milestone(self):
        self.note()
        p=self.dir/"notes/fresh/claim.json"
        d=json.loads(p.read_text()); del d["milestone"]; p.write_text(json.dumps(d))
        self.assertEqual(self.archive()[1]["verdict"],"hold")

    def test_routine_restatement(self):
        self.note()
        p=self.dir/"notes/fresh/claim.json"
        d=json.loads(p.read_text()); d["milestone"]["new_result"]=d["milestone"]["baseline"]
        p.write_text(json.dumps(d))
        self.assertEqual(self.archive()[0],1)

    def test_missing_evidence(self):
        self.note()
        (self.dir/"notes/fresh/result.json").unlink()
        self.assertEqual(self.archive()[0],1)

    def test_state_edit(self):
        self.note()
        self.write("STATE.md","self promoted")
        self.assertEqual(self.archive()[0],1)

    def test_checker_edit(self):
        self.note()
        self.write("scripts/dry_run_gate.py","not trusted")
        self.assertEqual(self.archive()[0],1)

    def test_receipt_path_forbidden(self):
        self.write("notes/fresh/NOTE.md","test")
        self.write("receipts/fake.json","{}")
        self.git("add","receipts")
        self.assertEqual(self.archive()[0],1)

    def test_self_declared_verification(self):
        self.note(status="verified")
        self.assertEqual(self.archive()[0],1)

    def test_orphan_artifact(self):
        self.write("notes/fresh/file.txt","artifact")
        self.assertEqual(self.archive()[1]["verdict"],"hold")

    def test_unknown_task(self):
        self.note(task="unknown")
        self.assertEqual(self.archive()[1]["verdict"],"hold")

    def test_existing_directory(self):
        self.write("notes/old/new.txt","new but late")
        self.assertEqual(self.archive()[0],1)

    def test_symlink(self):
        self.note()
        os.symlink("../old/NOTE.md",self.dir/"notes/fresh/link")
        self.assertEqual(self.archive()[0],1)

    def test_base_moves(self):
        self.note()
        self.git("update-ref","refs/heads/main",self.base)
        # An empty commit on main changes only the base identity.
        self.git("switch","main")
        self.git("commit","--allow-empty","-qm","advance")
        self.git("switch","contribution")
        self.assertIn("base ref moved",self.archive()[1]["reason"])

    def test_receipts_scope_and_selective_invalidation(self):
        row={"author":"agent","reviewer":"verifier","verdict":"pass","claim_sha256":"a"*64,
             "scope":"finite control","method":"blinded replay","evidence":"run-1"}
        reg=self.jsonfile("r.json",{"x":dict(row,inputs={"x":"1"*64}),
                     "y":dict(row,inputs={"y":"2"*64}),
                     "z":dict(row,reviewer="agent",inputs={"y":"2"*64})})
        cur=self.jsonfile("c.json",{"x":"3"*64,"y":"2"*64,**{"claim:"+i:"a"*64 for i in "xyz"}})
        identities=self.jsonfile("i.json",["verifier","agent"])
        rc,result=self.run_gate("receipts","--registry",reg,"--current-inputs",cur,
                                "--trusted-reviewers",identities)
        self.assertEqual(rc,2)
        self.assertEqual(result["claims"]["x"]["status"],"stale_for_current_inputs")
        self.assertEqual(result["claims"]["x"]["affected_inputs"],["x"])
        self.assertEqual(result["claims"]["y"]["status"],"reusable_in_recorded_scope")
        self.assertEqual(result["claims"]["z"]["status"],"untrusted_receipt")

if __name__=="__main__":
    unittest.main()
