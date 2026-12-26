# SPDX-License-Identifier: Apache-2.0
"""Independent biochemical molecular identities and typed metabolic relationships."""
from mmlu_r30s_common import make_graph
G=make_graph("nucleotide_and_carbohydrate_molecules_r32","""
adenine^^purine base^six aminopurine;complementary to thymine in dna^target=thymine
guanine^^purine base^two amino six oxopurine;complementary to cytosine^target=cytosine
cytosine^^pyrimidine base^four amino two oxopyrimidine;complementary to guanine^target=guanine
thymine^^pyrimidine base^five methyluracil;base paired with adenine in dna^target=adenine
uracil^^pyrimidine base^two four dioxopyrimidine;commonly replaces thymine in rna^location=rna
hypoxanthine^^purine derivative^six oxopurine;base in inosine^component=inosine
xanthine^^purine derivative^two six dioxopurine;oxidized to uric acid^product=uric acid
uric acid^^purine degradation product^three oxo purine derivative;terminal purine excretion product in humans^function=purine excretion
adenosine^^ribonucleoside^adenine base joined to ribose;lacks nucleotide phosphate group^component=adenine
guanosine^^ribonucleoside^guanine base joined to ribose;lacks nucleotide phosphate group^component=guanine
cytidine^^ribonucleoside^cytosine base joined to ribose;lacks nucleotide phosphate group^component=cytosine
uridine^^ribonucleoside^uracil base joined to ribose;lacks nucleotide phosphate group^component=uracil
thymidine^^deoxyribonucleoside^thymine joined to deoxyribose;lacks nucleotide phosphate group^component=thymine
inosine^^ribonucleoside^hypoxanthine joined to ribose;lacks nucleotide phosphate group^component=hypoxanthine
deoxyadenosine^^deoxyribonucleoside^adenine joined to deoxyribose;lacks nucleotide phosphate group^component=adenine
deoxyguanosine^^deoxyribonucleoside^guanine joined to deoxyribose;lacks nucleotide phosphate group^component=guanine
deoxycytidine^^deoxyribonucleoside^cytosine joined to deoxyribose;lacks nucleotide phosphate group^component=cytosine
adenosine monophosphate^amp nucleotide^ribonucleotide^adenosine with one phosphate;adenylate kinase substrate^component=adenosine
adenosine diphosphate^adp nucleotide^ribonucleotide^adenosine with two phosphates;phosphorylation yields atp^product=adenosine triphosphate
guanosine triphosphate^gtp nucleotide^ribonucleotide^guanosine with three phosphates;energy used by many g proteins^component=guanosine
cyclic guanosine monophosphate^cgmp^cyclic nucleotide^cyclic guanosine phosphate;product of guanylyl cyclase^origin=guanylyl cyclase
glucose^^aldohexose^six carbon aldose;building unit of starch and glycogen^component=aldehyde group
fructose^^ketohexose^six carbon ketose;component of sucrose alongside glucose^component=ketone group
galactose^^aldohexose^carbon four epimer of glucose;component of lactose^component=lactose
mannose^^aldohexose^carbon two epimer of glucose;common glycoprotein sugar^characteristic=glucose c2 epimer
ribose^^aldopentose^five carbon aldose;pentose sugar in rna^location=rna
deoxyribose^^deoxy sugar^lacks hydroxyl on carbon two;pentose sugar in dna^location=dna
xylose^^aldopentose^wood associated pentose;building unit of xylan^component=xylan
arabinose^^aldopentose^five carbon aldose;common plant arabinan unit^component=arabinan
ribulose^^ketopentose^five carbon ketose;phosphorylated form used in pentose phosphate pathway^characteristic=ketopentose
sucrose^^disaccharide^glucose linked to fructose;both anomeric carbons involved in linkage^component=fructose
lactose^^disaccharide^galactose linked to glucose;beta one four linkage^component=galactose
maltose^^disaccharide^two glucose units;alpha one four glycosidic linkage^component=glucose
isomaltose^^disaccharide^two glucose units;alpha one six glycosidic linkage^component=glucose
cellobiose^^disaccharide^two glucose units;beta one four linkage^precursor=cellulose
trehalose^^disaccharide^two glucose units;alpha alpha one one linkage^component=glucose
raffinose^^trisaccharide^galactose attached to sucrose;three monosaccharide units^component=sucrose
stachyose^^tetrasaccharide^two galactose units attached to sucrose;four monosaccharide units^component=sucrose
amylose^^polysaccharide^mostly linear glucose polymer;alpha one four glycosidic linkage^component=glucose
amylopectin^^polysaccharide^branched starch glucose polymer;alpha one six branch points^component=glucose
chitin^^polysaccharide^polymer of n acetylglucosamine;beta one four glycosidic linkage^component=n acetylglucosamine
inulin^^polysaccharide^primarily fructose chains;beta two one linkages^component=fructose
""")
infer=G.infer
