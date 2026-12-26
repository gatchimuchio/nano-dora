# SPDX-License-Identifier: Apache-2.0
"""Organic structural classification and non-procedural reaction principles."""
from mmlu_r30s_common import make_graph
G=make_graph("organic_structure_r31","""
aromatic compound^^organic structural class^cyclic conjugated electron system|continuous ring of overlapping orbitals;four n plus two pi electrons|huckel pi electron rule^characteristic=aromatic stabilization
antiaromatic compound^^organic structural class^planar cyclic conjugation|continuous conjugated ring;four n pi electrons|fourfold multiple pi electron count^characteristic=electronic destabilization
nonaromatic compound^^organic structural class^fails continuous planar cyclic conjugation|incomplete cyclic overlap;lacks aromatic or antiaromatic stabilization|neither aromatic nor antiaromatic^characteristic=incomplete cyclic conjugation
huckel rule^^organic principle^four n plus two pi electron count|4n+2 electron count;planar fully conjugated cyclic system|continuous planar p orbitals^function=predict aromaticity
conjugated diene^^organic functional class^two carbon carbon double bonds|pair of alkene groups;separated by one single bond|alternating double single double^characteristic=delocalized pi system
isolated diene^^organic functional class^two carbon carbon double bonds|two alkene units;separated by more than one single bond|double bonds lack adjacent overlap^characteristic=separated double bonds
cumulated diene^^organic functional class^two consecutive double bonds|adjacent carbon double bonds;central carbon shared by both bonds|common doubly bonded carbon^characteristic=shared double bond center
allene^^organic structural motif^carbon double bond carbon double bond carbon|cumulated double bonds;terminal substituent planes orthogonal|perpendicular terminal pi systems^characteristic=orthogonal terminal substituent planes
cycloalkane^^organic structural class^saturated carbon ring|cyclic hydrocarbon;carbon carbon single bonds only|no multiple carbon carbon bonds^characteristic=cyclic saturated hydrocarbon
aryl group^^organic substituent^substituent derived from aromatic ring|aromatic hydrocarbon residue;attachment directly at aromatic ring atom|bond to aromatic ring carbon^characteristic=direct aromatic attachment
benzyl group^^organic substituent^phenyl ring attached to methylene|aromatic ring connected through ch2;attachment at external methylene carbon|bond via benzylic position^component=methylene group
vinyl group^^organic substituent^ethenyl substituent|two-carbon alkene substituent;attachment through double bond carbon|bond at vinylic carbon^component=carbon carbon double bond
allyl group^^organic substituent^ch2 attached to alkene|methylene next to double bond;attachment through adjacent saturated carbon|allylic attachment^component=adjacent methylene group
hemiacetal^^organic functional class^same carbon bears hydroxy and alkoxy groups|hydroxyl and ether oxygen attached to one carbon;formed by aldehyde alcohol addition|single alcohol addition to aldehyde^characteristic=one hydroxy and one alkoxy at central carbon
acetal^^organic functional class^two alkoxy groups on same saturated carbon|central carbon bears two ether oxygens;derived from aldehyde carbonyl with hydrogen retained|aldehyde-derived protected carbonyl^characteristic=two alkoxy substituents on one carbon
hemiketal^^organic functional class^hydroxyl and alkoxy attached to same carbon|hydroxy and ether oxygen at same center;ketone derived center has two carbon substituents|alcohol addition to ketone^characteristic=ketone derived hemiacetal
ketal^^organic functional class^two alkoxy groups at saturated central carbon|two ether oxygens on same center;ketone derived center has two carbon substituents|no hydrogen at protected carbonyl center^characteristic=ketone derived protected carbonyl
imine^^organic functional class^carbon nitrogen double bond|c equals n bond;nitrogen bears hydrogen or carbon substituent|carbonyl nitrogen analogue^characteristic=carbon nitrogen double bond
enamine^^organic functional class^amine nitrogen adjacent to alkene|nitrogen bonded to vinylic carbon;conjugated nitrogen lone pair with pi bond|amine substituted double bond^characteristic=nitrogen adjacent to double bond
enol^^organic functional class^hydroxyl attached directly to alkene carbon|hydroxy substituent on double bond carbon;tautomeric relationship to carbonyl|keto enol interconversion^characteristic=vinylic hydroxyl group
enolate ion^^organic reactive species^anion conjugated with carbonyl|delocalized negative charge adjacent carbonyl;formed by alpha carbon deprotonation|oxygen and alpha carbon resonance forms^characteristic=delocalized negative charge
carboxylate ion^^organic functional class^deprotonated carboxylic acid|loss of acidic carboxyl hydrogen;negative charge shared by two oxygens|equivalent carboxylate resonance oxygens^characteristic=two oxygen charge delocalization
acid anhydride^^organic functional class^two acyl groups connected by oxygen|oxygen bridge between carbonyl groups;carboxylic acid dehydration derivative|anhydride linkage^component=acyl oxygen acyl linkage
thioester^^organic functional class^acyl carbon bonded to sulfur|sulfur analogue of ester;carbonyl adjacent to sulfide sulfur|carbonyl sulfur thioester linkage^component=acyl sulfur bond
sulfide functional group^^organic functional class^sulfur bonded to two carbon groups|thioether linkage;no carbonyl directly bonded to sulfur|neutral divalent sulfur^characteristic=carbon sulfur carbon linkage
sulfoxide^^organic functional class^sulfur bonded to two carbon groups|organic sulfide skeleton;one sulfur bonded oxygen|single sulfinyl oxygen^characteristic=one sulfinyl oxygen
sulfone^^organic functional class^sulfur bonded to two carbon groups|two organic sulfur substituents;two sulfur bonded oxygens|sulfonyl group^characteristic=two sulfur bound oxygens
epoxide^^organic functional class^three membered cyclic ether|oxygen in three atom ring;ring strain associated with small ring|two carbons one oxygen cyclic structure^characteristic=three membered ether ring
lactone^^organic functional class^ester incorporated in ring|cyclic ester linkage;carbonyl and ester oxygen within ring framework|intramolecular ester^characteristic=cyclic ester
lactam^^organic functional class^amide incorporated in ring|cyclic amide linkage;carbonyl and nitrogen within ring framework|intramolecular amide^characteristic=cyclic amide
zwitterion^^organic ionic class^formal positive and negative charge in same molecule|oppositely charged sites;net overall neutral charge|net zero charge despite ionized groups^characteristic=internal opposite charges
tautomerism^^organic structural relation^proton position changes|transfer of proton;accompanying double bond rearrangement|rapid interconversion of constitutional forms^characteristic=proton and bonding rearrangement
resonance hybrid^^organic bonding representation^superposition of contributing lewis structures|multiple resonance contributors;actual electronic structure not alternating structures|delocalized electronic distribution^characteristic=delocalized electronic structure
inductive effect^^organic electronic effect^electron polarization through sigma bonds|sigma bond charge displacement;attenuates with distance along bonds|distance dependent through-bond influence^direction=through sigma bonds
mesomeric effect^^organic electronic effect^electron redistribution through conjugation|resonance donation or withdrawal;overlap of adjacent p orbitals|delocalization through pi system^direction=through conjugated pi system
hyperconjugation^^organic electronic effect^sigma bond electron delocalization|saturated bond overlaps empty or pi orbital;adjacent p orbital interaction|sigma to p orbital overlap^characteristic=sigma orbital delocalization
carbocation^^organic reactive species^positively charged carbon center|carbon bears positive charge;typically six valence electrons at center|electron deficient carbon^characteristic=electron deficient carbon
carbanion^^organic reactive species^negatively charged carbon center|carbon bears negative charge;carbon has nonbonding electron pair|electron rich carbon^characteristic=electron rich carbon
carbon radical^^organic reactive species^unpaired electron localized at carbon|carbon-centered radical;paramagnetic intermediate|single occupied carbon orbital^characteristic=unpaired carbon electron
electrophilic aromatic substitution^^organic reaction class^electrophile attacks aromatic system|electrophilic replacement on aromatic ring;aromaticity restored after substitution|substitution retains aromatic ring^product=substituted aromatic compound
nucleophilic acyl substitution^^organic reaction class^nucleophile attacks acyl carbon|attack at carbonyl carbon derivative;tetrahedral intermediate collapses with leaving group|addition elimination at acyl group^characteristic=addition elimination mechanism
""")
infer=G.infer
