# SPDX-License-Identifier: Apache-2.0
"""Typed cytoskeletal accessory proteins identities and mechanistic relations."""
from mmlu_r30s_common import make_graph
G=make_graph("cytoskeletal_accessory_proteins_r35", """
Arp2/3 complex^^cytoskeletal regulatory protein^branch nucleating actin protein complex;creates daughter filament from existing actin filament^characteristic=branch nucleating actin protein complex;function=creates daughter filament from existing actin filament
formin FH2 domain^^cytoskeletal regulatory protein^processive actin filament nucleator;promotes barbed end elongation^characteristic=processive actin filament nucleator;function=promotes barbed end elongation
profilin^^cytoskeletal regulatory protein^monomeric actin binding protein;promotes nucleotide exchange on globular actin^characteristic=monomeric actin binding protein;function=promotes nucleotide exchange on globular actin
cofilin^^cytoskeletal regulatory protein^GDP actin enriched filament binding protein;promotes filament severing and turnover^characteristic=GDP actin enriched filament binding protein;function=promotes filament severing and turnover
gelsolin^^cytoskeletal regulatory protein^calcium regulated actin severing protein;caps newly exposed barbed ends^characteristic=calcium regulated actin severing protein;function=caps newly exposed barbed ends
CapZ^^cytoskeletal regulatory protein^heterodimeric barbed end actin cap;controls extension of actin filament plus end^characteristic=heterodimeric barbed end actin cap;function=controls extension of actin filament plus end
tropomodulin^^cytoskeletal regulatory protein^pointed end actin capping protein;limits extension at actin filament minus end^characteristic=pointed end actin capping protein;function=limits extension at actin filament minus end
fascin^^cytoskeletal regulatory protein^actin bundling protein enriched in filopodia;crosslinks parallel filament bundles^characteristic=actin bundling protein enriched in filopodia;function=crosslinks parallel filament bundles
fimbrin^^cytoskeletal regulatory protein^compact actin crosslinker;organizes tightly spaced actin bundles^characteristic=compact actin crosslinker;function=organizes tightly spaced actin bundles
alpha actinin^^cytoskeletal regulatory protein^dimeric actin crosslinking protein;connects filaments in contractile assemblies^characteristic=dimeric actin crosslinking protein;function=connects filaments in contractile assemblies
filamin A^^cytoskeletal regulatory protein^large flexible actin crosslinker;organizes orthogonal actin networks^characteristic=large flexible actin crosslinker;function=organizes orthogonal actin networks
talin^^cytoskeletal regulatory protein^integrin cytoplasmic adaptor;links activated integrin to actin cytoskeleton^characteristic=integrin cytoplasmic adaptor;function=links activated integrin to actin cytoskeleton
vinculin^^cytoskeletal regulatory protein^force responsive adhesion plaque protein;reinforces mechanical coupling to actin^characteristic=force responsive adhesion plaque protein;function=reinforces mechanical coupling to actin
paxillin^^cytoskeletal regulatory protein^focal adhesion scaffold protein;recruits signaling proteins to adhesion sites^characteristic=focal adhesion scaffold protein;function=recruits signaling proteins to adhesion sites
ezrin^^cytoskeletal regulatory protein^ERM membrane cytoskeleton linker;connects plasma membrane proteins to cortical actin^characteristic=ERM membrane cytoskeleton linker;function=connects plasma membrane proteins to cortical actin
spectrin^^cytoskeletal regulatory protein^elongated cytoskeletal tetramer forming protein;supports submembrane mechanical lattice^characteristic=elongated cytoskeletal tetramer forming protein;function=supports submembrane mechanical lattice
ankyrin^^cytoskeletal regulatory protein^spectrin associated membrane adaptor;anchors selected transmembrane proteins^characteristic=spectrin associated membrane adaptor;function=anchors selected transmembrane proteins
desmin^^cytoskeletal regulatory protein^muscle intermediate filament protein;maintains alignment of myofibrillar structures^characteristic=muscle intermediate filament protein;function=maintains alignment of myofibrillar structures
nestin^^cytoskeletal regulatory protein^developmentally regulated intermediate filament;marks several progenitor cell populations^characteristic=developmentally regulated intermediate filament;function=marks several progenitor cell populations
lamin A^^cytoskeletal regulatory protein^nuclear intermediate filament protein;supports nuclear envelope architecture^characteristic=nuclear intermediate filament protein;function=supports nuclear envelope architecture
kinesin 1^^cytoskeletal regulatory protein^conventional plus end directed microtubule motor;transports selected cytoplasmic cargo outward^characteristic=conventional plus end directed microtubule motor;function=transports selected cytoplasmic cargo outward
dynactin^^cytoskeletal regulatory protein^multisubunit dynein regulator;supports processive cargo transport by dynein^characteristic=multisubunit dynein regulator;function=supports processive cargo transport by dynein
EB1^^cytoskeletal regulatory protein^microtubule growing end tracking protein;recruits other plus end tracking factors^characteristic=microtubule growing end tracking protein;function=recruits other plus end tracking factors
stathmin^^cytoskeletal regulatory protein^tubulin binding microtubule regulator;promotes microtubule destabilization^characteristic=tubulin binding microtubule regulator;function=promotes microtubule destabilization
katanin^^cytoskeletal regulatory protein^microtubule severing AAA ATPase;cuts polymerized microtubules^characteristic=microtubule severing AAA ATPase;function=cuts polymerized microtubules
spastin^^cytoskeletal regulatory protein^AAA family microtubule severing enzyme;remodels microtubule arrays^characteristic=AAA family microtubule severing enzyme;function=remodels microtubule arrays
TPX2^^cytoskeletal regulatory protein^spindle assembly associated protein;supports microtubule nucleation around chromosomes^characteristic=spindle assembly associated protein;function=supports microtubule nucleation around chromosomes
NuMA^^cytoskeletal regulatory protein^nuclear mitotic apparatus protein;organizes spindle poles during mitosis^characteristic=nuclear mitotic apparatus protein;function=organizes spindle poles during mitosis
centrin^^cytoskeletal regulatory protein^calcium binding centriole associated protein;participates in centriole associated structures^characteristic=calcium binding centriole associated protein;function=participates in centriole associated structures
""")
infer=G.infer
