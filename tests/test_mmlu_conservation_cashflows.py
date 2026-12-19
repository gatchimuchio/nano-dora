import sys
from pathlib import Path
import unittest
from fractions import Fraction
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'benchmarks/mmlu-pro'))
from mmlu_stoichiometric import formula,balance,infer as chem
from mmlu_cashflows import present,periodic_payment,annuity_value,infer as cash
class Conservation(unittest.TestCase):
    def test_formula(self):
        self.assertEqual(formula('Ca(OH)2'),{'Ca':1,'O':2,'H':2})
        self.assertEqual(formula('Al2(SO4)3'),{'Al':2,'S':3,'O':12})
        for invalid in ('Xy3','Ca(OH','OH0','H999999','Fe+'):
            with self.assertRaises(ValueError):formula(invalid)
    def test_balance(self):
        self.assertEqual(balance(['Al','O2'],['Al2O3']),(4,3,2))
        self.assertEqual(balance(['Na','Cl2'],['NaCl']),(2,1,2))
        with self.assertRaises(ValueError):balance(['H2'],['CO2'])
    def test_candidate_order(self):
        q='Balance the chemical equation: Al + O2 -> Al2O3.'
        c=['2, 1, 2','4, 3, 2','3, 4, 2']
        self.assertEqual(chem(q,c)[0],1)
        self.assertEqual(chem(q,c[::-1])[0],1)
        self.assertIsNone(chem(q,c+[c[1]]))
    def test_composition(self):
        q='A compound is 40.0% carbon, 6.7% hydrogen, and 53.3% oxygen. What is its empirical formula?'
        c=['C2H4O2','CH2O','CH4O']
        self.assertEqual(chem(q,c)[0],1)
        self.assertIsNone(chem(q.replace('53.3','20.0'),c))
class Cashflows(unittest.TestCase):
    def test_annuity(self):
        r=Fraction(1,100);p=Fraction(2000);n=24
        self.assertEqual(annuity_value(periodic_payment(p,r,n),r,n),p)
        self.assertEqual(present([(1,10),(2,10)],r),annuity_value(Fraction(10),r,2))
        self.assertEqual(annuity_value(Fraction(5),0,3),15)
    def test_inverse(self):
        q='Calculate the interest rate (between 0 and 1) for an account that started with $1000 and now has $1210 and has been compounded annually for the past 2 years. Answer with the numeric value.'
        c=['0.05','0.1','0.15']
        self.assertEqual(cash(q,c)[0],1)
        self.assertIsNone(cash(q,c+['0.10']))
        self.assertIsNone(cash(q.replace('annually','randomly'),c))
if __name__=='__main__':unittest.main()
