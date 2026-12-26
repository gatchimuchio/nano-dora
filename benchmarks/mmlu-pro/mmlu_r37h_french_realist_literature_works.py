# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: french realist literature works."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_french_realist_literature_works",concept_rows("""

"""),entity_rows("""
Lamiel~~creator=Stendhal;genre=novel
The Lily of the Valley (Balzac novel)~~creator=Honore de Balzac;genre=novel
Colonel Chabert~~creator=Honore de Balzac;genre=novella
Ursule Mirouet~~creator=Honore de Balzac;genre=novel
Bouvard et Pecuchet~~creator=Gustave Flaubert;genre=novel
Three Tales (Flaubert)~~creator=Gustave Flaubert;genre=story collection
The Temptation of Saint Anthony (Flaubert)~~creator=Gustave Flaubert;genre=prose poem
The Ladies Paradise~~creator=Emile Zola;genre=novel
The Earth (Zola novel)~~creator=Emile Zola;genre=novel
The Masterpiece (Zola novel)~~creator=Emile Zola;genre=novel
The Human Beast~~creator=Emile Zola;genre=novel
"""))
infer=G.infer
