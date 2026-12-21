# SPDX-License-Identifier: Apache-2.0
"""Synthetic variations and abstention checks for scientific supplements."""

import unittest
from unittest.mock import patch
from nanodora import 判断
from nanodora.organic_mechanisms6 import find_organic_mechanisms6
from nanodora.aromatic_constraints6 import find_aromatic_constraints6, _candidate_sites, _rings_match


class OrganicMechanisms(unittest.TestCase):
    def expect(self, question, choices, law, solve=find_organic_mechanisms6):
        (first,)=solve(question,choices)
        self.assertEqual(first[:2],(0,law))
        (reverse,)=solve(question,tuple(reversed(choices)))
        self.assertEqual(reverse,(len(choices)-1,*first[1:]))
        self.assertFalse(solve(question,(choices[0],*choices)))
        return first

    def test_pinacol_and_valid_alcohol(self):
        self.expect(
            "Identify the reactants.\nA + H2SO4 -> spiro[4.5]decan-6-one\n"
            "B + BuLi + H+ -> 1-phenylbut-3-en-1-ol",
            ("A = octahydronaphthalene-4a,8a-diol, B = (((prop-2-en-1-yl)oxy)methyl)benzene",
             "A = spiro[4.5]decan-6-ol, B = (((prop-2-en-1-yl)oxy)methyl)benzene",
             "A = octahydronaphthalene-4a,8a-diol, B = phenylbut-3-en-1-one"),
            "pinacol_rearrangement_and_ether_isomerization",
        )

    def test_both_claisen_and_atom_balance(self):
        self.expect(
            "Predict the thermal sigmatropic rearrangement.\n"
            "hexa-1,5-diyne + Heat -> B\n2-((vinyloxy)methyl)pent-1-ene + Heat -> C",
            ("B = 3,4-dimethylenecyclobut-1-ene, C = 4-methyleneheptanal",
             "B = 3,4-dimethylenecyclobutane, C = 4-methyleneheptanal",
             "B = 3,4-dimethylenecyclobut-1-ene, C = 4-methyleneheptan-1-ol"),
            "thermal_sigmatropic_formula_and_carbonyl",
        )

    def test_metathesis_balances_ring_endpoints(self):
        self.expect(
            "Identify the starting material.\n"
            "A + ruthenium catalyst + but-1-ene -> 1-(but-1-en-1-yl)-2-vinylcyclohexane",
            ("bicyclo[4.2.0]oct-7-ene","bicyclo[4.2.0]oct-6-ene","bicyclo[3.2.0]hept-6-ene"),
            "fused_cycloalkene_ring_opening_metathesis",
        )

    def test_enamine_regenerates_carbonyl(self):
        self.expect(
            "Identify the final product.\ncyclopentanone + morpholine + (A, acrolein, H3O+) -> B",
            ("A = TsOH, B = 3-(2-oxocyclopentyl)propanal",
             "A = HCl, B = 3-(2-oxocyclopentyl)propanal",
             "A = TsOH, B = 1-cyclopentylmorpholine"),
            "stork_enamine_michael_hydrolysis",
        )

    def test_aqueous_uses_grounded_species_not_numbers(self):
        question=("For SN2 arrange nucleophiles from most reactive to least in water.\n"
                  "4. hydroxide\n1. acetate\n3. methanol\n7. butanethiolate\n9. cyclopentan-1-olate")
        choices=("7, 4, 9, 1, and 3","4, 7, 9, 1, and 3","7, 4, 1, 9, and 3")
        self.expect(question,choices,"aqueous_textbook_sn2_nucleophile_order")
        self.assertFalse(find_organic_mechanisms6(question.replace("water","DMSO"),choices))

    def test_aldol_oxidative_opening_accounts_for_carbon(self):
        self.expect(
            "Identify the product obtained when 4-methylheptanedial is reacted.\n"
            "1. NaOH, water, heat\n2. CH3MgBr, H3O+\n3. PCC\n4. O3, H2O",
            ("4-methyl-6,7-dioxooctanoic acid","4-methyl-6,7-dioxononanoic acid",
             "4-methyl-6,7-dioxooctanal"),
            "aldol_ring_oxidative_cleavage_connectivity",
        )

    def test_two_beta_bonds_use_present_hydrogens(self):
        self.expect(
            "Choose the major products.\n"
            "2-propyl-2,6-dimethylcyclohexan-1-one + methyl acrylate (t-BuOK) -> A\n"
            "1-nitroethane + (KOH, but-2-enenitrile, H2O) -> B",
            ("A = methyl 3-(3-propyl-1,3-dimethyl-2-oxocyclohexyl)propanoate, B = 3-methyl-4-nitropentanenitrile",
             "A = methyl 3-(3-propyl-1,3-dimethyl-2-oxocyclohexyl)propanoate, B = 2,3-dimethyl-4-nitrobutanenitrile",
             "A = methyl 3-(3-propyl-3,5-dimethyl-4-oxocyclohexyl)propanoate, B = 3-methyl-4-nitropentanenitrile"),
            "michael_alpha_proton_and_beta_connectivity",
        )

    def test_three_independent_conjugate_additions(self):
        self.expect(
            "Choose products and reactants of Michael addition.\n"
            "diethyl malonate + ethyl 3-(phenyl)acrylate + (NaOEt, EtOH) -> A\n"
            "1-(cyclopent-1-en-1-yl)morpholine + but-2-enenitrile + (H3O+) -> B\n"
            "C + but-3-en-2-one + (NaOH, H2O) -> 2-(3-oxobutyl)cyclopentane-1,3-dione",
            ("A = triethyl 2-(phenyl)propane-1,1,3-tricarboxylate, B = 3-(2-oxocyclopentyl)butanenitrile, C = cyclopentane-1,3-dione",
             "A = triethyl 3-(phenyl)propane-1,1,2-tricarboxylate, B = 3-(2-oxocyclopentyl)butanenitrile, C = cyclopentane-1,3-dione",
             "A = triethyl 2-(phenyl)propane-1,1,3-tricarboxylate, B = 3-(2-oxocyclopentyl)butanenitrile, C = cyclohexane-1,3-dione"),
            "three_michael_beta_connectivity_checks",
        )

    def test_new_dione_carbonyl_requires_enolizable_alpha(self):
        self.expect(
            "Identify the starting materials for these reactions.\n"
            "A + (NaNO2, HCl, H2O) -> 4-methylcyclohexane-1,2-dione\n"
            "B + (NaNO2, HCl, H2O) -> 5-methylheptane-2,3-dione",
            ("A = 4-methylcyclohexan-1-one, B = 5-methylheptan-2-one",
             "A = 4-methylcyclohexane-1,2-diol, B = 5-methylheptan-2-one",
             "A = 4-methylcyclohexan-1-one, B = 5-methylheptane-2,3-diol"),
            "ketone_alpha_nitrosation_vicinal_dione",
        )

    def test_ring_and_aldol_reagent_classes(self):
        self.expect(
            "Identify the correct sequence of reagents for the synthesis of [1,1'-bi(cyclohexylidene)]-2-one "
            "starting from 1,6-dibromohexane.",
            ("1. Zn, ether\n2. Br2/hv\n3. Aq. NaOH\n4. PCC\n5. Aq. KOH",
             "1. Zn, ether\n2. HBr\n3. Aq. NaOH\n4. PCC\n5. Aq. KOH",
             "1. Zn, ether\n2. Br2/hv\n3. Aq. NaOH\n4. LiAlH4\n5. Aq. KOH"),
            "ring_closure_alcohol_oxidation_and_aldol",
        )

    def test_aromatic_symmetry_and_directors(self):
        self.assertEqual(_candidate_sites(("acetyl", None,None,None,None,None),"bromo"), (2,4))
        self.assertEqual(_candidate_sites(("tert-butyl", None,None,None,None,None),"sulfonic"), (3,))
        self.assertTrue(_rings_match(("acetyl",None,"bromo",None,None,None),
                                     (None,"bromo",None,"acetyl",None,None)))
        self.expect(
            "Which sequence of reactions from the following options would lead to the synthesis of "
            "6-(tert-butyl)-1-ethoxy-5-nitrobenzene, beginning with benzene?",
            ("i) t-BuCl/AlCl3; ii) SO3/H2SO4; iii) HNO3/H2SO4; iv) Fe/HCl; v) NaNO2/HCl; "
             "vi) HNO3/H2SO4; vii) H3O+, H2O/Heat; viii) dilute H2SO4; ix) NaOH/EtBr",
             "i) Fe/HCl; ii) t-BuCl/AlCl3; iii) Br2/FeBr3; iv) HNO3/H2SO4",
             "i) Br2/FeBr3; ii) HNO3/H2SO4; iii) CH3COCl/AlCl3; iv) HNO3/H2SO4"),
            "aromatic_substitution_ring_position_constraints",find_aromatic_constraints6,
        )

    def test_conflicting_supplemental_proposals_preserve_off(self):
        q="Which event is supported?"
        r={"問い":q,"候補":["one","two","three"]}
        def module(text):
            return lambda _,choices: ((choices.index(text),text,text,None,("proof",)),)
        with patch("nanodora.scientific._SUPPLEMENTAL",((module("one"),"t"),(module("two"),"t"))):
            out=判断(r,科学モジュール=True, 科学プロファイル="development")
            self.assertIsNone(out.pop("科学計算根拠"))
            self.assertEqual(out,判断(r))

    def test_first_position_is_not_a_derivation(self):
        q="Which event is supported?"
        r={"問い":q,"候補":["one","two","three"]}
        unstable=lambda _,c: ((0,"position","x",None,("fixed_position",)),)
        with patch("nanodora.scientific._SUPPLEMENTAL",((unstable,"test"),)):
            res=判断(r,科学モジュール=True, 科学プロファイル="development")
            self.assertIsNone(res["科学計算根拠"])


if __name__=="__main__":
    unittest.main()
