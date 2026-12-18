# SPDX-License-Identifier: Apache-2.0
"""Generated chemistry and atomic calculations with explicit negative controls."""
from itertools import permutations
from pathlib import Path
import sys
import unittest

sys.path.append(str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_atoms import infer


class AtomsTests(unittest.TestCase):
    def check(self, q, target, *others):
        evidence = None
        for c in permutations((target, *others)):
            found = infer(q, c)
            self.assertIsNotNone(found, q)
            self.assertEqual(c[found[0]], target)
            self.assertTrue(found[1].startswith("atoms_"))
            if evidence is not None:
                self.assertEqual(evidence, found[1:])
            evidence = found[1:]
        self.assertIsNone(infer(q + " This has an additional constraint.", (target, *others)))

    def test_spin_and_magnetic_states(self):
        for name, z, spin in (("carbon", 6, "1"), ("oxygen", 8, "1"), ("neon", 10, "0"),
                              ("phosphorus", 15, "3/2"), ("argon", 18, "0")):
            q = f"Find the total spin quantum number of electrons in the ground state of neutral {name} (Z = {z})."
            self.check(q, spin, "5/2", "3")
            self.assertIsNone(infer(q.replace(f"= {z}", "= 19"), (spin, "5/2")))
        for ell, symbol in enumerate("spdfghi"):
            self.check(f"Find the angular momentum quantum number l for a {symbol} orbital.", str(ell), "12", "17")
            self.check(f"How many orbitals are there in a subshell with l = {ell}?", str(2*ell+1), "14", "16")
            self.check(f"How many electrons can there be in a subshell with l = {ell}?", str(4*ell+2), "15", "17")
        self.assertIsNone(infer("Find the angular momentum quantum number l for a j orbital.", ("7", "8")))

    def test_neutral_atom_binds_count_to_particle(self):
        q = "How many protons, electrons and neutrons are in a neutral atom of 13C?"
        self.check(q, "6 electrons, 6 protons, 7 neutrons", "7 electrons, 6 protons, 6 neutrons",
                   "6 electrons, 6 protons, 6 neutrons")
        self.assertIsNone(infer(q.replace("neutral atom", "charged ion"),
                                ("6 protons, 6 electrons, 7 neutrons", "none")))
        self.assertIsNone(infer(q, ("6 protons, 6 electrons, 7 neutrons", "7 neutrons, 6 electrons, 6 protons")))

    def test_moles_and_average_masses(self):
        self.check("How many moles are in 6.022 × 10^23 atoms?", "1 mole", "1 g", "6 moles")
        self.check("How many particles are there in 2 mmol?", "1.204 × 10^21", "1.204 × 10^23", "2")
        self.assertIsNone(infer("How many moles are in 6.022 × 10^23 atoms?", ("1 mol", "1000 mmol")))
        self.check("The mass of a particle is 1 × 10^-23 g. Find the molar mass of particles.",
                   "6.02 g/mol", "6.02 g", "0.602 g/mol")
        self.check("Calculate the reduced mass of a diatomic molecule in which both atoms have an atomic mass of 16.",
                   "8", "32", "16")
        q = ("A polymer contains 0.25 mole fraction with molecular weight 100 and 0.75 mole fraction with molecular "
             "weight 200. Find the number average molecular weight, M_n and weight average molecular weight, M_w.")
        right = "M_n = 175 g/mol, M_w = 185.714 g/mol"
        self.check(q, right, "M_n = 185.714 g/mol, M_w = 175 g/mol", "M_n = 175 g, M_w = 185.714 g/mol")
        self.assertIsNone(infer(q.replace("0.25", "0.15"), (right, "other")))

    def test_complete_abundance_table(self):
        q = ("Carbon exists in two isotopic forms. The atomic masses and percent occurrences of these isotopes "
             "are listed in the following table: Isotopic mass (amu) Percent occurrence 12 99% 13 1%. "
             "Calculate the average atomic mass of carbon.")
        self.check(q, "12.01 amu", "12.99 amu", "12.01 g")
        for invalid in (q.replace("99%", "98%"), q.replace("13 1%", "12 1%"), q.replace("two", "three")):
            self.assertIsNone(infer(invalid, ("12.01 amu", "12 amu")))

    def test_acidity_temperature_and_units(self):
        self.check("Find the pH of a solution whose hydronium ion concentration is 2 × 10^-5 M.",
                   "4.699", "4.699 M", "5.301")
        q = "Calculate the pH of a neutral solution at 40°C. pK_W = 13.54 at 40°C."
        self.check(q, "6.77", "7", "13.54")
        self.assertIsNone(infer(q.replace("at 40", "at 30", 1), ("6.77", "7")))
        for x in ("-2 M", "1e-6 m", "1e-6 g", "0 M"):
            self.assertIsNone(infer(f"Find the pH of a solution whose hydrogen ion concentration is {x}.", ("6", "7")))
        q = "A solution has a hydronium ion concentration of 10^-4 M. What is the pH of the solution? Is the solution acidic or basic?"
        self.check(q, "4, acidic", "4, basic", "10, basic")

    def test_equilibrium_controls(self):
        q = "Find the ionization constant, Ka, for a weak monoprotic acid if a 0.11 M solution has a pH of 2?"
        self.check(q, "0.001", "0.0001", "0.01")
        self.assertIsNone(infer(q.replace("0.11", "0.01"), ("0.001", "0.0001")))
        q = "Find the pH of a solution of 0.1 M weak monoprotic acid. Assume a K_a value of 0.00001."
        self.check(q, "3", "2", "4")
        self.assertIsNone(infer(q, ("3", "3.002", "4")))
        self.assertIsNone(infer(q.replace("monoprotic", "diprotic"), ("3", "2")))
        q = ("Find the pH of a 0.1 M solution of sodium acetate. The dissociation constant of acetic acid is 0.00001.")
        self.check(q, "9", "5", "8")
        self.assertIsNone(infer(q.replace("acetate", "other"), ("9", "5")))

    def test_ideal_gas_and_spectral_frequency(self):
        self.check("Find the mean translational kinetic energy of 2 moles of ideal gas in J at 300 K.",
                   "7483", "2494", "7483 g")
        self.check("Find the frequency of the hydrogen transition n=3 → n=2.",
                   "4.567 × 10^14 Hz", "4.567 × 10^14 J", "3.0 × 10^14 Hz")
