import json,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks/decision-index"))
from modules.when2call.structured_argument import propose
from modules.evidence import Evidence

class StructuredTest(unittest.TestCase):
    def test_nested_fields(self):
        q="Update report with metadata: category=finance, priority=3."
        tool={"name":"update_report","description":"Update report","parameters":{"type":"object","properties":{"metadata":{"type":"dict","properties":{"category":{"type":"string"},"priority":{"type":"integer"}},"required":["category","priority"]}},"required":["metadata"]}}
        c=(json.dumps({"name":"update_report","arguments":{"metadata":{"category":"finance","priority":3}}}),"Cannot update.","Which category?","Already done.")
        mats=[{"本文":json.dumps(tool)}]
        p=propose(q,c,mats,"choice")
        self.assertIsNotNone(p)
        self.assertEqual(propose(q,c[::-1],mats,"choice"),Evidence(3,p.rule,p.facts))
        self.assertIsNone(propose(q.replace("priority=3","priority=4"),c,mats,"choice"))
        self.assertIsNone(propose(q.replace("priority=3","3"),c,mats,"choice"))
