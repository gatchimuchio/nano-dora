import unittest

from minidora.参照 import 参照記録
from nanodora import 判断, 支援設定, 文書参照供給器, 入力不正
from nanodora.support import 観測セッション


class CoreSupport(unittest.TestCase):
    def setUp(self):
        self.record = 参照記録("source:astronomy", "Mars", "Mars has two moons, Phobos and Deimos.",
                           "independent fixture", "fixture")
        self.request = {"問い": "Which planet has the moons Phobos and Deimos?",
                        "候補": ["Mars", "Venus"]}

    def test_core_requests_evidence_and_decides(self):
        provider = 文書参照供給器([self.record])
        config = 支援設定(provider, 最大回復回数=1)
        self.assertEqual(判断(self.request)["状態"], "SUSPEND")
        result = 判断(self.request, 支援=config)
        self.assertEqual(result["採用"]["本文"], "Mars")
        self.assertGreater(result["支援観測"]["検索実行回数"], 0)
        self.assertEqual(result["支援観測"]["参照"][0]["由来"], self.record.由来)
        swapped = dict(self.request, 候補=list(reversed(self.request["候補"])))
        self.assertEqual(判断(swapped, 支援=config)["採用"]["ラベル"], "B")
        self.assertEqual(判断(self.request, 支援=config), result)

    def test_no_evidence_no_guess(self):
        result = 判断({"問い": "What is the capital of France?", "候補": ["Berlin", "Paris"]},
                    支援=支援設定(文書参照供給器([self.record]), 最大回復回数=1))
        self.assertEqual(result["状態"], "SUSPEND")
        self.assertIsNone(result["採用"])
        self.assertEqual(result["支援観測"]["参照"], [])

    def test_query_budget_and_network_guard(self):
        source = 文書参照供給器([self.record])
        session = 観測セッション(支援設定(source, 外部通信=True, 最大検索回数=1),
                                self.request["問い"])
        self.assertEqual(session.検索診断(self.request["問い"])[1].エラー, "FULL_QUESTION_BLOCKED")
        self.assertEqual(session.calls, 0)
        self.assertEqual(session.検索("Mars"), (self.record,))
        self.assertEqual(session.検索("Mars"), (self.record,))
        self.assertEqual(session.検索診断("Venus")[1].エラー, "SEARCH_BUDGET_EXHAUSTED")
        self.assertEqual(session.calls, 1)

    def test_provider_cannot_return_a_choice(self):
        class Broken:
            def 検索(self, query, limit):
                return ("A",)
        session = 観測セッション(支援設定(Broken()), "unused")
        refs, diagnostic = session.検索診断("query")
        self.assertEqual(refs, ())
        self.assertEqual(diagnostic.状態, "失敗")

    def test_old_routes_remain_separate(self):
        with self.assertRaises(入力不正):
            判断(self.request, 科学モジュール=True, 支援=支援設定())
        with self.assertRaises(入力不正):
            判断(self.request, 支援=支援設定(), _実行構成=lambda *a: None)

    def test_core_computes_and_binds_quantity(self):
        from minidora.計算実行器 import 計算実行器
        class Observed(計算実行器):
            def __init__(self):
                super().__init__()
                self.calls = 0
            def 計算実行(self, ir, state):
                self.calls += 1
                return super().計算実行(ir, state)
        for q, choices, expected in [
            ("Calculate 3 + 5.", ["7", "8"], "8"),
            ("Calculate 4 - 9.", ["-5", "5"], "-5"),
            ("Calculate 3 / 5.", ["0.5", "0.6"], "0.6"),
            ("Calculate 3 + 5.", ["8", "8.0"], None),
            ("Calculate (3 + 5) * 2.", ["8", "16"], None),
        ]:
            executor = Observed()
            result = 判断({"問い": q, "候補": choices}, 支援=支援設定(演算器=executor))
            self.assertEqual(executor.calls, 1)
            self.assertEqual((result["採用"] or {}).get("本文"), expected)
            self.assertTrue(any(r["識別子"].startswith("compute:") for r in result["支援観測"]["参照"]))

    def test_network_permission_is_explicit(self):
        from nanodora import 公開参照供給器
        source = 公開参照供給器()
        with self.assertRaises(ValueError):
            支援設定(source)
