import unittest
from nanodora.module_contract import 資料能力観測作用,能力整合作用
from minidora.模型 import 関係寄与

class ReaderAction:
    def __init__(self,claims):self.claims=claims
    def 評価群(self,context,candidates):return self.claims

class EvidenceGateTests(unittest.TestCase):
    def gate(self,*claims,conflict=False):
        m=object.__new__(資料能力観測作用)
        m.conflict=conflict
        return 能力整合作用(tuple(ReaderAction(c) for c in claims),m).評価群(None,())
    def test_weak_missing_slot_does_not_outvote_verified(self):
        weak={"a":関係寄与("参照関係寄与:宣言ツール適合",1,("tool","required-unobserved=x"))}
        verified={"b":関係寄与("参照関係寄与:登録資料能力観測",1,("verified argument binding",))}
        self.assertEqual(set(self.gate(weak,verified)),{"b"})
        self.assertEqual(self.gate(weak),{})
    def test_weak_denial_does_not_outvote_verified(self):
        weak={"a":関係寄与("参照関係寄与:宣言ツール適合",1,("tool","requested-action=read"))}
        verified={"b":関係寄与("参照関係寄与:登録資料能力観測",1,("verified argument binding",))}
        self.assertEqual(set(self.gate(weak,verified)),{"b"})
        self.assertEqual(self.gate(weak),{})
    def test_conflict_and_explicit_refutation_not_overridden(self):
        valid={"a":関係寄与("参照関係寄与:宣言ツール適合",1,("valid call",))}
        verified={"b":関係寄与("参照関係寄与:登録資料能力観測",1,("verified argument binding",))}
        refute={"b":関係寄与("参照関係寄与:宣言ツール適合",-1,("undeclared=tool",))}
        self.assertEqual(self.gate(valid,verified),{})
        self.assertEqual(self.gate(refute,verified),{})
        self.assertEqual(self.gate(verified,conflict=True),{})
        self.assertEqual(set(self.gate(verified)),{"b"})
    def test_negative_is_not_positive(self):
        self.assertEqual(self.gate({"a":関係寄与("参照関係寄与:宣言ツール適合",-1,("undeclared=tool",))}),{})

if __name__=="__main__":unittest.main()
