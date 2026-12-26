# SPDX-License-Identifier: Apache-2.0
import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_r30q_apportionment import infer as apo
from mmlu_r30q_quality_process import infer as quality
from mmlu_r30q_stress_tensor import infer as stress
from mmlu_r30q_ecology_indices import infer as ecology
from mmlu_r30q_item_analysis import infer as item
class FourthQuantWave(unittest.TestCase):
    def check(self,f,q,v,*wrong):
        c=(v,*wrong);p=f(q,c)
        self.assertIsNotNone(p,q);self.assertEqual(p[0],0,(q,p))
        self.assertEqual(f(q,c[::-1])[0],len(c)-1)
        self.assertIsNone(f(q,(v,v,*wrong)))
    def test_apo(self):
        q="Hamilton largest remainder apportionment: party vote counts=[60,30,10];total seats=7. Find seat allocation"
        self.check(apo,q,"[4,2,1]","[5,2,0]","[4,3,0]")
        self.check(apo,q.replace("Hamilton largest remainder","D'Hondt highest averages"),"[5,2,0]","[4,2,1]")
        self.check(apo,q.replace("Hamilton largest remainder","Sainte-Lague highest averages"),"[4,2,1]","[5,2,0]")
        self.assertIsNone(apo(q.replace("[60,30,10]","[50,50]").replace("seats=7","seats=1"),("[1,0]","[0,1]")))
    def test_quality(self):
        q="In-control normally distributed process capability model: LSL=0;USL=12;process mean=4;process standard deviation=2. Find "
        self.check(quality,q+"Cp","1","2","1/2")
        self.check(quality,q+"Cpk","2/3","1","4/3")
        self.check(quality,q+"upper one-sided capability index","4/3","1","2/3")
        self.check(quality,q+"lower one-sided capability index","2/3","1","4/3")
        q="Defect opportunities measurement: defect count=3;units=1000;opportunities per unit=3. Find "
        self.check(quality,q+"DPMO","1000","100","3000")
        self.check(quality,q+"defects per opportunity","0.1%","1%","3%")
        q="Cumulative-average learning curve with constant doubling learning rate: first unit time=10;learning rate=80%;cumulative units=2. Find "
        self.check(quality,q+"cumulative average unit time","8","10","2")
        self.check(quality,q+"total cumulative time","16","20","5")
        self.check(quality,q+"time for the final unit","6","5","10")
    def test_stress(self):
        q="Plane stress state with tensile normal stress positive: x normal stress=8 MPa;y normal stress=2 MPa;xy shear stress=4 MPa. Find "
        self.check(stress,q+"major in-plane principal stress in MPa","10 MPa","8 MPa","5 MPa")
        self.check(stress,q+"minor in-plane principal stress in MPa","0 MPa","2 MPa","5 MPa")
        self.check(stress,q+"maximum in-plane shear stress in MPa","5 MPa","4 MPa","8 MPa")
        self.check(stress,q+"von Mises equivalent stress in MPa","10 MPa","8 MPa","6 MPa")
        self.check(stress,q+"major principal normal direction in degrees from x","26.565 degrees","45.000 degrees","53.130 degrees")
    def test_ecology(self):
        q="Ecological community abundance survey: species counts=[4,4,0]. Find "
        self.check(ecology,q+"species richness","2","3","8")
        self.check(ecology,q+"gini-Simpson diversity using relative abundance","1/2","1/4","1")
        self.check(ecology,q+"inverse Simpson diversity using relative abundance","2","1","0")
        self.check(ecology,q+"Shannon diversity using natural logarithms","0.6931","0.5000","1.0000")
        self.check(ecology,q+"Pielou evenness using natural logarithms","1","2","0")
        q="Two ecological species presence inventories: species in first inventory=5;species in second inventory=4;shared species=3. Find "
        self.check(ecology,q+"Jaccard similarity","1/2","2/3","1/3")
        self.check(ecology,q+"Sorensen-Dice similarity","2/3","1/2","1/3")
    def test_item(self):
        self.check(item,"A dichotomous test item has correct responses of 30 and total responses of 40. Find item difficulty index","75%","25%","50%")
        self.check(item,"Upper-lower group dichotomous item analysis: upper group correct responses=6;upper group size=10;lower group correct responses=2;lower group size=10. Find item discrimination index","40%","20%","60%")
        self.check(item,"Three-parameter logistic IRT model with scaling constant one: discrimination parameter=1;difficulty parameter=1;person ability=1;guessing parameter=20%. Find probability of a correct response","60%","50%","80%")
if __name__=="__main__":unittest.main()
