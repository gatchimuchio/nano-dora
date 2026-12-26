# SPDX-License-Identifier: Apache-2.0
"""Thermodynamic systems, state variables, process models and phase concepts."""
from mmlu_r30s_common import make_graph
G=make_graph("thermodynamics_r30","""
open thermodynamic system^^thermodynamic system^exchanges matter with surroundings|mass crosses boundary;may exchange energy|energy crosses boundary^characteristic=mass exchange
closed thermodynamic system^^thermodynamic system^fixed amount of matter|no mass exchange;can exchange energy|permits heat or work transfer^characteristic=no mass exchange
isolated thermodynamic system^^thermodynamic system^no mass exchange|fixed mass;no energy exchange|neither heat nor work crosses boundary^characteristic=no exchange of mass or energy
intensive property^^thermodynamic property^independent of amount of substance|does not scale with system size;temperature and pressure|temperature or pressure^characteristic=independent of system size
extensive property^^thermodynamic property^depends on total quantity of matter|scales with system size;volume and internal energy|mass and volume^characteristic=additive with system size
specific property^^thermodynamic property^extensive property divided by mass|property per unit mass;intensive quantity|independent of total mass^characteristic=per unit mass
state function^^thermodynamic function^determined by state|depends only on current state;independent of path|path independent^characteristic=path independence
path function^^thermodynamic quantity^depends on process path|path dependent;heat and work|heat or work^characteristic=path dependence
internal energy^^thermodynamic state function^microscopic kinetic and potential energies|sum of microscopic energies;state property|depends only on state^unit=joule
enthalpy^^thermodynamic state function^internal energy plus pressure-volume product|u plus pv;useful in constant-pressure processes|constant pressure heat transfer^unit=joule
entropy^^thermodynamic state function^reversible heat divided by absolute temperature|integral of reversible heat over temperature;dispersal of energy|number of accessible microstates^unit=joule per kelvin
helmholtz free energy^^thermodynamic potential^internal energy minus temperature times entropy|u minus ts;constant temperature and volume|fixed temperature and volume^unit=joule
gibbs free energy^^thermodynamic potential^enthalpy minus temperature times entropy|h minus ts;constant temperature and pressure|fixed temperature and pressure^unit=joule
chemical potential^^thermodynamic potential^partial molar gibbs energy|molar derivative of gibbs energy;constant temperature pressure and other amounts|composition derivative^function=describe transfer equilibrium
zeroth law of thermodynamics^^thermodynamic law^thermal equilibrium is transitive|mutual thermal equilibrium;basis for temperature measurement|defines common temperature^function=establish temperature comparison
first law of thermodynamics^^thermodynamic law^conservation of energy|energy conservation;relates heat work and internal energy|energy balance^characteristic=energy conservation
second law of thermodynamics^^thermodynamic law^entropy of isolated system cannot decrease|isolated system entropy is nondecreasing;direction of spontaneous processes|irreversibility constraint^characteristic=entropy nondecrease
third law of thermodynamics^^thermodynamic law^perfect crystal|perfect crystalline substance;entropy approaches zero at absolute zero|zero entropy at zero kelvin^characteristic=entropy limit at absolute zero
isothermal process^^thermodynamic process^constant temperature|temperature remains fixed;heat may be exchanged|heat exchange possible^characteristic=constant temperature
isobaric process^^thermodynamic process^constant pressure|pressure remains fixed;volume may change|volume change possible^characteristic=constant pressure
isochoric process^isometric process^thermodynamic process^constant volume|volume remains fixed;zero pressure-volume work|no boundary work^characteristic=constant volume
adiabatic process^^thermodynamic process^no heat transfer|zero heat exchange;work can change internal energy|temperature may change^characteristic=no heat transfer
isentropic process^^thermodynamic process^constant entropy|entropy remains fixed;reversible adiabatic idealization|ideal reversible adiabatic process^characteristic=constant entropy
reversible process^^thermodynamic process^infinitesimal driving gradients|quasistatic limiting process;restores system and surroundings|exactly reversible without net changes^characteristic=no net entropy production
irreversible process^^thermodynamic process^finite gradients or dissipation|dissipative process;positive entropy generation|produces entropy^effect=entropy generation
polytropic process^^thermodynamic process^pressure times volume to a constant exponent|pv raised to n is constant;fixed polytropic exponent|constant process exponent^characteristic=power law between pressure and volume
carnot cycle^^heat engine cycle^two reversible isotherms|two isothermal processes;two reversible adiabats|two isentropic processes^characteristic=reversible heat engine cycle
rankine cycle^^heat engine cycle^pump and boiler|feedwater pumping;steam turbine and condenser|vapor expansion and condensation^component=boiler;component=condenser
brayton cycle^^heat engine cycle^isentropic compression and expansion|reversible compressor and turbine;constant-pressure heat addition and rejection|two isobaric heat transfers;gas turbine cycle|continuous flow heat engine model^characteristic=gas turbine ideal cycle
otto cycle^^heat engine cycle^two isentropic processes|isentropic compression and expansion;constant-volume heat addition|isochoric heat input^characteristic=ideal spark ignition cycle
diesel cycle^^heat engine cycle^isentropic compression and expansion|two isentropic processes;constant-pressure heat addition|isobaric heat input;reciprocating compression ignition model|piston engine idealization^characteristic=ideal compression ignition cycle
heat engine^^thermal machine^cyclic device receives heat at high temperature|absorbs heat from hot reservoir;produces net work|rejects waste heat^function=convert some heat to work
heat pump^^thermal machine^transfers heat to higher temperature reservoir|delivers heat to warm space;requires net work input|work-driven cycle^function=deliver heat to warm reservoir
refrigerator^^thermal machine^extracts heat from cold reservoir|removes heat from low-temperature region;requires work input|work-driven refrigeration^function=remove heat from cold reservoir
critical point of a fluid^^phase boundary feature^liquid-vapor coexistence curve ends|end of vapor-liquid boundary;liquid and vapor become indistinguishable|density difference vanishes^effect=liquid and vapor indistinguishability
triple point^^phase boundary feature^three phases coexist|solid liquid and vapor in equilibrium;unique temperature and pressure|particular temperature-pressure combination^characteristic=three-phase equilibrium
latent heat^^phase transition energy^energy absorbed or released during phase change|heat of phase transition;temperature remains constant at coexistence|constant temperature during equilibrium transition^unit=joule
sensible heat^^thermal energy transfer^temperature changes|changes material temperature;without phase transition|no phase change^characteristic=temperature change
specific heat capacity^^thermodynamic property^heat per unit mass|energy per unit mass;per unit temperature change|temperature increment^unit=joule per kilogram kelvin
thermal expansion coefficient^^thermodynamic property^fractional dimension change|fractional volume or length change;per unit temperature change|temperature derivative^unit=per kelvin
""")
infer=G.infer
