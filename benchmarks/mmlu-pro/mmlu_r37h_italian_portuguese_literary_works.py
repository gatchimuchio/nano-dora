# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: italian portuguese literary works."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_italian_portuguese_literary_works",concept_rows("""

"""),entity_rows("""
One No One and One Hundred Thousand~~creator=Luigi Pirandello;genre=novel
Henry IV (Pirandello play)~~creator=Luigi Pirandello;genre=play
Right You Are If You Think So~~creator=Luigi Pirandello;genre=play
Each in His Own Way~~creator=Luigi Pirandello;genre=play
A Man with a Flower in His Mouth~~creator=Luigi Pirandello;genre=play
The Count of Carmagnola~~creator=Alessandro Manzoni;genre=tragedy
Adelchi~~creator=Alessandro Manzoni;genre=tragedy
The House by the Medlar Tree~~creator=Giovanni Verga;genre=novel
Mastro don Gesualdo~~creator=Giovanni Verga;genre=novel
Little Novels of Sicily~~creator=Giovanni Verga;genre=story collection
The Nonexistent Knight~~creator=Italo Calvino;genre=novel
The Castle of Crossed Destinies~~creator=Italo Calvino;genre=novel
Cosmicomics~~creator=Italo Calvino;genre=story collection
Marcovaldo~~creator=Italo Calvino;genre=story collection
The Path to the Nest of Spiders~~creator=Italo Calvino;genre=novel
The Maias~~creator=Eca de Queiros;genre=novel
Cousin Basilio~~creator=Eca de Queiros;genre=novel
The Crime of Father Amaro~~creator=Eca de Queiros;genre=novel
The City and the Mountains~~creator=Eca de Queiros;genre=novel
The Relic (Eca novel)~~creator=Eca de Queiros;genre=novel
"""))
infer=G.infer
