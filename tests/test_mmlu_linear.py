# SPDX-License-Identifier: Apache-2.0
"""Counterfactuals, equivalent choices, and changed order for linear algebra."""
from itertools import permutations
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "mmlu-pro"))
from mmlu_linear import infer


class LinearTests(unittest.TestCase):
    def expect(self, q, correct, *others):
        witness = None
        for c in permutations((correct, *others)):
            r = infer(q, c)
            self.assertIsNotNone(r, q)
            self.assertEqual(c[r[0]], correct)
            self.assertTrue(r[1].startswith("linear_"))
            if witness:
                self.assertEqual(witness, r[1:])
            witness = r[1:]
        self.assertIsNone(infer(q, (correct, *others, correct)))
        self.assertIsNone(infer("Not " + q, (correct, *others)))

    def test_rank(self):
        q = "What is the rank of matrix [[1, 2], [-1,-2], [2,4]]?"
        self.expect(q, "1", "2", "0")
        self.expect(q.replace("2,4", "2,5"), "2", "1")
        self.assertIsNone(infer(q.replace("-1,-2", "1"), ("2","1")))
        self.assertIsNone(infer(q, ("1/1", "1.0")))
        self.expect(r"For matrix B=(\begin{array}{rr}0&0\\0&0\end{array}), "
                    "what is its row rank and column rank?", "[0,0]", "[1,1]")

    def test_minimal(self):
        q = "Matrix B=[[4,0], [0,4]]. Let g be the minimal polynomial of B. Compute g(7)."
        self.expect(q, "3", "9", "4")
        self.expect(q.replace("4,0", "4,1"), "9", "3")
        self.assertIsNone(infer(q.replace("B.", "C."), ("9","3")))

    def test_systems(self):
        q = "Solve x+y=3 and 3x-y=1 with variables y and x"
        self.expect(q, "[2,1]", "[1,2]", "[3,0]")
        self.assertIsNone(infer(q.replace("3x-y=1", "2x+2y=6"), ("[1,2]", "[3,0]")))
        self.assertIsNone(infer(q.replace("3x-y", "xy"), ("[1,2]","[2,1]")))

    def test_image(self):
        q = ("Let T: R^2 -> R^2 be a linear transformation that maps (1,0) to (2,1) "
             "and (1,1) to (3,4). Then T maps (0,2) to")
        self.expect(q, "(2,6)", "(6,8)", "(1,3)")
        self.assertIsNone(infer(q.replace("(1,1)", "(2,0)"), ("(2,6)", "(6,8)")))

    def test_basis(self):
        q = ("U={a,b} is a basis of W, V={p,q} is another basis of W. "
             "The coordinates of p,q under U are (2,0),(1,1). "
             "The coordinate of t under U is (7,1). What is the coordinate of t under V?")
        self.expect(q, "[3,1]", "[7,1]")
        self.expect(q.replace("under U is", "under V is").replace("under V?", "under U?"),
                    "[15,1]", "[3,1]")
        self.assertIsNone(infer(q.replace("(2,0)", "(1,1)"), ("[3,1]", "[7,1]")))

    def test_basis_column_labels(self):
        q = ("Suppose S is a vector space over R. E={f_1,f_2} is a basis of S, "
             "H={h_1,h_2} is another basis of S. The coordinates of h_1,h_2 under E "
             "are z_1=(1,0),z_2=(2,1). The coordinate of r under E is (5,2). "
             "What is the coordinate of r under H?")
        self.expect(q, "(1,2)", "(2,1)", "(5,2)")
        self.expect(q.replace("z_", "h_"), "(1,2)", "(2,1)")
        for modified in (q.replace("z_1=", ""), q.replace("z_1=", "z_2="),
                         q.replace("z_1=", "w_1="), q.replace("z_2=", "f_2="),
                         q.replace("z_1=(1,0),z_2=", "h_2=(1,0),h_1="),
                         q.replace("f_1,f_2", "f_1,f_1"), q.replace("h_2", "h_1"),
                         q.replace("Suppose S", "Suppose X"), q.replace("of r", "of h_1"),
                         q.replace("of r", "of f_2"), q.replace("of r", "of z_1"),
                         "Suppose r=f_1. " + q):
            self.assertIsNone(infer(modified, ("(1,2)", "(2,1)")), modified)

    def test_shared_basis_vector(self):
        q = ("E={f,g} is a basis of S, H={f,h} is another basis of S. "
             "The coordinates of f,h under E are (1,0),(2,1). "
             "The coordinate of h under E is (2,1). What is the coordinate of h under H?")
        self.expect(q, "(0,1)", "(1,0)")
        self.assertIsNone(infer(q.replace("(1,0)", "(3,0)"), ("(0,1)", "(1,0)")))
        self.assertIsNone(infer(q.replace("is (2,1)", "is (3,1)"), ("(1,1)", "(0,1)")))

    def test_duplicate_names_and_delimiters(self):
        q = ("The 2-by-2 matrix M has the form: if i != j, M_{i,j}=r_i*s_j; "
             "if i=j, M_{i,j}=1+r_i*s_j for all 1<=i,j<=2. Here r_i=i, s_i=2. "
             "Compute determinant of M.")
        self.expect(q, "7", "3")
        self.assertIsNone(infer(q.replace("s_", "r_"), ("7", "3")))
        self.expect("Find the angle between u=i and v=j", "90°", "0°")
        self.assertIsNone(infer("Find the angle between u=i and u=j", ("90°", "0°")))
        self.assertIsNone(infer("Find the angle between u=i and v=j? (Caution: radians)", ("90°", "0°")))
        q = r"Compute rank of matrix (\begin{array}{cc}1&0\\0&1\end{array})"
        self.expect(q, "2", "1")
        self.assertIsNone(infer(q[:-1], ("2", "1")))

    def test_projection(self):
        q = ("Find the orthogonal projection of 3e_2 onto the subspace of R^3 "
             "spanned by [1,0,0] and [1,1,1].")
        self.expect(q, "[0,1.5,1.5]", "[0,3,0]", "[1,1,1]")
        self.assertIsNone(infer(q.replace("e_2","e_4"), ("[0,0,0]", "[1,1,1]")))

    def test_determinants(self):
        self.expect(r"Compute the determinant \vert14\vert \vert-12\vert", "6", "-2")
        self.expect("If A is a 2 by 2 matrix whose (i,j) entry is i-j, and B is a 2 by 2 matrix "
                    "whose (i,j) entry is i*j, find detA - detB.", "1", "-1", "0")
        q = (r"Suppose the 3-by-3 matrix U has the form: if i != j, U_{i,j}=v_i*w_j; "
             "if i=j, U_{i,j}=1+v_i*w_j for all 1<=i,j<=3. Here v_i=i, w_i=2. Find determinant of U.")
        self.expect(q, "13", "12", "7")

    def test_spectrum(self):
        q = r"Find eigenvalues of matrices (a)\vert20\vert \vert02\vert (b)\vert31\vert \vert13\vert"
        self.expect(q, "2,2;2,4", "2,2;1,5", "1,3;4,2")
        self.assertIsNone(infer(q, ("2,2;2,4", "2,2;4,2")))

    def test_invariants(self):
        q = "A and B are orthogonal matrices and det A=-det B. Find det(A+B)."
        self.expect(q, "0", "1", "-1")
        self.assertIsNone(infer(q.replace("-det", "det"), ("0","1")))
        self.expect("A and B are 4 x 4 matrices with rank(A)=4, rank(AB)=3. Find rank(B).", "3", "1")
        q = ("Let I != B != -I, where I is the identity matrix and B is a real 2 x 2 matrix. "
             "If B=B^-1, then the trace of B is")
        self.expect(q, "0", "2")
        self.assertIsNone(infer(q.replace("2 x 2", "3 x 3"), ("0", "2")))

    def test_vectors(self):
        self.expect(r"If a=(\begin{array}{c}2\\1\end{array}) and b=(\begin{array}{c}3i\\4\end{array}), "
                    "find (b,b).", "25", "7", "5")
        self.expect("Find the angle between i+j and i-j", "90°", "45°", "0°")
        self.expect("If r(t)=ti+t^2j, find the binormal vector.", "[0,0,1]", "[0,0,-1]")
        self.assertIsNone(infer("If r(t)=ti+tj, find the binormal vector.", ("[0,0,1]", "[0,0,-1]")))
        self.expect("Find the scalar potential of vector field V=yi+xj+k.", "xy+z+C", "xy-z+C")
        q = "Partial derivatives of vector, find: 1)(\\partialb/\\partialv) where b=(v^2,e^v+u)"
        self.expect(q, "(2v,e^v)", "(2v,1)")

    def test_covariance(self):
        q = ("X and Y are both 2-d random variables. The covariance matrix of x=((0,0),(1,1)), "
             "y=((0,0),(2,2)) is C. What is the trace of C?")
        self.expect(q, "2", "0")
        self.assertIsNone(infer(q, ("2", "1", "0")))

    def test_cycles(self):
        q = (r"The real vectors v_1, v_2 in W are linearly independent. Find the rank of vector group "
             r"{v_1-\lambda v_2, v_2-\lambda v_1} for \lambda=-1 and \lambda=3.")
        self.expect(q, "[1,2]", "[2,2]")
        self.assertIsNone(infer(q.replace(r"v_2-\lambda v_1", r"v_2-\lambda v_2"), ("[1,2]", "[2,2]")))

        bad = q.replace("Find the rank", "Assume v_1=v_2. Find the rank")
        self.assertIsNone(infer(bad, ("[1,2]", "[2,2]")))
        self.assertIsNone(infer("S is a vector space over the real field R. " + q, ("[1,2]", "[2,2]")))

    def test_noise(self):
        q = ("A two input channel with all two input symbols equally probable is defined by the channel matrix, "
             r"\vert0.60.4\vert \vert0.10.9\vert assuming a maximum-likelihood decision rule is used, "
             "find the error probability of the channel.")
        self.expect(q, "1/4", "3/4", "1/2")
        self.assertIsNone(infer(q.replace("0.60.4", "0.70.4"), ("1/4", "3/4")))

    def test_work(self):
        q = ("Let G be a constant unit force parallel to vector (1,1). Compute work done by G along "
             "path (t,-t^2) between t=0 and t=1.")
        self.expect(q, "0", "1")
        self.assertIsNone(infer(q.replace("(1,1)", "(1,0)"), ("0", "1")))


if __name__ == "__main__":
    unittest.main()
