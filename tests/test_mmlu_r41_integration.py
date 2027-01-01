# SPDX-License-Identifier: Apache-2.0
"""New knowledge, finite observation and quantitative routes via public API."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"benchmarks/mmlu-pro"),str(ROOT/"benchmarks/core-support")]
from mmlu_pro_proof import find_proof,verify_proof
from specialist_module import SpecialistCalculations
from nanodora import 判断,支援設定
from mmlu_r41_registry import infer
import mmlu_r40_registry as r40

CASES=[
    ("What is the characteristic of idempotent operation?",
     ["repetition invariance","loss of synchronization"],0),
    ("What is the function of prosopography?",
     ["collect prices in a market","analyze collective biographical patterns"],1),
    ("What is the characteristic of defeasible reasoning?",
     ["fixed conclusion regardless of evidence","revisability by counterevidence"],1),
    ("What is the location of anatomical dead space?",
     ["intracellular volume","conducting airways"],1),
    ("Ada studies ceramics. Ada studies forestry. Bea studies forestry. Bea studies medicine. What do Ada and Bea both study?",
     ["ceramics","forestry","medicine"],1),
    ("Aster has a mass of 2 kg. Birch has a mass of 500 g. What is the total mass of Aster and Birch?",
     ["2.5 kg","2 kg","500 g"],0),
    ("An ideal Stern-Volmer fluorescence quenching has unquenched intensity 100 and quenching coefficient 2 and normalized quencher concentration 2. Find quenched intensity.",
     ["30","20","50"],1),
    ("A sample correlation using the Fisher z transformation has sample correlation coefficient 0.5. Find Fisher z score.",
     ["0.549306","1.3","0.125"],0),
]

class R41Integration(unittest.TestCase):
    def test_public_proof_and_judgment(self):
        support=支援設定(登録能力=(SpecialistCalculations(),))
        for q,c,i in CASES:
            with self.subTest(q=q):
                p=find_proof(q,c)
                self.assertIsNotNone(p)
                self.assertEqual(p.index,i)
                self.assertTrue(verify_proof(q,c,p))
                obs=SpecialistCalculations().観測(q,c)
                self.assertEqual(len(obs),1)
                row=判断({"問い":q,"候補":c},支援=support)
                self.assertEqual(row["状態"],"COMMIT",row)
                self.assertEqual(row["採用"]["本文"],c[i])

    def test_old_conflict_does_not_call_new(self):
        q="independent input"
        c=["a","b"]
        with patch.object(r40,"quantities",return_value=(0,"q","e","1")), \
             patch.object(r40,"class_logic",return_value=(1,"u","v","2")), \
             patch.object(r40,"sentence_logic",return_value=None), \
             patch.object(r40,"knowledge",return_value=None), \
             patch("mmlu_r41_registry.infer") as late:
            self.assertIsNone(r40.infer(q,c))
            late.assert_not_called()

    def test_old_error_or_reverse_only_blocks_new(self):
        def reverse_only(q,c):
            return None if c[0]=="a" else (0,"old","trace","b")
        def failure(q,c):
            raise ValueError("synthetic older reader error")
        for side_effect in (reverse_only,failure):
            with patch.object(r40,"quantities",side_effect=side_effect), \
                 patch.object(r40,"class_logic",return_value=None), \
                 patch.object(r40,"sentence_logic",return_value=None), \
                 patch.object(r40,"knowledge",return_value=None), \
                 patch("mmlu_r41_registry.infer",return_value=(0,"late","trace","a")):
                self.assertIsNone(r40.infer("ordinary input",["a","b"]))

    def test_new_reverse_only_proposal_blocks_other_witness(self):
        def left(q,c,**kw):
            return (0,"left","w","x") if c[0]=="a" else (1,"left","w","x")
        def right(q,c,**kw):
            return None if c[0]=="a" else (0,"right","w","y")
        with patch("mmlu_r41_registry.quantities",side_effect=left), \
             patch("mmlu_r41_registry.narrative",side_effect=right), \
             patch("mmlu_r41_registry.knowledge",return_value=None):
            self.assertIsNone(infer("input",["a","b"]))

if __name__=="__main__":
    unittest.main()
