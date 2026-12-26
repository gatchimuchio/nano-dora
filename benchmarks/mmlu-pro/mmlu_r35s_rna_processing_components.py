# SPDX-License-Identifier: Apache-2.0
"""Typed rna processing components identities and mechanistic relations."""
from mmlu_r30s_common import make_graph
G=make_graph("rna_processing_components_r35", """
U1 snRNP^^RNA processing molecule or complex^spliceosomal small nuclear ribonucleoprotein;recognizes five prime splice site during early assembly^characteristic=spliceosomal small nuclear ribonucleoprotein;function=recognizes five prime splice site during early assembly
U2 snRNP^^RNA processing molecule or complex^branch site associated spliceosomal particle;positions branch point adenosine for splicing^characteristic=branch site associated spliceosomal particle;function=positions branch point adenosine for splicing
U4 snRNP^^RNA processing molecule or complex^inhibitory small nuclear RNA particle;base pairs with U6 before catalytic activation^characteristic=inhibitory small nuclear RNA particle;function=base pairs with U6 before catalytic activation
U5 snRNP^^RNA processing molecule or complex^spliceosomal exon positioning particle;aligns exon ends for ligation^characteristic=spliceosomal exon positioning particle;function=aligns exon ends for ligation
U6 snRNP^^RNA processing molecule or complex^catalytic spliceosomal small nuclear RNA;forms active center with U2 snRNA^characteristic=catalytic spliceosomal small nuclear RNA;function=forms active center with U2 snRNA
SF1 splicing factor^^RNA processing molecule or complex^early branch site binding factor;helps recruit spliceosome assembly machinery^characteristic=early branch site binding factor;function=helps recruit spliceosome assembly machinery
U2AF65^^RNA processing molecule or complex^polypyrimidine tract binding splicing protein;assists definition of three prime splice region^characteristic=polypyrimidine tract binding splicing protein;function=assists definition of three prime splice region
SR protein family^^RNA processing molecule or complex^serine arginine rich RNA binding factors;promote selected splice site choices^characteristic=serine arginine rich RNA binding factors;function=promote selected splice site choices
hnRNP A1^^RNA processing molecule or complex^heterogeneous nuclear ribonucleoprotein;modulates alternative splice site selection^characteristic=heterogeneous nuclear ribonucleoprotein;function=modulates alternative splice site selection
Prp8^^RNA processing molecule or complex^large conserved spliceosomal protein;supports catalytic spliceosome organization^characteristic=large conserved spliceosomal protein;function=supports catalytic spliceosome organization
DExD/H RNA helicases^^RNA processing molecule or complex^ATP dependent RNA remodeling proteins;rearrange RNA ribonucleoprotein interactions^characteristic=ATP dependent RNA remodeling proteins;function=rearrange RNA ribonucleoprotein interactions
CPSF^^RNA processing molecule or complex^cleavage and polyadenylation specificity factor;recognizes pre mRNA polyadenylation signal region^characteristic=cleavage and polyadenylation specificity factor;function=recognizes pre mRNA polyadenylation signal region
CstF^^RNA processing molecule or complex^cleavage stimulation factor;binds GU rich downstream elements^characteristic=cleavage stimulation factor;function=binds GU rich downstream elements
PAP poly A polymerase^^RNA processing molecule or complex^terminal ribonucleotidyltransferase;adds adenosines to cleaved mRNA end^characteristic=terminal ribonucleotidyltransferase;function=adds adenosines to cleaved mRNA end
PABPN1^^RNA processing molecule or complex^nuclear polyadenylate binding protein;helps regulate nuclear poly A tail length^characteristic=nuclear polyadenylate binding protein;function=helps regulate nuclear poly A tail length
exon junction complex^^RNA processing molecule or complex^multiprotein complex assembled during splicing;marks positions upstream of exon junctions^characteristic=multiprotein complex assembled during splicing;function=marks positions upstream of exon junctions
NXF1^^RNA processing molecule or complex^major messenger RNA export receptor;supports bulk mRNA movement through nuclear pores^characteristic=major messenger RNA export receptor;function=supports bulk mRNA movement through nuclear pores
TREX complex^^RNA processing molecule or complex^transcription export associated protein machinery;couples RNA processing to export recruitment^characteristic=transcription export associated protein machinery;function=couples RNA processing to export recruitment
DCP2^^RNA processing molecule or complex^mRNA decapping enzyme;hydrolyzes cap structure before degradation^characteristic=mRNA decapping enzyme;function=hydrolyzes cap structure before degradation
XRN1^^RNA processing molecule or complex^cytoplasmic five prime to three prime exonuclease;degrades decapped RNA molecules^characteristic=cytoplasmic five prime to three prime exonuclease;function=degrades decapped RNA molecules
RNA exosome^^RNA processing molecule or complex^multiprotein RNA degradation machine;supports three prime to five prime RNA processing^characteristic=multiprotein RNA degradation machine;function=supports three prime to five prime RNA processing
Ccr4 Not complex^^RNA processing molecule or complex^major eukaryotic deadenylase complex;shortens messenger RNA poly A tails^characteristic=major eukaryotic deadenylase complex;function=shortens messenger RNA poly A tails
Drosha^^RNA processing molecule or complex^nuclear RNase III enzyme;cleaves primary microRNA stem loops^characteristic=nuclear RNase III enzyme;function=cleaves primary microRNA stem loops
DGCR8^^RNA processing molecule or complex^microprocessor RNA binding partner;recognizes primary microRNA structural features^characteristic=microprocessor RNA binding partner;function=recognizes primary microRNA structural features
Exportin 5^^RNA processing molecule or complex^Ran dependent RNA export factor;exports precursor microRNA from nucleus^characteristic=Ran dependent RNA export factor;function=exports precursor microRNA from nucleus
TRBP^^RNA processing molecule or complex^double stranded RNA binding Dicer partner;assists small RNA processing and loading^characteristic=double stranded RNA binding Dicer partner;function=assists small RNA processing and loading
UPF1^^RNA processing molecule or complex^ATP dependent nonsense mediated decay factor;participates in recognition of premature termination^characteristic=ATP dependent nonsense mediated decay factor;function=participates in recognition of premature termination
PUM1^^RNA processing molecule or complex^sequence specific Pumilio RNA binding protein;regulates stability and translation of target mRNAs^characteristic=sequence specific Pumilio RNA binding protein;function=regulates stability and translation of target mRNAs
""")
infer=G.infer
