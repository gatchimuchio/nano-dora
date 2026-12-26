# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: cultural anthropology economic exchange."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_cultural_anthropology_economic_exchange",concept_rows("""
redistribution anthropological~~cultural anthropology exchange and material practice~resources flow to central authority and are reallocated outward;allocation is mediated by institution or leader~function=organize central distribution system
market exchange anthropology~~cultural anthropology exchange and material practice~transfer is coordinated by price and impersonal exchange mechanisms;social reciprocity need not determine payment equivalence~function=describe price mediated resource transfer
prestige economy~~cultural anthropology exchange and material practice~valued goods circulate to signal status and social standing;exchange significance exceeds consumption utility~function=explain status linked resource circulation
gift obligation anthropology~~cultural anthropology exchange and material practice~giving receiving and reciprocating create social relationship duties;gift is not merely unilateral material transfer~function=analyze relational binding effect of gifts
inalienable possession~~cultural anthropology exchange and material practice~item retains enduring association with person or group despite transfer;ownership meaning extends beyond ordinary alienable commodity~function=describe continuing identity in object circulation
spheres of exchange~~cultural anthropology exchange and material practice~goods are classified into domains with distinct conversion norms;cross sphere transfers may be restricted or morally evaluated~function=analyze culturally bounded equivalence
commodity biography~~cultural anthropology exchange and material practice~object meanings and statuses change across stages of circulation;same object may become commodity gift heirloom or sacred item~function=trace social life of material objects
material agency anthropology~~cultural anthropology exchange and material practice~objects participate in shaping action and social relationships;human intentions alone do not exhaust explanation of interaction~function=analyze material mediation of practices
practice theory anthropology~~cultural anthropology exchange and material practice~routine actions reproduce or transform social structures;agency and structural conditions are examined together~function=explain culture through situated practice
structural ritual liminality~~cultural anthropology exchange and material practice~participant occupies transitional status between recognized roles;ordinary social classification is temporarily suspended~function=describe transitional ritual phase
communitas ritual~~cultural anthropology exchange and material practice~temporary sense of egalitarian social togetherness arises in liminal setting;usual hierarchical distinctions can recede~function=describe relational experience in ritual transition
rites of intensification~~cultural anthropology exchange and material practice~collective ceremony reinforces established group solidarity or seasonal order;focus is shared social continuity rather than individual status passage~function=distinguish maintenance ceremony
rituals of reversal~~cultural anthropology exchange and material practice~temporarily sanctioned inversion of ordinary hierarchical roles occurs;normal social structure returns after bounded period~function=analyze symbolic inversion in collective practice
"""),entity_rows("""

"""))
infer=G.infer
