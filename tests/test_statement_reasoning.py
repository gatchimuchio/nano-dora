import unittest
from nanodora import 判断,支援設定,文書参照供給器
from minidora.参照 import 参照記録
from nanodora.statement_reasoning import expression,request,TruthGraph,_source_statements
from nanodora.semantic_memory import parse_text
from nanodora.fact_graph import parse_facts
from nanodora.predicate_memory import parse_auxiliary


def graph(*sources):
    clauses=[];rules=[];facts=[];disjunctions=[]
    for i,source in enumerate(sources):
        key=str(i)
        clauses.extend(parse_text(key,source))
        nominal,rs=parse_auxiliary(key,source)
        additional,ds=_source_statements(key,source)
        clauses.extend(nominal)
        clauses.extend(additional)
        rules.extend(rs)
        facts.extend(parse_facts(key,source))
        disjunctions.extend(ds)
    return TruthGraph(clauses,rules,facts,disjunctions)


class StatementReasoningTests(unittest.TestCase):
    def test_full_compound_truth_requires_every_conjunct(self):
        q="Which of the following statements about the inspection sensor is correct?"
        c=("The inspection sensor is active and the inspection sensor has a cable",
           "The inspection sensor is active and the inspection sensor has a battery")
        r=request(q,c)
        self.assertIsNotNone(r)
        self.assertEqual(r.query,"inspection sensor")
        self.assertIsNone(graph("The inspection sensor is active.").select(r))
        g=graph("The inspection sensor is active.","The inspection sensor has a cable.")
        self.assertEqual(g.select(r)[0],0)
        self.assertEqual(len(g.select(r)[1]),2)
        self.assertEqual(g.select(request(q,c[::-1]))[0],1)
        self.assertIsNone(graph("The inspection sensor is active. The inspection sensor has a cable. The inspection sensor has a battery.").select(r))
        self.assertIsNone(graph("The inspection sensor is active. The inspection sensor has a cable. The inspection sensor does not have a cable.").select(r))

    def test_false_is_observed_refutation_not_absence(self):
        q="Which statement regarding the inspection sensor is false?"
        c=("The inspection sensor is active and the inspection sensor has a cable",
           "The inspection sensor is active and the inspection sensor has a battery")
        r=request(q,c)
        self.assertIsNone(graph("The inspection sensor is active. The inspection sensor has a cable.").select(r))
        g=graph("The inspection sensor is active. The inspection sensor does not have a battery.")
        self.assertEqual(g.select(r)[0],1)
        self.assertIsNone(graph("The inspection sensor is not active.").select(r))
        r=request("All of the following statements about the inspection sensor are true except",c)
        self.assertIsNotNone(r)
        self.assertEqual(g.select(r)[0],1)

    def test_source_disjunction_does_not_license_either_atom(self):
        p="The left switch is active"
        q="The right switch is active"
        disj=expression(p+" or "+q)
        g=graph(p+" or "+q+".")
        self.assertTrue(g.prove(disj).positive)
        self.assertFalse(g.prove(expression(p)).positive)
        self.assertFalse(g.prove(expression(q)).positive)
        conj=expression(p+" and "+q)
        self.assertFalse(g.prove(conj).positive)
        self.assertTrue(graph(p+" and "+q+".").prove(conj).positive)
        self.assertTrue(graph("The left switch is not active. The right switch is not active.").prove(disj).negative)
        self.assertTrue(graph(p+" or "+q+". The left switch is not active. The right switch is not active.").prove(disj).conflict)

    def test_scope_and_topic_boundaries(self):
        t="inspection sensor"
        self.assertIsNone(expression("The other sensor is active",t))
        self.assertIsNone(expression("The inspection sensor is active and has a cable or has a battery",t))
        self.assertIsNone(expression("If the inspection sensor is active, the inspection sensor has a cable",t))
        self.assertIsNone(expression("The inspection sensor might be active",t))
        self.assertIsNone(expression("The inspection sensor has a cable and a battery",t))
        self.assertEqual(expression("is active and has a cable",t).atoms,
                         expression("The inspection sensor is active and the inspection sensor has a cable",t).atoms)
        self.assertFalse(graph("If the inspection sensor is active, the inspection sensor has a cable.").prove(expression("The inspection sensor has a cable")).positive)

    def test_boolean_only_explicit_bound_claim(self):
        c=("Yes","No")
        r=request("Is the inspection sensor active?",c)
        self.assertIsNotNone(r)
        self.assertEqual(graph("The inspection sensor is not active.").select(r)[0],1)
        self.assertIsNone(graph().select(r))
        d=request("Does the inspection sensor have a cable?",c)
        self.assertIsNotNone(d)
        self.assertEqual(graph("The inspection sensor has a cable.").select(d)[0],0)
        self.assertIsNone(request("Is the inspection sensor active?",("Yes because it is charged","No")))
        self.assertIsNone(request("Is the inspection sensor probably active?",c))
        d=request("Is it true that the left switch is active and the right switch is active?",c)
        self.assertIsNotNone(d)
        self.assertEqual(graph("The right switch is not active.").select(d)[0],1)

    def test_public_api_source_bound_original_candidates(self):
        q="Which statement about the inspection sensor is correct?"
        c=["The inspection sensor is active","The inspection sensor is inactive"]
        ref=参照記録("synthetic","inspection specification","The inspection sensor is active.","independent synthetic test","test")
        result=判断({"問い":q,"候補":c},支援=支援設定(文書参照供給器((ref,))))
        self.assertEqual(result["状態"],"COMMIT",result)
        self.assertEqual(result["採用"]["本文"],c[0])
        self.assertTrue(any("複合命題証明" in e["関係"] for e in result["支援観測"]["能力根拠"]))
        self.assertEqual(result["支援観測"]["推論作業記憶"]["route:statement"],1)
        reverse=判断({"問い":q,"候補":c[::-1]},支援=支援設定(文書参照供給器((ref,))))
        self.assertEqual(reverse["採用"]["本文"],c[0])


if __name__=="__main__":
    unittest.main()
