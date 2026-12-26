# SPDX-License-Identifier: Apache-2.0
"""Typed vesicle coat and fusion identities and mechanistic relations."""
from mmlu_r30s_common import make_graph
G=make_graph("vesicle_coat_and_fusion_r35", """
AP2 adaptor complex^^cellular trafficking protein^plasma membrane endocytic adaptor;links cargo recognition to clathrin recruitment^characteristic=plasma membrane endocytic adaptor;function=links cargo recognition to clathrin recruitment
AP1 adaptor complex^^cellular trafficking protein^trans Golgi sorting adaptor;selects cargo for Golgi endosome exchange^characteristic=trans Golgi sorting adaptor;function=selects cargo for Golgi endosome exchange
AP3 adaptor complex^^cellular trafficking protein^endosomal cargo sorting adaptor;directs selected cargo toward lysosome related organelles^characteristic=endosomal cargo sorting adaptor;function=directs selected cargo toward lysosome related organelles
dynamin 1^^cellular trafficking protein^neuronal large GTPase;mediates endocytic membrane neck scission^characteristic=neuronal large GTPase;function=mediates endocytic membrane neck scission
epsin^^cellular trafficking protein^endocytic ENTH domain protein;couples membrane curvature to clathrin coat assembly^characteristic=endocytic ENTH domain protein;function=couples membrane curvature to clathrin coat assembly
endophilin^^cellular trafficking protein^N BAR domain endocytic protein;binds curved membranes during vesicle formation^characteristic=N BAR domain endocytic protein;function=binds curved membranes during vesicle formation
amphiphysin^^cellular trafficking protein^BAR domain synaptic endocytosis protein;recruits dynamin to membrane necks^characteristic=BAR domain synaptic endocytosis protein;function=recruits dynamin to membrane necks
auxilin^^cellular trafficking protein^vesicle coat J domain cochaperone;recruits Hsc70 during clathrin uncoating^characteristic=vesicle coat J domain cochaperone;function=recruits Hsc70 during clathrin uncoating
Hsc70^^cellular trafficking protein^constitutive cytosolic Hsp70 family chaperone;uses ATP during clathrin cage disassembly^characteristic=constitutive cytosolic Hsp70 family chaperone;function=uses ATP during clathrin cage disassembly
COPII Sec23^^cellular trafficking protein^inner coat GTPase activating subunit;stimulates Sar1 GTP hydrolysis^characteristic=inner coat GTPase activating subunit;function=stimulates Sar1 GTP hydrolysis
COPII Sec24^^cellular trafficking protein^inner coat cargo recognition subunit;binds export signals in endoplasmic reticulum cargo^characteristic=inner coat cargo recognition subunit;function=binds export signals in endoplasmic reticulum cargo
COPII Sec13^^cellular trafficking protein^outer coat beta propeller component;associates with Sec31 in cage formation^characteristic=outer coat beta propeller component;function=associates with Sec31 in cage formation
COPII Sec31^^cellular trafficking protein^outer coat scaffold subunit;assembles cage around ER derived vesicles^characteristic=outer coat scaffold subunit;function=assembles cage around ER derived vesicles
Sar1 GTPase^^cellular trafficking protein^small GTPase of COPII pathway;inserts amphipathic helix into ER membrane^characteristic=small GTPase of COPII pathway;function=inserts amphipathic helix into ER membrane
Arf1 GTPase^^cellular trafficking protein^Golgi associated small GTP binding protein;recruits COPI coatomer on membrane^characteristic=Golgi associated small GTP binding protein;function=recruits COPI coatomer on membrane
Rab5 GTPase^^cellular trafficking protein^early endosomal Rab family member;organizes early endosome docking and fusion^characteristic=early endosomal Rab family member;function=organizes early endosome docking and fusion
Rab7 GTPase^^cellular trafficking protein^late endosomal Rab family member;supports late endosome lysosome trafficking^characteristic=late endosomal Rab family member;function=supports late endosome lysosome trafficking
Rab11 GTPase^^cellular trafficking protein^recycling endosome Rab family member;regulates membrane cargo recycling^characteristic=recycling endosome Rab family member;function=regulates membrane cargo recycling
Rab27 GTPase^^cellular trafficking protein^secretory granule associated Rab family member;regulates docking in regulated secretion^characteristic=secretory granule associated Rab family member;function=regulates docking in regulated secretion
EEA1^^cellular trafficking protein^FYVE domain early endosomal tether;binds Rab5 and phosphatidylinositol 3 phosphate^characteristic=FYVE domain early endosomal tether;function=binds Rab5 and phosphatidylinositol 3 phosphate
HOPS complex^^cellular trafficking protein^late endosomal multisubunit tether;promotes fusion with lysosomal membranes^characteristic=late endosomal multisubunit tether;function=promotes fusion with lysosomal membranes
CORVET complex^^cellular trafficking protein^early endosomal multisubunit tether;facilitates early endosome fusion^characteristic=early endosomal multisubunit tether;function=facilitates early endosome fusion
VAMP2^^cellular trafficking protein^synaptic vesicle R SNARE protein;forms fusion complex with target membrane SNAREs^characteristic=synaptic vesicle R SNARE protein;function=forms fusion complex with target membrane SNAREs
syntaxin 1^^cellular trafficking protein^presynaptic plasma membrane Qa SNARE;participates in synaptic vesicle fusion complex^characteristic=presynaptic plasma membrane Qa SNARE;function=participates in synaptic vesicle fusion complex
SNAP25^^cellular trafficking protein^palmitoylated neuronal SNARE protein;contributes two helices to neuronal fusion complex^characteristic=palmitoylated neuronal SNARE protein;function=contributes two helices to neuronal fusion complex
synaptotagmin 1^^cellular trafficking protein^synaptic vesicle C2 domain calcium sensor;couples calcium influx to rapid exocytosis^characteristic=synaptic vesicle C2 domain calcium sensor;function=couples calcium influx to rapid exocytosis
complexin^^cellular trafficking protein^presynaptic SNARE binding protein;regulates fusion competence and release timing^characteristic=presynaptic SNARE binding protein;function=regulates fusion competence and release timing
NSF^^cellular trafficking protein^AAA ATPase acting on SNARE complexes;drives disassembly of postfusion SNARE bundles^characteristic=AAA ATPase acting on SNARE complexes;function=drives disassembly of postfusion SNARE bundles
alpha SNAP^^cellular trafficking protein^soluble SNARE associated adaptor;recruits NSF to assembled SNARE complexes^characteristic=soluble SNARE associated adaptor;function=recruits NSF to assembled SNARE complexes
Munc18 1^^cellular trafficking protein^Sec1 Munc18 family neuronal protein;organizes syntaxin dependent SNARE assembly^characteristic=Sec1 Munc18 family neuronal protein;function=organizes syntaxin dependent SNARE assembly
""")
infer=G.infer
