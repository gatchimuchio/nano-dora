# SPDX-License-Identifier: Apache-2.0
"""R35 independent capability registration after all established proof families."""
import re
from mmlu_r36_registry import infer as infer_r36
from mmlu_r35_graphs import GRAPH_READERS
from mmlu_r35q_adenylate_energy_charge import infer as q0
from mmlu_r35q_balanced_wye_delta_loads import infer as q1
from mmlu_r35q_bankers_resource_safety import infer as q2
from mmlu_r35q_bayesian_knowledge_tracing_step import infer as q3
from mmlu_r35q_beta_binomial_predictive import infer as q4
from mmlu_r35q_bilinear_grid_interpolation import infer as q5
from mmlu_r35q_binary_search_comparison import infer as q6
from mmlu_r35q_bounded_coin_knapsack import infer as q7
from mmlu_r35q_bradley_terry_pair_choice import infer as q8
from mmlu_r35q_cash_discount_trade_credit import infer as q9
from mmlu_r35q_chebyshev_recurrence import infer as q10
from mmlu_r35q_clausius_clapeyron_vapor import infer as q11
from mmlu_r35q_cobb_douglas_budget_shares import infer as q12
from mmlu_r35q_complex_quadratic_discriminant import infer as q13
from mmlu_r35q_conical_pendulum import infer as q14
from mmlu_r35q_consecutive_equal_first_order import infer as q15
from mmlu_r35q_contract_cost_plus_ceiling import infer as q16
from mmlu_r35q_coupon_collector_partial import infer as q17
from mmlu_r35q_current_transformer_burden import infer as q18
from mmlu_r35q_cylindrical_wall_heat import infer as q19
from mmlu_r35q_demographic_balance_components import infer as q20
from mmlu_r35q_diffuse_gray_parallel_plates import infer as q21
from mmlu_r35q_directed_euler_balance import infer as q22
from mmlu_r35q_discrete_polymer_molar_mass import infer as q23
from mmlu_r35q_double_hashing_probe import infer as q24
from mmlu_r35q_elastic_jet_normal_plate import infer as q25
from mmlu_r35q_elastic_sphere_hertz import infer as q26
from mmlu_r35q_electrostatic_coaxial_cylinder import infer as q27
from mmlu_r35q_equal_size_permutation import infer as q28
from mmlu_r35q_exact_clique_cover import infer as q29
from mmlu_r35q_fenwick_prefix_tree import infer as q30
from mmlu_r35q_finite_trim_winsor import infer as q31
from mmlu_r35q_flexible_budget_cost_variance import infer as q32
from mmlu_r35q_floating_block_layered_liquids import infer as q33
from mmlu_r35q_floyd_warshall_positive import infer as q34
from mmlu_r35q_fox_binary_polymer_glass import infer as q35
from mmlu_r35q_free_two_body_spring import infer as q36
from mmlu_r35q_froude_scale_similarity import infer as q37
from mmlu_r35q_generalized_matching_law import infer as q38
from mmlu_r35q_gram_volume import infer as q39
from mmlu_r35q_greedy_graph_coloring import infer as q40
from mmlu_r35q_haldane_kosambi_map import infer as q41
from mmlu_r35q_indirect_operating_cash_flows import infer as q42
from mmlu_r35q_inventory_itemwise_nrv import infer as q43
from mmlu_r35q_inverted_index_boolean import infer as q44
from mmlu_r35q_irt_three_parameter_item import infer as q45
from mmlu_r35q_isoelastic_monopoly_constant_cost import infer as q46
from mmlu_r35q_isotropic_brownian_displacement import infer as q47
from mmlu_r35q_labor_two_state_flows import infer as q48
from mmlu_r35q_law_total_covariance import infer as q49
from mmlu_r35q_legendre_recurrence import infer as q50
from mmlu_r35q_levins_patch_occupancy import infer as q51
from mmlu_r35q_lexicographic_next_permutation import infer as q52
from mmlu_r35q_light_dark_productivity import infer as q53
from mmlu_r35q_linear_island_biogeography import infer as q54
from mmlu_r35q_long_straight_fin import infer as q55
from mmlu_r35q_longest_palindrome_dp import infer as q56
from mmlu_r35q_massive_pulley_atwood import infer as q57
from mmlu_r35q_matrix_chain_parens import infer as q58
from mmlu_r35q_median_absolute_deviation import infer as q59
from mmlu_r35q_monod_chemostat_steady import infer as q60
from mmlu_r35q_multinomial_count_covariance import infer as q61
from mmlu_r35q_newman_category_assortativity import infer as q62
from mmlu_r35q_one_bottleneck_continuous_mix import infer as q63
from mmlu_r35q_optimal_bst_success_only import infer as q64
from mmlu_r35q_parallel_ac_admittance import infer as q65
from mmlu_r35q_parallel_emf_sources import infer as q66
from mmlu_r35q_parallel_first_order_reactions import infer as q67
from mmlu_r35q_partial_fraction_two_poles import infer as q68
from mmlu_r35q_photonic_event_yield import infer as q69
from mmlu_r35q_pianka_ecological_overlap import infer as q70
from mmlu_r35q_poisson_binomial_exact import infer as q71
from mmlu_r35q_polytropic_ideal_gas import infer as q72
from mmlu_r35q_prim_tree_order import infer as q73
from mmlu_r35q_quadratic_form_sylvester import infer as q74
from mmlu_r35q_ranked_ballot_borda_copeland import infer as q75
from mmlu_r35q_rc_step_with_initial_voltage import infer as q76
from mmlu_r35q_real_mobius_map import infer as q77
from mmlu_r35q_residual_income_capital_charge import infer as q78
from mmlu_r35q_retinal_photon_absorption_abstract import infer as q79
from mmlu_r35q_reversible_two_allele_mutation import infer as q80
from mmlu_r35q_richardson_two_grid import infer as q81
from mmlu_r35q_rolling_incline_energy import infer as q82
from mmlu_r35q_separate_chaining_hash import infer as q83
from mmlu_r35q_sherman_morrison import infer as q84
from mmlu_r35q_solow_square_root_steady import infer as q85
from mmlu_r35q_standard_reaction_thermochemistry import infer as q86
from mmlu_r35q_stop_wait_link_efficiency import infer as q87
from mmlu_r35q_strong_monovalent_mix import infer as q88
from mmlu_r35q_sudden_pipe_enlargement import infer as q89
from mmlu_r35q_synchronous_binary_cell_division import infer as q90
from mmlu_r35q_theil_residential_entropy_index import infer as q91
from mmlu_r35q_thermal_contact_interface import infer as q92
from mmlu_r35q_two_stage_dividend_value import infer as q93
from mmlu_r35q_unweighted_shortest_multiplicity import infer as q94
from mmlu_r35q_x_linked_hypothetical_allele import infer as q95
from mmlu_r35q_z_array_sequence import infer as q96
from mmlu_r35n_ctl_satisfaction import infer as n0
from mmlu_r35n_ctl_truth import infer as n1
from mmlu_r35n_dfa_cardinality import infer as n2
from mmlu_r35n_dfa_compare import infer as n3
from mmlu_r35n_dfa_word_count import infer as n4
from mmlu_r35n_election_approval import infer as n5
from mmlu_r35n_election_copeland import infer as n6
from mmlu_r35n_election_kemeny import infer as n7
from mmlu_r35n_election_pairwise_maximin import infer as n8
from mmlu_r35n_election_ranked_pairs import infer as n9
from mmlu_r35n_election_schulze import infer as n10
from mmlu_r35n_election_smith import infer as n11
from mmlu_r35n_epistemic_announcement import infer as n12
from mmlu_r35n_epistemic_truth import infer as n13
from mmlu_r35n_first_order_truth import infer as n14
from mmlu_r35n_first_order_witness import infer as n15
from mmlu_r35n_game_backward_induction import infer as n16
from mmlu_r35n_game_correlated_equilibrium import infer as n17
from mmlu_r35n_game_iterated_elimination import infer as n18
from mmlu_r35n_game_pareto import infer as n19
from mmlu_r35n_game_pure_nash import infer as n20
from mmlu_r35n_game_security import infer as n21
from mmlu_r35n_game_strict_dominance import infer as n22
from mmlu_r35n_game_welfare import infer as n23
from mmlu_r35n_goal_first import infer as n24
from mmlu_r35n_joint_covariance import infer as n25
from mmlu_r35n_joint_event import infer as n26
from mmlu_r35n_joint_expectation import infer as n27
from mmlu_r35n_joint_independence import infer as n28
from mmlu_r35n_joint_stochastic_dominance import infer as n29
from mmlu_r35n_joint_total_variance import infer as n30
from mmlu_r35n_joint_variance import infer as n31
from mmlu_r35n_modal_frame import infer as n32
from mmlu_r35n_modal_truth import infer as n33
from mmlu_r35n_modal_validity import infer as n34
from mmlu_r35n_model_comparison import infer as n35
from mmlu_r35n_model_compiler import infer as n36
from mmlu_r35n_model_inverse import infer as n37
from mmlu_r35n_model_ratio import infer as n38
from mmlu_r35n_model_sensitivity import infer as n39
from mmlu_r35n_model_sweep import infer as n40
from mmlu_r35n_model_weighted import infer as n41
from mmlu_r35n_relational_having import infer as n42
from mmlu_r35n_relational_outer_join import infer as n43
from mmlu_r35n_relational_rank import infer as n44
from mmlu_r35n_respective_fields import infer as n45
from mmlu_r35n_role_chain_constraints import infer as n46
from mmlu_r35n_role_chronology import infer as n47
from mmlu_r35n_role_common import infer as n48
from mmlu_r35n_role_count import infer as n49
from mmlu_r35n_role_ordered_subjects import infer as n50
from mmlu_r35n_role_same_different import infer as n51
from mmlu_r35n_role_shared_join import infer as n52
from mmlu_r35n_role_shortest_taxonomy import infer as n53
from mmlu_r35n_role_triple import infer as n54
from mmlu_r35n_temporal_occurrence import infer as n55
from mmlu_r35n_temporal_truth import infer as n56
from mmlu_r35n_transaction_count import infer as n57
from mmlu_r35n_transaction_view import infer as n58
_Q=(q0,q1,q2,q3,q4,q5,q6,q7,q8,q9,q10,q11,q12,q13,q14,q15,q16,q17,q18,q19,q20,q21,q22,q23,q24,q25,q26,q27,q28,q29,q30,q31,q32,q33,q34,q35,q36,q37,q38,q39,q40,q41,q42,q43,q44,q45,q46,q47,q48,q49,q50,q51,q52,q53,q54,q55,q56,q57,q58,q59,q60,q61,q62,q63,q64,q65,q66,q67,q68,q69,q70,q71,q72,q73,q74,q75,q76,q77,q78,q79,q80,q81,q82,q83,q84,q85,q86,q87,q88,q89,q90,q91,q92,q93,q94,q95,q96,)
_N=(n0,n1,n2,n3,n4,n5,n6,n7,n8,n9,n10,n11,n12,n13,n14,n15,n16,n17,n18,n19,n20,n21,n22,n23,n24,n25,n26,n27,n28,n29,n30,n31,n32,n33,n34,n35,n36,n37,n38,n39,n40,n41,n42,n43,n44,n45,n46,n47,n48,n49,n50,n51,n52,n53,n54,n55,n56,n57,n58,)
_N_NUMERIC=(n0,n2,n3,n4,n5,n6,n7,n8,n9,n10,n11,n12,n15,n16,n17,n18,n19,n20,n21,n22,n23,n24,n25,n26,n27,n28,n29,n30,n31,n34,n35,n36,n37,n38,n39,n40,n41,n42,n43,n44,n45,n49,n55,n57,)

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
    if not matches:return infer_r36(question,choices,numeric_only=numeric_only)
    if len({p[0] for p in matches})!=1:return None
    return matches[0]
