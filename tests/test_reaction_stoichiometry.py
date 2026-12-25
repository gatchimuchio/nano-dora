# SPDX-License-Identifier: Apache-2.0
import unittest
from nanodora.reaction_stoichiometry import atom_counts,balance,observe,find_reaction_stoichiometry as find


class ReactionStoichiometryTest(unittest.TestCase):
    def check(self,q,choices,expected):
        r=find(q,choices)
        self.assertEqual(len(r),1,(q,r,observe(q)))
        self.assertEqual(choices[r[0][0]],expected)
        self.assertEqual(find(q,choices[::-1]),((len(choices)-1-r[0][0],*r[0][1:]),))

    def test_atom_groups(self):
        self.assertEqual(atom_counts("Al2(SO4)3"),{"Al":2,"S":3,"O":12})
        self.assertEqual(atom_counts("Ca(OH)2"),{"Ca":1,"O":2,"H":2})
        for f in ("Zz3","Na+","Fe02","Ca(OH","H2O)","H0","H2.5"):
            self.assertIsNone(atom_counts(f),f)

    def test_general_atom_balance(self):
        self.assertEqual(balance("Fe + O2 -> Fe2O3").coefficients,(4,3,2))
        self.assertEqual(balance("Ca(OH)2 + H3PO4 -> Ca3(PO4)2 + H2O").coefficients,(3,2,1,6))
        self.assertEqual(balance("C3H8 + O2 -> CO2 + H2O").coefficients,(1,5,3,4))
        self.assertIsNone(balance("C + O2 -> CO + CO2"))
        self.assertIsNone(balance("H2 + O2 -> CO2"))
        self.assertIsNone(balance("H2O -> H2O"))
        self.assertIsNone(balance("Fe + O2 -> Fe2O3",require_balanced=True))

    def test_choice_vector_and_single_coefficient(self):
        q="Find the smallest integer coefficients for the reaction: Ca(OH)2 + H3PO4 -> Ca3(PO4)2 + H2O."
        self.check(q,("1,2,3,6","3,2,1,6","3,2,1,3","6,4,2,12"),"3,2,1,6")
        q="Balance the reaction: Fe + O2 -> Fe2O3. What is the smallest whole-number coefficient of Fe2O3?"
        self.check(q,("1","2","3","4"),"2")

    def test_extent_and_limiting_reactant(self):
        q="Given the balanced reaction: 2H2 + O2 -> 2H2O. Initial amounts are H2 = 3 mol and O2 = 2 mol. What is the limiting reactant?"
        self.check(q,("O2","H2O","H2"),"H2")
        q=q.replace("limiting reactant","maximum amount of H2O produced")
        self.check(q,("1.5 mol","2 mol","3 mol","4 mol"),"3 mol")
        self.check(q.replace("3 mol","5000 mmol"),("1.5 mol","2 mol","3 mol","4 mol"),"4 mol")
        self.assertEqual(find(q.replace("O2 = 2 mol","O2 = 2 mol and O2 = 3 mol"),("1 mol","2 mol","3 mol","4 mol")),())
        self.assertEqual(find(q,("3 mol","3000 mmol","1 mol","2 mol")),())
        self.assertEqual(find(q.replace("2H2","H2",1),("1 mol","2 mol","3 mol","4 mol")),())
        self.assertEqual(find(q.replace("and O2 = 2 mol",""),("1 mol","2 mol","3 mol","4 mol")),())

    def test_public_api(self):
        from nanodora import 判断
        q="Find the smallest integer coefficients for the reaction: Fe + O2 -> Fe2O3."
        choices=["4,3,2","2,1,1","3,4,2","2,2,1"]
        result=判断({"問い":q,"候補":choices},科学モジュール=True)
        self.assertEqual(result["状態"],"COMMIT")
        self.assertEqual(result["採用"]["本文"],choices[0])
        self.assertEqual(result["科学計算根拠"]["law"],"reaction_primitive_integer_balance")


if __name__=="__main__":
    unittest.main()
