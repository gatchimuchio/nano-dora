# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: dutch flemish art works."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_dutch_flemish_art_works",concept_rows("""

"""),entity_rows("""
The Music Lesson (Vermeer)~~creator=Johannes Vermeer;genre=painting
The Lacemaker (Vermeer)~~creator=Johannes Vermeer;genre=painting
The Geographer (Vermeer)~~creator=Johannes Vermeer;genre=painting
The Astronomer (Vermeer)~~creator=Johannes Vermeer;genre=painting
Christ in the House of Martha and Mary (Vermeer)~~creator=Johannes Vermeer;genre=painting
The Allegory of Faith~~creator=Johannes Vermeer;genre=painting
The Syndics of the Drapers Guild~~creator=Rembrandt;genre=painting
The Hundred Guilder Print~~creator=Rembrandt;genre=etching
The Elevation of the Cross (Rubens)~~creator=Peter Paul Rubens;genre=painting
The Descent from the Cross (Rubens)~~creator=Peter Paul Rubens;genre=painting
The Garden of Love (Rubens)~~creator=Peter Paul Rubens;genre=painting
The Three Graces (Rubens)~~creator=Peter Paul Rubens;genre=painting
The Consequences of War~~creator=Peter Paul Rubens;genre=painting
The Adoration of the Mystic Lamb~~creator=Jan van Eyck and Hubert van Eyck;genre=altarpiece
The Crucifixion and Last Judgement diptych~~creator=Jan van Eyck;genre=painting
"""))
infer=G.infer
