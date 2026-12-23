# SPDX-License-Identifier: Apache-2.0
"""Independent synthetic numerical constraint scenarios."""
from fractions import Fraction
from types import SimpleNamespace
import unittest

from nanodora.affine_constraints import solve_affine
from nanodora.quantity_laws import quantity_observations


class AffineConstraintTests(unittest.TestCase):
    def value(self,question,expected):
        proof=solve_affine(question)
        self.assertIsNotNone(proof,question)
        self.assertEqual(proof.value,Fraction(expected),proof)
        self.assertIn("verified=original-equation-linear-combination",proof.trace)
        self.assertTrue(any(x.startswith("certificate=") for x in proof.trace))
        return proof

    def test_exact_equations_and_order(self):
        a=self.value("Given x + y = 19 and x - y = 5, what is x?",12)
        b=self.value("Given x - y = 5 and x + y = 19, what is x?",12)
        self.assertEqual(a.value,b.value)
        self.value("Given .5x + y = 9, x - y = 3. Find x.",8)
        self.value("Solve for x: 2(x + 1) = 10.",4)
        self.value("Find x given x + y = 7 and y = 3.",4)
        self.value("Given x1 = 2; x2 = 3. Find x1 + x2.",5)
        self.value("Given 3x = 2. Find x.",Fraction(2,3))

    def test_unique_functional_not_unique_variables(self):
        self.value("Given x + y = 7. What is 2x + 2y?",14)
        self.value("Given x + 2y = 9; 2x + 4y = 18. What is x + 2y?",9)
        self.assertIsNone(solve_affine("Given x + y = 7. Find x."))
        self.assertIsNone(solve_affine("Given x + y = 7 and x + y = 8. Find x + y."))
        self.assertIsNone(solve_affine("Given x = 3. Find y."))

    def test_verbal_affine_relationships(self):
        self.value("The sum of the red count and blue count is 20. The red count is 4 more than the blue count. What is the red count?",12)
        self.value("The ratio of count of A to count of B is 2:3. The total of count of A and count of B is 25. Find count of B.",15)
        self.value("The price of item A is 20 percent more than the price of item B. The price of item B is 50. Find price of item A.",60)
        self.value("Value A is twice value B. Value B is 7. Find value A.",14)
        self.value("Value A is 25% of value B. Value B is 96. Find value A.",24)
        self.value("The length of arm A equals the width of arm B. The width of arm B is 17. Find length of arm A.",17)

    def test_no_hidden_assumptions_or_changed_meaning(self):
        for q in (
            "Given x*y = 8 and x = 2. Find y.",
            "Given x² = 9. Find x.",
            "Given x = 2 3. Find x.",
            "Given x = 1 / 0. Find x.",
            "Given x = 3 and an unbound external statement. Find x.",
            "Given x + y = 7. Find x or y.",
            "The red count is 1.5. Find red count.",
            "The length of A plus the price of B is 20. The price of B is 4. Find length of A.",
            "The ratio of value A to value B is 1:2. Value B is 0. Find value A.",
            "Value A is -2 more than value B. Value B is 10. Find value A.",
        ):
            self.assertIsNone(solve_affine(q),q)

    def test_quantity_contract_without_candidate_input(self):
        q="Given x + y = 19 and x - y = 5, what is x?"
        kernel=SimpleNamespace(意味IR=SimpleNamespace(原文=q))
        result=quantity_observations(kernel,q)
        self.assertEqual(len(result),1)
        self.assertEqual(result[0].law,"affine_linear_constraints")
        self.assertEqual(result[0].value,12)
        self.assertFalse(quantity_observations(SimpleNamespace(意味IR=SimpleNamespace(原文="unrelated")),q))

    def test_public_api_selected_value_and_ambiguous_rivals(self):
        from nanodora import 判断, 支援設定
        q="Given x + y = 19 and x - y = 5, what is x?"
        for choices in (["10","12","13"],["13","10","12"]):
            result=判断({"問い":q,"候補":choices},支援=支援設定())
            self.assertEqual(result["状態"],"COMMIT",result)
            self.assertEqual(result["採用"]["本文"],"12")
        # Verify the new proof action itself cannot hide two numerically
        # equivalent alternatives when the core narrows its active view.
        from nanodora.relationship_support import 専門数量作用
        kernel=SimpleNamespace(意味IR=SimpleNamespace(原文=q))
        action=専門数量作用(kernel,q,("12","12.0","13"))
        context=SimpleNamespace(現在=SimpleNamespace(表層=q))
        self.assertEqual(action.評価群(context,(("A",SimpleNamespace(表層="12")),)),{})


if __name__=="__main__":
    unittest.main()
