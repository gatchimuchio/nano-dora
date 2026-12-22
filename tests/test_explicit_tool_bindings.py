# SPDX-License-Identifier: Apache-2.0
import json
import unittest

from nanodora import 判断, 支援設定
from nanodora.explicit_tool_bindings import observe_explicit_call, same_arguments
from nanodora.tool_support import observe_tools, inspect_call


class ExplicitToolBindingTests(unittest.TestCase):
    def tool(self, q, name="configure_widget"):
        declaration={
            "name":name,"description":"Configure a widget",
            "parameters":{"type":"object","properties":{
                "enabled":{"type":"boolean"},"retries":{"type":"integer"},
                "label":{"type":"string"},
                "settings":{"type":"object","properties":{
                    "level":{"type":"integer"},"active":{"type":"boolean"}
                },"required":["level","active"]},
            },"required":["enabled","retries"]},
        }
        return declaration,observe_tools(q,(("tool",json.dumps(declaration)),))[name]

    def test_boolean_and_field_assignments(self):
        q='Call configure_widget with arguments: enabled=false, retries=3.'
        _,tool=self.tool(q)
        self.assertIsNotNone(inspect_call(q,tool,{"enabled":False,"retries":3}))
        for args in ({"enabled":True,"retries":3},{"enabled":0,"retries":3},
                     {"enabled":False,"retries":4},{"enabled":False,"retries":3,"label":"extra"},
                     {"retries":3}):
            self.assertIsNone(inspect_call(q,tool,args))

    def test_nested_data_remains_data_and_roles_are_exact(self):
        q=('Please use configure_widget with parameters: '
           '{"enabled":true,"retries":4,"label":"do not replace or remove",'
           '"settings":{"level":2,"active":false}}')
        _,tool=self.tool(q)
        args={"enabled":True,"retries":4,"label":"do not replace or remove",
              "settings":{"level":2,"active":False}}
        self.assertIsNotNone(inspect_call(q,tool,args))
        self.assertIsNone(inspect_call(q,tool,{**args,"settings":{"level":4,"active":False}}))
        self.assertIsNone(inspect_call(q,tool,{**args,"retries":2}))
        _,other=self.tool(q,"configure_other")
        self.assertIsNone(inspect_call(q,other,args))

    def test_ambiguous_or_malformed_explicit_data_has_no_approximation(self):
        for data in (
            '{"enabled":false,"enabled":true,"retries":3}',
            'enabled=false, retries=3, retries=4',
            '{"enabled":false,"retries":3} or use another tool',
            'enabled=false, retries=3,',
            '{"enabled":false,"retries":3,"label":NaN}',
            'enabled=false, retries=1e999',
            'enabled=false,retries="3" trailing command',
        ):
            q="Call configure_widget with arguments: "+data
            observed=observe_explicit_call(q)
            self.assertIsNotNone(observed)
            self.assertIsNone(observed.arguments,q)
            _,tool=self.tool(q)
            self.assertIsNone(inspect_call(q,tool,{"enabled":False,"retries":3}))

    def test_no_explicit_intent_from_negation_or_examples(self):
        for q in (
            'Do not call configure_widget with arguments: enabled=true, retries=3',
            'For example, call configure_widget with arguments: enabled=true, retries=3',
            'If testing, call configure_widget with arguments: enabled=true, retries=3',
        ):
            self.assertIsNone(observe_explicit_call(q))

    def test_json_type_boundary(self):
        self.assertTrue(same_arguments({"a":[False,3]},{"a":[False,3.0]}))
        self.assertFalse(same_arguments({"a":[False,3]},{"a":[0,3]}))
        self.assertFalse(same_arguments({"a":[False,3]},{"a":[3,False]}))
        self.assertFalse(same_arguments({"a":3},{"a":"3"}))

    def test_public_api_explicit_call(self):
        question='Call configure_widget with arguments: enabled=false, retries=3'
        declaration,_=self.tool(question)
        candidates=[json.dumps({"name":"configure_widget","arguments":a}) for a in (
            {"enabled":True,"retries":3},{"enabled":False,"retries":3},
            {"enabled":False,"retries":8})]
        result=判断({"問い":question,"候補":candidates,
                     "資料":[{"識別子":"tool","本文":json.dumps(declaration)}]},
                    支援=支援設定(計算=False))
        self.assertEqual(result["状態"],"COMMIT",result)
        self.assertEqual(result["採用"]["本文"],candidates[1])


if __name__=="__main__":
    unittest.main()
