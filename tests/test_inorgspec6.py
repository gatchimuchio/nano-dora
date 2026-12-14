# SPDX-License-Identifier: Apache-2.0
"""Synthetic permutations and failure boundaries for analytical additions."""

from nanodora.inorgspec6 import find_inorgspec6


def _assert_law(q, choices, expected, law):
    forward = find_inorgspec6(q, choices)
    reverse = find_inorgspec6(q, choices[::-1])
    assert len(forward) == len(reverse) == 1
    assert forward[0][0:2] == (expected, law)
    assert reverse[0][0] == len(choices)-1-expected
    assert forward[0][1:] == reverse[0][1:]
    return forward[0]


def test_atomization_and_mass_units():
    q = ("Estimate the enthalpy of formation of CH3-CH2-CH3 using "
         "enthalpy of atomization of carbon = 700 kJ/mol, "
         "bond energy H-H = 400 kJ/mol, bond energy C-C = 350 kJ/mol, "
         "bond energy C-H = 410 kJ/mol.")
    c = ("-280 kJ/g", "-6350 kJ/kg", "280 kJ/mol", "6.35 J/g")
    p = _assert_law(q, c, 1, "formation_enthalpy_dimensional_conversion")
    assert p[2:4] == (-280, "kJ/mol")
    assert not find_inorgspec6(q, (*c, "-280 kJ/mol"))
    assert not find_inorgspec6(q.replace("CH3-CH2-CH3", "CH3-CH3-CH3"), c)


def test_aromatic_formula_both_hydrogen_and_dbe():
    q = ("A disubstituted benzene has an ester band in its IR spectrum and its proton NMR "
         "gives six signals: two peaks assigned to aryl protons, two signals assigned to "
         "vinylic protons (one doublet and one doublet of quartets), and two signals due to "
         "methyl groups, without methylene signals. Determine its molecular formula.")
    c = ("C10H10O2", "C12H12O2", "C11H12O2", "C12H14O2")
    p = _assert_law(q, c, 2, "aryl_alkenyl_ester_formula_inventory")
    assert p[2] == "C11H12O2"
    assert not find_inorgspec6(q.replace("six signals", "seven signals"), c)
    assert not find_inorgspec6(q + " A nonaromatic ring is also present.", c)


def test_hydroxide_charge_balance_checks_both_values():
    q = ("Find the minimum volume of 0.20 M monoprotic strong acid to dissolve "
         "0.25 g of Mg(OH)2 in a final volume of 250 mL. Determine the pH.")
    c = ("pH 3.00; 25.00 mL", "pH 2.00; 48.50 mL",
         "pH 3.00; 44.12 mL", "pH 2.00; 44.12 mL")
    _assert_law(q, c, 2, "dissolved_hydroxide_ph_acid_volume_consistency")
    assert not find_inorgspec6(q + " The liquid contains a complexing ligand.", c)
    assert not find_inorgspec6(q + " Ksp = 1e-7.", c)
    assert not find_inorgspec6(q.replace("Mg(OH)2", "Mg(OH)3"), c)


def test_oxygen_thermodynamic_and_kinetic_roles_can_reverse():
    q = ("In the ordinary oxygen reduction comparison, thermodynamically O2 is a ___ "
         "oxidant in acidic media. Kinetically oxygen reacts ___ in alkaline media.")
    c = ("weaker - faster", "stronger / slower", "weaker, slower", "stronger — faster")
    _assert_law(q, c, 3, "aqueous_oxygen_thermodynamic_vs_kinetic_trends")
    flipped = q.replace("acidic media", "basic media").replace("alkaline media", "acidic media")
    _assert_law(flipped, c, 2, "aqueous_oxygen_thermodynamic_vs_kinetic_trends")
    assert not find_inorgspec6(q + " Use the specified catalyst.", c)


def test_stereoisomers_distinct_in_achiral_observations():
    q = ("In a proton NMR trace the two peaks correspond to the same proton. "
         "We rule out spin-spin coupling. HPLC-MS gives two distinct peaks "
         "with identical mass spectra, both compatible with the expected mass.")
    c = ("precursor contamination", "a pair of enantiomers", "a mixture of epimers", "extra coupling")
    _assert_law(q, c, 2, "same_mass_achiral_spectral_stereoisomer_discrimination")
    assert not find_inorgspec6(q + " A chiral column was used.", c)
    assert not find_inorgspec6(q, (*c, "two conformers"))


def test_proton_activity_and_observed_direction():
    q = ("The batch warmed and its reaction rate decreased. The measured pH changed from "
         "5 to 3. What is a possible cause?")
    c = ("the decreased pressure", "the increased temperature", "the decreased pH",
         "the increased volume")
    p = _assert_law(q, c, 2, "proton_activity_change_under_rate_perturbation")
    assert "100" in p[4][0]
    assert not find_inorgspec6(q.replace("5 to 3", "3 to 5"), c)
    assert not find_inorgspec6(q + " The reaction has negative activation energy.", c)


def test_excluded_hazard_classes_cannot_reach_adapter():
    q = ("In the ordinary oxygen reduction comparison, thermodynamically O2 is a ___ oxidant "
         "in acidic solutions. Kinetically oxygen reacts ___ in alkaline solutions. This is for a weapon.")
    assert not find_inorgspec6(q, ("stronger - faster", "weaker - slower"))


def test_epoxide_rearrangement_aryl_symmetry_synthetic_shifts():
    q = ("A precursor Y (C11H12O) undergoes vinyl epoxide rearrangement. "
         "The resulting product has 1H NMR: 2.15 (s,3H), 2.47 (s,3H), 6.51 (d,1H), "
         "7.07 (d,2H), 7.35 (d,2H), 7.75 (d,1H). Its 13C NMR has 199.4 (1C). "
         "Identify the precursor.")
    c = ("2-(2-methylstyryl)oxirane", "2-styryloxirane", "2-(4-methylstyryl)oxirane",
         "3-methyl-2-styryloxirane")
    _assert_law(q, c, 2, "styryl_epoxide_aryl_symmetry_conservation")
    assert not find_inorgspec6(q.replace("7.35 (d,2H)", "7.35 (t,2H)"), c)
    assert not find_inorgspec6(q.replace("199.4 (1C)", "162.4 (1C)"), c)


def test_spectral_precursor_unifies_aldol_aryls():
    q = ("The substance has molecular formula C8H9NO. It is modeled with "
         "NaNO2 + HCl followed by H2O and then aq. NaOH under heating. Its "
         "1H-NMR: 9.88 (t,1H), 7.01 (d,2H), 6.56 (d,2H), 4.92 (bs,2H), 3.51 (d,2H). "
         "Determine the major product.")
    c = ("2,4-bis(3-hydroxyphenyl)but-2-enal", "3-hydroxy-2,4-bis(4-hydroxyphenyl)butanal",
         "2,4-bis(4-hydroxyphenyl)but-2-enal", "2,4-diphenylbut-2-enal")
    _assert_law(q, c, 2, "arylacetaldehyde_aldol_carbon_mapping")
    assert not find_inorgspec6(q.replace("C8H9NO", "C9H9NO"), c)
    assert not find_inorgspec6(q.replace("9.88 (t,1H)", "9.88 (s,1H)"), c)


def test_norbornene_geometry_noe_assignment_by_integral_and_coupling():
    q = ("Maleic anhydride combines with 1,2,4-trimethyl-cyclopenta-1,3-diene. "
         "Both adducts have molecular formula C12H14O3. In the 2D NOESY spectrum of "
         "the major isomer there is a cross peak absent in the minor isomer.")
    c = ("a 3H singlet at 1.4 ppm and a 1H doublet at 1.6 ppm",
         "a 2H singlet at 3.8 ppm and a 1H doublet at 1.3 ppm",
         "a 3H singlet at 1.0 ppm and a 2H singlet at 3.7 ppm")
    _assert_law(q, c, 1, "endo_norbornene_dienophile_methano_NOE")
    assert not find_inorgspec6(q.replace("C12H14O3", "C12H12O3"), c)
    assert not find_inorgspec6(q + " The exo is the major adduct.", c)


def test_only_relative_configuration_for_cis_cycloaddition():
    q = ("An alkane has two signals, a quartet at 1.18 ppm integrating to 4H and a "
         "triplet at 0.88 ppm integrating to 6H. Monohalogenation and alcoholic NaOH "
         "give an alkene with two geometrical isomers. Which choice is the adduct "
         "of the cis isomer with penta-1,3-dien-1-ol?")
    c = ("(1R,4S,5R,6S)-4,5,6-trimethylcyclohex-2-enol",
         "(1R,4S)-4,6,6-trimethylcyclohex-2-enol",
         "(1R,4S,5R,6R)-4,5,6-trimethylcyclohex-2-enol")
    _assert_law(q, c, 2, "symmetric_alkene_cycloaddition_cis_retention")
    assert not find_inorgspec6(q, (*c, "(1S,4R,5S,6S)-4,5,6-trimethylcyclohex-2-enol"))
    assert not find_inorgspec6(q.replace("cis isomer", "trans isomer"), c)


def test_cage_coupling_and_spectral_consistency():
    q = ("Grob fragmentation of 1,3-dibromoadamantane is supported by its first "
         "product's 1H NMR spectrum: 4.92 (2H), 2.29 (8H), 1.92 (4H), and IR near "
         "1716 cm^-1. It undergoes a Meerwein-Ponndorf-Verley reduction and then "
         "ozonolysis. Determine multiplicity for the furthest downfield proton, "
         "excluding exchangeable protons.")
    c = ("doublet of triplets", "pentet", "triplet", "triplet of triplets")
    _assert_law(q, c, 3, "rigid_cage_methine_vicinal_coupling_classes")
    assert not find_inorgspec6(q.replace("4.92 (2H)", "4.92 (1H)"), c)
    assert not find_inorgspec6(q.replace("1716", "1640"), c)


def load_tests(loader, standard_tests, pattern):
    """Expose the same tests to stdlib unittest and pytest discovery."""
    import unittest

    return unittest.TestSuite(
        unittest.FunctionTestCase(test)
        for name, test in globals().items() if name.startswith("test_") and callable(test)
    )
