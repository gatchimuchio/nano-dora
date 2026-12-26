# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: philosophy language mind works."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_philosophy_language_mind_works",concept_rows("""

"""),entity_rows("""
Wittgenstein on Rules and Private Language~~creator=Saul Kripke;domain=philosophy of language
Reference and Existence~~creator=Saul Kripke;domain=philosophy of language
The Roots of Reference~~creator=Willard Van Orman Quine;domain=philosophy of language
Ontological Relativity and Other Essays~~creator=Willard Van Orman Quine;domain=philosophy
Pursuit of Truth~~creator=Willard Van Orman Quine;domain=philosophy
The Ways of Paradox and Other Essays~~creator=Willard Van Orman Quine;domain=logic
The View from Nowhere~~creator=Thomas Nagel;domain=philosophy
Mortal Questions~~creator=Thomas Nagel;domain=philosophy
Equality and Partiality~~creator=Thomas Nagel;domain=political philosophy
The Examined Life (Nozick)~~creator=Robert Nozick;domain=philosophy
Invariances~~creator=Robert Nozick;domain=philosophy
The Intentional Stance~~creator=Daniel Dennett;domain=philosophy of mind
Elbow Room (Dennett)~~creator=Daniel Dennett;domain=philosophy of action
Content and Consciousness~~creator=Daniel Dennett;domain=philosophy of mind
"""))
infer=G.infer
