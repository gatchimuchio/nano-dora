# SPDX-License-Identifier: Apache-2.0
"""Independent synthetic tests of declared tool constraints and argument data."""
import json
import unittest

from nanodora.schema_contract import valid_value, observe_named_slots
from nanodora.tool_support import _type_ok, inspect_call, observe_tools


PROPERTIES={
    "enabled":{"type":"boolean"},
    "note":{"type":"string","maxLength":80},
    "tags":{"type":"array","items":{"type":"string"},"minItems":2,"uniqueItems":True},
    "limits":{"type":"object","properties":{"floor":{"type":"integer","minimum":0},
                                           "ceiling":{"type":"integer","maximum":10}},
              "required":["floor","ceiling"],"additionalProperties":False},
    "clear":{"type":["string","null"]},
}
SCHEMA={"type":"object","properties":PROPERTIES,"required":["enabled","tags","limits"]}
DECL={"name":"set_profile","description":"Set profile controls and values","parameters":SCHEMA}
ARGS={"enabled":True,"note":"do not email or send","tags":["alpha","beta"],
      "limits":{"floor":2,"ceiling":8},"clear":None}
QUESTION='Please set the profile with enabled=true, note="do not email or send", tags=["alpha","beta"], limits={"floor":2,"ceiling":8}, clear=null.'
 

class SchemaContractTests(unittest.TestCase):
    def test_union_const_and_combination(self):
        self.assertTrue(_type_ok(None,{"type":"null"}))
        self.assertTrue(_type_ok(None,{"type":["string","null"]}))
        self.assertFalse(_type_ok(True,{"type":["string","null"]}))
        self.assertTrue(valid_value("red",{"enum":["red","blue"]}))
        self.assertFalse(valid_value("Red",{"const":"red"}))
        self.assertFalse(valid_value(True,{"enum":[1]}))
        overlap={"oneOf":[{"type":"integer"},{"type":"number"}]}
        self.assertFalse(valid_value(3,overlap))
        self.assertTrue(valid_value(3.5,overlap))
        self.assertTrue(valid_value(4,{"allOf":[{"type":"integer"},{"minimum":2},{"maximum":4}]}))
        self.assertFalse(valid_value(5,{"allOf":[{"type":"integer"},{"minimum":2},{"maximum":4}]}))
        self.assertTrue(valid_value("x",{"anyOf":[{"type":"integer"},{"type":"string"}]}))
        self.assertFalse(valid_value("x",{"type":"string","not":{"const":"x"}}))

    def test_nested_required_dependency_and_map(self):
        obj={"type":"object","properties":{"name":{"type":"string"},"enabled":{"type":"boolean"},
                  "level":{"type":"integer","minimum":0,"maximum":8}},
             "required":["name"],"dependentRequired":{"enabled":["level"]},"additionalProperties":False}
        self.assertTrue(valid_value({"name":"unit","enabled":True,"level":3},obj))
        self.assertFalse(valid_value({"name":"unit","enabled":True},obj))
        self.assertFalse(valid_value({"name":"unit","enabled":True,"level":9},obj))
        self.assertFalse(valid_value({"name":"unit","undeclared":1},obj))
        mapping={"type":"object","properties":{},"additionalProperties":{"type":"number","minimum":0}}
        self.assertTrue(valid_value({"north":2,"south":3.5},mapping))
        self.assertFalse(valid_value({"north":-2},mapping))
        self.assertFalse(valid_value({"north":True},mapping))

    def test_conditional_object_and_array_constraints(self):
        mode={"type":"object","properties":{"mode":{"enum":["basic","advanced"]},
                                            "limit":{"type":"integer","minimum":1}},
              "required":["mode"],"if":{"properties":{"mode":{"const":"advanced"}},"required":["mode"]},
              "then":{"required":["limit"]},"additionalProperties":False}
        self.assertTrue(valid_value({"mode":"basic"},mode))
        self.assertTrue(valid_value({"mode":"advanced","limit":3},mode))
        self.assertFalse(valid_value({"mode":"advanced"},mode))
        seq={"type":"array","prefixItems":[{"type":"string"},{"type":"integer"}],
             "items":False,"minItems":2,"maxItems":2}
        self.assertTrue(valid_value(["alpha",2],seq))
        self.assertFalse(valid_value([2,"alpha"],seq))
        self.assertFalse(valid_value(["alpha",2,3],seq))
        contains={"type":"array","items":{"type":"integer"},"uniqueItems":True,
                  "contains":{"minimum":3},"minContains":2}
        self.assertTrue(valid_value([1,3,4],contains))
        self.assertFalse(valid_value([1,2,3],contains))
        self.assertFalse(valid_value([1,3,3],contains))

    def test_number_and_pattern_bounds_fail_closed(self):
        self.assertTrue(valid_value(0.3,{"type":"number","multipleOf":0.1}))
        self.assertFalse(valid_value(0.31,{"type":"number","multipleOf":0.1}))
        self.assertFalse(valid_value(1,{"type":"number","exclusiveMinimum":1}))
        self.assertTrue(valid_value("AB123",{"type":"string","pattern":"^[A-Z]{2}[0-9]{3}$"}))
        self.assertFalse(valid_value("A123",{"type":"string","pattern":"^[A-Z]{2}[0-9]{3}$"}))
        self.assertFalse(valid_value("aaaa",{"type":"string","pattern":"(a+)+"}))
        self.assertFalse(valid_value(1,{"type":"integer","$ref":"https://invalid.example/schema"}))
        self.assertFalse(valid_value(1,{"anyOf":[{"type":"integer"},{"type":"unsupported"}]}))
        self.assertFalse(valid_value({"a":1},{"type":"object","required":"a"}))

    def test_named_assignment_data_and_scope(self):
        slots=observe_named_slots(QUESTION,PROPERTIES)
        self.assertEqual(slots.values,ARGS)
        self.assertEqual(slots.conflicts,())
        self.assertNotIn("not email",slots.outer)
        tool=observe_tools(QUESTION,[("synthetic",json.dumps(DECL))])["set_profile"]
        self.assertTrue(inspect_call(QUESTION,tool,ARGS))
        self.assertIsNone(inspect_call(QUESTION,tool,{**ARGS,"tags":["beta","alpha"]}))
        self.assertIsNone(inspect_call(QUESTION,tool,{**ARGS,"note":"DO NOT EMAIL OR SEND"}))
        self.assertIsNone(inspect_call(QUESTION,tool,{k:v for k,v in ARGS.items() if k!="clear"}))
        self.assertIsNone(inspect_call("If necessary, "+QUESTION,tool,ARGS))
        self.assertIsNone(inspect_call(QUESTION+" enabled=false.",tool,ARGS))
        self.assertEqual(observe_named_slots("Please set date: 2027-01-03.",
                         {"date":{"type":"string"}}).conflicts,())

    def test_explicit_request_and_advanced_schema_on_public_api(self):
        from nanodora import 判断, 支援設定
        q='Call set_profile with arguments: '+json.dumps(ARGS)
        good=json.dumps({"name":"set_profile","arguments":ARGS})
        wrong=json.dumps({"name":"set_profile","arguments":{**ARGS,"limits":{"floor":2,"ceiling":99}}})
        tool=observe_tools(q,[("synthetic",json.dumps(DECL))])["set_profile"]
        self.assertTrue(inspect_call(q,tool,ARGS))
        self.assertIsNone(inspect_call(q,tool,{**ARGS,"limits":{"floor":2,"ceiling":99}}))
        for candidates in ((good,wrong),(wrong,good)):
            result=判断({"問い":q,"候補":list(candidates),"資料":[{"識別子":"synthetic","本文":json.dumps(DECL)}]},
                        支援=支援設定())
            self.assertEqual(result["状態"],"COMMIT",result)
            self.assertEqual(result["採用"]["本文"],good)


if __name__=="__main__":
    unittest.main()
