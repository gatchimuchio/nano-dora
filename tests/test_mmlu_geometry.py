# SPDX-License-Identifier: Apache-2.0
"""Geometric invariants, dimension checks and counterexamples."""
from itertools import permutations
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "mmlu-pro"))
from mmlu_geometry import infer


class GeometryTests(unittest.TestCase):
    def expect(self, q, answer, *others):
        evidence = None
        for choices in permutations((answer, *others)):
            hit = infer(q, choices)
            self.assertIsNotNone(hit, q)
            self.assertEqual(choices[hit[0]], answer)
            self.assertTrue(hit[1].startswith("geometry_"))
            if evidence:
                self.assertEqual(hit[1:], evidence)
            evidence = hit[1:]

    def test_similar(self):
        q = "If polygon HJK is similar to polygon QRS, JH = 6, JK = 10, HK = 8, RQ = 3, and RS = 2x+1, find "
        self.expect(q+"x.", "2", "5", "4")
        self.expect(q+"the length of SQ.", "4", "16", "5")
        self.expect(q+"the perimeter of polygon QRS.", "12", "24", "48")
        self.assertIsNone(infer(q.replace("2x+1","9")+"the length of SQ.", ("4","9")))
        self.assertIsNone(infer(q.replace("6,","60,")+"the length of SQ.", ("4","0.4")))

    def test_angles(self):
        q = "The diagonals of rhombus ABCD intersect at O. If m∠ABC = 70, find m∠"
        self.expect(q+"OCD.", "55", "35", "70")
        self.expect(q+"ODA.", "35", "55", "70")
        self.expect(q+"DAB.", "110", "55", "70")
        self.assertIsNone(infer(q.replace("rhombus","kite")+"OCD.", ("55","35")))
        self.expect("The diagonals of kite ABCD intersect at O. If OA = 3, OC = 9, BO = 4, and DO = 4, find DA.",
                    "5", "7", "25")

    def test_midpoints(self):
        q = ("In triangle ABC, P is located on the side AB, Q is located on the side CB, "
             "R is located on the side CA, and PQ and PR are midsegments of △ABC. "
             "If the length of side QP is 5, the length of side CB is 7, what is the length of side ")
        self.expect(q+"CA?", "10", "5", "3.5")
        self.expect(q+"PR?", "3.5", "5", "10")
        self.assertIsNone(infer(q+"AB?", ("5", "10")))
        self.assertIsNone(infer(q.replace("side CB,","side AB,")+"CA?", ("5","10")))

    def test_circles(self):
        q = "What is the shortest distance from the origin to the circle defined by (x-6)^2+(y+8)^2=16?"
        self.expect(q, "6", "14", "10")
        self.expect(q.replace("16?", "144?"), "2", "22", "10")
        self.assertIsNone(infer(q.replace("(x-", "2(x-"), ("6","10")))
        self.assertIsNone(infer(q, ("6", "6.0", "14")))
        self.expect("Find the curvature for f(x) = \\sqrt{16 - x^2}, x=1.", "0.25", "4", "16")

    def test_solid(self):
        q = ("The base of a solid is the region bounded by x^2 = 3y and the line y = 5, and "
             "each plane section perpendicular to the y-axis is a square. The volume of the solid is")
        self.expect(q, "150", "75", "30")
        self.assertIsNone(infer(q.replace("y-axis", "x-axis"), ("150", "30")))
        self.expect("A solid is cut out of a sphere of radius 3 by two parallel planes each 2 units "
                    "from the center. The volume of this solid is", "92π/3", "32π", "40π")
        self.expect("Find the area of triangle DEF, correct to two decimal places, if "
                    "|DE|=4 cm |FE|=8 cm ∠DEF=30°", "8.00 cm^2", "8.00 m^2", "16 cm^2")

    def test_integrals(self):
        q = ("A function f(x) is given by f(1)=0, f(2)=8, f(3)=4. Approximate the area under the curve "
             "y=f(x) between x=1 and x=3 using Trapezoidal rule with n=2 subintervals.")
        self.expect(q, "10", "12", "6")
        self.assertIsNone(infer(q.replace("f(2)", "f(4)"), ("10", "6")))
        self.expect("Find the arc length of y = 3x/4 over the interval [0,4] using the Simpson's Rule S_6.",
                    "5", "4", "3")
        self.expect("Find the area of the region between the graphs of the functions f(x)=x, g(x)=0, "
                    "-2 <= x <= 3.", "6.5", "2.5", "13")

    def test_unit_exponents_bound_to_geometry_only(self):
        from mmlu_pro_proof import find_proof, verify_proof
        q = "Find the area of triangle DEF, correct to two decimal places, if |DE|=4 cm |EF|=5 cm ∠DEF=90°"
        for choices in permutations(("10.00 cm²", "20.00 cm²", "5.00 cm²")):
            proof = find_proof(q, choices)
            self.assertIsNotNone(proof)
            self.assertEqual(choices[proof.index], "10.00 cm²")
            self.assertTrue(verify_proof(q, choices, proof))
            self.assertFalse(verify_proof(q, [c.replace("²", "^2") for c in choices], proof))
        for choices in permutations(("10 cm²", r"20 $\mathrm{cm^2}$", "30 cm^2")):
            proof = find_proof(q, choices)
            self.assertIsNotNone(proof)
            self.assertEqual(choices[proof.index], "10 cm²")
            self.assertTrue(verify_proof(q, choices, proof))
        for bad in (("10 cm²", "20 mm²"), ("10 cm²", "20 cm³"), ("10 cm³", "20 cm³"),
                    ("10 cm²", "20"), ("10 cm²", "10.00 cm²"), ("10 cm²", "2² cm²")):
            self.assertIsNone(find_proof(q, bad))
        for scalar in ("2²", "20₁", "2⁰"):
            self.assertIsNone(find_proof("What is 50% of " + scalar + "?", ("10 cm²", "11 cm²")))
