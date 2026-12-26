import unittest
from nanodora import 判断,支援設定,文書参照供給器
from minidora.参照 import 参照記録
from nanodora.conditional_classification import parse, request, select


RULES=[
 "A sample is a certified sample if it has a mass of at least 2 kg and it contains a seal.",
 "A sample qualifies as an unsealed sample if it does not contain a seal.",
 "A sample is a light sample if it has a mass of less than 1 kg.",
]
Q="A sample has a mass of 2400 g. It contains a seal. Which classification applies to the sample?"
C=["light sample","certified sample","unsealed sample"]


def proof(q,c,docs):
    req=request(q,c)
    return select(req,tuple(o for i,s in enumerate(docs) for o in parse(str(i),s))) if req else None


class ConditionalClassification(unittest.TestCase):
    def test_case_threshold_and_conditions(self):
        self.assertEqual(proof(Q,C,RULES)[0],1)
        self.assertEqual(proof(Q,C[::-1],RULES[::-1])[0],1)
        self.assertIsNone(proof(Q.replace("It contains a seal.", ""),C,RULES))
        self.assertIsNone(proof(Q.replace("2400 g","2400 m"),C,RULES))
        self.assertIsNone(proof(Q.replace("It contains a seal.", "A device contains a seal."),C,RULES))

    def test_necessity_not_sufficiency(self):
        only=["A sample is a certified sample only if it has a mass of at least 2 kg and it contains a seal."]
        self.assertIsNone(proof(Q,C,only))
        self.assertIsNone(proof(Q,C,RULES+["A sample is a certified sample only if it has a mass of at least 3 kg."]))
        self.assertEqual(proof(Q,C,[only[0].replace("only if","if and only if")])[0],1)
        self.assertIsNone(proof(Q,C,RULES+["A sample is a light sample if it contains a seal."]))

    def test_explicit_disjunction(self):
        rules=["A unit is a protected unit if it contains a cover or it contains a shield."]
        q="A unit contains a shield. Which classification applies to the unit?"
        self.assertEqual(proof(q,["protected unit","bare unit"],rules)[0],0)
        self.assertIsNone(proof(q.replace("shield","cap"),["protected unit","bare unit"],rules))
        self.assertIsNone(proof(q.replace("contains a shield","contains a shield and it does not contain a shield"),
                                ["protected unit","bare unit"],rules))

    def test_public_api(self):
        rs=tuple(参照記録(str(i),"independent criteria",s,"synthetic source","test") for i,s in enumerate(RULES))
        for c in (C,C[::-1]):
            out=判断({"問い":Q,"候補":c},支援=支援設定(文書参照供給器(rs)))
            self.assertEqual(out["状態"],"COMMIT",out)
            self.assertEqual(out["採用"]["本文"],C[1])
            self.assertTrue(any("資料比較証明" in e["関係"] for e in out["支援観測"]["能力根拠"]))
