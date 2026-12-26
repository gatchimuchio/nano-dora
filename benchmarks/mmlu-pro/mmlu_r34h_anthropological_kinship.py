# SPDX-License-Identifier: Apache-2.0
"""Independent typed concept knowledge: anthropological kinship."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows
G=KnowledgeGraph("r34h_anthropological_kinship",concept_rows("""
ambilineal descent~~social anthropology~individual may affiliate with descent group through mother or father;choice differs from simultaneous bilateral tracing~function=describe flexible unilineal affiliation
double descent~~social anthropology~different rights or membership traced separately through maternal and paternal lines;both unilineal descent principles coexist in differentiated functions~function=classify complementary descent systems
parallel cousins~~social anthropology~children of same sex siblings are cousins;father brother children or mother sister children~function=identify same sex sibling line cousin category
cross cousins~~social anthropology~children of opposite sex siblings are cousins;father sister children or mother brother children~function=identify opposite sex sibling line cousin category
avunculate~~social anthropology~institutionally significant relation between maternal uncle and sister children;rights or obligations may center on that relationship~function=describe maternal uncle social role
avunculocal residence~~social anthropology~married partners reside near husband's maternal uncle;residential pattern related to maternal descent obligations~function=classify uncle centered postmarital residence
ambilocal residence~~social anthropology~married partners choose residence near either spouse's family;choice may vary with practical circumstances~function=classify optional kin centered residence
clan anthropology~~social anthropology~group claims shared ancestor though genealogical connections may not be fully traceable;membership defined by descent attribution~function=describe putative common descent grouping
lineage anthropology~~social anthropology~members trace genealogical links to acknowledged common ancestor;descent relationships can be socially enumerated~function=describe traceable descent grouping
kindred anthropology~~social anthropology~ego centered network of relatives through multiple descent links;membership varies with focal individual~function=describe personal bilateral kin network
fictive kinship~~social anthropology~socially recognized kin-like relation without necessary blood or marital connection;rights or obligations constituted through cultural arrangements~function=describe kin relations formed through social recognition
bridewealth~~social anthropology~transfer from groom side toward bride side in connection with marriage;linked to recognition of marital relationship under local custom~function=classify directional marriage exchange
dowry anthropological~~social anthropology~transfer of resources from bride side associated with marriage;may support bride or conjugal household according to cultural rules~function=classify resources transferred from bride side
generalized reciprocity~~social anthropology~gift or aid provided without immediate specified equivalent return;often characteristic of close social relationships~function=describe open ended exchange obligations
balanced reciprocity~~social anthropology~exchange anticipates equivalent return within socially understood time;explicit balance distinguishes it from open ended aid~function=describe expected reciprocal equivalence
negative reciprocity~~social anthropology~party seeks gain at expense of exchange partner;interest in maximizing own return predominates~function=classify adversarial exchange orientation
"""),())
infer=G.infer
