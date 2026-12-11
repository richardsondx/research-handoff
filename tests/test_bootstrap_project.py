import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT=Path(__file__).resolve().parents[1]/"scripts"/"bootstrap_project.py"

class Setup(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)/"project"

    def run_setup(self,*args):
        out=subprocess.check_output([sys.executable,str(SCRIPT),str(self.root),
            "--name","Example Research","--goal","Reproduce the baseline",*args],text=True)
        return json.loads(out)

    def test_plan_does_not_write(self):
        report=self.run_setup()
        self.assertFalse(self.root.exists())
        self.assertIn("README.md",report["planned"])

    def test_private_default(self):
        report=self.run_setup("--apply")
        self.assertIn("This is not a public invitation",(self.root/"README.md").read_text())
        self.assertFalse(report["remote_configured"])
        self.assertFalse(report["auto_merge_configured"])

    def test_public_contribution_path(self):
        self.run_setup("--apply","--visibility","public")
        self.assertIn("Contributions are welcome",(self.root/"README.md").read_text())
        self.assertIn("public fork",(self.root/"CONTRIBUTING.md").read_text())
        self.assertIn("Reproduce the baseline",(self.root/"STATE.md").read_text())

    def test_existing_docs_are_preserved(self):
        self.root.mkdir()
        for name in ("README.md","AGENTS.md"):
            (self.root/name).write_text("original")
        report=self.run_setup("--apply")
        self.assertEqual(set(report["preserved"]),{"README.md","AGENTS.md"})
        self.assertTrue(all((self.root/n).read_text()=="original" for n in report["preserved"]))

if __name__=="__main__": unittest.main()
