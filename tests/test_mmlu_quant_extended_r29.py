# SPDX-License-Identifier: Apache-2.0
import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_weighted_graph_paths import infer as graph
from mmlu_formal_automata import infer as automata
from mmlu_modular_arithmetic import infer as modular
from mmlu_linear_algebra_models import infer as linear
from mmlu_error_correcting_codes import infer as codes
from mmlu_huffman_coding import infer as huffman

class ExtendedQuantR29(unittest.TestCase):
    def check(self,f,q,c,*wrong):
        choice=(c,*wrong)
        proof=f(q,choice)
        self.assertIsNotNone(proof,q)
        self.assertEqual(proof[0],0,(q,proof))
        self.assertEqual(f(q,choice[::-1])[0],len(choice)-1,q)
        self.assertIsNone(f(q,(c,c,*wrong)),q)
    def test_graph(self):
        q="Undirected graph: vertices=[a,b,c,d]; edges (from,to,weight)=[(a,b,2),(a,c,4),(b,c,1),(c,d,3)]. Find "
        self.check(graph,q+"minimum spanning tree weight","6","7","8")
        self.check(graph,q+"maximum spanning tree weight","9","7","8")
        self.check(graph,q+"shortest path distance from a to d","6","9","7")
        self.check(graph,q+"number of connected components","1","2","3")
        self.assertIsNone(graph,q) if False else None
        self.assertIsNone(graph(q.replace("(c,d,3)","(a,d,-3)")+"shortest path distance from a to d",("3","5")))
        self.assertIsNone(graph(q.replace(",(c,d,3)","")+"minimum spanning tree weight",("3","5")))
    def test_automata(self):
        q="DFA: states=[q0,q1]; alphabet=[0,1]; start=q0; accepting=[q1]; transitions (state,symbol,next)=[(q0,0,q0),(q0,1,q1),(q1,0,q1),(q1,1,q0)]. "
        self.check(automata,q+'Does the automaton accept word "0101"',"no","yes")
        self.check(automata,q+'Find final state after "100"',"q1","q0")
        self.check(automata,q+'Which word is accepted','"100"','"11"','""')
        q="NFA: states=[a,b,c]; alphabet=[0,1]; start=a; accepting=[c]; transitions (state,symbol,next)=[(a,epsilon,b),(b,0,c),(a,0,a)]. "
        self.check(automata,q+'Does the automaton accept word "0"',"yes","no")
        self.check(automata,q+'Find reachable state set after "0"'," [a,b,c]","[b,c]","[a]")
        self.assertIsNone(automata(q.replace("NFA","DFA")+'Does the automaton accept word "0"',("yes","no")))
    def test_modular(self):
        self.check(modular,"Find multiplicative inverse of 17 modulo 43","38","5","17")
        self.check(modular,"Find 7^19 modulo 11","8","7","9")
        self.check(modular,"Compute Euler's totient of 84","24","28","42")
        self.check(modular,"Find multiplicative order of 2 modulo 15","4","5","8")
        self.check(modular,"Chinese remainder theorem: x ≡ 2 mod 6; x ≡ 5 mod 9. Find least nonnegative solution","14","11","8")
        self.check(modular,"Chinese remainder theorem: x ≡ 2 mod 6; x ≡ 5 mod 9. Find combined modulus","18","54","6")
        self.check(modular,"Linear congruence: 6x = 9 mod 15. Find least nonnegative solution","4","9","1")
        self.check(modular,"Linear congruence: 6x = 9 mod 15. Find number of incongruent solutions","3","1","5")
        self.assertIsNone(modular("Find multiplicative inverse of 6 modulo 15",("2","3")))
    def test_linear(self):
        q="Linear system: A=[[2,1],[1,-1]]; b=[5,1]. Find solution vector"
        self.check(linear,q,"[2,1]","[1,2]","[3,-1]")
        q="Least squares model: A=[[1,0],[1,1],[1,2]]; b=[1,2,4]. Find "
        self.check(linear,q+"least squares coefficients","[5/6,3/2]","[1,2]")
        self.check(linear,q+"squared residual norm","1/6","1/3")
        self.check(linear,q+"orthogonal projection of b onto column space of a","[5/6,7/3,23/6]","[1,2,4]")
        self.check(linear,"Symmetric matrix A=[[2,1],[1,3]]. Is matrix positive definite","yes","no")
        self.check(linear,"Symmetric matrix A=[[1,1],[1,1]]. Is matrix positive semidefinite","yes","no")
        self.check(linear,"Symmetric matrix A=[[1,1],[1,1]]. Is matrix positive definite","no","yes")
        self.check(linear,"Find nullity of matrix [[1,2,3],[2,4,6]]","2","1","3")
        self.check(linear,"Find orthogonal projection of vector [3,4] onto vector [2,0]","[3,0]","[2,0]")
        self.check(linear,"A=[[5,4],[4,5]]. Find largest real eigenvalue","9","5","1")
        self.assertIsNone(linear("Linear system: A=[[1,2],[2,4]]; b=[1,2]. Find solution",("[1,0]","[0,1]")))
    def test_codes(self):
        q="Hamming (7,4) code with even parity and positions numbered left to right from 1: "
        self.check(codes,q+"encode data bits 1011","0110011","1110011","1011010")
        self.check(codes,q+"received bits=0110111. Find syndrome position","5","4","3")
        self.check(codes,q+"received bits=0110111. Find decoded data assuming at most one error","1011","1111","0101")
        self.check(codes,q+"received bits=0110111. Find corrected codeword assuming at most one error","0110011","0110111","1110111")
        q="Binary linear code: generator matrix=[[1,0,1,1],[0,1,1,0]]. Find "
        self.check(codes,q+"minimum hamming distance","2","3","1")
        self.check(codes,q+"number of codewords","4","8","2")
        self.check(codes,q+"maximum guaranteed detectable bit errors","1","2","3")
    def test_huffman(self):
        q="Binary Huffman coding: frequencies=[4,3,2,1]. Find "
        self.check(huffman,q+"total encoded bits","19","20","17")
        self.check(huffman,q+"average codeword length","1.9","1.8","2")
        self.check(huffman,"Binary prefix code: codeword lengths=[1,2,3,3]. Find Kraft sum","1","3/4","2")
        self.check(huffman,"Binary prefix code: codeword lengths=[1,1,2]. Is a binary prefix code possible","no","yes")
        self.check(huffman,"Discrete source: symbol probabilities=[1/2,1/4,1/4]. Find entropy in bits","1.5","2","1")
        self.check(huffman,"Discrete source: symbol probabilities=[1/4,1/4,1/4,1/4]. Find perplexity","4","2","1")
        self.assertIsNone(huffman("Huffman coding: probabilities=[1/2,1/4]. Find average codeword length",("1","2")))
if __name__=="__main__":unittest.main()
