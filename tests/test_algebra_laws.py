# SPDX-License-Identifier: Apache-2.0
import unittest

from nanodora.algebra_laws import find_algebra_laws


class AlgebraLawsTest(unittest.TestCase):
    def test_linear_elimination_exact_arbitrary_coefficients(self):
        for a, b, rhs_mul_2, expected in ((3, 0, 3, "1/2"), (-5, 7, 3, "11/10"), (7, -4, 3, "11/14"), (11, 6, -1, "-13/22")):
            question = f"Solve for q given {a}(q) + ({b}) = ({rhs_mul_2}/2)."
            distractors = ("q=0", "q=23", f"q={expected}", "not enough information")
            with self.subTest(question=question):
                ((index, law, value, trace),) = find_algebra_laws(question, distractors)
                self.assertEqual((index, law, value), (2, "algebra_linear_equation", "q={" + expected + "}"))
                self.assertIn("verified=equality", trace)

    def test_linear_formulas_in_premise_and_equivalent_choices(self):
        question = r"Given \( \frac{3}{2}(m-2) = -1.875 \), what is m?"
        self.assertEqual(find_algebra_laws(question, ("0.75", "m=5/4", "m=-1"))[0][0], 0)
        self.assertFalse(find_algebra_laws(question, ("m=0.75", r"\frac{3}{4}", "m=5/4")))
        self.assertFalse(find_algebra_laws(question, ("n=3/4", "m=5/4", "m=0.7")))

    def test_exact_two_variable_solution_full_named_and_ordered_candidates(self):
        question = "Find the ordered pair (a, b) given [2a-b=4; 3a+2b=20]."
        ((index, law, value, evidence),) = find_algebra_laws(question, ("a=8,b=4", "b=4,a=4", "(1, 1)"))
        self.assertEqual((index, law, value), (1, "algebra_linear_system", "a=4;b=4"))
        self.assertIn("determinant=7", evidence)
        self.assertFalse(find_algebra_laws(question, ("(4, 4)", "b=4,a=4", "(1, 1)")))
        self.assertFalse(find_algebra_laws(question, ("a=4 or b=4", "(3,4)", "(1,1)")))

    def test_order_and_case_are_targets_not_guesswork(self):
        question = "Solve for a and B such that 3a+B=17 and a-B=3."
        self.assertEqual(find_algebra_laws(question, ("(2, 5)", "a=5, b=2", "(5, 2)"))[0][0], 2)
        reverse = "Solve for B and a such that 3a+B=17 and a-B=3."
        self.assertEqual(find_algebra_laws(reverse, ("(2, 5)", "a=5, b=2", "(5, 2)"))[0][0], 0)

    def test_quadratic_exact_two_radical_roots(self):
        question = "Find all real roots of x² + 2x - 11 = 0."
        choices = ("x=2√3-1", "x=-1 ± 2√3", "x=-1 ± sqrt(3)", "x=1 ± 2√3")
        ((index, law, value, trace),) = find_algebra_laws(question, choices)
        self.assertEqual((index, law, value), (1, "algebra_quadratic_roots", "x={-1+sqrt(12),-1-sqrt(12)}"))
        self.assertIn("discriminant=48", trace)
        self.assertFalse(find_algebra_laws(question, (*choices, r"x\in\{-1-\sqrt{12},-1+\sqrt{12}\}")))

    def test_quadratic_reduced_equation_and_double_root(self):
        q = "What are the roots of 2(r-3)^2 = r^2-6r+9?"
        self.assertEqual(find_algebra_laws(q, ("r=0", "r=3", "r=3 or r=4"))[0][0], 1)
        q = "Find all real roots of 1-2z² = 0."
        self.assertEqual(find_algebra_laws(q, (r"z=\pm\frac{1}{\sqrt{2}}", "z=±1/2", "z=±sqrt(2)"))[0][0], 0)

    def test_explicit_real_scope_required_for_empty_set(self):
        question = "Find the real roots of u^2 + 4 = 0."
        options = ("u=2", "no real solutions", "u=-2", "u=±2")
        self.assertEqual(find_algebra_laws(question, options)[0][0], 1)
        self.assertFalse(find_algebra_laws(question.replace("real ", ""), options))
        self.assertFalse(find_algebra_laws(question, (*options, "No real roots")))

    def test_fail_closed_on_added_conditions_and_denominator_domain(self):
        for question in (
            "Solve for x given x^2/x = 3.", "Solve for x given x/2x = 3.",
            "Solve for x given 1/x^0 - x = 0.", "Solve for x given (x^2)^5 = 10.",
            "Find all real roots of x^2+y^2 = 3.", "Solve for x given x + y = 4.",
            "Solve for x and y given x+y=4 or x-y=2.",
            "Solve for x and y given 2x-3y=10, 4x-6y=20.",
            "Solve for x given x=3 if it is positive.",
            "Solve for x given print(123)=0.",
            "Solve for x given 10^10000000*x=3.",
        ):
            with self.subTest(question=question):
                self.assertFalse(find_algebra_laws(question, ("3", "(3,1)", "0", "1")))


if __name__ == "__main__":
    unittest.main()
