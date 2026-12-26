# SPDX-License-Identifier: Apache-2.0
"""Independent synthetic human-social knowledge tests; no benchmark questions."""
from pathlib import Path
import importlib,sys,unittest
PRO=Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"
sys.path[:0]=[str(PRO),str(PRO.parent/"core-support")]
from mmlu_r33n_kb import kb as prior_kb
from mmlu_r31n_kb import term
from mmlu_concept_graph import _match
GRAPHS=tuple(m.G for p in sorted(PRO.glob("mmlu_r34h_*.py"))
    if hasattr(m:=importlib.import_module(p.stem),"G"))
FORMS={"year":"What is the year of {}?","location":"Where is {} located?",
       "domain":"What is the domain of {}?","code":"What is the ISO 3166-2 subdivision code for {}?",
       "function":"What is the function of {}?"}
class HumanExpansionR34Tests(unittest.TestCase):
    def assert_relation(self,g,q,val):
        p=g.infer(q,["unrelated synthetic answer",val])
        self.assertIsNotNone(p,(g.domain,q,val))
        self.assertEqual(p[0],1,(g.domain,q,val,p))
        reverse=g.infer(q,[val,"unrelated synthetic answer"])
        self.assertIsNotNone(reverse,(g.domain,q,val))
        self.assertEqual(reverse[0],0)
        self.assertEqual(p[1:],reverse[1:])
        self.assertIsNone(g.infer(q,[val,val]),(g.domain,q,val))
    def test_concepts(self):
        for g in GRAPHS:
            for c in g.items:
                text="; ".join(group[0] for group in c.criteria)
                self.assertIsNotNone(_match(text,c),(g.domain,c.name,text))
                self.assert_relation(g,"Which concept is characterized by "+text+"?",c.name)
                self.assert_relation(g,"What is "+c.name+"?",text)
                for rel,value in c.relations:
                    self.assert_relation(g,FORMS[rel].format(c.name),value)
                for parent in c.parents:
                    self.assert_relation(g,"Which concept is a type of "+parent+"?",c.name)
    def test_entities(self):
        for g in GRAPHS:
            for e in g.entities:
                for r,values in e.facts:
                    q=FORMS[r].format(e.name)
                    for value in values:self.assert_relation(g,q,value)
                if g.domain.startswith("r34h_iso_"):
                    facts=dict(e.facts);code=facts["code"][0]
                    self.assert_relation(g,"Which administrative subdivision has ISO 3166-2 code "+code+"?",e.name)
                    self.assert_relation(g,"What is the administrative subdivision type of "+e.name+"?",facts["domain"][0])
                    self.assertIsNone(g.infer(FORMS["code"].format(e.name),[e.name,"unrelated answer"]))
                    for a in e.aliases:self.assertEqual(g.resolve(a),e.name)
    def test_prior_and_new_identity(self):
        k=prior_kb();seen={term(x) for x in (*k.nodes,*k.aliases)}
        for g in GRAPHS:
            for e in (*g.items,*g.entities):
                names={term(x) for x in (e.name,*e.aliases)}
                self.assertTrue(names.isdisjoint(seen),(g.domain,e.name,names&seen))
                seen.update(names)
        self.assertGreaterEqual(len(GRAPHS),30)
        self.assertGreaterEqual(sum(len(g.items)+len(g.entities) for g in GRAPHS),1800)
    def test_abstention(self):
        for g in GRAPHS:
            self.assertIsNone(g.infer("What is the function of unknown synthetic concept 142857?",["A","B"]))
            self.assertIsNone(g.infer("Where is unknown synthetic subdivision 271828 located?",["A","B"]))
            self.assertIsNone(g.infer("Which administrative subdivision has ISO 3166-2 code XX-ZZZZ?",["A","B"]))
            if g.items:
                c=g.items[0]; text=c.criteria[0][0]
                self.assertIsNone(g.infer("Which concept is characterized by "+text+"?",[c.name,"A"]))
    def test_public_representatives(self):
        from mmlu_pro_proof import find_proof,verify_proof
        from specialist_module import SpecialistCalculations
        for g in GRAPHS:
            with self.subTest(domain=g.domain):
                if g.items:
                    c=g.items[0];q="Which concept is characterized by "+"; ".join(x[0] for x in c.criteria)+"?"
                    value=c.name
                else:
                    e=g.entities[0];r,values=e.facts[0];q=FORMS[r].format(e.name);value=values[0]
                choices=("unrelated synthetic answer",value,"irrelevant alternative")
                p=find_proof(q,choices)
                self.assertIsNotNone(p,(q,choices))
                self.assertEqual(p.index,1)
                self.assertTrue(p.rule.startswith(g.domain+"_"),p.rule)
                self.assertTrue(verify_proof(q,choices,p))
                self.assertEqual(len(SpecialistCalculations().観測(q,choices)),1)
    def test_public_iso_predicates(self):
        from mmlu_pro_proof import find_proof,verify_proof
        from specialist_module import SpecialistCalculations
        from mmlu_r34h_iso_western_europe import G
        e=G.entities[0];facts=dict(e.facts);c=facts["code"][0]
        for q,value in ((FORMS["code"].format(e.name),c),
                ("Which administrative subdivision has ISO 3166-2 code "+c+"?",e.name),
                ("What is the administrative subdivision type of "+e.name+"?",facts["domain"][0])):
            choices=("unrelated answer",value,"irrelevant alternative")
            p=find_proof(q,choices)
            self.assertIsNotNone(p)
            self.assertEqual(p.index,1)
            self.assertTrue(p.rule.startswith(G.domain+"_"))
            self.assertTrue(verify_proof(q,choices,p))
            self.assertEqual(len(SpecialistCalculations().観測(q,choices)),1)
if __name__=="__main__":unittest.main()
