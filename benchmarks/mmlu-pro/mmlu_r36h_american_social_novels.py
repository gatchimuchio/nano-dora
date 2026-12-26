# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: american social novels."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_american_social_novels",concept_rows("""

"""),entity_rows("""
The House of Mirth~~creator=Edith Wharton;genre=novel
The Reef (Wharton novel)~~creator=Edith Wharton;genre=novel
Summer (Wharton novel)~~creator=Edith Wharton;genre=novella
An American Tragedy~~creator=Theodore Dreiser;genre=novel
The Financier (Dreiser novel)~~creator=Theodore Dreiser;genre=novel
The Titan (Dreiser novel)~~creator=Theodore Dreiser;genre=novel
Main Street (Lewis novel)~~creator=Sinclair Lewis;genre=novel
Babbitt (Lewis novel)~~creator=Sinclair Lewis;genre=novel
Arrowsmith (Lewis novel)~~creator=Sinclair Lewis;genre=novel
The 42nd Parallel~~creator=John Dos Passos;genre=novel
Nineteen Nineteen (Dos Passos novel)~~creator=John Dos Passos;genre=novel
The Big Money~~creator=John Dos Passos;genre=novel
Manhattan Transfer (Dos Passos novel)~~creator=John Dos Passos;genre=novel
Winesburg Ohio~~creator=Sherwood Anderson;genre=short story cycle
The Bridge of San Luis Rey~~creator=Thornton Wilder;genre=novel
The Ides of March (Wilder novel)~~creator=Thornton Wilder;genre=novel
A Death in the Family (Agee novel)~~creator=James Agee;genre=novel
Let Us Now Praise Famous Men~~creator=James Agee;genre=documentary prose
The Sheltering Sky~~creator=Paul Bowles;genre=novel
The Spider's House~~creator=Paul Bowles;genre=novel
The Heart Is a Lonely Hunter~~creator=Carson McCullers;genre=novel
The Member of the Wedding~~creator=Carson McCullers;genre=novel
The Ballad of the Sad Cafe~~creator=Carson McCullers;genre=novella
Reflections in a Golden Eye~~creator=Carson McCullers;genre=novel
The Optimist's Daughter~~creator=Eudora Welty;genre=novel
Delta Wedding~~creator=Eudora Welty;genre=novel
The Ponder Heart~~creator=Eudora Welty;genre=novella
"""))
infer=G.infer
