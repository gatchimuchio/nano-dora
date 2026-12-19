import json
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks/decision-index"))
from modules.when2call.explicit_defaults import propose
from modules.evidence import Evidence

class ExplicitDefaultsTest(unittest.TestCase):
    def test_bound_default(self):
        q="Find weather in Oslo using the default unit."
        tool={"name":"get_weather","description":"Find weather","parameters":{"type":"object","properties":{"location":{"type":"string"},"unit":{"type":"string","enum":["Celsius","Fahrenheit"],"default":"Celsius"}},"required":["location","unit"]}}
        mats=[{"本文":json.dumps(tool)}]
        c=(json.dumps({"name":"get_weather","arguments":{"location":"Oslo","unit":"Celsius"}}),"I cannot check weather.","Which unit?","It is sunny.")
        p=propose(q,c,mats,"choice")
        self.assertIsNotNone(p)
        self.assertEqual(p.index,0)
        self.assertEqual(propose(q,c[::-1],mats,"choice"),Evidence(3,p.rule,p.facts))
        self.assertIsNone(propose(q.replace("using the default unit",""),c,mats,"choice"))
        self.assertIsNone(propose(q,(c[0].replace("Celsius","Fahrenheit"),*c[1:]),mats,"choice"))
        self.assertIsNone(propose(q.replace("Oslo","Paris"),c,mats,"choice"))
