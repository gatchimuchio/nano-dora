# SPDX-License-Identifier: Apache-2.0
"""Added capability registry; applicable observations must agree."""
import re
from mmlu_r29_registry import infer as infer_r29
from mmlu_statement_models import infer as _legacy_statement_model
from mmlu_managerial_costs import infer as infer_managerial_costs
from mmlu_financial_risk_metrics import infer as infer_financial_risk_metrics
from mmlu_industrial_organization import infer as infer_industrial_organization
from mmlu_sampling_precision import infer as infer_sampling_precision
from mmlu_transaction_schedules import infer as infer_transaction_schedules
from mmlu_forecast_models import infer as infer_forecast_models
from mmlu_binary_algorithms import infer as infer_binary_algorithms
from mmlu_data_structures import infer as infer_data_structures
from mmlu_inventory_planning import infer as infer_inventory_planning
from mmlu_legal_adjudication import infer as infer_legal_adjudication
from mmlu_legal_relationships import infer as infer_legal_relationships
from mmlu_development_learning import infer as infer_development_learning
from mmlu_sociological_mechanisms import infer as infer_sociological_mechanisms
from mmlu_epistemology_metaphysics import infer as infer_epistemology_metaphysics
from mmlu_political_institutions import infer as infer_political_institutions
from mmlu_relational_semantics import infer as infer_relational_semantics
from mmlu_education_concepts import infer as infer_education_concepts
from mmlu_organizational_concepts import infer as infer_organizational_concepts
from mmlu_biological_concepts import infer as infer_biological_concepts
from mmlu_computing_concepts import infer as infer_computing_concepts
from mmlu_chemical_physical_concepts import infer as infer_chemical_physical_concepts
from mmlu_development_behavior_concepts import infer as infer_development_behavior_concepts
from mmlu_scientific_models import infer as infer_scientific_models
from mmlu_rank_statistics import infer as infer_rank_statistics
from mmlu_markov_decision import infer as infer_markov_decision
from mmlu_relational_dependencies import infer as infer_relational_dependencies
from mmlu_derivatives_exchange import infer as infer_derivatives_exchange
from mmlu_event_roles import infer as infer_event_roles
from mmlu_probability_networks import infer as infer_probability_networks
from mmlu_finite_mixed_games import infer as infer_finite_mixed_games

from mmlu_earth_environment_concepts import infer as infer_earth_environment_concepts

from mmlu_economic_financial_concepts import infer as infer_economic_financial_concepts

from mmlu_population_health_concepts import infer as infer_population_health_concepts

from mmlu_measurement_methods_concepts import infer as infer_measurement_methods_concepts

_NUMERIC=(infer_managerial_costs, infer_financial_risk_metrics, infer_industrial_organization, infer_sampling_precision, infer_transaction_schedules, infer_forecast_models, infer_binary_algorithms, infer_data_structures, infer_inventory_planning, infer_rank_statistics, infer_markov_decision, infer_relational_dependencies, infer_derivatives_exchange, infer_probability_networks, infer_finite_mixed_games,)
_CONCEPTUAL=(infer_legal_adjudication, infer_legal_relationships, infer_development_learning, infer_sociological_mechanisms, infer_epistemology_metaphysics, infer_political_institutions, infer_relational_semantics, infer_education_concepts, infer_organizational_concepts, infer_biological_concepts, infer_computing_concepts, infer_chemical_physical_concepts, infer_development_behavior_concepts, infer_event_roles, infer_earth_environment_concepts, infer_economic_financial_concepts, infer_population_health_concepts, infer_measurement_methods_concepts,)

def infer(question,choices,*,numeric_only=False):
    # Do not reintroduce an established statement proof through the new
    # accounting modules, even when this registry is evaluated in isolation.
    if _legacy_statement_model(question,choices) is not None:return None
    matches=[]
    for solve in (*_NUMERIC,*(() if numeric_only else _CONCEPTUAL),infer_scientific_models):
        try:
            p=solve(question,choices)
        except (ArithmeticError,ValueError,TypeError,IndexError,KeyError,re.error):
            continue
        if p is not None:
            if len(p)!=4 or type(p[0]) is not int or not 0<=p[0]<len(choices):
                return None
            matches.append(p)
    if not matches:return infer_r29(question,choices,numeric_only=numeric_only)
    if len({p[0] for p in matches})!=1:return None
    return matches[0]
