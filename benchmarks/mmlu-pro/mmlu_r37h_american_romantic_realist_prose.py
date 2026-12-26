# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: american romantic realist prose."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_american_romantic_realist_prose",concept_rows("""

"""),entity_rows("""
Tanglewood Tales~~creator=Nathaniel Hawthorne;genre=story collection
White Jacket~~creator=Herman Melville;genre=novel
The Confidence Man (Melville novel)~~creator=Herman Melville;genre=novel
The Encantadas~~creator=Herman Melville;genre=story sketches
The Piazza Tales~~creator=Herman Melville;genre=story collection
The Tragic Muse~~creator=Henry James;genre=novel
The Sacred Fount~~creator=Henry James;genre=novel
The Wings of the Dove~~creator=Henry James;genre=novel
"""))
infer=G.infer
