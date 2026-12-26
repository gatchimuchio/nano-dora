# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: comparative religious practices."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_comparative_religious_practices",concept_rows("""
theurgy~~comparative religion concepts~ritual practice aims at participation in or contact with divine powers;practice connected with mystical transformation in specified traditions~function=describe ritual mediated divine participation
mystagogical instruction~~comparative religion concepts~initiate taught meaning of rites after or around initiation;instruction interprets ritual participation~function=support deeper understanding of religious initiation
aniconism~~comparative religion concepts~religious tradition restricts particular figural representations of sacred reality;avoidance may vary by subject setting and practice~function=describe limits on sacred depiction
iconoclasm~~comparative religion concepts~religious or political movement destroys or rejects sacred images;contestation concerns legitimacy of representation~function=analyze conflict over religious imagery
hierophany~~comparative religion concepts~sacred is understood as manifested through object place or event;ordinary reality takes on sacred significance~function=describe manifestation of sacred
liminal ritual status~~comparative religion concepts~participant occupies threshold between recognized social statuses;ordinary role temporarily suspended during transition~function=analyze transitional ritual condition
syncretic religious practice~~comparative religion concepts~elements from different religious traditions are combined or reinterpreted;historical contact shapes new religious forms~function=analyze blending of religious traditions
exvoto object~~comparative religion concepts~item dedicated in response to fulfilled vow or perceived divine aid;object records gratitude or petition history~function=identify material witness of devotional exchange
"""),entity_rows("""

"""))
infer=G.infer
