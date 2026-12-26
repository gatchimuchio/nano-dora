# SPDX-License-Identifier: Apache-2.0
import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_r30q_heat_exchanger import infer as heat
from mmlu_r30q_hydraulics import infer as fluid
from mmlu_r30q_geometry_geodesy import infer as geo
from mmlu_r30q_chemical_kinetics import infer as chem
from mmlu_r30q_circuit_filters import infer as circuit
from mmlu_r30q_physiology_measures import infer as phys
from mmlu_r30q_meta_analysis import infer as meta
from mmlu_r30q_bayesian_posteriors import infer as bayes

class ThirdQuantWave(unittest.TestCase):
    def check(self,f,q,v,*wrong):
        c=(v,*wrong);p=f(q,c)
        self.assertIsNotNone(p,q);self.assertEqual(p[0],0,(q,p))
        self.assertEqual(f(q,c[::-1])[0],len(c)-1)
        self.assertIsNone(f(q,(v,v,*wrong)))
    def test_heat(self):
        q="A steady ideal heat exchanger with no correction to log mean temperature difference has first terminal temperature difference=20 K;second terminal temperature difference=20 K;overall heat transfer coefficient=2 W/m^2/K;heat transfer area=3 m^2. Find "
        self.check(heat,q+"LMTD","20 K","10 K","30 K")
        self.check(heat,q+"heat transfer rate","120 W","60 W","40 W")
        q="Ideal counterflow heat exchanger under the effectiveness-NTU model: hot side heat capacity rate=10 W/K;cold side heat capacity rate=10 W/K;overall heat transfer coefficient=5 W/m^2/K;heat transfer area=2 m^2;inlet temperature difference=10 K. Find "
        self.check(heat,q+"effectiveness","0.5","0.0","0.2")
        self.check(heat,q+"number of transfer units","1","0","2")
        self.check(heat,q+"heat transfer rate in watts","50 W","40 W","70 W")
        self.check(heat,q.replace("counterflow","parallel")+"effectiveness","0.4323","0.5000","0.6000")
    def test_fluid(self):
        q="Steady incompressible pipe flow with Darcy friction factor: darcy friction factor=0.02;pipe length=100 m;pipe diameter=1 m;mean velocity=2 m/s;gravitational acceleration=10 m/s^2. Find "
        self.check(fluid,q+"friction head loss","0.4 m","2 m","1 m")
        self.check(fluid,q+"friction energy loss per unit mass","4","0.4","2")
        q="Uniform open-channel flow using Manning's SI equation: Manning roughness coefficient=0.02;wetted area=3 m^2;hydraulic radius=1 m;energy slope=0.0004. Find "
        self.check(fluid,q+"mean flow velocity","1","2","3")
        self.check(fluid,q+"discharge","3","1","5")
        self.check(fluid,"Open channel specific energy relative to the channel bed: gravitational acceleration=10 m/s^2;flow depth=2 m;mean velocity=3 m/s. Find specific energy head","2.45 m","2 m","3 m")
    def test_geo(self):
        self.check(geo,"A map with an exact representative fraction 1:n has scale denominator of 50000 and map distance of 4 cm. Find ground distance in kilometers","2 km","4 km","20 km")
        self.check(geo,"Map area with an exact representative fraction 1:n: n=100000;map area=3 cm^2. Find ground area in square kilometers","3","30","300")
        q="A survey grade on a planar slope has rise of 2 meters and run of 2 meters. Find "
        self.check(geo,q+"grade as a percentage","100%","25%","50%")
        self.check(geo,q+"slope angle in degrees","45 degrees","30 degrees","90 degrees")
        self.check(geo,"Spherical great-circle minor arc: radius=10 km;central angle=90 degrees. Find arc length","15.71 km","10.00 km","20.00 km")
        self.check(geo,"Straight survey line with elevation difference: slant distance=5 m;vertical difference=3 m. Find horizontal distance","4 m","2 m","5 m")
    def test_chem(self):
        q="Arrhenius kinetics with temperature-independent pre-exponential factor: activation energy=8314.462618 J/mol;initial temperature=300 K;final temperature=600 K;initial rate constant=2. Find "
        self.check(chem,q+"ratio of final to initial rate constants","5.2945","5.0000","6.0000")
        self.check(chem,q+"final rate constant","10.589","12.000","9.000")
        self.check(chem,"Reversible electrochemical cell using the Nernst equation: standard cell potential=1 V;temperature=300 K;electrons transferred per reaction=1;reaction quotient=1. Find cell potential","1 V","0 V","2 V")
        q="Standard reaction thermodynamics with temperature-independent enthalpy and entropy: standard reaction enthalpy=3000 J/mol;standard reaction entropy=10 J/mol/K;temperature=300 K. Find "
        self.check(chem,q+"standard Gibbs free energy change","0","3000","-3000")
        self.check(chem,q+"dimensionless equilibrium constant","1","0","2")
    def test_circuit(self):
        q="Ideal first-order RC low-pass filter: resistance=1 ohm;capacitance=1 F;frequency=0 Hz. Find "
        self.check(circuit,q+"cutoff frequency","0.1592 Hz","0.2500 Hz","1.0000 Hz")
        self.check(circuit,q+"voltage gain magnitude","1","0","2")
        self.check(circuit,q+"phase shift in degrees","0 degrees","90 degrees","-90 degrees")
        self.check(circuit,q.replace("low-pass","high-pass")+"voltage gain magnitude","0","1","2")
        q="Ideal series RLC resonator: resistance=1 ohm;inductance=4 H;capacitance=1 F. Find "
        self.check(circuit,q+"resonant frequency","0.0796 Hz","1.0000 Hz","4.0000 Hz")
        self.check(circuit,q+"quality factor","2","1","4")
        self.check(circuit,"First-order RC step response with fixed source and initial capacitor voltage: initial capacitor voltage=1 V;final capacitor voltage=5 V;resistance=1 ohm;capacitance=1 F;elapsed time=0 seconds. Find capacitor voltage at elapsed time","1 V","5 V","0 V")
    def test_phys(self):
        q="An idealized lung ventilation measurement has tidal volume of 500 ml, dead space volume of 100 ml and breathing rate of 10 breaths/min. Find "
        self.check(phys,q+"minute ventilation in milliliters per minute","5000","4000","1000")
        self.check(phys,q+"alveolar ventilation in milliliters per minute","4000","5000","1000")
        q="Idealized pulmonary lung volume measurements: tidal volume=0.5 L;inspiratory reserve volume=2.5 L;expiratory reserve volume=1 L;residual volume=1.5 L. Find "
        for t,v in (("vital capacity","4 L"),("inspiratory capacity","3 L"),("functional residual capacity","2.5 L"),("total lung capacity","5.5 L")):
            self.check(phys,q+t,v,"1 L","6 L")
        self.check(phys,"Idealized Fick cardiac output measurement: oxygen consumption=200 ml/min;arterial oxygen content=180 ml/l;mixed venous oxygen content=140 ml/l. Find cardiac output in liters per minute","5","4","10")
        self.check(phys,"Idealized renal marker clearance measurement with matched concentration units: urine marker concentration=100;plasma marker concentration=2;urine flow rate=2 ml/min. Find marker clearance in milliliters per minute","100","50","2")
    def test_meta(self):
        q="Independent study meta-analysis using inverse-variance weighting: study effect estimates=[0,2];study standard errors=[1,1]. Find "
        self.check(meta,q+"fixed-effect pooled estimate","1","0","2")
        self.check(meta,q+"fixed-effect pooled standard error","0.7071","0.9000","0.5000")
        self.check(meta,q+"Cochran's Q","2","1","3")
        self.check(meta,q+"i-squared","50%","25%","100%")
        self.check(meta,q+"DerSimonian-Laird between-study variance","1","2","0")
        self.check(meta,q+"DerSimonian-Laird random-effects pooled estimate","1","2","0")
        self.check(meta,"Mantel-Haenszel stratified odds ratio with each row ordered as a,b,c,d: stratum counts=[[2,1,1,2],[4,2,2,4]]. Find Mantel-Haenszel common odds ratio","4","2","1")
    def test_bayes(self):
        q="Beta-binomial conjugate model for Bernoulli observations: prior alpha=1;prior beta=1;observed successes=2;observed trials=4. Find "
        self.check(bayes,q+"posterior parameters","[3,3]","[2,4]","[1,1]")
        self.check(bayes,q+"posterior mean","0.5","0.0","0.2")
        self.check(bayes,q+"posterior variance","1/28","1/12","1/6")
        q="Normal mean conjugate model with known observation variance: prior mean=0;prior variance=4;observed sample mean=3;known observation variance=4;sample size=3. Find "
        self.check(bayes,q+"posterior mean","2.25","1","3")
        self.check(bayes,q+"posterior variance","1","2","3")
        q="Gamma-Poisson conjugate model using shape-rate gamma parameterization: prior shape=2;prior rate=1;total observed count=4;total exposure time=5. Find "
        self.check(bayes,q+"posterior parameters","[6,6]","[2,1]","[4,5]")
        self.check(bayes,q+"posterior mean","1","2","3")
        self.check(bayes,q+"posterior variance","1/6","1/4","1/2")
        q="Dirichlet-multinomial conjugate model: prior concentration parameters=[1,1];observed category counts=[1,3]. Find "
        self.check(bayes,q+"posterior concentration parameters","[2,4]","[1,3]","[1,1]")
        self.check(bayes,q+"posterior mean probability vector","[1/3,2/3]","[1/2,1/2]","[1/4,3/4]")
if __name__=="__main__":unittest.main()
