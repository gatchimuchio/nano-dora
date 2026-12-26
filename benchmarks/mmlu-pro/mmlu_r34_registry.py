# SPDX-License-Identifier: Apache-2.0
"""R34 independent capability registration after all established proof families."""
import re
from mmlu_r35_registry import infer as infer_r35
from mmlu_r34_graphs import GRAPH_READERS
from mmlu_r34q_abstract_damage_allocation import infer as q0
from mmlu_r34q_abstract_sale_proportions import infer as q1
from mmlu_r34q_activity_based_costing import infer as q2
from mmlu_r34q_asymmetric_cournot_interior import infer as q3
from mmlu_r34q_avrami_transformation import infer as q4
from mmlu_r34q_bellman_ford_shortest import infer as q5
from mmlu_r34q_bet_adsorption_linear import infer as q6
from mmlu_r34q_binary_ideal_flash import infer as q7
from mmlu_r34q_bottom_up_min_heap import infer as q8
from mmlu_r34q_cholesky_two import infer as q9
from mmlu_r34q_composite_parallel_axis import infer as q10
from mmlu_r34q_constant_area_tank_drain import infer as q11
from mmlu_r34q_cooperative_shapley_value import infer as q12
from mmlu_r34q_covered_interest_parity import infer as q13
from mmlu_r34q_crt_coprime import infer as q14
from mmlu_r34q_cyk_parse_counts import infer as q15
from mmlu_r34q_deferred_tax_rollforward import infer as q16
from mmlu_r34q_diatomic_harmonic_levels import infer as q17
from mmlu_r34q_diploid_viability_selection import infer as q18
from mmlu_r34q_discrete_loss_var_es import infer as q19
from mmlu_r34q_disk_head_policies import infer as q20
from mmlu_r34q_ecological_rarefaction import infer as q21
from mmlu_r34q_employment_shift_share import infer as q22
from mmlu_r34q_exgaussian_moments import infer as q23
from mmlu_r34q_fixed_point_quantization import infer as q24
from mmlu_r34q_fresnel_normal_lossless import infer as q25
from mmlu_r34q_freundlich_power_isotherm import infer as q26
from mmlu_r34q_geometric_waiting import infer as q27
from mmlu_r34q_hedges_small_sample import infer as q28
from mmlu_r34q_holling_type_two import infer as q29
from mmlu_r34q_hotelling_line_price_share import infer as q30
from mmlu_r34q_householder_reflection import infer as q31
from mmlu_r34q_huffman_merge_cost import infer as q32
from mmlu_r34q_hydraulic_jump_rectangular import infer as q33
from mmlu_r34q_ideal_euler_column import infer as q34
from mmlu_r34q_increasing_subsequence_counts import infer as q35
from mmlu_r34q_incremental_union_find import infer as q36
from mmlu_r34q_inverting_summer_ideal import infer as q37
from mmlu_r34q_joint_cost_net_realizable import infer as q38
from mmlu_r34q_kendall_tau_b import infer as q39
from mmlu_r34q_kitagawa_two_rate_decomposition import infer as q40
from mmlu_r34q_lame_thick_cylinder import infer as q41
from mmlu_r34q_langmuir_single_site import infer as q42
from mmlu_r34q_linear_prediction_interval import infer as q43
from mmlu_r34q_lotka_volterra_predation import infer as q44
from mmlu_r34q_lumped_transient_thermal import infer as q45
from mmlu_r34q_mann_whitney_independent import infer as q46
from mmlu_r34q_margules_binary_symmetric import infer as q47
from mmlu_r34q_maximum_subarray_membership import infer as q48
from mmlu_r34q_negative_binomial_waiting import infer as q49
from mmlu_r34q_normal_shock_relations import infer as q50
from mmlu_r34q_off_center_beam_load import infer as q51
from mmlu_r34q_open_feedwater_heater import infer as q52
from mmlu_r34q_paged_address_translation import infer as q53
from mmlu_r34q_poisson_conditional_split import infer as q54
from mmlu_r34q_prospect_weighted_reference import infer as q55
from mmlu_r34q_q_learning_one_transition import infer as q56
from mmlu_r34q_quadratic_linear_constraint import infer as q57
from mmlu_r34q_rabin_karp_collisions import infer as q58
from mmlu_r34q_range_update_differences import infer as q59
from mmlu_r34q_rayleigh_trace_fractionation import infer as q60
from mmlu_r34q_reciprocal_service_department_cost import infer as q61
from mmlu_r34q_rectangular_strain_rosette import infer as q62
from mmlu_r34q_rectified_sine_moments import infer as q63
from mmlu_r34q_rigid_rotation_free_surface import infer as q64
from mmlu_r34q_round_robin_zero_arrivals import infer as q65
from mmlu_r34q_step_growth_stoichiometry import infer as q66
from mmlu_r34q_theoretical_sir_rates import infer as q67
from mmlu_r34q_totient_divisors import infer as q68
from mmlu_r34q_transformer_short_circuit_model import infer as q69
from mmlu_r34q_two_dimensional_affine_map import infer as q70
from mmlu_r34q_two_group_residential_distribution import infer as q71
from mmlu_r34q_two_marker_testcross import infer as q72
from mmlu_r34q_vertical_double_marginalization import infer as q73
from mmlu_r34q_vertical_viscous_film import infer as q74
from mmlu_r34q_weak_monoprotic_dissociation import infer as q75
from mmlu_r34q_weighted_interval_optimum import infer as q76
from mmlu_r34q_weighted_nash_bargain import infer as q77
from mmlu_r34q_wilcoxon_signed_rank import infer as q78
from mmlu_r34q_wright_fisher_drift import infer as q79
from mmlu_r34n_backdoor_adjustment import infer as n0
from mmlu_r34n_causal_abduction import infer as n1
from mmlu_r34n_causal_conditional import infer as n2
from mmlu_r34n_causal_potential_outcomes import infer as n3
from mmlu_r34n_claim_list import infer as n4
from mmlu_r34n_constraint_counts import infer as n5
from mmlu_r34n_constraint_modal import infer as n6
from mmlu_r34n_constraint_optimize import infer as n7
from mmlu_r34n_constraint_projection import infer as n8
from mmlu_r34n_constraint_redundancy import infer as n9
from mmlu_r34n_d_separation import infer as n10
from mmlu_r34n_dag_reachability import infer as n11
from mmlu_r34n_decision_conservative import infer as n12
from mmlu_r34n_decision_dominance import infer as n13
from mmlu_r34n_decision_expected import infer as n14
from mmlu_r34n_decision_information import infer as n15
from mmlu_r34n_decision_regret import infer as n16
from mmlu_r34n_fd_decomposition import infer as n17
from mmlu_r34n_fd_preservation import infer as n18
from mmlu_r34n_goal_first import infer as n19
from mmlu_r34n_model_comparison import infer as n20
from mmlu_r34n_model_compiler import infer as n21
from mmlu_r34n_model_inverse import infer as n22
from mmlu_r34n_relational_cartesian import infer as n23
from mmlu_r34n_relational_division import infer as n24
from mmlu_r34n_relational_integrity import infer as n25
from mmlu_r34n_relational_semijoin import infer as n26
from mmlu_r34n_relational_setops import infer as n27
from mmlu_r34n_respective_fields import infer as n28
from mmlu_r34n_role_chronology import infer as n29
from mmlu_r34n_role_common import infer as n30
from mmlu_r34n_role_same_different import infer as n31
from mmlu_r34n_role_shortest_taxonomy import infer as n32
from mmlu_r34n_role_triple import infer as n33
_Q=(q0,q1,q2,q3,q4,q5,q6,q7,q8,q9,q10,q11,q12,q13,q14,q15,q16,q17,q18,q19,q20,q21,q22,q23,q24,q25,q26,q27,q28,q29,q30,q31,q32,q33,q34,q35,q36,q37,q38,q39,q40,q41,q42,q43,q44,q45,q46,q47,q48,q49,q50,q51,q52,q53,q54,q55,q56,q57,q58,q59,q60,q61,q62,q63,q64,q65,q66,q67,q68,q69,q70,q71,q72,q73,q74,q75,q76,q77,q78,q79,)
_N=(n0,n1,n2,n3,n4,n5,n6,n7,n8,n9,n10,n11,n12,n13,n14,n15,n16,n17,n18,n19,n20,n21,n22,n23,n24,n25,n26,n27,n28,n29,n30,n31,n32,n33,)
_N_NUMERIC=(n1,n2,n3,n5,n7,n8,n9,n11,n13,n14,n15,n16,n19,n20,n21,n22,n23,n24,n25,n26,n27,n28,n32,)

def infer(question,choices,*,numeric_only=False):
    readers=(*_Q,*_N_NUMERIC) if numeric_only else (*_Q,*GRAPH_READERS,*_N)
    matches=[]
    for reader in readers:
        try:p=reader(question,choices)
        except (ArithmeticError,ValueError,TypeError,IndexError,KeyError,re.error):
            continue
        if p is not None:
            if len(p)!=4 or type(p[0]) is not int or not 0<=p[0]<len(choices):return None
            matches.append(p)
    if not matches:return infer_r35(question,choices,numeric_only=numeric_only)
    if len({p[0] for p in matches})!=1:return None
    return matches[0]
