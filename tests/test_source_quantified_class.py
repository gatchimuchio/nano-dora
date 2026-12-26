import unittest
from nanodora import source_quantified_taxonomy as q,source_class_property as c
from nanodora import 判断,支援設定,文書参照供給器
from minidora.参照 import 参照記録
from nanodora.source_frame_index import Projection
def rows(m,docs):return tuple(r for i,d in enumerate(docs) for r in m.parse(str(i),d))
Q="Which statement is necessarily true?"
QC=["All gliders are vehicles","Some gliders are vehicles","All vehicles are gliders"]
QD=["All gliders are aircraft.","Every aircraft is a vehicle."]
class QuantifiedClassTests(unittest.TestCase):
    def test_proofs(self):
        cases=[
        (Q,QC,QD,0),
        (Q,["No gliders are boats","Some gliders are boats","All boats are aircraft"],QD+["No vehicles are boats."],0),
        (Q,["Some vehicles are blue objects","No vehicles are blue objects","All vehicles are blue objects"],QD+["Some gliders are blue objects."],0),
        ("Which statement is false?",["Some gliders are boats","All gliders are vehicles","No gliders are boats"],QD+["No vehicles are boats."],0),
        ]
        for ask,ch,d,i in cases:
            with self.subTest(ask=ask,ch=ch):
                p=q.select(q.request(ask,ch),rows(q,d))
                self.assertIsNotNone(p,rows(q,d));self.assertEqual(p[0],i)
                self.assertEqual(q.select(q.request(ask,ch[::-1]),rows(q,d[::-1]))[0],len(ch)-1-i)
    def test_reject(self):
        r=q.request(Q,QC)
        self.assertIsNone(q.select(r,rows(q,QD[:1])))
        self.assertIsNone(q.select(r,rows(q,QD+["No aircraft are vehicles."])))
        self.assertIsNone(q.select(r,rows(q,QD+["Some gliders are not vehicles."])))
        self.assertIsNone(q.select(r,rows(q,QD+["Some gliders are aircraft."])))
    def test_api(self):
        records=[参照記録(str(i),"independent",s,"fixture","test") for i,s in enumerate(QD)]
        out=判断({"問い":Q,"候補":QC},支援=支援設定(文書参照供給器(records)))
        self.assertEqual(out["状態"],"COMMIT",out);self.assertEqual(out["採用"]["本文"],QC[0],out)
        self.assertEqual(文書参照供給器(records).資料フレーム検索(Projection("quantified-class","glider","quantified-class"),4),(records[0],))

CASES=[
    ("Which of the following has a sensor and uses light?",["Alpha","Beta"],["Alpha is a type of detector.","All detectors have a sensor.","Every detector uses light.","Beta has a sensor."]),
    ("Which of the following contains silver?",["Alpha","Beta"],["Alpha is a kind of alloy.","All alloys contain silver.","Beta is a ceramic."]),
    ("Which statement is true about Alpha?",["Alpha uses light","Alpha stores heat"],["Alpha is a type of detector.","Detector: a device that uses light."]),
    ("Which device has a lens?",["Alpha","Beta"],["Alpha is a subtype of detector.","Detector: a device that has a lens.","Beta is a device."]),
    ("Which of the following lacks a battery?",["Alpha","Beta"],["Alpha is a subclass of passive instrument.","No passive instruments have a battery.","Beta is a device."]),
]
class InheritedPropertyTests(unittest.TestCase):
    def test_direct(self):
        for ask,ch,d in CASES:
            with self.subTest(ask=ask):
                r=c.request(ask,ch);self.assertIsNotNone(r)
                p=c.select(r,rows(c,d));self.assertIsNotNone(p,rows(c,d));self.assertEqual(p[0],0)
                self.assertEqual(c.select(c.request(ask,ch[::-1]),rows(c,d[::-1]))[0],1)
    def test_refusal(self):
        ask,ch,d=CASES[0];r=c.request(ask,ch)
        self.assertIsNone(c.select(r,rows(c,d[:2])))
        self.assertIsNone(c.select(r,rows(c,d+["Every detector lacks a sensor."])))
        self.assertIsNone(c.select(r,rows(c,[d[0],"A detector has a sensor.","A detector uses light."])))
        self.assertIsNone(c.select(r,rows(c,d+["Beta uses light."])))
    def test_api(self):
        for ask,ch,d in CASES:
            with self.subTest(ask=ask):
                records=[参照記録(str(i),"independent",s,"fixture","test") for i,s in enumerate(d)]
                out=判断({"問い":ask,"候補":ch},支援=支援設定(文書参照供給器(records)))
                self.assertEqual(out["状態"],"COMMIT",out);self.assertEqual(out["採用"]["本文"],ch[0])
