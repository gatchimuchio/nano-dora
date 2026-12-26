# SPDX-License-Identifier: Apache-2.0
"""Explicit R30 graph registry; no benchmark item lookup."""
from mmlu_r30h_accounting import G as g0, infer as read0
from mmlu_r30h_art_architecture import G as g1, infer as read1
from mmlu_r30h_civil_law import G as g2, infer as read2
from mmlu_r30h_cognition import G as g3, infer as read3
from mmlu_r30h_economic_theory import G as g4, infer as read4
from mmlu_r30h_employment import G as g5, infer as read5
from mmlu_r30h_finance import G as g6, infer as read6
from mmlu_r30h_historical_asia import G as g7, infer as read7
from mmlu_r30h_historical_europe import G as g8, infer as read8
from mmlu_r30h_history_americas_africa import G as g9, infer as read9
from mmlu_r30h_literature_expanded import G as g10, infer as read10
from mmlu_r30h_marketing import G as g11, infer as read11
from mmlu_r30h_operations import G as g12, infer as read12
from mmlu_r30h_political_systems import G as g13, infer as read13
from mmlu_r30h_psychology_social import G as g14, infer as read14
from mmlu_r30s_cell_biology import G as g15, infer as read15
from mmlu_r30s_chemical_kinetics import G as g16, infer as read16
from mmlu_r30s_coordination_solids import G as g17, infer as read17
from mmlu_r30s_database_systems import G as g18, infer as read18
from mmlu_r30s_electrical_components import G as g19, infer as read19
from mmlu_r30s_evolution_systematics import G as g20, infer as read20
from mmlu_r30s_fluid_heat_machinery import G as g21, infer as read21
from mmlu_r30s_geophysics_soils import G as g22, infer as read22
from mmlu_r30s_human_body_systems import G as g23, infer as read23
from mmlu_r30s_manufacturing_structural import G as g24, infer as read24
from mmlu_r30s_mechanics_wave_physics import G as g25, infer as read25
from mmlu_r30s_meteorology_ocean import G as g26, infer as read26
from mmlu_r30s_microbiology import G as g27, infer as read27
from mmlu_r30s_molecular_methods import G as g28, infer as read28
from mmlu_r30s_network_systems import G as g29, infer as read29
from mmlu_r30s_optics_electromagnetism import G as g30, infer as read30
from mmlu_r30s_pathology_basics import G as g31, infer as read31
from mmlu_r30s_programming_theory import G as g32, infer as read32
from mmlu_r30s_protein_science import G as g33, infer as read33
from mmlu_r30s_quantum_atomic import G as g34, infer as read34
from mmlu_r30s_thermodynamics import G as g35, infer as read35
GRAPHS_R30=(g0,g1,g2,g3,g4,g5,g6,g7,g8,g9,g10,g11,g12,g13,g14,g15,g16,g17,g18,g19,g20,g21,g22,g23,g24,g25,g26,g27,g28,g29,g30,g31,g32,g33,g34,g35,)
GRAPH_READERS=(read0,read1,read2,read3,read4,read5,read6,read7,read8,read9,read10,read11,read12,read13,read14,read15,read16,read17,read18,read19,read20,read21,read22,read23,read24,read25,read26,read27,read28,read29,read30,read31,read32,read33,read34,read35,)
