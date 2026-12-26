import unittest
from nanodora import source_feature_contrast as c,判断,支援設定,文書参照供給器
from minidora.参照 import 参照記録
CASES=[
("Which feature is shared by both Alpha and Beta?",["has a lens","has an antenna"],["Alpha has a lens.","Beta has a lens.","Alpha has an antenna.","Beta lacks an antenna."]),
("Which feature distinguishes Alpha from Beta?",["has an antenna","has a lens"],["Alpha has a lens.","Beta has a lens.","Alpha has an antenna.","Beta lacks an antenna."]),
("Which property is true of Alpha but not Beta?",["contains silver","uses light"],["Alpha contains silver.","Beta does not contain silver.","Beta uses light.","Alpha uses light."]),
]
def rows(docs):return tuple(r for i,d in enumerate(docs) for r in c.parse(str(i),d))
class Contrast(unittest.TestCase):
    def test_selection(self):
        for q,ch,d in CASES:
            with self.subTest(q=q):
                for choices,index in [(ch,0),(ch[::-1],1)]:
                    self.assertEqual(c.select(c.request(q,choices),rows(d))[0],index)
    def test_missing_or_conflict(self):
        q,ch,d=CASES[1];r=c.request(q,ch)
        self.assertIsNone(c.select(r,rows(d[:-1])))
        self.assertIsNone(c.select(r,rows(d+["Beta has an antenna."])))
    def test_api(self):
        for q,ch,d in CASES:
            with self.subTest(q=q):
                rs=[参照記録(str(i),"independent",s,"fixture","test") for i,s in enumerate(d)]
                out=判断({"問い":q,"候補":ch},支援=支援設定(文書参照供給器(rs)))
                self.assertEqual(out["状態"],"COMMIT",out)
                self.assertEqual(out["採用"]["本文"],ch[0])
