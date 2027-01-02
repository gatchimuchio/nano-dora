# SPDX-License-Identifier: Apache-2.0
ROWS="""
engineering stress|mechanical quantity|characteristic=applied force divided by original area|target=nominal specimen loading intensity
true stress|mechanical quantity|characteristic=force divided by instantaneous cross section|target=current specimen loading intensity
true strain|mechanical quantity|characteristic=natural logarithm of length ratio|target=incrementally accumulated deformation
elastic limit|material mechanical property|characteristic=largest stress allowing fully recoverable deformation|target=boundary of reversible response
ultimate tensile strength|material mechanical property|characteristic=maximum engineering stress in tension test|target=peak nominal tensile bearing capacity
fracture strain|material mechanical property|characteristic=strain at material specimen breakage|target=deformation extent before failure
modulus of resilience|material mechanical property|characteristic=elastic energy density at yield under assumptions|target=recoverable energy before plastic deformation
strain energy density|mechanical quantity|characteristic=integral of stress over strain|target=deformation work per material volume
von Mises yield criterion|material failure criterion|characteristic=yield governed by distortion energy equivalent stress|target=ductile isotropic material yielding
Tresca yield criterion|material failure criterion|characteristic=yield linked to maximum shear stress|target=ductile yielding under multiaxial load
Mohr circle|stress analysis representation|component=normal and shear stress plotted geometrically|function=determines transformed stresses and principal values
principal stress|stress analysis quantity|characteristic=normal stress on plane of zero shear|target=extreme normal stress orientations
stress tensor|stress analysis representation|component=normal and shear components on coordinate faces|target=local multiaxial stress state
strain tensor|strain analysis representation|component=normal and shear deformation components|target=local infinitesimal deformation
plane stress|stress analysis approximation|characteristic=out of plane stress components negligible|target=thin loaded plate approximation
plane strain|strain analysis approximation|characteristic=out of plane strain components negligible|target=long restrained section approximation
Hooke law material relation|constitutive relationship|characteristic=stress proportional to strain in linear regime|target=linear elastic response
viscoelasticity|material constitutive behavior|characteristic=combines time dependent viscous and elastic response|target=rate dependent deformation
viscoplasticity|material constitutive behavior|characteristic=permanent deformation depends on time and rate|target=rate dependent irreversible strain
stress intensity factor|fracture mechanics quantity|characteristic=scales leading crack tip stress singularity|target=linear elastic crack loading
Griffith criterion|fracture mechanics principle|characteristic=crack growth balances energy release with fracture cost|target=brittle fracture energetics
fracture mode I|fracture loading mode|characteristic=crack faces separate in opening direction|target=normal tensile crack opening
fracture mode II|fracture loading mode|characteristic=crack faces slide within crack plane|target=in plane shear loading
fracture mode III|fracture loading mode|characteristic=crack faces shear out of plane|target=tearing shear loading
S N curve|fatigue representation|characteristic=stress amplitude related to cycles until failure|target=fatigue life under cyclic loading
endurance limit|fatigue property|characteristic=stress threshold for idealized infinite fatigue life in some materials|target=cyclic stress durability
creep rupture|material failure phenomenon|characteristic=time dependent deformation culminates in fracture|target=long duration loading failure
stress corrosion cracking|material degradation phenomenon|component=tensile stress and susceptible corrosive environment|effect=environment assisted crack growth
galvanic corrosion|corrosion mechanism|characteristic=electrically coupled dissimilar materials corrode differentially|target=anodic material dissolution
pitting corrosion|corrosion mechanism|characteristic=localized cavities develop on material surface|target=localized corrosion attack
passivation|corrosion concept|characteristic=protective surface film lowers dissolution rate|target=corrosion resistance in favorable environment
cathodic protection|corrosion control principle|characteristic=protected metal maintained as cathode|target=suppression of anodic dissolution
solidification|phase change process|characteristic=liquid transforms into solid structure|target=formation of solid material
nucleation|phase transformation process|characteristic=formation of stable new phase embryos|target=initial phase appearance
grain growth|material microstructure process|characteristic=grain boundaries migrate reducing total boundary energy|effect=average grain size increases
Hall Petch relation|material empirical relationship|characteristic=yield strength often rises as grains refine|target=grain boundary impediment to deformation
phase diagram|material equilibrium representation|component=phase stability regions versus thermodynamic variables|target=equilibrium material phases
eutectic transformation|phase transformation type|characteristic=liquid transforms into two solid phases|target=three phase invariant reaction
eutectoid transformation|phase transformation type|characteristic=one solid transforms into two solid phases|target=solid state invariant reaction
peritectic transformation|phase transformation type|characteristic=liquid and solid react into another solid|target=three phase reaction on cooling
lever rule|phase diagram calculation|function=computes phase fractions from composition tie line|target=two phase equilibrium mass fractions
ferrite|steel microstructure phase|characteristic=iron rich body centered cubic phase|target=low carbon solubility iron phase
austenite|steel microstructure phase|characteristic=iron rich face centered cubic phase|target=higher carbon solubility iron phase
cementite|steel microstructure phase|component=iron carbide Fe3C|characteristic=hard brittle carbide phase
pearlite|steel microstructure constituent|component=alternating ferrite and cementite lamellae|cause=eutectoid decomposition of austenite
martensite|steel microstructure constituent|characteristic=diffusionless transformation with supersaturated carbon|target=rapid cooling steel microstructure
bainite|steel microstructure constituent|component=ferritic structure with carbide or retained austenite arrangements|target=intermediate temperature austenite transformation
tempering|steel heat treatment concept|function=adjusts hardened steel toughness and hardness|target=previously hardened martensitic material
welding metallurgy|manufacturing process topic|characteristic=joining heat changes local material microstructure|target=joint and heat affected region behavior
heat affected zone|joining material region|location=adjacent base material near fusion zone|characteristic=properties altered by thermal cycle without melting
casting process|manufacturing process|characteristic=material solidifies within shaped mold|target=formation of near net geometry
forging|manufacturing process|characteristic=solid material shaped by compressive deformation|target=bulk metal shape and flow
extrusion|manufacturing process|characteristic=material forced through shaped opening|product=continuous section with defined profile
rolling process|manufacturing process|characteristic=material deformed between rotating rolls|target=thickness or section reduction
drawing process|manufacturing process|characteristic=material pulled through constricting die|target=wire or tube dimensional reduction
powder metallurgy|manufacturing process|component=powder compaction and thermal bonding|target=parts formed from particulate feedstock
sintering|manufacturing process|characteristic=particles bond and densify through thermal processes|target=consolidation without complete bulk melting
injection molding|manufacturing process|characteristic=molten polymer fills mold cavity under pressure|target=reproducible molded polymer parts
additive manufacturing|manufacturing process|characteristic=material added incrementally from digital geometry|target=layerwise or volume based part fabrication
selective laser sintering|additive manufacturing process|characteristic=focused energy consolidates selected powder regions|target=powder bed polymer or material fabrication
fused filament fabrication|additive manufacturing process|characteristic=extruded heated filament deposited in paths|target=layer based thermoplastic geometry
thermal expansion coefficient|material thermal property|characteristic=fractional dimensional change per temperature change|target=thermal strain response
Biot number|heat transfer dimensionless quantity|characteristic=internal conduction resistance relative to surface convection|target=lumped temperature approximation validity
Fourier number|heat transfer dimensionless quantity|characteristic=thermal diffusion time scaled by length squared|target=transient conduction progress
Grashof number|heat transfer dimensionless quantity|characteristic=ratio of buoyancy to viscous effects in model|target=natural convection behavior
Rayleigh number|heat transfer dimensionless quantity|component=Grashof number times Prandtl number|target=buoyancy driven heat transfer
lumped capacitance model|heat transfer approximation|characteristic=spatial temperature gradients treated negligible|target=transient uniform body temperature
finned surface|heat transfer component|function=increases area available for convective transfer|target=heat transfer between solid and fluid
counterflow heat exchanger|heat exchanger type|characteristic=fluids move in opposite streamwise directions|target=temperature driving force utilization
parallel flow heat exchanger|heat exchanger type|characteristic=fluids enter same end and move together|target=co current heat transfer
log mean temperature difference|heat exchanger quantity|characteristic=logarithmic average of terminal temperature differences|target=steady exchanger heat transfer driving force
thermodynamic entropy|thermodynamic state quantity|characteristic=state function linked to reversible heat transfer over temperature|target=thermal energy dispersal and irreversibility
enthalpy|thermodynamic state quantity|component=internal energy plus pressure volume product|target=flow system energy accounting
internal energy|thermodynamic state quantity|characteristic=molecular microscopic stored energy|target=energy state excluding bulk kinetic and potential
Gibbs free energy|thermodynamic state quantity|component=enthalpy minus temperature times entropy|target=equilibrium at fixed temperature and pressure
Helmholtz free energy|thermodynamic state quantity|component=internal energy minus temperature times entropy|target=equilibrium at fixed temperature and volume
isentropic process|thermodynamic process type|characteristic=entropy remains constant|target=ideal reversible adiabatic process
isothermal process|thermodynamic process type|characteristic=temperature remains constant|target=thermal condition during state change
isobaric process|thermodynamic process type|characteristic=pressure remains constant|target=pressure condition during state change
isochoric process|thermodynamic process type|characteristic=volume remains constant|target=volume constraint during state change
adiabatic process|thermodynamic process type|characteristic=no heat crosses system boundary|target=thermal energy exchange condition
Carnot cycle|thermodynamic ideal cycle|component=two reversible isothermal and two adiabatic processes|target=maximum ideal efficiency between reservoirs
"""
