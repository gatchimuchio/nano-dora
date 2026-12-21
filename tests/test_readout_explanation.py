# SPDX-License-Identifier: Apache-2.0
from itertools import permutations
import unittest

from nanodora import 判断
from nanodora.readout_explanation import find_readout_explanation as find


class ReadoutExplanationTest(unittest.TestCase):
    question=("In this textbook developmental observation the sensor ORF is fused to mCherry; "
              "the adaptor ORF is fused to eGFP. On a Western blot both proteins give a signal "
              "proportional to the actin loading. Using confocal microscopy, investigators do not "
              "observe a green signal. Which of the hypotheses is the most likely explanation?")
    choices=("sensor and adaptor are in a paracrine relationship",
             "adaptor-eGFP is retained in a compartment",
             "the enhancer for sensor and adaptor is missing",
             "adaptor and eGFP are out of frame")

    def test_scoped_relative_comparison_and_permutation(self):
        for choices in permutations(self.choices):
            result,=find(self.question,choices)
            self.assertEqual(choices[result[0]],self.choices[3])

    def test_observation_and_subject_preserved(self):
        for question in (self.question.replace("green","red"),
                         self.question.replace("both proteins give a signal proportional to the actin loading","protein signal is unknown"),
                         self.question.replace("most likely explanation","confirmed root cause"),
                         "A pathogen-related experiment. "+self.question):
            self.assertFalse(find(question,self.choices))
        for alt in ("a detector malfunction","the other reporter and eGFP are out of frame"):
            self.assertFalse(find(self.question,(*self.choices[:3],alt)))

    def test_core_adopts_conditional_result(self):
        result=判断({"問い":self.question,"候補":list(self.choices)},科学モジュール=True, 科学プロファイル="development")
        self.assertEqual(result["状態"],"COMMIT")
        self.assertEqual(result["採用"]["本文"],self.choices[3])
        self.assertEqual(result["科学計算根拠"]["law"],"conditional_readout_explanatory_scope")
        self.assertIn("conditional",result["科学計算根拠"]["trace"][-3])


if __name__=="__main__":
    unittest.main()
