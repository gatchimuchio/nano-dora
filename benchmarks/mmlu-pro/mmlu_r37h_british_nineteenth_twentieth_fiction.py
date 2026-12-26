# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: british nineteenth twentieth fiction."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_british_nineteenth_twentieth_fiction",concept_rows("""

"""),entity_rows("""
Can You Forgive Her~~creator=Anthony Trollope;genre=novel
Phineas Finn~~creator=Anthony Trollope;genre=novel
Phineas Redux~~creator=Anthony Trollope;genre=novel
The Eustace Diamonds~~creator=Anthony Trollope;genre=novel
The Prime Minister (Trollope novel)~~creator=Anthony Trollope;genre=novel
The Duke's Children~~creator=Anthony Trollope;genre=novel
The Loved One~~creator=Evelyn Waugh;genre=novel
Decline and Fall~~creator=Evelyn Waugh;genre=novel
Vile Bodies~~creator=Evelyn Waugh;genre=novel
Black Mischief~~creator=Evelyn Waugh;genre=novel
A Handful of Dust~~creator=Evelyn Waugh;genre=novel
Scoop (Waugh novel)~~creator=Evelyn Waugh;genre=novel
Put Out More Flags~~creator=Evelyn Waugh;genre=novel
Helena (Waugh novel)~~creator=Evelyn Waugh;genre=novel
The Ordeal of Gilbert Pinfold~~creator=Evelyn Waugh;genre=novel
Sword of Honour~~creator=Evelyn Waugh;genre=novel trilogy
The Good Soldier~~creator=Ford Madox Ford;genre=novel
Parade's End~~creator=Ford Madox Ford;genre=novel tetralogy
The Fifth Queen~~creator=Ford Madox Ford;genre=novel trilogy
"""))
infer=G.infer
