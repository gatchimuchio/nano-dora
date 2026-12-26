# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: americas literature modern."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_americas_literature_modern",concept_rows("""

"""),entity_rows("""
The Bad Girl (Vargas Llosa novel)~~creator=Mario Vargas Llosa;genre=novel
Of Love and Other Demons~~creator=Gabriel Garcia Marquez;genre=novel
The Savage Detectives~~creator=Roberto Bolano;genre=novel
2666 (Bolano novel)~~creator=Roberto Bolano;genre=novel
By Night in Chile~~creator=Roberto Bolano;genre=novella
Distant Star~~creator=Roberto Bolano;genre=novel
The Tunnel (Sabato novel)~~creator=Ernesto Sabato;genre=novel
On Heroes and Tombs~~creator=Ernesto Sabato;genre=novel
The Farming of Bones~~creator=Edwidge Danticat;genre=novel
Breath Eyes Memory~~creator=Edwidge Danticat;genre=novel
The Dew Breaker~~creator=Edwidge Danticat;genre=fiction
The Lone Ranger and Tonto Fistfight in Heaven~~creator=Sherman Alexie;genre=short story collection
Reservation Blues~~creator=Sherman Alexie;genre=novel
Green Grass Running Water~~creator=Thomas King;genre=novel
The Diviners (Laurence novel)~~creator=Margaret Laurence;genre=novel
The Stone Angel~~creator=Margaret Laurence;genre=novel
The Book of Negroes~~creator=Lawrence Hill;genre=novel
"""))
infer=G.infer
