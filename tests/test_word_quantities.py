import json
import unittest
from nanodora import 判断,支援設定
from nanodora.word_quantities import cardinal
from nanodora.argument_observation import observe_arguments
from nanodora.tool_support import inspect_call,observe_tools


class WordQuantityTests(unittest.TestCase):
    def test_cardinals_and_partial_rejection(self):
        for written,value in (("zero",0),("sixteen",16),("twenty-one",21),
                              ("one hundred and twenty-three",123),
                              ("two thousand four hundred and nine",2409),
                              ("nine hundred ninety-nine thousand nine hundred ninety-nine",999999)):
            self.assertEqual(cardinal(written),value,written)
        for written in ("one million","zero thousand","two point five","one hundred and",
                        "one two","minus two","two and three"):
            self.assertIsNone(cardinal(written),written)

    def test_explicit_field_and_schema_description_roles(self):
        p={"qty":{"type":"integer","description":"Number of crates."},
           "shelf_count":{"type":"integer"},
           "rack_id":{"type":"integer"}}
        o=observe_arguments("Reserve twenty-one crates and three shelves.",p)
        self.assertEqual(o.values,{"qty":21,"shelf_count":3})
        self.assertFalse(o.conflicts)
        self.assertEqual(observe_arguments("Reserve 4 crates.",p).values,{"qty":4})
        self.assertEqual(observe_arguments("Reserve crates, quantity of crates is forty-two.",p).values,{"qty":42})
        self.assertNotIn("qty",observe_arguments("Reserve one million three crates.",p).values)
        self.assertNotIn("qty",observe_arguments("Reserve minus three crates.",p).values)
        self.assertNotIn("rack_id",observe_arguments("Reserve rack id is twenty-one.",p).values)
        self.assertIn("qty",observe_arguments("Reserve twenty-one crates and 22 crates.",p).conflicts)
        self.assertNotIn("qty",observe_arguments("Reserve twenty-one crates or twenty-two crates.",p).values)
        collision={**p,"requested":{"type":"integer","description":"Number of crates."}}
        self.assertNotIn("qty",observe_arguments("Reserve twenty-one crates.",collision).values)
        self.assertNotIn("requested",observe_arguments("Reserve twenty-one crates.",collision).values)

    def test_schema_constraint_and_candidate_independent_call(self):
        declaration={"name":"reserve_crates","description":"Reserve shipping crates.",
                     "parameters":{"type":"object","properties":{
                         "qty":{"type":"integer","minimum":1,"maximum":50,
                                "description":"Number of crates."}},"required":["qty"]}}
        q="Reserve twenty-one crates."
        material=json.dumps(declaration)
        tool=observe_tools(q,(("schema",material),))["reserve_crates"]
        self.assertTrue(inspect_call(q,tool,{"qty":21}))
        self.assertIsNone(inspect_call(q,tool,{"qty":20}))
        self.assertIsNone(inspect_call(q,tool,{"qty":51}))
        self.assertIsNone(inspect_call("Reserve zero crates.",tool,{"qty":0}))
        c=[json.dumps({"name":"reserve_crates","arguments":{"qty":n}}) for n in (20,21)]
        reply=判断({"問い":q,"候補":c,"資料":[{"識別子":"schema","本文":material}]},支援=支援設定())
        self.assertEqual(reply["状態"],"COMMIT",reply)
        self.assertEqual(reply["採用"]["本文"],c[1])


if __name__=="__main__":
    unittest.main()
