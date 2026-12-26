# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: asian modern literature."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_asian_modern_literature",concept_rows("""

"""),entity_rows("""
The Key (Tanizaki novel)~~creator=Junichiro Tanizaki;genre=novel
A Pale View of Hills~~creator=Kazuo Ishiguro;genre=novel
An Artist of the Floating World~~creator=Kazuo Ishiguro;genre=novel
The Wild Geese (Mori novel)~~creator=Ogai Mori;genre=novel
The Dancing Girl (Mori story)~~creator=Ogai Mori;genre=short story
The Broken Commandment~~creator=Toson Shimazaki;genre=novel
The Miner (Soseki novel)~~creator=Natsume Soseki;genre=novel
The Gate (Soseki novel)~~creator=Natsume Soseki;genre=novel
The Diary of a Madman (Lu Xun story)~~creator=Lu Xun;genre=short story
Teahouse (Lao She play)~~creator=Lao She;genre=play
To Live (Yu Hua novel)~~creator=Yu Hua;genre=novel
"""))
infer=G.infer
