# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: anthropology kinship exchange."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_anthropology_kinship_exchange",concept_rows("""
bilateral kindred~~anthropological social organization~relatives traced through both parents around particular individual;membership differs for each focal person~function=describe ego centered kin network
clan exogamy~~anthropological social organization~marriage occurs outside defined clan membership;rule connects distinct groups through marriage~function=regulate intergroup alliances
endogamous marriage group~~anthropological social organization~marriage expected within defined social category;practice reproduces group boundaries~function=maintain category based social relations
levirate marriage~~anthropological social organization~widow marries deceased husband's brother or specified male relative under tradition;practice may maintain affinal ties and household continuity~function=describe kinship continuity institution
sororate marriage~~anthropological social organization~widower marries deceased wife's sister or other specified female relative under tradition;practice maintains alliance between kin groups~function=describe affinal continuity institution
"""),entity_rows("""

"""))
infer=G.infer
