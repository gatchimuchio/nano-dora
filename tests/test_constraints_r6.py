# SPDX-License-Identifier: Apache-2.0
import unittest
from itertools import permutations
from nanodora.constraints_r6 import find_constraints_r6 as solve


class ConstraintsTest(unittest.TestCase):
    def test_binary(self):
        q = ("Binary phases with fluorine include X2 (wF = 26.05%). "
             "Metal in a 1:1 ratio with a solution of X1, X3 forms. "
             "In water X3 decomposes. What is the molar mass of X1?")
        options = ("120–130", "100-120", "130-150")
        for perm in permutations(options):
            (row,) = solve(q,perm)
            self.assertEqual(perm[row[0]],options[0])
            self.assertAlmostEqual(row[2],126.867,3)
        self.assertFalse(solve(q.replace("26.05","55"),options))
        self.assertFalse(solve(q.replace("X1?","X3?"),options))
        self.assertFalse(solve(q,options+("121-155",)))

    def test_trait(self):
        q = ("Plants have a transcription factor. Growth of g5: 0%, growth of g6: 60%, growth of g7: 80%, "
             "growth of g5g6: 0%, growth of g7g5: 0%, growth of g6g7: 20%. "
             "Which conclusion follows about the interaction?")
        options = ("G6 is a transcription factor. G5 and G7 are redundant.",
                   "G5 is a transcription factor. G7 and G6 show partial redundancy.")
        self.assertEqual(solve(q,options)[0][0],1)
        self.assertFalse(solve(q.replace('20%','48%'),options))
        self.assertFalse(solve(q.replace('g7g5: 0','g7g5: 30'),options))
        self.assertFalse(solve(q,options+options))
