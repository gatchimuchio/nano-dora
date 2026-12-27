# SPDX-License-Identifier: Apache-2.0
"""Independent synthetic R38 cross-domain inference and fail-closed cases."""
from pathlib import Path
import sys,unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"benchmarks/mmlu-pro"))
from mmlu_r38x_population_bounds import infer as population
from mmlu_r38x_transition import infer as transition
from mmlu_r38x_network_reliability import infer as network

P="In a survey of 10 people about cycling and swimming: 7 like cycling; 6 like swimming."
R="Undirected independent link reliability network: nodes={a,b,c}; links={a->b=1/2; b->c=1/2; a->c=1/2}."
L="Labelled transition system: states={a,b,c,d}; events={go,stop}; transitions={a-go->b,a-go->c,b-stop->d,c-stop->d}."
CASES=[
(population,P+" What is the minimum possible number of people who like both cycling and swimming?",("3","4","5")),
(population,P+" What is the maximum possible number of people who like both cycling and swimming?",("6","5","7")),
(population,P+" What is the maximum possible number of people who like neither cycling nor swimming?",("3","0","4")),
(population,"In a survey of 10 people about cycling and swimming: at least 7 like cycling; at most 4 like swimming; 2 like both cycling and swimming. What is the minimum possible number of people who like cycling?",("7","6","5")),
(population,"In a survey of 10 people about cycling and swimming: 7 like cycling; 6 like swimming; 3 like both cycling and swimming. How many people like neither cycling nor swimming?",("0","4","2")),
(network,R+" What is the connection probability from a to c?",("5/8","1/2","3/4")),
(network,R+" What is the disconnection probability from a to c?",("3/8","1/4","1/8")),
(network,R+" What is the connection probability from a to c given link a->c is failed?",("1/4","1/2","5/8")),
(network,R+" What is the reliability importance of link a->c for connection from a to c?",("3/4","1/4","1/2")),
(network,R+" Is connection from a to c guaranteed?",("no","yes")),
(network,"Directed independent link reliability network: nodes={a,b,c}; links={a->b=1; b->c=1}. Is connection from a to c guaranteed?",("yes","no")),
(transition,L+" What is the set of states reachable from a?",("{a,b,c,d}","{a,b,c}","{a}")),
(transition,L+" How many states are reachable from a?",("4","3","2")),
(transition,L+" What is the minimum number of events needed to reach d from a?",("2","1","3")),
(transition,L+" Is a deadlock reachable from a?",("yes","no")),
(transition,L+" Can a execute trace (go,stop)?",("yes","no")),
(transition,L+" Can a execute trace (stop,go)?",("no","yes")),
(transition,L+" What is the set of possible final states from a after trace (go)?",("{b,c}","{a,b}","{d}")),
(transition,L+" Are b and c trace equivalent?",("yes","no")),
(transition,L+" Are b and c strongly bisimilar?",("yes","no")),
(transition,L+" Is every trace of d also a trace of a?",("yes","no")),
(transition,L+" Is every trace of a also a trace of b?",("no","yes")),
(transition,L+" Does a strongly simulate d?",("yes","no")),
]
NEGATIVE=[
(population,P+" How many people like both cycling and swimming?",("3","4","5")),
(population,"In a survey of 10 people about cycling and swimming: 8 like cycling; 9 like swimming; 1 like both cycling and swimming. What is the maximum possible number of people who like swimming?",("9","8")),
(network,R.replace("a->c=1/2","a->c=1")+" What is the connection probability from a to c given link a->c is failed?",("1/4","1/2")),
(network,R.replace("a->c=1/2","a->c=2")+" What is the connection probability from a to c?",("1","0")),
(transition,L+" What is the minimum number of events needed to reach a from d?",("2","0")),
(transition,L+" Can a execute trace (unknown)?",("no","yes")),
(transition,L.replace("a-go->c","a-go->z")+" Are b and c strongly bisimilar?",("yes","no")),
]
class R38CrossDomain(unittest.TestCase):
    def test_positive_reverse_duplicate(self):
        for f,q,c in CASES:
            with self.subTest(q=q):
                r=f(q,c)
                self.assertIsNotNone(r)
                self.assertEqual(r[0],0,r)
                self.assertEqual(f(q,c[::-1])[0],len(c)-1)
                self.assertIsNone(f(q,(*c,c[0])))
    def test_reject(self):
        for f,q,c in NEGATIVE:
            with self.subTest(q=q):self.assertIsNone(f(q,c))

from mmlu_r38x_named_quantifiers import infer as named
class R38MixedQuantifiers(unittest.TestCase):
    def test_cases(self):
        cases=[
          ("Premises: Every approved case is reviewed. Alice is not reviewed. Which conclusion must be true?",("Alice is not approved","Alice is approved","Alice is reviewed")),
          ("Premises: All active systems are monitored. Some active systems are not redundant. Which conclusion must be true?",("Some monitored systems are not redundant","No monitored systems are redundant","All monitored systems are active")),
          ("Premises: Every suitable record is complete or verified. Item1 is suitable. Item1 is not verified. Which statement must be true?",("item1 is complete","item1 is not complete","item1 is verified")),
          ("Premises: No approved cases are incomplete. Ada is approved. Which statement must be false?",("Ada is incomplete","Ada is approved","Ada is not incomplete")),
          ("Premises: All reviewed cases are accepted. Ada is accepted. Which statement could be true?",("Ada is not reviewed","Ada is not accepted","No accepted cases are accepted")),
          ("Premises: No active cases are blocked. Some cases are active. Which conclusion must be true?",("Some active cases are not blocked","Every case is active","Some blocked cases are active")),
        ]
        for q,c in cases:
            with self.subTest(q=q):
                p=named(q,c);self.assertIsNotNone(p);self.assertEqual(p[0],0)
                self.assertEqual(named(q,c[::-1])[0],len(c)-1)
                self.assertIsNone(named(q,(*c,c[0])))
    def test_inconsistent(self):
        self.assertIsNone(named("Premises: Every active case is safe. Alice is active. Alice is not safe. Which conclusion must be true?",("Alice is safe","Alice is not safe")))
        self.assertIsNone(named("Premises: Every active case is safe. Alice is safe. Which conclusion must be true?",("Alice is active","Alice is not active")))



class R38IndependentVerification(unittest.TestCase):
    def test_population_matches_explicit_membership_assignments(self):
        from itertools import product
        from mmlu_r38x_population_bounds import feasible_counts
        a,b,common,none=(0,1,0,1),(0,0,1,1),(0,0,0,1),(1,0,0,0)
        for n in range(1,5):
            worlds=tuple(tuple(sum(z[k] for k in w) for z in (a,b,common,none))
                         for w in product(range(4),repeat=n))
            for amin in range(n+1):
                for bmax in range(n+1):
                    for joint in range(n+1):
                        expected=frozenset(w[3] for w in worlds
                                           if w[0]>=amin and w[1]<=bmax and w[2]==joint)
                        got=feasible_counts(n,((a,amin,n),(b,0,bmax),(common,joint,joint)),none)
                        self.assertEqual(expected,got)
    def test_public_proof_representatives(self):
        sys.path.insert(0,str(ROOT/"benchmarks/core-support"))
        from mmlu_pro_proof import find_proof,verify_proof
        from specialist_module import SpecialistCalculations
        for f,q,c in (CASES[0],CASES[5],CASES[11],CASES[19]):
            with self.subTest(q=q):
                p=find_proof(q,c);self.assertIsNotNone(p)
                self.assertEqual(p.index,0);self.assertTrue(p.rule.startswith("r38_"))
                self.assertTrue(verify_proof(q,c,p))
                self.assertEqual(len(SpecialistCalculations().観測(q,c)),1)

class R38ComposedKnowledge(unittest.TestCase):
    def test_new_old_chain(self):
        from mmlu_r38x_composed import infer
        q="What is the location of the location of jagirdari assignment?"
        c=("Indian subcontinent","northern Europe","South America")
        p=infer(q,c)
        self.assertIsNotNone(p);self.assertEqual(p[0],0)
        self.assertIn("mughal empire",p[2]);self.assertEqual(infer(q,c[::-1])[0],2)
        self.assertIsNone(infer(q,(*c,c[0])))
        self.assertIsNone(infer(q.replace("jagirdari assignment","unregistered assignment"),c))
        sys.path.insert(0,str(ROOT/"benchmarks/core-support"))
        from mmlu_pro_proof import find_proof,verify_proof
        p=find_proof(q,c);self.assertIsNotNone(p)
        self.assertEqual(p.index,0);self.assertTrue(verify_proof(q,c,p))

if __name__=="__main__":unittest.main()
