# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: comparative constitutional doctrines."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_comparative_constitutional_doctrines",concept_rows("""
constituent power~~constitutional law comparative concepts~authority establishes or fundamentally replaces constitutional order;distinct from ordinary authority created by constitution~function=differentiate founding from constituted powers
constituted power~~constitutional law comparative concepts~public institution derives authority from established constitution;action remains bounded by applicable constitutional competence~function=assess delegated constitutional authority
entrenched constitutional clause~~constitutional law comparative concepts~specified constitutional provision requires special amendment procedure;ordinary legislation cannot change it through regular procedure~function=protect higher order rules from routine revision
unamendable constitutional provision~~constitutional law comparative concepts~constitutional rule purports to prohibit revision of designated fundamentals;substantive limit constrains even amendment authorities~function=define constitutional identity limit
prospective invalidation~~constitutional law comparative concepts~constitutional decision takes invalidity effect at future time;delay allows transition or legislative response~function=manage consequences of constitutional judgment
political question doctrine~~constitutional law comparative concepts~certain controversies are assigned to political branches or lack judicial standards;court may decline adjudication based on institutional competence~function=delimit judicially manageable disputes
declaration of incompatibility~~constitutional law comparative concepts~review body formally identifies statute inconsistency with protected rights;under specified system declaration need not invalidate enactment itself~function=signal rights conflict to political branches
"""),entity_rows("""

"""))
infer=G.infer
