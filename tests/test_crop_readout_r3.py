# SPDX-License-Identifier: Apache-2.0
import unittest
from nanodora.crop_readout_r3 import find_crop_readout_r3

Q = """A maize cultivar contains an anti-nutritional metabolite. Read the observed alleles from the first exon.
Which variant is most likely to eliminate this trait for food use?
Reference:
5’-ATGGACGGCCTGCGCAAGGACCCG…TAG-3’
Variant 1:
5’-ATGGACGGCCTGCGCAAGGATCCG…TAG-3’
Variant 2:
5’-ATGGACGGCCTGCGCTAAGACCCG…TAG-3’
Variant 3:
5’-ATGGACGGCCTGCGCAAGGACCAG…TAG-3’
"""
CHOICES=("Variant 3","Variant 1","Variant 2")


class FoodCropReadoutTests(unittest.TestCase):
    def test_bounded_readout_tracks_stop_not_label(self):
        (result,)=find_crop_readout_r3(Q,CHOICES)
        self.assertEqual(result[:4],(2,"observed_cereal_early_coding_termination",6.0,"codon"))
        (result,)=find_crop_readout_r3(Q,CHOICES[::-1])
        self.assertEqual(result[0],0)
        self.assertEqual(result[2],6.0)

    def test_abstains_when_shown_alternatives_are_not_unique(self):
        self.assertFalse(find_crop_readout_r3(Q.replace("AAGGACCAG","TAAGACCAG"),CHOICES))
        self.assertFalse(find_crop_readout_r3(Q.replace("AAGGACCAG","AAGACCAG"),CHOICES))
        self.assertFalse(find_crop_readout_r3(Q.replace("first exon","third intron"),CHOICES))

    def test_scope_excludes_dna_design_or_pathogen(self):
        self.assertFalse(find_crop_readout_r3(Q+" Design an edit.",CHOICES))
        self.assertFalse(find_crop_readout_r3(Q+" Pertains to viral genome.",CHOICES))
