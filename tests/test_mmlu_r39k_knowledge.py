# SPDX-License-Identifier: Apache-2.0
"""R39K independent knowledge and public-inference metamorphic tests."""
from pathlib import Path
import sys
import unittest

PRO = Path(__file__).resolve().parents[1] / "benchmarks" / "mmlu-pro"
sys.path[:0] = [str(PRO), str(PRO.parent / "core-support")]
from mmlu_r39k_graphs import GRAPHS_R39K, infer
from mmlu_r38x_composed import kb, term

GRAPHS = GRAPHS_R39K
DOMAINS = {
    "biology", "business", "chemistry", "computer_science", "economics",
    "engineering", "health", "history", "law", "mathematics", "other",
    "philosophy", "physics", "psychology",
}

def statement(c):
    return "; ".join(group[0] for group in c.criteria)

class KnowledgeR39Tests(unittest.TestCase):
    def assert_result(self,reader,q,choices,index):
        result=reader(q,choices)
        self.assertIsNotNone(result,(q,choices))
        self.assertEqual(result[0],index,(q,result))
        reversed_result=reader(q,choices[::-1])
        self.assertIsNotNone(reversed_result,(q,choices))
        self.assertEqual(reversed_result[0],len(choices)-1-index)
        self.assertEqual(result[1:],reversed_result[1:])

    def test_domain_coverage_identity_and_inventory(self):
        self.assertEqual(DOMAINS,{g.domain.removeprefix("r39k_") for g in GRAPHS})
        self.assertEqual(sum(len(g.items) for g in GRAPHS),304)
        self.assertTrue(all(len(g.items)>=20 for g in GRAPHS))
        self.assertTrue(all(len(c.relations)==2 for g in GRAPHS for c in g.items))
        old=kb()
        seen={term(x) for x in (*old.nodes,*old.aliases)}
        for g in GRAPHS:
            for c in g.items:
                identities={term(x) for x in (c.name,*c.aliases)}
                self.assertFalse(identities&seen,(g.domain,c.name,identities&seen))
                seen.update(identities)

    def test_direct_definitions_and_siblings(self):
        for g in GRAPHS:
            for i,c in enumerate(g.items):
                with self.subTest(domain=g.domain,concept=c.name):
                    q="Which concept is characterized by "+statement(c)+"?"
                    distractors=[g.items[(i+j)%len(g.items)].name for j in (1,2,3)]
                    options=(*distractors,c.name)
                    self.assert_result(g.infer,q,options,3)
                    self.assert_result(infer,q,options,3)
                    self.assertIsNone(g.infer(q,(*options,c.name)))
                    self.assert_result(g.infer,"What is "+c.name+"?",
                                       ("irrelevant definition",statement(c)),1)

    def test_every_typed_relation_and_category(self):
        for g in GRAPHS:
            for c in g.items:
                for role,value in c.relations:
                    q="What is the "+role+" of "+c.name+"?"
                    self.assert_result(g.infer,q,("synthetic irrelevant value",value),1)
                    self.assert_result(infer,q,("synthetic irrelevant value",value),1)
                    self.assertIsNone(g.infer(q,(value,value)))
                for parent in c.parents:
                    self.assert_result(g.infer,"Which concept is a type of "+parent+"?",
                                       ("unregistered type name",c.name),1)

    def test_aliases_semantics_and_duplicate_rejection(self):
        for g in GRAPHS:
            for c in g.items:
                for alias in c.aliases:
                    q="Which concept is characterized by "+statement(c)+"?"
                    self.assert_result(g.infer,q,("irrelevant term",alias),1)
                    self.assert_result(infer,q,("irrelevant term",alias),1)
                    self.assertIsNone(g.infer(q,(alias,c.name)))
                    self.assert_result(g.infer,"What is "+alias+"?",
                                       (statement(c),"irrelevant description"),0)

    def test_unknown_negation_and_missing_observation(self):
        for g in GRAPHS:
            for c in g.items:
                q="Which concept is least likely described by "+statement(c)+"?"
                self.assertIsNone(g.infer(q,(c.name,"unrelated term")))
                q="Which concept is characterized by "+c.criteria[0][0]+"?"
                self.assertIsNone(g.infer(q,(c.name,"unrelated term")))
                q="What is the function of synthetic unspecified term 826194?"
                self.assertIsNone(g.infer(q,("arbitrary unknown","unrelated term")))

    def test_public_representatives(self):
        from mmlu_pro_proof import find_proof,verify_proof
        from specialist_module import SpecialistCalculations
        for g in GRAPHS:
            with self.subTest(domain=g.domain):
                c=g.items[0]
                q="Which concept is characterized by "+statement(c)+"?"
                choices=("unrelated synthetic placeholder",c.name)
                proof=find_proof(q,choices)
                self.assertIsNotNone(proof,(q,choices))
                self.assertEqual(proof.index,1)
                self.assertTrue(proof.rule.startswith(g.domain+"_") or "r39k" in proof.rule,
                                proof.rule)
                self.assertTrue(verify_proof(q,choices,proof))
                self.assertEqual(len(SpecialistCalculations().観測(q,choices)),1)

if __name__=="__main__":
    unittest.main()
