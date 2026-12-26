# SPDX-License-Identifier: Apache-2.0
"""Additional independent capabilities after all established proof families."""
import re
from mmlu_r31_registry import infer as infer_r31
from mmlu_r30_graphs import GRAPH_READERS
from mmlu_r30q_apportionment import infer as q0
from mmlu_r30q_bayesian_posteriors import infer as q1
from mmlu_r30q_bond_duration import infer as q2
from mmlu_r30q_cash_conversion import infer as q3
from mmlu_r30q_chemical_kinetics import infer as q4
from mmlu_r30q_circuit_filters import infer as q5
from mmlu_r30q_coding_lattice import infer as q6
from mmlu_r30q_demography import infer as q7
from mmlu_r30q_diffusion_transport import infer as q8
from mmlu_r30q_ecology_indices import infer as q9
from mmlu_r30q_financial_index import infer as q10
from mmlu_r30q_force_structures import infer as q11
from mmlu_r30q_geometry_geodesy import infer as q12
from mmlu_r30q_grammar_algorithms import infer as q13
from mmlu_r30q_hash_memory import infer as q14
from mmlu_r30q_heat_exchanger import infer as q15
from mmlu_r30q_hydraulics import infer as q16
from mmlu_r30q_interpolation import infer as q17
from mmlu_r30q_inventory_valuation import infer as q18
from mmlu_r30q_item_analysis import infer as q19
from mmlu_r30q_meta_analysis import infer as q20
from mmlu_r30q_network_flow import infer as q21
from mmlu_r30q_physiology_measures import infer as q22
from mmlu_r30q_project_network import infer as q23
from mmlu_r30q_psychometrics import infer as q24
from mmlu_r30q_quality_process import infer as q25
from mmlu_r30q_recursions import infer as q26
from mmlu_r30q_sampling_audit import infer as q27
from mmlu_r30q_stress_tensor import infer as q28
from mmlu_r30q_tax_trade import infer as q29
from mmlu_r30n_analogy import infer as n0
from mmlu_r30n_assertion import infer as n1
from mmlu_r30n_calendar import infer as n2
from mmlu_r30n_description import infer as n3
from mmlu_r30n_equivalence import infer as n4
from mmlu_r30n_group_csp import infer as n5
from mmlu_r30n_horn import infer as n6
from mmlu_r30n_join import infer as n7
from mmlu_r30n_logic_class import infer as n8
from mmlu_r30n_passage import infer as n9
from mmlu_r30n_relation import infer as n10
from mmlu_r30n_relational_closure import infer as n11
from mmlu_r30n_semantic_rewrite import infer as n12
from mmlu_r30n_signed_causal import infer as n13
from mmlu_r30n_spatial import infer as n14
from mmlu_r30n_table import infer as n15
from mmlu_r30n_taxonomy import infer as n16
from mmlu_r30n_temporal import infer as n17
from mmlu_r30n_voice import infer as n18
_Q=(q0,q1,q2,q3,q4,q5,q6,q7,q8,q9,q10,q11,q12,q13,q14,q15,q16,q17,q18,q19,q20,q21,q22,q23,q24,q25,q26,q27,q28,q29,)
_N=(n0,n1,n2,n3,n4,n5,n6,n7,n8,n9,n10,n11,n12,n13,n14,n15,n16,n17,n18,)
_N_NUMERIC=(n2,n14,n15,n17,)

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
    if not matches:return infer_r31(question,choices,numeric_only=numeric_only)
    if len({p[0] for p in matches})!=1:return None
    return matches[0]
