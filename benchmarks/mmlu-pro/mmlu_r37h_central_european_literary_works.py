# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: central european literary works."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_central_european_literary_works",concept_rows("""

"""),entity_rows("""
The Sleepwalkers (Broch novel)~~creator=Hermann Broch;genre=novel trilogy
The Death of Virgil~~creator=Hermann Broch;genre=novel
The Guiltless~~creator=Hermann Broch;genre=novel
The Man Without Qualities~~creator=Robert Musil;genre=novel
The Confusions of Young Torless~~creator=Robert Musil;genre=novel
Three Women (Musil collection)~~creator=Robert Musil;genre=novella collection
The World of Yesterday~~creator=Stefan Zweig;genre=memoir
Beware of Pity~~creator=Stefan Zweig;genre=novel
Confusion of Feelings~~creator=Stefan Zweig;genre=novella
The Royal Game~~creator=Stefan Zweig;genre=novella
Letter from an Unknown Woman~~creator=Stefan Zweig;genre=novella
The Radetzky March~~creator=Joseph Roth;genre=novel
The Emperor's Tomb~~creator=Joseph Roth;genre=novel
Job (Roth novel)~~creator=Joseph Roth;genre=novel
The Hotel Savoy~~creator=Joseph Roth;genre=novel
The Legend of the Holy Drinker~~creator=Joseph Roth;genre=novella
The Castle (Kafka novel)~~creator=Franz Kafka;genre=novel
Amerika (Kafka novel)~~creator=Franz Kafka;genre=novel
Letter to His Father~~creator=Franz Kafka;genre=letter
The Goalie's Anxiety at the Penalty Kick~~creator=Peter Handke;genre=novel
"""))
infer=G.infer
