# SPDX-License-Identifier: Apache-2.0
from itertools import permutations
import unittest

from nanodora import 判断
from nanodora.genome_evidence import find_genome_evidence as find


class EvidenceTest(unittest.TestCase):
    question = "Which genomic evidence corresponds to the genome of an RNA virus?"
    options = ("Complementary DNA", "Symptoms", "DNA", "Antibodies")

    def test_source_depends_on_question(self):
        for target, expected in (("retrovirus", "Complementary DNA"), ("DNA virus", "DNA")):
            q = self.question.replace("an RNA virus", "a " + target)
            for order in permutations(self.options):
                result, = find(q, order)
                self.assertEqual(order[result[0]], expected)

    def test_material_and_representation_differ(self):
        q = "What is the genetic material of a retrovirus?"
        self.assertFalse(find(q, self.options))
        choices = (*self.options, "RNA")
        result, = find(q, choices)
        self.assertEqual(choices[result[0]], "RNA")
        self.assertFalse(find(self.question, choices))

    def test_scope_and_mixed_evidence(self):
        for q in (self.question.replace("corresponds", "does not correspond"),
                  self.question.replace("RNA virus", "unknown virus"),
                  self.question.replace("RNA virus", "RNA virus or DNA virus"),
                  self.question.replace("genomic evidence", "symptom"),
                  self.question.replace("genome", "integrated genome")):
            self.assertFalse(find(q, self.options))
        for other in ("cDNA", "DNA and RNA", "Nothing", "No symptoms", "Symptoms. DNA."):
            self.assertFalse(find(self.question, (*self.options, other)))

    def test_verified_api(self):
        result = 判断({"問い": self.question, "候補": list(self.options)}, 科学モジュール=True, 科学プロファイル="development")
        self.assertEqual(result["採用"]["本文"], "Complementary DNA")
        self.assertEqual(result["科学計算根拠"]["law"], "genome_evidence_class")
