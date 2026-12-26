# SPDX-License-Identifier: Apache-2.0
"""Typed organic named transformations 1 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("organic_named_transformations_1_r34","""
Wittig reaction^^organic reaction type^carbonyl olefination with phosphonium ylide;replaces carbonyl oxygen by carbon alkene fragment^characteristic=carbonyl olefination with phosphonium ylide;function=replaces carbonyl oxygen by carbon alkene fragment
Horner Wadsworth Emmons reaction^^organic reaction type^carbonyl olefination with phosphonate carbanion;forms alkene from aldehyde or ketone^characteristic=carbonyl olefination with phosphonate carbanion;function=forms alkene from aldehyde or ketone
Claisen rearrangement^^organic reaction type^concerted sigmatropic rearrangement of allyl vinyl ether;forms gamma delta unsaturated carbonyl compound^characteristic=concerted sigmatropic rearrangement of allyl vinyl ether;function=forms gamma delta unsaturated carbonyl compound
Cope rearrangement^^organic reaction type^concerted sigmatropic rearrangement of 1 5 diene;relocates carbon carbon sigma and pi bonds^characteristic=concerted sigmatropic rearrangement of 1 5 diene;function=relocates carbon carbon sigma and pi bonds
Beckmann rearrangement^^organic reaction type^rearrangement of oxime;forms amide or lactam^characteristic=rearrangement of oxime;function=forms amide or lactam
Baeyer Villiger oxidation^^organic reaction type^oxygen insertion adjacent to ketone carbonyl;converts ketone to ester^characteristic=oxygen insertion adjacent to ketone carbonyl;function=converts ketone to ester
Pinacol rearrangement^^organic reaction type^rearrangement of vicinal diol;forms carbonyl with migration of adjacent group^characteristic=rearrangement of vicinal diol;function=forms carbonyl with migration of adjacent group
Curtius rearrangement^^organic reaction type^rearrangement of acyl azide;forms isocyanate intermediate^characteristic=rearrangement of acyl azide;function=forms isocyanate intermediate
Lossen rearrangement^^organic reaction type^rearrangement of activated hydroxamic acid derivative;forms isocyanate intermediate^characteristic=rearrangement of activated hydroxamic acid derivative;function=forms isocyanate intermediate
Hofmann rearrangement^^organic reaction type^rearrangement of primary amide;forms amine with one fewer carbon atom^characteristic=rearrangement of primary amide;function=forms amine with one fewer carbon atom
Wolff rearrangement^^organic reaction type^rearrangement of alpha diazoketone;forms ketene intermediate^characteristic=rearrangement of alpha diazoketone;function=forms ketene intermediate
Favorskii rearrangement^^organic reaction type^rearrangement of alpha halo ketone;forms rearranged carboxylic acid derivative^characteristic=rearrangement of alpha halo ketone;function=forms rearranged carboxylic acid derivative
Benzilic acid rearrangement^^organic reaction type^rearrangement of vicinal diketone;forms alpha hydroxy carboxylate^characteristic=rearrangement of vicinal diketone;function=forms alpha hydroxy carboxylate
Cannizzaro reaction^^organic reaction type^disproportionation of aldehyde lacking alpha hydrogens;forms alcohol and carboxylate^characteristic=disproportionation of aldehyde lacking alpha hydrogens;function=forms alcohol and carboxylate
Aldol addition^^organic reaction type^enolate addition to carbonyl;forms beta hydroxy carbonyl compound^characteristic=enolate addition to carbonyl;function=forms beta hydroxy carbonyl compound
Aldol condensation^^organic reaction type^dehydration after enolate carbonyl addition;forms conjugated unsaturated carbonyl^characteristic=dehydration after enolate carbonyl addition;function=forms conjugated unsaturated carbonyl
Claisen condensation^^organic reaction type^ester enolate acyl substitution;forms beta keto ester^characteristic=ester enolate acyl substitution;function=forms beta keto ester
Dieckmann condensation^^organic reaction type^intramolecular ester enolate acyl substitution;forms cyclic beta keto ester^characteristic=intramolecular ester enolate acyl substitution;function=forms cyclic beta keto ester
Knoevenagel condensation^^organic reaction type^aldehyde condensation with activated methylene compound;forms alkene and water^characteristic=aldehyde condensation with activated methylene compound;function=forms alkene and water
Michael addition^^organic reaction type^conjugate addition to unsaturated carbonyl;forms carbon bond at beta position^characteristic=conjugate addition to unsaturated carbonyl;function=forms carbon bond at beta position
Robinson annulation^^organic reaction type^sequence of Michael addition and intramolecular aldol condensation;forms new six membered ring^characteristic=sequence of Michael addition and intramolecular aldol condensation;function=forms new six membered ring
Mannich reaction^^organic reaction type^carbon nucleophile addition to iminium ion;forms beta amino carbonyl compound^characteristic=carbon nucleophile addition to iminium ion;function=forms beta amino carbonyl compound
Pictet Spengler reaction^^organic reaction type^aromatic substitution through iminium intermediate;forms tetrahydroisoquinoline or tetrahydro-beta-carboline^characteristic=aromatic substitution through iminium intermediate;function=forms tetrahydroisoquinoline or tetrahydro-beta-carboline
Suzuki Miyaura coupling^^organic reaction type^cross coupling of organoboron compound and electrophilic partner;forms carbon carbon bond^characteristic=cross coupling of organoboron compound and electrophilic partner;function=forms carbon carbon bond
Heck reaction^^organic reaction type^cross coupling of aryl or vinyl electrophile and alkene;forms substituted alkene^characteristic=cross coupling of aryl or vinyl electrophile and alkene;function=forms substituted alkene
Sonogashira coupling^^organic reaction type^cross coupling of terminal alkyne with aryl or vinyl partner;forms substituted alkyne^characteristic=cross coupling of terminal alkyne with aryl or vinyl partner;function=forms substituted alkyne
Stille coupling^^organic reaction type^cross coupling involving organotin reagent;forms carbon carbon bond^characteristic=cross coupling involving organotin reagent;function=forms carbon carbon bond
Negishi coupling^^organic reaction type^cross coupling involving organozinc reagent;forms carbon carbon bond^characteristic=cross coupling involving organozinc reagent;function=forms carbon carbon bond
Kumada coupling^^organic reaction type^cross coupling involving organomagnesium reagent;forms carbon carbon bond^characteristic=cross coupling involving organomagnesium reagent;function=forms carbon carbon bond
Buchwald Hartwig amination^^organic reaction type^palladium mediated aryl amine coupling;forms carbon nitrogen bond^characteristic=palladium mediated aryl amine coupling;function=forms carbon nitrogen bond
Ullmann coupling^^organic reaction type^copper mediated aryl coupling;forms carbon carbon bond in classical version^characteristic=copper mediated aryl coupling;function=forms carbon carbon bond in classical version
Williamson ether synthesis^^organic reaction type^substitution using alkoxide nucleophile;forms ether linkage^characteristic=substitution using alkoxide nucleophile;function=forms ether linkage
Fischer esterification^^organic reaction type^carboxylic acid alcohol condensation;forms ester and water^characteristic=carboxylic acid alcohol condensation;function=forms ester and water
Fischer indole synthesis^^organic reaction type^cyclization of arylhydrazone;forms indole ring^characteristic=cyclization of arylhydrazone;function=forms indole ring
Paal Knorr pyrrole synthesis^^organic reaction type^condensation of 1 4 dicarbonyl with amine;forms pyrrole ring^characteristic=condensation of 1 4 dicarbonyl with amine;function=forms pyrrole ring
""")
infer=G.infer
