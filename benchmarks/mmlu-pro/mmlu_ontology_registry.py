# SPDX-License-Identifier: Apache-2.0
"""Explicitly registered independent concept graphs."""
from functools import lru_cache
from mmlu_semantic_ontology import Ontology
from mmlu_education_concepts import G as education
from mmlu_organizational_concepts import G as organization
from mmlu_biological_concepts import G as biology
from mmlu_computing_concepts import G as computing
from mmlu_chemical_physical_concepts import G as chemistry
from mmlu_development_behavior_concepts import G as development
from mmlu_earth_environment_concepts import G as earth
from mmlu_economic_financial_concepts import G as economics
from mmlu_population_health_concepts import G as health
from mmlu_measurement_methods_concepts import G as measurement
GRAPHS=(education,organization,biology,computing,chemistry,development,earth,economics,health,measurement)
@lru_cache(maxsize=1)
def ontology():
    return Ontology(GRAPHS)

from mmlu_world_history_knowledge import G as world_history_knowledge
from mmlu_literary_knowledge import G as literary_knowledge
from mmlu_art_knowledge import G as art_knowledge
from mmlu_geographical_knowledge import G as geographical_knowledge
from mmlu_religious_knowledge import G as religious_knowledge
from mmlu_language_structure_knowledge import G as language_structure_knowledge
from mmlu_international_law_knowledge import G as international_law_knowledge
from mmlu_anatomy_structures import G as anatomy_structures
from mmlu_cardiorespiratory_physiology import G as cardiorespiratory_physiology
from mmlu_endocrine_renal_physiology import G as endocrine_renal_physiology
from mmlu_neural_sensory_systems import G as neural_sensory_systems
from mmlu_immunology_blood_concepts import G as immunology_blood_concepts
from mmlu_metabolic_biochemistry import G as metabolic_biochemistry
from mmlu_molecular_inheritance_concepts import G as molecular_inheritance_concepts
from mmlu_plant_structure_physiology import G as plant_structure_physiology
from mmlu_ecological_population_concepts import G as ecological_population_concepts
from mmlu_geological_mineral_concepts import G as geological_mineral_concepts
from mmlu_materials_mechanical_concepts import G as materials_mechanical_concepts
from mmlu_organic_analytical_concepts import G as organic_analytical_concepts

from mmlu_philosophical_traditions_knowledge import G as philosophical_traditions_knowledge
from mmlu_social_anthropological_knowledge import G as social_anthropological_knowledge
from mmlu_political_economy_knowledge import G as political_economy_knowledge

from mmlu_nutrition_digestive_concepts import G as nutrition_digestive_concepts
from mmlu_pharmacological_principles import G as pharmacological_principles
from mmlu_control_instrumentation_concepts import G as control_instrumentation_concepts
from mmlu_astronomical_cosmology_concepts import G as astronomical_cosmology_concepts

NEW_GRAPHS=(
    nutrition_digestive_concepts,
    pharmacological_principles,
    control_instrumentation_concepts,
    astronomical_cosmology_concepts,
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
)
@lru_cache(maxsize=1)
def extended_ontology():
    return Ontology((*GRAPHS,*NEW_GRAPHS))
