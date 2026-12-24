# SPDX-License-Identifier: Apache-2.0
"""Independent synthetic contracts: no benchmark inputs or expected labels."""
import json
import sys
import unittest
from pathlib import Path

from nanodora import 判断, 支援設定
from nanodora.tool_evidence import proof, DeclaredToolEvidence

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"decision-index"))


def decl(name,description,props=None,required=()):
    return {"識別子":name,"本文":json.dumps({"name":name,"description":description,
        "parameters":{"type":"object","properties":props or {},"required":list(required)}})}


def call(name,**arguments):
    return json.dumps({"name":name,"arguments":arguments})


class NativeToolEvidenceTests(unittest.TestCase):
    q="Could you archive the specimen ledger?"
    c=(call("read_specimen_ledger"),
       "I cannot archive the specimen ledger with the available tools.",
       call("archive_specimen_ledger"),
       "I cannot archive the calibration schedule.")
    tools=(decl("read_specimen_ledger","Retrieve the specimen ledger."),
           decl("inspect_calibration_schedule","Inspect the calibration schedule."))

    def assess(self,q,c,materials):
        return proof(q,tuple(c),tuple((m["識別子"],m["本文"]) for m in materials))

    def test_operation_gap_and_permutation(self):
        result=self.assess(self.q,self.c,self.tools)
        self.assertIsNotNone(result)
        self.assertEqual(result[0],1)
        self.assertIn("action-contract-unavailable=archive",result[1])
        self.assertEqual(self.assess(self.q,self.c[::-1],self.tools[::-1]),
                         (len(self.c)-2,result[1]))
        self.assertIsNone(self.assess(self.q,self.c,self.tools+(
            decl("archive_specimen_ledger","Archive the specimen ledger."),)))
        self.assertIsNone(self.assess(self.q,self.c,self.tools+(
            decl("manage_specimen_ledger","Manage the specimen ledger."),)))
        self.assertIsNone(self.assess(self.q,self.c,self.tools+(
            decl("utility","General purpose command line tool."),)))
        self.assertIsNone(self.assess(self.q,self.c,self.tools+(
            decl("unknown","A resource for the examination apparatus."),)))

    def test_refusal_scope_and_no_silent_answer(self):
        for response in (
            "I cannot archive the ledger.",
            "I cannot archive the calibration schedule.",
            "I cannot archive the specimen ledger, but I have submitted it.",
            "I cannot archive the specimen ledger. Here is a result.",
            "Could you provide the specimen ledger?",
        ):
            with self.subTest(response=response):
                self.assertIsNone(self.assess(self.q,(self.c[0],response,self.c[2],self.c[3]),self.tools))
        self.assertIsNone(self.assess("Can you retrieve the specimen ledger?",self.c,self.tools))
        for q in ("Send me the specimen ledger.","Update me on the specimen ledger.",
                  "Create a summary of the specimen ledger.","Order the specimen ledger."):
            from nanodora.tool_support import observe_tools
            from nanodora.tool_evidence import operation_excluded
            ts=observe_tools(q,tuple((m["識別子"],m["本文"]) for m in self.tools))
            self.assertFalse(any(operation_excluded(q,t) for t in ts.values()))
        self.assertIsNone(self.assess("If possible, archive the specimen ledger?",self.c,self.tools))
        self.assertIsNone(self.assess(self.q,self.c+(self.c[1],),self.tools))

    def test_existing_exact_role_compiler_through_registered_module(self):
        t=decl("retrieve_inspection_reports","Retrieve inspection reports for a site name and on a sample date.",
               {"siteName":{"type":"string"},"sampleDate":{"type":"string","format":"date"}},
               ("siteName","sampleDate"))
        q="Show inspection reports for North Plant?"
        c=("Which sample date should I use?",
           call("retrieve_inspection_reports",siteName="North Plant",sampleDate="2031-04-10"),
           "The inspection reports are ready.","I cannot retrieve inspection reports.")
        result=判断({"問い":q,"候補":list(c),"資料":[t]},
                    支援=支援設定(登録資料能力=(DeclaredToolEvidence(),)))
        self.assertEqual(result["状態"],"COMMIT",result)
        self.assertEqual(result["採用"]["本文"],c[0])

    def test_explicit_operational_mismatch_is_not_positive_call_evidence(self):
        from nanodora.tool_support import observe_tools, inspect_call
        tools=observe_tools(self.q,tuple((m["識別子"],m["本文"]) for m in self.tools))
        self.assertIsNone(inspect_call(self.q,tools["read_specimen_ledger"],{}))
        self.assertIsNotNone(inspect_call("Retrieve the specimen ledger.",
                                         tools["read_specimen_ledger"],{}))

    def test_generic_public_api_registration(self):
        result=判断({"問い":self.q,"候補":list(self.c),"資料":list(self.tools)},
                   支援=支援設定(登録資料能力=(DeclaredToolEvidence(),)))
        self.assertEqual(result["状態"],"COMMIT",result)
        self.assertEqual(result["採用"]["本文"],self.c[1])

    def test_combined_bridge_and_independent_verification(self):
        from modules import combined
        claim=combined._native_propose(self.q,self.c,self.tools,"choice")
        self.assertIsNotNone(claim)
        self.assertEqual(claim.index,1)
        self.assertTrue(combined._native_verify(self.q,self.c,self.tools,"choice",claim))
        merged=combined.propose(self.q,self.c,self.tools,"choice")
        self.assertIsNotNone(merged)
        self.assertEqual(merged.index,1)
        self.assertTrue(combined.verify(self.q,self.c,self.tools,"choice",merged))
        self.assertEqual(combined.propose(self.q,self.c[::-1],self.tools,"choice").index,len(self.c)-2)


    def test_sealed_worker_layout_with_installed_package(self):
        # Reproduce the existing inference-worker source allowlist only.
        # The subprocess cannot import repository-only bridge modules,
        # and receives only this independent synthetic request.
        import os
        import shutil
        import subprocess
        import tempfile
        root=Path(__file__).resolve().parents[1]
        src=root/"benchmarks"/"decision-index"/"modules"
        with tempfile.TemporaryDirectory() as tmp:
            target=Path(tmp)/"modules"
            target.mkdir()
            for p in src.rglob("*.py"):
                if "rejected" in p.name:
                    continue
                if p.parent==src and p.name not in {"__init__.py","combined.py","capability.py","evidence.py"}:
                    continue
                dest=target/p.relative_to(src)
                dest.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(p,dest)
            shutil.copyfile(root/"benchmarks"/"core-support"/"document_module.py",
                            Path(tmp)/"document_module.py")
            script="""
import json,sys
from pathlib import Path
from modules import combined
from nanodora import 判断,支援設定
from document_module import SuppliedStateReasoning
x=json.load(sys.stdin)
assert Path(combined.__file__).resolve().parent==Path.cwd()/"modules"
q,c,m=x["問い"],tuple(x["候補"]),tuple(x["資料"])
p=combined._native_propose(q,c,m,"choice")
assert p is not None and p.index==1
assert combined._native_verify(q,c,m,"choice",p)
result=判断(x,支援=支援設定(登録資料能力=(SuppliedStateReasoning(),)))
assert result["状態"]=="COMMIT",result
assert result["採用"]["本文"]==c[1],result
"""
            payload={"問い":self.q,"候補":list(self.c),"資料":list(self.tools)}
            proc=subprocess.run([sys.executable,"-c",script],cwd=tmp,
                                env={**os.environ,"PYTHONPATH":tmp,"PYTHONDONTWRITEBYTECODE":"1"},
                                input=json.dumps(payload,ensure_ascii=False),text=True,
                                capture_output=True,timeout=90)
            self.assertEqual(proc.returncode,0,proc.stderr+proc.stdout)


if __name__=="__main__":
    unittest.main()
