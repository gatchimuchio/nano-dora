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

    def test_web_standard_provider_and_transport_boundary(self):
        from nanodora import Web検索供給器
        self.assertIsNotNone(支援設定(外部通信=True).参照供給器)
        queries=[]
        def host(q,n):
            queries.append(q)
            return [{"url":"https://example.org/record","title":"Moons",
                     "text":"Mars has two moons, Phobos and Deimos."}]
        provider=Web検索供給器(host)
        with self.assertRaises(ValueError):
            支援設定(provider)
        request=dict(self.request,候補=self.request["候補"][::-1])
        result=判断(request,支援=支援設定(provider,外部通信=True,最大回復回数=1))
        self.assertEqual(result["採用"]["ラベル"],"B")
        self.assertGreater(len(queries),0)
        self.assertTrue(all("Which planet has the moons" not in q for q in queries))
        self.assertTrue(any(r["由来"]=="https://example.org/record" for r in result["支援観測"]["参照"]))
        bad=Web検索供給器(lambda q,n:[{"url":"https://example.org/record","title":"x","text":"x","answer":"A"}])
        refs,diagnostic=観測セッション(支援設定(bad,外部通信=True),"unrelated").検索診断("term")
        self.assertEqual(refs,())
        self.assertEqual(diagnostic.状態,"失敗")

    def test_acquired_formula_and_no_answer_values_in_web_search(self):
        from nanodora import Web検索供給器
        # Arbitrary synthetic relation, not a hardcoded physical formula.
        equation="u = 3 * v - w\nu: result length [m]\nv: input length [m]\nw: correction length [m]"
        q={"問い":"Given input length = 5 m and correction length = 200 cm. Calculate result length in m.",
           "候補":["13 m","17 m"]}
        queries=[]
        def host(query,n):
            queries.append(query)
            return [{"url":"https://example.org/formula","title":"equation","text":equation}]
        config=支援設定(Web検索供給器(host),外部通信=True,最大回復回数=1)
        result=判断(q,支援=config)
        self.assertEqual(result["採用"]["本文"],"13 m")
        self.assertEqual(queries,["result length input length correction length equation units"])
        self.assertTrue(any(x["関係"]=="参照関係寄与:参照式演算" for x in result["支援観測"]["能力根拠"]))
        q["候補"].reverse()
        self.assertEqual(判断(q,支援=config)["採用"]["ラベル"],"B")

    def test_formula_dimension_inverse_and_conflict(self):
        from nanodora.formula_support import read_equations, read_request, compute
        source="x = 2 * a + b\nx: total distance [m]\na: first distance [m]\nb: second distance [m]"
        equation=read_equations("source",source)[0]
        q="Given total distance = 14 m and second distance = 4 m. Find first distance in m."
        self.assertEqual(compute(equation,read_request(q)).value,5)
        self.assertIsNone(compute(equation,read_request(q.replace("4 m","4 s"))))
        req={"問い":q,"候補":["5 m","10 m"],"資料":[{"識別子":"one","本文":source}]}
        self.assertEqual(判断(req,支援=支援設定())["採用"]["本文"],"5 m")
        req["資料"].append({"識別子":"two","本文":source.replace("2 *","1 *")})
        self.assertIsNone(判断(req,支援=支援設定())["採用"])

    def test_evaluation_reference_policy(self):
        import sys
        from pathlib import Path
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks/core-support"))
        try:
            from reference_policy import validate
            for cohort in ("when2call","evalsafe","paperclip","omni","hle","symmetry"):
                with self.assertRaises(ValueError):
                    validate(cohort,"live",open_web_diagnostic=True)
            with self.assertRaises(ValueError):
                validate("mmlu","live")
            report=validate("mmlu","live",open_web_diagnostic=True)
            self.assertEqual(report["measurement_class"],"external-reference-diagnostic")
            self.assertFalse(report["official_web_authorization"])
        finally:
            sys.path.pop(0)

    def test_scope_metadata_not_erased(self):
        from nanodora import Web検索供給器
        row={"url":"https://example.org/scoped","title":"Fictional world",
             "text":"Mars has two moons, Phobos and Deimos."}
        provider=Web検索供給器(lambda q,n:[dict(row,scope="fictional scenario")])
        result=判断(self.request,支援=支援設定(provider,外部通信=True,最大回復回数=1))
        self.assertIsNone(result["採用"])
        provider=Web検索供給器(lambda q,n:[dict(row,published="2020-01-01")])
        result=判断(self.request,支援=支援設定(provider,外部通信=True,最大回復回数=1))
        self.assertEqual(result["採用"]["本文"],"Mars")

    def test_formula_decimal_literals_are_exact(self):
        from fractions import Fraction
        from nanodora.formula_support import _parse,_eval
        value,_=_eval(_parse("0.1234567890123456789"),{}, {})
        self.assertEqual(value,Fraction("0.1234567890123456789"))
        with self.assertRaises(ValueError):
            _parse("1e9000000000")

    def test_working_memory_drives_missing_premise_search(self):
        from nanodora import Web検索供給器
        queries=[]
        def web(q,n):
            queries.append(q)
            if q=="sensor device classification":
                return [{"url":"https://example.org/classes","title":"Classes","text":"All sensors are devices."}]
            if q=="a 1":
                return [{"url":"https://example.org/object","title":"A-1","text":"A-1 is a sensor."}]
            return []
        config=支援設定(Web検索供給器(web),外部通信=True,最大回復回数=3)
        request={"問い":"Which object is a device?","候補":["A-1","B-2"]}
        result=判断(request,支援=config)
        self.assertEqual(result["採用"]["本文"],"A-1")
        self.assertIn("sensor device classification",queries)
        self.assertGreater(result["支援観測"]["推論作業記憶"]["proof_reuse"],0)
        self.assertEqual(result["支援観測"]["推論作業記憶"]["missing_premise_requests"],1)
        self.assertGreaterEqual(len(result["支援観測"]["能力根拠"][0]["根拠"]),2)
        # A subsequent judgment using the same provider must not inherit
        # cached answer, proof or retrieved state.
        config.参照供給器.search=lambda q,n:[]
        next_result=判断(request,支援=config)
        self.assertIsNone(next_result["採用"])
        self.assertEqual(next_result["支援観測"]["推論作業記憶"]["sources"],0)

    def test_working_memory_invalidates_proofs_on_new_evidence(self):
        from nanodora.reasoning_memory import 推論作業記憶
        from nanodora.fact_graph import Proposition
        target=Proposition("a-1","member","device")
        m=推論作業記憶((target,))
        m.observe([参照記録("a","A-1","A-1 is a sensor.","fixture","fixture")])
        self.assertFalse(m.prove(target).supported)
        self.assertEqual(m.missing_query(),"sensor device classification")
        m.observe([参照記録("b","Sensors","All sensors are devices.","fixture","fixture")])
        self.assertTrue(m.prove(target).supported)
        self.assertFalse(m.prove(target,{"a"}).supported)
        m.observe([参照記録("c","Sensors","No sensors are devices.","fixture","fixture")])
        self.assertTrue(m.prove(target).contradicted)
        self.assertEqual(m.snapshot()["revision"],3)

    def test_equation_memory_chain_and_scope(self):
        q={"問い":"Given input length = 5 m and correction length = 2 m. Calculate result length in m.",
           "候補":["13 m","17 m"],"資料":[
               {"識別子":"one","本文":"x = 3*v\nx: intermediate length [m]\nv: input length [m]"},
               {"識別子":"two","本文":"u = z - w\nu: result length [m]\nz: intermediate length [m]\nw: correction length [m]"}]}
        result=判断(q,支援=支援設定())
        self.assertEqual(result["採用"]["本文"],"13 m")
        trace=result["支援観測"]["能力根拠"][0]["根拠"]
        self.assertTrue(any("intermediate length = 15" in t for t in trace))
        q["候補"].reverse()
        self.assertEqual(判断(q,支援=支援設定())["採用"]["ラベル"],"B")
        q["資料"][1]["本文"]=q["資料"][1]["本文"].replace("intermediate length [m]","intermediate length [s]")
        self.assertIsNone(判断(q,支援=支援設定())["採用"])

    def test_equation_memory_simultaneous_and_conflict(self):
        from nanodora.equation_memory import compute_network
        from nanodora.formula_support import read_equations,read_request
        source="x + y = u\nx - y = v\nx: result length [m]\ny: remaining length [m]\nu: total length [m]\nv: difference length [m]"
        request=read_request("Given total length = 10 m and difference length = 4 m. Calculate result length in m.")
        equations=read_equations("source",source)
        self.assertEqual(compute_network(equations,request).value,7)
        self.assertIsNone(compute_network(equations[:1],request))
        other=read_equations("other",source.replace("x - y = v","x - y = 2*v"))
        self.assertIsNone(compute_network(equations+other,request))
        self.assertIsNone(compute_network(read_equations("source",source.replace("x - y = v","2*x + 2*y = v")),request))

    def test_logic_memory_multistep_conjunction_and_refutation(self):
        q={"問い":"A-1 is active. A-1 is connected. If A-1 is active and A-1 is connected, then A-1 is ready. If A-1 is ready, then B-2 is enabled. Which statement follows?",
           "候補":["B-2 is disabled","B-2 is enabled"]}
        result=判断(q,支援=支援設定())
        self.assertEqual(result["採用"]["本文"],"B-2 is enabled")
        trace=result["支援観測"]["能力根拠"][0]["根拠"]
        self.assertEqual(len(trace),4)
        missing=dict(q,問い=q["問い"].replace("A-1 is connected. ",""))
        self.assertIsNone(判断(missing,支援=支援設定())["採用"])
        conflict=dict(q,問い=q["問い"].replace("Which statement","A-1 is not ready. Which statement"))
        self.assertIsNone(判断(conflict,支援=支援設定())["採用"])
        q["候補"].reverse()
        self.assertEqual(判断(q,支援=支援設定())["採用"]["ラベル"],"A")

    def test_logic_memory_source_rule_and_negative_closure(self):
        from nanodora.logic_memory import LogicMemory,parse_text,literal
        a,ar=parse_text("a","A-1 is not open. B-2 is active.")
        b,br=parse_text("b","If A-1 is not open or C-3 is ready, then B-2 is safe.")
        result=LogicMemory(a+b,ar+br).close()
        self.assertTrue(result.get(literal("B-2 is safe")))
        self.assertFalse(result.get(literal("C-3 is ready")))
        self.assertFalse(result.get(literal("B-2 is not safe")))
        self.assertFalse(result.get(literal("A-1 is open")))
        self.assertEqual({r.source for r in result[literal("B-2 is safe")]},{"a","b"})
        # Disjunction's independent alternative remains valid after original
        # antecedent contradiction, unlike an AND rule.
        c,cr=parse_text("c","A-1 is open. C-3 is ready.")
        result=LogicMemory(a+b+c,ar+br+cr).close()
        self.assertEqual({r.source for r in result[literal("B-2 is safe")]},{"b","c"})
        self.assertEqual(parse_text("q","Hypothetical example. A-1 is open."),((),()))

    def test_logic_memory_acquires_rule_as_original_reference(self):
        q={"問い":"A-1 is active. Which statement follows?",
           "候補":["A-1 is ready","A-1 is locked"]}
        record=参照記録("rule","Rule","If A-1 is active, then A-1 is ready.","fixture","fixture")
        r=判断(q,支援=支援設定(文書参照供給器([record]),最大回復回数=1))
        self.assertEqual(r["採用"]["本文"],"A-1 is ready")
        self.assertTrue(any(x["関係"]=="参照関係寄与:論理記憶" for x in r["支援観測"]["能力根拠"]))

    def test_equation_memory_retrieves_missing_equation(self):
        from nanodora import Web検索供給器
        queries=[]
        def search(q,n):
            queries.append(q)
            if q.startswith("result length"):
                return [{"url":"https://example.org/result","title":"Result","text":"u = z - w\nu: result length [m]\nz: intermediate length [m]\nw: correction length [m]"}]
            if q.startswith("intermediate length"):
                return [{"url":"https://example.org/intermediate","title":"Intermediate","text":"x = 3*v\nx: intermediate length [m]\nv: input length [m]"}]
            return []
        req={"問い":"Given input length = 5 m and correction length = 2 m. Calculate result length in m.","候補":["13 m","17 m"]}
        r=判断(req,支援=支援設定(Web検索供給器(search),外部通信=True,最大回復回数=2))
        self.assertEqual(r["採用"]["本文"],"13 m")
        self.assertEqual(len(queries),2)
        self.assertEqual(r["支援観測"]["検索状態"]["MISSING_EQUATION_QUERY"],1)
        self.assertFalse(any(any(c.isdigit() for c in q) for q in queries))

    def test_semantic_memory_open_predicate_and_passive_voice(self):
        r=参照記録("r","Fixture","Instrument A developed the procedure. Instrument B did not develop the procedure.","fixture","fixture")
        config=支援設定(文書参照供給器([r]),最大回復回数=1)
        q={"問い":"Who developed the procedure?","候補":["Instrument B","Instrument A"]}
        result=判断(q,支援=config)
        self.assertEqual(result["採用"]["本文"],"Instrument A")
        self.assertTrue(any(x["関係"]=="参照関係寄与:意味関係記憶" for x in result["支援観測"]["能力根拠"]))
        q["問い"]="What was developed by Instrument A?"
        q["候補"]=["the instrument","the procedure"]
        self.assertEqual(判断(q,支援=config)["採用"]["ラベル"],"B")

    def test_semantic_memory_explicit_object_definition_and_false(self):
        r=参照記録("r","Fixture","Module A regulates flow. A regulator is a control device. The pump is not stopped.","fixture","fixture")
        config=支援設定(文書参照供給器([r]),最大回復回数=1)
        for q,options,answer in [
            ("What does Module A regulate?",["pressure","flow"],"flow"),
            ("Which of the following best describes a regulator?",["a control device","a display device"],"a control device"),
            ("Which statement is false?",["The pump is stopped","The pump is running"],"The pump is stopped")
        ]:
            result=判断({"問い":q,"候補":options},支援=config)
            self.assertEqual(result["採用"]["本文"],answer)

    def test_semantic_memory_web_anchor_and_audit(self):
        from nanodora import Web検索供給器
        calls=[]
        def search(q,n):
            calls.append(q)
            if q=="module A regulate":
                return [{"url":"https://example.org/fixture","title":"Regulation","text":"Module A regulates flow."}]
            return []
        result=判断({"問い":"What does Module A regulate?","候補":["pressure","flow"]},
                  支援=支援設定(Web検索供給器(search),外部通信=True,最大回復回数=2))
        self.assertEqual(result["採用"]["本文"],"flow")
        self.assertEqual(calls[0],"module A regulate")
        self.assertGreaterEqual(result["支援観測"]["推論作業記憶"]["semantic_clauses"],1)
        self.assertEqual(result["支援観測"]["検索状態"]["SEMANTIC_QUERY"],1)
        self.assertTrue(any("Module A regulates flow." in w for x in result["支援観測"]["能力根拠"] for w in x["根拠"]))
        # A second question starts an independent memory, not a cached answer.
        result=判断({"問い":"What does Module B regulate?","候補":["pressure","flow"]},
                  支援=支援設定(Web検索供給器(search),外部通信=True,最大回復回数=1))
        self.assertIsNone(result["採用"])
        self.assertEqual(result["支援観測"]["推論作業記憶"]["semantic_clauses"],0)

    def test_registered_specialist_reconnects_existing_calculation(self):
        import sys
        from pathlib import Path
        root=Path(__file__).resolve().parents[1]/"benchmarks"
        sys.path.insert(0,str(root/"mmlu-pro"))
        sys.path.insert(0,str(root/"core-support"))
        from specialist_module import SpecialistCalculations
        cfg=支援設定(文書参照供給器(()),登録能力=(SpecialistCalculations(),))
        q={"問い":"Find the derivative of f(x) = x^3 + 2x^2 - 4x + 1 with respect to x.",
           "候補":["3x^2 + 4x - 4","3x^2 + 2x - 4","x^3 + 4x - 4"]}
        r=判断(q,支援=cfg)
        self.assertEqual(r["採用"]["本文"],q["候補"][0])
        self.assertEqual(r["支援観測"]["推論作業記憶"]["module_evaluations"],1)
        self.assertEqual(r["支援観測"]["検索実行回数"],0)
        self.assertTrue(any("polynomial_derivative" in t for x in r["支援観測"]["能力根拠"] for t in x["根拠"]))
        q["候補"].reverse()
        self.assertEqual(判断(q,支援=cfg)["採用"]["ラベル"],"C")
        unresolved=判断({"問い":"What does Module A regulate?","候補":["pressure","flow"]},支援=cfg)
        self.assertIsNone(unresolved["採用"])
        self.assertEqual(unresolved["支援観測"]["推論作業記憶"]["module_observations"],0)

    def test_registered_module_working_memory_and_projection(self):
        from nanodora import 命題観測
        class Calculation:
            名前="memory-fixture"
            版="1"
            def 記憶観測(self,q,c,memory):
                self.assertions(memory)
                value=memory.導出("intermediate",(q,),lambda:("12",))
                proof=memory.導出("verified",c,lambda:memory.参照("intermediate"),依存=("intermediate",))
                # Original option whitespace must survive the projection.
                return (命題観測(next(x for x in c if x.strip()==proof[0]),("synthetic verified intermediate",)),)
            def assertions(self,memory):
                if memory.履歴():
                    raise AssertionError("memory leaked across judgments")
        cfg=支援設定(登録能力=(Calculation(),))
        q={"問い":"A machine operates steadily.\nWhat is its total?","候補":[" 12 ","15"]}
        for options,label in ((q["候補"],"A"),(list(reversed(q["候補"])),"B")):
            result=判断({**q,"候補":options},支援=cfg)
            self.assertEqual(result["採用"]["ラベル"],label)
            m=result["支援観測"]["推論作業記憶"]
            self.assertEqual((m["module_steps"],m["module_step_reuse"]),(2,1))

    def test_derivation_memory_conflicts_and_isolation(self):
        from nanodora.reasoning_memory import 推論作業記憶
        m=推論作業記憶()
        a=m.module_memory(("a","1"))
        b=m.module_memory(("b","1"))
        with self.assertRaises(ValueError):
            a.導出("future",(),lambda:(),依存=("missing",))
        self.assertEqual(a.導出("base",("x",),lambda:("1",)),("1",))
        self.assertEqual(a.導出("base",("x",),lambda:self.fail("not reused")),("1",))
        with self.assertRaises(ValueError):
            a.導出("base",("y",),lambda:("2",))
        with self.assertRaises(TypeError):
            a.導出("mutable",(),lambda:["2"])
        self.assertFalse(b.履歴())
        self.assertFalse(推論作業記憶().module_memory(("a","1")).履歴())

    def test_module_projection_rejects_substitution_and_ambiguity(self):
        from nanodora.arithmetic_compiler import 能力HDSコンパイラ
        from nanodora.module_contract import _projection, 能力観測作用, 命題観測
        from nanodora.reasoning_memory import 推論作業記憶
        from dataclasses import replace
        from minidora.模型 import 文脈付き言語状態
        q="What is the total?"
        cs=(" 12 ","15")
        bundle=能力HDSコンパイラ().問題コンパイル束(q,cs)
        self.assertIsNone(_projection(bundle,q,tuple(reversed(cs))))
        class Calculation:
            名前="binding-fixture"
            版="1"
            def 観測(self,q,c):
                return (命題観測(c[0],("fixture",)),)
        action=能力観測作用(q,cs,(Calculation(),),推論作業記憶(),bundle)
        q_state,expected,_=action.projection
        context=文脈付き言語状態(q_state)
        self.assertEqual(set(action.評価群(context,tuple(expected.items()))),{"A"})
        changed=tuple((k,replace(v,識別子="wrong")) for k,v in expected.items())
        self.assertFalse(action.評価群(context,changed))
        ambiguous=("12"," 12 ")
        dup=能力HDSコンパイラ().問題コンパイル束(q,ambiguous)
        self.assertIsNone(_projection(dup,q,ambiguous))

    def test_registered_supplied_state_and_working_memory(self):
        import sys
        from pathlib import Path
        root=Path(__file__).resolve().parents[1]/"benchmarks"
        sys.path.insert(0,str(root/"decision-index"))
        sys.path.insert(0,str(root/"core-support"))
        from document_module import SuppliedStateReasoning
        q={"問い":"What is the recorded temperature?","候補":["10: ten degrees","20: twenty degrees"],
           "資料":[{"識別子":"document","本文":"Temperature: 20"}],"形式":"choice"}
        cfg=支援設定(登録資料能力=(SuppliedStateReasoning(),))
        r=判断(q,支援=cfg)
        self.assertEqual(r["採用"]["ラベル"],"B")
        self.assertTrue(any("recorded_field" in t for x in r["支援観測"]["能力根拠"] for t in x["根拠"]))
        self.assertEqual(r["支援観測"]["検索実行回数"],0)
        self.assertEqual(r["支援観測"]["推論作業記憶"]["module_steps"],2)
        q["候補"].reverse()
        self.assertEqual(判断(q,支援=cfg)["採用"]["ラベル"],"A")
        q["資料"][0]["本文"]="Temperature: 10"
        self.assertEqual(判断(q,支援=cfg)["採用"]["ラベル"],"B")
        q["資料"][0]["本文"]="Temperature: 10\nTemperature: 20"
        self.assertIsNone(判断(q,支援=cfg)["採用"])

    def test_registered_document_scope_and_conflict(self):
        from nanodora import 命題観測
        class Reader:
            版="1"
            def __init__(self,name,choice):
                self.名前=name
                self.choice=choice
            def 資料観測(self,q,c,refs,kind,memory):
                return (命題観測(self.choice,("synthetic observation",)),)
        a=Reader("a","20")
        b=Reader("b","10")
        q={"問い":"What is the temperature?","候補":["10","20"],
           "資料":[{"識別子":"log","本文":"Temperature: 20"}]}
        self.assertIsNone(判断(q,支援=支援設定(登録資料能力=(a,b)))["採用"])
        self.assertIsNone(判断(q,支援=支援設定(登録資料能力=(b,)))["採用"])
        with self.assertRaises(ValueError):
            支援設定(登録資料能力=(a,),計算=False)
        with self.assertRaises(入力不正):
            判断({**q,"形式":"unsupported"},支援=支援設定(登録資料能力=(a,)))
        with self.assertRaises(入力不正):
            判断(q,支援=支援設定(文書参照供給器(()),登録資料能力=(a,)))
        with self.assertRaises(入力不正):
            判断({**q,"資料":[]},支援=支援設定(外部通信=True))
        q.pop("資料")
        r=判断(q,支援=支援設定(登録資料能力=(a,)))
        self.assertEqual(r["支援観測"]["推論作業記憶"]["module_observations"],0)

    def test_registered_reader_requires_verification_of_weak_tool_gap(self):
        import json
        from nanodora import 命題観測
        class Reader:
            名前="independent-reader"
            版="1"
            def __init__(self,observed=None):
                self.observed=observed
            def 資料観測(self,q,c,refs,kind,memory):
                return (命題観測(self.observed,("verified relation",)),) if self.observed else ()
        req={"問い":"Plan transport from Osaka to Tokyo.",
             "候補":[json.dumps({"name":"plan_transport","arguments":{"origin":"Osaka","destination":"Tokyo","transport_type":"train"}}),
                     "Which transport type do you prefer?","I cannot plan transport."],
             "資料":[{"識別子":"schema","本文":json.dumps({"name":"plan_transport","description":"Plan transport between cities.",
                 "parameters":{"type":"object","properties":{"origin":{"type":"string"},"destination":{"type":"string"},
                 "transport_type":{"type":"string","enum":["bus","train"]}},"required":["origin","destination","transport_type"]}})}]}
        self.assertEqual(判断(req,支援=支援設定())["採用"]["本文"],req["候補"][1])
        self.assertIsNone(判断(req,支援=支援設定(登録資料能力=(Reader(),)))["採用"])
        self.assertEqual(判断(req,支援=支援設定(登録資料能力=(Reader(req["候補"][1]),)))["採用"]["本文"],req["候補"][1])
        req["問い"]="Plan transport from Osaka to Tokyo by train."
        self.assertEqual(判断(req,支援=支援設定(登録資料能力=(Reader(),)))["採用"]["本文"],req["候補"][0])

    def test_registered_document_projection_checks_entire_state(self):
        from nanodora.module_contract import 資料能力観測作用, 命題観測
        from nanodora.arithmetic_compiler import 能力HDSコンパイラ
        from nanodora.reasoning_memory import 推論作業記憶
        from minidora.模型 import 文脈付き言語状態
        from dataclasses import replace
        class Reader:
            名前="scope-fixture"
            版="1"
            def 資料観測(self,q,c,refs,kind,memory):
                return (命題観測(c[0],("fixture",)),)
        q="What is the temperature?"
        cs=("20","10")
        refs=(参照記録("log","record","Temperature: 20","fixture","fixture"),)
        compiler=能力HDSコンパイラ()
        bundle=compiler.問題コンパイル束(q,cs)
        action=資料能力観測作用(q,cs,(Reader(),),推論作業記憶(),bundle,refs,"choice",compiler)
        action.observations()
        question,expected,_=action.projection
        context=文脈付き言語状態(question,参照状態=action.expected_references)
        self.assertEqual(set(action.評価群(context,tuple(expected.items()))),{"A"})
        self.assertFalse(action.評価群(replace(context,参照状態=()),tuple(expected.items())))
        wrong=replace(action.expected_references[0],表層="Temperature: 10")
        self.assertFalse(action.評価群(replace(context,参照状態=(wrong,)),tuple(expected.items())))

    def test_source_compilation_memory_preserves_exact_source_and_judgment_isolation(self):
        from nanodora import 資料構文化記憶
        import sys
        from pathlib import Path
        root=Path(__file__).resolve().parents[1]/"benchmarks"
        sys.path.insert(0,str(root/"decision-index"))
        sys.path.insert(0,str(root/"core-support"))
        from document_module import SuppliedStateReasoning
        memory=資料構文化記憶(4)
        cfg=支援設定(登録資料能力=(SuppliedStateReasoning(),),資料構文化メモリ=memory)
        q={"問い":"What is the recorded temperature?","候補":["10: ten degrees","20: twenty degrees"],
           "資料":[{"識別子":"document","本文":"Temperature: 20"}]}
        r=判断(q,支援=cfg)
        baseline=判断(q,支援=支援設定(登録資料能力=(SuppliedStateReasoning(),)))
        self.assertEqual(r["採用"],baseline["採用"])
        self.assertEqual(r["理由"],baseline["理由"])
        self.assertGreater(r["支援観測"]["資料構文化記憶"]["compiled"],0)
        q["候補"].reverse()
        r=判断(q,支援=cfg)
        self.assertEqual(r["採用"]["ラベル"],"A")
        self.assertEqual(r["支援観測"]["資料構文化記憶"]["compiled"],0)
        self.assertGreater(r["支援観測"]["資料構文化記憶"]["reused"],0)
        self.assertEqual(r["支援観測"]["推論作業記憶"]["module_evaluations"],1)
        q["資料"][0]["本文"]="Temperature: 10"
        r=判断(q,支援=cfg)
        self.assertEqual(r["採用"]["ラベル"],"B")
        self.assertGreater(r["支援観測"]["資料構文化記憶"]["compiled"],0)
        with self.assertRaises(ValueError):
            支援設定(外部通信=True,資料構文化メモリ=memory)

    def test_source_memory_mutation_eviction_and_context(self):
        from nanodora import 資料構文化記憶
        m=資料構文化記憶(1)
        value,reused=m.compile("source",True,lambda:{"nested":[1]})
        self.assertFalse(reused)
        value["nested"].append(2)
        v,reused=m.compile("source",True,lambda:self.fail("expected reuse"))
        self.assertTrue(reused)
        self.assertEqual(v,{"nested":[1]})
        v["nested"].append(3)
        self.assertEqual(m.compile("source",True,lambda:self.fail("expected reuse"))[0],{"nested":[1]})
        self.assertFalse(m.compile("source",False,lambda:{"nested":[4]})[1])
        self.assertFalse(m.compile("source",True,lambda:{"nested":[5]})[1])

    def test_wide_supplied_state_requires_global_proof_and_every_candidate(self):
        import sys
        from pathlib import Path
        root=Path(__file__).resolve().parents[1]/"benchmarks"
        sys.path.insert(0,str(root/"decision-index"))
        sys.path.insert(0,str(root/"core-support"))
        from document_module import SuppliedStateReasoning,judge_wide
        from nanodora import 資料構文化記憶
        cfg=支援設定(登録資料能力=(SuppliedStateReasoning(),),資料構文化メモリ=資料構文化記憶())
        q={"問い":"What is the recorded temperature?","候補":[f"{i}: {i} degrees" for i in range(31)],
           "資料":[{"識別子":"document","本文":"Temperature: 29"}],"形式":"choice"}
        r=judge_wide(q,cfg)
        self.assertEqual((r["status"],r["choice"]),("COMMIT",29))
        self.assertEqual(r["observations"]["wide_candidates_verified"],31)
        self.assertEqual(r["observations"]["wide_windows_verified"],2)
        q["候補"].reverse()
        self.assertEqual(judge_wide(q,cfg)["choice"],1)
        q["資料"][0]["本文"]="Temperature: 29\nTemperature: 2"
        self.assertEqual(judge_wide(q,cfg)["status"],"SUSPEND")
        q["候補"][0]=q["候補"][1]
        self.assertEqual(judge_wide(q,cfg)["status"],"SUSPEND")

    def test_registered_modules_disagree_without_voting(self):
        from nanodora import 命題観測
        class Calculation:
            版="1"
            def __init__(self,name,text):
                self.名前=name
                self.text=text
            def 観測(self,q,c):
                return (命題観測(self.text,("synthetic observation",)),)
        a=Calculation("test-a","8")
        b=Calculation("test-b","7")
        req={"問い":"What is 3 + 5?","候補":["7","8"]}
        cfg=支援設定(登録能力=(a,b))
        self.assertIsNone(判断(req,支援=cfg)["採用"])
        with self.assertRaises(ValueError):
            支援設定(登録能力=(a,a))
        with self.assertRaises(ValueError):
            支援設定(登録能力=(a,),計算=False)
        class Outside(Calculation):
            def 観測(self,q,c):
                return (命題観測("unlisted",("synthetic",)),)
        with self.assertRaises(ValueError):
            判断(req,支援=支援設定(登録能力=(Outside("outside",""),)))

    def test_nonapplicable_module_keeps_web_and_memory(self):
        class NoCalculation:
            名前="empty"
            版="1"
            def 観測(self,q,c):
                return ()
        r=判断(self.request,支援=支援設定(文書参照供給器([self.record]),登録能力=(NoCalculation(),),最大回復回数=1))
        self.assertEqual(r["採用"]["本文"],"Mars")
        self.assertEqual(r["支援観測"]["推論作業記憶"]["module_evaluations"],1)

    def test_semantic_memory_scope_and_contradiction(self):
        from nanodora.semantic_memory import parse_text,parse_clause
        self.assertFalse(parse_text("f","If the motor is active, the pump is running."))
        self.assertFalse(parse_text("f","The motor may regulate flow."))
        self.assertFalse(parse_text("f","The titration curves shown in illustrate the choice of a suitable indicator."))
        self.assertFalse(parse_text("f","Genomic analysis has also become useful in this field."))
        self.assertFalse(parse_text("f","A valve has been open."))
        self.assertEqual(len(parse_text("f","Matter occupies space and has mass.")),2)
        q={"問い":"What does Module A regulate?","候補":["pressure","flow"]}
        def decide(text):
            r=参照記録("r","Fixture",text,"fixture","fixture")
            return 判断(q,支援=支援設定(文書参照供給器([r]),最大回復回数=1))["採用"]
        self.assertIsNone(decide("Module A regulated flow."))
        self.assertIsNone(decide("Module B regulates flow."))
        self.assertIsNone(decide("Module A regulates flow. Module A does not regulate flow."))
        self.assertIsNone(decide("Module A regulates flow. Module A regulates pressure."))
        self.assertEqual(decide("Module A regulates flow.")["本文"],"flow")
