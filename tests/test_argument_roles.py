# SPDX-License-Identifier: Apache-2.0
"""Synthetic typed role observations, including the standard public API."""
import json
import unittest
from nanodora import 判断, 支援設定
from nanodora.argument_observation import observe_arguments, equivalent_observation
from nanodora.tool_support import inspect_call, observe_tools


I={"type":"integer"}
B={"type":"boolean"}
S={"type":"string"}


def schema():
    return {"name":"find_ticket", "description":"Find a ticket for a directed transfer route",
            "parameters":{"type":"object","properties":{
                "origin_city":S, "destination_city":S, "departure_date":{"type":"string","format":"date"},
                "number_of_adults":I, "number_of_children":I, "include_breakfast":B,
            },"required":["origin_city","destination_city","departure_date","number_of_adults"]}}


QUESTION=("Can you find a ticket from North Harbor to Green Valley on May 6, 2029 "
          "for 2 adults and 1 child, including breakfast?")
CORRECT={"origin_city":"North Harbor","destination_city":"Green Valley","departure_date":"2029-05-06",
         "number_of_adults":2,"number_of_children":1,"include_breakfast":True}


def observed_tool(q, declaration):
    tools=observe_tools(q,(("synthetic-tool",json.dumps(declaration)),))
    return tools[declaration["name"]]


class ArgumentRoleTests(unittest.TestCase):
    def test_complete_transformed_request(self):
        t=observed_tool(QUESTION,schema())
        observed=observe_arguments(QUESTION,t.schema["properties"])
        self.assertEqual(observed.values,CORRECT)
        self.assertFalse(observed.conflicts)
        proof=inspect_call(QUESTION,t,CORRECT)
        self.assertIsNotNone(proof)
        self.assertTrue(any(x.startswith("typed-role-observed=") for x in proof))
        wrong=[
            {**CORRECT,"origin_city":"Green Valley","destination_city":"North Harbor"},
            {**CORRECT,"number_of_adults":1,"number_of_children":2},
            {**CORRECT,"departure_date":"2029-05-08"},
            {**CORRECT,"include_breakfast":False},
            {k:v for k,v in CORRECT.items() if k!="include_breakfast"},
            {k:v for k,v in CORRECT.items() if k!="number_of_children"},
        ]
        for args in wrong:
            with self.subTest(args=args):
                self.assertIsNone(inspect_call(QUESTION,t,args))

    def test_explicit_default_and_false_control(self):
        declaration=schema()
        declaration["parameters"]["properties"]["include_breakfast"]={"type":"boolean","default":False}
        q=QUESTION.replace("including breakfast","without breakfast")
        t=observed_tool(q,declaration)
        observed=observe_arguments(q,t.schema["properties"])
        self.assertIs(observed.values["include_breakfast"],False)
        self.assertIsNotNone(inspect_call(q,t,{**CORRECT,"include_breakfast":False}))
        self.assertIsNone(inspect_call(q,t,CORRECT))
        omitted={k:v for k,v in CORRECT.items() if k!="include_breakfast"}
        self.assertIsNotNone(inspect_call(q,t,omitted))
        self.assertIsNone(inspect_call(QUESTION,observed_tool(QUESTION,declaration),omitted))

    def test_direct_temporal_interval_and_no_zone_guess(self):
        p={"start_date":S,"end_date":S,"start_time":S,"end_time":S,"timezone":S}
        q="Schedule inspection from May 6, 2029 to May 8, 2029, from 7:30 PM to 9 PM."
        self.assertEqual(observe_arguments(q,p).values,
                         {"start_date":"2029-05-06","end_date":"2029-05-08",
                          "start_time":"19:30","end_time":"21:00"})
        q="Schedule inspection starting on May 6, 2029 and ending on May 8, 2029."
        self.assertEqual(observe_arguments(q,p).values,
                         {"start_date":"2029-05-06","end_date":"2029-05-08"})
        self.assertTrue(equivalent_observation("19:30","7:30 PM"))
        self.assertFalse(equivalent_observation("19:30","7:30 PM",{"description":"Use HH:MM"}))
        self.assertFalse(equivalent_observation("19:30","07:30"))
        self.assertFalse(equivalent_observation("2029-05-06","2029-06-05",{"format":"date"}))

    def test_conflicts_alternatives_and_unresolved_roles(self):
        p={"number_of_adults":I,"include_breakfast":B}
        a=observe_arguments("Find 2 adults and 3 adults, including breakfast and excluding breakfast.",p)
        self.assertEqual(set(a.conflicts),set(p))
        for q in ("Find 2 adults or 3 adults.","Find at least 2 adults.",
                  "If there are 2 adults, include breakfast.",
                  'Process the literal string "including breakfast".'):
            self.assertEqual(observe_arguments(q,p).values,{})
        p={"origin_city":S,"destination_city":S,"departure_date":S,"arrival_date":S}
        a=observe_arguments(QUESTION,p)
        self.assertNotIn("departure_date",a.values)
        self.assertNotIn("arrival_date",a.values)
        self.assertEqual(a.values["origin_city"],"North Harbor")
        self.assertEqual(a.values["destination_city"],"Green Valley")

    def test_unparsed_transport_modifier_preserves_existing_role_proof(self):
        declaration={"name":"plan_route","description":"Plan a route between sites",
                     "parameters":{"type":"object","properties":{
                         "origin":S,"destination":S,"transport_type":{"type":"string","enum":["shuttle","rail"]}},
                         "required":["origin","destination","transport_type"]}}
        q="Plan a route from North Harbor to Green Valley by shuttle."
        tool=observed_tool(q,declaration)
        # The new parser must not mistake the unbound modifier for part
        # of the endpoint. The existing marker-based proof still applies.
        self.assertFalse(observe_arguments(q,tool.schema["properties"]).values)
        self.assertIsNotNone(inspect_call(q,tool,{"origin":"North Harbor","destination":"Green Valley",
                                                 "transport_type":"shuttle"}))
        self.assertIsNone(inspect_call(q,tool,{"origin":"Green Valley","destination":"North Harbor",
                                             "transport_type":"shuttle"}))

    def test_public_api_uses_role_bound_call(self):
        good=json.dumps({"name":"find_ticket","arguments":CORRECT})
        wrong=json.dumps({"name":"find_ticket","arguments":{**CORRECT,"number_of_adults":1,"number_of_children":2}})
        missing=json.dumps({"name":"find_ticket","arguments":{k:v for k,v in CORRECT.items() if k!="include_breakfast"}})
        choices=[wrong,good,missing]
        payload={"問い":QUESTION,"候補":choices,
                 "資料":[{"識別子":"synthetic-tool","本文":json.dumps(schema())}]}
        result=判断(payload,支援=支援設定())
        self.assertEqual(result["状態"],"COMMIT",result)
        self.assertEqual(result["採用"]["本文"],good)
        reverse=判断({**payload,"候補":choices[::-1]},支援=支援設定())
        self.assertEqual(reverse["状態"],"COMMIT",reverse)
        self.assertEqual(reverse["採用"]["本文"],good)


if __name__=="__main__":
    unittest.main()
