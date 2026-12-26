import unittest
from nanodora import 判断,支援設定,文書参照供給器
from minidora.参照 import 参照記録
from nanodora import chronology_memory as timeline,taxonomy_memory as types,quantity_comparison_memory as quantity


CASES=[
(timeline,"When was the Ravel Institute founded?",["1971","1975","1980"],
 ["The Ravel Institute was established in 1975."],1),
(timeline,"Who wrote The Violet Ledger?",["Adela Nash","Dorian Pike","Jules Roe"],
 ["The Violet Ledger was written by Dorian Pike in 1961."],1),
(timeline,"Which event occurred first?",["Winter Treaty","Spring Council"],
 ["The Winter Treaty occurred in 25 BCE.","The Spring Council occurred in 3 CE."],0),
(types,"Which of these is not a type of synthetic valve?",["rotary valve","slide valve","token valve"],
 ["The three types of synthetic valve are rotary valve, slide valve, and flap valve."],2),
(types,"Which stage of the device cycle comes immediately after intake?",["release","compression","intake"],
 ["The three stages of the device cycle are in order: intake, compression, and release."],1),
(quantity,"Which has the largest mass?",["Coupon A","Coupon B","Coupon C"],
 ["The mass of Coupon A is 2 kg.","The mass of Coupon B is 2300 g.","Coupon C has a mass of 1 kg."],1),
(quantity,"What is the difference in length between bar X and bar Y?",["4 cm","20 cm","2 cm"],
 ["The length of bar X is 0.24 m.","The length of bar Y is 20 cm."],0),
(quantity,"What is the cost of fixture Z?",["USD 2000","USD 2100","USD 2200"],
 ["The cost of fixture Z is USD 2.1 thousand."],1),
]

def proof(m,q,c,docs):
    req=m.request(q,c)
    return m.select(req,tuple(x for i,s in enumerate(docs) for x in m.parse(str(i),s))) if req else None


class ReferenceComparisonTests(unittest.TestCase):
    def test_all_logic_and_reversal(self):
        for m,q,c,docs,answer in CASES:
            with self.subTest(q=q):
                self.assertEqual(proof(m,q,c,docs)[0],answer)
                self.assertEqual(proof(m,q,c[::-1],docs[::-1])[0],len(c)-1-answer)

    def test_chronology_sources(self):
        m,q,c,docs,_=CASES[0]
        self.assertIsNone(proof(m,q,c,docs+["The Ravel Institute was founded in 1971."]))
        self.assertIsNone(proof(m,q,c,docs+["The Ravel Institute was not founded in 1975."]))
        self.assertIsNone(proof(m,q,c,["The Ravel Institute might have been founded in 1975."]))
        self.assertEqual(timeline.date_range("20 BCE").first[0],-19)
        self.assertIsNone(timeline.date_range("30 February 2023"))
        m,q,c,docs,_=CASES[2]
        self.assertIsNone(proof(m,q,c,docs[:1]))
        self.assertIsNone(proof(m,q,c,["The Winter Treaty occurred in 25 BCE.","The Spring Council occurred in 25 BCE."]))

    def test_open_list_cannot_exclude(self):
        m,q,c,docs,_=CASES[3]
        self.assertIsNone(proof(m,q,c,["The types of synthetic valve include rotary valve and slide valve."]))
        self.assertIsNone(proof(m,q,c,docs+["The types of synthetic valve include token valve and ring valve."]))
        self.assertIsNone(proof(m,q,c,docs+["The rotary valve is not a type of synthetic valve."]))
        self.assertIsNone(proof(m,q,c,["The four types of synthetic valve are rotary valve and slide valve."]))
        m,q,c,docs,_=CASES[4]
        self.assertIsNone(proof(m,q,c,["The three stages of the device cycle are intake, compression, and release."]))

    def test_quantity_all_subjects_consistent(self):
        m,q,c,docs,_=CASES[5]
        self.assertIsNone(proof(m,q,c,docs[:2]))
        self.assertIsNone(proof(m,q,c,docs+["Coupon C has a mass of 3 kg."]))
        self.assertIsNone(proof(m,q,c,docs+["The mass of Coupon B is not 2300 g."]))
        self.assertIsNone(proof(m,q,c,docs[:2]+["Coupon C has a mass of 1 m."]))
        self.assertIsNone(proof(m,q,c,docs[:2]+["Coupon C has a mass of 2.3 kg."]))
        self.assertIsNone(proof(quantity,"What is the cost of fixture Z?",
                                ["USD 2000","EUR 2100"],["The cost of fixture Z is USD 2100."]))

    def test_public_api(self):
        for m,q,c,docs,answer in CASES[:7]:
            with self.subTest(q=q):
                records=tuple(参照記録(str(i),"independent reference",s,"synthetic source","test")
                              for i,s in enumerate(docs))
                for order in (c,c[::-1]):
                    out=判断({"問い":q,"候補":order},支援=支援設定(文書参照供給器(records)))
                    self.assertEqual(out["状態"],"COMMIT",out)
                    self.assertEqual(out["採用"]["本文"],c[answer])
                    self.assertTrue(any("資料比較証明" in e["関係"] for e in out["支援観測"]["能力根拠"]))

if __name__=="__main__":
    unittest.main()
