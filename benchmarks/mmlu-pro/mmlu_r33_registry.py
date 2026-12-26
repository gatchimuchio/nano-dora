# SPDX-License-Identifier: Apache-2.0
"""Additional independent capabilities after all established proof families."""
import re
from mmlu_r34_registry import infer as infer_r34
from mmlu_r33_graphs import GRAPH_READERS
from mmlu_r33q_arithmetic_coding_interval import infer as q0
from mmlu_r33q_barycentric_triangle import infer as q1
from mmlu_r33q_bernoulli_hypothesis_odds import infer as q2
from mmlu_r33q_bezier_cubic import infer as q3
from mmlu_r33q_buck_converter_ccm import infer as q4
from mmlu_r33q_bundle_break_even_mix import infer as q5
from mmlu_r33q_charpoly_three import infer as q6
from mmlu_r33q_cohort_fertility_reproduction import infer as q7
from mmlu_r33q_compound_gear_train import infer as q8
from mmlu_r33q_continuous_logistic_growth import infer as q9
from mmlu_r33q_couette_poiseuille import infer as q10
from mmlu_r33q_count_min_explicit_hash import infer as q11
from mmlu_r33q_debye_huckel_dilute import infer as q12
from mmlu_r33q_diffraction_resolving_power import infer as q13
from mmlu_r33q_dirichlet_pair_predictive import infer as q14
from mmlu_r33q_discount_factor_curve import infer as q15
from mmlu_r33q_enterprise_value_bridge import infer as q16
from mmlu_r33q_excited_state_decay import infer as q17
from mmlu_r33q_finite_field_polynomials import infer as q18
from mmlu_r33q_frictionless_oblique_collision import infer as q19
from mmlu_r33q_friedman_blocks import infer as q20
from mmlu_r33q_genotype_inbreeding import infer as q21
from mmlu_r33q_ideal_buffer_perturbation import infer as q22
from mmlu_r33q_identical_two_part_tariff import infer as q23
from mmlu_r33q_inverse_probability_weighting import infer as q24
from mmlu_r33q_kmp_symbol_sequence import infer as q25
from mmlu_r33q_lease_liability_schedule import infer as q26
from mmlu_r33q_linear_monopsony import infer as q27
from mmlu_r33q_logrank_risk_sets import infer as q28
from mmlu_r33q_mantel_haenszel_odds import infer as q29
from mmlu_r33q_markov_stationary_reward import infer as q30
from mmlu_r33q_mosfet_square_law import infer as q31
from mmlu_r33q_nonnegative_diophantine import infer as q32
from mmlu_r33q_ols_diagnostics import infer as q33
from mmlu_r33q_ordinal_weighted_kappa import infer as q34
from mmlu_r33q_pension_rollforward import infer as q35
from mmlu_r33q_periodic_review_inventory import infer as q36
from mmlu_r33q_personalized_pagerank import infer as q37
from mmlu_r33q_polynomial_convolution import infer as q38
from mmlu_r33q_production_material_budget import infer as q39
from mmlu_r33q_psychrometric_ratios import infer as q40
from mmlu_r33q_pump_combination_curves import infer as q41
from mmlu_r33q_radial_relativistic_doppler import infer as q42
from mmlu_r33q_rasch_odds_information import infer as q43
from mmlu_r33q_reflective_osmosis import infer as q44
from mmlu_r33q_retention_lifetime_value import infer as q45
from mmlu_r33q_reversible_first_order import infer as q46
from mmlu_r33q_segmented_price_discrimination import infer as q47
from mmlu_r33q_series_resonance_metrics import infer as q48
from mmlu_r33q_set_associative_cache_trace import infer as q49
from mmlu_r33q_social_graph_distance import infer as q50
from mmlu_r33q_spectral_mixture_unmixing import infer as q51
from mmlu_r33q_stepped_torsion_shaft import infer as q52
from mmlu_r33q_suffix_array_small import infer as q53
from mmlu_r33q_two_wattmeter_method import infer as q54
from mmlu_r33q_type7_quantiles import infer as q55
from mmlu_r33q_vant_hoff_equilibrium import infer as q56
from mmlu_r33q_vertical_gate_hydrostatics import infer as q57
from mmlu_r33q_weighted_average_process_cost import infer as q58
from mmlu_r33n_attribute_closure import infer as n0
from mmlu_r33n_candidate_keys import infer as n1
from mmlu_r33n_causal_direct_effect import infer as n2
from mmlu_r33n_causal_population import infer as n3
from mmlu_r33n_compound_units import infer as n4
from mmlu_r33n_database_normal_forms import infer as n5
from mmlu_r33n_difference_entailment import infer as n6
from mmlu_r33n_difference_extrema import infer as n7
from mmlu_r33n_dimensional_equivalence import infer as n8
from mmlu_r33n_dimensional_product import infer as n9
from mmlu_r33n_goal_first import infer as n10
from mmlu_r33n_model_compiler import infer as n11
from mmlu_r33n_model_pipeline import infer as n12
from mmlu_r33n_nested_roles import infer as n13
from mmlu_r33n_partial_interpretations import infer as n14
from mmlu_r33n_partial_truth_tables import infer as n15
from mmlu_r33n_relational_aggregate import infer as n16
from mmlu_r33n_relational_join import infer as n17
from mmlu_r33n_relational_selection import infer as n18
from mmlu_r33n_respective_fields import infer as n19
from mmlu_r33n_role_constraint import infer as n20
from mmlu_r33n_role_scope import infer as n21
from mmlu_r33n_shared_role_pairs import infer as n22
_Q=(q0,q1,q2,q3,q4,q5,q6,q7,q8,q9,q10,q11,q12,q13,q14,q15,q16,q17,q18,q19,q20,q21,q22,q23,q24,q25,q26,q27,q28,q29,q30,q31,q32,q33,q34,q35,q36,q37,q38,q39,q40,q41,q42,q43,q44,q45,q46,q47,q48,q49,q50,q51,q52,q53,q54,q55,q56,q57,q58,)
_N=(n0,n1,n2,n3,n4,n5,n6,n7,n8,n9,n10,n11,n12,n13,n14,n15,n16,n17,n18,n19,n20,n21,n22,)
_N_NUMERIC=(n1,n2,n3,n4,n7,n9,n10,n11,n12,n15,n16,n17,n18,n19,)

def infer(question,choices,*,numeric_only=False):
    # Numeric and conceptual proposals are independently evaluated on the
    # original input. Any inconsistent candidate indexes suspend selection.
    readers=(*_Q,*_N_NUMERIC) if numeric_only else (*_Q,*GRAPH_READERS,*_N)
    matches=[]
    for reader in readers:
        try:
            p=reader(question,choices)
        except (ArithmeticError,ValueError,TypeError,IndexError,KeyError,re.error):
            continue
        if p is not None:
            if len(p)!=4 or type(p[0]) is not int or not 0<=p[0]<len(choices):return None
            matches.append(p)
    if not matches:return infer_r34(question,choices,numeric_only=numeric_only)
    if len({p[0] for p in matches})!=1:return None
    return matches[0]
