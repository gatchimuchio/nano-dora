# SPDX-License-Identifier: Apache-2.0
import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_r30q_project_network import infer as project
from mmlu_r30q_tax_trade import infer as tax
from mmlu_r30q_inventory_valuation import infer as inventory
from mmlu_r30q_force_structures import infer as force
from mmlu_r30q_diffusion_transport import infer as transport
from mmlu_r30q_psychometrics import infer as psycho
from mmlu_r30q_demography import infer as demography
from mmlu_r30q_sampling_audit import infer as sampling

class FirstQuantWave(unittest.TestCase):
    def check(self,f,q,v,*wrong):
        c=(v,*wrong)
        proof=f(q,c)
        self.assertIsNotNone(proof,q)
        self.assertEqual(proof[0],0,(q,proof))
        self.assertEqual(f(q,c[::-1])[0],len(c)-1)
        self.assertIsNone(f(q,(v,v,*wrong)))
        self.assertIsNone(f(q.replace(". Find",", unrelated quantity=7. Find"),c))
    def test_project(self):
        q="A PERT activity has optimistic time of 2, most likely time of 5 and pessimistic time of 8. Find "
        self.check(project,q+"expected time","5","6","4")
        self.check(project,q+"time variance","1","6","0")
        q="Project network with adjacency entry i,j meaning i precedes j: activity durations=[2,3,5]; adjacency matrix=[[0,0,1],[0,0,1],[0,0,0]]. Find "
        self.check(project,q+"project duration","8","10","7")
        self.check(project,q+"earliest start times","[0,0,3]","[0,2,5]")
        self.check(project,"A crashing activity has normal duration of 10; crash duration of 5; normal cost=30; crash cost=50. Find crash slope","4","5","6")
    def test_tax(self):
        q="Linear market with demand Q=d-a*p and supply Q=b*p-s under a per-unit seller tax: d=100;a=2;b=2;s=0;tax=10. Find "
        self.check(tax,q+"consumer price","30","20","25")
        self.check(tax,q+"seller price","20","30","25")
        self.check(tax,q+"equilibrium quantity","40","50","30")
        self.check(tax,q+"tax revenue","400","500","300")
        self.check(tax,q+"deadweight loss","50","100","40")
        self.check(tax,"A small-tax incidence model has absolute elasticity of demand of 1 and elasticity of supply of 3. Find share of tax borne by buyers","75%","25%","50%")
    def test_inventory(self):
        for m,a,b in (("FIFO","50","50"),("LIFO","60","40"),("average","200/3","100/3")):
            # total cost=100 (10 units at 4 + 10 at 6); sold 10 for FIFO/LIFO
            sold=10 if m!="average" else "40/3"
            q=f"Periodic inventory using {m}: layer quantities=[10,10]; layer unit costs=[4,6]; units sold={sold}. Find "
            if m=="FIFO":a,b="40","60"
            if m=="average":q=q.replace("40/3","8");a,b="40","60"
            self.check(inventory,q+"cost of goods sold",a,"10","90")
            self.check(inventory,q+"ending inventory value",b,"10","90")
    def test_force(self):
        q="A linear elastic cantilever beam with a tip point load has load of 3 N, length of 2 m, elastic modulus of 100 Pa and area moment of inertia of 1 m^4. Find maximum deflection in meters"
        self.check(force,q,"0.08 m","0.04 m","0.005 m")
        self.check(force,q.replace("cantilever beam with a tip point load","simply supported beam with a central point load"),"0.005 m","0.04 m","0.08 m")
        q="Linear elastic circular shaft under pure torsion: torque=4 N m; polar moment of inertia=2 m^4; radius=3 m; length=2 m; shear modulus=4 Pa. Find "
        self.check(force,q+"maximum shear stress","6 Pa","2 Pa","1 Pa")
        self.check(force,q+"twist angle in radians","1 rad","2 rad","3 rad")
    def test_transport(self):
        q="Steady one-dimensional planar diffusion from side 1 to side 2: diffusion coefficient=2 m^2/s; side 1 concentration=7 mol/m^3; side 2 concentration=3 mol/m^3; thickness=4 m; area=3 m^2. Find "
        self.check(transport,q+"molar flux in the stated direction","2","6","-2")
        self.check(transport,q+"molar transfer rate in the stated direction","6","2","-6")
        self.check(transport,"Ideal dilute solution for van't Hoff osmotic pressure: van't Hoff factor=1;solute concentration=1 mol/m^3;temperature=300 K. Find osmotic pressure","2494 Pa","2000 Pa","3000 Pa")
        self.check(transport,"A Michaelis-Menten enzyme model has maximum rate of 6, michaelis constant of 2, and substrate concentration of 4. Find reaction rate","4","2","6")
    def test_psycho(self):
        self.check(psycho,"A spearman-brown test length adjustment has original reliability of 50% and length multiplier of 3. Find predicted reliability","75%","50%","60%")
        self.check(psycho,"Classical test theory: observed score standard deviation=10;test reliability=64%. Find standard error of measurement","6","3.6","4")
        self.check(psycho,"Equal-variance gaussian signal detection model: hit rate=0.841344746;false alarm rate=0.158655254. Find d prime","2.00","0","1")
        self.check(psycho,"Equal-variance gaussian signal detection model: hit rate=50%;false alarm rate=0.158655254. Find criterion c","0.5","0.0","1.0")
        self.check(psycho,"Classical independent measurement error attenuation model: observed correlation=0.4;first measure reliability=0.64;second measure reliability=1. Find disattenuated correlation","0.5","0.2","0.8")
    def test_demography(self):
        q="A demographic balance over one interval has initial population=1000,births=40,deaths=20,immigrants=30,emigrants=10. Find "
        for t,v in (("final population","1040"),("natural increase","20"),("net migration","20"),("population growth rate","4%")):self.check(demography,q+t,v,"0","30")
        self.check(demography,"Direct age standardization: age-specific rates=[5,20]; standard population counts=[2,1]. Find age-standardized rate","10","20","5")
        self.check(demography,"Indirect mortality standardization: observed deaths=12;expected deaths=10. Find standardized mortality ratio","1.2","0.8","1.4")
    def test_sampling(self):
        self.check(sampling,"Horvitz-Thompson survey estimation: sampled values=[10,20]; inclusion probabilities=[0.5,0.25]. Find estimated population total","100","30","80")
        self.check(sampling,"Simple random sample without replacement using population standard deviation: sample size=4;population size=5;population standard deviation=8. Find standard error of mean","2","1","4")
        self.check(sampling,"Cohen's kappa model: agreement counts=[[20,5],[5,20]]. Find kappa","0.6","0.8","0.2")

if __name__=="__main__":unittest.main()
