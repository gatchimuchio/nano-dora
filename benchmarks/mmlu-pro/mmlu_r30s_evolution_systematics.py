# SPDX-License-Identifier: Apache-2.0
"""Evolutionary biology, systematics and population-level distinctions."""
from mmlu_r30s_common import make_graph
G=make_graph("evolution_systematics_r30","""
homologous structure^^evolutionary relationship^shared evolutionary ancestry|common ancestral origin;may have different functions|different current functions^cause=common ancestry
analogous structure^^evolutionary relationship^similar function|similar adaptation;independent evolutionary origins|different ancestral origin^cause=convergent evolution
vestigial structure^^evolutionary trait^inherited ancestral feature|ancestral remnant;reduced original function|loss of former primary function^characteristic=reduced ancestral function
convergent evolution^^evolutionary process^unrelated lineages|independent lineages;similar traits evolve|independently evolved similarities^product=analogous structures
divergent evolution^^evolutionary process^shared ancestral lineage|common ancestor;traits become different|lineages accumulate differences^product=divergent traits
adaptive radiation^^evolutionary process^single ancestral lineage|common ancestral lineage;diversification into distinct niches|many ecological niches occupied^product=diverse ecological forms
allopatric speciation^^speciation mode^geographical separation|physical geographic barrier;reproductive isolation develops|isolated populations diverge^cause=geographic isolation
sympatric speciation^^speciation mode^same geographical area|without geographic separation;reproductive isolation evolves|divergence of sympatric populations^characteristic=shared geographic area
parapatric speciation^^speciation mode^adjacent populations|neighboring geographic populations;restricted gene flow across boundary|selection along environmental gradient^characteristic=adjacent geographic ranges
peripatric speciation^^speciation mode^small peripheral isolated population|peripheral isolate;divergence from larger ancestral population|speciation at range margin^characteristic=peripheral population
prezygotic isolation^^reproductive barrier^prevents fertilization|blocks formation of zygote;before zygote formation|before fertilization^effect=prevention of fertilization
postzygotic isolation^^reproductive barrier^after fertilization|after hybrid zygote forms;reduced hybrid fitness|hybrid sterility or inviability^effect=reduced hybrid fitness
temporal isolation^^reproductive barrier^different mating seasons|breed at different times;reproduction does not overlap|nonoverlapping reproductive timing^part of=prezygotic isolation
behavioral isolation^^reproductive barrier^different courtship signals|distinct mating behaviors;failure to recognize mates|mate recognition barrier^part of=prezygotic isolation
mechanical isolation^^reproductive barrier^reproductive structures incompatible|morphological mating incompatibility;prevents successful mating|prevents pollen transfer^part of=prezygotic isolation
gametic isolation^^reproductive barrier^gamete incompatibility|sperm and egg incompatible;failure of fertilization|gametes fail to fuse^part of=prezygotic isolation
hybrid inviability^^reproductive barrier^hybrid offspring fail to survive|hybrid developmental failure;after fertilization|zygote formed^part of=postzygotic isolation
hybrid sterility^^reproductive barrier^hybrid survives to adulthood|viable hybrid;fertility reduced|fails to produce functional gametes^part of=postzygotic isolation
hardy-weinberg equilibrium^^population genetics model^allele frequencies remain stable|constant genotype frequencies;random mating|absence of evolutionary forces^characteristic=constant allele and genotype frequencies
heterozygote advantage^^selection mechanism^heterozygote has higher fitness|heterozygous genotypes fitter;both homozygotes less fit|fitness lower in homozygotes^effect=maintenance of genetic polymorphism
frequency-dependent selection^^selection mechanism^fitness depends on frequency|frequency of phenotype influences fitness;relative prevalence of trait|changes with abundance of phenotype^characteristic=frequency-dependent fitness
sexual selection^^selection mechanism^differences in mating success|differential reproductive access;traits influence mate acquisition|traits increase mating success^cause=variation in mating success
kin selection^^selection mechanism^benefit to genetic relatives|helps relatives reproduce;shared alleles|inclusive fitness^effect=inclusive fitness benefits
inclusive fitness^^fitness concept^direct reproductive contribution|personal reproduction;indirect contribution through relatives|weighted effects on relatives^component=direct and indirect fitness
neutral evolution^^evolutionary process^mutations have little fitness effect|selectively neutral variants;random genetic drift|drift drives frequency change^cause=genetic drift
purifying selection^negative selection^selection mechanism^removes deleterious mutations|selects against harmful variants;conserves functional sequences|maintains functional sequence^effect=reduced frequency of deleterious alleles
positive selection^^selection mechanism^advantageous variants favored|beneficial mutation increases fitness;allele frequency rises|increased beneficial allele frequency^effect=increased frequency of beneficial alleles
balancing selection^^selection mechanism^maintains multiple alleles|preserves polymorphism;different alleles remain in population|allelic diversity retained^effect=maintenance of polymorphism
gene duplication^^evolutionary process^extra copy of a gene|duplicate gene copy;potential divergence of copies|copies can evolve new functions^product=paralogous genes
ortholog^^homologous gene relationship^homologous genes in different species|homologs across species;separated by speciation|arose by speciation^cause=speciation
paralog^^homologous gene relationship^homologous genes|related genes;arose by duplication|result of gene duplication^cause=gene duplication
monophyletic group^clade^phylogenetic group^contains common ancestor|includes most recent common ancestor;includes all descendants|all descendants included^characteristic=all descendants of common ancestor
paraphyletic group^^phylogenetic group^includes common ancestor|common ancestor included;excludes some descendants|not all descendants included^characteristic=some descendants excluded
polyphyletic group^^phylogenetic group^members from separate lineages|multiple evolutionary lineages;excludes most recent common ancestor|no included recent common ancestor^characteristic=ancestor not included
synapomorphy^^phylogenetic character^shared derived character|shared derived trait;supports a clade|diagnoses common ancestry of group^function=identify clade
symplesiomorphy^^phylogenetic character^shared ancestral feature|shared primitive character;predates focal clade|inherited from more distant common ancestor^characteristic=shared ancestral state
autapomorphy^^phylogenetic character^derived character|derived trait;unique to one terminal lineage|unique to one taxon^characteristic=unique derived state
molecular clock^^evolutionary inference model^sequence divergence|accumulation of substitutions;estimates divergence time|infers time since split^function=estimate divergence time
maximum parsimony^^phylogenetic inference method^fewest character changes|minimizes evolutionary changes;preferred tree topology|minimal number of state transitions^function=choose tree with fewest changes
outgroup comparison^^phylogenetic inference method^taxon outside focal group|external related taxon;polarity of character states|infers ancestral versus derived states^function=polarize character states
""")
infer=G.infer
