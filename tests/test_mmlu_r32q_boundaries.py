# SPDX-License-Identifier: Apache-2.0
"""Independent malformed, inadmissible and incomplete model tests."""
import unittest,sys,importlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from test_mmlu_r32q_first import CASES as A
from test_mmlu_r32q_second import CASES as B
from test_mmlu_r32q_third import CASES as C
from test_mmlu_r32q_fourth import CASES as D
ALL={**A,**B,**C,**D}

# Replace one complete observation with an inadmissible or incomplete one.
INVALID={
    "continued_fraction":("[2,3,4]","[2,0,4]"),
    "integer_partitions":("target integer=6","target integer=-6"),
    "prufer_tree":("[4,4,2]","[4,6,2]"),
    "graph_cut_structure":("[[0,1,1,0],[1,0,1,0],[1,1,0,1],[0,0,1,0]]","[[0,0,1,0],[1,0,1,0],[1,1,0,1],[0,0,1,0]]"),
    "strong_components":("[[0,1,0,1]","[[1,1,0,1]"),
    "multivariate_normal":("covariance=3","covariance=7"),
    "anova_sums":("group sample variances=[2,2,2]","group sample variances=[0,0,0]"),
    "paired_measurements":("second measurements=[3,4,6]","second measurements=[3,4]"),
    "logistic_odds":("predictor change vector=[1,1]","predictor change vector=[1]"),
    "restricted_dice":("number of dice=3","number of dice=3/2"),
    "distributed_beam":("young modulus=100","young modulus=0"),
    "biaxial_membrane":("wall thickness=2","wall thickness=10"),
    "centrifugal_similarity":("reference shaft speed=100","reference shaft speed=0"),
    "induction_power":("number of magnetic poles=4","number of magnetic poles=3"),
    "loaded_electrical_bridge":("detector resistance=5","detector resistance=0"),
    "thermal_layers":("internal contact resistances per area=[1]","internal contact resistances per area=[1,1]"),
    "compressible_stagnation":("specific heat ratio=3/2","specific heat ratio=1"),
    "mechanical_isolation":("frequency ratio=2;viscous damping ratio=0.5","frequency ratio=1;viscous damping ratio=0"),
    "binary_orbit":("separation=2","separation=0"),
    "carrier_equilibrium":("intrinsic carrier concentration=2","intrinsic carrier concentration=0"),
    "ideal_colligative":("solute molality=0.2","solute molality=-0.2"),
    "reaction_extents":("reaction extents=[3,2]","reaction extents=[30,2]"),
    "interindustry_balance":("technical coefficient matrix=[[1/2,1/4],[1/4,0]]","technical coefficient matrix=[[1,0],[0,1]]"),
    "material_mix_yield":("standard allowed quantities=[6,4]","standard allowed quantities=[0,0]"),
    "relative_value_allocation":("standalone price vector=[20,30,50]","standalone price vector=[0,0,0]"),
    "consolidated_inventory":("fraction resold to external customers=75%","fraction resold to external customers=175%"),
    "option_strategy":("signed call quantities=[1,-1,0]","signed call quantities=[1/2,-1,0]"),
    "return_attribution":("portfolio sector weights=[3/4,1/4]","portfolio sector weights=[3/4,1/2]"),
    "minimum_variance_hedge":("spot futures change covariance=3","spot futures change covariance=7"),
    "insurance_loss_layer":("loss probabilities=[1/2,1/4,1/4]","loss probabilities=[1/2,1/2,1/2]"),
    "election_disproportionality":("seat counts=[6,3,1]","seat counts=[6,-3,1]"),
    "social_mobility":("mobility count matrix=[[20,10,0]","mobility count matrix=[[20,-10,0]"),
    "rater_kappa_multirater":("target by category count matrix=[[3,0],[2,1],[0,3]]","target by category count matrix=[[3,0],[2,2],[0,3]]"),
    "associative_learning":("learning rate=50%","learning rate=150%"),
    "group_classification_metrics":("group a confusion counts=[40,10,10,40]","group a confusion counts=[40,-10,10,40]"),
    "linkage_disequilibrium":("haplotype counts=[40,10,10,40]","haplotype counts=[40,10,0,0]"),
    "ecological_recapture":("marked individuals in second sample=9","marked individuals in second sample=30"),
    "genetic_variance":("environmental variance=3","environmental variance=-3"),
    "coverage_probability":("read length=2","read length=20"),
    "chromatography_metrics":("first retention time=3","first retention time=1"),
    "diprotic_distribution":("hydrogen ion activity=1/100","hydrogen ion activity=0"),
    "partition_equilibrium":("number of equilibration stages=2","number of equilibration stages=0"),
    "isostatic_column":("mantle density=4","mantle density=2"),
    "stellar_photometry":("band extinction in magnitudes=1","band extinction in magnitudes=-1"),
    "atmosphere_scale_height":("absolute temperature=100","absolute temperature=0"),
    "absorbing_state_chain":("transient transition block=[[1/2,1/4],[0,1/2]]","transient transition block=[[1,0],[0,1]]"),
    "finite_dfa_minimization":("accepting state list=[1,2]","accepting state list=[1,5]"),
    "regression_tree_split":("split threshold=2","split threshold=0"),
    "gaussian_mixture_moments":("component probabilities=[1/4,3/4]","component probabilities=[1/4,1/4]"),
    "generalizability_study":("number of items in decision study=2","number of items in decision study=0"),
}

class BoundaryTests(unittest.TestCase):
    def test_every_domain_boundary(self):
        self.assertEqual(set(INVALID),set(ALL))
        for name,(start,end) in INVALID.items():
            q,c=ALL[name][0]
            with self.subTest(module=name):
                self.assertIn(start,q)
                self.assertIsNone(importlib.import_module("mmlu_r32q_"+name).infer(q.replace(start,end,1),c))
    def test_duplicate_and_missing_observation(self):
        for name,data in ALL.items():
            q,c=data[0]
            f=importlib.import_module("mmlu_r32q_"+name).infer
            first=q.split(": ",1)[1].split(";",1)[0].split(". Find ",1)[0]
            bad=q.replace(". Find ","; "+first+". Find ")
            with self.subTest(module=name):
                self.assertIsNone(f(bad,c))
                if ";" in q:
                    # Remove exactly first observation but keep the named context.
                    missing=q.split(": ",1)[0]+": "+q.split(";",1)[1]
                    self.assertIsNone(f(missing,c))
if __name__=="__main__":unittest.main()
