# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: russian literary works."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_russian_literary_works",concept_rows("""

"""),entity_rows("""
The Demon (Lermontov poem)~~creator=Mikhail Lermontov;genre=poem
Masquerade (Lermontov play)~~creator=Mikhail Lermontov;genre=play
Home of the Gentry~~creator=Ivan Turgenev;genre=novel
On the Eve (Turgenev novel)~~creator=Ivan Turgenev;genre=novel
Smoke (Turgenev novel)~~creator=Ivan Turgenev;genre=novel
First Love (Turgenev novella)~~creator=Ivan Turgenev;genre=novella
A Common Story (Goncharov)~~creator=Ivan Goncharov;genre=novel
The Precipice (Goncharov novel)~~creator=Ivan Goncharov;genre=novel
My Past and Thoughts~~creator=Alexander Herzen;genre=memoir
Who Is to Blame~~creator=Alexander Herzen;genre=novel
The History of a Town~~creator=Mikhail Saltykov-Shchedrin;genre=satirical novel
The Little Golden Calf~~creator=Ilya Ilf and Yevgeny Petrov;genre=novel
My Sister Life~~creator=Boris Pasternak;genre=poetry collection
The River Potudan~~creator=Andrei Platonov;genre=short story
"""))
infer=G.infer
