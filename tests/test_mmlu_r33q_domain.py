# SPDX-License-Identifier: Apache-2.0
"""Independent invalid-domain inputs are rejected before choices are used."""
import importlib, unittest
from test_mmlu_r33q_integration import cases
from mmlu_r33q_support import clean

# (zero-based observation index, deliberately inadmissible observation value)
INVALID={
'charpoly_three':(0,'[[1,2],[3,4]]'),
'ols_diagnostics':(0,'[[1,1],[1,1],[1,1],[1,1]]'),
'polynomial_convolution':(0,'[1,2,0]'),
'finite_field_polynomials':(2,'6'),
'type7_quantiles':(1,'101%'),
'friedman_blocks':(0,'[[1,2,3]]'),
'dirichlet_pair_predictive':(0,'[2,0,5]'),
'bernoulli_hypothesis_odds':(1,'5'),
'markov_stationary_reward':(0,'0%'),
'nonnegative_diophantine':(0,'0'),
'barycentric_triangle':(3,'[0,0]'),
'bezier_cubic':(4,'120%'),
'compound_gear_train':(2,'[1.1,0.8]'),
'two_wattmeter_method':(0,'-3000'),
'buck_converter_ccm':(1,'100%'),
'series_resonance_metrics':(0,'0'),
'stepped_torsion_shaft':(2,'[4,0]'),
'frictionless_oblique_collision':(6,'101%'),
'vertical_gate_hydrostatics':(2,'-1'),
'pump_combination_curves':(2,'60'),
'couette_poiseuille':(4,'3'),
'psychrometric_ratios':(1,'100000'),
'radial_relativistic_doppler':(0,'100%'),
'diffraction_resolving_power':(3,'5'),
'mosfet_square_law':(2,'3'),
'ideal_buffer_perturbation':(2,'0.03'),
'vant_hoff_equilibrium':(2,'0'),
'reversible_first_order':(3,'9'),
'spectral_mixture_unmixing':(0,'[[2,1],[4,2]]'),
'reflective_osmosis':(2,'[1.1,0.5]'),
'debye_huckel_dilute':(3,'2'),
'excited_state_decay':(1,'-1'),
'genotype_inbreeding':(0,'110%'),
'continuous_logistic_growth':(1,'101'),
'mantel_haenszel_odds':(0,'[0,10]'),
'inverse_probability_weighting':(4,'[0.5,1]'),
'logrank_risk_sets':(2,'[11,2]'),
'lease_liability_schedule':(0,'0'),
'pension_rollforward':(3,'2000'),
'production_material_budget':(1,'2000'),
'weighted_average_process_cost':(3,'400'),
'bundle_break_even_mix':(2,'[100,50]'),
'discount_factor_curve':(0,'1.5'),
'enterprise_value_bridge':(4,'2000'),
'identical_two_part_tariff':(2,'20'),
'linear_monopsony':(2,'9'),
'segmented_price_discrimination':(2,'21'),
'retention_lifetime_value':(1,'100%'),
'periodic_review_inventory':(2,'1.5'),
'personalized_pagerank':(3,'100%'),
'kmp_symbol_sequence':(0,'[]'),
'suffix_array_small':(1,'5'),
'set_associative_cache_trace':(1,'0'),
'count_min_explicit_hash':(0,'[[0,0],[0,2],[1,0]]'),
'arithmetic_coding_interval':(0,'[0.5,0.25,0.5]'),
'rasch_odds_information':(0,'0'),
'ordinal_weighted_kappa':(0,'[[0,0],[0,0]]'),
'social_graph_distance':(0,'[[0,1,0],[1,0,0],[0,0,0]]'),
'cohort_fertility_reproduction':(2,'[0.9,1.1,0.7]'),
}
class R33QuantDomainAudit(unittest.TestCase):
    def test_all_models_invalid_domain(self):
        data=cases()
        self.assertEqual(set(INVALID),set(data))
        for name,cs in data.items():
            with self.subTest(name=name):
                m=importlib.import_module("mmlu_r33q_"+name)
                q,c=cs[0];head,tail=q.split(": ",1);body,query=tail.split(". Find ",1)
                fields=body.split(";")
                i,bad=INVALID[name]
                fields[i]=fields[i].split("=",1)[0]+"="+bad
                invalid=head+": "+";".join(fields)+". Find "+query
                observation=m.MODELS[0].observe(clean(invalid))
                if observation is not None:
                    out,values=observation
                    with self.assertRaises((ValueError,ArithmeticError,IndexError)):
                        out.solve(**values)
                self.assertIsNone(m.infer(invalid,c))
if __name__=="__main__":unittest.main()
