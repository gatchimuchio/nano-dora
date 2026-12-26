# SPDX-License-Identifier: Apache-2.0
"""Coordination chemistry, solid-state structure and bonding models."""
from mmlu_r30s_common import make_graph
G=make_graph("coordination_solids_r30","""
coordination complex^^inorganic chemical structure^central metal atom or ion|central metal ion;surrounded by ligands|coordinated ligands^component=metal center;component=ligands
coordination number^^coordination property^number of donor atoms|counts directly bound ligand atoms;attached to central atom|bound to metal center^characteristic=count of directly bound donor atoms
ligand^^coordination species^electron pair donor|donates electron pair;coordinates to central metal|binds central metal atom^function=bind metal center
monodentate ligand^^ligand class^one donor atom|single coordinating atom;one binding site on metal|coordinates through one atom^characteristic=one donor atom
bidentate ligand^^ligand class^two donor atoms|two coordinating atoms;binds same metal center at two sites|two attachments to one metal^characteristic=two donor atoms
polydentate ligand^^ligand class^multiple donor atoms|several coordinating atoms;multiple attachments to same metal|binds through multiple sites^characteristic=multiple donor atoms
chelating ligand^^ligand class^multiple coordinating groups|more than one donor atom;forms ring with metal center|metal-containing chelate ring^product=chelate ring
ambidentate ligand^^ligand class^two alternative donor atoms|different possible donor atoms;coordinates through one at a time|alternative linkage sites^characteristic=alternative donor atom
bridging ligand^^ligand class^ligand connects two metal centers|binds more than one metal;shared between coordination centers|bridges metals^function=connect metal centers
linkage isomerism^^coordination isomerism^ambidentate ligand|alternative donor atoms;different atom bonded to metal|changes ligand attachment atom^cause=alternative ligand linkage
ionization isomerism^^coordination isomerism^coordinated ligand and counterion exchange|inner sphere and outer sphere swap;different ions produced in solution|changes released counterion^characteristic=counterion-ligand interchange
coordination isomerism^^coordination isomerism^complex cation and complex anion|both ions coordination complexes;redistribution of ligands between metal centers|ligands exchanged between complex ions^characteristic=ligand redistribution
cis-trans coordination isomerism^^coordination isomerism^same ligand connectivity|same coordination bonds;ligands adjacent or opposite|different relative positions of ligands^characteristic=adjacent versus opposite ligands
fac-mer isomerism^^coordination isomerism^octahedral complex with three equivalent ligands|ma3b3 octahedral arrangement;same triangular face or meridional plane|facial versus meridional^characteristic=facial versus meridional arrangement
crystal field splitting^^bonding model phenomenon^metal d orbitals split in energy|d orbital energy separation;electric field of ligands|ligand electrostatic field^cause=ligand field
high spin complex^^coordination electronic state^small crystal field splitting|splitting smaller than pairing energy;maximizes unpaired electrons|more unpaired electrons^characteristic=larger number of unpaired electrons
low spin complex^^coordination electronic state^large crystal field splitting|splitting exceeds pairing energy;electrons pair in lower orbitals|fewer unpaired electrons^characteristic=smaller number of unpaired electrons
spectrochemical series^^coordination ordering^ligands ordered by field strength|order of ligand field splitting;weak and strong field ligands|relative splitting energies^function=compare ligand field strength
paramagnetism^^magnetic response^unpaired electrons|permanent microscopic magnetic moments;weak attraction to magnetic field|positive magnetic susceptibility^characteristic=unpaired electron response
diamagnetism^^magnetic response^induced magnetic moment opposes applied field|induced opposing magnetization;weak repulsion by magnetic field|negative magnetic susceptibility^characteristic=negative magnetic susceptibility
ferromagnetism^^magnetic ordering^parallel ordering of neighboring moments|aligned magnetic moments;spontaneous magnetization|magnetic domain formation^characteristic=spontaneous magnetization
antiferromagnetism^^magnetic ordering^neighboring magnetic moments antiparallel|opposite spin alignment;equal opposing contributions|net magnetization cancels^characteristic=opposite equal magnetic ordering
ferrimagnetism^^magnetic ordering^opposing magnetic sublattices|antiparallel magnetic moments;unequal opposing moments|nonzero net magnetization^characteristic=opposite unequal magnetic ordering
crystal lattice^^solid-state structure^periodic array of equivalent points|regular repeating points;translational symmetry|repetition by translation^characteristic=periodic arrangement
unit cell^^solid-state structure^repeating spatial element|repeating cell;translation reconstructs lattice|tiles crystal lattice^function=represent periodic lattice
primitive unit cell^^solid-state structure^one lattice point per cell|contains one equivalent lattice point;minimum translational cell volume|smallest repeating translational volume^characteristic=one lattice point
body-centered cubic lattice^bcc lattice^solid-state lattice^cubic corner points|lattice points at cube corners;additional body center point|lattice point at cube center^characteristic=two lattice points per conventional cell
face-centered cubic lattice^fcc lattice^solid-state lattice^cubic corner points|lattice points at cube corners;additional face center points|points centered on six faces^characteristic=four lattice points per conventional cell
hexagonal close packing^hcp structure^packing arrangement^ab ab layer stacking|abab stacked layers;close-packed hexagonal layers|hexagonal close-packed layers^characteristic=abab layer stacking
cubic close packing^ccp structure^packing arrangement^abc abc layer stacking|abcabc layer stacking;close-packed planes form cubic symmetry|cubic close-packed arrangement^characteristic=abcabc layer stacking
tetrahedral interstice^^solid-state void^surrounded by four packed spheres|four nearest spheres;tetrahedral geometry|corners of tetrahedron^characteristic=four neighboring spheres
octahedral interstice^^solid-state void^surrounded by six packed spheres|six nearest spheres;octahedral geometry|vertices of octahedron^characteristic=six neighboring spheres
schottky defect^^crystal point defect^paired ionic vacancies|missing cation and anion;maintains charge neutrality|stoichiometric vacancy formation^characteristic=ionic vacancy pair
frenkel defect^^crystal point defect^ion leaves normal lattice site|displaced ion;occupies interstitial site|vacancy-interstitial pair^characteristic=vacancy-interstitial pair
miller indices^^crystallographic notation^reciprocals of plane intercepts|reciprocal axis intercepts;integer triplet labels crystal planes|indices of lattice plane^function=label crystal plane orientation
bragg diffraction^^crystallographic phenomenon^scattering from periodic crystal planes|diffraction by lattice planes;path difference integer wavelengths|constructive interference condition^function=determine interplanar spacing
amorphous solid^^solid class^lacks long-range periodic order|no long-range crystalline order;short-range atomic order may remain|local structural order^characteristic=no long-range periodicity
band gap^^electronic structure property^energy interval without allowed states|forbidden energy range;between valence and conduction bands|separates occupied and conducting bands^unit=electronvolt
intrinsic semiconductor^^semiconductor class^undoped pure semiconductor|no intentional dopants;equal electron and hole density|equal carrier concentrations^characteristic=equal electron and hole densities
n-type semiconductor^^semiconductor class^donor doping|donor impurities;electrons are majority carriers|electron majority carrier^carrier=electrons
p-type semiconductor^^semiconductor class^acceptor doping|acceptor impurities;holes are majority carriers|hole majority carrier^carrier=holes
""")
infer=G.infer
