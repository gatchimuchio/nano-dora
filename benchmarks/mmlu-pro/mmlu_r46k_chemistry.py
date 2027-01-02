# SPDX-License-Identifier: Apache-2.0
ROWS="""
Aufbau principle|electronic structure principle|characteristic=lower energy orbitals filled first in ground state model|target=electron configuration construction
Hund rule|electronic structure principle|characteristic=degenerate orbitals singly occupied with parallel spin before pairing|target=ground state orbital occupation
valence electron|atomic electron category|characteristic=outer electrons involved in bonding|target=chemical reactivity and bonding properties
core electron|atomic electron category|location=inner occupied electron shells|characteristic=generally less involved in chemical bonding
shielding effect|atomic structure concept|characteristic=other electrons reduce effective nuclear attraction|target=electron binding within multielectron atom
atomic radius|atomic property|characteristic=effective size of atom under defined measure|target=periodic atomic size trends
ionic radius|ionic property|characteristic=effective dimension of ion in material|target=relative ionic sizes
isoelectronic species|electronic structure category|characteristic=equal total electron count|target=comparison of related electron configurations
principal quantum number|atomic orbital quantum number|target=orbital shell and energy scale|characteristic=positive integer index
azimuthal quantum number|atomic orbital quantum number|target=orbital angular momentum magnitude|characteristic=integer from zero to shell index minus one
magnetic quantum number|atomic orbital quantum number|target=orbital angular momentum projection|characteristic=integer values between opposite angular momentum indices
spin magnetic quantum number|atomic orbital quantum number|target=electron spin projection|characteristic=two values plus or minus one half
orbital node|atomic orbital concept|characteristic=wavefunction equals zero at locus|target=zero probability density regions
radial node|orbital node category|characteristic=spherical surface with wavefunction zero|target=radial wavefunction oscillation
angular node|orbital node category|characteristic=wavefunction vanishes along angular geometry|target=orbital direction dependent zeros
antibonding orbital|molecular orbital type|characteristic=population tends to weaken net bond|component=destructive orbital combination
bonding molecular orbital|molecular orbital type|characteristic=population tends to stabilize net bond|component=constructive atomic orbital combination
nonbonding orbital|molecular orbital type|characteristic=electron occupancy contributes little to bond order|target=localized or symmetry noninteracting orbitals
HOMO|molecular orbital category|characteristic=highest energy occupied molecular orbital|target=occupied frontier orbital
LUMO|molecular orbital category|characteristic=lowest energy unoccupied molecular orbital|target=available frontier orbital
paramagnetism|magnetic material behavior|characteristic=weak positive magnetic susceptibility often from unpaired electrons|target=magnetic field response
diamagnetism|magnetic material behavior|characteristic=induced magnetization opposes applied field|target=negative magnetic susceptibility
VSEPR theory|molecular geometry model|characteristic=electron domains arrange to reduce repulsion|target=molecular geometry prediction
tetrahedral molecular geometry|molecular geometry|component=four bonding directions around central atom|characteristic=ideal angles about one hundred nine degrees
trigonal planar molecular geometry|molecular geometry|component=three bonding directions in one plane|characteristic=ideal angles one hundred twenty degrees
trigonal pyramidal molecular geometry|molecular geometry|component=three bonds and lone pair in common model|characteristic=pyramidal arrangement of bonded atoms
octahedral molecular geometry|molecular geometry|component=six bonds in octahedral arrangement|characteristic=ideal adjacent angles ninety degrees
trigonal bipyramidal molecular geometry|molecular geometry|component=two axial and three equatorial bonds|characteristic=two distinct site types
square planar molecular geometry|molecular geometry|component=four coplanar bonding directions|characteristic=adjacent bond angles ninety degrees
seesaw molecular geometry|molecular geometry|component=four bonding domains and one equatorial lone pair|characteristic=distorted trigonal bipyramidal electron arrangement
T shaped molecular geometry|molecular geometry|component=three bonds and two lone pairs in VSEPR case|characteristic=three atoms arranged like letter T
polar molecule|molecular polarity category|characteristic=nonzero permanent net electric dipole|target=asymmetric charge distribution
nonpolar molecule|molecular polarity category|characteristic=zero permanent net electric dipole|target=symmetry balanced charge distribution
lattice energy|ionic solid thermodynamic quantity|characteristic=energy change associated with gas ions and crystal|target=ionic lattice cohesion
Born Haber cycle|thermochemical construction|component=formation steps related by enthalpy conservation|function=estimates ionic lattice enthalpy
hydration enthalpy|solution thermodynamic quantity|characteristic=enthalpy change when gas ions become aqueous|target=ion water interaction energetics
solvation|solution formation process|characteristic=solvent surrounds and interacts with dissolved species|target=stabilization of solute in solvent
miscibility|solution property|characteristic=liquids mix homogeneously across proportions|target=mutual liquid solubility
ideal solution|solution model|characteristic=component activities equal mole fractions under reference convention|target=ideal solution thermodynamic behavior
activity coefficient|solution thermodynamic quantity|function=corrects concentration scale for nonideality|target=effective chemical activity
chemical potential|thermodynamic state quantity|characteristic=partial molar Gibbs free energy|target=mass transfer and chemical equilibrium
standard chemical potential|thermodynamic state quantity|characteristic=chemical potential at specified standard state|target=reference state thermodynamic activity relation
reaction Gibbs energy|reaction thermodynamic quantity|characteristic=Gibbs energy derivative along reaction extent|target=instantaneous thermodynamic reaction direction
exergonic reaction|reaction energetics category|characteristic=negative Gibbs energy change for specified conditions|target=thermodynamic favorability at stated conditions
endergonic reaction|reaction energetics category|characteristic=positive Gibbs energy change for specified conditions|target=unfavorable uncoupled direction
exothermic reaction|reaction energetics category|characteristic=heat released at constant pressure conditions|target=negative reaction enthalpy
endothermic reaction|reaction energetics category|characteristic=heat absorbed at constant pressure conditions|target=positive reaction enthalpy
state function|thermodynamics concept|characteristic=change depends only on endpoint states|target=path independent thermodynamic property
path function|thermodynamics concept|characteristic=value depends on process route|component=heat and work in thermodynamics
reaction coordinate|chemical kinetics representation|characteristic=abstract progress variable along chemical transformation|target=energy profile through mechanism
rate determining step|chemical kinetics concept|characteristic=slow or controlling step in simplified mechanism|target=overall reaction rate dependence
elementary reaction|chemical reaction type|characteristic=single molecular event in mechanism|target=individual mechanistic transformation
molecularity|chemical kinetics quantity|characteristic=number reacting entities in elementary step|target=elementary event participation
Arrhenius equation|chemical kinetics equation|characteristic=rate constant depends exponentially on inverse temperature|target=temperature dependence of reaction kinetics
collision theory|chemical kinetics theory|characteristic=effective collisions require energy and orientation|target=microscopic origin of reaction rates
homogeneous catalysis|catalytic mechanism|characteristic=catalyst and reactants occupy same phase|target=single phase catalytic reaction
heterogeneous catalysis|catalytic mechanism|characteristic=catalyst occupies phase distinct from reactants|target=surface mediated catalytic processes
enzyme catalysis|catalytic mechanism|characteristic=biological macromolecule lowers reaction kinetic barrier|target=selective biochemical transformations
Michaelis Menten kinetics|enzyme kinetic model|characteristic=rate approaches maximum as substrate concentration rises|component=maximum rate and Michaelis constant
competitive inhibition|enzyme inhibition mechanism|characteristic=binds in competition with substrate in simple model|effect=increases apparent Michaelis constant with same maximum rate
uncompetitive inhibition|enzyme inhibition mechanism|characteristic=inhibitor binds enzyme substrate complex|effect=lowers apparent Michaelis constant and maximum velocity
noncompetitive inhibition|enzyme inhibition mechanism|characteristic=pure form binds free and substrate bound enzyme equally|effect=lowers maximum rate without changing Michaelis constant
allosteric regulation|enzyme regulation mechanism|characteristic=binding at regulatory site changes distant activity|target=coupled protein conformational state
cooperativity|molecular binding phenomenon|characteristic=binding occupancy alters affinity at other sites|target=interacting binding site responses
Hill coefficient|binding model parameter|characteristic=describes steepness of cooperative binding curve|target=apparent binding cooperativity
acid dissociation constant|acid base equilibrium quantity|characteristic=equilibrium constant for acid deprotonation|target=acid strength in specified medium
base dissociation constant|acid base equilibrium quantity|characteristic=equilibrium constant for base protonation in water|target=base strength via hydroxide formation
pKa|acid base equilibrium quantity|characteristic=negative logarithm of acid dissociation constant|target=logarithmic acid strength scale
pKb|acid base equilibrium quantity|characteristic=negative logarithm of base dissociation constant|target=logarithmic base strength scale
pH|acid base equilibrium quantity|characteristic=negative logarithm of hydrogen ion activity|target=acidity measurement scale
pOH|acid base equilibrium quantity|characteristic=negative logarithm of hydroxide ion activity|target=related alkalinity scale
Henderson Hasselbalch equation|acid base relationship|characteristic=pH equals pKa plus log base acid ratio under approximation|target=buffer composition and acidity
buffer capacity|solution property|characteristic=resistance to added acid or base|target=change in pH per added reagent amount
isoelectric point|acid base property|characteristic=pH of zero average net molecular charge|target=ampholyte charge balance
zwitterion|ionic species|characteristic=opposite internal charges with zero overall charge|target=internally charged molecules
chelate complex|coordination compound category|component=multidentate ligand binds same metal at multiple sites|characteristic=coordination ring formation
ligand|coordination chemistry entity|function=donates electron density to coordination center|target=metal or other central atom binding
coordination number|coordination chemistry quantity|characteristic=number of donor atoms linked to center|target=local coordination environment
denticity|coordination chemistry quantity|characteristic=number ligand donor sites attached to center|target=ligand binding multiplicity
crystal field splitting|coordination chemistry concept|characteristic=ligand field separates metal orbital energies|target=coordination dependent d orbital energies
high spin complex|coordination compound category|characteristic=electron pairing minimized for given d configuration|target=competition of splitting and pairing energies
low spin complex|coordination compound category|characteristic=electrons pair in lower orbitals before higher occupancy|target=large ligand field energetic splitting
"""
