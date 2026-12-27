# SPDX-License-Identifier: Apache-2.0
"""R37 independent capability registration after all established proof families."""
import re
from mmlu_r38_registry import infer as infer_r38
from mmlu_r37_graph_router import selected_graph_readers
from mmlu_r37n_numeric_guard import safe_numeric_text
from mmlu_r37q_abstract_epidemic_serial_generation import infer as q0
from mmlu_r37q_abstract_market_double_auction import infer as q1
from mmlu_r37q_abstract_two_stage_survival_reproduction import infer as q2
from mmlu_r37q_acid_base_diprotic_titration_stoich import infer as q3
from mmlu_r37q_asymmetric_parental_gamete_genotypes import infer as q4
from mmlu_r37q_autosomal_recessive_carrier_posterior import infer as q5
from mmlu_r37q_bernoulli_sum_exact_covariance import infer as q6
from mmlu_r37q_binary_category_specific_rater_agreement import infer as q7
from mmlu_r37q_binary_classifier_rank_auc import infer as q8
from mmlu_r37q_binomial_wald_plug_in_variance import infer as q9
from mmlu_r37q_bounded_linear_scoring_decision_threshold import infer as q10
from mmlu_r37q_campaign_weighted_funnel_metrics import infer as q11
from mmlu_r37q_cantilever_triangular_tip_zero_load import infer as q12
from mmlu_r37q_charged_particle_crossed_field_selector import infer as q13
from mmlu_r37q_closed_multiple_recapture_schnabel import infer as q14
from mmlu_r37q_coherent_dual_wave_phasor import infer as q15
from mmlu_r37q_community_bray_curtis_abundance import infer as q16
from mmlu_r37q_composite_series_spring_axial import infer as q17
from mmlu_r37q_conditional_enzyme_active_fraction import infer as q18
from mmlu_r37q_constant_acceleration_two_phase_motion import infer as q19
from mmlu_r37q_cost_volume_profit_target_income import infer as q20
from mmlu_r37q_counterflow_heat_exchanger_sensible_balance import infer as q21
from mmlu_r37q_discounted_benefit_cost_ratio import infer as q22
from mmlu_r37q_discrete_uniform_order_statistic import infer as q23
from mmlu_r37q_divisional_roi_residual_increment import infer as q24
from mmlu_r37q_edit_distance_transposition_osa import infer as q25
from mmlu_r37q_elastic_axial_temperature_restraint import infer as q26
from mmlu_r37q_entropy_exact_power_two import infer as q27
from mmlu_r37q_finite_directed_warshall_closure import infer as q28
from mmlu_r37q_first_fit_bin_packing import infer as q29
from mmlu_r37q_first_order_spatial_attenuation_discrete_layers import infer as q30
from mmlu_r37q_fiscal_open_market_money_multiplier import infer as q31
from mmlu_r37q_fixed_priority_nonpreemptive_scheduling import infer as q32
from mmlu_r37q_fluid_bernoulli_two_sections import infer as q33
from mmlu_r37q_food_chain_trophic_transfer import infer as q34
from mmlu_r37q_gale_ryser_bigraph_degrees import infer as q35
from mmlu_r37q_gas_effusion_mass_ratio import infer as q36
from mmlu_r37q_heterogeneous_measurement_inverse_error_combination import infer as q37
from mmlu_r37q_hypergeometric_distribution_full import infer as q38
from mmlu_r37q_hypothetical_contract_volume_tier_royalty import infer as q39
from mmlu_r37q_hypothetical_damages_fault_cap import infer as q40
from mmlu_r37q_hypothetical_paired_screening_metrics import infer as q41
from mmlu_r37q_hypothetical_person_year_strata_standardization import infer as q42
from mmlu_r37q_ideal_boost_converter_ccm import infer as q43
from mmlu_r37q_ideal_gas_mixing_partial_pressure import infer as q44
from mmlu_r37q_ideal_vapor_pressure_raoult_multicomponent import infer as q45
from mmlu_r37q_ideal_wheatstone_bridge_null import infer as q46
from mmlu_r37q_inclined_plane_kinetic_friction import infer as q47
from mmlu_r37q_inventory_lifo_perpetual_stack import infer as q48
from mmlu_r37q_inverse_variance_fixed_effect import infer as q49
from mmlu_r37q_life_table_cumulative_cohort_survival import infer as q50
from mmlu_r37q_linear_age_structured_fecundity import infer as q51
from mmlu_r37q_linear_homogeneous_recurrence_trace import infer as q52
from mmlu_r37q_mass_percent_combustion_elemental import infer as q53
from mmlu_r37q_mechanical_impulse_rectangular_pulse import infer as q54
from mmlu_r37q_midpoint_arc_price_elasticity import infer as q55
from mmlu_r37q_minimum_reliability_target_correlation import infer as q56
from mmlu_r37q_mru_cache_replacement import infer as q57
from mmlu_r37q_next_fit_bin_packing import infer as q58
from mmlu_r37q_oxygen_transport_abstract_binding_capacity import infer as q59
from mmlu_r37q_paired_concordance_coefficients import infer as q60
from mmlu_r37q_paired_experimental_counterbalance_means import infer as q61
from mmlu_r37q_parallel_springs_preload import infer as q62
from mmlu_r37q_photoelectric_stopping_energy import infer as q63
from mmlu_r37q_piecewise_linear_consumer_surplus import infer as q64
from mmlu_r37q_polymer_repeat_group_atom_economy import infer as q65
from mmlu_r37q_polynomial_synthetic_division import infer as q66
from mmlu_r37q_population_migration_transition_rates import infer as q67
from mmlu_r37q_rc_capacitive_voltage_divider import infer as q68
from mmlu_r37q_rc_parallel_conductive_decay import infer as q69
from mmlu_r37q_real_effective_tax_wedge import infer as q70
from mmlu_r37q_rectangular_beam_three_point_flexure import infer as q71
from mmlu_r37q_refracting_planar_interface_normal_ray import infer as q72
from mmlu_r37q_residue_system_affine_orbit import infer as q73
from mmlu_r37q_retail_markdown_margin import infer as q74
from mmlu_r37q_rref_augmented_system import infer as q75
from mmlu_r37q_series_duct_minor_major_loss import infer as q76
from mmlu_r37q_shortest_job_nonpreemptive_release import infer as q77
from mmlu_r37q_single_stage_equilibrium_distribution import infer as q78
from mmlu_r37q_social_rank_mobility_distance import infer as q79
from mmlu_r37q_solid_mixing_adiabatic_equilibrium import infer as q80
from mmlu_r37q_species_pair_finite_sampling_diversity import infer as q81
from mmlu_r37q_specific_subsidy_linear_competitive_market import infer as q82
from mmlu_r37q_staged_batch_solution_dilution import infer as q83
from mmlu_r37q_stagnant_gas_ideal_mixture_energy import infer as q84
from mmlu_r37q_successive_overrelaxation_single_sweep import infer as q85
from mmlu_r37q_symmetric_price_volume_change_decomposition import infer as q86
from mmlu_r37q_thin_walled_torsion_closed_cell import infer as q87
from mmlu_r37q_transistor_emitter_dc_bias import infer as q88
from mmlu_r37q_two_observation_revealed_preference import infer as q89
from mmlu_r37q_two_reservoir_carnot_refrigerator import infer as q90
from mmlu_r37q_van_t_hoff_osmotic_pressure_ideal import infer as q91
from mmlu_r37q_vandermonde_moment_quadrature import infer as q92
from mmlu_r37q_weighted_average_capital_cost_tax_shield import infer as q93
from mmlu_r37q_weighted_directed_path_counts import infer as q94
from mmlu_r37q_weighted_median_quantile_cdf import infer as q95
from mmlu_r37n_argument_acceptance import infer as n0
from mmlu_r37n_argument_count import infer as n1
from mmlu_r37n_argument_defense import infer as n2
from mmlu_r37n_argument_extension import infer as n3
from mmlu_r37n_argument_label import infer as n4
from mmlu_r37n_argument_maximum import infer as n5
from mmlu_r37n_claim_list import infer as n6
from mmlu_r37n_claim_list_legacy import infer as n7
from mmlu_r37n_concept_closure import infer as n8
from mmlu_r37n_concept_confidence import infer as n9
from mmlu_r37n_concept_count import infer as n10
from mmlu_r37n_concept_extent import infer as n11
from mmlu_r37n_concept_feature_and_role import infer as n12
from mmlu_r37n_concept_implication import infer as n13
from mmlu_r37n_concept_intent import infer as n14
from mmlu_r37n_concept_join import infer as n15
from mmlu_r37n_concept_meet import infer as n16
from mmlu_r37n_concept_support_rate import infer as n17
from mmlu_r37n_datalog_count import infer as n18
from mmlu_r37n_datalog_entailment import infer as n19
from mmlu_r37n_datalog_essential_fact import infer as n20
from mmlu_r37n_datalog_join_count import infer as n21
from mmlu_r37n_datalog_new_count import infer as n22
from mmlu_r37n_datalog_projection import infer as n23
from mmlu_r37n_datalog_round import infer as n24
from mmlu_r37n_definition_pair import infer as n25
from mmlu_r37n_description import infer as n26
from mmlu_r37n_entity_role_pairs import infer as n27
from mmlu_r37n_evidence_belief import infer as n28
from mmlu_r37n_evidence_combined_belief import infer as n29
from mmlu_r37n_evidence_combined_mass import infer as n30
from mmlu_r37n_evidence_combined_plausibility import infer as n31
from mmlu_r37n_evidence_conflict import infer as n32
from mmlu_r37n_evidence_ignorance import infer as n33
from mmlu_r37n_evidence_pignistic import infer as n34
from mmlu_r37n_evidence_plausibility import infer as n35
from mmlu_r37n_factorial_grand_mean import infer as n36
from mmlu_r37n_factorial_interaction import infer as n37
from mmlu_r37n_factorial_main_effect import infer as n38
from mmlu_r37n_factorial_marginal import infer as n39
from mmlu_r37n_factorial_model_prediction import infer as n40
from mmlu_r37n_factorial_simple_effect import infer as n41
from mmlu_r37n_factorial_sum_squares import infer as n42
from mmlu_r37n_fuzzy_alpha_cut import infer as n43
from mmlu_r37n_fuzzy_cardinality import infer as n44
from mmlu_r37n_fuzzy_complement import infer as n45
from mmlu_r37n_fuzzy_intersection import infer as n46
from mmlu_r37n_fuzzy_similarity import infer as n47
from mmlu_r37n_fuzzy_subset import infer as n48
from mmlu_r37n_fuzzy_union import infer as n49
from mmlu_r37n_goal_first import infer as n50
from mmlu_r37n_model_comparison import infer as n51
from mmlu_r37n_model_compiler import infer as n52
from mmlu_r37n_model_context_question import infer as n53
from mmlu_r37n_model_context_tail import infer as n54
from mmlu_r37n_model_counterfactual import infer as n55
from mmlu_r37n_model_counterfactual_direction import infer as n56
from mmlu_r37n_model_goal_change import infer as n57
from mmlu_r37n_model_inverse import infer as n58
from mmlu_r37n_model_missing_field import infer as n59
from mmlu_r37n_model_multi_output import infer as n60
from mmlu_r37n_model_pipeline import infer as n61
from mmlu_r37n_model_ratio import infer as n62
from mmlu_r37n_model_relative_input import infer as n63
from mmlu_r37n_model_scenario_rank import infer as n64
from mmlu_r37n_model_sectioned import infer as n65
from mmlu_r37n_model_sensitivity import infer as n66
from mmlu_r37n_model_sweep import infer as n67
from mmlu_r37n_model_target_prefix import infer as n68
from mmlu_r37n_model_weighted import infer as n69
from mmlu_r37n_nested_roles import infer as n70
from mmlu_r37n_ontology_filter import infer as n71
from mmlu_r37n_petri_conservation import infer as n72
from mmlu_r37n_petri_deadlock import infer as n73
from mmlu_r37n_petri_distance import infer as n74
from mmlu_r37n_petri_enabled import infer as n75
from mmlu_r37n_petri_execution import infer as n76
from mmlu_r37n_petri_liveness import infer as n77
from mmlu_r37n_petri_marking_count import infer as n78
from mmlu_r37n_petri_reachability import infer as n79
from mmlu_r37n_petri_reversible import infer as n80
from mmlu_r37n_relation import infer as n81
from mmlu_r37n_respective_fields import infer as n82
from mmlu_r37n_role_analogy import infer as n83
from mmlu_r37n_role_chain_constraints import infer as n84
from mmlu_r37n_role_chronology import infer as n85
from mmlu_r37n_role_common import infer as n86
from mmlu_r37n_role_constraint import infer as n87
from mmlu_r37n_role_count import infer as n88
from mmlu_r37n_role_join_inverse import infer as n89
from mmlu_r37n_role_ordered_subjects import infer as n90
from mmlu_r37n_role_pairs import infer as n91
from mmlu_r37n_role_paths import infer as n92
from mmlu_r37n_role_queries import infer as n93
from mmlu_r37n_role_same_different import infer as n94
from mmlu_r37n_role_shared_join import infer as n95
from mmlu_r37n_role_shortest_taxonomy import infer as n96
from mmlu_r37n_role_triple import infer as n97
from mmlu_r37n_rough_accuracy import infer as n98
from mmlu_r37n_rough_boundary import infer as n99
from mmlu_r37n_rough_definable import infer as n100
from mmlu_r37n_rough_lower import infer as n101
from mmlu_r37n_rough_membership import infer as n102
from mmlu_r37n_rough_negative import infer as n103
from mmlu_r37n_rough_upper import infer as n104
from mmlu_r37n_scoped_claim import infer as n105
from mmlu_r37n_scoped_truth import infer as n106
from mmlu_r37n_semantic_distinction import infer as n107
from mmlu_r37n_semantic_phrase import infer as n108
from mmlu_r37n_semantic_query import infer as n109
from mmlu_r37n_semantic_role_intersection import infer as n110
from mmlu_r37n_taxonomy import infer as n111
from mmlu_r37n_taxonomy_lca import infer as n112
from mmlu_r37n_taxonomy_pairs import infer as n113
_Q=(q0,q1,q2,q3,q4,q5,q6,q7,q8,q9,q10,q11,q12,q13,q14,q15,q16,q17,q18,q19,q20,q21,q22,q23,q24,q25,q26,q27,q28,q29,q30,q31,q32,q33,q34,q35,q36,q37,q38,q39,q40,q41,q42,q43,q44,q45,q46,q47,q48,q49,q50,q51,q52,q53,q54,q55,q56,q57,q58,q59,q60,q61,q62,q63,q64,q65,q66,q67,q68,q69,q70,q71,q72,q73,q74,q75,q76,q77,q78,q79,q80,q81,q82,q83,q84,q85,q86,q87,q88,q89,q90,q91,q92,q93,q94,q95,)
_N=(n0,n1,n2,n3,n4,n5,n6,n7,n8,n9,n10,n11,n12,n13,n14,n15,n16,n17,n18,n19,n20,n21,n22,n23,n24,n25,n26,n27,n28,n29,n30,n31,n32,n33,n34,n35,n36,n37,n38,n39,n40,n41,n42,n43,n44,n45,n46,n47,n48,n49,n50,n51,n52,n53,n54,n55,n56,n57,n58,n59,n60,n61,n62,n63,n64,n65,n66,n67,n68,n69,n70,n71,n72,n73,n74,n75,n76,n77,n78,n79,n80,n81,n82,n83,n84,n85,n86,n87,n88,n89,n90,n91,n92,n93,n94,n95,n96,n97,n98,n99,n100,n101,n102,n103,n104,n105,n106,n107,n108,n109,n110,n111,n112,n113,)
_N_NUMERIC=(n0,n1,n2,n3,n4,n5,n8,n9,n10,n11,n12,n13,n14,n15,n16,n17,n18,n19,n20,n21,n22,n23,n24,n28,n29,n30,n31,n32,n33,n34,n35,n36,n37,n38,n39,n40,n41,n42,n43,n44,n45,n46,n47,n48,n49,n50,n51,n52,n53,n54,n55,n56,n57,n58,n59,n60,n61,n62,n63,n64,n65,n66,n67,n68,n69,n72,n73,n74,n75,n76,n77,n78,n79,n80,n82,n88,n96,n98,n99,n100,n101,n102,n103,n104,)

def infer(question,choices,*,numeric_only=False):
    if not safe_numeric_text(question,choices):return None
    readers=(*_Q,*_N_NUMERIC) if numeric_only else (*_Q,*selected_graph_readers(question,choices),*_N)
    matches=[]
    for reader in readers:
        try:p=reader(question,choices)
        except (ArithmeticError,ValueError,TypeError,IndexError,KeyError,re.error):
            continue
        if p is not None:
            if len(p)!=4 or type(p[0]) is not int or not 0<=p[0]<len(choices):return None
            matches.append(p)
    if not matches:return infer_r38(question,choices,numeric_only=numeric_only)
    if len({p[0] for p in matches})!=1:return None
    return matches[0]
