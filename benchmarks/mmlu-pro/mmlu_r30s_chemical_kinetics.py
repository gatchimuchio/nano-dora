# SPDX-License-Identifier: Apache-2.0
"""General chemical kinetics, equilibria and electrochemical observations."""
from mmlu_r30s_common import make_graph
G=make_graph("chemical_kinetics_r30","""
reaction rate^^chemical kinetic quantity^change in concentration|change in amount per volume;per unit time|time derivative^unit=mole per liter per second
rate law^^chemical kinetic model^reaction rate expression|rate equation;depends on reactant concentrations|concentration powers^function=relate rate to concentrations
rate constant^^chemical kinetic quantity^proportionality factor in rate law|coefficient in rate expression;temperature dependent|depends on temperature^part of=rate law
reaction order^^chemical kinetic quantity^exponent of concentration in rate law|sum of concentration exponents;experimentally determined|deduced from kinetic measurements^characteristic=rate-law exponents
zero-order reaction^^chemical kinetic model^rate independent of reactant concentration|constant rate;linear concentration decay with time|straight line concentration versus time^characteristic=concentration-independent rate
first-order reaction^^chemical kinetic model^rate proportional to reactant concentration|first power of concentration;constant half-life|exponential concentration decay^characteristic=constant half-life
second-order reaction^^chemical kinetic model^rate proportional to square of one concentration|second power of reactant concentration;linear reciprocal concentration versus time|inverse concentration plot^characteristic=second-order concentration dependence
molecularity^^elementary reaction quantity^number of reacting entities|count of participating molecules;single elementary step|individual elementary event^characteristic=elementary event reactant count
elementary reaction^^reaction mechanism^single microscopic reaction step|single molecular event;no intermediate steps|one elementary event^characteristic=single reaction step
reaction intermediate^^reaction mechanism species^formed in one elementary step|produced by one step;consumed in later step|consumed subsequently^characteristic=generated and consumed in mechanism
transition state^^reaction mechanism feature^energy maximum along reaction coordinate|saddle point on potential energy surface;unstable activated configuration|transient activated arrangement^characteristic=energy barrier configuration
activation energy^^chemical kinetic quantity^energy barrier for reaction|activation barrier;arrhenius exponential temperature dependence|temperature sensitivity of rate constant^unit=joule per mole
arrhenius equation^^chemical kinetic model^exponential of negative activation energy over rt|exponential temperature dependence;pre-exponential factor|frequency factor^function=relate rate constant to temperature
catalyst^^reaction modifier^increases reaction rate|changes reaction pathway to accelerate reaction;regenerated during reaction|not consumed overall^function=accelerate reaction without overall consumption
catalytic cycle^^reaction mechanism^sequence of catalytic transformations|catalyzed reaction steps;regenerates original catalyst|catalyst returned^product=regenerated catalyst
reaction quotient^^equilibrium quantity^ratio of product activities to reactant activities|mass action expression;current nonequilibrium state|evaluated at current composition^function=compare current composition with equilibrium
equilibrium constant^^equilibrium quantity^ratio of equilibrium activities|mass action ratio at equilibrium;fixed temperature|temperature dependent constant^characteristic=equilibrium composition ratio
le chatelier principle^^equilibrium principle^equilibrium system subjected to perturbation|disturbance of chemical equilibrium;shifts to oppose change|partially counteracts disturbance^function=predict equilibrium response
solubility product^ksp^equilibrium constant^sparingly soluble ionic compound|solid dissolves into ions;product of ionic activities|equilibrium activity product^function=describe dissolution equilibrium
common ion effect^^equilibrium effect^shared ion added|addition of ion already present;decreased solubility of sparingly soluble salt|suppressed dissolution equilibrium^effect=decrease dissolution
acid dissociation constant^ka^acid equilibrium quantity^acid ionization equilibrium|proton dissociation;ratio of equilibrium activities|conjugate base and hydronium activities^function=characterize acid strength
base dissociation constant^kb^base equilibrium quantity^base accepts proton from water|base protonation in water;hydroxide production equilibrium|hydroxide equilibrium activity^function=characterize base strength
conjugate acid-base pair^^acid base relationship^species differ by one proton|one proton difference;interconverted by proton transfer|related by protonation^characteristic=one proton difference
amphiprotic species^^acid base class^can donate proton|acts as proton donor;can accept proton|acts as proton acceptor^characteristic=donates and accepts protons
strong electrolyte^^solution solute class^nearly complete dissociation in solution|essentially complete ionization;conducts electricity through ions|mobile dissolved ions^characteristic=near-complete ion formation
weak electrolyte^^solution solute class^partial ionization|incomplete dissociation;equilibrium between ions and neutral species|mixture of molecules and ions^characteristic=partial ion formation
titration equivalence point^^titration concept^stoichiometric amount of titrant|reactants in stoichiometric proportion;analyte fully reacted stoichiometrically|chemical equivalence^characteristic=stoichiometric equivalence
titration endpoint^^titration concept^experimentally observed stopping point|indicator change detected;color change or instrumental signal|measurable endpoint signal^characteristic=observed endpoint
colligative property^^solution property^depends on number of dissolved particles|depends on solute particle concentration;independent of particle chemical identity in ideal limit|not identity of solute^characteristic=particle-number dependence
vapor pressure lowering^^colligative property^nonvolatile solute|dissolved nonvolatile substance;reduced solvent vapor pressure|decreases vapor pressure^effect=lower solvent vapor pressure
boiling point elevation^^colligative property^nonvolatile dissolved solute|dissolved solute particles;higher boiling temperature|boiling point increases^effect=increase boiling temperature
freezing point depression^^colligative property^dissolved solute particles|solute in solvent;lower freezing temperature|decrease in freezing point^effect=decrease freezing temperature
osmotic pressure^^colligative property^semipermeable membrane|membrane permeable to solvent;pressure needed to stop osmosis|prevents net solvent flow^unit=pascal
raoult law^^solution model^partial vapor pressure|solvent vapor pressure;mole fraction times pure vapor pressure|proportional to liquid mole fraction^function=predict ideal solution vapor pressure
henry law^^solution model^dissolved gas concentration|gas solubility in liquid;proportional to gas partial pressure|linear relation to partial pressure^function=relate gas solubility to pressure
galvanic cell^voltaic cell^electrochemical cell^spontaneous redox reaction|thermodynamically favorable redox;electrical energy produced|converts chemical energy to electricity^function=generate electrical energy
electrolytic cell^^electrochemical cell^externally applied electric energy|electric current supplied;drives nonspontaneous redox|unfavorable redox reaction^function=drive nonspontaneous chemical reaction
anode^^electrochemical electrode^oxidation occurs|site of oxidation;electrode surface|electrochemical electrode^function=oxidation
cathode^^electrochemical electrode^reduction occurs|site of reduction;electrode surface|electrochemical electrode^function=reduction
salt bridge^^electrochemical component^connects half cells ionically|ionic connection between compartments;maintains electroneutrality|allows ion migration^function=maintain electroneutrality
nernst equation^^electrochemical model^electrode potential depends on composition|potential under nonstandard conditions;logarithm of reaction quotient|logarithmic activity correction^function=determine nonstandard electrode potential
electrochemical series^^electrochemical ordering^standard reduction potentials|tabulated half-cell potentials;ordered relative to reference electrode|relative tendency to be reduced^function=compare reduction tendency
""")
infer=G.infer
