# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: european stage works."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_european_stage_works",concept_rows("""

"""),entity_rows("""
When We Dead Awaken~~creator=Henrik Ibsen;genre=play
Creditors (Strindberg play)~~creator=August Strindberg;genre=play
To Damascus~~creator=August Strindberg;genre=play trilogy
The Dance of Death (Strindberg play)~~creator=August Strindberg;genre=play
The Philistines (Gorky play)~~creator=Maxim Gorky;genre=play
The Weavers (Hauptmann play)~~creator=Gerhart Hauptmann;genre=play
Before Sunrise (Hauptmann play)~~creator=Gerhart Hauptmann;genre=play
The Visit (Durrenmatt play)~~creator=Friedrich Durrenmatt;genre=play
The Physicists (Durrenmatt play)~~creator=Friedrich Durrenmatt;genre=play
The Fire Raisers~~creator=Max Frisch;genre=play
Andorra (Frisch play)~~creator=Max Frisch;genre=play
The Bald Soprano~~creator=Eugene Ionesco;genre=play
The Chairs (Ionesco play)~~creator=Eugene Ionesco;genre=play
Rhinoceros (Ionesco play)~~creator=Eugene Ionesco;genre=play
Exit the King~~creator=Eugene Ionesco;genre=play
The Lesson (Ionesco play)~~creator=Eugene Ionesco;genre=play
The Maids (Genet play)~~creator=Jean Genet;genre=play
The Balcony (Genet play)~~creator=Jean Genet;genre=play
The Screens (Genet play)~~creator=Jean Genet;genre=play
"""))
infer=G.infer
