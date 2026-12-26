# SPDX-License-Identifier: Apache-2.0
"""Additional independent capabilities after all established proof families."""
import re
from mmlu_r32_registry import infer as infer_r32
from mmlu_r31_graphs import GRAPH_READERS
from mmlu_r31q_acoustic_field import infer as q0
from mmlu_r31q_assignment_matching import infer as q1
from mmlu_r31q_bloom_filter import infer as q2
from mmlu_r31q_contingency_effect import infer as q3
from mmlu_r31q_crystal_composite import infer as q4
from mmlu_r31q_dag_structure import infer as q5
from mmlu_r31q_depreciation_schedule import infer as q6
from mmlu_r31q_elastic_failure import infer as q7
from mmlu_r31q_electrochem_ideal import infer as q8
from mmlu_r31q_electrostatic_layers import infer as q9
from mmlu_r31q_enzyme_inhibition import infer as q10
from mmlu_r31q_equilibrium_species import infer as q11
from mmlu_r31q_externality import infer as q12
from mmlu_r31q_financial_decomposition import infer as q13
from mmlu_r31q_health_standardization import infer as q14
from mmlu_r31q_hydrological_budget import infer as q15
from mmlu_r31q_ideal_cycles import infer as q16
from mmlu_r31q_income_distribution import infer as q17
from mmlu_r31q_iterative_linear import infer as q18
from mmlu_r31q_magnetic_circuit import infer as q19
from mmlu_r31q_market_concentration import infer as q20
from mmlu_r31q_optical_system import infer as q21
from mmlu_r31q_option_pricing import infer as q22
from mmlu_r31q_orbit_counting import infer as q23
from mmlu_r31q_orthogonal_basis import infer as q24
from mmlu_r31q_permutation_group import infer as q25
from mmlu_r31q_polynomial_euclid import infer as q26
from mmlu_r31q_population_age import infer as q27
from mmlu_r31q_probability_bounds import infer as q28
from mmlu_r31q_psychophysical_scaling import infer as q29
from mmlu_r31q_queueing_multiserver import infer as q30
from mmlu_r31q_random_walk import infer as q31
from mmlu_r31q_rotation_energy import infer as q32
from mmlu_r31q_sequence_alignment import infer as q33
from mmlu_r31q_signal_detection import infer as q34
from mmlu_r31q_spacetime import infer as q35
from mmlu_r31q_spanning_graph import infer as q36
from mmlu_r31q_statistical_resampling import infer as q37
from mmlu_r31q_survival import infer as q38
from mmlu_r31q_thermal_radiation import infer as q39
from mmlu_r31q_time_series import infer as q40
from mmlu_r31n_categorical_models import infer as n0
from mmlu_r31n_claim_list import infer as n1
from mmlu_r31n_comparison_facts import infer as n2
from mmlu_r31n_conversion import infer as n3
from mmlu_r31n_history_intervals import infer as n4
from mmlu_r31n_joint_ontology import infer as n5
from mmlu_r31n_logic_countermodels import infer as n6
from mmlu_r31n_logic_equations import infer as n7
from mmlu_r31n_logic_valuation import infer as n8
from mmlu_r31n_number_words import infer as n9
from mmlu_r31n_quant_compiler import infer as n10
from mmlu_r31n_role_conjunction import infer as n11
from mmlu_r31n_role_pairs import infer as n12
from mmlu_r31n_role_queries import infer as n13
from mmlu_r31n_scoped_claim import infer as n14
from mmlu_r31n_shared_roles import infer as n15
from mmlu_r31n_taxonomy_pairs import infer as n16
from mmlu_r31n_vignette_frames import infer as n17
_Q=(q0,q1,q2,q3,q4,q5,q6,q7,q8,q9,q10,q11,q12,q13,q14,q15,q16,q17,q18,q19,q20,q21,q22,q23,q24,q25,q26,q27,q28,q29,q30,q31,q32,q33,q34,q35,q36,q37,q38,q39,q40,)
_N=(n0,n1,n2,n3,n4,n5,n6,n7,n8,n9,n10,n11,n12,n13,n14,n15,n16,n17,)
_N_NUMERIC=(n3,n4,n7,n8,n9,n10,)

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
    if not matches:return infer_r32(question,choices,numeric_only=numeric_only)
    if len({p[0] for p in matches})!=1:return None
    return matches[0]
