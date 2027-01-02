# SPDX-License-Identifier: Apache-2.0
import json
import unittest
from nanodora.scientific_natural_r32 import MODELS, find_scientific_natural_r32 as science
from nanodora.finite_table_relations import prove, inline_proof
from nanodora.nested_tool_frames import compile_nested
from nanodora.tool_support import observe_tools

class ScientificComposition(unittest.TestCase):
    def test_all_models_unique(self):
        self.assertEqual(len(MODELS),40)
        self.assertEqual(len({x[2].name for x in MODELS}),len(MODELS))
    def test_composition(self):
        q="A static incompressible fluid has density = 1000 kg/m^3, gravitational acceleration = 10 m/s^2, depth = 2 m. What is the gauge pressure?"
        options=("10000 Pa","20000 Pa","40000 Pa")
        p=science(q,options)
        self.assertEqual(p[0][0],1)
        self.assertEqual(science(q,options[::-1])[0][1:],p[0][1:])
        self.assertEqual(science(q.replace("density = 1000 kg/m^3, ",""),options),())
        self.assertEqual(science(q.replace("depth = 2 m","depth = 2 kg"),options),())
        self.assertEqual(science(q.replace("depth = 2 m","depth = 2 m, depth = 3 m"),options),())
        self.assertEqual(science(q,("20000 Pa","20000 Pa")),())
    def test_permutation(self):
        a="A sinusoidal voltage has peak voltage = 10 V. What is the rms voltage?"
        self.assertEqual(science(a,("7.071067811865475 V","10 V"))[0][0],0)
        q="A fixed amount of ideal gas at constant pressure has initial volume = 1 m^3, initial absolute temperature = 300 K, final absolute temperature = 600 K. What is the final volume?"
        self.assertEqual(science(q,("2 m^3","1 m^3"))[0][0],0)
        q2="A fixed amount of ideal gas at constant pressure has final absolute temperature = 600 K, initial volume = 1 m^3, initial absolute temperature = 300 K. What is the final volume?"
        self.assertEqual(science(q2,("2 m^3","1 m^3"))[0][0],0)
        q3="Two independent events has first event probability = 0.5, second event probability = 0.2. What is the joint probability?"
        self.assertEqual(science(q3,("0.1","0.7"))[0][0],0)

class FiniteRelations(unittest.TestCase):
    data="| Name | Cost | State |\n| --- | --- | --- |\n| A | 10 USD | open |\n| B | 20 USD | closed |\n| C | 30 USD | open |"
    def test_operations(self):
        cases=[
            ("What is the sum of Cost in the table?", "60 USD"),
            ("What is the average of Cost in the table where State = open?", "20 USD"),
            ("What is the minimum of Cost in the table?", "10 USD"),
            ("What is the maximum of Cost in the table?", "30 USD"),
            ("What is the median of Cost in the table?", "20 USD"),
            ("What is the range of Cost in the table?", "20 USD"),
            ("How many rows in the table where State = open and Cost >= 20 USD?", "1"),
            ("What is the distinct count of State in the table?", "2"),
            ("What is the State in the table where Name = B?", "closed"),
            ("Which Name has the highest Cost in the table?", "C"),
            ("What is the ratio of Cost between C and A in the table by Name?", "3"),
            ("What is the difference of Cost between B and A in the table by Name?", "10 USD"),
            ("All rows in the table satisfy Cost > 5 USD?", "yes"),
        ]
        for q,correct in cases:
            with self.subTest(q=q):
                args=(("ledger",self.data),)
                a=prove(q,(correct,"unrelated"),args)
                self.assertEqual(a[0],0)
                self.assertEqual(prove(q,("unrelated",correct),args),(1,a[1]))
                self.assertEqual(inline_proof(self.data+"\n"+q,(correct,"unrelated"))[0],0)
    def test_rejections(self):
        q="What is the sum of Cost in the table?"
        self.assertIsNone(prove(q,("60 USD","40 USD"),(("a",self.data),("b",self.data))))
        self.assertIsNone(prove(q,("60 USD","40 USD"),(("a",self.data.replace("30 USD","30 EUR")),)))
        self.assertIsNone(prove(q,("60 USD","40 USD"),(("a",self.data.replace("30 USD","unknown")),)))
        self.assertIsNone(prove(q,("60 USD","60 USD"),(("a",self.data),)))
        self.assertIsNone(prove("What is the Name in the table where State = open?",("A","C"),(("a",self.data),)))

class NestedTools(unittest.TestCase):
    def test_nested(self):
        declaration={"name":"submit","description":"submit address record","parameters":{
            "type":"object","properties":{"address":{"type":"object","properties":{"city":{"type":"string"},"number":{"type":"integer"}},"required":["city","number"],"additionalProperties":False}},"required":["address"],"additionalProperties":False}}
        tools=observe_tools("",(("s",json.dumps(declaration)),))
        q='Call submit with address.city = "Osaka", address.number = 12'
        record=compile_nested(q,tools)
        self.assertEqual(record[1],{"address":{"city":"Osaka","number":12}})
        for bad in (q.replace("12",'"12"'), q.split(",")[0],q+', address.city = "Tokyo"',q+', address.other = 5',q+" then call other"):
            self.assertIsNone(compile_nested(bad,tools))
