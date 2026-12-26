# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: literary analysis."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_literary_analysis",concept_rows("""
diegesis~~Literary theory~represented story world;events within fictional reality~function=distinguish internal narrative events from storytelling apparatus
intertextuality~~Literary theory~relations between texts;allusions and transformations~function=interpret meaning through textual connections
palimpsest~~Literary theory~layered traces;earlier inscription beneath later one~function=describe surviving textual or cultural layers
ekphrasis~~Literary theory~verbal description;work of visual art~function=represent a visual object in language
"""),entity_rows("""

"""))
infer=G.infer
