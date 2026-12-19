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

    def test_external_claim_scope_polarity_and_identity(self):
        q = {"問い": "What is the capital of France?", "候補": ["Paris", "Berlin"]}
        controls = [
            ("Paris is the capital of France.", "Paris"),
            ("The capital of France is Paris.", "Paris"),
            ("Paris and Berlin are cities in France.", None),
            ("If Paris is the capital of France, the claim follows.", None),
            ("Paris is not the capital of France.", None),
            ("Paris is the capital of France. Paris is not the capital of France.", None),
            ("Paris is the capital of France. Berlin is the capital of France.", None),
        ]
        for i, (body, expected) in enumerate(controls):
            with self.subTest(body=body):
                doc = 参照記録(f"doc:{i}", "France", body, "fixture", "fixture")
                result = 判断(q, 支援=支援設定(文書参照供給器([doc]), 最大回復回数=1))
                self.assertEqual((result["採用"] or {}).get("本文"), expected)

    def test_external_reference_identity_collision(self):
        session = 観測セッション(支援設定(文書参照供給器([self.record])),
                                "question", [self.record.識別子])
        refs, diagnostic = session.検索診断("Mars")
        self.assertEqual(refs, ())
        self.assertEqual(diagnostic.状態, "失敗")

    def test_candidate_independent_physical_calculation(self):
        q = {"問い": "An ohmic resistor has a voltage drop of 12 V and resistance of 2 kΩ. Find the current through the resistor.",
             "候補": ["6 mA", "12 mA", "24 mA"]}
        result = 判断(q, 支援=支援設定())
        self.assertEqual((result["採用"] or {}).get("本文"), "6 mA")
        self.assertTrue(any(a["関係"]=="参照関係寄与:専門数量"
                            for a in result["支援観測"]["能力根拠"]))
        q["候補"] = ["0.006 A", "6 mA", "12 mA"]
        self.assertIsNone(判断(q, 支援=支援設定())["採用"])

    def test_tool_declaration_binding_without_execution(self):
        import json
        schema = {"name": "list_repair_shops", "description": "Retrieve repair shops by district and service.",
                  "parameters": {"type":"object","properties":{
                      "district":{"type":"string"},
                      "service_id":{"type":"integer","description":"1 corresponds to welding, 2 to machining."}},
                      "required":["district","service_id"]}}
        q = {"問い":"Find welding repair shops in Kawasaki.",
             "候補":[json.dumps({"name":schema["name"],"arguments":{"district":"Kawasaki","service_id":1}}),
                    json.dumps({"name":schema["name"],"arguments":{"district":"Kawasaki","service_id":2}}),
                    "I cannot search."],
             "資料":[{"識別子":"schema","本文":json.dumps(schema)}]}
        result = 判断(q, 支援=支援設定())
        self.assertEqual((result["採用"] or {}).get("ラベル"),"A")
        self.assertTrue(any(a["関係"]=="参照関係寄与:宣言ツール適合"
                            for a in result["支援観測"]["能力根拠"]))
        q["候補"].reverse()
        self.assertEqual(判断(q, 支援=支援設定())["採用"]["ラベル"],"C")
        q["問い"] = "Find repair shops in Kawasaki."
        self.assertIsNone(判断(q, 支援=支援設定())["採用"])

    def test_tool_role_type_and_missing_controls(self):
        import json
        schema={"name":"plan_transport","description":"Plan transport between cities.",
                "parameters":{"type":"object","properties":{
                    "origin":{"type":"string"},"destination":{"type":"string"},
                    "transport_type":{"type":"string","enum":["bus","train"]}},
                    "required":["origin","destination","transport_type"]}}
        opts=[json.dumps({"name":"plan_transport","arguments":{
            "origin":"Osaka","destination":"Tokyo","transport_type":"train"}}),
            json.dumps({"name":"plan_transport","arguments":{
            "destination":"Osaka","origin":"Tokyo","transport_type":"train"}}),
            "Which transport type do you prefer?"]
        q={"問い":"Plan transport from Osaka to Tokyo by train.","候補":opts,
           "資料":[{"識別子":"tool","本文":json.dumps(schema)}]}
        self.assertEqual(判断(q,支援=支援設定())["採用"]["ラベル"],"A")
        q["問い"]="Plan transport from Osaka to Tokyo."
        self.assertEqual(判断(q,支援=支援設定())["採用"]["ラベル"],"C")
        q["候補"]=[opts[0],opts[0],opts[1]]
        q["問い"]="Plan transport from Osaka to Tokyo by train."
        self.assertIsNone(判断(q,支援=支援設定())["採用"])
