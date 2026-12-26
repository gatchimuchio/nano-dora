# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: victorian poetry prose."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_victorian_poetry_prose",concept_rows("""

"""),entity_rows("""
The Palace of Art~~creator=Alfred Tennyson;genre=poem
Maud (Tennyson poem)~~creator=Alfred Tennyson;genre=poem
Idylls of the King~~creator=Alfred Tennyson;genre=poem cycle
The Princess (Tennyson poem)~~creator=Alfred Tennyson;genre=poem
The Lady of Shalott~~creator=Alfred Tennyson;genre=poem
Men and Women (Browning collection)~~creator=Robert Browning;genre=poetry collection
Dramatis Personae (Browning collection)~~creator=Robert Browning;genre=poetry collection
The Ring and the Book~~creator=Robert Browning;genre=verse novel
Pippa Passes~~creator=Robert Browning;genre=verse drama
The Bishop Orders His Tomb at Saint Praxed's Church~~creator=Robert Browning;genre=dramatic monologue
The Scholar Gipsy~~creator=Matthew Arnold;genre=poem
Thyrsis~~creator=Matthew Arnold;genre=elegy
Sohrab and Rustum~~creator=Matthew Arnold;genre=poem
Empedocles on Etna~~creator=Matthew Arnold;genre=poem
Goblin Market~~creator=Christina Rossetti;genre=poem
Monna Innominata~~creator=Christina Rossetti;genre=sonnet sequence
The House of Life (Rossetti sequence)~~creator=Dante Gabriel Rossetti;genre=sonnet sequence
Sister Helen~~creator=Dante Gabriel Rossetti;genre=ballad
North and South (Gaskell novel)~~creator=Elizabeth Gaskell;genre=novel
Sylvia's Lovers~~creator=Elizabeth Gaskell;genre=novel
Ruth (Gaskell novel)~~creator=Elizabeth Gaskell;genre=novel
"""))
infer=G.infer
