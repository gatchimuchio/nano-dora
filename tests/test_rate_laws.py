# SPDX-License-Identifier: Apache-2.0
import unittest

from nanodora.rate_laws import find_exponential


class RateLawsTest(unittest.TestCase):
    question = "A synthetic event is governed by exponential decay. Its decay probability is 20% within 60 minutes. What is the probability of decay in the next 2 hours?"
    choices = ("36%", "20%", "75%", "50%")

    def test_probability_with_time_conversion(self):
        proof = find_exponential(self.question, self.choices)
        self.assertEqual(proof[0], 0)
        self.assertAlmostEqual(proof[2], .36)

    def test_scope_and_duplicate(self):
        self.assertIsNone(find_exponential(self.question.replace("exponential decay", "some process"), self.choices))
        self.assertIsNone(find_exponential(self.question, (*self.choices, "0.36")))
        self.assertIsNone(find_exponential(self.question.replace("probability of decay", "probability of survival"), self.choices))
