# SPDX-License-Identifier: Apache-2.0
import unittest

from nanodora.atom_balance_r3 import find_atom_balance_r3


class AtomBalanceR3Test(unittest.TestCase):
    question = (
        "An equimolar mixture of two generic materials weighing 9.00 g entirely produces gases in the absence of air. "
        "Water collected: 5.40 g. Nonaqueous oxygen collected: 0.80 g. "
        "Single residual gas: 2.24 L at STP. What is the combined atom count?"
    )
    law = "closed_shell_gas_integer_atom_balance"

    def test_conservation_and_permutation(self):
        c = ["21", "23", "25", "27"]
        p, = find_atom_balance_r3(self.question, c)
        self.assertEqual(p[:4], (1, self.law, 23.0, None))
        self.assertEqual(find_atom_balance_r3(self.question, c[::-1])[0][:4], (2, self.law, 23.0, None))

    def test_keeps_ambiguity_and_checks_mass(self):
        self.assertEqual(find_atom_balance_r3(self.question, ["23", "31"]), ())
        self.assertEqual(find_atom_balance_r3(self.question.replace("9.00 g", "8.00 g"), ["23", "25"]), ())
        self.assertEqual(find_atom_balance_r3(self.question.replace("at STP", "at STP (1 bar)"), ["23", "25"]), ())

    def test_scaled_measurements(self):
        q = (self.question.replace("9.00 g", "18.00 g").replace("0.80 g", "1.60 g")
             .replace("5.40 g", "10.80 g").replace("2.24 L", "4.48 L"))
        self.assertEqual(find_atom_balance_r3(q, ["21", "23", "25", "27"])[0][2], 23.0)
