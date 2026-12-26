# SPDX-License-Identifier: Apache-2.0
"""Chemical formula identity and independent structural characterization."""
from mmlu_r30s_common import make_graph
G=make_graph("organic_small_molecule_identities_r32","""
methane^^alkane|chemical compound^formula CH4;one carbon tetrahedral hydrocarbon^characteristic=formula CH4;characteristic=one carbon tetrahedral hydrocarbon
ethane^^alkane|chemical compound^formula C2H6;two carbon saturated hydrocarbon^characteristic=formula C2H6;characteristic=two carbon saturated hydrocarbon
propane^^alkane|chemical compound^formula C3H8;three carbon saturated hydrocarbon^characteristic=formula C3H8;characteristic=three carbon saturated hydrocarbon
butane^n butane^alkane|chemical compound^formula C4H10;four carbon straight chain saturated hydrocarbon^characteristic=formula C4H10;characteristic=four carbon straight chain saturated hydrocarbon
isobutane^2 methylpropane^alkane|chemical compound^formula C4H10;branched four carbon saturated hydrocarbon^characteristic=formula C4H10;characteristic=branched four carbon saturated hydrocarbon
pentane^n pentane^alkane|chemical compound^formula C5H12;five carbon straight chain saturated hydrocarbon^characteristic=formula C5H12;characteristic=five carbon straight chain saturated hydrocarbon
hexane^n hexane^alkane|chemical compound^formula C6H14;six carbon straight chain saturated hydrocarbon^characteristic=formula C6H14;characteristic=six carbon straight chain saturated hydrocarbon
heptane^n heptane^alkane|chemical compound^formula C7H16;seven carbon straight chain saturated hydrocarbon^characteristic=formula C7H16;characteristic=seven carbon straight chain saturated hydrocarbon
octane^n octane^alkane|chemical compound^formula C8H18;eight carbon straight chain saturated hydrocarbon^characteristic=formula C8H18;characteristic=eight carbon straight chain saturated hydrocarbon
ethene^^alkene|chemical compound^formula C2H4;two carbon double bonded hydrocarbon^characteristic=formula C2H4;characteristic=two carbon double bonded hydrocarbon
propene^propylene^alkene|chemical compound^formula C3H6;three carbon hydrocarbon with one double bond^characteristic=formula C3H6;characteristic=three carbon hydrocarbon with one double bond
ethyne^acetylene^alkyne|chemical compound^formula C2H2;two carbon triple bonded hydrocarbon^characteristic=formula C2H2;characteristic=two carbon triple bonded hydrocarbon
benzene^^aromatic hydrocarbon|chemical compound^formula C6H6;six membered aromatic carbon ring^characteristic=formula C6H6;characteristic=six membered aromatic carbon ring
toluene^methylbenzene^aromatic hydrocarbon|chemical compound^formula C7H8;aromatic ring with one methyl group^characteristic=formula C7H8;characteristic=aromatic ring with one methyl group
ethylbenzene^^aromatic hydrocarbon|chemical compound^formula C8H10;aromatic ring with one ethyl group^characteristic=formula C8H10;characteristic=aromatic ring with one ethyl group
styrene^vinylbenzene^aromatic hydrocarbon|chemical compound^formula C8H8;aromatic ring with one vinyl group^characteristic=formula C8H8;characteristic=aromatic ring with one vinyl group
cyclohexane^^cycloalkane|chemical compound^formula C6H12;six carbon saturated ring^characteristic=formula C6H12;characteristic=six carbon saturated ring
cyclopentane^^cycloalkane|chemical compound^formula C5H10;five carbon saturated ring^characteristic=formula C5H10;characteristic=five carbon saturated ring
methanol^^alcohol|chemical compound^formula CH3OH;one carbon alcohol^characteristic=formula CH3OH;characteristic=one carbon alcohol
ethanol^^alcohol|chemical compound^formula C2H5OH;two carbon alcohol^characteristic=formula C2H5OH;characteristic=two carbon alcohol
1 propanol^^alcohol|chemical compound^formula C3H8O;three carbon primary alcohol^characteristic=formula C3H8O;characteristic=three carbon primary alcohol
2 propanol^isopropanol^alcohol|chemical compound^formula C3H8O;three carbon secondary alcohol^characteristic=formula C3H8O;characteristic=three carbon secondary alcohol
ethylene glycol^^diol|chemical compound^formula C2H6O2;two carbon alcohol with hydroxyl groups on both carbons^characteristic=formula C2H6O2;characteristic=two carbon alcohol with hydroxyl groups on both carbons
glycerol^glycerin^triol|chemical compound^formula C3H8O3;three carbon alcohol with three hydroxyl groups^characteristic=formula C3H8O3;characteristic=three carbon alcohol with three hydroxyl groups
acetone^propanone^ketone|chemical compound^formula C3H6O;three carbon ketone^characteristic=formula C3H6O;characteristic=three carbon ketone
formaldehyde^methanal^aldehyde|chemical compound^formula CH2O;one carbon aldehyde^characteristic=formula CH2O;characteristic=one carbon aldehyde
acetaldehyde^ethanal^aldehyde|chemical compound^formula C2H4O;two carbon aldehyde^characteristic=formula C2H4O;characteristic=two carbon aldehyde
formic acid^methanoic acid^carboxylic acid|chemical compound^formula CH2O2;one carbon monocarboxylic acid^characteristic=formula CH2O2;characteristic=one carbon monocarboxylic acid
acetic acid^ethanoic acid^carboxylic acid|chemical compound^formula C2H4O2;two carbon monocarboxylic acid^characteristic=formula C2H4O2;characteristic=two carbon monocarboxylic acid
propionic acid^propanoic acid^carboxylic acid|chemical compound^formula C3H6O2;three carbon monocarboxylic acid^characteristic=formula C3H6O2;characteristic=three carbon monocarboxylic acid
butyric acid^butanoic acid^carboxylic acid|chemical compound^formula C4H8O2;four carbon straight chain acid^characteristic=formula C4H8O2;characteristic=four carbon straight chain acid
oxalic acid^^dicarboxylic acid|chemical compound^formula C2H2O4;two directly connected carboxyl groups^characteristic=formula C2H2O4;characteristic=two directly connected carboxyl groups
succinic acid^^dicarboxylic acid|chemical compound^formula C4H6O4;four carbon saturated dicarboxylic acid^characteristic=formula C4H6O4;characteristic=four carbon saturated dicarboxylic acid
fumaric acid^^dicarboxylic acid|chemical compound^formula C4H4O4;trans butenedioic acid^characteristic=formula C4H4O4;characteristic=trans butenedioic acid
maleic acid^^dicarboxylic acid|chemical compound^formula C4H4O4;cis butenedioic acid^characteristic=formula C4H4O4;characteristic=cis butenedioic acid
citric acid^^tricarboxylic acid|chemical compound^formula C6H8O7;six carbon hydroxytricarboxylic acid^characteristic=formula C6H8O7;characteristic=six carbon hydroxytricarboxylic acid
lactic acid^^hydroxy acid|chemical compound^formula C3H6O3;two hydroxypropanoic acid^characteristic=formula C3H6O3;characteristic=two hydroxypropanoic acid
pyruvic acid^^keto acid|chemical compound^formula C3H4O3;two oxopropanoic acid^characteristic=formula C3H4O3;characteristic=two oxopropanoic acid
dimethyl ether^^ether|chemical compound^formula C2H6O;oxygen bound to two methyl groups^characteristic=formula C2H6O;characteristic=oxygen bound to two methyl groups
diethyl ether^^ether|chemical compound^formula C4H10O;oxygen bound to two ethyl groups^characteristic=formula C4H10O;characteristic=oxygen bound to two ethyl groups
methyl acetate^^ester|chemical compound^formula C3H6O2;methyl ester of acetic acid^characteristic=formula C3H6O2;characteristic=methyl ester of acetic acid
ethyl acetate^^ester|chemical compound^formula C4H8O2;ethyl ester of acetic acid^characteristic=formula C4H8O2;characteristic=ethyl ester of acetic acid
aniline^^aromatic amine|chemical compound^formula C6H7N;benzene ring with amino substituent^characteristic=formula C6H7N;characteristic=benzene ring with amino substituent
urea^^amide compound|chemical compound^formula CH4N2O;carbonyl carbon bonded to two amino groups^characteristic=formula CH4N2O;characteristic=carbonyl carbon bonded to two amino groups
acetamide^^amide compound|chemical compound^formula C2H5NO;amide derived from acetic acid^characteristic=formula C2H5NO;characteristic=amide derived from acetic acid
pyridine^^heteroaromatic compound|chemical compound^formula C5H5N;six membered aromatic ring containing one nitrogen^characteristic=formula C5H5N;characteristic=six membered aromatic ring containing one nitrogen
pyrrole^^heteroaromatic compound|chemical compound^formula C4H5N;five membered aromatic ring containing a nitrogen hydrogen group^characteristic=formula C4H5N;characteristic=five membered aromatic ring containing a nitrogen hydrogen group
furan^^heteroaromatic compound|chemical compound^formula C4H4O;five membered aromatic ring containing oxygen^characteristic=formula C4H4O;characteristic=five membered aromatic ring containing oxygen
thiophene^^heteroaromatic compound|chemical compound^formula C4H4S;five membered aromatic ring containing sulfur^characteristic=formula C4H4S;characteristic=five membered aromatic ring containing sulfur
imidazole^^heteroaromatic compound|chemical compound^formula C3H4N2;five membered aromatic ring with two nitrogen positions^characteristic=formula C3H4N2;characteristic=five membered aromatic ring with two nitrogen positions
indole^^heteroaromatic compound|chemical compound^formula C8H7N;benzene fused to pyrrole ring^characteristic=formula C8H7N;characteristic=benzene fused to pyrrole ring
""")
infer=G.infer
