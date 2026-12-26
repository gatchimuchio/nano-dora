import unittest
from nanodora import 支援設定,文書参照供給器
from nanodora.support import 観測セッション
from nanodora.definition_memory import request
from minidora.参照 import 参照記録


def rec(i,text):
    return 参照記録(str(i),"independent glossary",text,"synthetic source","test")


class DefinitionIndexTests(unittest.TestCase):
    def test_name_and_description_structural_lookup(self):
        records=[rec(0,"Another unrelated text."),rec(1,"volume index: ratio of volume to mass"),
                 rec(2,"mass index: ratio of mass to volume")]
        p=文書参照供給器(records)
        options=("volume index","mass index","some other index")
        r=request("What is the term for the ratio of mass to volume?",options)
        self.assertEqual(p.定義検索(r),(records[2],))
        reversed_r=request("What is the term for the ratio of mass to volume?",options[::-1])
        self.assertEqual(p.定義検索(reversed_r),(records[2],))
        r=request("What is the definition of volume index?",("ratio of mass to volume","ratio of volume to mass"))
        self.assertEqual(p.定義検索(r),(records[1],))
        self.assertEqual(p.検索("ratio mass volume",4),p.検索("ratio mass volume",4))

    def test_source_budget_no_truncating_exact_rows(self):
        records=[rec(i,"mass index: ratio of mass to volume") for i in range(6)]
        p=文書参照供給器(records)
        r=request("What is the term for the ratio of mass to volume?",("mass index","volume index"))
        self.assertEqual(p.定義検索(r,4),())
        self.assertEqual(p.定義検索(r,8),tuple(records))

    def test_bounded_session_retrieval(self):
        records=[rec(0,"mass index: ratio of mass to volume")]
        p=文書参照供給器(records)
        req=request("What is the term for the ratio of mass to volume?",("mass index","volume index"))
        s=観測セッション(支援設定(p,最大検索回数=2),"synthetic lookup")
        s.definition_request=req
        result,diagnostic=s.検索診断("unrelated text",4)
        self.assertEqual(result,tuple(records))
        self.assertEqual(s.calls,1)
        self.assertEqual(s.events["DEFINITION_INDEX_QUERY"],1)
        self.assertEqual(s.records_by_id,{"0":records[0]})
        self.assertEqual(s.検索("unrelated text",4),())
        self.assertEqual(s.calls,2)
