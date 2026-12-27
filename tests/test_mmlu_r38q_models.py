# SPDX-License-Identifier: Apache-2.0
"""Independent known-value examples for all R38 quantitative output paths."""
from pathlib import Path
import sys
import unittest
import ast
from fractions import Fraction
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"benchmarks"/"mmlu-pro"),str(ROOT/"benchmarks"/"core-support")]
from mmlu_r38q_registry import MODELS,infer
from mmlu_r31n_projection import infer_models

# Independently specified input values and expected mathematical outputs;
# no benchmark examples, answer labels or benchmark identifiers are used.
CASES={
 "gershgorin": ("matrix=[[3,1],[2,5]]",("[1,2]","2","7")),
 "diagonal_dominance": ("matrix=[[3,1],[2,5]]",("2","1","1")),
 "polynomial_value_derivatives": ("coefficient vector=[1,2,3];evaluation point=2",("17","14","6")),
 "quadratic_form_real": ("matrix=[[2,1],[1,3]];vector=[1,2]",("18","[4,7]","1")),
 "gambler_ruin_probabilities": ("upper endpoint=4;initial position=2;upward step probability=1/2",("1/2","1/2")),
 "coupon_nonuniform_expectation": ("coupon category probability vector=[1/3,2/3]",("7/2",)),
 "nonidentical_success_stopping": ("ordered success probability vector=[1/2,1/4];required success count=1",("[1/2,1/8]","5/8","3/8")),
 "jackknife_mean": ("sample values=[1,3,5]",("[4,3,2]","0","4/3")),
 "randomized_response_binary": ("respondent count=100;reported yes count=60;truth reporting probability=3/4",("7/10","6/625")),
 "z_prefix_match_array": ("input symbol sequence=[1,2,1,2,1]",("[5,0,3,0,1]","3","4")),
 "longest_common_substring": ("first sequence=[1,2,1,2];second sequence=[1,2]",("2","2")),
 "tree_to_prufer": ("tree adjacency matrix=[[0,1,0,0],[1,0,1,0],[0,1,0,1],[0,0,1,0]]",("[1,2]","2")),
 "selection_sort_trace": ("input sequence=[3,1,2]",("[1,2,3]","3","2")),
 "reachable_negative_cycle": ("edge weight matrix=[[0,-1],[-1,0]];source vertex=0",("1","2")),
 "huffman_d_ary": ("symbol weight vector=[1,2,3,4];code alphabet arity=3",("13","13/10","1","2")),
 "set_similarity_coefficients": ("first feature labels=[1,1,2];second feature labels=[2,3]",("1","3","1/3","1/2")),
 "stress_deviatoric_invariants": ("stress tensor matrix=[[3,0,0],[0,0,0],[0,0,0]]",("1","[[2,0,0],[0,-1,0],[0,0,-1]]","3","3")),
 "poisson_transverse_volumetric": ("longitudinal strain=1/100;poisson ratio=1/4",("-1/400","1/200")),
 "multi_point_beam_static": ("span length=10;load position vector from left support=[2,8];signed downward load vector=[5,5]",("5","5","10","0")),
 "source_load_power": ("open circuit voltage=12;internal resistance=2;load resistance=4",("2","8","16","8")),
 "transformer_reflected_load": ("secondary load resistance=4;primary voltage=12;primary turn count=2;secondary turn count=1",("6","16","3/4","3/2")),
 "parallel_rlc_admittance": ("resistance=2;inductive reactance magnitude=2;capacitive reactance magnitude=2;rms voltage=4",("1/2","0","8","0","2")),
 "cylinder_radial_conduction": ("inner radius=1;outer radius=2;thermal conductivity=1;cylinder length=1;inner minus outer temperature difference=1",("0.110318","9.06472")),
 "slab_generation_centerline": ("volumetric heat generation rate=4;thermal conductivity=2;half thickness=2;surface temperature=10",("14","8")),
 "otto_cycle_efficiency": ("compression ratio=4;specific heat ratio=3/2;heat input=10",("1/2","5","5")),
 "shaft_power_transfer": ("shaft torque=4;angular speed=5;transmission efficiency=3/4",("15","5")),
 "harmonic_energy_frequency": ("spring constant=4;mass=1;displacement from equilibrium=2;instantaneous velocity=3",("8","9/2","25/2","2")),
 "venturi_continuity_pressure": ("upstream cross sectional area=4;throat cross sectional area=2;upstream velocity=3;fluid density=2",("6","12","27")),
 "prismatic_buoyancy": ("constant cross sectional area=2;immersed height=3;liquid density=4;gravitational acceleration=5;body weight=100",("120","20","5/2")),
 "fresnel_oblique": ("incident refractive index=3;transmitted refractive index=4;incident angle cosine=3/5;transmitted angle cosine=4/5",("49/625","0","49/1250","1201/1250")),
 "inverting_opamp_virtual_ground": ("input voltage=2;input resistance=3;feedback resistance=6",("-4","2/3")),
 "repeated_population_survival": ("initial population=100;per period survival probability=1/2;period count=2",("25","75")),
 "diploid_selection_step": ("initial first allele frequency=1/2;relative genotype fitness vector first homozygote heterozygote second homozygote order=[2,1,0]",("1","[1/2,1/2,0]","3/4","1/4")),
 "founder_allele_presence": ("founder count=1;source first allele frequency=1/2",("1/4","1/4","1/2")),
 "cohort_generation_time": ("survival fraction by age=[1,1/2];fecundity by age=[0,4]",("2","1")),
 "biallelic_population_structure": ("subpopulation size vector=[1,1];first allele frequency vector=[1/4,3/4]",("1/2","3/8","1/2","1/4")),
 "occupancy_binomial_sites": ("site count=2;site presence probability=1/2;requested presence count=1",("1/4","3/4","1/2","1")),
 "organism_energy_partition": ("excreted energy=1;respired energy=2;biomass energy gain=3",("1/2","1/6","1/3","6")),
 "ionic_strength_and_charge": ("ion molar concentration vector=[1,2];signed ion valence vector=[2,-1]",("3","0")),
 "mole_mass_fraction_conversion": ("component mole fraction vector=[1/2,1/2];component molar mass vector=[2,4]",("3","[1/3,2/3]")),
 "partition_mass_balance_two": ("total solute amount=12;second over first partition coefficient=2;first phase volume=2;second phase volume=2",("2","4","4","8")),
 "multicomponent_linear_absorbance": ("attenuation coefficient vector=[1,2];concentration vector=[3,4];optical path length=2",("22",)),
 "reversible_abc_quotient": ("initial a concentration=3;initial b concentration=4;initial c concentration=0;concentration extent=1",("2","3","1","1/6")),
 "screening_predictive_values": ("underlying prevalence=1/2;sensitivity=3/4;specificity=3/4",("3/4","3/4","3/4")),
 "pooled_person_time": ("cohort sizes=[10,20];follow up times by cohort=[1,2];first incident counts by cohort=[1,2]",("3/50","1/10","50")),
 "direct_rate_comparison": ("standard population fraction vector=[1/2,1/2];first population stratum rate vector=[1,3];second population stratum rate vector=[2,2]",("2","2","0","1")),
 "lerner_margin_contribution": ("unit sale price=10;unit marginal cost=4;quantity sold=5",("3/5","30")),
 "employment_composition_effect": ("initial employment vector=[1,3];final employment vector=[3,1];fixed sector rate vector=[1,3]",("5/2","3/2","-1")),
 "firm_market_concentration": ("firm sale volumes=[2,2]",("[1/2,1/2]","1/2","1")),
 "inventory_shrink_reconciliation": ("book opening units after sales=10;units purchased=4;physically counted closing units=12;unit inventory cost=2",("2","4","24")),
 "sales_mix_contribution": ("product price vector=[4,6];product unit variable cost vector=[1,3];product volume vector=[1,1];total fixed cost=3",("10","6","3","5")),
 "operating_working_capital": ("accounts receivable=10;inventory=5;accounts payable=4",("11",)),
 "business_scenario_distribution": ("scenario probability vector=[1/2,1/2];scenario profit vector=[2,4]",("3","1","2","4")),
 "route_cost_ledger": ("route shipment volume vector=[2,3];route unit cost vector=[4,5];fixed administration cost=2",("23","25")),
 "audit_balance_reconciliation": ("signed recorded balance vector=[5,2];signed supportable balance vector=[3,3];aggregate net threshold=1",("1","3","0")),
 "stipulated_contract_payout": ("stipulated covered loss=9;maximum payout=5;deductible=2",("5","7")),
 "stipulated_admin_weighted_points": ("attribute weight vector=[2,3];attribute score vector=[1,2];minimum passing threshold=10",("8","0","2")),
 "linear_score_norm": ("raw score=12;raw mean=10;raw standard deviation=2;target scale mean=50;target scale standard deviation=10",("1","60")),
 "stipulated_test_penalty": ("total awarded right answer points=20;wrong answer count=3;points deducted per wrong answer=2",("14",)),
 "mantel_haenszel_common_odds": ("stratum four cell matrix=[[1,2,3,4],[1,2,3,4]]",("2/3","4/5","6/5")),
 "single_cue_association_update": ("existing cue association=2;cue learning rate=1/2;outcome learning rate=1/2;outcome target=6",("1","3")),
 "social_graph_density": ("social adjacency matrix=[[0,1,0],[1,0,1],[0,1,0]]",("[1,2,1]","2","2/3","3")),
 "social_status_markov_projection": ("social transition probability matrix=[[1/2,1/2],[0,1]];initial status probability vector=[1,0];transition period count=2",("[1/4,3/4]","3/4")),
 "corpus_type_token": ("type frequency vector=[1,1,3]",("5","3","3/5","2/3")),
 "historical_chronology_span": ("signed event year vector=[-2,-1,1,2]",("3","[-2,-1,1,2]")),
 "map_representative_fraction": ("map distance=3;scale denominator=100000",("300000","3")),
 "stipulated_expected_utility": ("outcome probability vector=[1/4,3/4];stipulated outcome utility vector=[0,4]",("3","0","4")),
}
def law_of(m):return next(iter(m.outputs.values())).law.removeprefix("r38_").rsplit("_",1)[0]
MODELS_BY_LAW={law_of(m):m for m in MODELS}
def choices(value):
    if value.startswith("[["):return (value,"[[999,999],[999,999]]","[[999,999,999]]")
    if value.startswith("["):return (value,"[999,999]","[999,999,999]")
    return (value,"99999","-99999")
def prompt(m,fields,target):return m.context+": "+fields+". Find "+target

class R38Quantitative(unittest.TestCase):
    def test_inventory_exact(self):
        self.assertEqual(set(MODELS_BY_LAW),set(CASES))
    def test_every_independent_output(self):
        for law,(fields,results) in CASES.items():
            m=MODELS_BY_LAW[law]
            self.assertEqual(len(results),len(m.outputs),(law,))
            for target,result in zip(m.outputs,results):
                q=prompt(m,fields,target);c=choices(result)
                with self.subTest(law=law,target=target,form="canonical"):
                    p=infer_models(q,c,MODELS)
                    self.assertIsNotNone(p,q)
                    self.assertEqual(p[0],0,p)
                    self.assertTrue(p[1].startswith("r31_projected_r38_"+law+"_"),p)
                with self.subTest(law=law,target=target,form="reversed choices"):
                    p=infer_models(q,c[::-1],MODELS)
                    self.assertIsNotNone(p,q)
                    self.assertEqual(p[0],2,p)
                if not m.outputs[target].approximate:
                    with self.subTest(law=law,target=target,form="duplicate"):
                        self.assertIsNone(infer_models(q,(c[0],*c),MODELS),q)
    def test_unconsumed_and_repeated_data(self):
        for law,(fields,results) in CASES.items():
            m=MODELS_BY_LAW[law]
            target=next(iter(m.outputs));c=choices(results[0])
            with self.subTest(law=law):
                self.assertIsNone(infer_models(prompt(m,fields+";extra unrelated input=33",target),c,MODELS))
                self.assertIsNone(infer_models(prompt(m,fields+";"+fields.split(";")[0],target),c,MODELS))
    def test_all_named_reverse_readers(self):
        # Exercise every model through the actual new registry and its new
        # value-first / explicit-owner path, using an independently authored
        # case above rather than a learned benchmark pattern.
        for law,(fields,results) in CASES.items():
            m=MODELS_BY_LAW[law];target=next(iter(m.outputs));c=choices(results[0])
            clauses=[]
            for field in fields.split(";"):
                k,v=field.split("=",1)
                clauses.append(v+" as the "+k)
            q="The "+m.context+" named X. "+"; ".join(clauses)+". Find "+target
            with self.subTest(law=law):
                p=infer(q,c)
                self.assertIsNotNone(p,q)
                self.assertEqual(p[0],0,p)
                self.assertTrue(p[1].startswith("r38_alternative_projection_r38_"+law+"_"),p)

if __name__=="__main__":unittest.main()
