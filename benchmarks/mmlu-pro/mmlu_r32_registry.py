# SPDX-License-Identifier: Apache-2.0
"""Additional independent capabilities after all established proof families."""
import re
from mmlu_r33_registry import infer as infer_r33
from mmlu_r32_graphs import GRAPH_READERS
from mmlu_r32q_absorbing_state_chain import infer as q0
from mmlu_r32q_anova_sums import infer as q1
from mmlu_r32q_associative_learning import infer as q2
from mmlu_r32q_atmosphere_scale_height import infer as q3
from mmlu_r32q_biaxial_membrane import infer as q4
from mmlu_r32q_binary_orbit import infer as q5
from mmlu_r32q_carrier_equilibrium import infer as q6
from mmlu_r32q_centrifugal_similarity import infer as q7
from mmlu_r32q_chromatography_metrics import infer as q8
from mmlu_r32q_compressible_stagnation import infer as q9
from mmlu_r32q_consolidated_inventory import infer as q10
from mmlu_r32q_continued_fraction import infer as q11
from mmlu_r32q_coverage_probability import infer as q12
from mmlu_r32q_diprotic_distribution import infer as q13
from mmlu_r32q_distributed_beam import infer as q14
from mmlu_r32q_ecological_recapture import infer as q15
from mmlu_r32q_election_disproportionality import infer as q16
from mmlu_r32q_finite_dfa_minimization import infer as q17
from mmlu_r32q_gaussian_mixture_moments import infer as q18
from mmlu_r32q_generalizability_study import infer as q19
from mmlu_r32q_genetic_variance import infer as q20
from mmlu_r32q_graph_cut_structure import infer as q21
from mmlu_r32q_group_classification_metrics import infer as q22
from mmlu_r32q_ideal_colligative import infer as q23
from mmlu_r32q_induction_power import infer as q24
from mmlu_r32q_insurance_loss_layer import infer as q25
from mmlu_r32q_integer_partitions import infer as q26
from mmlu_r32q_interindustry_balance import infer as q27
from mmlu_r32q_isostatic_column import infer as q28
from mmlu_r32q_linkage_disequilibrium import infer as q29
from mmlu_r32q_loaded_electrical_bridge import infer as q30
from mmlu_r32q_logistic_odds import infer as q31
from mmlu_r32q_material_mix_yield import infer as q32
from mmlu_r32q_mechanical_isolation import infer as q33
from mmlu_r32q_minimum_variance_hedge import infer as q34
from mmlu_r32q_multivariate_normal import infer as q35
from mmlu_r32q_option_strategy import infer as q36
from mmlu_r32q_paired_measurements import infer as q37
from mmlu_r32q_partition_equilibrium import infer as q38
from mmlu_r32q_prufer_tree import infer as q39
from mmlu_r32q_rater_kappa_multirater import infer as q40
from mmlu_r32q_reaction_extents import infer as q41
from mmlu_r32q_regression_tree_split import infer as q42
from mmlu_r32q_relative_value_allocation import infer as q43
from mmlu_r32q_restricted_dice import infer as q44
from mmlu_r32q_return_attribution import infer as q45
from mmlu_r32q_social_mobility import infer as q46
from mmlu_r32q_stellar_photometry import infer as q47
from mmlu_r32q_strong_components import infer as q48
from mmlu_r32q_thermal_layers import infer as q49
from mmlu_r32n_argument_forms import infer as n0
from mmlu_r32n_bijection_models import infer as n1
from mmlu_r32n_boolean_count import infer as n2
from mmlu_r32n_boolean_forms import infer as n3
from mmlu_r32n_exact_named_subject import infer as n4
from mmlu_r32n_finite_quantifiers import infer as n5
from mmlu_r32n_finite_relation import infer as n6
from mmlu_r32n_finite_sets import infer as n7
from mmlu_r32n_model_compiler import infer as n8
from mmlu_r32n_model_goal_first import infer as n9
from mmlu_r32n_model_respectively import infer as n10
from mmlu_r32n_natural_entailment import infer as n11
from mmlu_r32n_natural_equivalence import infer as n12
from mmlu_r32n_necessary_sufficient import infer as n13
from mmlu_r32n_ontology_filter import infer as n14
from mmlu_r32n_order_models import infer as n15
from mmlu_r32n_role_analogy import infer as n16
from mmlu_r32n_role_join_inverse import infer as n17
from mmlu_r32n_role_paths import infer as n18
from mmlu_r32n_role_queries import infer as n19
from mmlu_r32n_role_values_pair import infer as n20
from mmlu_r32n_rounding import infer as n21
from mmlu_r32n_scoped_truth import infer as n22
from mmlu_r32n_set_relations import infer as n23
from mmlu_r32n_taxonomy_lca import infer as n24
from mmlu_r32n_temperature_scale import infer as n25
from mmlu_r32n_temporal_comparisons import infer as n26
from mmlu_r32n_unit_comparisons import infer as n27
_Q=(q0,q1,q2,q3,q4,q5,q6,q7,q8,q9,q10,q11,q12,q13,q14,q15,q16,q17,q18,q19,q20,q21,q22,q23,q24,q25,q26,q27,q28,q29,q30,q31,q32,q33,q34,q35,q36,q37,q38,q39,q40,q41,q42,q43,q44,q45,q46,q47,q48,q49,)
_N=(n0,n1,n2,n3,n4,n5,n6,n7,n8,n9,n10,n11,n12,n13,n14,n15,n16,n17,n18,n19,n20,n21,n22,n23,n24,n25,n26,n27,)
_N_NUMERIC=(n1,n2,n6,n7,n8,n9,n10,n15,n21,n25,n26,n27,)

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
    if not matches:return infer_r33(question,choices,numeric_only=numeric_only)
    if len({p[0] for p in matches})!=1:return None
    return matches[0]
