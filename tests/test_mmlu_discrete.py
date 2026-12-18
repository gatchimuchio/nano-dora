# SPDX-License-Identifier: Apache-2.0
"""Generated and synthetic counterexamples for the bounded algebra grammar."""
from itertools import permutations
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_discrete import infer


class DiscreteTests(unittest.TestCase):
    def expect(self, q, answer, *other):
        witness = None
        for options in permutations((answer, *other)):
            p = infer(q,options)
            self.assertIsNotNone(p, (q, options))
            self.assertEqual(options[p[0]],answer)
            self.assertTrue(p[1].startswith("discrete_"))
            if witness:
                self.assertEqual(p[1:],witness)
            witness=p[1:]

    def statements(self, first, second, answer):
        a = ["True, True", "True, False", "False, True", "False, False"]
        a.remove(answer)
        self.expect(f"Statement 1 | {first}. Statement 2 | {second}.",answer,*a)

    def test_generated_determinants(self):
        for a in range(-3,4):
            for b in range(1,5):
                m = [[a,b],[2,-1]]
                answer = -a-2*b
                self.expect(f"For matrix A = {m}, what is its determinant?",
                            str(answer),str(answer-1),str(answer+2))
        for q in ("[[1, 2]]","[[3],[2,3]]","[[2/3]]","[[1],[2]]","[[[1]]]","[[1.1]]"):
            self.assertIsNone(infer("Find the determinant of matrix "+q,("1","0","2")))

    def test_kernel_and_spectrum(self):
        self.expect("What is the vector that spans the kernel of A = [[1,2],[2,4]]?",
                    "[2,-1]","[0,0]","[1,2]")
        self.assertIsNone(infer("What is the vector that spans the kernel of A = [[1,2],[2,4]]?",
                                ("[2,-1]","[-4,2]","[1,1]")))
        q = "For matrix A = [[-2,1],[0,3]], what are its eigen values?"
        self.expect(q,"[3,-2]","[1,3]","[2,3]")
        self.assertIsNone(infer(q,("[3,-2]","[-2,3]")))
        self.assertIsNone(infer(q.replace("-2,1","-2,1").replace("0,3","1,3"),("[3,-2]","[1,3]")))

    def test_inverse_and_dimension(self):
        self.expect("Consider the basis B of R^2 consisting of vectors v_1 = [0, 1] and "
                    "v_2 = [2, 0]. If x = [6, 7], find the B-coordinate vector of x",
                    "[7,3]","[3,7]","[7,6]")
        q = ("If matrix A has dimensions 3 × 4 and matrix B has dimensions 4 × 6, "
             "what are the dimensions of the product matrix AB?")
        self.expect(q,"3 × 6","4 × 4","6 × 3")
        self.assertIsNone(infer(q.replace("4 × 6","2 × 6"),("3 × 6","2 × 4")))

    def test_signed_counts_and_remainders(self):
        self.expect("How many positive and negative integers is 18 a multiple of?","12","6","4")
        q=("Find the smallest positive integer that leaves a remainder of 0 when divided by 6, "
           "and a remainder of 2 when divided by 4.")
        self.expect(q,"6","12","18")
        self.assertIsNone(infer(q.replace("of 2","of 1"),("6","1","0")))
        self.assertIsNone(infer(q.replace("of 2","of 4"),("4","12","2")))
        self.expect("How many of the 7 integers from -3 to 3 are congruent to 1 " + r"\pmod{3}?", "2","1","3")
        self.assertIsNone(infer("How many of the 6 integers from -3 to 3 are congruent to 1 "
                                +r"\pmod{3}?",("2","1")))

    def test_digits_enumerated_independently(self):
        for modulus in range(2,17):
            expected=sum(n%modulus==0 for n in range(400,500))
            self.expect(f"How many pairs of (a, b) can we substitute for a and b in 4ab "
                        f"so that the resulting integer is divisible by {modulus}?",
                        str(expected),str(expected+1))
        self.expect("What is the sum of all positive integer values of n such that n^2 is a factor of 144?",
                    "28","24","18")
        self.expect("How many triangles are there whose sides are all integers and whose maximum side length "
                    "equals 4?", "6", "7", "8")

    def test_polynomials(self):
        q = ("Find all zeros in the indicated finite field of the given polynomial with coefficients "
             "in that field. x^2 - 1 in Z_7")
        self.expect(q,"1,6","0,1","2,5")
        self.assertIsNone(infer(q.replace("Z_7","Z_6"),("1,5","0,1")))
        self.expect("Find the sum of the given polynomials in the given polynomial ring. "
                    "f(x) = x^2 + 2x, g(x) = x + 3 in Z_3[x].","x^2","x","3")
        self.expect("Determine whether the polynomial in Z[x] satisfies an Eisenstein criterion "
                    "for irreducibility over Q. x^4 + 5x - 10","Yes, with p=5.","Yes, with p=2.","No.")
        self.expect("Find the number of integers n, 1 ≤ n ≤ 12 such that n^2 + 3n + 2 is divisible by 6.",
                    "8","7","3")

    def test_finite_order(self):
        self.expect("How many structurally distinct Abelian groups have order 16?", "5","4","6")
        self.expect("What is the largest order of an element in the group of permutations of 6 objects?",
                    "6","12","5")
        self.expect("How many homomorphisms are there of Z_12 into Z_8?", "4","8","2")
        self.expect("Find the order of the factor group (Z_6 x Z_10)/(<1, 1>)", "2","60","30")

    def test_composed_propositions(self):
        self.statements("Every field is a ring", "Every ring is a field", "True, False")
        self.statements("Every permutation is a cycle", "Every cycle is a bijection", "False, True")
        self.statements("Every group of order 12 has a normal subgroup of order 7",
                        "Every group of order 21 has a normal subgroup of order 7", "False, True")
        self.statements("There exists a field with 27 elements", "There is a field with 30 elements",
                        "True, False")
        self.statements("There exists a field with 30 elements", "There is a field with 27 elements",
                        "False, True")
        self.statements("3x+3 is irreducible over Z", "3x+3 is irreducible over Q", "False, True")

    def test_counterexamples_and_ambiguity(self):
        q="Statement 1 | Every abelian group is cyclic. Statement 2 | Every cyclic group is abelian."
        self.assertIsNone(infer(q,("False, True","Statement 1 is False, Statement 2 is True")))
        self.assertIsNone(infer(q.replace("abelian","invented"),("False, True","True, True")))
        self.assertIsNone(infer(q+" Assume the opposite.", ("False, True","True, True")))
        self.assertIsNone(infer("Compute a determinant without a matrix.", ("1","2")))
        self.assertIsNone(infer("What is the least common multiple of 4 and 6?",("12","12.0")))

    def test_scope_and_role_in_composition(self):
        context = (r"Let A and B be sets, f: A -> B and g: B -> A be functions such that for all a \in A, "
                   r"g(f(a)) = a. ")
        claims = ("Statement 1 | The function f must necessarily be injective. "
                  "Statement 2 | The function g must necessarily be injective.")
        self.expect(context+claims, "True, False", "False, True", "True, True")
        self.assertIsNone(infer(claims,("True, False","False, True")))
        self.assertIsNone(infer(context.replace("g(f(a))","f(g(a))")+claims,("True, False","False, True")))

    def test_boundary_counts(self):
        self.expect("What is the greatest common factor of 64 and 80?", "16","8","4")
        self.expect("Find the largest integer for which (x+1)/(x+9) is an integer.", "-1", "0", "1")
        self.expect("For how many positive integers k does the ordinary decimal representation of the "
                    "integer k! end in exactly 5 zeros?", "None","Five","One")
        self.expect("What is the magnitude of the vector v = (3,4)?", "5.0", "7.0", "1.0")
        self.expect("Find all cosets of the subgroup 6Z of 3Z.", "6Z, 3 + 6Z","3Z","6Z")
