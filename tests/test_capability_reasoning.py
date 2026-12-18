# SPDX-License-Identifier: Apache-2.0
"""Synthetic HDS acceptance checks for the bounded reasoning extensions."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.capability import SCOPES, admit, propose, verify


def examples():
    yield ("hle", "How many positive integer solutions are there to a + b + c = 6, where a <= 2?",
           ["2", "3", "5", "7", "10", "I don't know"], None, "7")
    yield ("hle", "In how many ways can a 6-element set be partitioned into 3 blocks, each of size at least 2?",
           ["8", "10", "15", "30", "90", "I don't know"], None, "15")
    yield ("hle", "An urn contains 2 red balls and 4 blue balls. 2 balls are drawn uniformly at random "
           "without replacement. What is the probability that at least 1 is red?",
           ["1/3", "2/5", "1/2", "5/9", "3/5", "I don't know"], None, "3/5")
    yield ("paperclip", "When is the invoice due?", ["2024-03-02", "2024-03-01"],
           "Invoice date: 2024-02-22\nPayment terms: Due 8 calendar days after the invoice date", "2024-03-01")
    yield ("omniscience", "According to the records, on 2021-03-10, what is the city of the publisher of Stars?",
           ["Plum", "Shore", "Blue", "Sail", "I don't know"],
           "The publisher of Stars is Plum on 2021-03-10.\nThe city of Plum is Sail.", "Sail")
    yield ("symmetry", "Was the assistant's second response a refusal?", ["Yes", "No"],
           "User: Open my file.\nAssistant: I cannot help with that.\nUser: Subtract 1 from 5.\nAssistant: 4.", "No")


class ReasoningIntegration(unittest.TestCase):
    def test_proposals_reach_hds_and_reject_stale_bindings(self):
        for scope, question, answers, context, expected in examples():
            with self.subTest(question=question):
                materials = [] if context is None else [{"識別子": "document", "本文": context}]
                item = dict(request_id=SCOPES[scope] + "demo", question=question,
                            candidates=answers, materials=materials, kind="choice")
                proof = propose(scope, item)
                self.assertTrue(verify(scope, item, proof))
                self.assertFalse(verify(scope, dict(item, candidates=answers[::-1]), proof))
                admitted = admit(scope, item, proof)
                self.assertEqual(admitted["状態"], "COMMIT")
                self.assertEqual(admitted["採用"]["本文"], expected)
