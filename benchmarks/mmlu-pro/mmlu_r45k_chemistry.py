# SPDX-License-Identifier: Apache-2.0
# Symbols and proton numbers follow the ordered 118-element periodic table.
# Element identities are separate atomic entities, not generated quiz items.
ELEMENTS = """
H Hydrogen
He Helium
Li Lithium
Be Beryllium
B Boron
C Carbon
N Nitrogen
O Oxygen
F Fluorine
Ne Neon
Na Sodium
Mg Magnesium
Al Aluminium
Si Silicon
P Phosphorus
S Sulfur
Cl Chlorine
Ar Argon
K Potassium
Ca Calcium
Sc Scandium
Ti Titanium
V Vanadium
Cr Chromium
Mn Manganese
Fe Iron
Co Cobalt
Ni Nickel
Cu Copper
Zn Zinc
Ga Gallium
Ge Germanium
As Arsenic
Se Selenium
Br Bromine
Kr Krypton
Rb Rubidium
Sr Strontium
Y Yttrium
Zr Zirconium
Nb Niobium
Mo Molybdenum
Tc Technetium
Ru Ruthenium
Rh Rhodium
Pd Palladium
Ag Silver
Cd Cadmium
In Indium
Sn Tin
Sb Antimony
Te Tellurium
I Iodine
Xe Xenon
Cs Caesium
Ba Barium
La Lanthanum
Ce Cerium
Pr Praseodymium
Nd Neodymium
Pm Promethium
Sm Samarium
Eu Europium
Gd Gadolinium
Tb Terbium
Dy Dysprosium
Ho Holmium
Er Erbium
Tm Thulium
Yb Ytterbium
Lu Lutetium
Hf Hafnium
Ta Tantalum
W Tungsten
Re Rhenium
Os Osmium
Ir Iridium
Pt Platinum
Au Gold
Hg Mercury
Tl Thallium
Pb Lead
Bi Bismuth
Po Polonium
At Astatine
Rn Radon
Fr Francium
Ra Radium
Ac Actinium
Th Thorium
Pa Protactinium
U Uranium
Np Neptunium
Pu Plutonium
Am Americium
Cm Curium
Bk Berkelium
Cf Californium
Es Einsteinium
Fm Fermium
Md Mendelevium
No Nobelium
Lr Lawrencium
Rf Rutherfordium
Db Dubnium
Sg Seaborgium
Bh Bohrium
Hs Hassium
Mt Meitnerium
Ds Darmstadtium
Rg Roentgenium
Cn Copernicium
Nh Nihonium
Fl Flerovium
Mc Moscovium
Lv Livermorium
Ts Tennessine
Og Oganesson
"""
ROWS = """
atomic number|atomic quantity|component=number of protons in nucleus|function=identifies chemical element uniquely
mass number|atomic quantity|component=total protons plus neutrons|target=particular atomic nucleus
isotope|atomic species class|characteristic=same proton count different neutron count|target=atoms of same chemical element
isobar|atomic species class|characteristic=same total nucleon number|target=nuclides with different atomic numbers
isotone|atomic species class|characteristic=same number of nuclear neutrons|target=nuclides with different proton counts
cation|ionic species|characteristic=positive net electric charge|cause=electron deficiency relative to neutral atom
anion|ionic species|characteristic=negative net electric charge|cause=electron excess relative to neutral atom
ionic bond|chemical bonding type|cause=electrostatic attraction between opposite ionic charges|characteristic=stabilization of oppositely charged ions
covalent bond|chemical bonding type|characteristic=shared electron density between atoms|function=binds atoms through electronic interaction
metallic bond|chemical bonding type|component=metal centers with delocalized electrons|characteristic=extended collective electronic bonding
hydrogen bond|intermolecular interaction|component=polar donor hydrogen and acceptor site|characteristic=directional attractive noncovalent interaction
London dispersion force|intermolecular interaction|cause=correlated instantaneous electron distribution fluctuations|target=polarizable atoms and molecules
dipole dipole interaction|intermolecular interaction|cause=orientation dependent electrostatic dipole attraction|target=molecules with permanent dipole moments
electronegativity|chemical property|function=characterizes electron attraction in chemical bonds|target=bonded atomic center
electron affinity|atomic energy change|characteristic=energy associated with adding electron|target=isolated gaseous atomic species
first ionization energy|atomic energy quantity|function=measures removal energy for first electron|target=neutral gaseous atom
effective nuclear charge|atomic model quantity|component=nuclear charge reduced by shielding|target=electron in many electron atom
atomic orbital|quantum chemistry concept|characteristic=wavefunction describing atomic electronic state|target=single electron spatial state
hybrid orbital|chemical bonding model|component=linear combination of atomic orbitals|function=constructs directional local bonding orbitals
sigma bond|covalent bonding type|characteristic=axial symmetry about internuclear axis|component=overlap along bond direction
pi bond|covalent bonding type|characteristic=nodal plane contains internuclear axis|component=sideways orbital overlap
bond order|molecular bonding measure|characteristic=expresses effective number of bonds|function=characterizes bonding strength qualitatively
resonance structure|chemical representation|characteristic=same atomic positions different electron arrangement|function=represents contributors to delocalized bonding
formal charge|chemical bookkeeping concept|component=valence count minus assigned electrons|function=assigns charge within Lewis representation
oxidation state|chemical bookkeeping concept|characteristic=charge under ionic bond assignment convention|function=tracks electron transfer and oxidation accounting
oxidation|redox process|characteristic=oxidation state increases during transformation|effect=loss of electrons in elementary interpretation
reduction|redox process|characteristic=oxidation state decreases during transformation|effect=gain of electrons in elementary interpretation
oxidizing agent|redox reaction role|characteristic=accepts electrons from another species|effect=undergoes reduction in reaction
reducing agent|redox reaction role|characteristic=donates electrons to another species|effect=undergoes oxidation in reaction
electrolyte|solution chemistry concept|characteristic=produces mobile ions in solution|function=permits ionic electrical conduction
nonelectrolyte|solution chemistry concept|characteristic=does not appreciably produce ions|effect=solution lacks substantial added ionic conductivity
molarity|concentration quantity|component=moles solute per volume solution|unit=moles per liter
molality|concentration quantity|component=moles solute per mass solvent|unit=moles per kilogram
mole fraction|concentration quantity|component=species mole amount divided by total moles|unit=dimensionless quantity ratio
Raoult law|solution equilibrium relation|characteristic=ideal vapor pressure proportional to liquid mole fraction|target=component vapor pressure over ideal solution
Henry law|solution equilibrium relation|characteristic=dissolved gas concentration proportional to partial pressure|target=dilute gas liquid equilibrium
colligative property|solution property|characteristic=depends on concentration of dissolved particles|target=properties of dilute ideal solutions
osmotic pressure|colligative property|characteristic=pressure required to prevent net osmosis|target=selective membrane separating solutions
freezing point depression|colligative property|cause=dissolved solute lowers solvent chemical potential|effect=solution freezes below pure solvent temperature
boiling point elevation|colligative property|cause=solute lowers solvent vapor pressure|effect=solution boils above pure solvent temperature
solution saturation|phase equilibrium state|characteristic=dissolved solute at equilibrium solubility limit|target=specified temperature and solvent conditions
solubility product|equilibrium constant|characteristic=product of ionic activities at saturation|target=sparingly soluble ionic solid equilibrium
common ion effect|equilibrium phenomenon|cause=addition of ion shared by equilibrium species|effect=shifts dissolution or dissociation equilibrium
chemical equilibrium|reaction state|characteristic=forward and reverse reaction rates equal|effect=macroscopic composition stays constant
Le Chatelier principle|equilibrium heuristic|characteristic=system responds to applied equilibrium perturbation|function=predicts qualitative shift under changed conditions
reaction quotient|thermodynamic reaction quantity|component=activity product raised to stoichiometric powers|function=compares current composition with equilibrium
activation energy|reaction kinetics quantity|characteristic=energy barrier associated with reaction rate|target=reactant to transition pathway
catalyst|reaction kinetics role|characteristic=alternative pathway changes kinetic rate|effect=does not alter overall equilibrium constant
reaction order|kinetic rate law quantity|component=exponent of concentration in rate law|function=characterizes empirical concentration dependence
zero order kinetics|reaction kinetics class|characteristic=rate independent of reactant concentration|target=specified concentration range and mechanism
first order kinetics|reaction kinetics class|characteristic=rate proportional to reactant concentration|effect=ideal half life independent of starting concentration
second order kinetics|reaction kinetics class|characteristic=concentration exponents sum to two|target=empirical reaction rate equation
transition state|reaction energy concept|characteristic=high free energy configuration along pathway|location=near reaction barrier dividing surface
reaction intermediate|reaction mechanism concept|characteristic=formed then consumed in reaction mechanism|location=between elementary reaction steps
Brønsted acid|acid base species|function=donates a proton to another species|target=Brønsted base reaction partner
Brønsted base|acid base species|function=accepts a proton from another species|target=Brønsted acid reaction partner
Lewis acid|acid base species|function=accepts electron pair from donor|target=Lewis base electron pair
Lewis base|acid base species|function=donates electron pair to acceptor|target=Lewis acid electron deficient site
conjugate acid|acid base species|cause=base gains a proton|characteristic=related species differs by one proton
conjugate base|acid base species|cause=acid loses a proton|characteristic=related species differs by one proton
buffer solution|acid base system|component=weak acid base conjugate pair|function=resists moderate added acid or base
equivalence point|titration concept|characteristic=stoichiometric reaction amounts have been combined|target=analyte titrant reaction equivalence
indicator endpoint|titration concept|characteristic=observed indicator change signals titration completion|target=experimental surrogate for equivalence point
ester|organic functional group|component=carbonyl bonded to alkoxy oxygen|characteristic=carboxylic acid derivative connectivity
amide|organic functional group|component=carbonyl bonded directly to nitrogen|characteristic=carboxylic acid derivative connectivity
aldehyde|organic functional group|component=carbonyl carbon bearing hydrogen|characteristic=terminal carbonyl connectivity
ketone|organic functional group|component=carbonyl carbon linked to two carbons|characteristic=internal carbonyl connectivity
ether|organic functional group|component=oxygen connecting two organic carbon groups|characteristic=carbon oxygen carbon connectivity
alcohol|organic functional group|component=hydroxyl group attached to saturated carbon|characteristic=polar oxygen hydrogen linkage
phenol|organic functional group|component=hydroxyl group directly attached to aromatic ring|characteristic=aromatic hydroxyl connectivity
carboxylic acid|organic functional group|component=carbonyl and hydroxyl sharing carbon|characteristic=acidic carboxyl group connectivity
alkane|hydrocarbon class|characteristic=acyclic saturated carbon framework|component=carbon and hydrogen atoms
alkene|hydrocarbon class|characteristic=contains carbon carbon double bond|component=carbon and hydrogen atoms
alkyne|hydrocarbon class|characteristic=contains carbon carbon triple bond|component=carbon and hydrogen atoms
"""
