import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_molecular import infer

class Molecular(unittest.TestCase):
    def check(self,q,c,i,tag):
        p=infer(q,c)
        self.assertIsNotNone(p)
        self.assertEqual(p[:2],(i,"molecular_"+tag))
        self.assertEqual(infer(q,c[::-1]),(len(c)-1-i,*p[1:]))
    def test_molality(self):
        q="4.6 g of ethanol (C_2H_5OH, molecular weight = 46 g/mole) is added to 500 g of water. Determine the molality of the resulting solution."
        c=("0.2 molal","0.1 molal","0.4 molal")
        self.check(q,c,0,"molality")
        self.check(q.replace("500 g","1000 g"),c,1,"molality")
        self.assertIsNone(infer(q.replace("500 g","0 g"),c))
    def test_effusion(self):
        q="The time required for a volume of gas, Z, to effuse through a small hole was 40 sec. The time required for the same volume of helium was 20 sec. Calculate the molecular weight of gas Z."
        c=("16amu","4amu","8amu")
        self.check(q,c,0,"effusion")
        self.check(q.replace("40 sec","20 sec"),c,1,"effusion")
    def test_single_mass(self):
        q="What is the mass of one molecule of water (H2O, molecular mass = 18)?"
        c=("2.99e-23 g","5.98e-23 g","6.02e23 g")
        self.check(q,c,0,"single_mass")
        self.check(q.replace("18","36"),c,1,"single_mass")
    def test_single_volume(self):
        q="Amino-acid, a solid, has a molecular weight of 60 g/mole and a density of 2 g/cm^3. What is the volume occupied by one molecule of amino-acid?"
        c=("4.98e-23 cm^3","9.96e-23 cm^3","2.49e-23 cm^3")
        self.check(q,c,0,"single_volume")
        self.check(q.replace("2 g/cm","1 g/cm"),c,1,"single_volume")
    def test_formula(self):
        q="A gas of molecular weight 30 was found to contain 80.0% C and 20.0% H. What is the molecular formula of this compound?"
        c=("C_2H_6","C_4H_12","C_2H_4")
        self.check(q,c,0,"formula")
        self.check(q.replace("30","60"),c,1,"formula")
        self.assertIsNone(infer(q.replace("20.0%","10.0%"),c))
    def test_freezing(self):
        q="Liquid benzene normally freezes at 10°C. When 1 mole of solute is dissolved in 1000 g of benzene, the freezing point of the solution is 8°C. When 5 g of glucose is dissolved in 500 g of benzene, the freezing point is 9°C. What is the molecular weight of glucose?"
        c=("20 g/mole","40 g/mole","80 g/mole")
        self.check(q,c,0,"freezing")
        self.check(q.replace("5 g of glucose","10 g of glucose"),c,1,"freezing")
        self.assertIsNone(infer(q.replace("9°C","10°C"),c))
    def test_molar_ratio(self):
        q="If a membrane contains 50% by weight of lipids and 50% protein, calculate the molar ratio of lipids to proteins. Assume that the lipid molecules have an average molecular weight of 100 and the proteins an average molecular weight of 200."
        c=("2","4","1")
        self.check(q,c,0,"mass_to_mole_ratio")
        self.check(q.replace("200","400"),c,1,"mass_to_mole_ratio")
        self.assertIsNone(infer(q.replace("50% protein","40% protein"),c))
