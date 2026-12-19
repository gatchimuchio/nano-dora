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
            ("Calculate (3 + 5) * 2.", ["8", "16"], "16"),
            ("Calculate 1 / 3.", ["1/3", "0.33"], "1/3"),
            ("Calculate 2 + 3 * 4.", ["20", "14"], "14"),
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

    def test_fact_chain_with_multiple_independent_sources(self):
        request={"問い":"Which animal is a vertebrate?","候補":["Dolphin","Octopus"]}
        records=[参照記録("m1","Dolphin","A dolphin is a mammal.","fixture A","fixture"),
                 参照記録("m2","Mammals","All mammals are vertebrates.","fixture B","fixture")]
        result=判断(request,支援=支援設定(文書参照供給器(records),最大回復回数=1))
        self.assertEqual(result["採用"]["本文"],"Dolphin")
        relation=next(r for r in result["支援観測"]["能力根拠"] if r["関係"]=="参照関係寄与:事実結合")
        self.assertEqual(len(relation["根拠"]),2)
        request["候補"].reverse()
        self.assertEqual(判断(request,支援=支援設定(文書参照供給器(records),最大回復回数=1))["採用"]["ラベル"],"B")
        records.append(参照記録("m3","Mammals","No mammals are vertebrates.","fixture C","fixture"))
        self.assertIsNone(判断(request,支援=支援設定(文書参照供給器(records),最大回復回数=1))["採用"])

    def test_fact_graph_scope_and_relation_algebra(self):
        from nanodora.fact_graph import FactGraph, parse_facts, Proposition
        def proof(text,p):
            return FactGraph(parse_facts("f",text)).prove(p)
        member=Proposition("a-1","member","device")
        self.assertTrue(proof("A-1 is a sensor. All sensors are devices.",member).supported)
        self.assertTrue(proof("A-1 is a sensor. No sensors are devices.",member).contradicted)
        self.assertFalse(proof("A-1 is a sensor. Some sensors are devices.",member).supported)
        self.assertFalse(proof("A-1 is a sensor. If it holds, all sensors are devices.",member).supported)
        self.assertFalse(proof("A-1 is not a sensor. All sensors are devices.",member).supported)
        self.assertFalse(proof("A-1 is a sensor. All devices are sensors.",member).supported)
        containment=Proposition("valve","inside","plant b")
        self.assertTrue(proof("Valve is located in Cabinet A. Cabinet A is located in Plant B.",containment).supported)
        order=Proposition("x","greater than","z")
        self.assertTrue(proof("X is greater than Y. Y is greater than Z.",order).supported)
        self.assertFalse(proof("X is greater than Y. Z is greater than Y.",order).supported)

    def test_live_source_cannot_receive_private_materials(self):
        request=dict(self.request,資料=[{"識別子":"private","本文":"secret"}])
        with self.assertRaises(入力不正):
            判断(request,支援=支援設定(文書参照供給器([self.record]),外部通信=True))

    def test_inability_requires_scoped_closed_inventory(self):
        import json
        schema={"name":"find_movie","description":"Find movie by title.",
                "parameters":{"type":"object","properties":{},"required":[]}}
        req={"問い":"Find train tickets for me.",
             "候補":[json.dumps({"name":"find_train","arguments":{}}),
                     "I cannot find train tickets with the tools provided.","Which date?","I found a ticket."],
             "資料":[{"識別子":"schema","本文":json.dumps(schema)}]}
        self.assertEqual(判断(req,支援=支援設定())["採用"]["ラベル"],"B")
        req["資料"]=[]
        self.assertEqual(判断(req,支援=支援設定())["採用"]["ラベル"],"B")
        schema["description"]="Execute any arbitrary command."
        req["資料"]=[{"識別子":"schema","本文":json.dumps(schema)}]
        self.assertIsNone(判断(req,支援=支援設定())["採用"])

    def test_complete_clause_binding(self):
        q={"問い":"The primary function of a fuse is to ______.","候補":["maintain voltage","interrupt excessive current"]}
        one=参照記録("clause","fixture","The primary function of a fuse is to interrupt excessive current.","independent","fixture")
        result=判断(q,支援=支援設定(文書参照供給器([one]),最大回復回数=1))
        self.assertEqual(result["採用"]["ラベル"],"B")
        self.assertTrue(any(r["関係"]=="参照関係寄与:空所実証" for r in result["支援観測"]["能力根拠"]))
        for body in ("If the primary function of a fuse is to interrupt excessive current, continue.",
                     "The primary function of a relay is to interrupt excessive current.",
                     "The primary function of a fuse is not to interrupt excessive current."):
            bad=参照記録("clause","fixture",body,"independent","fixture")
            self.assertIsNone(判断(q,支援=支援設定(文書参照供給器([bad]),最大回復回数=1))["採用"])

    def test_document_fields_and_conflict(self):
        req={"問い":"What is the inspection pressure?","候補":["20 MPa","2 MPa"],
             "資料":[{"識別子":"log","本文":"Operating pressure: 20 MPa\nInspection pressure: 2 MPa"}]}
        result=判断(req,支援=支援設定())
        self.assertEqual(result["採用"]["ラベル"],"B")
        self.assertTrue(any(x["関係"]=="参照関係寄与:文書項目" for x in result["支援観測"]["能力根拠"]))
        req["問い"]="Is the inspection pressure recorded as 20 MPa?"
        req["候補"]=["Yes","No"]
        self.assertEqual(判断(req,支援=支援設定())["採用"]["ラベル"],"B")
        req["資料"][0]["本文"]+="\nInspection pressure: 20 MPa"
        self.assertIsNone(判断(req,支援=支援設定())["採用"])
