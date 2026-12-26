# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: british modern fiction works."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_british_modern_fiction_works",concept_rows("""

"""),entity_rows("""
The Heat of the Day~~creator=Elizabeth Bowen;genre=novel
The Death of the Heart~~creator=Elizabeth Bowen;genre=novel
The Last September~~creator=Elizabeth Bowen;genre=novel
To the North~~creator=Elizabeth Bowen;genre=novel
The Little Girls (Bowen novel)~~creator=Elizabeth Bowen;genre=novel
A World of Love~~creator=Elizabeth Bowen;genre=novel
The House in Paris~~creator=Elizabeth Bowen;genre=novel
The Waves (Woolf novel)~~creator=Virginia Woolf;genre=novel
The Years (Woolf novel)~~creator=Virginia Woolf;genre=novel
Night and Day (Woolf novel)~~creator=Virginia Woolf;genre=novel
The Newcomes~~creator=William Makepeace Thackeray;genre=novel
Pendennis~~creator=William Makepeace Thackeray;genre=novel
The Virginians~~creator=William Makepeace Thackeray;genre=novel
The Rose and the Ring~~creator=William Makepeace Thackeray;genre=novella
The History of Henry Esmond~~creator=William Makepeace Thackeray;genre=novel
The Luck of Barry Lyndon~~creator=William Makepeace Thackeray;genre=novel
The Book of Snobs~~creator=William Makepeace Thackeray;genre=satire
Villette~~creator=Charlotte Bronte;genre=novel
Shirley (Bronte novel)~~creator=Charlotte Bronte;genre=novel
Agnes Grey~~creator=Anne Bronte;genre=novel
The Tenant of Wildfell Hall~~creator=Anne Bronte;genre=novel
"""))
infer=G.infer
