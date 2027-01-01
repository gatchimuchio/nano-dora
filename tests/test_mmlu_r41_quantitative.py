# SPDX-License-Identifier: Apache-2.0
"""Synthetic independent known-value tests for every R41 quantitative module."""
from pathlib import Path
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"benchmarks"/"mmlu-pro"),str(ROOT/"benchmarks"/"core-support")]
from mmlu_r41_quantitative import MODELS,infer

ROWS=(
 ("stern_volmer","An ideal Stern-Volmer fluorescence quenching has unquenched intensity 100 and quenching coefficient 2 and normalized quencher concentration 2. Find quenched intensity.","20"),
 ("ostwald_dilution","An ideal weak monoprotic electrolyte following Ostwald's dilution law has analytical concentration 0.1 M and dissociation fraction 20%. Find dissociation constant.","0.005 M"),
 ("scatchard","Identical independent binding sites following the Scatchard relation have binding capacity 10 and association constant 2 and free ligand concentration 0.5. Find bound concentration.","5"),
 ("van_deemter","A van Deemter plate height model in consistent units has A coefficient 2 and B coefficient 8 and C coefficient 2 and linear velocity 2. Find minimum plate height.","10"),
 ("huggins_viscometry","A dilute polymer solution following the Huggins viscometry relation in consistent units has intrinsic viscosity 2 and Huggins constant 0.5 and polymer concentration 3. Find specific viscosity.","24"),
 ("bet_adsorption","An ideal BET adsorption isotherm model has relative pressure 50% and BET constant 2 and monolayer capacity 6. Find adsorbed amount.","8"),
 ("second_density_virial","A gas using the second density virial truncation in consistent molar units has second virial coefficient 0.1 and molar density 2. Find compressibility factor.","1.2"),
 ("eyring_transition_state","An ideal Eyring transition state rate model with supplied prefactor constant in consistent units has prefactor per kelvin 1 and absolute temperature 2 K and activation enthalpy 4 and activation entropy 2 and gas constant 1. Find rate constant.","2"),
 ("stokes_creeping_settling","An isolated sphere settling in creeping Newtonian flow has sphere diameter 1 mm and sphere density 1100 kg/m^3 and fluid density 1000 kg/m^3 and dynamic viscosity 1 Pa*s and gravity 9 m/s^2. Find terminal velocity.","0.00005 m/s"),
 ("dittus_boelter","A smooth tube turbulent flow following the Dittus-Boelter correlation has Reynolds number 10000 and Prandtl number 1 and specified Prandtl exponent 0.4. Find Nusselt number.","36.4525"),
 ("sieder_tate","A turbulent tube flow following the Sieder-Tate correlation has Reynolds number 10000 and Prandtl number 1 and bulk to wall viscosity ratio 1. Find Nusselt number.","42.7921"),
 ("womersley_number","An oscillatory viscous pipe flow using the Womersley number has pipe radius 1 cm and angular frequency 4 rad/s and kinematic viscosity 0.0001 m^2/s. Find Womersley number.","2"),
 ("rosin_rammler","A Rosin-Rammler particle size distribution has cut diameter 1 and characteristic diameter 1 and shape exponent 2. Find passing fraction.","63.21206%"),
 ("prandtl_meyer","An ideal isentropic supersonic flow using the Prandtl-Meyer function has Mach number 2 and specific heat ratio 1.4. Find turning function in radians.","0.460414"),
 ("nernst_einstein_transport","Dilute independent charge carriers following the Nernst-Einstein relation in consistent units have diffusion coefficient 2 and carrier number density 3 and carrier charge 4 and absolute temperature 2 and Boltzmann constant 2. Find electrical conductivity.","24"),
 ("miner_damage","An ideal two-block linear fatigue accumulation following Miner's rule has first applied cycle count 10 and first fatigue life cycles 100 and second applied cycle count 20 and second fatigue life cycles 100. Find accumulated fatigue damage.","0.3"),
 ("gray_surface_net_radiation","An ideal gray diffuse surface exchanging radiation only with a large isothermal enclosure has surface emissivity 50% and surface area 2 m^2 and supplied Stefan-Boltzmann constant 1 and surface absolute temperature 3 K and enclosure absolute temperature 2 K. Find signed net outward radiation rate.","65 W"),
 ("lumped_newton_cooling","An ideal lumped body with constant environment obeying Newton's cooling law has initial absolute temperature 400 K and ambient absolute temperature 300 K and cooling rate constant 1 1/s and elapsed time 1 s. Find final absolute temperature.","336.78794 K"),
 ("fisher_correlation_transform","A sample correlation using the Fisher z transformation has sample correlation coefficient 0.5. Find Fisher z score.","0.549306"),
 ("glass_standardized_difference","Two groups using Glass's delta with a specified control group have treatment mean 12 and control mean 8 and control standard deviation 2. Find Glass delta.","2"),
 ("bland_altman","Paired measurement differences using Bland-Altman limits of agreement have mean difference 3 and difference standard deviation 2 and specified coverage multiplier 1.5. Find upper agreement limit.","6"),
 ("matthews_binary_correlation","An abstract binary confusion matrix using the Matthews correlation coefficient has true positives 8 and true negatives 8 and false positives 2 and false negatives 2. Find MCC.","0.6"),
 ("cohen_arcsine_h","Two proportions using Cohen's h effect size have first proportion 75% and second proportion 25%. Find Cohen h.","1.047198"),
 ("birge_consistency","A weighted measurement consistency analysis using the Birge ratio has chi squared statistic 18 and degrees of freedom 2. Find Birge ratio.","3"),
 ("welch_satterthwaite","An independent two-sample unequal variance calculation using the Welch-Satterthwaite approximation has first sample variance 4 and second sample variance 4 and first sample count 3 and second sample count 3. Find Welch degrees of freedom.","4"),
 ("yates_contingency","A two by two contingency table using Yates continuity correction has top left count 8 and top right count 2 and bottom left count 2 and bottom right count 8. Find Yates statistic.","5"),
 ("haldane_anscombe_odds","A two by two table using the Haldane-Anscombe half count correction has top left count 0 and top right count 2 and bottom left count 2 and bottom right count 4. Find corrected odds ratio.","0.36"),
 ("youden_index","An abstract binary classifier evaluated by Youden's index has sensitivity 80% and specificity 90%. Find Youden J.","0.7"),
 ("likelihood_ratio_posterior","An abstract binary hypothesis update using prior odds and a likelihood ratio has prior probability 20% and likelihood ratio 4. Find posterior probability.","50%"),
 ("cramer_association","Contingency table association using Cramer's V has Pearson chi square statistic 9 and sample count 100 and row count 2 and column count 2. Find Cramer V.","0.3"),
 ("gompertz_growth","An ideal Gompertz growth curve with explicit parameters has asymptotic size 100 and initial displacement parameter 1 and growth rate parameter 1 and elapsed time 1. Find predicted size.","69.22006"),
 ("von_bertalanffy_growth","An ideal von Bertalanffy length growth curve has asymptotic length 10 m and growth rate constant 1 and age 2 and theoretical zero length age 1. Find predicted length.","6.321206 m"),
 ("allometric_scaling","An ideal allometric power law with explicitly supplied coefficient and exponent has scale coefficient 2 and body mass in model units 4 and allometric exponent 0.5. Find predicted trait value.","4"),
 ("hill_saturation","An ideal Hill equation for fractional binding saturation has free ligand concentration 2 and half saturation concentration 2 and Hill coefficient 2. Find fractional saturation.","50%"),
 ("species_richness_indices","An ecological sample evaluated by Menhinick and Margalef richness indices has species richness 4 and individual count 16. Find Menhinick index.","1"),
 ("pielou_evenness","An ecological sample evaluated by Pielou's evenness has Shannon entropy in nats 0.6931471805599453 and species count 4. Find Pielou evenness.","50%"),
 ("two_species_hill_diversity","An ecological two-species assemblage using Hill diversity numbers has first species relative abundance 50%. Find Hill order one diversity.","2"),
 ("miller_orr_cash_model","A hypothetical Miller-Orr stochastic cash balance model has fixed transaction cost $4 and daily net cash flow variance in squared currency units 8 and daily holding cost rate 37.5% and lower cash bound $10. Find upper cash bound.","$22"),
 ("tobin_capital_q","A hypothetical firm evaluated using Tobin's q under the stated replacement cost definition has market value of capital $240 and replacement cost of capital $120. Find Tobin q.","2"),
 ("engel_food_share","A hypothetical household budget using Engel's expenditure coefficient has food expenditure $20 and total expenditure $100. Find Engel coefficient.","20%"),
 ("baumol_cash_inventory","A hypothetical Baumol cash inventory model with constant deterministic spending has total cash demand per period $100 and fixed conversion cost $2 and holding cost rate 4%. Find optimal cash withdrawal.","$100"),
 ("altman_original_manufacturing_score","A hypothetical public manufacturing firm using the original five factor Altman Z formula has working capital to assets ratio 0.1 and retained earnings to assets ratio 0.2 and EBIT to assets ratio 0.3 and market equity to liabilities ratio 0.4 and sales to assets ratio 0.5. Find Altman Z score.","2.13"),
 ("mm_no_tax_equity_return","A hypothetical Modigliani-Miller proposition two with no taxes and constant debt return has unlevered return 10% and debt return 5% and debt value $100 and equity value $200. Find levered equity return.","12.5%"),
 ("hyperloglog_error","An ideal HyperLogLog estimator using its asymptotic standard error approximation has register count 64. Find relative standard error.","13%"),
 ("count_min_sketch_dimensions","An ideal Count-Min sketch using the standard additive error and failure guarantee dimensions has epsilon 10% and delta 1%. Find required width.","28"),
 ("random_hyperplane_hash","An ideal random hyperplane hashing for two vectors has cosine similarity 0. Find same bit probability.","50%"),
 ("balanced_consistent_hash_addition","An ideal consistent hashing ring with equal balanced ownership where one identical node is added has old node count 3. Find reassigned fraction.","25%"),
 ("mathis_tcp_model","An ideal TCP Reno throughput under the Mathis approximation without timeout limitation has maximum segment payload 1000 B and round trip time 0.5 s and packet loss probability 1%. Find estimated payload throughput.","24400 B/s"),
 ("regular_graph_katz","An undirected regular graph using unnormalized Katz centrality with identical baseline has regular degree 2 and alpha 20% and beta 3. Find shared Katz centrality.","5"),
 ("fitts_shannon","An ideal pointing task using Fitts's law in the Shannon formulation has intercept time 1 s and time per bit 2 s and target distance 30 cm and target width 10 cm. Find predicted movement time.","5 s"),
 ("flesch_reading_ease","An English passage evaluated by the Flesch reading ease formula has sentence count 10 and word count 100 and syllable count 100. Find reading ease score.","112.085"),
 ("correction_for_attenuation","Two measurements using the classical correction for attenuation under independent errors have observed correlation 0.2 and first reliability 64% and second reliability 25%. Find corrected correlation.","0.5"),
 ("musical_frequency_cents","Two musical frequencies using the cents interval definition have reference frequency 200 Hz and comparison frequency 400 Hz. Find interval in cents.","1200"),
 ("angoff_grouped_cut","A hypothetical modified Angoff standard setting with two equal weight item groups differentiated by expected success rate has first item group count 4 and second item group count 6 and first group expected correct probability 50% and second group expected correct probability 75%. Find expected raw passing score.","6.5"),
 ("rasch_unit_discrimination","An ideal Rasch one parameter logistic response model with unit discrimination has person ability 2 and item difficulty 1. Find correct response probability.","73.105858%"),
 ("bradford_three_zone_model","An ideal Bradford bibliometric three zone geometric journal count model has first zone journal count 5 and Bradford multiplier 3. Find total journal count.","65"),
 ("kingman_queue","An ideal stationary single server queue using the Kingman waiting time approximation has server utilization 50% and arrival squared coefficient of variation 1 and service squared coefficient of variation 3 and mean service time 2 s. Find mean queue waiting time.","4 s"),
 ("taylor_tool_life","An ideal machining model following Taylor's tool life equation in consistent units has Taylor constant 20 and cutting speed in model units 10 and tool life exponent 0.5. Find nominal tool life in model units.","4"),
 ("washburn_capillary","An ideal Washburn capillary penetration model neglecting gravity in consistent units has surface tension 2 and capillary radius 2 and cosine of contact angle 0.5 and elapsed time 4 and dynamic viscosity 2. Find penetration length.","1.414214"),
 ("kozeny_carman","An ideal uniform spherical packed bed using the Kozeny-Carman permeability formula with coefficient 180 has particle diameter 3 m and bed porosity 50%. Find intrinsic permeability.","0.025 m^2"),
 ("ergun_pressure_gradient","An ideal uniform packed bed following the Ergun pressure drop relation in consistent units has dynamic viscosity 1 and fluid density 10 and particle diameter 1 and superficial velocity 2 and bed porosity 50%. Find total pressure gradient.","880"),
 ("wiedemann_franz_ratio","An ideal conductor following the Wiedemann-Franz relation in consistent units has electronic thermal conductivity 30 and electrical conductivity 2 and absolute temperature 5 K. Find Lorenz number.","3"),
 ("binary_sauter_mean","An ideal two particle size populations using the Sauter mean diameter has first population particle count 1 and first particle diameter 1 m and second population particle count 1 and second particle diameter 2 m. Find Sauter mean diameter.","1.8 m"),
 ("sturges_histogram","Histogram planning using the ceiling form of Sturges's rule has observation count 16. Find histogram bin count.","5"),
 ("fowlkes_mallows","An abstract clustering comparison using Fowlkes-Mallows pair agreement has pairs grouped together by both 4 and pairs grouped together only by first grouping 1 and pairs grouped together only by second grouping 1. Find Fowlkes-Mallows index.","0.8"),
 ("adjusted_rand_pairs","An abstract pair agreement contingency of two clusterings using the adjusted Rand index has pairs together in both 3 and pairs together only in first 1 and pairs together only in second 1 and pairs separated in both 5. Find adjusted Rand index.","7/12"),
 ("sheppard_grouped_variance","An ideal smooth continuous distribution grouped into equal width bins using Sheppard's variance correction has grouped variance 10 and class width 6. Find corrected variance.","7"),
 ("gwet_binary_ac1","An abstract two rater binary agreement table using Gwet AC1 has both positive count 4 and first positive only count 1 and second positive only count 1 and both negative count 4. Find AC1 coefficient.","0.6"),
 ("berger_parker_dominance","An ecological abundance sample using Berger-Parker dominance has total individual count 10 and most abundant species individual count 4. Find Berger-Parker dominance index.","40%"),
 ("svedberg_relation","An ideal particle sedimentation using the Svedberg equation in consistent units has particle molar mass 12 and partial specific volume 0.5 and solvent density 1 and Avogadro constant 2 and particle friction coefficient 3. Find sedimentation coefficient.","1"),
 ("brahmagupta_cyclic_quad","A nondegenerate cyclic quadrilateral evaluated using Brahmagupta's area formula has first side length 3 m and second side length 4 m and third side length 3 m and fourth side length 4 m. Find quadrilateral area.","12 m^2"),
 ("three_point_theil_sen","Three point linear data fit using the Theil-Sen median slope and median residual intercept has first predictor value 0 and second predictor value 1 and third predictor value 2 and first response value 1 and second response value 5 and third response value 5. Find Theil-Sen slope.","2"),
 ("eotvos_number","An ideal fluid interface evaluated using the Eotvos number has density difference 2 and gravitational acceleration 10 and characteristic diameter 2 and interfacial tension 4. Find Eotvos number.","20"),
 ("capillary_number","An ideal viscous interface evaluated using the capillary number has dynamic viscosity 2 and characteristic velocity 3 and surface tension 4. Find capillary number.","1.5"),
 ("lewis_number","An ideal heat and mass transport evaluated using the Lewis number has thermal diffusivity 4 m^2/s and mass diffusivity 2 m^2/s. Find Lewis number.","2"),

)

class R41Quantitative(unittest.TestCase):
    def test_all_models_independent_values(self):
        self.assertEqual({m.name for m in MODELS},{r[0] for r in ROWS})
        for name,q,v in ROWS:
            with self.subTest(name=name):
                cs=(v,"-999999","999999")
                ans=infer(q,cs)
                self.assertIsNotNone(ans,q)
                self.assertEqual(ans[0],0,ans)
                self.assertTrue(ans[1].startswith("r41_quantitative_"+name+"_"))
                self.assertEqual(infer(q,cs[::-1])[0],2)
                self.assertIsNone(infer(q,(v,*cs)))  # ambiguous duplicated candidate
    def test_incomplete_and_invalid_domains_abstain(self):
        qs=(
          ("An ideal Stern-Volmer quenching model has unquenched intensity 100 and quenching coefficient 2. Find quenched intensity.",("20","50")),
          ("A weak monoprotic electrolyte following Ostwald's dilution law has analytical concentration 1 M and dissociation fraction 100%. Find dissociation constant.",("0.5 M","1 M")),
          ("A smooth tube turbulent flow following the Dittus-Boelter correlation has Reynolds number 100 and Prandtl number 1 and specified Prandtl exponent 0.4. Find Nusselt number.",("0.9","0.1")),
          ("A sphere settling in creeping Newtonian flow has sphere diameter 10 m and sphere density 1100 kg/m^3 and fluid density 1000 kg/m^3 and dynamic viscosity 1 Pa*s and gravity 9 m/s^2. Find terminal velocity.",("5000 m/s","500 m/s")),
          ("A sample correlation using the Fisher z transformation has sample correlation coefficient 1. Find Fisher z score.",("1","100")),
          ("A hypothetical household budget using Engel's expenditure coefficient has food expenditure $200 and total expenditure $100. Find Engel coefficient.",("100%","200%")),
          ("A textbook ideal Rasch one parameter logistic response model with unit discrimination has person ability 2 and item difficulty 1. Find correct response probability.",("73.1%","25%")),
          ("An ideal Rasch one parameter logistic response model with unit discrimination has person ability 2 and item difficulty 1 and other ability 3. Find correct response probability.",("73.1%","25%")),
          ("An ideal Rasch one parameter logistic response model with unit discrimination has person ability 2 and item difficulty 1 and item difficulty 2. Find correct response probability.",("73.1%","50%")),
          ("An ideal HyperLogLog estimator using its asymptotic standard error approximation has register count 63. Find relative standard error.",("13%","14%")),
          ("Two measurements using the classical correction for attenuation under independent errors have observed correlation 0.4 and first reliability 25% and second reliability 25%. Find corrected correlation.",("1.6","1")),
          ("An abstract binary classifier evaluated by Youden's index has sensitivity 80% and specificity 90%. Find Youden J.",("0.1","0.2")),
        )
        for q,c in qs:
            with self.subTest(q=q):self.assertIsNone(infer(q,c))
    def test_alternate_outputs(self):
        cases=(
            ("A two-block linear fatigue accumulation following Miner's rule has first applied cycle count 10 and first fatigue life cycles 100 and second applied cycle count 20 and second fatigue life cycles 100. Find remaining nominal damage margin.","0.7"),
            ("An ideal Stern-Volmer fluorescence quenching has unquenched intensity 100 and quenching coefficient 2 and normalized quencher concentration 2. Find intensity ratio.","5"),
            ("An ideal van Deemter equation in consistent units has C coefficient 2 and B coefficient 8 and A coefficient 2 and linear velocity 1. Find optimum linear velocity.","2"),
            ("An abstract binary hypothesis update using prior odds and a likelihood ratio has prior probability 20% and likelihood ratio 4. Find posterior odds.","1"),
            ("A weighted measurement consistency analysis using the Birge ratio has chi squared statistic 18 and degrees of freedom 2. Find reduced chi square.","9"),
            ("A hypothetical modified Angoff standard setting with two equal weight item groups differentiated by expected success rate has first item group count 4 and second item group count 6 and first group expected correct probability 50% and second group expected correct probability 75%. Find expected proportional cut score.","65%"),
            ("An ideal Count-Min sketch using the standard additive error and failure guarantee dimensions has epsilon 10% and delta 1%. Find required depth.","5"),
        )
        for q,v in cases:
            with self.subTest(q=q):
                p=infer(q,("9999",v,"-9999"));self.assertIsNotNone(p,q);self.assertEqual(p[0],1)
if __name__=="__main__":unittest.main()
