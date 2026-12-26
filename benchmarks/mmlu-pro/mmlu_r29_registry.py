# SPDX-License-Identifier: Apache-2.0
"""MMLU-r29 proof registry; the earlier proven paths retain priority."""
import re
from mmlu_r30_registry import infer as infer_r30
from mmlu_numerical_methods import infer as established_numerical_methods
from mmlu_process_models import infer as established_process_models
from mmlu_portfolio_models import infer as established_portfolio_models
from mmlu_inferential_models import infer as established_inferential_models
from mmlu_os_algorithms import infer as established_os_algorithms
from mmlu_operational_models import infer as established_operational_models
from mmlu_optimization import infer as established_optimization
from mmlu_constraint_models import infer as established_constraint_models
from mmlu_computer_architecture import infer as established_computer_architecture
from mmlu_statement_models import infer as established_statement_models
from mmlu_macro_equilibrium import infer as established_macro_equilibrium
from mmlu_epidemiology_models import infer as established_epidemiology_models
from mmlu_decision_models import infer as established_decision_models
from mmlu_quantified_reasoning import infer as established_quantified_reasoning
from mmlu_condition_entailment import infer as established_condition_entailment
from mmlu_weighted_graph_paths import infer as weighted_graph_paths
from mmlu_formal_automata import infer as formal_automata
from mmlu_modular_arithmetic import infer as modular_arithmetic
from mmlu_linear_algebra_models import infer as linear_algebra_models
from mmlu_error_correcting_codes import infer as error_correcting_codes
from mmlu_huffman_coding import infer as huffman_coding
from mmlu_sampling_distribution_models import infer as sampling_distribution_models
from mmlu_actuarial_models import infer as actuarial_models
from mmlu_signal_transforms import infer as signal_transforms
from mmlu_control_system_models import infer as control_system_models
from mmlu_relational_query_models import infer as relational_query_models
from mmlu_network_protocol_calculations import infer as network_protocol_calculations
from mmlu_statistical_diagnostics import infer as statistical_diagnostics
from mmlu_dynamic_programming_models import infer as dynamic_programming_models
from mmlu_capital_budget_models import infer as capital_budget_models
from mmlu_joint_distribution_models import infer as joint_distribution_models
from mmlu_fault_tree_models import infer as fault_tree_models
from mmlu_piecewise_rate_models import infer as piecewise_rate_models
from mmlu_world_history_knowledge import infer as world_history_knowledge
from mmlu_literary_knowledge import infer as literary_knowledge
from mmlu_art_knowledge import infer as art_knowledge
from mmlu_geographical_knowledge import infer as geographical_knowledge
from mmlu_religious_knowledge import infer as religious_knowledge
from mmlu_language_structure_knowledge import infer as language_structure_knowledge
from mmlu_international_law_knowledge import infer as international_law_knowledge
from mmlu_anatomy_structures import infer as anatomy_structures
from mmlu_cardiorespiratory_physiology import infer as cardiorespiratory_physiology
from mmlu_endocrine_renal_physiology import infer as endocrine_renal_physiology
from mmlu_neural_sensory_systems import infer as neural_sensory_systems
from mmlu_immunology_blood_concepts import infer as immunology_blood_concepts
from mmlu_metabolic_biochemistry import infer as metabolic_biochemistry
from mmlu_molecular_inheritance_concepts import infer as molecular_inheritance_concepts
from mmlu_plant_structure_physiology import infer as plant_structure_physiology
from mmlu_ecological_population_concepts import infer as ecological_population_concepts
from mmlu_geological_mineral_concepts import infer as geological_mineral_concepts
from mmlu_materials_mechanical_concepts import infer as materials_mechanical_concepts
from mmlu_organic_analytical_concepts import infer as organic_analytical_concepts
from mmlu_narrative_solver import infer as narrative_solver
from mmlu_linear_story import infer as linear_story
from mmlu_prose_quantifiers import infer as prose_quantifiers
from mmlu_prose_conditionals import infer as prose_conditionals
from mmlu_natural_concepts import infer as natural_concepts
from mmlu_typed_statements import infer as typed_statements

from mmlu_philosophical_traditions_knowledge import infer as philosophical_traditions_knowledge
from mmlu_social_anthropological_knowledge import infer as social_anthropological_knowledge
from mmlu_political_economy_knowledge import infer as political_economy_knowledge

from mmlu_interval_relations import infer as interval_relations
from mmlu_prose_comparison import infer as prose_comparison

from mmlu_nutrition_digestive_concepts import infer as nutrition_digestive_concepts
from mmlu_pharmacological_principles import infer as pharmacological_principles
from mmlu_control_instrumentation_concepts import infer as control_instrumentation_concepts
from mmlu_astronomical_cosmology_concepts import infer as astronomical_cosmology_concepts

_ESTABLISHED=(
    established_numerical_methods,
    established_process_models,
    established_portfolio_models,
    established_inferential_models,
    established_os_algorithms,
    established_operational_models,
    established_optimization,
    established_constraint_models,
    established_computer_architecture,
    established_statement_models,
    established_macro_equilibrium,
    established_epidemiology_models,
    established_decision_models,
    established_quantified_reasoning,
    established_condition_entailment,
)
_NUMERIC=(
    interval_relations,
    weighted_graph_paths,
    formal_automata,
    modular_arithmetic,
    linear_algebra_models,
    error_correcting_codes,
    huffman_coding,
    sampling_distribution_models,
    actuarial_models,
    signal_transforms,
    control_system_models,
    relational_query_models,
    network_protocol_calculations,
    statistical_diagnostics,
    dynamic_programming_models,
    capital_budget_models,
    joint_distribution_models,
    fault_tree_models,
    piecewise_rate_models,
    narrative_solver,
    linear_story,
)
_CONCEPTUAL=(
    nutrition_digestive_concepts,
    pharmacological_principles,
    control_instrumentation_concepts,
    astronomical_cosmology_concepts,
    prose_comparison,
    philosophical_traditions_knowledge,
    social_anthropological_knowledge,
    political_economy_knowledge,
    world_history_knowledge,
    literary_knowledge,
    art_knowledge,
    geographical_knowledge,
    religious_knowledge,
    language_structure_knowledge,
    international_law_knowledge,
    anatomy_structures,
    cardiorespiratory_physiology,
    endocrine_renal_physiology,
    neural_sensory_systems,
    immunology_blood_concepts,
    metabolic_biochemistry,
    molecular_inheritance_concepts,
    plant_structure_physiology,
    ecological_population_concepts,
    geological_mineral_concepts,
    materials_mechanical_concepts,
    organic_analytical_concepts,
    prose_quantifiers,
    prose_conditionals,
    natural_concepts,
    typed_statements,
)

def infer(question,choices,*,numeric_only=False):
    # Overlapping earlier model families have their own applicability
    # boundary even if this registry is called independently. The common
    # proof API retains priority for every older group.
    if any(solve(question,choices) is not None for solve in _ESTABLISHED):return None
    matches=[]
    for solve in (*_NUMERIC,*(() if numeric_only else _CONCEPTUAL)):
        try:
            p=solve(question,choices)
        except (ArithmeticError,ValueError,TypeError,IndexError,KeyError,re.error):
            continue
        if p is not None:
            if len(p)!=4 or type(p[0]) is not int or not 0<=p[0]<len(choices):return None
            matches.append(p)
    if not matches:return infer_r30(question,choices,numeric_only=numeric_only)
    if len({p[0] for p in matches})!=1:return None
    return matches[0]
