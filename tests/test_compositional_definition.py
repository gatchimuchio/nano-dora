import unittest
from nanodora import 判断,支援設定,文書参照供給器
from minidora.参照 import 参照記録
from nanodora.definition_memory import describe,request,parse_definitions,DefinitionGraph


class CompositionalDefinitionTests(unittest.TestCase):
    def test_voice_and_roles(self):
        canonical=describe("production of a signal by a sensor")
        self.assertEqual(canonical.relation,"event:process:produce")
        self.assertEqual(canonical,describe("the process in which a sensor produces a signal"))
        self.assertEqual(canonical,describe("the process in which a signal is produced by a sensor"))
        for text in (
            "production of a sensor by a signal",
            "production of a signal",
            "production of a weak signal by a sensor",
            "production of a signal by a sensor when powered",
            "production of a signal by a sensor with an amplifier",
            "the reaction in which a sensor produces a signal",
        ):
            self.assertNotEqual(canonical,describe(text))
        self.assertNotEqual(describe("removal of a payload from rack A"),describe("removal of a payload from rack B"))
        self.assertNotEqual(describe("transport of a payload to rack A"),describe("transport of a payload into rack A"))
        self.assertNotEqual(describe("transport of a payload with a cable"),describe("transport of a payload via a cable"))

    def test_purpose_and_quantity_relationships(self):
        self.assertEqual(describe("a device for measuring chamber pressure"),
                         describe("a device used to measure chamber pressure"))
        self.assertNotEqual(describe("an instrument for measuring chamber pressure"),
                            describe("a device for measuring chamber pressure"))
        self.assertNotEqual(describe("a device designed to measure chamber pressure"),
                            describe("a device that measures chamber pressure"))
        self.assertNotEqual(describe("ability of a membrane to absorb water"),
                            describe("tendency of a membrane to absorb water"))
        derivative=describe("instantaneous rate of change of payload position with respect to elapsed time")
        self.assertEqual(derivative,describe("derivative of payload position with respect to elapsed time"))
        self.assertNotEqual(derivative,describe("rate of change of payload position with respect to elapsed time"))
        self.assertNotEqual(derivative,describe("change in payload position divided by change in elapsed time"))
        self.assertNotEqual(derivative,describe("derivative of elapsed time with respect to payload position"))
        self.assertEqual(describe("square of edge length"),describe("edge length squared"))
        self.assertNotEqual(describe("square of edge length"),describe("square root of edge length"))
        self.assertEqual(describe("reciprocal of cycle duration"),describe("one divided by cycle duration"))
        self.assertEqual(describe("absolute difference between height and width"),describe("absolute difference between width and height"))

    def test_existing_change_and_transfer_grammar_compatible(self):
        self.assertEqual(describe("conversion of a liquid into a gas"),
                         describe("the process in which a liquid is converted into a gas"))
        self.assertEqual(describe("transfer of a payload from rack A to rack B"),
                         describe("the process in which a payload is transferred from rack A to rack B"))

    def test_retrieved_definition_conflict_and_public_api(self):
        q="Which of the following is defined as the process in which a sensor produces a signal?"
        c=["Process Alpha","Process Beta","Process Gamma"]
        req=request(q,c)
        self.assertIsNotNone(req)
        self.assertFalse(any(x.lower() in req.query for x in c))
        sources=["Process Alpha: production of a signal by a sensor.",
                 "Process Beta: production of a sensor by a signal."]
        def graph(lines):
            return DefinitionGraph(d for i,s in enumerate(lines) for d in parse_definitions(str(i),s))
        self.assertEqual(set(graph(sources).evidence(req,c)),{c[0]})
        self.assertFalse(graph(sources[1:]).evidence(req,c))
        self.assertFalse(graph(sources+["Process Gamma: production of a signal by a sensor."]).evidence(req,c))
        self.assertFalse(graph(sources+["Process Alpha is not defined as production of a signal by a sensor."]).evidence(req,c))
        r=参照記録("r","synthetic operation glossary",sources[0],"independent test","test")
        result=判断({"問い":q,"候補":c},支援=支援設定(文書参照供給器((r,))))
        self.assertEqual(result["状態"],"COMMIT",result)
        self.assertEqual(result["採用"]["本文"],c[0])
        self.assertTrue(any("定義関係記憶" in e["関係"] for e in result["支援観測"]["能力根拠"]))
        self.assertEqual(result["支援観測"]["推論作業記憶"]["route:definition"],1)

    def test_description_selection_with_complete_roles(self):
        q="Which of the following best describes Process Alpha?"
        c=("production of a signal by a sensor","production of a sensor by a signal")
        req=request(q,c)
        self.assertIsNotNone(req)
        self.assertEqual(req.mode,"description")
        self.assertEqual(set(DefinitionGraph(parse_definitions("r","Process Alpha is the process in which a sensor produces a signal.")).evidence(req,c)),{c[0]})


if __name__=="__main__":
    unittest.main()
