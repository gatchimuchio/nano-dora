# SPDX-License-Identifier: Apache-2.0
import sys
import unittest
from fractions import Fraction
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks/mmlu-pro"))
from mmlu_system_metrics import infer as systems, classification_metrics, system_reliability, memory_access_time
from mmlu_finite_models import infer as finite, matrix, determinant, rref, markov_distribution
from mmlu_pro_proof import find_proof, verify_proof


class SystemModels(unittest.TestCase):
    def check(self, f, question, choices, expected):
        result=f(question,choices)
        self.assertIsNotNone(result,question)
        self.assertEqual(choices[result[0]],expected)
        reverse=f(question,choices[::-1])
        self.assertEqual(reverse[0],len(choices)-1-result[0])
        self.assertEqual(reverse[1:],result[1:])
        proof=find_proof(question,choices)
        self.assertIsNotNone(proof)
        self.assertEqual(choices[proof.index],expected)
        self.assertTrue(verify_proof(question,choices,proof))

    def test_metrics(self):
        q="A binary classifier has TP=18, FP=6, TN=20, FN=2. Calculate the precision."
        self.check(systems,q,["0.5","75%","18%","0.9"],"75%")
        self.check(systems,q.replace("precision","recall"),["0.9","0.75","0.5"],"0.9")
        q="A classifier reports 8 true positives, 2 false negatives, 9 true negatives and 1 false positive. Compute the accuracy."
        self.check(systems,q,["85%","90%","50%"],"85%")
        self.assertEqual(classification_metrics(12,3,6,6,"f1"),Fraction(8,11))

    def test_reliability(self):
        q="A system consists of independent components connected in series with reliabilities 0.8, 0.9. What is the system reliability?"
        self.check(systems,q,["0.72","0.98","0.8"],"0.72")
        self.check(systems,q.replace("series","parallel"),["0.72","0.98","0.8"],"0.98")
        self.assertEqual(system_reliability([Fraction(1,3),Fraction(1,3)],"parallel"),Fraction(5,9))

    def test_availability(self):
        self.check(systems,"A repairable system has MTTF of 9 hours and MTTR of 60 minutes. Find steady-state availability.",["90%","80%","10%"],"90%")

    def test_cache(self):
        q="A cache has a hit rate of 80%, a hit time of 5 ns, and additional miss penalty of 20 ns. Calculate average memory access time."
        self.check(systems,q,["9 ns","4 ns","8 ns"],"9 ns")
        self.check(systems,q.replace("additional miss penalty","total miss time"),["9 ns","8 ns","4 ns"],"8 ns")
        self.assertEqual(memory_access_time(Fraction(4,5),5,20,True),9)

    def test_ipv4(self):
        self.check(systems,"How many usable host addresses are there in IPv4 subnet 192.0.2.64/27?",["30","32","64"],"30")
        self.check(systems,"Find the broadcast address of IPv4 network 192.0.2.70/27.",["192.0.2.70","192.0.2.64","192.0.2.95"],"192.0.2.95")

    def test_reject(self):
        self.assertIsNone(systems("A classifier has TP=0, FP=0, TN=20, FN=2. Calculate precision.",["0","1"]))
        self.assertIsNone(systems("A classifier has TP=18, FP=6, TN=20, FN=2. Calculate precision.",["0.75","75%"]))
        self.assertIsNone(systems("A system consists of components connected in series with reliabilities 0.8, 0.9. What is system reliability?",["0.72","0.98"]))
        self.assertIsNone(systems("How many usable host addresses are there in IPv4 subnet 192.0.2.64/31?",["0","2"]))

    def test_linear(self):
        self.check(finite,"Compute the matrix product of [[1,2],[3,4]] and [[-1,2],[3,1]].",["[[5,4],[9,10]]","[[7,4],[9,3]]"],"[[5,4],[9,10]]")
        self.check(finite,"Determine the determinant of matrix [[2,3],[4,7]].",["2","14","0"],"2")
        self.check(finite,"Find the rank of matrix [[1,2,3],[2,4,6],[0,1,2]].",["1","2","3"],"2")
        self.check(finite,"Calculate the reduced row echelon form of matrix [[2,4],[1,2]].",["[[1,2],[0,0]]","[[1,0],[0,1]]"],"[[1,2],[0,0]]")
        self.check(finite,"Find the dot product of the vectors [1,2,-4] and [3,1,1].",["1","9","-1"],"1")

    def test_markov(self):
        self.check(finite,"A Markov chain has initial row distribution [1,0] and row-stochastic transition matrix [[1/2,1/2],[1/4,3/4]]. Calculate state distribution after 2 steps.",["[3/8,5/8]","[1/2,1/2]","[1/4,3/4]"],"[3/8,5/8]")
        self.assertIsNone(finite("A Markov chain has initial row distribution [1,0] and transition matrix [[1/2,1/2],[1/4,1/4]]. Find distribution after 2 steps.",["[1,0]","[0,1]"]))
        self.assertEqual(determinant(matrix("[[0,1],[2,3]]")),-2)
        self.assertEqual(rref(matrix("[[1,2],[2,4]]"))[1],1)


if __name__=="__main__": unittest.main()
