# SPDX-License-Identifier: Apache-2.0
import unittest
from nanodora import source_role_memory as r,source_role_join as j
from nanodora import 判断,支援設定,文書参照供給器
from minidora.参照 import 参照記録
from nanodora.source_frame_index import Projection

DOCS=("Alpha produces violet salt.","Alpha uses fine powder.","Beta uses fine powder.","The function of Alpha is to rotate the disk.","Violet salt is produced by Alpha.")
CASES=(
(r,"The primary function of Alpha is to:",("rotate the disk","change color"),0),
(r,"Which process produces violet salt?",("Beta","Alpha"),1),
(r,"What is the input of Alpha?",("fine powder","violet salt"),0),
(r,"Which statement is false about Alpha?",("Alpha uses fine powder","Alpha does not produce violet salt"),1),
(j,"Which process produces violet salt and uses fine powder?",("Alpha","Beta"),0),
(j,"What is the function of the process that produces violet salt?",("rotate the disk","change color"),0),
)
def rows(docs):return tuple(x for i,d in enumerate(docs) for x in r.parse(str(i),d))
class RoleProofs(unittest.TestCase):
    def test_direct(self):
        for mod,q,c,i in CASES:
            with self.subTest(q=q):
                p=mod.select(mod.request(q,c),rows(DOCS));self.assertIsNotNone(p,q);self.assertEqual(p[0],i)
                self.assertEqual(mod.select(mod.request(q,c[::-1]),rows(DOCS[::-1]))[0],len(c)-1-i)
                self.assertIsNone(mod.select(mod.request(q,c+(c[i],)),rows(DOCS)))
    def test_refusal(self):
        _,q,c,_=CASES[-2]
        self.assertIsNone(j.select(j.request(q,c),rows(("Alpha produces violet salt.","Beta uses fine powder."))))
        self.assertIsNone(j.select(j.request(q,c),rows((*DOCS,"Alpha does not produce violet salt."))))
        self.assertIsNone(j.select(j.request(q,c),rows((*DOCS,"Beta produces violet salt."))))
        _,q,c,_=CASES[-1]
        self.assertIsNone(j.select(j.request(q,c),rows(DOCS[:3])))
        self.assertIsNone(r.select(r.request("Which statement is false about Alpha?",("Alpha produces green salt","Alpha uses fine powder")),rows(DOCS)))
    def test_public(self):
        docs=[参照記録(str(i),"independent",d,"fixture","test") for i,d in enumerate(DOCS)]
        prov=文書参照供給器(docs)
        self.assertEqual(prov.資料フレーム検索(Projection("role-value","alpha","function"),4),(docs[3],))
        for mod,q,c,i in CASES:
            with self.subTest(q=q):
                result=判断({"問い":q,"候補":list(c)},支援=支援設定(文書参照供給器(docs)))
                self.assertEqual(result["状態"],"COMMIT",result)
                self.assertEqual(result["採用"]["本文"],c[i])
