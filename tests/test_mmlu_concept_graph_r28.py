# SPDX-License-Identifier: Apache-2.0
"""Independent synthetic concept-domain and graph invariants."""
import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_concept_graph import ConceptGraph,concept
from mmlu_education_concepts import G as education
from mmlu_organizational_concepts import G as management
from mmlu_biological_concepts import G as biology
from mmlu_computing_concepts import G as computing
from mmlu_chemical_physical_concepts import G as chemistry
from mmlu_development_behavior_concepts import G as development

GRAPHS=(education,management,biology,computing,chemistry,development)
class ConceptGraphR28(unittest.TestCase):
    def test_independent_prose(self):
        rows=(
           (education,"Which educational concept best describes a teacher collecting feedback during instruction to adjust instruction?",["Summative assessment","Formative assessment","Diagnostic assessment"],1),
           (education,"A class includes temporary support that is gradually withdrawn to promote independent performance. What strategy is illustrated?",["scaffolding","mastery learning","portfolio assessment"],0),
           (education,"What is differentiated instruction?",["adapt teaching to student needs","one score from overall quality","lecture material before class"],0),
           (management,"A firm introduces a new product with a low initial price in order to gain market share. Which strategy is used?",["price skimming","penetration pricing","bundle pricing"],1),
           (management,"Which concept refers to employees having dual reporting to a functional manager and a project manager?",["functional structure","matrix organization","divisional structure"],1),
           (management,"What is the purpose of job rotation?",["add depth to job","change assignments","broaden job tasks"],1),
           (biology,"Which process is defined as RNA polymerase using a DNA template to synthesize RNA?",["translation","transcription","reverse transcription"],1),
           (biology,"What is the location of crossing over?",["ribosome","prophase I","extracellular fluid"],1),
           (biology,"Which process occurs in ribosomes?",["translation","osmosis","transcription"],0),
           (biology,"Which phenomenon is illustrated by a population crash in which random survivors show reduced genetic variation?",["founder effect","bottleneck effect","gene flow"],1),
           (computing,"What is the purpose of a trie?",["last-in-first-out access","prefix retrieval","priority-ordered access"],1),
           (computing,"A transaction commits changes that persist after failure. Which concept is demonstrated?",["atomicity","consistency","durability"],2),
           (computing,"Which mechanism best describes concurrent threads operating on shared state with a result that depends on timing?",["deadlock","race condition","mutual exclusion"],1),
           (chemistry,"What is the primary function of a Lewis base?",["proton donor","electron-pair donor","electron-pair acceptor"],1),
           (chemistry,"A wave bends after it enters another medium because speed changes. What phenomenon is described?",["reflection","diffraction","refraction"],2),
           (chemistry,"What is the process by which heat transfer takes place through fluid circulation due to density differences?",["radiation","convection","conduction"],1),
           (development,"A learner receives a reward after behavior and the behavior increases. Which mechanism is illustrated?",["positive punishment","positive reinforcement","negative reinforcement"],1),
           (development,"What is assimilation?",["new experience fits into an existing schema","new evidence requires a change in schema","watches a model and imitates behavior"],0),
           (development,"Which concept best describes learned material being acquired without reward and expressed when incentive introduced?",["observational learning","latent learning","operant extinction"],1),
        )
        # Distinct from any real benchmark. Permutations confirm choice order
        # does not create a proof; duplicate represented answers abstain.
        for graph,q,choices,i in rows:
            with self.subTest(q=q):
                p=graph.infer(q,choices)
                self.assertIsNotNone(p)
                self.assertEqual(i,p[0])
                self.assertEqual(graph.infer(q,choices[::-1])[0],len(choices)-i-1)
                self.assertIsNone(graph.infer(q,choices+[choices[i]]))
    def test_all_feature_conjunctions(self):
        # Each concept's own declarations serve as a structural completeness
        # check, not as evidence of coverage of unconstrained language.
        for g in GRAPHS:
            for c in g.items:
                for alt in (0,-1):
                    desc="; ".join(group[alt] for group in c.criteria)
                    q=f"Which concept best describes {desc}?"
                    with self.subTest(domain=g.domain,concept=c.name,alt=alt):
                        p=g.infer(q,["unrelated alternative",c.name])
                        self.assertIsNotNone(p)
                        self.assertEqual(p[0],1)
                        definition=g.infer("What is "+c.name+"?",["irrelevant content",desc])
                        self.assertIsNotNone(definition)
                        self.assertEqual(definition[0],1)
    def test_explicit_relations(self):
        count=0
        for g in GRAPHS:
            for c in g.items:
                for relation,object_ in c.relations:
                    q=f"What is the {relation} of {c.name}?"
                    with self.subTest(q=q):
                        self.assertEqual(g.infer(q,[object_,"unrelated object"])[0],0)
                        count+=1
        self.assertGreater(count,200)
    def test_taxonomy_transitive(self):
        q="Which concept is a subtype of an evolutionary mechanism?"
        self.assertEqual(biology.infer(q,["bottleneck effect","exocytosis","transcription"])[0],0)
        self.assertIsNone(biology.infer(q,["bottleneck effect","founder effect","transcription"]))
        q="Which of the following is an example of a phase transition?"
        self.assertEqual(chemistry.infer(q,["convection","melting","reflection"])[0],1)
        self.assertIsNone(chemistry.infer("Which process is not a phase transition?",["convection","melting"]))
    def test_incomplete_and_negative(self):
        self.assertIsNone(education.infer("Which concept describes feedback?",["formative assessment","summative assessment"]))
        self.assertIsNone(education.infer("Which concept describes a teacher who did not adjust instruction during instruction despite feedback?",["formative assessment","summative assessment"]))
        self.assertIsNone(management.infer("Which concept describes low initial price for a new product?",["price skimming","penetration pricing"]))
        self.assertIsNone(computing.infer("Which concept describes concurrent threads and shared state?",["race condition","deadlock"]))
        self.assertIsNone(biology.infer("Which process produces DNA?",["DNA replication","reverse transcription"]))
        self.assertIsNone(biology.infer("Which of the following is not a subtype of a membrane transport process?",["osmosis","DNA replication"]))
    def test_generic_new_domain(self):
        # Engine operates on arbitrary independent new concepts rather than
        # benchmark labels. The graph traverses two edges transitively.
        graph=ConceptGraph("synthetic",(
          concept("local alpha",parents="local beta",features="observed x;observed y",facts="function=perform z"),
          concept("local beta",parents="local taxonomy root",features="observed m;observed n",facts="location=outer region"),
          concept("local gamma",features="observed p;observed q"),
        ))
        self.assertEqual(graph.infer("Which concept is a subtype of local taxonomy root?",["local alpha","local gamma"])[0],0)
        self.assertEqual(graph.infer("Which concept best describes observed y and observed x?",["local gamma","local alpha"])[0],1)
        self.assertIsNone(graph.infer("Which concept best describes observed y and observed x as well as observed p and observed q?",["local gamma","local alpha"]))
if __name__=="__main__":unittest.main()
