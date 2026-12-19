# SPDX-License-Identifier: Apache-2.0
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks/mmlu-pro"))
from mmlu_dimensions import infer
from mmlu_pro_proof import find_proof,verify_proof


class DimensionsTest(unittest.TestCase):
    def test_exponent_arithmetic_and_permutation(self):
        q="What is the dimensional formula of the gravitational constant?"
        c=("M L/T^2", "L^3/(M T^2)", "M L^2/T^2", "L^2/T")
        self.assertEqual(infer(q,c)[0],1)
        p=find_proof(q,c)
        self.assertIsNotNone(p)
        self.assertTrue(verify_proof(q,c,p))
        self.assertEqual(infer(q,c[::-1])[0],2)

    def test_si_dimensions(self):
        q="What are the SI base units of electrical resistance?"
        c=("kg m^2/(A^2 s^3)","kg m/(A s^3)","kg m^2/(A s^2)")
        self.assertEqual(infer(q,c)[0],0)
        self.assertIsNone(infer(q,("ohm", *c)))

    def test_equivalent_or_unparsed_options_abstain(self):
        q="What is the SI unit of pressure?"
        self.assertIsNone(infer(q,("N/m^2","Pa","kg")))
        self.assertIsNone(infer(q,("Pa","other unit","kg")))
        self.assertIsNone(infer("Which is not a SI unit of pressure?",("Pa","kg")))

    def test_compact_and_tex(self):
        q="What are the dimensions of power?"
        c=("ML^2T^-3","ML^2T^-2",r"\frac{M}{L T^2}")
        self.assertEqual(infer(q,c)[0],0)

    def test_no_unit_prefix_or_ambiguous_quotient(self):
        q="What are the dimensions of energy?"
        self.assertIsNone(infer(q,("ML^2T^-2","M/L T")))
        self.assertIsNone(infer(q,("ML^2T^-2","MW")))
