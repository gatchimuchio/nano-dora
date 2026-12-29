# SPDX-License-Identifier: Apache-2.0
"""Original known-value, projection and rejection tests for each R39 model."""
from pathlib import Path
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"benchmarks"/"mmlu-pro"),str(ROOT/"benchmarks"/"core-support")]
from mmlu_r39q_registry import MODELS,infer

CASES={
    "walsh_hadamard_transform":("input coefficient vector=[1,2,3,4]",("[10,-2,-4,0]","120")),
    "euclidean_simplex_projection":("unconstrained coordinate vector=[3,1,0];simplex mass=2",("[2,0,0]","1","2")),
    "cauchy_determinant":("row parameter vector=[1,2];column parameter vector=[1,3]",("1/60",)),
    "newton_difference_table":("consecutive sample value vector=[1,4,9]",("[1,3,2]","2","16")),
    "run_length_encode":("input symbol sequence=[1,1,2,2,2,1]",("[1,2,1]","[2,3,1]","3")),
    "binary_min_heap_insert":("initial heap vector=[1,3,2,4];inserted key=0",("[0,1,2,4,3]","2","0")),
    "quadratic_probe_insertion":("table slot count=7;occupied slot vector=[0,1];initial hash slot=0",("4","3","[0,1,4]")),
    "unsigned_varint_encoding":("nonnegative integer value=300",("[172,2]","2")),
    "inelastic_pendulum_rise":("moving mass=1;stationary suspended mass=3;initial speed=8;gravitational acceleration=2",("2","1","24")),
    "curie_paramagnetic_response":("curie constant=6;absolute temperature=3;signed applied field strength=-4",("2","-8")),
    "charged_drop_force_balance":("downward weight magnitude=8;upward buoyancy magnitude=2;signed vertical electric field=-3",("-2","2")),
    "magnetic_dipole_orientation":("magnetic dipole moment magnitude=2;magnetic flux density magnitude=5;cosine of dipole field angle=3/5",("-6","8")),
    "capstan_belt_tensions":("friction coefficient=1/2;wrap angle in radians=2;slack side tension=10",("27.1828183","17.1828183")),
    "ball_bearing_rating_life":("dynamic load rating=2;equivalent constant load=1;rotation speed rpm=100",("8","4000/3")),
    "thin_wall_cylinder_membrane":("internal gauge pressure=2;mean cylinder radius=20;uniform wall thickness=1",("40","20")),
    "series_spring_chain":("spring stiffness vector=[2,6];applied tensile force=12",("3/2","[6,2]","8")),
    "binary_equilibrium_lever_rule":("overall component fraction=0.4;low composition phase component fraction=0.1;high composition phase component fraction=0.7;total material amount=100",("1/2","1/2","50","50")),
    "isotopic_delta_per_mille":("sample heavy to light ratio=1/4;reference heavy to light ratio=1/5",("250","1/5")),
    "kohlrausch_ionic_conductivity":("formula unit molar concentration=2;ionic stoichiometric multiplicity vector=[2,1];individual molar ionic conductivity vector=[3,4]",("10","20","12")),
    "multiphase_solute_partition":("total solute amount=12;phase volume vector=[1,2,1];phase relative concentration ratio vector=[1,2,3]",("[3/2,3,9/2]","[3/2,6,9/2]")),
    "jukes_cantor_substitution_distance":("observed sequence difference fraction=1/4",("0.304098831",)),
    "strip_transect_density":("observed organism count=20;survey transect length=5;strip half width=2;study area=100",("20","1","100")),
    "evolutionary_price_identity":("initial type frequency vector=[1/2,1/2];relative reproductive weight vector=[1,3];parent type trait value vector=[1,5];within lineage mean trait change vector=[2,0]",("1","1/2","3/2")),
    "two_leaf_phylogenetic_pruning":("root state prior probability vector=[1/2,1/2];first branch transition probability matrix=[[1,0],[0,1]];second branch transition probability matrix=[[1/2,1/2],[1/2,1/2]];observed first leaf state index=0;observed second leaf state index=1",("1/4","[1,0]")),
    "two_cohort_cumulative_risk":("first cohort participant count=10;first cohort incident count=4;second cohort participant count=20;second cohort incident count=4",("2/5","1/5","1/5","2")),
    "serial_screening_likelihood":("latent positive prevalence=1/2;test sensitivity vector=[1/2,1/2];test specificity vector=[3/4,3/4]",("1/4","1/16","4/5")),
    "population_attributable_fraction":("exposure prevalence=1/2;stipulated causal risk ratio=3",("1/2",)),
    "discrete_competing_incidence":("first type conditional hazard vector=[1/4,1/4];second type conditional hazard vector=[1/4,1/2]",("3/8","1/2","1/8")),
    "midpoint_cross_price_elasticity":("initial focal good quantity=10;final focal good quantity=12;initial related good price=5;final related good price=10",("3/11",)),
    "net_barter_terms_trade":("base export price index=100;current export price index=120;base import price index=100;current import price index=80",("150","50")),
    "price_weighted_index":("component price vector=[10,30];current index divisor=2",("20","[1/4,3/4]")),
    "solow_growth_accounting":("output log change=0.05;capital log change=0.06;labor log change=0.02;capital income share=1/2",("3/100","1/100","1/100")),
    "cohort_revenue_retention":("opening cohort recurring revenue=100;cohort churn revenue loss=10;remaining cohort contraction loss=5;remaining cohort expansion gain=20",("85","17/20","21/20")),
    "debt_service_coverage":("cash available for debt service=20;period principal due=5;period interest due=5",("2","10")),
    "order_fulfillment_fill_rates":("requested unit count vector by order=[2,8];fulfilled unit count vector by order=[2,4]",("3/5","1/2")),
    "discounted_recovery_period":("initial investment cost=10;constant discount rate=1/2;period end cash inflow vector=[9,9]",("0","2")),
    "stipulated_excluding_day_deadline":("trigger day serial number=10;required counting day count=3;noncounting day serial vector=[11,13]",("15","5")),
    "stipulated_simple_judgment_interest":("principal judgment amount=120;stipulated annual simple rate=10%;elapsed interest days=30;day count denominator=360",("1","121")),
    "stipulated_union_tolling_clock":("observation start day=10;observation exclusive end day=20;tolling interval matrix=[[8,12],[11,15],[18,22]]",("7","3")),
    "stipulated_recusal_supermajority":("total panel member count=7;recused member count=2;affirmative vote count=3;stipulated required vote fraction=2/3",("5","4","0")),
    "spearman_brown_reliability":("original test reliability=1/2;length multiplication factor=3",("3/4",)),
    "hick_choice_time":("reaction intercept=2;information time coefficient=3;alternative count=4",("8",)),
    "heterogeneous_item_difficulty":("item correct response count vector=[2,3];item observed response count vector=[4,3]",("[1/2,1]","3/4")),
    "psychometric_interpolated_threshold":("stimulus intensity vector=[0,2,4];observed response probability vector=[0,1/2,1];target response probability=3/4",("3","1/4")),
    "accession_year_regnal_count":("accession calendar year=100;event calendar year=102",("3","2")),
    "stratigraphic_partial_order":("directed precedence matrix=[[0,1,0],[0,0,0],[0,0,0]]",("3","1")),
    "stipulated_relative_year_conversion":("elapsed calendar years before base=103;base ce year=100",("-4",)),
    "archive_date_interval_intersection":("source date bound matrix=[[1,3],[2,5]]",("2","1")),
    "leximin_welfare_order":("first alternative welfare vector=[5,1,3];second alternative welfare vector=[2,2,5]",("[1,3,5]","[2,2,5]","-1")),
    "jeffrey_probability_update":("revised partition probability vector=[1/4,3/4];proposition conditional probability vector=[0,1/2]",("3/8",)),
    "empirical_prediction_agreement":("theory prediction bit vector=[0,1,1];observed outcome bit vector=[0,0,1]",("2","1","0")),
    "deontic_rule_violation_counts":("mandatory act bit vector=[1,0,0];forbidden act bit vector=[0,1,0];performed act bit vector=[0,1,1]",("1","1","0")),
    "terrain_grade_and_angle":("vertical rise=3;horizontal ground distance=4",("3/4","75","36.86989765")),
    "linear_alpha_composition":("foreground linear channel vector=[0,1,0];background linear channel vector=[1,0,1];foreground coverage=1/4",("[3/4,1/4,3/4]",)),
    "equal_column_page_layout":("page width=20;page height=10;left margin width=2;right margin width=2;top margin height=1;bottom margin height=1;intercolumn gutter=2;column count=3",("4","8","96")),
    "musical_frequency_interval_cents":("first tone frequency=100;second tone frequency=200",("1200","2")),
}
MODELS_BY_LAW={next(iter(m.outputs.values())).law.removeprefix("r39_").rsplit("_",1)[0]:m for m in MODELS}

def options(v):
    return (v,"[999,999]","[999,999,999]") if v.startswith("[") else (v,"99999","-99999")

def question(m,data,target):
    return m.context+": "+data+". Find "+target

class R39Quantitative(unittest.TestCase):
    def test_exhaustive_model_output_inventory(self):
        self.assertEqual(len(MODELS),56)
        self.assertEqual(set(MODELS_BY_LAW),set(CASES))
        self.assertEqual(sum(len(m.outputs) for m in MODELS),127)
        for law,(data,values) in CASES.items():
            m=MODELS_BY_LAW[law]
            self.assertEqual(len(values),len(m.outputs),law)
            for target,v in zip(m.outputs,values):
                q=question(m,data,target);cs=options(v)
                with self.subTest(law=law,target=target):
                    proof=infer(q,cs)
                    self.assertIsNotNone(proof,q)
                    self.assertEqual(proof[0],0,proof)
                    self.assertTrue(proof[1].startswith("r39_"+law+"_"),proof)
                    self.assertEqual(infer(q,cs[::-1])[0],2)
                    self.assertIsNone(infer(q,(cs[0],*cs)))
    def test_named_reverse_order_projection_for_every_model(self):
        for law,(data,values) in CASES.items():
            m=MODELS_BY_LAW[law];target=next(iter(m.outputs));v=values[0]
            parts=[]
            for field in data.split(";"):
                name,value=field.split("=",1);parts.append(value+" as the "+name)
            q="The "+m.context+" named X. "+"; ".join(parts)+". Find "+target
            with self.subTest(law=law):
                proof=infer(q,options(v))
                self.assertIsNotNone(proof,q)
                self.assertEqual(proof[0],0)
                self.assertTrue(proof[1].startswith("r38_alternative_projection_r39_"+law+"_"),proof)
    def test_missing_extra_duplicate_and_unknown_target_never_prove(self):
        for law,(data,values) in CASES.items():
            m=MODELS_BY_LAW[law];target=next(iter(m.outputs));cs=options(values[0])
            with self.subTest(law=law):
                first=data.split(";")[0]
                self.assertIsNone(infer(question(m,data+";unrelated observation=33",target),cs))
                self.assertIsNone(infer(question(m,data+";"+first,target),cs))
                self.assertIsNone(infer(question(m,data.removeprefix(first+";") if ";" in data else "",target),cs))
                self.assertIsNone(infer(question(m,data,"unrelated unspecified target"),cs))
    def test_defined_outputs_when_another_output_is_undefined(self):
        cases=(
            ("euclidean_simplex_projection","unconstrained coordinate vector=[3,1,0];simplex mass=0","projected coordinate vector","[0,0,0]","common threshold","3"),
            ("newton_difference_table","consecutive sample value vector=[0,0,0]","next predicted sample value","0","minimum interpolating polynomial degree","0"),
            ("two_leaf_phylogenetic_pruning","root state prior probability vector=[1,0];first branch transition probability matrix=[[1,0],[0,1]];second branch transition probability matrix=[[1,0],[0,1]];observed first leaf state index=1;observed second leaf state index=1","joint leaf observation probability","0","posterior root state probability vector","[0,1]"),
            ("two_cohort_cumulative_risk","first cohort participant count=10;first cohort incident count=4;second cohort participant count=20;second cohort incident count=0","signed risk difference","2/5","risk ratio","0"),
            ("serial_screening_likelihood","latent positive prevalence=1/2;test sensitivity vector=[0];test specificity vector=[1]","all positive probability given latent positive","0","latent positive probability given all positives","1/2"),
            ("price_weighted_index","component price vector=[0,0];current index divisor=2","current index level","0","component index weight vector","[0,0]"),
            ("psychometric_interpolated_threshold","stimulus intensity vector=[0,2,4];observed response probability vector=[0,1/4,1];target response probability=1/4","estimated stimulus threshold","2","local response probability slope","1/8"),
        )
        for law,data,defined,value,undefined,distractor in cases:
            m=MODELS_BY_LAW[law]
            with self.subTest(law=law):
                proof=infer(question(m,data,defined),options(value))
                self.assertIsNotNone(proof)
                self.assertEqual(proof[0],0)
                self.assertIsNone(infer(question(m,data,undefined),options(distractor)))

    def test_physical_and_integer_boundaries(self):
        accepted=(
            ("cauchy_determinant","row parameter vector=[1,1];column parameter vector=[1,2]","determinant","0"),
            ("charged_drop_force_balance","downward weight magnitude=2;upward buoyancy magnitude=8;signed vertical electric field=3","signed electric charge","-2"),
            ("charged_drop_force_balance","downward weight magnitude=2;upward buoyancy magnitude=2;signed vertical electric field=3","signed electric charge","0"),
            ("kohlrausch_ionic_conductivity","formula unit molar concentration=0;ionic stoichiometric multiplicity vector=[2,1];individual molar ionic conductivity vector=[3,4]","total solution conductivity","0"),
            ("psychometric_interpolated_threshold","stimulus intensity vector=[0,2,4];observed response probability vector=[0,1/2,1];target response probability=1/2","local response probability slope","1/4"),
            ("heterogeneous_item_difficulty","item correct response count vector=[0,3];item observed response count vector=[4,3]","observed item difficulty proportion vector","[0,1]"),
        )
        for law,data,target,v in accepted:
            m=MODELS_BY_LAW[law]
            with self.subTest(law=law,target=target):
                p=infer(question(m,data,target),options(v))
                self.assertIsNotNone(p)
                self.assertEqual(p[0],0)
        rejected=(
            ("order_fulfillment_fill_rates","requested unit count vector by order=[2.5,8];fulfilled unit count vector by order=[2,4]","unit fill fraction","4/7"),
            ("heterogeneous_item_difficulty","item correct response count vector=[2.5,3];item observed response count vector=[4,3]","observed item difficulty proportion vector","[5/8,1]"),
        )
        for law,data,target,v in rejected:
            with self.subTest(law=law):
                self.assertIsNone(infer(question(MODELS_BY_LAW[law],data,target),options(v)))

    def test_invalid_scopes_or_input_domains(self):
        invalid={
            "walsh_hadamard_transform":("input coefficient vector=[1,2,3]","[6,0,0]"),
            "binary_min_heap_insert":("initial heap vector=[3,1,2];inserted key=0","[0,1,2,3]"),
            "cauchy_determinant":("row parameter vector=[1,2];column parameter vector=[-1,2]","0"),
            "thin_wall_cylinder_membrane":("internal gauge pressure=2;mean cylinder radius=2;uniform wall thickness=1","4"),
            "binary_equilibrium_lever_rule":("overall component fraction=0.9;low composition phase component fraction=0.1;high composition phase component fraction=0.7;total material amount=10","1"),
            "jukes_cantor_substitution_distance":("observed sequence difference fraction=3/4","0"),
            "two_cohort_cumulative_risk":("first cohort participant count=10;first cohort incident count=11;second cohort participant count=10;second cohort incident count=1","1"),
            "discrete_competing_incidence":("first type conditional hazard vector=[3/4];second type conditional hazard vector=[3/4]","3/4"),
            "order_fulfillment_fill_rates":("requested unit count vector by order=[2,3];fulfilled unit count vector by order=[3,3]","1"),
            "stipulated_recusal_supermajority":("total panel member count=5;recused member count=4;affirmative vote count=4;stipulated required vote fraction=1/2","1"),
            "stratigraphic_partial_order":("directed precedence matrix=[[1,0],[0,0]]","0"),
            "deontic_rule_violation_counts":("mandatory act bit vector=[1];forbidden act bit vector=[1];performed act bit vector=[1]","0"),
        }
        for law,(data,v) in invalid.items():
            m=MODELS_BY_LAW[law];target=next(iter(m.outputs))
            with self.subTest(law=law):
                self.assertIsNone(infer(question(m,data,target),options(v)))

if __name__=="__main__":unittest.main()
