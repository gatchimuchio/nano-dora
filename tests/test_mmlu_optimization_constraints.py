"""Original finite-model tests; no evaluation items."""
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
import mmlu_optimization as opt
import mmlu_constraint_models as csp
import mmlu_computer_architecture as arch
from mmlu_pro_proof import find_proof,verify_proof

CASES=(
    (opt,"Linear programming: maximize z=3x+2y subject to x+y<=4, x<=2, y<=3, x,y>=0. Find optimal value",("8","10","12"),1),
    (opt,"Minimize z=2x+y subject to x+y>=4, x>=1, y>=0. Find optimal point",("(4,0)","(1,3)","(0,4)"),1),
    (opt,"Integer programming: maximize z=4x+3y subject to 2x+2y<=5,x,y>=0. Find optimal value",("8","9","10"),0),
    (opt,"0/1 knapsack with weights=[2,3,4,5], values=[4,5,9,10], capacity=7. Find maximum total value",("13","14","15"),1),
    (opt,"Fractional knapsack with weights=[2,3,5], values=[4,9,10], capacity=4. Find maximum value",("10","11","12"),1),
    (opt,"Assignment problem with cost matrix = [[9,2,5],[4,8,1],[3,7,6]]. Find minimum total cost",("5","6","7"),1),
    (opt,"Weighted interval scheduling tasks (start,finish,weight): [(0,3,5),(2,4,8),(4,7,6),(0,7,13)]. Find maximum total weight",("13","14","19"),1),
    (opt,"Directed max flow with edges (from,to,capacity): [(s,a,3),(s,b,2),(a,b,1),(a,t,2),(b,t,3)], source=s, sink=t. Find maximum flow",("4","5","6"),1),
    (csp,"CNF with 3 boolean variables and signed integer literals. Clauses = [[1,-2],[2]]. Find number of satisfying assignments",("1","2","4"),1),
    (csp,"CNF with 2 variables and signed literals, clauses=[[1],[-1]]. Is the formula satisfiable?",("Yes","No","Unknown"),1),
    (csp,"An undirected graph with 3 vertices, 0-based, edges=[(0,1),(1,2),(2,0)]. Find number of proper colorings with 3 distinct colors",("3","6","9"),1),
    (csp,"A directed graph with 4 vertices, 0-based, edges=[(0,2),(1,2),(2,3)]. Find number of topological orderings",("1","2","3"),1),
    (csp,"A set cover problem has universe=[1,2,3,4], sets=[[1,2],[2,3],[3,4]]. Find minimum number of sets",("1","2","3"),1),
    (csp,"Find number of arrangements of 4 non-attacking queens on a 4 x 4 board",("1","2","4"),1),
    (arch,"A 4-way set-associative cache is byte-addressed with address bits=32, cache capacity=32 KiB, block size=64 bytes. Find tag bits",("17","19","20"),1),
    (arch,"Amdahl's law: accelerated fraction=75%, local speedup=3. Find overall speedup",("1.5","2","2.5"),1),
    (arch,"An ideal 7-stage pipeline processes 50 instructions. Find total clock cycles",("50","56","57"),1),
    (arch,"For Hamming single-error correction of 8 data bits, find minimum parity bits",("3","4","5"),1),
    (arch,"Find Hamming distance between 101001 and 111010",("2","3","4"),1),
    (arch,"IEEE 754 binary32 bit pattern = 00111111110000000000000000000000. Find decimal value",("1","1.5","2"),1),
    (arch,"A byte-addressed system uses paging with virtual address bits=32, page size=4 KiB. Find virtual page number bits",("12","20","24"),1),
)


class NewFiniteModelTests(unittest.TestCase):
    def test_synthetic_models(self):
        for mod,q,c,i in CASES:
            with self.subTest(q=q):
                p=mod.infer(q,c)
                self.assertIsNotNone(p)
                self.assertEqual(p[0],i)
                self.assertEqual(mod.infer(q,c[::-1]),(len(c)-1-i,*p[1:]))
                self.assertIsNone(mod.infer(q,c+(c[i],)))

    def test_exact_operator_invariants(self):
        self.assertEqual(opt.lp2((1,1),((1,0,2),(0,1,3),(-1,0,0),(0,-1,0)))[0],5)
        self.assertEqual(opt.assignment(((F(7),F(3)),(F(2),F(5)))),5)
        self.assertEqual(csp.literal_cnf_count(3,((1,-1),)),8)
        self.assertEqual(csp.literal_cnf_count(3,((1,),(-1,))),0)
        self.assertEqual(csp.literal_cnf_count(3,((1,2),(2,3))),5)
        self.assertEqual(csp.topological_count(3,((0,1),(1,2),(2,0))),0)
        self.assertEqual(csp.coloring_count(3,((0,1),(1,2),(0,2)),2),0)
        self.assertEqual(csp.nqueens_count(8),92)
        self.assertEqual(arch.ieee_value("0000000000000001"),F(1,2**24))
        self.assertEqual(arch.cache_address(32,32768,64,4),(19,7,6))

    def test_bounded_invalid(self):
        for mod,q in (
            (opt,"Maximize z=x+y subject to x>=0,y>=0. Find optimal value"),
            (opt,"Maximize z=x subject to x<=-1,x>=0,y>=0,y<=1. Find optimal value"),
            (csp,"CNF with 2 variables and signed literals, clauses=[[3]]. Find number of satisfying assignments"),
            (arch,"A direct-mapped cache is byte-addressed with address width=32, cache size=32 KB, block size=64 bytes. Find tag bits"),
            (arch,"IEEE 754 binary32 bit pattern=01111111100000000000000000000000. Find decimal value"),
        ):
            with self.subTest(q=q):
                self.assertIsNone(mod.infer(q,("1","2","3")))

    def test_existing_proof_priority_and_integrated(self):
        for mod,q,c,i in CASES:
            with self.subTest(q=q):
                with patch("mmlu_pro_proof.infer_optimization",return_value=None),patch("mmlu_pro_proof.infer_constraint_models",return_value=None),patch("mmlu_pro_proof.infer_computer_architecture",return_value=None):
                    old=find_proof(q,c)
                p=find_proof(q,c)
                self.assertIsNotNone(p)
                self.assertEqual(p.index,i)
                if old:self.assertEqual(p,old)
                self.assertTrue(verify_proof(q,c,p))
