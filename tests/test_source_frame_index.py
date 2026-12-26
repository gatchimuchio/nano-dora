import unittest
from nanodora import 文書参照供給器,支援設定
from nanodora.source_frame_index import Projection
from nanodora.support import 観測セッション
from minidora.参照 import 参照記録


def rec(i,s):
    return 参照記録(str(i),"synthetic reference",s,"synthetic source","test")


class FrameIndexTests(unittest.TestCase):
    def test_exact_key_not_bag_of_words(self):
        rs=[rec(0,"The mass of panel Alpha is 5 kg."),
            rec(1,"The mass of panel Beta is 8 kg."),
            rec(2,"The mass of panel Alpha is not 7 kg."),
            rec(3,"The length of panel Alpha is 12 m."),
            rec(4,"Panel Alpha was built near a mass of stone.")]
        p=文書参照供給器(rs)
        pr=Projection("quantity","panel alpha","mass")
        self.assertEqual(p.資料フレーム検索(pr,4),(rs[0],rs[2]))
        self.assertEqual(p.資料フレーム検索(pr,1),())
        self.assertEqual(p.資料フレーム検索(Projection("quantity","panel beta","mass"),4),(rs[1],))

    def test_chronology_taxonomy_condition(self):
        rs=[rec(0,"The Ravel Institute was founded in 1975."),
            rec(1,"The three stages of the device cycle are in order: intake, compression, and release."),
            rec(2,"A sample qualifies as a certified sample if it contains a seal.")]
        p=文書参照供給器(rs)
        for projection,i in [(Projection("chronology","ravel institute","found"),0),
                             (Projection("taxonomy","device cycle","stage"),1),
                             (Projection("condition","sample","classification"),2)]:
            self.assertEqual(p.資料フレーム検索(projection,4),(rs[i],))

    def test_session_cannot_bypass_budget(self):
        r=rec(0,"The mass of panel Alpha is 5 kg.")
        p=文書参照供給器([r])
        sess=観測セッション(支援設定(p,最大検索回数=1),"synthetic")
        sess.frame_projections=[Projection("quantity","panel alpha","mass")]
        self.assertEqual(sess.検索("unrelated",4),(r,))
        self.assertEqual(sess.calls,1)
        self.assertEqual(sess.events["FRAME_INDEX_QUERY"],1)
        self.assertEqual(sess.検索("another query",4),())
