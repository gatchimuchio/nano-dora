# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: japanese literary works."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_japanese_literary_works",concept_rows("""

"""),entity_rows("""
The Sarashina Diary~~creator=Sugawara no Takasue's daughter;genre=diary
The Tosa Diary~~creator=Ki no Tsurayuki;genre=diary
The Kagero Diary~~creator=Fujiwara no Michitsuna's mother;genre=diary
The Narrow Road to the Deep North (Basho)~~creator=Matsuo Basho;genre=travel diary
Villon's Wife~~creator=Osamu Dazai;genre=short story
The Ruined Map~~creator=Kobo Abe;genre=novel
The Ark Sakura~~creator=Kobo Abe;genre=novel
Hard Boiled Wonderland and the End of the World~~creator=Haruki Murakami;genre=novel
After Dark (Murakami novel)~~creator=Haruki Murakami;genre=novel
"""))
infer=G.infer
