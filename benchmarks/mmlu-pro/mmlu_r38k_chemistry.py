# SPDX-License-Identifier: Apache-2.0
"""Typed independent chemistry knowledge, not benchmark material."""

from mmlu_r30s_common import make_graph

G = make_graph("r38k_chemistry", """
Baldwin rules^^chemical concept^ring closure classification by ring size exo or endo and hybridization;estimates favorable cyclization geometries^function=classify geometrical favorability of ring closure;characteristic=ring-closure trajectory constraints
Felkin Anh model^^chemical concept^nucleophilic addition to chiral carbonyl with adjacent stereocenter;stereochemical approach controlled by substituent arrangement and trajectory^function=predict stereochemical outcome of carbonyl addition;characteristic=nonchelating stereocontrol model
chelate cooperativity^^chemical concept^multiple ligand binding interactions are energetically coupled;initial binding alters favorability of subsequent coordination^effect=change in subsequent coordination favorability;characteristic=coupled ligand binding
kinetic isotope fractionation^kinetic fractionation^chemical concept^isotopic species have different reaction rate constants;relative isotopic abundance shifts during reaction^cause=isotope-dependent reaction rates;effect=change in isotopic composition
isosbestic point^isosbestic wavelength^chemical concept^wavelength at which molar absorptivities of two absorbing species coincide;absorbance remains constant during interconversion under specified conservation conditions^location=absorption spectrum;characteristic=composition-independent absorbance at fixed total concentration
solvatochromism^solvatochromic shifts^chemical concept^absorption or emission band shifts with solvent environment;solvent stabilizes electronic states to different extents^cause=differential solvation of electronic states;effect=spectral shift
metachromasy^^chemical concept^spectral color changes when dye associates with macromolecular environment;dye aggregation alters absorption spectrum^cause=environment-dependent dye association;effect=change in spectral color
exciton coupling^exciton interaction^chemical concept^interaction between electronic transitions of nearby chromophores;splits or redistributes absorption bands^cause=coupled transition dipoles;effect=modified optical absorption
Jahn Teller distortion^^chemical concept^degenerate electronic state couples to nuclear coordinates;symmetry-lowering geometry removes electronic degeneracy^cause=electron-vibrational coupling;effect=lowered molecular symmetry
pseudo Jahn Teller effect^pseudo Jahn-Teller distortion^chemical concept^vibronic coupling between close electronic states;can destabilize a high symmetry nondegenerate configuration^cause=coupling of low-lying electronic states;effect=possible symmetry lowering
Berry pseudorotation^Berry rearrangement^chemical concept^five-coordinate trigonal bipyramidal geometry interchanges ligand positions;axial and equatorial sites exchange through concerted rearrangement^effect=interchange of axial and equatorial ligands;characteristic=fluxional coordination geometry
cis effect of square planar substitution^^chemical concept^orientation of neighboring ligand influences square planar ligand exchange;kinetic effects depend on geometric relationship to leaving group^characteristic=geometry dependent exchange kinetics;function=explain directional substitution preferences
Marcus inverted region^inverted electron transfer regime^chemical concept^electron transfer activation barrier increases with increasingly favorable driving force beyond optimum;reorganization energy defines the optimum free energy change^characteristic=nonmonotonic electron transfer rate;cause=driving force beyond activationless transfer condition
Franck Condon envelope^Franck-Condon profile^chemical concept^vibrational overlap weights electronic transition intensity;vertical electronic transition occurs before nuclear rearrangement^characteristic=overlap-controlled vibronic intensity;function=interpret vibronic spectral progression
spin crossover^^chemical concept^coordination compound switches between high and low spin electronic states;ligand field splitting and pairing energy compete^cause=competing ligand field and electron pairing energies;effect=change in spin multiplicity
conglomerate racemate^^chemical concept^racemic solid crystallizes as separate enantiomeric crystals;each individual crystal contains predominantly one enantiomer^characteristic=physical separation of enantiomeric crystal forms;component=enantiomeric crystals
pseudopolymorphism^^chemical concept^crystalline solids differ in included solvent molecules;crystal composition includes distinct solvates or hydrates^characteristic=solvent-dependent crystalline composition;component=incorporated solvent molecules
eutectic solidification^^chemical concept^liquid transforms into two solid phases at invariant point;reaction occurs at characteristic composition and temperature^product=two solid phases;characteristic=invariant phase transformation
""")
infer = G.infer
