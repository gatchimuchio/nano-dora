import unittest
from nanodora import 判断,支援設定,文書参照供給器
from nanodora import source_quantity_aggregation as m
from minidora.参照 import 参照記録
D=["The mass of Panel A is 1 kg.","The mass of Panel B is 2000 g.","The mass of Panel C is 3 kg."]
CASES=[
("What is the total mass of Panel A, Panel B, and Panel C?",["6 kg","7 kg"],D),
("What is the average mass of Panel A and Panel C?",["2 kg","4 kg"],D),
("What is the ratio of mass of Panel A to mass of Panel B?",["1:2","2:1"],D),
("What is the percentage change in mass from Panel A to Panel B?",["100%","50%"],D),
("What is the range of mass of Panel A, Panel B, and Panel C?",["2 kg","3 kg"],D),
("What is the fraction of the combined mass of Panel A and Panel C attributable to Panel A?",["1/4","1/3"],D),
("What is the mass of Panel A per volume of Panel A?",["2 kg/m^3","4 kg/m^3"],D+["The volume of Panel A is 0.5 m^3."]),
("What is the product of force of Panel A and distance of Panel A?",["12 J","9 J"],["The force of Panel A is 4 N.","The distance of Panel A is 3 m."]),
]
def rows(d):return tuple(r for i,s in enumerate(d) for r in m.parse(str(i),s))
class AggregationTests(unittest.TestCase):
    def test_proof(self):
        for q,c,d in CASES:
            with self.subTest(q=q):
                self.assertEqual(m.select(m.request(q,c),rows(d))[0],0)
                self.assertEqual(m.select(m.request(q,c[::-1]),rows(d[::-1]))[0],1)
    def test_refusal(self):
        q,c,d=CASES[0];r=m.request(q,c)
        self.assertIsNone(m.select(r,rows(d[:2])))
        self.assertIsNone(m.select(r,rows(d+["The mass of Panel A is 2 kg."])))
        self.assertIsNone(m.select(r,rows(d+["The mass of Panel A is not 1 kg."])))
        self.assertIsNone(m.select(r,rows(d[:2]+["The mass of Panel C was 3 kg."])))
        self.assertIsNone(m.select(r,rows(d[:2]+["The mass of Panel C is 3 m."])))
    def test_api(self):
        for q,c,d in CASES[:6]:
            with self.subTest(q=q):
                rs=[参照記録(str(i),"independent",s,"fixture","test") for i,s in enumerate(d)]
                out=判断({"問い":q,"候補":c},支援=支援設定(文書参照供給器(rs)))
                self.assertEqual(out["状態"],"COMMIT",out)
                self.assertEqual(out["採用"]["本文"],c[0])
