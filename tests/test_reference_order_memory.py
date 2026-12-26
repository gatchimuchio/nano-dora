import unittest
from nanodora import 判断,支援設定,文書参照供給器
from nanodora import reference_order_memory as m
from nanodora.source_frame_index import Projection
from minidora.参照 import 参照記録

CASES=[
("Which step must occur before Release?",["Intake","Final Check"],["Intake precedes Compression.","Compression precedes Release.","Final Check follows Release."],0),
("Which has the highest mass?",["Alpha","Beta","Gamma"],["Alpha is heavier than Beta.","The mass of Beta is greater than that of Gamma."],0),
("Which has a higher temperature than Vessel Z?",["Vessel X","Vessel Y"],["Vessel X is hotter than Vessel Z.","Vessel Z is hotter than Vessel Y."],0),
("Which has the lowest mass?",["Alpha","Beta","Gamma"],["Alpha is heavier than Beta.","The mass of Beta is 10 kg.","The mass of Gamma is 9000 g."],2),
("Which step must come first?",["Cleaning","Fitting","Packing"],["Fitting follows Cleaning.","Packing follows Fitting."],0),
("Which is younger than Ada?",["Lia","Mara"],["Lia is younger than Ada.","Mara is older than Ada."],0),
]
def rows(d):return tuple(r for i,s in enumerate(d) for r in m.parse(str(i),s))
class OrderProofs(unittest.TestCase):
    def test_direct_and_reverse(self):
        for q,c,d,i in CASES:
            with self.subTest(q=q):
                self.assertEqual(m.select(m.request(q,c),rows(d))[0],i)
                self.assertEqual(m.select(m.request(q,c[::-1]),rows(d[::-1]))[0],len(c)-1-i)
    def test_invalid(self):
        q,c,d,_=CASES[1];r=m.request(q,c)
        for extra in ("Gamma is heavier than Alpha.","Beta is not heavier than Gamma.","Alpha is not heavier than Gamma."):
            self.assertIsNone(m.select(r,rows(d+[extra])))
        self.assertIsNone(m.select(r,rows(d[:1])))
        self.assertIsNone(m.select(r,rows(d+["The mass of Alpha is 1 kg.","The mass of Gamma is 2 kg."])))
        self.assertIsNone(m.select(r,rows(["Alpha was heavier than Beta.","Beta was heavier than Gamma."])))
    def test_api(self):
        for q,c,d,i in CASES:
            with self.subTest(q=q):
                rs=[参照記録(str(j),"fixture",s,"independent","test") for j,s in enumerate(d)]
                out=判断({"問い":q,"候補":c},支援=支援設定(文書参照供給器(rs)))
                self.assertEqual(out["状態"],"COMMIT",out)
                self.assertEqual(out["採用"]["本文"],c[i])
                self.assertTrue(any("reference_order_memory" in str(e["根拠"]) for e in out["支援観測"]["能力根拠"]),out)
    def test_index(self):
        d=CASES[0][2]
        rs=[参照記録(str(j),"fixture",s,"independent","test") for j,s in enumerate(d)]
        p=文書参照供給器(rs)
        self.assertEqual(p.資料フレーム検索(Projection("order-inverse","release","event-order"),4),(rs[1],))
