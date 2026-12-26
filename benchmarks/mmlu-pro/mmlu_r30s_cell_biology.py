# SPDX-License-Identifier: Apache-2.0
"""Cell division, organellar trafficking, cytoskeleton and membrane biology."""
from mmlu_r30s_common import make_graph
G = make_graph("cell_biology_r30", """
prophase^^cell cycle stage^chromatin condenses|chromosome condensation;mitotic spindle begins forming|spindle assembly begins^part of=mitosis
prometaphase^^cell cycle stage^nuclear envelope breaks down|nuclear envelope fragmentation;kinetochores attach to spindle microtubules|spindle attaches to kinetochores^part of=mitosis
metaphase^^cell cycle stage^chromosomes align|chromosomes line up;equatorial plate|metaphase plate^part of=mitosis
anaphase^^cell cycle stage^sister chromatids separate|chromatids segregate;opposite poles|opposite spindle poles^part of=mitosis
telophase^^cell cycle stage^nuclear envelopes reform|nuclear membrane reappears;chromosomes decondense|chromatin decondenses^part of=mitosis
cytokinesis^^cell division process^cytoplasm divides|division of the cytoplasm;daughter cells form|separate daughter cells^function=partition cytoplasm
g1 phase^gap 1 phase^interphase stage^precedes dna synthesis|before s phase;cell growth|cell enlarges^part of=interphase
s phase^synthesis phase^interphase stage^dna synthesis|dna replication;chromosome duplication|sister chromatids form^part of=interphase
g2 phase^gap 2 phase^interphase stage^after dna synthesis|follows s phase;preparation for mitosis|precedes mitosis^part of=interphase
g0 phase^quiescent state^cell cycle state^withdrawal from cell cycle|outside active cell cycle;nondividing cells|quiescent cells^characteristic=withdrawal from proliferation
cyclin^^regulatory protein^periodic protein abundance|cyclic concentration;activates cyclin-dependent kinase|binds cdk^target=cyclin-dependent kinase
cyclin-dependent kinase^cdk^protein kinase^cyclin binding|cyclin-dependent activation;phosphorylates regulatory proteins|protein phosphorylation^function=regulate cell cycle transitions
spindle assembly checkpoint^^cell cycle checkpoint^kinetochore attachment|unattached kinetochore;delays anaphase|blocks chromatid separation^function=ensure chromosome attachment
kinetochore^^chromosome structure^protein complex at centromere|centromeric protein complex;spindle microtubule attachment|binds microtubules^location=centromere
centrosome^^cellular structure^microtubule organizing center|organizes microtubules;pericentriolar material|centriole pair^function=organize microtubules
centriole^^cellular structure^nine triplets of microtubules|nine microtubule triplets;cylindrical body|short cylinder^component=microtubules
actin filament^microfilament^cytoskeletal polymer^polymerized actin|actin subunits;cell contractility|cell cortex|cell motility^component=actin
intermediate filament^^cytoskeletal polymer^rope-like protein fibers|rope-like fibers;mechanical strength|resistance to tensile stress^function=provide tensile strength
microtubule^^cytoskeletal polymer^hollow cylindrical polymer|hollow tubes;tubulin heterodimers|alpha and beta tubulin^component=tubulin
kinesin^^motor protein^microtubule based motor|microtubule motor;atp-driven cargo transport|hydrolyzes atp for movement;usually plus end directed|typically plus-end directed^function=move cargo along microtubules
cytoplasmic dynein^^motor protein^microtubule based motor|microtubule motor;minus end directed|minus-end-directed transport^function=retrograde intracellular transport
myosin ii^^motor protein^actin based motor|actin-binding motor;muscle contraction|contractile ring^function=generate contractile force
tight junction^zonula occludens^cell junction^paracellular barrier|seals intercellular space;claudin proteins|occludin proteins^function=restrict paracellular movement
adherens junction^zonula adherens^cell junction^cadherin-mediated adhesion|cadherin adhesion;linked to actin|actin cytoskeleton attachment^component=cadherin;component=actin
desmosome^macula adherens^cell junction^spot adhesion|spotlike adhesion;intermediate filament anchorage|linked to intermediate filaments;desmoglein|desmocollin^function=provide intercellular mechanical attachment
hemidesmosome^^cell junction^links epithelial cell to basal lamina|anchors cells to basement membrane;integrins bind extracellular matrix|integrin-based adhesion^function=anchor epithelium to basal lamina
gap junction^^cell junction^connexons|connexin channels;direct passage of small molecules|intercellular ion flow^component=connexins;function=direct intercellular communication
integrin^^cell adhesion receptor^alpha and beta subunits|heterodimeric receptor;binds extracellular matrix|cell-matrix adhesion^target=extracellular matrix
cadherin^^cell adhesion protein^calcium-dependent adhesion|requires extracellular calcium;homophilic cell adhesion|cell to cell adhesion^function=cell-cell adhesion
clathrin^^vesicle coat protein^triskelion structure|three-legged protein;coated pits|coated vesicles^function=form coated transport vesicles
copi coat^^vesicle coat^retrograde golgi trafficking|golgi to endoplasmic reticulum;vesicle coat complex|coated transport vesicles^direction=golgi to endoplasmic reticulum
copii coat^^vesicle coat^endoplasmic reticulum to golgi|er-to-golgi transport;export vesicle budding|coat assembly^direction=endoplasmic reticulum to golgi
snare protein^^membrane fusion protein^vesicle and target membrane|opposing membranes;zippering protein complex|complex formation draws membranes together^function=mediate membrane fusion
proteasome^^protein complex^ubiquitin tagged substrates|polyubiquitinated substrates;proteolysis in cytosol|protein degradation^function=degrade marked proteins
autophagy^^cellular turnover process^engulfed cytoplasmic material|encapsulation of organelles;lysosomal degradation|fusion with lysosome^function=recycle cellular components
apoptosis^^cell death mechanism^regulated cell death|programmed cell death;caspase activation|cell shrinkage;membrane blebbing|apoptotic bodies^effect=programmed cell removal
necrosis^^cell death mechanism^cell swelling|organelle swelling;plasma membrane rupture|loss of membrane integrity^effect=release of intracellular constituents
endoplasmic reticulum stress response^unfolded protein response^cell stress process^misfolded proteins in er|unfolded proteins in endoplasmic reticulum;chaperone induction|translational attenuation^stimulus=unfolded proteins
caveola^^membrane invagination^flask-shaped plasma membrane pit|flask-shaped invagination;caveolin proteins|caveolin-rich membrane^component=caveolin
fluid mosaic model^^membrane model^phospholipid bilayer;laterally mobile proteins|lateral movement of membrane proteins^component=phospholipid bilayer
""")
infer = G.infer
