# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: visual works europe."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_visual_works_europe",concept_rows("""

"""),entity_rows("""
The Man with a Red Turban~~creator=Jan van Eyck;genre=painting
The Descent from the Cross (Van der Weyden)~~creator=Rogier van der Weyden;genre=painting
The Seven Sacraments Altarpiece~~creator=Rogier van der Weyden;genre=painting
Portinari Altarpiece~~creator=Hugo van der Goes;genre=painting
The Ship of Fools (Bosch painting)~~creator=Hieronymus Bosch;genre=painting
The Harvesters (Bruegel painting)~~creator=Pieter Bruegel the Elder;genre=painting
The Peasant Dance~~creator=Pieter Bruegel the Elder;genre=painting
The Blind Leading the Blind (Bruegel painting)~~creator=Pieter Bruegel the Elder;genre=painting
The Return of the Prodigal Son (Rembrandt)~~creator=Rembrandt van Rijn;genre=painting
The Milkmaid (Vermeer)~~creator=Johannes Vermeer;genre=painting
The Art of Painting (Vermeer)~~creator=Johannes Vermeer;genre=painting
The Concert (Vermeer)~~creator=Johannes Vermeer;genre=painting
Las Hilanderas~~creator=Diego Velazquez;genre=painting
The Disrobing of Christ (El Greco)~~creator=El Greco;genre=painting
"""))
infer=G.infer
