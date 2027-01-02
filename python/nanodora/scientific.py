# SPDX-License-Identifier: Apache-2.0
"""Optional scientific calculations. HDS, not the calculator, owns admission."""

from dataclasses import asdict, dataclass
from hashlib import sha256
import json
import math
import re
from string import ascii_uppercase
from unicodedata import normalize

from minidora import 科学専門能力_量子 as quantum, 科学専門能力_相対論 as relativity
from minidora import 科学専門能力_確率統計 as statistics, 科学専門能力_天文 as astronomy
from minidora import 科学専門能力_化学計算 as chemistry, 科学専門能力_場と形式 as fields
from minidora import 科学専門能力_追加 as extra, 科学専門能力_構造 as structural
from minidora.HDS実行主体 import HDS作用結果, HDS作用状態, HDS関数作用
from minidora.HDS中間表現 import 値状態
from minidora.HDS選択継承循環 import 入力残差影成果名, 回答成果名, 選択閉包状態
from minidora.HDS駆動コア import HDS駆動コア
from minidora.科学専門能力_共通 import 問合せ正規化, 候補支持成立
from .functional_classes_r6 import find_functional_classes_r6
from .channel_observation_r6 import find_channel_observation_r6
from .constraints_r6 import find_constraints_r6
from .arene_r6 import find_arene_r6
from .observation_scope import find_observation_scope
from .genome_evidence import find_genome_evidence
from .sequence_comparison import find_sequence_comparison
from .readout_explanation import find_readout_explanation
from .stellar_relations import find_stellar_relations
from .quantum_linear import find_quantum_linear
from .physics_relations import find_physics_relations
from .equilibrium_relations import find_equilibrium_relations
from .state_relations import find_state_relations
from .structural_observations import find_structural_observations
from .observational_physics import find_observational_physics
from .observation_models import find_observation_models
from .descriptive_biology import find_descriptive_biology
from .scaling_models import find_scaling_models
from .two_site_symmetry import find_two_site_symmetry
from .observations_r6 import find_observations_r6
from .orbits_r6 import find_orbits_r6
from .org_readout_r6 import find_org_readout_r6
from .physical_r6 import find_physical_r6
from .pointgroup_r6 import find_pointgroup_r6
from .rearrangement_r6 import find_rearrangement_r6
from .symmetry_r6 import find_symmetry_r6
from .born import find_born
from .rate_laws import find_exponential
from .symbolic_laws import find_symbolic_laws
from .typed_laws import find_typed_laws
from .legacy_contract import legacy_result
from .advanced_organic6 import find_advanced_organic6
from .algebra_laws import find_algebra_laws
from .aromatic_constraints6 import find_aromatic_constraints6
from .aryl_connectivity_r5 import find_aryl_connectivity_r5
from .assay_readout6 import find_assay_readout6
from .astronomical_inference import find_astronomical
from .atom_balance_r3 import find_atom_balance_r3
from .basicbio6 import find_basicbio6
from .biology_fill_r5 import find_biology_fill_r5
from .carbonyl_r2 import find_carbonyl_r2
from .crop_readout_r3 import find_crop_readout_r3
from .chemical_inference import find_chemical
from .chemistry_fill_r5 import find_chemistry_fill_r5
from .conceptual_inference import find_conceptual_inference
from .dimensional_laws import find_dimensional_laws
from .dynamics_inference import find_dynamics
from .inheritance_laws import find_inheritance_laws
from .inorgspec6 import find_inorgspec6
from .isotope_readout_r3 import find_isotope_readout_r3
from .mechanics6 import find_mechanics6
from .molecular_observation_laws import find_molecular_observations
from .organic_inference import find_organic_inference
from .organic_laws import find_organic_laws
from .organic_mechanisms6 import find_organic_mechanisms6
from .organic_r2 import find_organic_r2
from .organic_structure6 import find_organic_structure6
from .orgchem6 import find_orgchem6
from .physical_conventions_r4 import find_physical_conventions_r4
from .physical_inference import find_physical_inference
from .physics_fill_r5 import find_physics_fill_r5
from .quantity_laws import find_quantity_laws
from .quantum_inference import find_quantum
from .quantumastro6 import _explicit_rotor_mode, find_quantumastro6
from .residual_b_r3 import find_residual_b_r3
from .ring_constraints import find_ring_constraints
from .solution_laws import find_solution_laws
from .spectral_inference import find_spectral
from .stereochemical_inference import find_stereochemical
from .structure_laws import find_structure_laws
from .textile_color_r5 import find_textile_color_r5
from .two_body6 import find_two_body6
from .validation_conventions_r4 import find_validation_conventions_r4
from .composed_quantity_laws import find_composed_quantity_laws
from .reaction_stoichiometry import find_reaction_stoichiometry
from .finite_thermal_ensemble import find_finite_thermal_ensemble
from .ideal_reaction_equilibrium import find_ideal_reaction_equilibrium
from .signed_mechanics import find_signed_mechanics
from .electromagnetic_models import find_electromagnetic_models
from .optical_astro_models import find_optical_astro_models
from .quantum_dynamics_models import find_quantum_dynamics_models
from .resistive_network import find_resistive_network
from .chemical_kinetics_models import find_chemical_kinetics_models
from .chemical_equilibrium_models import find_chemical_equilibrium_models
from .biological_quantity_models import find_biological_quantity_models
from .aqueous_electroneutrality import find_aqueous_electroneutrality
from .continuum_transport_models import find_continuum_transport_models
from .density_operator_models import find_density_operator_models
from .vector_physics_models import find_vector_sources, find_lorentz_vectors, find_four_momentum
from .crystal_lattice_models import find_crystal_lattice_models
from .analytical_measurement_models import find_analytical_measurement_models
from .genetic_probability_models import find_genetic_probability_models
from .molecular_motion_models import find_molecular_motion_models


from .thermodynamic_process_models import find_thermodynamic_process_models
from .quantum_statistical_models import find_quantum_statistical_models
from .advanced_wave_plasma_models import find_advanced_wave_plasma_models
from .multi_state_dynamics import find_multi_state_dynamics
from .chemical_network_models import find_chemical_network_models
from .solution_speciation_models import find_solution_speciation_models
from .spectral_matrix_models import find_spectral_matrix_models
from .population_matrix_models import find_population_matrix_models
from .biostatistical_observation_models import find_biostatistical_observation_models
from .electronic_configuration_models import find_electronic_configuration_models

from .qualitative_biochemical_models import find_qualitative_biochemical_models
from .qualitative_equilibrium_models import find_qualitative_equilibrium_models
from .scientific_prose_adapter import find_scientific_prose_adapter

from .advanced_dynamics_models import find_advanced_dynamics_models
from .electromagnetic_material_models import find_electromagnetic_material_models
from .qualitative_physics_models import find_qualitative_physics_models
from .finite_math_models import find_finite_math_models
from .coding_sequence_observation_models import find_coding_sequence_observation_models
from .physiological_balance_models import find_physiological_balance_models
from .metabolic_energy_models import find_metabolic_energy_models
from .organic_formula_transform_models import find_organic_formula_transform_models

from .inverse_physical_models import find_inverse_physical_models
from .composite_physical_models import find_composite_physical_models
from .approximation_regime_models import find_approximation_regime_models
from .pedigree_consistency_models import find_pedigree_consistency_models
from .regulatory_feedback_models import find_regulatory_feedback_models
from .competitive_binding_models import find_competitive_binding_models
from .stereochemical_orientation_models import find_stereochemical_orientation_models

from .engineering_system_models import find_engineering_system_models
from .finite_system_models import find_finite_system_models
from .life_history_models import find_life_history_models
from .independent_locus_models import find_independent_locus_models
from .multi_ion_potential_models import find_multi_ion_potential_models
from .relative_rate_inference_models import find_relative_rate_inference_models
from .reaction_energy_landscape_models import find_reaction_energy_landscape_models
from .ampholyte_charge_models import find_ampholyte_charge_models

from .ac_network_models import find_ac_network_models
from .thermal_network_models import find_thermal_network_models
from .paraxial_ray_models import find_paraxial_ray_models
from .planar_truss_models import find_planar_truss_models
from .phylogenetic_tree_models import find_phylogenetic_tree_models
from .biological_state_logic_models import find_biological_state_logic_models
from .hess_reaction_balance_models import find_hess_reaction_balance_models
from .intermolecular_property_models import find_intermolecular_property_models

from .scientific_scalar_models_r28 import find_scientific_scalar_models_r28
from .scientific_question_first_r28 import find_scientific_question_first_r28
from .inverse_physical_models import find_inverse_scientific_r28
from .composite_physical_models import find_composite_scientific_r28

from .scientific_scalar_models_r29 import find_scientific_scalar_models_r29
from .scientific_model_routes_r29 import find_scientific_question_first_r29, find_composite_scientific_r29
from .dimensional_system_r29 import find_dimensional_system_r29
from .comparative_physical_r29 import find_comparative_physical_r29

from .scientific_natural_r30 import find_scientific_natural_r30
from .scientific_natural_r31 import find_scientific_natural_r31
from .scientific_natural_r32 import find_scientific_natural_r32
from .scientific_natural_r33 import find_scientific_natural_r33
from .scientific_natural_r34 import find_scientific_natural_r34
from .scientific_natural_r35 import find_scientific_natural_r35
from .scientific_natural_r36 import find_scientific_natural_r36

VERSION = "science-6r31"
PROOF = "nanoDora:科学計算根拠"
PROPOSED = "nanoDora:科学候補形成"
_BLOCKED = {値状態.未確定, 値状態.未観測, 値状態.矛盾, 値状態.留保}
_DECIMAL = r"[+\-−]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+\-]?\d+)?"

# Auditable allowlist instead of invoking the aggregate historical dispatcher.
_LEGACY = (
    quantum.solve_pauli_expectation, quantum.solve_pauli_hamiltonian,
    quantum.solve_energy_time_resolution, quantum.solve_spin_x_generic,
    quantum.solve_infinite_well_fermions_generic, quantum.solve_larmor_frequency,
    quantum.solve_maximally_mixed_bloch, quantum.solve_angular_momentum_sum, quantum.solve_wavefunction_正規化_generic,
    relativity.solve_pair_threshold, relativity.solve_two_body_decay,
    relativity.solve_relativistic_total_energy, relativity.solve_velocity_energy,
    relativity.solve_equal_annihilation, relativity.solve_proper_distance,
    relativity.solve_width_decay, relativity.solve_decay_resolution_generic,
    relativity.solve_relativistic_oscillator,
    statistics.solve_decay_survival, statistics.solve_memoryless,
    statistics.solve_boltzmann, statistics.solve_mean_free_path_added_scattering,
    astronomy.solve_teq_period_ratio, astronomy.solve_parallax_distribution,
    astronomy.solve_rv_teq_generic, astronomy.solve_rv_period,
    astronomy.solve_black_hole, astronomy.solve_lyman, astronomy.solve_binary_mass,
    astronomy.solve_transit_max, astronomy.solve_starspot, astronomy.solve_abundance_generic,
    chemistry.solve_complex, chemistry.solve_weak_acid, chemistry.solve_phosphate,
    chemistry.solve_neutralization, chemistry.solve_ksp,
    fields.solve_gauss_radial, fields.solve_loop_count,
    fields.solve_rhombohedral_metric, fields.solve_zeeman, fields.solve_synchro,
    fields.solve_conductor_sphere_external_generic,
    extra.solve_pauli_superposition_expectation, extra.solve_gamma_gamma_pair_threshold_latex,
    extra.solve_edta_dissociation_typo_tolerant, extra.solve_decay_resolution_latex,
    extra.solve_black_hole_entropy_from_angular_size, extra.solve_synchrocyclotron_braced_symbols,
    extra.solve_pauli_hamiltonian_exact_eigenvalues, extra.solve_rhombohedral_111_spacing,
    extra.solve_uncertainty_energy_relativistic, extra.solve_three_spin_partition,
    extra.solve_conducting_sphere_external_field_latex, extra.solve_wavefunction_正規化_symbol,
    structural.solve_exponential_decay_probability, structural.solve_dipole_operator_mass_dimension,
    structural.solve_projective_measurement_3x3, structural.solve_blackbody_luminosity_with_radial_velocity,
)


@dataclass(frozen=True)
class CalculationProof:
    index: int
    law: str
    value: float | tuple[float, ...] | str
    unit: str | None
    question_sha256: str
    candidates_sha256: str
    value_kind: str = "numeric"
    trace: tuple[str, ...] = ()
    module_version: str = VERSION


def _digest(value):
    return sha256(json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()


def _proof(question, choices, index, law, value, unit=None, kind="numeric", trace=()):
    return CalculationProof(index, law, value, unit, _digest(question), _digest(choices), kind, trace)


def _numeric(result):
    if type(result) in (int, float) and math.isfinite(result):
        return float(result)
    if isinstance(result, (tuple, list)) and result and all(
        type(v) in (float, int) and math.isfinite(v) for v in result
    ):
        return tuple(map(float, result))
    return None


def _strict_match(choices, value, units, tolerance):
    hits = []
    for index, text in enumerate(choices):
        m = re.fullmatch(rf"\s*({_DECIMAL})\s*(.*?)\s*", normalize("NFKC", text), re.I)
        if m is None or m[2].casefold() not in units:
            continue
        number = float(m[1].replace("−", "-")) * units[m[2].casefold()]
        distance = abs(number - value)
        if distance <= max(1e-12, tolerance * abs(value)):
            hits.append((distance, index))
    return hits[0][1] if len(hits) == 1 else None


def _read_named(question, name, unit):
    values = re.findall(rf"\b(?:{name})\b\s*(?:=|of|is|was|:)\s*({_DECIMAL})\s*(?:{unit})(?=\W|$)", question, re.I)
    if len(values) != 1:
        return None
    value = float(values[0].replace("−", "-"))
    return value if math.isfinite(value) else None


def _explicit_target(question, target):
    # The generic calculators only handle single-state, single-target requests.
    # 'Change' following enthalpy or entropy names a quantity instead of a transition.
    neutral = re.sub(r"\b(enthalpy|entropy) change\b", r"\1", question, flags=re.I)
    if re.search(
        r"\b(?:not|except|unless|without|excluding|ignore|ignored|spare|only|respectively|"
        r"initially|finally|instead|revised|changes?|changed|before|after|previously)\b",
        neutral, re.I,
    ):
        return False
    requests = re.findall(r"\b(?:find|calculate|determine|what is)\s+([^.!?;]+)", question, re.I)
    return len(requests) == 1 and re.fullmatch(rf"(?:the\s+)?(?:{target})\s*", requests[0], re.I) is not None


def _thermal_free_energy(question):
    if not _explicit_target(question, r"gibbs (?:free )?energy"):
        return None
    h = _read_named(question, r"enthalpy(?: change)?|delta h|ΔH", r"kJ\s*/\s*mol")
    s = _read_named(question, r"entropy(?: change)?|delta s|ΔS", r"J\s*/\s*mol\s*/\s*K")
    t = _read_named(question, r"temperature", r"K")
    if h is None or s is None or t is None or not t > 0:
        return None
    return "gibbs_free_energy", h - t * s / 1000, "kJ/mol", {"kj/mol": 1., "j/mol": .001}


def _ideal_gas_volume(question):
    if not re.search(r"ideal gas", question, re.I) or not _explicit_target(question, "volume"):
        return None
    n = _read_named(question, r"amount|number of moles|n", r"mol")
    t = _read_named(question, "temperature", r"K")
    p = _read_named(question, "pressure", "atm")
    if n is None or t is None or p is None or not min(n,t,p) > 0:
        return None
    return "ideal_gas_volume", n * .08205736608 * t / p, "L", {"l": 1., "ml": .001, "m3": 1000.}


def _planck_wavelength(question):
    if not re.search(r"photon", question, re.I) or not _explicit_target(question, r"(?:photon(?:'s)?\s+)?energy"):
        return None
    w = _read_named(question, r"wavelength", "nm")
    if w is None or not w > 0:
        return None
    return "planck_photon_energy", 1239.8419843320026 / w, "eV", {"ev": 1., "kev": 1000., "j": 1/1.602176634e-19}


def _series_resistance(question):
    if not _explicit_target(question, r"(?:equivalent|total|effective)\s+resistance"):
        return None
    group = r"resistors?\s+(?:connected\s+)?in\s+(series|parallel)\s+(?:are|have resistances? of)\s+"
    reading = rf"({_DECIMAL})\s*(kΩ|Ω|kiloohms?|ohms?)(?=\W|$)"
    joined = rf"(?:{reading})(?:\s*(?:,\s*(?:and\s+)?|and\s+)(?:{reading}))+"
    groups = tuple(re.finditer(rf"{group}({joined})(?=\s*\.(?!\d)|\s*;|\s*$)", question, re.I))
    if len(groups) != 1:
        return None
    mode = groups[0][1].casefold()
    readings = re.findall(reading, groups[0][2], re.I)
    if len(readings) != len(re.findall(reading, question, re.I)):
        return None
    v = [float(n.replace("−", "-")) * (1000 if u.casefold().startswith("k") else 1) for n, u in readings]
    if not all(math.isfinite(x) and x > 0 for x in v):
        return None
    equiv = sum(v) if mode == "series" else 1/sum(1/x for x in v)
    return f"resistance_{mode}", equiv, "ohm", {"ω": 1., "ohm": 1., "ohms": 1., "kω": 1000.}


_GENERAL = (_thermal_free_energy, _ideal_gas_volume, _planck_wavelength, _series_resistance)


def verified_calculation(question, choices, *, _collect=False):
    """Return a unique typed calculation or abstain. Never use gold or data IDs."""
    normalized = 問合せ正規化(normalize("NFKC", question))
    legacy_input = 問合せ正規化(question)
    findings = []
    for adapter in (find_born, find_exponential):
        if (probability := adapter(legacy_input, choices)) is not None:
            index, law, value, trace = probability
            findings.append(_proof(question, choices, index, law, value, "probability", "probability", trace))
    for adapter, kind in ((find_symbolic_laws, "symbolic"), (find_typed_laws, "relation")):
        for index, law, value, trace in adapter(question, choices):
            findings.append(_proof(question, choices, index, law, value, kind=kind, trace=trace))
    for solve in _GENERAL:
        try:
            found = solve(normalized)
            if found is None:
                continue
            law, value, unit, units = found
            if math.isfinite(value) and (index := _strict_match(choices, value, units, .04)) is not None:
                findings.append(_proof(question, choices, index, law, value, unit))
        except (ValueError, TypeError, ArithmeticError, re.error):
            continue
    for solve in _LEGACY:
        try:
            result = solve(legacy_input, choices)
            if result is None or (value := _numeric(result.value)) is None:
                continue
            hits = [i for i,c in enumerate(choices) if 候補支持成立(result, c)]
            # Require sole absolute support and stable results on reversed inputs.
            if hits != [result.index]:
                continue
            reverse = solve(legacy_input, tuple(reversed(choices)))
            if reverse is None or reverse.index != len(choices)-1-result.index or _numeric(reverse.value) != value:
                continue
            findings.append(_proof(question, choices, result.index, result.解決器, value))
        except (ValueError, TypeError, ArithmeticError, IndexError, AttributeError, re.error):
            continue
    if _collect:
        return tuple(findings)
    if not findings or len({p.index for p in findings}) != 1:
        return None
    return findings[0]


def _additional_proof(kernel, question, choices, *, observations=None):
    proposals = []
    readers = (
        (lambda: find_quantity_laws(kernel, question, choices), "quantity-relation"),
        (lambda: find_algebra_laws(question, choices), "algebra"),
        (lambda: find_dimensional_laws(question, choices), "dimensional-proof"),
        (lambda: find_inheritance_laws(question, choices), "textbook-inheritance"),
        (lambda: find_molecular_observations(question, choices), "molecular-observation"),
        (lambda: find_organic_laws(question, choices), "composition-balance"),
        (lambda: find_solution_laws(question, choices), "solution-equilibrium"),
        (lambda: find_structure_laws(question, choices), "electron-accounting"),
    )
    for evaluate, kind in readers:
        try:
            for row in evaluate():
                if observations is not None:
                    observations.append(True)
                if kind == "algebra":
                    index, law, value, trace = row
                    unit = None
                else:
                    index, law, value, unit, trace = row
                if type(index) is not int or not 0 <= index < len(choices):
                    continue
                if isinstance(value, str):
                    if not value.strip():
                        continue
                elif (value := _numeric(value)) is None:
                    continue
                proposals.append(_proof(question, choices, index, law, value, unit, kind, trace))
        except (ArithmeticError, ValueError, TypeError, re.error):
            continue
    return proposals[0] if proposals and len({x.index for x in proposals}) == 1 else None


_EXPANSION = (
    (find_ring_constraints,"ring-constraints"),
    (find_spectral,"spectral-evidence"),
    (find_stereochemical,"stereochemical-graph"),
    (find_organic_inference,"organic-conservation"),
    (find_chemical,"mass-charge-balance"),
    (find_quantum,"quantum-operator"),
    (find_astronomical,"astronomical-inference"),
    (find_dynamics,"field-and-frame"),
    (find_physical_inference,"physical-constraints"),
    (find_conceptual_inference,"scientific-concepts"),
)

_SUPPLEMENTAL = (
    (find_basicbio6, "textbook-biology"),
    (find_assay_readout6, "readout-and-representation"),
    (find_inorgspec6, "spectroscopy-and-equilibrium"),
    (find_orgchem6, "organic-graph-constraints"),
    (find_organic_mechanisms6, "organic-mechanism-constraints"),
    (find_organic_structure6, "organic-structure-constraints"),
    (find_advanced_organic6, "advanced-organic-graph-constraints"),
    (find_aromatic_constraints6, "aromatic-ring-constraints"),
    (find_mechanics6, "mechanical-and-field-constraints"),
    (find_quantumastro6, "quantum-and-astro-constraints"),
    (find_two_body6, "two-body-kinematics"),
)

_FOLLOWUP = (
    (find_carbonyl_r2, "carbonyl-connectivity-and-symmetry"),
    (find_organic_r2, "mechanism-and-diene-constraints"),
)

_R3 = (
    (find_atom_balance_r3, "measured-gas-atom-balance"),
    (find_crop_readout_r3, "observed-cultivar-coding-interpretation"),
    (find_isotope_readout_r3, "stable-isotope-accounting"),
    (find_residual_b_r3, "qualified-textbook-organic-model"),
)

_R4 = (
    (find_physical_conventions_r4, "conditional-physical-convention"),
    (find_validation_conventions_r4, "conditional-validation-convention"),
)

_R5_COLOR_CONTEXT = ((find_textile_color_r5, "conditional-textile-color-context"),)
_R5 = (
    (find_physics_fill_r5, "spin-and-observational-coverage"),
    (find_chemistry_fill_r5, "spectral-connectivity-and-stereochemistry"),
    (find_biology_fill_r5, "transcriptional-phenotype-coverage"),
    (find_aryl_connectivity_r5, "conditional-aryl-product-connectivity"),
)


_R8 = (
    (find_two_site_symmetry, "idealized-point-group"),
    (find_genome_evidence, "genomic-evidence-type"),
)

_R9 = (
    (find_sequence_comparison, "reference-sequence-statistics"),
    (find_readout_explanation, "conditional-readout-explanation"),
)

_R10 = (
    (find_stellar_relations, "parameterized-stellar-relations"),
    (find_quantum_linear, "quantum-state-linear-algebra"),
    (find_physics_relations, "parameterized-physical-relations"),
    (find_equilibrium_relations, "explicit-equilibrium-relations"),
)

_R11 = (
    (find_state_relations, "parameterized-state-relations"),
    (find_structural_observations, "forward-structural-observations"),
)

_R12 = ((find_observational_physics, "observational-physics"),)

_R13 = (
    (find_observation_models, "conditional-observation-models"),
    (find_descriptive_biology, "descriptive-biological-models"),
)

_R15 = ((find_scaling_models, "formal-scaling-models"),)

_R7 = ((find_observation_scope, "conditional-visible-channel"),)

_R6 = (
    (find_channel_observation_r6, "observed-channel-dependencies"),
    (find_functional_classes_r6, "functional-group-comparison"),
    (find_constraints_r6, "quantitative-constraints"),
    (find_arene_r6, "substitution-reachability"),
    (find_observations_r6, "descriptive-biological-concepts"),
    (find_orbits_r6, "hydrogen-environments"),
    (find_org_readout_r6, "organic-structure-readout"),
    (find_physical_r6, "physical-invariants"),
    (find_pointgroup_r6, "fused-ring-symmetries"),
    (find_rearrangement_r6, "rearrangement-connectivity"),
    (find_symmetry_r6, "carbonyl-symmetry"),
)


def _expansion_proof(question,choices,*, readers=None, verify_order=False, observations=None):
    proposals=[]
    for solve,kind in _EXPANSION if readers is None else readers:
        observed = [solve,False]
        if observations is not None:
            observations.append(observed)
        try:
            # Evaluate all proposals before accepting an index. Reordering changes only
            # the position of a valid supplemental derivation, not its conclusion.
            results = tuple(solve(question,choices))
            observed[1] = bool(results)
            reverse = tuple(solve(question,tuple(reversed(choices)))) if verify_order and results else ()
            for index,law,value,unit,trace in results:
                if type(index) is not int or not 0<=index<len(choices) or not law:
                    continue
                # An explicitly paired excitation must not be answered by
                # the older isolated-rotation adapter.
                if (solve is find_quantum and law.startswith("rotational_vibrational_photon")
                        and _explicit_rotor_mode(question) == "rovibrational"):
                    continue
                if verify_order and (len(choices)-1-index,law,value,unit,trace) not in reverse:
                    continue
                if isinstance(value,str):
                    if not value.strip():
                        continue
                elif (value:=_numeric(value)) is None:
                    continue
                proposals.append(_proof(question,choices,index,law,value,unit,kind,tuple(trace)))
        except (ArithmeticError, ValueError, TypeError, IndexError, re.error):
            continue
    return proposals[0] if proposals and len({p.index for p in proposals})==1 else None


def _no_prior_expansion_candidate(question,choices,observations):
    """A late reader may fill only complete non-application of older readers.

    Forward proposals that were filtered, conflicting or failed reversal
    remain witnessed. Reverse-only proposals are checked lazily, only for a
    request on which the new reader could otherwise make a proof.
    """
    if any(proposed for _,proposed in observations):
        return False
    reverse=tuple(reversed(choices))
    checked=set()
    for solve,_ in observations:
        if solve in checked:
            continue
        checked.add(solve)
        try:
            if tuple(solve(question,reverse)):
                return False
        except (ArithmeticError,ValueError,TypeError,IndexError,re.error):
            continue
    return True


class ScientificCore(HDS駆動コア):
    """Add optional proposal and verification actions to the existing selection loop."""

    def module_action(self, kernel, question, choices, *, references=()):
        ir = kernel.意味IR
        rows = sorted((x for x in ir.座標 if str(x.座標ID).startswith("選択肢:")), key=lambda x:x.座標ID)
        if len(rows) != len(choices):
            return None
        if tuple(str(x.内容) for x in rows) != choices or any(x.値状態 in _BLOCKED for x in rows):
            return None
        # Match the canonical integration's formation/approval boundary.
        # Supplemental laws never supplant a canonical module result.
        if (previous := legacy_result(question, choices)) is not None:
            index, law, value, kind, trace = previous
            return _proof(question, choices, index, law, value, kind=kind, trace=trace)
        prior_observations=[]
        additional_observations=[]
        def prior_expansion(*,readers=None,verify_order=False):
            return _expansion_proof(question,choices,readers=readers,verify_order=verify_order,
                                    observations=prior_observations)
        if ir.手順 is None:
            confirmed = verified_calculation(question, choices, _collect=True)
            if confirmed:
                return confirmed[0] if len({p.index for p in confirmed}) == 1 else None
            older = _additional_proof(kernel, question, choices, observations=additional_observations)
            if older is not None:
                return older
        computed = (prior_expansion() or
                prior_expansion(readers=_SUPPLEMENTAL, verify_order=True) or
                prior_expansion(readers=_FOLLOWUP, verify_order=True) or
                prior_expansion(readers=_R3, verify_order=True) or
                prior_expansion(readers=_R5_COLOR_CONTEXT, verify_order=True) or
                prior_expansion(readers=_R4, verify_order=True) or
                prior_expansion(readers=_R5, verify_order=True) or
                prior_expansion(readers=_R6, verify_order=True) or
                prior_expansion(readers=_R7, verify_order=True) or
                prior_expansion(readers=_R8, verify_order=True) or
                prior_expansion(readers=_R9, verify_order=True) or
                prior_expansion(readers=_R10, verify_order=True) or
                prior_expansion(readers=_R11, verify_order=True) or
                prior_expansion(readers=_R12, verify_order=True) or
                prior_expansion(readers=_R13, verify_order=True) or
                prior_expansion(readers=_R15, verify_order=True))
        if computed is not None:
            return computed
        if references:
            from .reference_reasoning import prove_reference_relations
            fact = prove_reference_relations(question, choices, references)
            reverse = prove_reference_relations(question, tuple(reversed(choices)), references)
            if fact is not None and reverse is not None and (fact.index, fact.law, fact.conclusion, fact.trace, fact.direct) == (
                    len(choices)-1-reverse.index, reverse.law, reverse.conclusion, reverse.trace, reverse.direct):
                return _proof(question, choices, fact.index, fact.law, fact.conclusion,
                              kind="reference", trace=fact.trace)
            if fact is not None or reverse is not None:
                return None
        # Final independent mathematical closure; existing calculation and
        # reference proofs retain precedence.
        previous = prior_expansion(
                                    readers=((find_composed_quantity_laws, "composed-quantity-law"),
                                             (find_reaction_stoichiometry, "reaction-stoichiometry")),
                                    verify_order=True)
        if previous is not None:
            return previous
        previous = prior_expansion(
                                    readers=((find_finite_thermal_ensemble, "finite-canonical-ensemble"),
                                             (find_ideal_reaction_equilibrium, "ideal-reaction-equilibrium"),
                                             (find_signed_mechanics, "signed-mechanics")),
                                    verify_order=True)
        if previous is not None:
            return previous
        previous = prior_expansion(
                                readers=((find_electromagnetic_models, "electromagnetic-model"),
                                         (find_optical_astro_models, "optical-astro-model"),
                                         (find_quantum_dynamics_models, "quantum-dynamics-model"),
                                         (find_resistive_network, "resistive-network"),
                                         (find_chemical_kinetics_models, "chemical-kinetics-models"),
                                         (find_chemical_equilibrium_models, "chemical-equilibrium-models"),
                                         (find_biological_quantity_models, "biological-quantity-models"),
                                         (find_aqueous_electroneutrality, "aqueous-electroneutrality"),
                                         (find_continuum_transport_models, "continuum-transport-models")),
                                verify_order=True)
        if previous is not None:
            return previous
        previous = prior_expansion(
                                readers=((find_density_operator_models, "density-operator-models"),
                                         (find_vector_sources, "vector-sources"),
                                         (find_lorentz_vectors, "lorentz-vectors"),
                                         (find_four_momentum, "four-momentum"),
                                         (find_crystal_lattice_models, "crystal-lattice-models"),
                                         (find_analytical_measurement_models, "analytical-measurement-models"),
                                         (find_genetic_probability_models, "genetic-probability-models"),
                                         (find_molecular_motion_models, "molecular-motion-models")),
                                verify_order=True)
        if previous is not None:
            return previous
        previous = prior_expansion(
                                readers=((find_thermodynamic_process_models, "thermodynamic-process-models"),
                                         (find_quantum_statistical_models, "quantum-statistical-models"),
                                         (find_advanced_wave_plasma_models, "advanced-wave-plasma-models"),
                                         (find_multi_state_dynamics, "multi-state-dynamics"),
                                         (find_chemical_network_models, "chemical-network-models"),
                                         (find_solution_speciation_models, "solution-speciation-models"),
                                         (find_spectral_matrix_models, "spectral-matrix-models"),
                                         (find_population_matrix_models, "population-matrix-models"),
                                         (find_biostatistical_observation_models, "biostatistical-observation-models"),
                                         (find_electronic_configuration_models, "electronic-configuration-models")),
                                verify_order=True)
        if previous is not None:
            return previous
        previous = prior_expansion(
                                readers=((find_qualitative_biochemical_models, "qualitative-biochemical-models"),
                                         (find_qualitative_equilibrium_models, "qualitative-equilibrium-models"),
                                         (find_scientific_prose_adapter, "scientific-prose-adapter")),
                                verify_order=True)
        if previous is not None:
            return previous
        previous = prior_expansion(
                                readers=((find_advanced_dynamics_models, "advanced-dynamics-models"),
                                         (find_electromagnetic_material_models, "electromagnetic-material-models"),
                                         (find_qualitative_physics_models, "qualitative-physics-models"),
                                         (find_finite_math_models, "finite-math-models"),
                                         (find_coding_sequence_observation_models, "coding-sequence-observation-models"),
                                         (find_physiological_balance_models, "physiological-balance-models"),
                                         (find_metabolic_energy_models, "metabolic-energy-models"),
                                         (find_organic_formula_transform_models, "organic-formula-transform-models")),
                                verify_order=True)
        if previous is not None:
            return previous
        previous = prior_expansion(
                                readers=((find_inverse_physical_models, "inverse-physical-models"),
                                         (find_composite_physical_models, "composite-physical-models"),
                                         (find_approximation_regime_models, "approximation-regime-models"),
                                         (find_pedigree_consistency_models, "pedigree-consistency-models"),
                                         (find_regulatory_feedback_models, "regulatory-feedback-models"),
                                         (find_competitive_binding_models, "competitive-binding-models"),
                                         (find_stereochemical_orientation_models, "stereochemical-orientation-models")),
                                verify_order=True)
        if previous is not None:
            return previous
        previous = prior_expansion(
                                readers=((find_engineering_system_models, "engineering-system-models"),
                                         (find_finite_system_models, "finite-system-models"),
                                         (find_life_history_models, "life-history-models"),
                                         (find_independent_locus_models, "independent-locus-models"),
                                         (find_multi_ion_potential_models, "multi-ion-potential-models"),
                                         (find_relative_rate_inference_models, "relative-rate-inference-models"),
                                         (find_reaction_energy_landscape_models, "reaction-energy-landscape-models"),
                                         (find_ampholyte_charge_models, "ampholyte-charge-models")),
                                verify_order=True)
        if previous is not None:
            return previous
        previous = prior_expansion(
                                readers=((find_ac_network_models, "ac-network-models"),
                                         (find_thermal_network_models, "thermal-network-models"),
                                         (find_paraxial_ray_models, "paraxial-ray-models"),
                                         (find_planar_truss_models, "planar-truss-models"),
                                         (find_phylogenetic_tree_models, "phylogenetic-tree-models"),
                                         (find_biological_state_logic_models, "biological-state-logic-models"),
                                         (find_hess_reaction_balance_models, "hess-reaction-balance-models"),
                                         (find_intermolecular_property_models, "intermolecular-property-models")),
                                verify_order=True)
        if previous is not None:
            return previous
        # R28 only fills previously unproved requests. The new science readers
        # and any supplemental source derivation must agree on one candidate.
        new_proof = prior_expansion(readers=(
            (find_scientific_scalar_models_r28, "scientific-scalar-r28"),
            (find_scientific_question_first_r28, "scientific-question-first-r28"),
            (find_inverse_scientific_r28, "scientific-inverse-r28"),
            (find_composite_scientific_r28, "scientific-composite-r28")), verify_order=True)
        if references:
            from .reference_reasoning import prove_extended_reference_relations
            fact = prove_extended_reference_relations(question, choices, references)
            reverse = prove_extended_reference_relations(question, tuple(reversed(choices)), references)
            if fact is not None or reverse is not None:
                if fact is None or reverse is None or (fact.index, fact.law, fact.conclusion, fact.trace, fact.direct) != (
                        len(choices)-1-reverse.index, reverse.law, reverse.conclusion, reverse.trace, reverse.direct):
                    return None
                if new_proof is not None and new_proof.index != fact.index:
                    return None
                if new_proof is None:
                    return _proof(question, choices, fact.index, fact.law, fact.conclusion, kind="reference", trace=fact.trace)
        if new_proof is not None:
            return new_proof
        # All previously accepted calculations and reference proofs keep
        # precedence. The R29 readers supplement previously unresolved inputs.
        previous = prior_expansion(readers=(
            (find_scientific_scalar_models_r29, "scientific-scalar-r29"),
            (find_scientific_question_first_r29, "scientific-question-first-r29"),
            (find_composite_scientific_r29, "scientific-composite-r29"),
            (find_dimensional_system_r29, "scientific-dimensional-system-r29"),
            (find_comparative_physical_r29, "scientific-comparative-r29")), verify_order=True)
        if previous is not None:
            return previous
        natural = prior_expansion(readers=(
            (find_scientific_natural_r30, "scientific-natural-r30"),), verify_order=True)
        if natural is None:
            # R31 may fill only complete non-application of R30. In
            # particular a rejected or order-dependent earlier proposal must
            # not be converted into an answer by a later reader.
            if prior_observations[-1][1]:
                return None
            natural = _expansion_proof(question,choices,readers=(
                (find_scientific_natural_r31, "scientific-natural-r31"),), verify_order=True)
            if natural is None:
                try:
                    if (tuple(find_scientific_natural_r31(question,choices)) or
                            tuple(find_scientific_natural_r31(question,tuple(reversed(choices))))):
                        return None
                except (ArithmeticError,ValueError,TypeError,IndexError,re.error):
                    return None
                natural = _expansion_proof(question,choices,readers=(
                    (find_scientific_natural_r32, "scientific-natural-r32"),), verify_order=True)
                if natural is None:
                    try:
                        if (tuple(find_scientific_natural_r32(question,choices)) or
                                tuple(find_scientific_natural_r32(question,tuple(reversed(choices))))):
                            return None
                    except (ArithmeticError,ValueError,TypeError,IndexError,re.error):
                        return None
                    natural = _expansion_proof(question,choices,readers=(
                        (find_scientific_natural_r33, "scientific-natural-r33"),), verify_order=True)
                    if natural is None:
                        try:
                            if (tuple(find_scientific_natural_r33(question,choices)) or
                                    tuple(find_scientific_natural_r33(question,tuple(reversed(choices))))):
                                return None
                        except (ArithmeticError,ValueError,TypeError,IndexError,re.error):
                            return None
                        natural = _expansion_proof(question,choices,readers=(
                            (find_scientific_natural_r34, "scientific-natural-r34"),), verify_order=True)
                        if natural is None:
                            try:
                                if (tuple(find_scientific_natural_r34(question,choices)) or
                                        tuple(find_scientific_natural_r34(question,tuple(reversed(choices))))):
                                    return None
                            except (ArithmeticError,ValueError,TypeError,IndexError,re.error):
                                return None
                            natural = _expansion_proof(question,choices,readers=(
                                (find_scientific_natural_r35, "scientific-natural-r35"),), verify_order=True)
                            if natural is None:
                                try:
                                    if (tuple(find_scientific_natural_r35(question,choices)) or
                                            tuple(find_scientific_natural_r35(question,tuple(reversed(choices))))):
                                        return None
                                except (ArithmeticError,ValueError,TypeError,IndexError,re.error):
                                    return None
                                natural = _expansion_proof(question,choices,readers=(
                                    (find_scientific_natural_r36, "scientific-natural-r36"),), verify_order=True)
                                if natural is None:
                                    return None
            try:
                if (tuple(find_scientific_natural_r30(question,choices)) or
                        tuple(find_scientific_natural_r30(question,tuple(reversed(choices))))):
                    return None
            except (ArithmeticError,ValueError,TypeError,IndexError,re.error):
                return None
        else:
            # R30's own valid observation is not an *earlier* conflicting
            # observation; keep the original R30 precondition unchanged.
            prior_observations.pop()
        if additional_observations or not _no_prior_expansion_candidate(question,choices,prior_observations):
            return None
        reverse_choices=tuple(reversed(choices))
        if legacy_result(question,reverse_choices) is not None:
            return None
        if ir.手順 is None:
            if verified_calculation(question,reverse_choices,_collect=True):
                return None
            reverse_kernel=self.HDSコンパイラ.問題コンパイル束(question,reverse_choices)
            reverse_observations=[]
            if _additional_proof(reverse_kernel,question,reverse_choices,
                                 observations=reverse_observations) is not None or reverse_observations:
                return None
        return natural

    def 選択実行(self, 問合せ, 選択肢, *, _同入力基準=None, **kwargs):
        choices = tuple(選択肢)
        kernel = kwargs.get("カーネル正本")
        if kernel is None:
            kernel = self.HDSコンパイラ.問題コンパイル束(問合せ, choices)
            kwargs["カーネル正本"] = kernel
        # This closure belongs to one invocation and never mutates the frozen core.
        # A verified typed proposition has the same proposal/verification
        # boundary as a computed proof; unlike overlap, it must identify an
        # explicit source witness and survive the candidate-order check.
        references = tuple(kwargs.get("初期参照", ()))
        proposal = self.module_action(kernel, 問合せ, choices, references=references)
        if proposal is not None:
            baseline = _同入力基準
            if proposal.value_kind == "reference":
                # A direct assertion already accepted by the ordinary HDS
                # is not an added scientific inference. Preserve the exact
                # baseline contract, including reasons and evidence. Derived
                # proofs and independently evidenced corrections still use
                # the specialist's existing verification boundary.
                if baseline is None:
                    baseline = super().選択実行(問合せ, choices, **kwargs)
                if (baseline.終端.value == "COMMIT" and
                        baseline.状態.成果辞書().get(回答成果名) == ascii_uppercase[proposal.index]):
                    from .reference_reasoning import prove_reference_relations
                    source = prove_reference_relations(問合せ, choices, references)
                    if source is not None and source.direct:
                        return baseline
            return self._execute_with_science(問合せ, choices, proposal, kwargs, baseline)
        if _同入力基準 is not None:
            return _同入力基準
        return super().選択実行(問合せ, choices, **kwargs)

    def _execute_with_science(self, question, choices, proof, kwargs, baseline=None):
        # Both the proof and the terminal choice belong to this sealed input.
        # No independent adapter return or global runtime monkeypatch.
        # Match the canonical selection path's residual shadow contract, with
        # an extra restriction: a residual tied to a coordinate remains blocking.
        # This step never asserts that a pronoun's antecedent has been recovered.
        unresolved = frozenset(
            f"HDS残差:{item.種別}:{item.理由}"
            for item in kwargs["カーネル正本"].コア入力.残差
            if item.種別 == "未解共参照" and not item.影響参照
        )

        def propose(_state):
            return HDS作用結果(HDS作用状態.成立, 追加状態=frozenset({PROPOSED}),
                              成果=((PROOF, asdict(proof)),),
                              理由=(f"SCIENCE_LAW:{proof.law}",))

        def verify(state):
            value = state.成果辞書().get(PROOF)
            if value != asdict(proof) or self.module_action(kwargs["カーネル正本"], question, choices, references=tuple(kwargs.get("初期参照", ())) if proof.value_kind == "reference" else ()) != proof:
                return HDS作用結果(HDS作用状態.保留, 理由=("SCIENCE_PROOF_MISMATCH",))
            shadow = frozenset(state.残差) & unresolved
            return HDS作用結果(HDS作用状態.成立,
                              追加状態=frozenset({選択閉包状態}),
                              解消残差=shadow,
                              成果=((回答成果名, ascii_uppercase[proof.index]),
                                  (入力残差影成果名, tuple(sorted(shadow)))),
                              理由=("SCIENCE_UNIQUE_PROOF_VERIFIED",))

        # Supplied references are retained; a source proof is recomputed against
        # the same original records before acceptance.
        from minidora.HDS選択継承循環 import 参照成果名
        candidate = self.実行(
            question, 目的=("選択問題を閉包する",), 要求状態=(選択閉包状態,),
            カーネル正本=kwargs["カーネル正本"],
            初期成果={参照成果名: tuple(kwargs.get("初期参照", ()))},
            追加作用=(
                HDS関数作用("nanoDora/science/propose", propose, 出力状態=(PROPOSED,),
                          生成成果=(PROOF,), 根拠=(proof.law,)),
                HDS関数作用("nanoDora/science/verify", verify, 入力状態=(PROPOSED,),
                          出力状態=(選択閉包状態,), 読取成果=(PROOF,),
                          解消対象=tuple(sorted(unresolved)), 生成成果=(回答成果名, 入力残差影成果名)),
            ),
        )
        if candidate.終端.value == "COMMIT" and candidate.状態.成果辞書().get(回答成果名) is not None:
            return candidate
        if baseline is not None:
            return baseline
        return super().選択実行(question, choices, **kwargs)

