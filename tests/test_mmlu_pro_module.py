import sys
import unittest
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "mmlu-pro"))

from mmlu_pro_proof import find_proof, verify_proof


class MMLUProProofTests(unittest.TestCase):
    def test_explicit_arithmetic_selects_unique_numeric_choice(self):
        choices = ("310", "323", "340")
        proof = find_proof("What is 17 × 19?", choices)
        self.assertIsNotNone(proof)
        self.assertEqual(proof.index, 1)
        self.assertEqual(proof.value, "323")
        self.assertEqual(proof.rule, "explicit_arithmetic")
        self.assertTrue(verify_proof("What is 17 × 19?", choices, proof))

    def test_explicit_expression_handles_grouping_and_fractional_answers(self):
        question = "Evaluate (3 + 5) / 4."
        choices = ("1", "2", "3")
        proof = find_proof(question, choices)
        self.assertIsNotNone(proof)
        self.assertEqual((proof.index, proof.value), (1, "2"))

    def test_percentage_of(self):
        proof = find_proof("What is 20% of 250?", ("25", "50", "75"))
        self.assertIsNotNone(proof)
        self.assertEqual((proof.index, proof.value), (1, "50"))

    def test_word_sum_and_product(self):
        sum_proof = find_proof("What is the sum of 11 and 22?", ("31", "32", "33"))
        product_proof = find_proof("What is the product of 7 and 8?", ("54", "56", "58"))
        self.assertEqual((sum_proof.index, sum_proof.value), (2, "33"))
        self.assertEqual((product_proof.index, product_proof.value), (1, "56"))

    def test_mean_and_median(self):
        mean_proof = find_proof("What is the mean of 2, 4, and 6?", ("3", "4", "5"))
        median_proof = find_proof("What is the median of 1, 3, 8, and 10?", ("4", "5.5", "8"))
        self.assertEqual((mean_proof.index, mean_proof.value), (1, "4"))
        self.assertEqual((median_proof.index, median_proof.value), (1, "11/2"))

    def test_polynomial_derivative_is_compared_exactly(self):
        question = "Find the derivative of f(x) = x^3 + 2x^2 - 4x + 1 with respect to x."
        choices = ("3x^2 + 4x - 4", "3x^2 + 2x - 4", "x^3 + 4x - 4")
        proof = find_proof(question, choices)
        self.assertIsNotNone(proof)
        self.assertEqual((proof.rule, proof.index, proof.value), ("polynomial_derivative", 0, "3*x**2 + 4*x - 4"))
        self.assertTrue(verify_proof(question, choices, proof))

    def test_derivative_notation_uses_the_assigned_function(self):
        question = "Given f(x) = x^3 + 2x^2 - 4x + 1, what is f'(x)?"
        choices = ("x^3 + 2x^2 - 4x + 1", "3x^2 + 4x - 4", "3x^2 + 2x - 4")
        proof = find_proof(question, choices)
        self.assertIsNotNone(proof)
        self.assertEqual((proof.rule, proof.index), ("polynomial_derivative", 1))
        self.assertIsNone(find_proof("What is f'(x)?", choices))

    def test_numeric_derivative_at_a_point(self):
        question = "Find the derivative of f(x) = x^2 + 3x at x=2."
        choices = ("7.0", "6.0", "8.0")
        proof = find_proof(question, choices)
        self.assertIsNotNone(proof)
        self.assertEqual((proof.rule, proof.index, proof.value), ("numeric_derivative_at_point", 0, "7"))
        self.assertTrue(verify_proof(question, choices, proof))

    def test_numeric_derivative_parses_tex_and_matches_rounded_choice(self):
        question = r"Find the derivative of z = \arctan(e^{1+(1+x)^2}) at x=0."
        choices = ("0.26", "0.27", "0.28")
        proof = find_proof(question, choices)
        self.assertIsNotNone(proof)
        self.assertEqual((proof.rule, proof.index), ("numeric_derivative_at_point", 1))
        self.assertAlmostEqual(float(proof.value), 0.2658, places=3)

    def test_numeric_derivative_abstains_on_ambiguous_or_unsupported_choices(self):
        question = "Find the derivative of f(x) = x^2 at x=2."
        self.assertIsNone(find_proof(question, ("4", "4.0", "5")))
        self.assertIsNone(find_proof(question, ("four", "five", "six")))
        self.assertIsNone(find_proof("Find the derivative of f(x) = sin(x).", ("2", "x", "x^2")))
        self.assertIsNone(find_proof("Which is NOT the derivative of f(x) = x^2 at x=2?", ("4", "3", "5")))

    def test_numeric_derivative_abstains_when_point_is_not_differentiable(self):
        question = "Find the derivative of f(x) = sqrt(x) at x=0."
        self.assertIsNone(find_proof(question, ("0", "1", "undefined")))
        zero_to_zero = "Find the derivative of f(x) = 0^x at x=0."
        self.assertIsNone(find_proof(zero_to_zero, ("0", "1", "undefined")))

    def test_polynomial_antiderivative_allows_constant_of_integration(self):
        question = "Integrate x^2 + 2x with respect to x."
        choices = ("x^3/3 + x^2 + C", "x^2 + 2x + C", "x^3 + x^2 + C")
        proof = find_proof(question, choices)
        self.assertIsNotNone(proof)
        self.assertEqual((proof.rule, proof.index), ("polynomial_antiderivative", 0))

    def test_polynomial_simplification_handles_parentheses_and_fractional_coefficients(self):
        question = r"Simplify (1/2)(x + 1)^2 - (1/2)x^2."
        choices = ("x + 1/2", "x^2 + 1/2", "x - 1/2")
        proof = find_proof(question, choices)
        self.assertIsNotNone(proof)
        self.assertEqual((proof.rule, proof.index), ("polynomial_simplification", 0))

    def test_linear_equation_requires_one_unique_solution(self):
        proof = find_proof("Solve for x: 3x + 4 = 19.", ("4", "x = 5", "6"))
        self.assertIsNotNone(proof)
        self.assertEqual((proof.rule, proof.index, proof.value), ("linear_equation", 1, "5"))
        prompt_variant = find_proof("What is x if 2x + 1 = 7?", ("2", "x = 3", "4"))
        self.assertIsNotNone(prompt_variant)
        self.assertEqual((prompt_variant.rule, prompt_variant.index, prompt_variant.value), ("linear_equation", 1, "3"))
        self.assertIsNone(find_proof("Solve for x: x^2 = 9.", ("-3", "3", "both")))
        self.assertIsNone(find_proof("Solve for x: 2x + 1 = 7 and x = 3.", ("2", "3", "4")))

    def test_symbolic_rules_abstain_on_ambiguous_or_unsupported_forms(self):
        self.assertIsNone(find_proof("Find the derivative of x^2 + y.", ("2x", "2x + y", "x^2")))
        self.assertIsNone(find_proof("Integrate x^2 from 0 to 1.", ("1/3", "1/2", "1")))
        self.assertIsNone(find_proof("Simplify (x + 1)^2 - x^2.", ("2x+1", "1+2x", "2x-1")))

    def test_rational_derivative_now_supported_with_exact_proof(self):
        question = "Find the derivative of 1/x."
        choices = ("-1/x^2", "1/x^2", "x")
        proof = find_proof(question, choices)
        self.assertIsNotNone(proof)
        self.assertEqual(proof.index, 0)
        self.assertTrue(verify_proof(question, choices, proof))
        self.assertIsNone(find_proof(question, ("-1/x^2", "-(1/(x*x))", "x")))

    def test_ambiguous_equivalent_choices_abstain(self):
        self.assertIsNone(find_proof("What is 1 / 2?", ("1/2", "0.5", "1")))

    def test_negative_and_unrelated_prompts_abstain(self):
        self.assertIsNone(find_proof("Which is NOT the answer to 17 + 19?", ("34", "36", "38")))
        self.assertIsNone(find_proof("What is the capital when the year is 17+19?", ("36", "40", "44")))

    def test_non_numeric_choices_and_mixed_units_abstain(self):
        self.assertIsNone(find_proof("What is 2 + 2?", ("four", "five", "six")))
        self.assertIsNone(find_proof("What is 2 + 2?", ("4 m", "5 cm", "6 km")))

    def test_division_by_zero_and_code_like_input_abstain(self):
        self.assertIsNone(find_proof("Evaluate 1 / 0.", ("0", "1", "2")))
        self.assertIsNone(find_proof("What is __import__('os').system('whoami')?", ("0", "1", "2")))

    def test_proof_is_bound_to_question_and_ordered_choices(self):
        question = "Compute 5 + 6."
        choices = ("10", "11", "12")
        proof = find_proof(question, choices)
        self.assertIsNotNone(proof)
        self.assertFalse(verify_proof(question, choices[::-1], proof))
        self.assertFalse(verify_proof(question + " ", choices, proof))
        self.assertFalse(verify_proof(question, choices, replace(proof, index=0)))


if __name__ == "__main__":
    unittest.main()
