# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: anthropology methods."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_anthropology_methods",concept_rows("""
cultural ecology~~Anthropological concepts~environmental constraints;adaptive cultural practices~function=examine interaction between culture and environment
cultural materialism~~Anthropological concepts~material conditions;production and reproduction practices~function=explain cultural patterns through infrastructure
reflexive ethnography~~Anthropological concepts~researcher's social position;effects on representation~function=evaluate the researcher's influence on field accounts
ethnogenesis~~Anthropological concepts~emergence of group identity;historical and social interactions~function=explain formation of ethnic identities
liminality~~Anthropological concepts~threshold stage of ritual;ambiguous social status~function=describe transitional position between established roles
communitas~~Anthropological concepts~shared transitional experience;temporary reduced hierarchy~function=explain solidarity among participants in liminal situations
unilineal descent~~Anthropological concepts~single parental line;descent membership rule~function=organize kinship through one line
"""),entity_rows("""

"""))
infer=G.infer
