# SPDX-License-Identifier: Apache-2.0
"""Shared, independently specified scientific models in MMLU observations.

The existing terminal decision, legacy adapters and benchmark data are not
inputs. A fixed allowlist of general calculation/qualitative model readers
exposes their existing complete proof and candidate-order checks.
"""
from functools import lru_cache
import json

_READERS=(
    "find_composed_quantity_laws",
    "find_reaction_stoichiometry",
    "find_finite_thermal_ensemble",
    "find_ideal_reaction_equilibrium",
    "find_signed_mechanics",
    "find_electromagnetic_models",
    "find_optical_astro_models",
    "find_quantum_dynamics_models",
    "find_resistive_network",
    "find_chemical_kinetics_models",
    "find_chemical_equilibrium_models",
    "find_biological_quantity_models",
    "find_aqueous_electroneutrality",
    "find_continuum_transport_models",
    "find_density_operator_models",
    "find_vector_sources",
    "find_lorentz_vectors",
    "find_four_momentum",
    "find_crystal_lattice_models",
    "find_analytical_measurement_models",
    "find_genetic_probability_models",
    "find_molecular_motion_models",
    "find_thermodynamic_process_models",
    "find_quantum_statistical_models",
    "find_advanced_wave_plasma_models",
    "find_multi_state_dynamics",
    "find_chemical_network_models",
    "find_solution_speciation_models",
    "find_spectral_matrix_models",
    "find_population_matrix_models",
    "find_biostatistical_observation_models",
    "find_electronic_configuration_models",
    "find_qualitative_biochemical_models",
    "find_qualitative_equilibrium_models",
    "find_scientific_prose_adapter",
    "find_advanced_dynamics_models",
    "find_electromagnetic_material_models",
    "find_qualitative_physics_models",
    "find_finite_math_models",
    "find_coding_sequence_observation_models",
    "find_physiological_balance_models",
    "find_metabolic_energy_models",
    "find_organic_formula_transform_models",
    "find_inverse_physical_models",
    "find_composite_physical_models",
    "find_approximation_regime_models",
    "find_pedigree_consistency_models",
    "find_regulatory_feedback_models",
    "find_competitive_binding_models",
    "find_stereochemical_orientation_models",
    "find_engineering_system_models",
    "find_finite_system_models",
    "find_life_history_models",
    "find_independent_locus_models",
    "find_multi_ion_potential_models",
    "find_relative_rate_inference_models",
    "find_reaction_energy_landscape_models",
    "find_ampholyte_charge_models",
    "find_ac_network_models",
    "find_thermal_network_models",
    "find_paraxial_ray_models",
    "find_planar_truss_models",
    "find_phylogenetic_tree_models",
    "find_biological_state_logic_models",
    "find_hess_reaction_balance_models",
    "find_intermolecular_property_models",
)

@lru_cache(maxsize=1)
def readers():
    from nanodora import scientific
    return tuple((getattr(scientific,n),n.removeprefix("find_")) for n in _READERS)

def infer(question,choices):
    from nanodora.scientific import _expansion_proof
    if not isinstance(question,str) or not 8<=len(question)<=12000:return None
    p=_expansion_proof(question,tuple(choices),readers=readers(),verify_order=True)
    if p is None:return None
    trace=json.dumps({"unit":p.unit,"derivation":p.trace},ensure_ascii=False,separators=(",",":"))
    return p.index,"shared_science:"+p.law,trace,str(p.value)
