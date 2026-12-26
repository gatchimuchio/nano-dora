# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: syntax advanced."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_syntax_advanced",concept_rows("""
ergative alignment~~syntactic structures and relations~transitive patient groups with intransitive subject;transitive agent receives distinct marking~function=describe absolutive-ergative alignment
accusative alignment~~syntactic structures and relations~transitive agent groups with intransitive subject;transitive patient receives distinct marking~function=describe nominative-accusative alignment
tripartite alignment~~syntactic structures and relations~intransitive subject transitive agent and transitive patient differ;each argument category receives distinct encoding~function=describe three-way argument marking
anticausative construction~~syntactic structures and relations~change event appears without external causer;affected participant serves as subject~function=describe spontaneous-change construction
middle voice~~syntactic structures and relations~subject is affected by or involved in action;grammar contrasts middle with other voice possibilities~function=describe subject-involving verbal voice
raising construction~~syntactic structures and relations~surface subject is interpreted within embedded predicate;higher verb assigns no independent semantic role to raised nominal~function=describe displacement of embedded subject
control construction~~syntactic structures and relations~unexpressed embedded subject is linked to matrix argument;controller receives semantic role in higher clause~function=describe coindexed embedded participant
extraposition~~syntactic structures and relations~structurally heavy constituent appears later than expected;placeholder or rearrangement occupies earlier position~function=describe rightward constituent placement
left dislocation~~syntactic structures and relations~topic nominal appears outside ordinary clause;resumptive element occurs inside clause~function=describe detached initial topic
right dislocation~~syntactic structures and relations~nominal occurs after core clause;pronominal element in clause anticipates referent~function=describe detached final clarification
topicalization~~syntactic structures and relations~constituent is fronted as discourse topic;ordinary gap or dependency remains in clause~function=describe topic-driven movement
cleft construction~~syntactic structures and relations~sentence divides proposition into focused constituent and relative-like part;copular frame highlights information focus~function=describe syntactic focus partition
pseudocleft construction~~syntactic structures and relations~free relative combines with copular focus;one component identifies variable from wh-expression~function=describe focus construction based on free relative
gapping coordination~~syntactic structures and relations~repeated predicate is absent in noninitial conjunct;contrastive remnants preserve parallel structure~function=describe coordinate predicate ellipsis
sluicing~~syntactic structures and relations~embedded interrogative retains wh-expression only;recoverable clause content is elided~function=describe wh-remnant ellipsis
do support~~syntactic structures and relations~auxiliary do is inserted where lexical verb lacks required operator;negation question or emphasis motivates insertion~function=describe English auxiliary insertion
"""),entity_rows("""

"""))
infer=G.infer
