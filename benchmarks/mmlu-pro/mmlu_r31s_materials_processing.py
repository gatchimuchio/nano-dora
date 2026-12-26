# SPDX-License-Identifier: Apache-2.0
"""Engineering materials, processing and degradation mechanisms."""
from mmlu_r30s_common import make_graph
G=make_graph("materials_processing_r31","""
normalizing steel^^metallurgical heat treatment^heats steel into austenitic range;air cools to refine structure^effect=refined microstructure
quench hardening^^metallurgical heat treatment^rapid cooling from high temperature;suppresses diffusional transformation and may form martensite in steel^effect=harder microstructure
tempering steel^^metallurgical heat treatment^reheats previously hardened steel below transformation range;reduces brittleness while adjusting hardness^effect=improved toughness relative to as-quenched state
solution heat treatment^^metallurgical heat treatment^dissolves alloying precipitates at elevated temperature;quenching retains supersaturated solid solution^product=supersaturated solid solution
recovery metallurgy^^microstructural process^dislocations rearrange and annihilate upon heating;stored energy decreases without new strain free grains^effect=reduced stored deformation energy
grain growth^^microstructural process^average grain size increases at elevated temperature;boundary migration reduces total boundary energy^cause=grain boundary energy reduction
ferrite steel phase^^steel phase^body centered cubic iron phase;very low carbon solubility^characteristic=body centered cubic structure
bainite^^steel microstructure^forms from austenite at intermediate temperatures;fine ferritic structure with carbide or carbon-rich regions^characteristic=intermediate transformation microstructure
spheroidite^^steel microstructure^rounded carbide particles in ferritic matrix;obtained through long thermal exposure near subcritical range^component=spheroidal carbides
eutectoid transformation^^phase transformation^one solid phase transforms into two solids;occurs at specific equilibrium composition and temperature^characteristic=solid to two solid phases
eutectic transformation^^phase transformation^one liquid transforms simultaneously into two solids;specific composition and minimum melting point^characteristic=liquid to two solids
peritectic transformation^^phase transformation^liquid reacts with solid phase;forms new solid phase at equilibrium^characteristic=liquid plus solid to new solid
spinodal decomposition^^phase separation^composition fluctuations grow spontaneously;occurs within unstable region without nucleation barrier^characteristic=spontaneous compositional modulation
nucleation^^microstructural process^new phase embryos form;stable nuclei overcome interfacial energy barrier^function=initiate new phase
homogeneous nucleation^^nucleation type^nuclei form throughout parent phase;no preferential foreign surface lowers barrier^location=bulk parent phase
heterogeneous nucleation^^nucleation type^nuclei form at interfaces or defects;surface reduces effective nucleation barrier^location=interfaces or defects
dislocation climb^^deformation mechanism^edge dislocation moves perpendicular to slip plane;requires diffusion of vacancies or atoms^cause=atomic diffusion
dislocation glide^^deformation mechanism^dislocation moves within slip plane;driven by resolved shear stress^cause=resolved shear stress
mechanical twinning^^deformation mechanism^coordinated atomic shear reorients crystal region;mirror relationship across twin boundary^effect=crystal reorientation
fatigue crack initiation^^fatigue stage^repeated loading produces localized slip or stress concentration;small crack originates at weak location^cause=cyclic stress concentration
fatigue crack propagation^^fatigue stage^existing crack extends incrementally during load cycles;growth relates to cyclic stress intensity^characteristic=incremental cyclic crack growth
creep rupture^^high temperature failure mode^time dependent deformation under sustained stress;eventual failure after prolonged exposure^cause=prolonged creep deformation
stress relaxation^^time dependent mechanical response^fixed total strain applied;stress decreases with elapsed time^characteristic=decreasing stress at fixed strain
pitting corrosion^^corrosion mechanism^localized breakdown of protective film;deep narrow cavities develop^effect=localized pits
crevice corrosion^^corrosion mechanism^restricted electrolyte exchange in narrow gap;local chemistry differences promote attack^location=confined gaps
intergranular corrosion^^corrosion mechanism^preferential degradation along grain boundaries;boundary composition differs from grain interiors^location=grain boundaries
stress corrosion cracking^^corrosion mechanism^tensile stress present with susceptible material;corrosive environment promotes crack formation^cause=tensile stress and corrosive environment
cathodic protection^^corrosion control principle^protected surface made cathodic;electrochemical potential shifted to reduce oxidation^function=reduce metal corrosion
""")
infer=G.infer
