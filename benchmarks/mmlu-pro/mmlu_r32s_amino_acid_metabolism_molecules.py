# SPDX-License-Identifier: Apache-2.0
"""Independent biochemical molecular identities and typed metabolic relationships."""
from mmlu_r30s_common import make_graph
G=make_graph("amino_acid_metabolism_molecules_r32","""
glycine^^proteinogenic amino acid^one hydrogen side chain;achiral alpha carbon^characteristic=achiral
alanine^^proteinogenic amino acid^methyl side chain;transaminates to pyruvate^product=pyruvate
valine^^proteinogenic amino acid^branched isopropyl side chain;essential hydrophobic residue^characteristic=branched chain
leucine^^proteinogenic amino acid^isobutyl side chain;essential exclusively ketogenic residue^characteristic=ketogenic amino acid
isoleucine^^proteinogenic amino acid^sec butyl side chain;two stereogenic carbons^characteristic=branched chain
serine^^proteinogenic amino acid^hydroxymethyl side chain;common hydroxyl phosphorylation site^characteristic=polar uncharged side chain
threonine^^proteinogenic amino acid^hydroxyethyl side chain;essential residue with beta stereocenter^characteristic=polar uncharged side chain
cysteine^^proteinogenic amino acid^thiol side chain;forms disulfide bonds through oxidation^product=disulfide bond
methionine^^proteinogenic amino acid^thioether side chain;precursor of s adenosylmethionine^product=s adenosylmethionine
proline^^proteinogenic amino acid^side chain bonded back to amino nitrogen;restricts peptide backbone rotation^characteristic=cyclic side chain
phenylalanine^^proteinogenic amino acid^benzyl side chain;precursor of tyrosine^product=tyrosine
tyrosine^^proteinogenic amino acid^phenolic side chain;precursor of catecholamines^product=catecholamines
tryptophan^^proteinogenic amino acid^indole side chain;precursor of serotonin^product=serotonin
aspartate^^proteinogenic amino acid^carboxylate side chain with one methylene;transaminates to oxaloacetate^product=oxaloacetate
glutamate^^proteinogenic amino acid^carboxylate side chain with two methylenes;transaminates to alpha ketoglutarate^product=alpha ketoglutarate
asparagine^^proteinogenic amino acid^carboxamide side chain with one methylene;amide derivative of aspartate^precursor=aspartate
glutamine^^proteinogenic amino acid^carboxamide side chain with two methylenes;amide derivative of glutamate^precursor=glutamate
lysine^^proteinogenic amino acid^terminal primary amino side chain;essential basic residue^characteristic=basic side chain
arginine^^proteinogenic amino acid^guanidinium side chain;precursor for nitric oxide synthase^product=nitric oxide
histidine^^proteinogenic amino acid^imidazole side chain;residue with pH responsive protonation^characteristic=basic side chain
ornithine^^metabolic amino acid^nonproteinogenic diamino acid;accepts carbamoyl group in urea cycle^product=citrulline
citrulline^^metabolic amino acid^ureido side chain;combines with aspartate in urea cycle^product=argininosuccinate
homocysteine^^metabolic amino acid^thiol side chain one carbon longer than cysteine;intermediate of methionine metabolism^precursor=methionine
s adenosylmethionine^sam methyl donor^metabolic cofactor^adenosylated methionine sulfonium;widely used methyl group donor^function=methyl transfer
s adenosylhomocysteine^^metabolic intermediate^product following sam methyl donation;adenosylated homocysteine^precursor=s adenosylmethionine
cystathionine^^metabolic intermediate^thioether joining amino acid moieties;formed from homocysteine and serine^precursor=homocysteine
gamma aminobutyric acid^gaba molecule^metabolic amino acid^four carbon amino acid;product of glutamate decarboxylation^precursor=glutamate
dopamine^^catecholamine^catechol ring with ethylamine side chain;precursor of norepinephrine^product=norepinephrine
norepinephrine^noradrenaline^catecholamine^beta hydroxylated dopamine;precursor of epinephrine^product=epinephrine
epinephrine^adrenaline^catecholamine^n methylated norepinephrine;adrenal medulla catecholamine^origin=adrenal medulla
serotonin^^monoamine^hydroxyindole ethylamine;derived from tryptophan^precursor=tryptophan
histamine^^biogenic amine^imidazole ethylamine;formed by histidine decarboxylation^precursor=histidine
creatine^^metabolic molecule^guanidino compound in muscle;accepts phosphate for rapid energy buffering^product=phosphocreatine
phosphocreatine^^high energy phosphate store^phosphorylated creatine;donates phosphate to adp via creatine kinase^function=rapid atp regeneration
""")
infer=G.infer
