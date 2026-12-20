"""Synthetic, source-bound composition checks; no benchmark answers."""
import unittest
from nanodora.definition_memory import describe, request, parse_definitions, DefinitionGraph
from nanodora import 判断, 支援設定, 文書参照供給器
from minidora.参照 import 参照記録

class CompositionalDefinitions(unittest.TestCase):
    def test_operand_roles(self):
        self.assertEqual(describe("the ratio of input to output"),describe("input divided by output"))
        self.assertNotEqual(describe("the ratio of output to input"),describe("input divided by output"))
        self.assertEqual(describe("the product of supply and demand"),describe("demand multiplied by supply"))
        self.assertEqual(describe("the sum of volume and area"),describe("area plus volume"))
        self.assertNotEqual(describe("difference between intake and exhaust"),describe("exhaust minus intake"))
        self.assertNotEqual(describe("difference between intake and exhaust"),describe("difference between exhaust and intake"))
        self.assertIsNone(describe("ratio of input to output if hot"))

    def test_full_definition_choices_and_conflict(self):
        q="What is transfer coefficient?"
        choices=("Transfer coefficient is input divided by output.",
                 "Transfer coefficient is output divided by input.",
                 "Transfer coefficient is input multiplied by output.")
        r=request(q,choices)
        self.assertIsNotNone(r)
        graph=DefinitionGraph(parse_definitions("source","Transfer coefficient: ratio of input to output."))
        self.assertEqual(set(graph.evidence(r,choices)),{choices[0]})
        self.assertFalse(graph.evidence(r,choices,{"other"}))
        reverse=choices[::-1]
        self.assertEqual(set(graph.evidence(request(q,reverse),reverse)),{choices[0]})
        self.assertIsNone(request(q,("Other coefficient is input divided by output.",*choices[1:])))
        conflict=DefinitionGraph((*parse_definitions("source","Transfer coefficient: ratio of input to output."),
                   *parse_definitions("new","Transfer coefficient is not defined as input divided by output.")))
        self.assertFalse(conflict.evidence(r,choices))

    def test_hds_witness(self):
        q="What is the ratio of input to output called?"
        c=["transfer coefficient","load factor","operating margin"]
        record=参照記録("d","Glossary","Transfer coefficient: input divided by output.","synthetic independent test","test")
        out=判断({"問い":q,"候補":c},支援=支援設定(文書参照供給器((record,))))
        self.assertEqual(out["状態"],"COMMIT",out)
        self.assertEqual(out["採用"]["本文"],c[0])
        self.assertTrue(any("定義関係記憶" in e["関係"] for e in out["支援観測"]["能力根拠"]))

if __name__=="__main__":unittest.main()
