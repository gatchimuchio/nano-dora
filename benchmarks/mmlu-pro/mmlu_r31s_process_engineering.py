# SPDX-License-Identifier: Apache-2.0
"""Chemical, environmental and process engineering unit operations."""
from mmlu_r30s_common import make_graph
G=make_graph("process_engineering_r31","""
batch reactor^^reactor class^reactants loaded then processed for time interval;no continuous inlet or outlet during reaction phase^characteristic=finite batch operation
continuous stirred tank reactor^cstr^reactor class^continuous feed and continuous product withdrawal;ideal contents perfectly mixed^characteristic=well mixed continuous operation
plug flow reactor^pfr^reactor class^fluid moves as ideal plugs along reactor;no axial mixing in ideal model^characteristic=ideal axial plug transport
packed bed reactor^^reactor class^fluid flows through stationary solid particles;reaction occurs on or within packed catalyst^component=stationary packed particles
fluidized bed reactor^^reactor class^upward flowing fluid suspends solid particles;bed behaves similarly to fluid^characteristic=suspended particle bed
residence time distribution^^reactor model^distribution of elapsed times spent by fluid elements;tracer response characterizes nonideal flow^function=describe reactor mixing and flow history
chemical conversion fraction^^reactor quantity^amount reactant consumed relative to initial or feed amount;tracks disappearance of specified reactant^unit=dimensionless
chemical reaction selectivity^^reactor quantity^desired product formation compared with undesired reaction or reactant basis;quantifies product preference^characteristic=desired reaction preference
chemical reaction yield^^reactor quantity^actual desired product relative to theoretical or feed basis;accounts for achieved production^unit=dimensionless
material balance^^process analysis^accounts for material entering and leaving control volume;includes accumulation and generation or consumption^function=conserve material inventory
energy balance^^process analysis^accounts for energy flows across control boundary;includes work heat and storage^function=conserve energy
process recycle^^process topology^returns downstream stream to earlier unit;reuses unconverted material or control fluid^function=return material to upstream unit
process purge^^process topology^withdraws portion of recycle loop;prevents inert or impurity accumulation^function=limit impurity accumulation
process bypass^^process topology^diverts some feed around unit operation;mixes bypassed stream with processed outlet^characteristic=parallel untreated path
flash separation^^separation operation^partial vaporization of multicomponent liquid;equilibrium vapor and liquid removed separately^function=separate by single equilibrium stage
fractional distillation^^separation operation^repeated vapor liquid contacting stages;separates components using relative volatility^function=separate by volatility differences
rectifying section^^distillation region^located above feed stage;reflux contacts rising vapor to enrich more volatile components^location=above column feed
stripping section^^distillation region^located below column feed;ascending vapor removes volatile material from liquid^location=below column feed
reflux ratio^^distillation parameter^liquid returned to column divided by distillate product;controls stage separation tradeoff^unit=dimensionless
azeotrope^^phase equilibrium feature^vapor and liquid compositions equal;boils at constant composition under specified pressure^characteristic=equal vapor and liquid composition
relative volatility^^distillation parameter^ratio of vapor liquid equilibrium ratios for component pair;measures ease of volatility separation^unit=dimensionless
gas absorption^^separation operation^solute transferred from gas into contacting liquid;dissolves selected gaseous species^function=remove gas solute into liquid
gas stripping^^separation operation^volatile solute transferred out of liquid;contacting gas carries removed component^function=remove volatile liquid solute
liquid liquid extraction^^separation operation^solute distributes between immiscible liquid phases;solvent selectively partitions target^function=separate by liquid phase partition
solid liquid leaching^^separation operation^soluble component removed from solid by contacting solvent;dissolved species transferred into liquid^function=extract soluble solid constituent
adsorption separation^^separation operation^solute binds to solid adsorbent surface;selective surface affinity separates mixture^function=separate by surface affinity
pressure swing adsorption^^separation operation^adsorbent preferentially retains gas at elevated pressure;depressurization regenerates adsorbent^characteristic=pressure cycling
temperature swing adsorption^^separation operation^adsorbed species retained at lower temperature;heating promotes desorption and regeneration^characteristic=temperature cycling
reverse osmosis^^membrane separation^pressure greater than osmotic pressure applied;solvent permeates semipermeable membrane against osmotic tendency^function=remove dissolved solutes from water
microfiltration^^membrane separation^pressure driven relatively larger membrane pores;retains suspended particles and many microorganisms^function=remove suspended particulate matter
nanofiltration^^membrane separation^pressure driven membrane intermediate selectivity;retains many multivalent ions and small organic molecules^function=selectively reject multivalent solutes
coagulation water treatment^^water treatment operation^destabilizes colloidal particles;reduces electrostatic repulsion using treatment agents^function=destabilize suspended colloids
flocculation water treatment^^water treatment operation^gentle mixing promotes collision of destabilized particles;larger settleable aggregates form^product=flocs
activated sludge process^^wastewater treatment^aerated microbial suspension metabolizes dissolved organics;biomass separated after biological conversion^function=biologically oxidize organic contaminants
trickling filter^^wastewater treatment^wastewater passes over attached microbial biofilm;porous media supports biological growth^function=degrade organics using attached biomass
anaerobic digestion^^waste treatment^microbial degradation without molecular oxygen;converts organic matter into methane and carbon dioxide^product=biogas
sludge dewatering^^waste treatment^removes water from residual sludge;reduces sludge volume before handling^function=reduce sludge water content
thermal evaporation unit^^separation operation^vaporizes volatile solvent using heat;concentrates low volatility solute in residual liquid^function=concentrate solution
crystallization process^^separation operation^solid crystals form from supersaturated solution or melt;purifies through preferential lattice incorporation^product=solid crystals
drying operation^^separation operation^removes liquid moisture from solid material;heat or gas flow supports evaporation^function=remove moisture
""")
infer=G.infer
