# SPDX-License-Identifier: Apache-2.0
import unittest
from nanodora.chemical_kinetics_models import find_chemical_kinetics_models as kinetics
from nanodora.chemical_equilibrium_models import find_chemical_equilibrium_models as equilibrium
from nanodora.biological_quantity_models import find_biological_quantity_models as biology

class ChemicalBiologicalQuantityModelTests(unittest.TestCase):
    def check(self,find,q,choices,expected,law=None):
        p=find(q,choices)
        self.assertEqual(len(p),1,(q,p))
        i,*proof=p[0]
        self.assertEqual(choices[i],expected,(q,p))
        self.assertEqual(find(q,choices[::-1]),((len(choices)-1-i,*proof),))
        if law:self.assertEqual(p[0][1],law)
        return p[0]

    def test_integrated_orders(self):
        for order,k,answer in (
                    ("zero","0.25 M/s","0.5 M"),
                    ("first","0.5 s^-1","0.3679 M"),
                    ("second","0.5 L/mol/s","0.5 M")):
            q=f"A {order}-order reaction has initial concentration of 1 M and rate constant of {k}. Elapsed time is 2 s. Calculate the remaining concentration."
            self.check(kinetics,q,("0.5 M","0.3679 M","2 M","0.9 M"),answer)
        q="A first-order reaction has initial concentration = 1 M, remaining concentration = 0.25 M and elapsed time = 2 s. Calculate the rate constant."
        self.check(kinetics,q,("0.25 s^-1","0.6931 s^-1","0.5 s^-1","1 s^-1"),"0.6931 s^-1")
        q="A second-order reaction has initial concentration = 0.5 M and rate constant = 1 L/mol/s. Find the half-life."
        self.check(kinetics,q,("1 s","2 s","3 s","4 s"),"2 s")
        q="A zero-order reaction has initial concentration = 0.2 M, rate constant = 0.1 M/s and elapsed time = 1 s. Calculate the fraction of reactant consumed in %."
        self.check(kinetics,q,("30","40","50","60"),"50")
        q="A first-order reaction has initial concentration = 1 M, rate constant = 0.2 s^-1, elapsed time = 0 s. Determine the concentration."
        self.check(kinetics,q,("0.2 M","0.5 M","1 M","2 M"),"1 M")
        q="A first-order reaction has initial concentration = 1 M, half-life = 2 s and elapsed time = 4 s. Calculate the remaining concentration."
        self.check(kinetics,q,("0.25 M","0.5 M","0.75 M","1 M"),"0.25 M")

    def test_arrhenius_and_electrochemistry(self):
        a="An Arrhenius reaction with first temperature = 300 K, second temperature = 330 K, activation energy = 40 kJ/mol. "
        self.check(kinetics,a+"Calculate the rate constant ratio.",("4.30","0.44","1.01","1.75"),"4.30")
        a="An Arrhenius reaction with first temperature = 300 K, second temperature = 330 K, first rate constant = 2 s^-1, second rate constant = 8.593395201324974 s^-1. "
        self.check(kinetics,a+"Find the activation energy.",("10 kJ/mol","20 kJ/mol","40 kJ/mol","80 kJ/mol"),"40 kJ/mol")
        q="An ideal electrochemical cell has number of electrons transferred = 2, temperature = 298 K, standard cell potential = 1.1 V and reaction quotient = 100. Calculate the cell potential."
        self.check(equilibrium,q,("1.041 V","0.89 V","1.10 V","1.3 V"),"1.041 V")
        q="A reversible electrochemical cell with electron count = 2 and standard cell potential = 0.30 V. Calculate the standard gibbs free energy change."
        self.check(equilibrium,q,("-57.9 kJ/mol","57.9 kJ/mol","-28.9 kJ/mol","0 kJ/mol"),"-57.9 kJ/mol")
        q="An ideal electrochemical cell has electron count = 1, temperature = 300 K and standard cell potential = 0 V. Calculate the equilibrium constant."
        self.check(equilibrium,q,("0","0.5","1","2"),"1")

    def test_beer_lambert(self):
        q="A Beer-Lambert solution has molar absorptivity = 10 m^2/mol, concentration = 0.01 M, path length = 1 cm. "
        self.check(equilibrium,q+"Find the absorbance.",("0.01","0.1","1","10"),"1")
        self.check(equilibrium,q+"Find the transmittance.",("1%","10%","50%","100%"),"10%")
        q="A Beer-Lambert model with absorbance = 2, molar absorptivity = 100 m^2/mol and pathlength = 0.01 m. Find the concentration in mM."
        self.check(equilibrium,q,("1","2","3","4"),"2")
        q="A Beer-Lambert solution has concentration = 0 M, molar absorptivity = 10 m^2/mol and path length = 1 cm. Find the transmittance."
        self.check(equilibrium,q,("50%","90%","100%","0%"),"100%")

    def test_colligative_and_solubility(self):
        q="An ideal dilute osmotic solution with van't Hoff factor = 2, concentration = 0.1 M and temperature = 300 K. Calculate the osmotic pressure in kPa."
        self.check(equilibrium,q,("498.87","300","12.5","900"),"498.87")
        q="An ideal freezing point depression model with van't Hoff factor = 2, cryoscopic constant = 1.86 K kg/mol and solute molality = 0.5 mol/kg. Calculate the freezing point depression."
        self.check(equilibrium,q,("0.5 K","1.86 K","3.72 K","4 K"),"1.86 K")
        q="An ideal boiling point elevation model with van't Hoff factor = 1, ebullioscopic constant = 0.5 K kg/mol and molality = 2 mol/kg. Calculate the boiling point elevation."
        self.check(equilibrium,q,("0.25 K","0.5 K","1 K","2 K"),"1 K")
        q="An ideal dilute salt solubility model has cation coefficient = 1, anion coefficient = 2, initial cation concentration = 0 M, initial anion concentration = 0 M and Ksp = 4e-12. Calculate the molar solubility."
        self.check(equilibrium,q,("0.1 mM","1 mM","4 mM","10 mM"),"0.1 mM")
        q="An ideal dilute salt solubility model has cation coefficient = 1, anion coefficient = 1, initial cation concentration = 0.1 M, initial anion concentration = 0 M and Ksp = 1e-6. Calculate the equilibrium anion concentration in mM."
        self.check(equilibrium,q,("0.0100","0.1","1","10"),"0.0100")

    def test_enzyme_and_population(self):
        q="A Michaelis-Menten model with substrate concentration = 3 mM, Michaelis constant = 1 mM and maximum rate = 4 mM/s. Calculate the initial rate."
        self.check(biology,q,("0.5 mM/s","1 mM/s","2 mM/s","3 mM/s"),"3 mM/s")
        q="A mixed-inhibition Michaelis-Menten model has substrate concentration = 3 mM, Michaelis constant = 1 mM, alpha = 3, alpha prime = 1, maximum rate = 4 mM/s. Calculate the initial velocity."
        self.check(biology,q,("0.5 mM/s","1 mM/s","2 mM/s","3 mM/s"),"2 mM/s")
        q="A Michaelis-Menten model with substrate concentration = 4 mM, initial rate = 1 mM/s and maximum rate = 2 mM/s. Find the Michaelis constant."
        self.check(biology,q,("1 mM","2 mM","3 mM","4 mM"),"4 mM")
        q="A continuous logistic population model has initial population = 10, carrying capacity = 100, growth constant = 0.1 day^-1 and elapsed time = 10 days. Calculate the final population."
        self.check(biology,q,("10","23.2","50","100"),"23.2")
        q="A continuous exponential population model with initial population = 100, doubling time = 10 s and elapsed time = 30 s. Find the final population."
        self.check(biology,q,("100","200","400","800"),"800")
        q="A biallelic diploid selection model with Hardy-Weinberg zygotes has initial first-allele frequency = 0.5, first homozygote fitness = 1, heterozygote fitness = 1 and second homozygote fitness = 0.5. Calculate the post-selection first-allele frequency."
        self.check(biology,q,("50%","57.14%","75%","87.5%"),"57.14%")

    def test_reject_ambiguity_and_scope(self):
        q="A first-order reaction has initial concentration = 1 M, rate constant = 0.5 s^-1, elapsed time = 2 s. Find the remaining concentration."
        cs=("0.3679 M","0.5 M","1 M","2 M")
        for bad in (q.replace("elapsed time = 2 s","elapsed time = 2 M"),
                    q.replace("elapsed time = 2 s","elapsed time = 2 s and time = 3 s"),
                    q.replace("elapsed time = 2 s","elapsed time = 2 s and remaining concentration = 0.5 M"),
                    q.replace("first-order","first-order except for"),
                    q.replace("rate constant = 0.5 s^-1, ","")):
            self.assertEqual(kinetics(bad,cs),(),bad)
        self.assertEqual(kinetics(q,("0.3679 M","367.9 mM","1 M","2 M")),())
        q="A zero-order reaction has initial concentration = 1 M, rate constant = 1 M/s and elapsed time = 2 s. Determine the final concentration."
        self.assertEqual(kinetics(q,("0 M","1 M","-1 M","2 M")),())
        q="An ideal electrochemical cell has electron count = 2.5, temperature = 300 K, standard cell potential = 0.3 V, reaction quotient = 10. Find the cell potential."
        self.assertEqual(equilibrium(q,("0.1 V","0.2 V","0.3 V","0.4 V")),())
        q="A Michaelis-Menten model with substrate concentration = 0 mM, initial rate = 1 mM/s and maximum rate = 2 mM/s. Find the Michaelis constant."
        self.assertEqual(biology(q,("1 mM","2 mM","3 mM","4 mM")),())

    def test_public_science_api(self):
        from nanodora import 判断
        fixtures=[
            ("A second-order reaction has initial concentration = 0.5 M and rate constant = 1 L/mol/s. Find the half-life.",["1 s","2 s","3 s","4 s"],"2 s","integrated_second_order_half"),
            ("A Beer-Lambert solution has molar absorptivity = 10 m^2/mol, concentration = 0.01 M, path length = 1 cm. Find the transmittance.",["1%","10%","50%","100%"],"10%","beer_lambert_tr"),
            ("A continuous exponential population model with initial population = 100, doubling time = 10 s and elapsed time = 30 s. Find the final population.",["100","200","400","800"],"800","continuous_exponential_n"),
        ]
        for q,ch,expected,law in fixtures:
            result=判断({"問い":q,"候補":ch},科学モジュール=True)
            self.assertEqual(result["状態"],"COMMIT",result)
            self.assertEqual(result["採用"]["本文"],expected)
            self.assertEqual(result["科学計算根拠"]["law"],law)


if __name__=="__main__":
    unittest.main()
