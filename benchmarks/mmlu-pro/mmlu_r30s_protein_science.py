# SPDX-License-Identifier: Apache-2.0
"""Protein biology, structural levels, spectroscopy and sorting principles."""
from mmlu_r30s_common import make_graph
G=make_graph("protein_science_r30","""
primary protein structure^^protein structural level^linear amino acid sequence|order of amino acids;covalent peptide bonds|amino acids joined by peptide bonds^component=peptide bonds
secondary protein structure^^protein structural level^local backbone conformation|regular local folding;backbone hydrogen bonding|hydrogen bonds between peptide groups^component=hydrogen bonds
tertiary protein structure^^protein structural level^three-dimensional fold of one polypeptide|single chain overall folding;side-chain interactions|interactions among amino acid side chains^characteristic=fold of a single polypeptide
quaternary protein structure^^protein structural level^multiple polypeptide subunits|more than one polypeptide chain;assembly into functional complex|subunit interactions^component=polypeptide subunits
alpha helix^^protein secondary structure^right-handed backbone coil|helical peptide backbone;hydrogen bond from residue i to i plus four|backbone hydrogen bonding four residues apart^part of=secondary protein structure
beta sheet^^protein secondary structure^extended peptide strands|extended polypeptide strands;hydrogen bonds between strands|interstrand hydrogen bonding^part of=secondary protein structure
beta turn^^protein secondary structure^reversal of polypeptide direction|changes chain direction;four consecutive residues|often four amino acids^function=reverse chain direction
disulfide bond^^protein crosslink^oxidation of two cysteines|cysteine residues form linkage;covalent sulfur-sulfur bond|sulfur sulfur linkage^component=cysteine
hydrophobic effect^^protein folding force^nonpolar groups cluster|hydrophobic residues aggregate;reduces exposed nonpolar surface|limits contact with water^function=promote burial of nonpolar surfaces
protein denaturation^^protein folding process^loss of native conformation|unfolding of folded protein;primary sequence generally retained|peptide bonds usually intact^effect=loss of native structure
chaperonin^^protein folding machinery^barrel-shaped protein assembly|caged folding chamber;atp-dependent folding assistance|isolates unfolded substrate^function=assist protein folding
molecular chaperone^^protein folding machinery^binds exposed hydrophobic surfaces|recognizes unfolded polypeptides;prevents inappropriate aggregation|assists folding^function=assist protein folding
prion^^protein conformational state^misfolded protein conformation|abnormal protein fold;templates conversion of normal protein|self-propagating conformation^characteristic=templated protein misfolding
intrinsically disordered protein^idp^protein structural class^lacks stable tertiary fold|no fixed tertiary structure;conformational ensemble|dynamic collection of conformations^characteristic=conformational heterogeneity
globular protein^^protein structural class^compact folded shape|roughly spherical tertiary fold;often water-soluble|typically soluble^characteristic=compact tertiary fold
fibrous protein^^protein structural class^elongated filamentous structure|long fiber-like molecules;mechanical support|structural strength^function=structural support
collagen triple helix^^protein structure^three polypeptide chains wind together|three intertwined chains;glycine at every third position|gly-x-y repeats^component=collagen chains
keratin^^fibrous protein^intermediate filament protein|intermediate filaments;hair and nails|epithelial structural support^component=intermediate filaments
elastin^^matrix protein^crosslinked elastic fibers|elastic fiber network;recoil after stretching|elastic recoil^function=elastic recoil
proteoglycan^^extracellular matrix molecule^core protein|protein core;glycosaminoglycan chains|covalent gags^component=glycosaminoglycans
glycoprotein^^conjugated protein^covalently attached oligosaccharides|attached carbohydrate chains;protein backbone|polypeptide component^component=carbohydrate
lipoprotein particle^^supramolecular complex^lipid core|hydrophobic lipid core;apolipoproteins at surface|protein-containing shell^function=transport hydrophobic lipids in water
signal peptide^^protein targeting sequence^short amino-terminal sequence|n-terminal signal sequence;targets secretory pathway|recognition by signal recognition particle^target=endoplasmic reticulum
nuclear localization signal^nls^protein targeting sequence^basic amino acid-rich motif|lysine and arginine rich sequence;importin recognition|nuclear import receptor^target=nucleus
mitochondrial targeting sequence^^protein targeting sequence^amphipathic amino-terminal helix|amphipathic n-terminal helix;recognition by mitochondrial import machinery|mitochondrial import^target=mitochondrion
signal recognition particle^srp^ribonucleoprotein complex^recognizes nascent signal peptide|recognizes emerging signal sequence;targets ribosome to er|directs translation complex to endoplasmic reticulum^target=endoplasmic reticulum
ubiquitination^ubiquitylation^protein modification^covalent attachment of ubiquitin|ubiquitin conjugation;target protein lysine|isopeptide linkage^product=ubiquitin-conjugated protein
phosphorylation^^protein modification^addition of phosphate group|transfer of phosphate;kinase catalysis|protein kinase^product=phosphoprotein
dephosphorylation^^protein modification^removal of phosphate group|hydrolysis of phosphate ester;phosphatase catalysis|protein phosphatase^opposite=phosphorylation
n-linked glycosylation^^protein modification^oligosaccharide attached to asparagine|glycan linked to asparagine;occurs initially in endoplasmic reticulum|er glycosylation^target=asparagine
o-linked glycosylation^^protein modification^sugar attached to hydroxyl group|glycan linked through oxygen;serine or threonine|serine or threonine residues^target=serine or threonine
acetylation^^protein modification^transfer of acetyl group|addition of acetyl moiety;acetyltransferase catalysis|acetyl-coa donor^input=acetyl-coa
lipidation^^protein modification^covalent attachment of lipid|lipid moiety linked to protein;promotes membrane association|anchors proteins to membrane^effect=membrane association
zymogen^proenzyme^protein precursor^inactive enzyme precursor|inactive precursor of enzyme;proteolytic activation|cleavage activates enzyme^characteristic=inactive precursor
isoenzyme^isozyme^enzyme class^distinct molecular forms|different molecular structures;catalyze same reaction|same catalytic reaction^characteristic=same reaction
apoenzyme^^enzyme component^protein portion of enzyme|enzyme protein component;without required cofactor|lacks its cofactor^component=protein
holoenzyme^^enzyme complex^enzyme protein with cofactor|apoenzyme plus cofactor;catalytically competent complex|complete enzyme complex^component=apoenzyme;component=cofactor
coenzyme^^enzyme cofactor^organic nonprotein molecule|organic cofactor;participates in enzyme-catalyzed reaction|assists catalysis^function=assist catalysis
prosthetic group^^protein cofactor^nonprotein component|cofactor;firmly bound to protein|tightly bound to enzyme^characteristic=tightly bound
protein domain^^polypeptide structural unit^discrete folding unit|independently folding region;within a larger polypeptide|part of protein chain^part of=protein
""")
infer=G.infer
