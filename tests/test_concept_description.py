"""Synthetic definition relations; no evaluation items or labels."""
import unittest
from nanodora import 判断,支援設定,文書参照供給器
from minidora.参照 import 参照記録
from nanodora.definition_memory import describe,request,parse_definitions,DefinitionGraph

class ConceptDescriptions(unittest.TestCase):
    def graph(self,*lines):
        return DefinitionGraph(d for i,s in enumerate(lines) for d in parse_definitions(str(i),s))

    def test_complete_relative_constraints(self):
        expected=describe("a valve that contains a diaphragm and regulates flow")
        self.assertEqual(expected.relation,"concept:genus_differentiator")
        self.assertEqual(expected,describe("a valve which regulates flow and contains a diaphragm"))
        for different in ("a valve that contains a diaphragm",
                          "a valve that regulates flow and contains a spring",
                          "a pump that regulates flow and contains a diaphragm",
                          "a valve that contains a diaphragm or regulates flow",
                          "a valve which regulates flow only under pressure and contains a diaphragm"):
            self.assertNotEqual(expected,describe(different))
        self.assertEqual(describe("a type of valve that has a diaphragm"),describe("a kind of valve which has a diaphragm"))
        self.assertNotEqual(describe("a type of valve that has a diaphragm"),describe("a valve that has a diaphragm"))
        self.assertNotEqual(describe("a substance that can absorb water"),describe("a substance that absorbs water"))

    def test_closed_components(self):
        expected=describe("a device consisting of a pump, a turbine, and a controller")
        self.assertEqual(expected,describe("a device that consists of a turbine and a pump and a controller"))
        self.assertNotEqual(expected,describe("a device containing a turbine and a pump and a controller"))
        self.assertNotEqual(expected,describe("a device that consists of a turbine and a pump"))
        self.assertNotEqual(describe("a group of cells whose members transmit signals"),
                            describe("a group of cells that transmit signals"))

    def test_retrieved_concept_definition(self):
        q="Which of the following terms describes a valve which regulates flow and contains a diaphragm?"
        c=("Valve Omega","Valve Alpha","Valve Gamma")
        r=request(q,c)
        self.assertIsNotNone(r)
        self.assertNotIn("valve omega",r.query)
        refs=("Valve Omega is a valve that contains a diaphragm and regulates flow.",
              "Valve Alpha is a valve that contains a diaphragm and regulates pressure.")
        self.assertEqual(set(self.graph(*refs).evidence(r,c)),{c[0]})
        self.assertFalse(self.graph(refs[1]).evidence(r,c))
        self.assertFalse(self.graph(*refs,"Valve Gamma is a valve that regulates flow and contains a diaphragm.").evidence(r,c))
        self.assertFalse(self.graph(*refs,"Valve Omega is not defined as a valve that regulates flow and contains a diaphragm.").evidence(r,c))

    def test_explicit_alias_scope(self):
        q="What is the term for a valve which regulates flow and contains a diaphragm?"
        c=("Valve Omega","Valve Alpha")
        r=request(q,c)
        data=("Valve Omega is also known as Flow Gate.",
              "Flow Gate is a valve that contains a diaphragm and regulates flow.")
        evidence=self.graph(*data).evidence(r,c)
        self.assertEqual(set(evidence),{c[0]})
        self.assertEqual({w.source for w in evidence[c[0]]},{"0","1"})
        self.assertFalse(self.graph(data[1]).evidence(r,c))
        self.assertFalse(self.graph(*data).evidence(r,c,{"1"}).get(c[0]))
        self.assertFalse(self.graph(*data,"Flow Gate is also called Other Valve.").evidence(r,c))
        self.assertFalse(self.graph(*data,"Valve Omega is not also called Flow Gate.").evidence(r,c))
        self.assertFalse(self.graph(*data).evidence(r,("Valve Omega","Flow Gate")))
        self.assertFalse(self.graph(*data,"Valve Omega is not defined as a valve that contains a diaphragm and regulates flow.").evidence(r,c))

    def test_public_core_api(self):
        q="What is the term for a valve which regulates flow and contains a diaphragm?"
        c=["Valve Omega","Valve Alpha","Valve Gamma"]
        refs=(参照記録("r1","independent glossary","Valve Omega is a valve that contains a diaphragm and regulates flow.","synthetic source","test"),
              参照記録("r2","independent glossary","Valve Alpha is a valve that contains a diaphragm and regulates pressure.","synthetic source","test"))
        result=判断({"問い":q,"候補":c},支援=支援設定(文書参照供給器(refs)))
        self.assertEqual(result["状態"],"COMMIT",result)
        self.assertEqual(result["採用"]["本文"],c[0])
        self.assertTrue(any("定義関係記憶" in e["関係"] for e in result["支援観測"]["能力根拠"]))
        # Candidate order is not part of the proof.
        reverse=判断({"問い":q,"候補":c[::-1]},支援=支援設定(文書参照供給器(refs)))
        self.assertEqual(reverse["状態"],"COMMIT",reverse)
        self.assertEqual(reverse["採用"]["本文"],c[0])

if __name__=="__main__":unittest.main()
