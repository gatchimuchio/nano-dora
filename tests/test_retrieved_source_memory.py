"""Source-only reuse for immutable local reference retrieval."""
import unittest
from nanodora import 判断,支援設定,資料構文化記憶,文書参照供給器
from nanodora.arithmetic_compiler import 能力HDSコンパイラ
from minidora.参照 import 参照記録


class RetrievedMemoryTests(unittest.TestCase):
    def test_retrieved_reference_reuse_preserves_original_judgment(self):
        src=参照記録("fixture","Copper","Copper conducts electricity.","independent fixture","fixture")
        provider=文書参照供給器((src,))
        q={"問い":"What conducts electricity?","候補":["Copper","Plastic"]}
        baseline=判断(q,支援=支援設定(provider,最大回復回数=1))
        cfg=支援設定(provider,最大回復回数=1,資料構文化メモリ=資料構文化記憶())
        first=判断(q,支援=cfg)
        second=判断(q,支援=cfg)
        for r in (first,second):
            for k in ("状態","採用","理由","残差"):
                self.assertEqual(r[k],baseline[k],k)
            self.assertEqual(r["支援観測"]["能力根拠"],baseline["支援観測"]["能力根拠"])
        self.assertGreater(first["支援観測"]["資料構文化記憶"]["compiled"],0)
        self.assertEqual(second["支援観測"]["資料構文化記憶"]["compiled"],0)
        self.assertGreater(second["支援観測"]["資料構文化記憶"]["reused"],0)
        # Identical identity/text pairing is not assumed across sessions.
        changed=参照記録(src.識別子,src.対象,"Plastic conducts electricity.",src.由来,src.供給器)
        modified=判断(q,支援=支援設定(文書参照供給器((changed,)),最大回復回数=1,資料構文化メモリ=cfg.資料構文化メモリ))
        self.assertGreater(modified["支援観測"]["資料構文化記憶"]["compiled"],0)
        self.assertNotEqual(modified["採用"],first["採用"])

    def test_request_and_candidates_excluded_and_live_rejected(self):
        class Subclass(文書参照供給器):pass
        for kwargs in ({"外部通信":True},{"参照供給器":Subclass(())}):
            with self.assertRaises(ValueError):
                支援設定(資料構文化メモリ=資料構文化記憶(),**kwargs)
        mem=資料構文化記憶()
        c=能力HDSコンパイラ()
        c.資料記憶接続((),"Which metal?",("Copper","Silver"),mem)
        r=[参照記録("q","t","Which metal?","source","test"),
           参照記録("c","t","Copper","source","test"),
           参照記録("s","t","Copper conducts electricity.","source","test",範囲="specific state")]
        c.資料記憶追加(r)
        for record in r:c.コンパイル(record.内容)
        self.assertEqual(c.source_compilations,0)
        self.assertEqual(c.source_reuse,0)
