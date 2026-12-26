# SPDX-License-Identifier: Apache-2.0
"""Typed organic named transformations 2 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("organic_named_transformations_2_r34","""
Hantzsch dihydropyridine synthesis^^organic reaction type^condensation using aldehyde beta ketoester and nitrogen source;forms dihydropyridine ring^characteristic=condensation using aldehyde beta ketoester and nitrogen source;function=forms dihydropyridine ring
Gabriel synthesis^^organic reaction type^substitution with phthalimide anion;provides primary amine after deprotection^characteristic=substitution with phthalimide anion;function=provides primary amine after deprotection
Simmons Smith cyclopropanation^^organic reaction type^addition of carbenoid across carbon carbon double bond;forms cyclopropane ring^characteristic=addition of carbenoid across carbon carbon double bond;function=forms cyclopropane ring
Sharpless epoxidation^^organic reaction type^enantioselective oxidation of allylic alcohol;forms chiral epoxy alcohol^characteristic=enantioselective oxidation of allylic alcohol;function=forms chiral epoxy alcohol
Prilezhaev reaction^^organic reaction type^oxygen transfer from peroxy acid to alkene;forms epoxide ring^characteristic=oxygen transfer from peroxy acid to alkene;function=forms epoxide ring
Diels Alder cycloaddition^^organic reaction type^concerted addition of conjugated diene and dienophile;forms six membered ring^characteristic=concerted addition of conjugated diene and dienophile;function=forms six membered ring
Retro Diels Alder reaction^^organic reaction type^cycloreversion of six membered adduct;forms diene and dienophile^characteristic=cycloreversion of six membered adduct;function=forms diene and dienophile
Huisgen azide alkyne cycloaddition^^organic reaction type^1 3 dipolar cycloaddition;forms triazole ring^characteristic=1 3 dipolar cycloaddition;function=forms triazole ring
Strecker amino acid synthesis^^organic reaction type^addition of cyanide to imine followed by hydrolysis;forms alpha amino acid^characteristic=addition of cyanide to imine followed by hydrolysis;function=forms alpha amino acid
Biginelli condensation^^organic reaction type^multicomponent condensation involving aldehyde beta ketoester and urea;forms dihydropyrimidinone^characteristic=multicomponent condensation involving aldehyde beta ketoester and urea;function=forms dihydropyrimidinone
Wacker oxidation^^organic reaction type^palladium catalyzed alkene oxidation;forms carbonyl from alkene^characteristic=palladium catalyzed alkene oxidation;function=forms carbonyl from alkene
Rosenmund reduction^^organic reaction type^partial reduction of acyl chloride;forms aldehyde^characteristic=partial reduction of acyl chloride;function=forms aldehyde
Stephen aldehyde synthesis^^organic reaction type^reduction of nitrile followed by hydrolysis;forms aldehyde^characteristic=reduction of nitrile followed by hydrolysis;function=forms aldehyde
Clemmensen reduction^^organic reaction type^acidic deoxygenation of carbonyl;forms methylene from ketone^characteristic=acidic deoxygenation of carbonyl;function=forms methylene from ketone
Wolff Kishner reduction^^organic reaction type^carbonyl deoxygenation through hydrazone;forms methylene from ketone^characteristic=carbonyl deoxygenation through hydrazone;function=forms methylene from ketone
Bouveault Blanc reduction^^organic reaction type^electron transfer reduction of ester;forms alcohol^characteristic=electron transfer reduction of ester;function=forms alcohol
Meerwein Ponndorf Verley reduction^^organic reaction type^hydride transfer reduction using alcohol donor;forms alcohol from carbonyl^characteristic=hydride transfer reduction using alcohol donor;function=forms alcohol from carbonyl
Oppenauer oxidation^^organic reaction type^hydride transfer oxidation using carbonyl acceptor;forms carbonyl from alcohol^characteristic=hydride transfer oxidation using carbonyl acceptor;function=forms carbonyl from alcohol
Nef reaction^^organic reaction type^conversion of nitroalkane salt;forms aldehyde or ketone^characteristic=conversion of nitroalkane salt;function=forms aldehyde or ketone
Tishchenko reaction^^organic reaction type^disproportionation of aldehyde to ester;forms ester without external carboxylic acid^characteristic=disproportionation of aldehyde to ester;function=forms ester without external carboxylic acid
Perkin reaction^^organic reaction type^aromatic aldehyde condensation with acid anhydride;forms alpha beta unsaturated aromatic acid^characteristic=aromatic aldehyde condensation with acid anhydride;function=forms alpha beta unsaturated aromatic acid
""")
infer=G.infer
