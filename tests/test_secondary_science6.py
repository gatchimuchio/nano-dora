# SPDX-License-Identifier: Apache-2.0
"""Synthetic guards for further science-6 adapters."""

from fractions import Fraction
import unittest

from nanodora.assay_readout6 import find_assay_readout6
from nanodora.basicbio6 import find_basicbio6
from nanodora.organic_structure6 import find_organic_structure6
from nanodora.two_body6 import compare_two_body_kinetic, find_two_body6


class SecondaryScienceTest(unittest.TestCase):
    def test_composed_rest_frame_difference(self):
        heavy,light,exact,approx=compare_two_body_kinetic(Fraction(50),Fraction(24,25),Fraction(3))
        self.assertEqual((heavy,light),(36,12))
        self.assertEqual(exact,Fraction(13,25))
        self.assertEqual(approx,Fraction(1,2))
        q=("A fictional parent at rest has rest-mass energy of 50 GeV. It gives two daughters. "
           "One is 3 times as massive as the other; the sum is 96% of the parent rest mass. "
           "What is the difference in the kinetic energy of the heavier fragment from the classical approximation?")
        choices=("10 MeV","20 MeV","40 MeV","0")
        (match,)=find_two_body6(q,choices)
        self.assertEqual(match[:4],(1,"two_body_relativistic_vs_classical_kinetic_energy",20.0,"MeV"))
        self.assertEqual(find_two_body6(q,choices[::-1])[0][0],2)
        self.assertEqual(find_two_body6(q+" It also produces a photon.",choices),())

    def test_attaches_aldehyde_not_alkene(self):
        q=("Choose the suitable reagent and catalyst for an acid-catalyzed enamine condensation.\n"
           "2-methylpiperidine + A (B, Heat, solvent) -> 1-(cyclopentylidenemethyl)-2-methylpiperidine")
        c=("A = vinylcyclopentane, B = TsOH",
           "A = cyclopentanecarbaldehyde, B = TsOH",
           "A = cyclopentanecarbaldehyde, B = acetic acid")
        p=find_organic_structure6(q,c)
        self.assertEqual(len(p),1)
        self.assertEqual(p[0][:3],(1,"enamine_carbonyl_and_textbook_dehydrating_catalyst","cyclopentanecarbaldehyde"))
        self.assertFalse(find_organic_structure6(q.replace("Heat, solvent","Heat, aqueous buffer"),c))

    def test_inventory_tracks_carbon_transfer_changes(self):
        q=("Propanal was treated with ethylmagnesium chloride, forming product 1.\n"
           "1 was treated with PCC, forming product 2.\n"
           "2 was treated with dimethylsulfoxonium methylide, forming product 3.\n"
           "How many carbon atoms are there in product 3?")
        c=("7","6","5")
        self.assertEqual(find_organic_structure6(q,c)[0][0],1)
        self.assertEqual(find_organic_structure6(q.replace("ethylmagnesium","propylmagnesium"),c)[0][0],0)
        self.assertFalse(find_organic_structure6(q.replace("2 was treated","9 was treated"),c))

    def test_stated_full_saturation_keeps_an_unstrained_ring(self):
        q=("What is the degree of unsaturation of the product obtained when "
           "3-formyl-4-vinylcyclohept-2-enecarboxylic acid is reacted with a complete hydrogenation and deoxygenation model?")
        (p,)=find_organic_structure6(q,("2","1","0"))
        self.assertEqual(p[:3],(1,"hydrogen_deficiency_after_bond_order_reduction",1.0))
        self.assertFalse(find_organic_structure6(q.replace("4-vinyl","9-vinyl"),("2","1","0")))

    def test_geminal_ring_protons_keep_relative_orientation(self):
        q=("How many distinct proton signals appear in the 1H NMR of ethyl 1-fluorocyclopentanecarboxylate?")
        c=("6 signals","7 signals","8 signals","10 signals")
        self.assertEqual(find_organic_structure6(q,c)[0][:3],(0,"geminal_ring_proton_symmetry_orbits",6.0))
        self.assertEqual(find_organic_structure6(q.replace("pentane","heptane"),c)[0][0],2)
        self.assertFalse(find_organic_structure6(q.replace("1-fluoro","3-fluoro"),c))

    def test_fixed_readout_not_functional_binding(self):
        q=("ChIP-seq on a formaldehyde-fixed mouse sample yielded peaks that vanished when "
           "formaldehyde + DSG fixation was used. Where are they most likely to occur?")
        c=("At random loci","At transcriptionally active genes","At inactive intergenic sites")
        (p,)=find_assay_readout6(q,c)
        self.assertEqual(p[:2],(1,"enrichment_artifact_localization"))
        self.assertFalse(find_assay_readout6(q.replace("vanished","remained"),c))
        self.assertFalse(find_assay_readout6(q.replace("mouse","viral"),c))
        self.assertFalse(find_assay_readout6(q.replace("most likely","least likely"),c))

    def test_chemical_representation_checks_are_not_docking(self):
        q=("A ligand with multiple stereoisomers and tautomeric states is being considered for drug discovery. "
           "Which representation should be considered before docking?")
        c=("Single most stable tautomer", "First run simulations on one stereoisomer",
           "Represent plausible tautomeric and stereoisomeric states")
        self.assertEqual(find_assay_readout6(q,c)[0][:2],(2,"ligand_state_representation_before_scoring"))
        self.assertFalse(find_assay_readout6(q.replace("tautomeric","physical"),c))
        self.assertFalse(find_assay_readout6(q,c[:2]+("Do not consider any tautomeric or stereoisomer states",)))

    def test_transcriptional_enrichment_not_replication(self):
        q="Which complex is expected to be least enriched in Saccharomyces cerevisiae active chromatin?"
        c=("transcription pre-initiation complex","nucleosome complex","prereplication complex")
        self.assertEqual(find_assay_readout6(q,c)[0][:2],(2,"transcription_readout_excludes_replication_licensing"))
        self.assertFalse(find_assay_readout6(q.replace("active chromatin","whole-cell proteome"),c))
        self.assertFalse(find_assay_readout6(q.replace("least enriched","least likely to be absent"),c))

    def test_distinguishes_namespace_collapse_and_wrong_join(self):
        q=("Which issues can cause difficult-to-spot errors in genomic analysis?\n"
           "- Mutually incompatible data formats\n- Uniform chr prefix mismatch\n"
           "- Genome assembly mismatch\n- Wrong identifier conversion")
        c=("3 and 4","2, 3 and 4","All of the above")
        self.assertEqual(find_basicbio6(q,c)[0][0],0)
        self.assertEqual(find_basicbio6(q.replace("Uniform chr prefix mismatch","Contig alias mismatch"),c)[0][0],1)
