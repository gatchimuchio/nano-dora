# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: renaissance baroque paintings."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_renaissance_baroque_paintings",concept_rows("""

"""),entity_rows("""
The Birth of Venus (Botticelli painting)~~creator=Sandro Botticelli;genre=painting
Primavera (Botticelli painting)~~creator=Sandro Botticelli;genre=painting
The Mystical Nativity~~creator=Sandro Botticelli;genre=painting
The Calumny of Apelles~~creator=Sandro Botticelli;genre=painting
Pallas and the Centaur~~creator=Sandro Botticelli;genre=painting
The Annunciation (Leonardo painting)~~creator=Leonardo da Vinci;genre=painting
Ginevra de Benci~~creator=Leonardo da Vinci;genre=painting
Saint John the Baptist (Leonardo painting)~~creator=Leonardo da Vinci;genre=painting
The Tempest (Giorgione painting)~~creator=Giorgione;genre=painting
The Three Philosophers~~creator=Giorgione;genre=painting
Assumption of the Virgin (Titian painting)~~creator=Titian;genre=painting
Bacchus and Ariadne (Titian painting)~~creator=Titian;genre=painting
Diana and Actaeon (Titian painting)~~creator=Titian;genre=painting
Diana and Callisto (Titian painting)~~creator=Titian;genre=painting
The Flaying of Marsyas (Titian painting)~~creator=Titian;genre=painting
The Pesaro Madonna~~creator=Titian;genre=painting
The Entombment of Christ (Caravaggio)~~creator=Caravaggio;genre=painting
The Conversion on the Way to Damascus~~creator=Caravaggio;genre=painting
Supper at Emmaus (Caravaggio London)~~creator=Caravaggio;genre=painting
The Incredulity of Saint Thomas (Caravaggio)~~creator=Caravaggio;genre=painting
"""))
infer=G.infer
