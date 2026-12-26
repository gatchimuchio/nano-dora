# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: german classical modern works."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_german_classical_modern_works",concept_rows("""

"""),entity_rows("""
Berlin Alexanderplatz~~creator=Alfred Doblin;genre=novel
Wallenstein (Doblin novel)~~creator=Alfred Doblin;genre=novel
November 1918 (Doblin novel series)~~creator=Alfred Doblin;genre=novel series
Wilhelm Meister's Journeyman Years~~creator=Johann Wolfgang von Goethe;genre=novel
Egmont (Goethe play)~~creator=Johann Wolfgang von Goethe;genre=play
Iphigenia in Tauris (Goethe play)~~creator=Johann Wolfgang von Goethe;genre=play
Torquato Tasso (Goethe play)~~creator=Johann Wolfgang von Goethe;genre=play
Don Carlos (Schiller play)~~creator=Friedrich Schiller;genre=play
Mary Stuart (Schiller play)~~creator=Friedrich Schiller;genre=play
The Bride of Messina~~creator=Friedrich Schiller;genre=play
The Lost Honour of Katharina Blum~~creator=Heinrich Boll;genre=novella
Billiards at Half Past Nine~~creator=Heinrich Boll;genre=novel
The Clown (Boll novel)~~creator=Heinrich Boll;genre=novel
Group Portrait with Lady~~creator=Heinrich Boll;genre=novel
The Silent Angel~~creator=Heinrich Boll;genre=novel
The Flounder~~creator=Gunter Grass;genre=novel
Cat and Mouse (Grass novella)~~creator=Gunter Grass;genre=novella
Dog Years (Grass novel)~~creator=Gunter Grass;genre=novel
"""))
infer=G.infer
