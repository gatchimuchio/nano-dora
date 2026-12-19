from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"decision-index"))
from modules.capability import propose,verify,admit

class TemperatureTests(unittest.TestCase):
    def row(self,q,choices):
        return {"request_id":"omniscience-demo-temperature","question":q,"candidates":choices,
                "kind":"choice","materials":[]}
    def test_affine_and_delta(self):
        c=["0 °F","18 °F","32 °F","50 °F","I don't know"]
        row=self.row("Convert 10 °C to °F.",c)
        p=propose("omniscience",row)
        self.assertEqual(p.evidence.index,3)
        self.assertTrue(verify("omniscience",row,p))
        self.assertEqual(admit("omniscience",row,p)["採用"]["本文"],"50 °F")
        row["question"]="Convert a temperature difference of 10 °C to °F."
        p=propose("omniscience",row)
        self.assertEqual(p.evidence.index,1)
        self.assertTrue(verify("omniscience",row,p))
    def test_wrong_dimension_and_absolute_zero(self):
        c=["0 K","50 K","273.15 K","100 K","I don't know"]
        self.assertIsNone(propose("omniscience",self.row("Convert -300 °C to K.",c)))
        row=self.row("Convert 0 °C to K.",["273.15 °F","50 K","0 K","100 K","I don't know"])
        self.assertIsNone(propose("omniscience",row))
        row=self.row("Convert 0 °C to K.",["273.15 K","273.15","0 K","100 K","I don't know"])
        self.assertIsNone(propose("omniscience",row))
