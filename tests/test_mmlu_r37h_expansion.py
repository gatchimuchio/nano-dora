# SPDX-License-Identifier: Apache-2.0
"""Independent synthetic human-social knowledge tests; no benchmark questions."""
from pathlib import Path
import importlib,sys,unittest
PRO=Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"
sys.path[:0]=[str(PRO),str(PRO.parent/"core-support")]
from mmlu_r36n_kb import kb as prior_kb
from mmlu_r31n_kb import term
from mmlu_concept_graph import _match
GRAPHS=tuple(m.G for p in sorted(PRO.glob("mmlu_r37h_*.py"))
    if hasattr(m:=importlib.import_module(p.stem),"G"))
FORMS={"year":"What is the year of {}?","location":"Where is {} located?",
       "domain":"What is the domain of {}?","code":"What is the ISO 3166-2 subdivision code for {}?",
       "function":"What is the function of {}?", "genre":"What is the genre of {}?", "creator":"Who wrote {}?"}
class HumanExpansionR37Tests(unittest.TestCase):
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
    def test_sibling_discrimination(self):
        for g in GRAPHS:
            if len(g.items)<2:continue
            for i,c in enumerate(g.items):
                q="Which concept is characterized by "+"; ".join(group[0] for group in c.criteria)+"?"
                distractors=[g.items[(i+j)%len(g.items)].name for j in range(1,min(3,len(g.items)))]
                options=(*distractors,c.name)
                p=g.infer(q,options)
                self.assertIsNotNone(p,(g.domain,c.name,options))
                self.assertEqual(p[0],len(options)-1)
                self.assertEqual(g.infer(q,options[::-1])[0],0)
                self.assertIsNone(g.infer(q,(*options,c.name)))
    def test_entity_inverses_and_chronology(self):
        for g in GRAPHS:
            for e in g.entities:
                facts=dict(e.facts)
                for r,template in (("creator","Which work was created by {}?"),("year","Which document was issued in {}?")):
                    if r not in facts:continue
                    for value in facts[r]:
                        candidates=[other.name for other in g.entities if other.name!=e.name and r in dict(other.facts) and value not in dict(other.facts)[r]]
                        if not candidates:continue
                        options=(*candidates[:2],e.name)
                        p=g.infer(template.format(value),options)
                        self.assertIsNotNone(p,(g.domain,r,value,options))
                        self.assertEqual(p[0],len(options)-1)
                        self.assertEqual(g.infer(template.format(value),options[::-1])[0],0)
                if "year" not in facts:continue
                year=int(facts["year"][0])
                younger=[(int(dict(other.facts)["year"][0]),other.name) for other in g.entities if "year" in dict(other.facts) and int(dict(other.facts)["year"][0])>year]
                if younger:
                    latest=max(younger)[1]
                    q="Which document was adopted earliest?"
                    p=g.infer(q,(latest,e.name))
                    self.assertIsNotNone(p,(g.domain,e.name,latest))
                    self.assertEqual(p[0],1)
    def test_prior_and_new_identity(self):
        k=prior_kb();seen={term(x) for x in (*k.nodes,*k.aliases)}
        for g in GRAPHS:
            for e in (*g.items,*g.entities):
                names={term(x) for x in (e.name,*e.aliases)}
                self.assertTrue(names.isdisjoint(seen),(g.domain,e.name,names&seen))
                seen.update(names)
        self.assertGreaterEqual(len(GRAPHS),65)
        self.assertGreaterEqual(sum(len(g.items)+len(g.entities) for g in GRAPHS),980)
    def test_abstention(self):
        for g in GRAPHS:
            self.assertIsNone(g.infer("What is the function of unknown synthetic concept 142857?",["A","B"]))
            self.assertIsNone(g.infer("Where is unknown synthetic subdivision 271828 located?",["A","B"]))
            self.assertIsNone(g.infer("Who wrote an unknown synthetic work 271828?",["A","B"]))
            if g.items:
                c=g.items[0]; text=c.criteria[0][0]
                self.assertIsNone(g.infer("Which concept is characterized by "+text+"?",[c.name,"A"]))
    def test_public_representatives(self):
        from mmlu_pro_proof import find_proof,verify_proof
        from specialist_module import SpecialistCalculations
        for g in GRAPHS:
            with self.subTest(domain=g.domain):
                if g.items:
                    # This graph's first concept was already independently
                    # provable by the older sociological reader. Exercise a
                    # genuinely new graph-only concept here instead, and
                    # verify the overlapping case separately below.
                    c=(next(x for x in g.items if x.name=="structural mobility")
                       if g.domain=="r37h_sociology_stratification_mobility" else g.items[0])
                    q="Which concept is characterized by "+"; ".join(x[0] for x in c.criteria)+"?"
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

    def test_stratification_overlap_preserves_prior_proof(self):
        from mmlu_r37h_sociology_stratification_mobility import G
        from mmlu_sociological_mechanisms import infer as prior
        from mmlu_pro_proof import find_proof,verify_proof
        c=G.items[0]
        self.assertEqual(c.name,"intergenerational mobility")
        q="Which concept is characterized by "+"; ".join(x[0] for x in c.criteria)+"?"
        options=("unrelated synthetic answer",c.name,"irrelevant alternative")
        old=prior(q,options);new=G.infer(q,options)
        self.assertEqual(old[0],1);self.assertEqual(new[0],1)
        self.assertTrue(new[1].startswith(G.domain+"_"))
        p=find_proof(q,options)
        self.assertEqual((p.index,p.rule),(1,old[1]))
        self.assertTrue(verify_proof(q,options,p))

if __name__=="__main__":unittest.main()
