# SPDX-License-Identifier: Apache-2.0
import unittest

from nanodora.physical_conventions_r4 import find_physical_conventions_r4


class PhysicalConventionsTests(unittest.TestCase):
    def test_color_prior_can_be_overridden_by_measurement(self):
        body = "A fluorescent probe emits light at 548 nm. What color of light is absorbed?"
        cs = ("Violet", "Red", "Blue", "Yellow")
        prior, = find_physical_conventions_r4(body, cs)
        self.assertEqual(prior[:2], (2, "normal_fluorescence_smallest_positive_shift_prior"))
        self.assertIn("emission_alone_does_not_determine_measured_absorption", prior[-1])
        measured, = find_physical_conventions_r4(body + " The Stokes shift is 135 nm.", cs)
        self.assertEqual(measured[:4], (0, "visible_absorption_color_from_wavelength", 413.0, "nm"))
        self.assertFalse(find_physical_conventions_r4(body + " This is anti-Stokes luminescence.", cs))
        self.assertFalse(find_physical_conventions_r4(body + " The Stokes shift is 42 eV.", cs))

    def test_color_energy_and_permutation(self):
        q = "A dye emits photons with an energy of 2.68 eV. What color of light is absorbed?"
        choices = ("Green light", "Purple light", "Orange light", "Blue light")
        outcome, = find_physical_conventions_r4(q, choices)
        self.assertEqual(outcome[0], 3)
        reversed_outcome, = find_physical_conventions_r4(q, choices[::-1])
        self.assertEqual(reversed_outcome, (0, *outcome[1:]))
        self.assertFalse(find_physical_conventions_r4(q.replace("absorbed", "reflected"), choices))

    def test_cyclic_hydrogen_balance_transfers_with_numbers(self):
        q = ("An equimolar mixture changes by disproportionation to a different equimolar mixture. "
             "The first decolorizes bromine water, the second does not decolorize bromine water. "
             "Hydrogenation of either gives only one hydrocarbon, a common solvent with a "
             "hydrogen mass fraction of 14.29%. Find the combined number of hydrogen atoms.")
        choices = ("10 hydrogens", "26", "22", "14")
        a, = find_physical_conventions_r4(q, choices)
        self.assertEqual(a[:4], (2, "monocyclic_disproportionation_minimum_common_solvent_prior", 22.0, "atoms"))
        b, = find_physical_conventions_r4(q + " The common solvent contains 8 carbon atoms.", choices)
        self.assertEqual(b[0], 1)
        self.assertEqual(b[2], 26.0)
        self.assertFalse(find_physical_conventions_r4(q.replace("equimolar mixture", "non-equimolar mixture"), choices))
        self.assertFalse(find_physical_conventions_r4(q.replace("14.29","5.40"), choices))

    def test_regioselectivity_checks_partial_not_total_order(self):
        q = ("Electrophilic bromination yields several monobromo isomers. Rank the following "
             "in order of decreasing para-isomer fraction.\n"
             "8. chlorobenzene\n2. toluene\n4. nitrobenzene\n9. methyl benzoate")
        choices = ("8 > 2 > 9 > 4", "8 > 2 > 4 > 9", "2 > 8 > 9 > 4")
        a, = find_physical_conventions_r4(q, choices)
        self.assertEqual(a[:3], (0, "conditional_aryl_para_selectivity_partial_order", "4<9<2<8"))
        b, = find_physical_conventions_r4(q, choices[::-1])
        self.assertEqual(b,(2,*a[1:]))
        self.assertFalse(find_physical_conventions_r4(q + "\nThe experiments used different solvents.", choices))
        q2 = q.replace("2. toluene", "2. ethylbenzene")
        self.assertFalse(find_physical_conventions_r4(q2, choices))

    def test_unsafe_subject_is_not_supported(self):
        q = "An explosive dye emits light with energy of 2.4 eV. What color of light is absorbed?"
        self.assertFalse(find_physical_conventions_r4(q, ("Blue", "Violet", "Green")))
