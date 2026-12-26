import unittest
from nanodora import source_causal_path as causal,source_affine_memory as affine
from nanodora import 判断,支援設定,文書参照供給器
from nanodora.source_frame_index import Projection
from minidora.参照 import 参照記録
def rows(module,docs):
    return tuple(r for i,d in enumerate(docs) for r in module.parse(str(i),d))
CAUSAL=[
("Which variable lies on a directed causal path from Alpha to Delta?",["Gamma","Omega"],["Alpha causes Beta.","Beta leads to Gamma.","Delta results from Gamma."]),
("Which factor is a common cause of both Alpha and Delta?",["Gamma","Omega"],["Alpha is caused by Gamma.","Gamma gives rise to Delta."]),
("Which is a common effect of both Alpha and Delta?",["Gamma","Omega"],["Alpha results in Gamma.","Delta causes Gamma."]),
("Which event was on a causal path from Alpha to Delta?",["Gamma","Omega"],["Alpha led to Gamma.","Delta was caused by Gamma."]),
]
AFFINE=[
("What is the mass of Alpha?",["12 kg","3 kg"],["The mass of Alpha is twice that of Beta.","The mass of Beta is 3 kg greater than that of Gamma.","The mass of Gamma is 3 kg."]),
("What is the length of Beta?",["2 m","6 m"],["The length of Alpha is 3 times that of Beta.","The length of Alpha is 600 cm."]),
("What is the mass of Alpha?",["4 kg","8 kg"],["The mass of Alpha is half that of Beta.","The mass of Beta is 8 kg."]),
("Which has the highest mass?",["Alpha","Beta","Gamma"],["The mass of Alpha is 2 kg greater than that of Beta.","The mass of Gamma is 1 kg less than that of Beta.","The mass of Beta is 8 kg."]),
("What is the difference in length between Alpha and Beta?",["4 m","8 m"],["The length of Beta is 2 m.","The length of Alpha is triple that of Beta."]),
("What is the mass of Alpha?",["6 kg","8 kg"],["Alpha has twice the mass of Beta.","The mass of Beta is 3 kg."]),
("What is the mass of Alpha?",["6 kg","8 kg"],["The mass of Alpha is 2 times the mass of Beta.","The mass of Beta is 3 kg."]),
("What is the length of Alpha?",["6 m","8 m"],["The length of Alpha exceeds that of Beta by 2 m.","The length of Beta is 4 m."]),
("What is the revenue of Alpha?",["USD 200","USD 500"],["The revenue of Alpha is 20% of that of Beta.","The revenue of Beta is USD 1000."]),
]
class SourceCausalAffine(unittest.TestCase):
    def test_exact_and_reverse(self):
        for module,cases in ((causal,CAUSAL),(affine,AFFINE)):
            for q,ch,docs in cases:
                with self.subTest(q=q):
                    for c,expected in ((ch,0),(ch[::-1],len(ch)-1)):
                        p=module.select(module.request(q,c),rows(module,docs[::-1]))
                        self.assertIsNotNone(p);self.assertEqual(p[0],expected);self.assertEqual(len(p[1]),len(docs))
    def test_causal_refusal(self):
        q,ch,docs=CAUSAL[0];rq=causal.request(q,ch)
        for d in (docs[:2],docs+["Gamma causes Beta."],docs+["Alpha does not cause Beta."],["Alpha is associated with Gamma.","Gamma causes Delta."],["Alpha caused Gamma.","Gamma causes Delta."],["Alpha usually causes Gamma.","Gamma causes Delta."],docs+["Alpha causes Omega.","Omega causes Delta."]):
            self.assertIsNone(causal.select(rq,rows(causal,d)))
    def test_affine_refusal(self):
        q,ch,docs=AFFINE[0];rq=affine.request(q,ch)
        for d in (docs[:2],docs+["The mass of Alpha is 10 kg."],docs+["The mass of Gamma is not 3 kg."],docs+["The mass of Alpha is half that of Beta."],[docs[0],"The mass of Beta is 6 m."],["The mass of Alpha may be twice that of Beta.","The mass of Beta is 6 kg."]):
            self.assertIsNone(affine.select(rq,rows(affine,d)))
    def test_public_api_and_index(self):
        for q,ch,docs in (*CAUSAL,*AFFINE):
            with self.subTest(q=q):
                rs=[参照記録(str(i),"independent",d,"fixture","test") for i,d in enumerate(docs)]
                out=判断({"問い":q,"候補":ch},支援=支援設定(文書参照供給器(rs)))
                self.assertEqual(out["状態"],"COMMIT",out);self.assertEqual(out["採用"]["本文"],ch[0],out)
        rs=[参照記録("a","independent","Delta results from Gamma.","fixture","test")]
        self.assertEqual(文書参照供給器(rs).資料フレーム検索(Projection("causal-inverse","delta","causal-present"),4),tuple(rs))
        rs=[参照記録("a","independent","The mass of Alpha is twice that of Beta.","fixture","test")]
        self.assertEqual(文書参照供給器(rs).資料フレーム検索(Projection("affine-inverse","beta","mass"),4),tuple(rs))
