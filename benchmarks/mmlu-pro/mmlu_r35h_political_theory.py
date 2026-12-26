# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: political theory."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_political_theory",concept_rows("""
civic republicanism~~Political thought~freedom as non-domination;citizen participation~function=oppose arbitrary power through civic institutions
communitarian critique~~Political thought~socially embedded identities;shared practices and values~function=question exclusively individualist accounts of political morality
epistemic democracy~~Political thought~collective judgment quality;procedural knowledge benefits~function=evaluate democratic processes by their truth-seeking capacity
agonistic pluralism~~Political thought~persistent political disagreement;legitimate adversaries~function=institutionalize conflict without demanding consensus
political obligation~~Political thought~duty to obey law;legitimacy of authority~function=examine grounds of an individual's responsibility to political institutions
multicultural citizenship~~Political thought~group-differentiated recognition;equal civic standing~function=consider accommodation of distinct cultural communities
cosmopolitanism~~Political thought~moral community across borders;universal human standing~function=extend political and ethical concern beyond nationality
recognition justice~~Political thought~respect for social identities;avoidance of status subordination~function=address injustice arising from misrecognition
"""),entity_rows("""

"""))
infer=G.infer
