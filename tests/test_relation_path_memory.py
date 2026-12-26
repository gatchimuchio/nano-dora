import unittest
from nanodora import 判断,支援設定,文書参照供給器
from nanodora import relation_path_memory as path,relation_constraint_memory as join
from nanodora.source_frame_index import Projection
from minidora.参照 import 参照記録

CASES=[
(path,"What is the currency of the country whose capital is Mirela?",("silver unit","clover"),["Mirela is the capital of Lyria.","Lyria is a country.","The currency of Lyria is silver unit."]),
(path,"Who wrote the book that was published by Cedar Press?",("Ava Roe","Bob Row"),["The Violet Ledger was published by Cedar Press.","The Violet Ledger was a book.","Ava Roe wrote The Violet Ledger."]),
(path,"What is the capital of the country of Alder City?",("Kori","Cori"),["The country of Alder City is Lyria.","Kori is the capital of Lyria."]),
(path,"Who is the parent of the parent of Nori?",("Kara","Bera"),["The parent of Nori is Mira.","The parent of Mira is Kara."]),
(join,"Which of the following is both the author of River and the author of Hill?",("Mara","Ray"),["Mara wrote River.","Mara wrote Hill.","Ray wrote River."]),
(join,"Which of the following was both written by Mara and published by Cedar?",("Rill","Bird"),["The Rill was written by Mara.","The Rill was published by Cedar.","The Bird was published by Cedar."]),
]

def rows(m,docs):
    return tuple(r for i,s in enumerate(docs) for r in m.parse(str(i),s))

class RelationPaths(unittest.TestCase):
    def test_composition(self):
        for m,q,c,docs in CASES:
            with self.subTest(q=q):
                self.assertEqual(m.select(m.request(q,c),rows(m,docs))[0],0)
                self.assertEqual(m.select(m.request(q,c[::-1]),rows(m,docs[::-1]))[0],1)
                self.assertIsNone(m.select(m.request(q,c),()))
    def test_missing_and_contradiction(self):
        m,q,c,d=CASES[0]
        request=m.request(q,c)
        self.assertEqual(m.missing(request,()),(("mirela","capital",True),))
        self.assertEqual(m.missing(request,rows(m,d[:1])),(("lyria","class",False),))
        self.assertEqual(m.missing(request,rows(m,d[:2])),(("lyria","currency",False),))
        for extra in ("The currency of Lyria is clover.","The currency of Lyria is not silver unit.","Lyria is not a country."):
            self.assertIsNone(m.select(request,rows(m,d+[extra])))
        self.assertIsNone(m.select(request,rows(m,d[:2]+["The currency of Lyria was silver unit."])))
        m,q,c,d=CASES[1]
        self.assertIsNone(m.select(m.request(q,c),rows(m,d+["Ava Roe did not write The Violet Ledger."])))
        m,q,c,d=CASES[4]
        self.assertIsNone(m.select(m.request(q,c),rows(m,d+["Ray wrote Hill."])))
        self.assertIsNone(m.select(m.request(q,c),rows(m,d+["Mara did not write River."])))
    def test_index(self):
        m,q,c,d=CASES[0]
        rr=[参照記録(str(i),"reference",s,"synthetic source","test") for i,s in enumerate(d)]
        p=文書参照供給器(rr)
        self.assertEqual(p.資料フレーム検索(Projection("relation-path-inverse","mirela","capital"),4),(rr[0],))
        self.assertEqual(p.資料フレーム検索(Projection("relation-path","lyria","class"),4),(rr[1],))
    def test_public_api(self):
        for m,q,c,d in (CASES[0],CASES[2],CASES[4],CASES[5]):
            with self.subTest(q=q):
                rs=tuple(参照記録(str(i),"reference",s,"synthetic source","test") for i,s in enumerate(d))
                out=判断({"問い":q,"候補":list(c)},支援=支援設定(文書参照供給器(rs)))
                self.assertEqual(out["状態"],"COMMIT",out)
                self.assertEqual(out["採用"]["本文"],c[0])
                self.assertTrue(any("資料比較証明" in x["関係"] for x in out["支援観測"]["能力根拠"]),out)
