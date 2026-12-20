"""Source-only structured retrieval tests (synthetic data)."""
import unittest
from minidora.参照 import 参照記録
from nanodora import 判断, 支援設定, 文書参照供給器

def record(i,text,**kwargs):
    return 参照記録(str(i),"fixture",text,"independent synthetic source","test",**kwargs)

class StructuredRetrievalTests(unittest.TestCase):
    def test_exact_definition_promotes_all_polarities(self):
        witness=record("true","Control transfer: change from input to output.")
        negative=record("false","Control transfer is not defined as change from input to output.")
        noise=[record(i,"Control transfer definition "*20) for i in range(12)]
        other=record("scoped","Control transfer: change from output to input.",範囲="other situation")
        data=(*noise,witness,negative,other)
        old=文書参照供給器(data)
        new=文書参照供給器(data,構造索引=True)
        query="control transfer definition"
        self.assertEqual(set(r.識別子 for r in new.構造検索(query,2)),{"true","false"})
        self.assertNotIn("true",[r.識別子 for r in old.検索(query,2)])
        # A bucket too large to return its conflicting sources must not
        # selectively elevate one from it.
        self.assertEqual(new.構造検索(query,1),old.検索(query,1))
        self.assertEqual(new.構造検索("unrelated",4),old.検索("unrelated",4))
        self.assertEqual(new.構造検索(query,0),())
        self.assertEqual(new.構造検索(query,-1),old.検索(query,-1))
        self.assertEqual(new.構造検索(query,4),new.構造検索(query,4))
        self.assertEqual(new.検索(query,4),old.検索(query,4))
        self.assertEqual(new._structure.positions("change from output to input",4),())

    def test_relation_and_direction(self):
        from nanodora.structured_retrieval import 構造参照索引
        refs=[record("a","Valve is located in Cabinet A."),
              record("b","Valve is not located in Cabinet A."),
              record("c","If valve is located in Cabinet B, stop.")]
        index=構造参照索引(refs)
        self.assertEqual(index.positions("valve location",4),(0,1))
        self.assertEqual(index.positions("cabinet a location",4),(0,1))
        self.assertEqual(index.positions("cabinet b location",4),())
        self.assertEqual(index.positions("valve location",1),())

    def test_core_owns_decision_and_conflict(self):
        q={"問い":"When a precursor turns into a product, the process is called",
           "候補":["conversion A","conversion B","conversion C"]}
        noise=[record(i,"Change from precursor to product "*20) for i in range(32)]
        witness=record("w","Conversion A: change from a precursor to a product.")
        def judge(records):
            provider=文書参照供給器(records,構造索引=True)
            return 判断(q,支援=支援設定(provider,最大回復回数=1))
        a=judge((*noise,witness))
        self.assertEqual(a["状態"],"COMMIT",a)
        self.assertEqual(a["採用"]["本文"],"conversion A")
        q["候補"].reverse()
        self.assertEqual(judge((*noise,witness))["採用"]["本文"],"conversion A")
        contradictory=record("conflict","Conversion A is not defined as change from a precursor to a product.")
        self.assertIsNone(judge((*noise,witness,contradictory))["採用"])

if __name__=="__main__":unittest.main()
