# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: linguistics intellectual works."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_linguistics_intellectual_works",concept_rows("""

"""),entity_rows("""
Course in General Linguistics~~creator=Ferdinand de Saussure;domain=linguistics
Language (Bloomfield)~~creator=Leonard Bloomfield;domain=linguistics
Language An Introduction to the Study of Speech~~creator=Edward Sapir;domain=linguistics
Aspects of the Theory of Syntax~~creator=Noam Chomsky;domain=linguistics
Lectures on Government and Binding~~creator=Noam Chomsky;domain=linguistics
The Minimalist Program~~creator=Noam Chomsky;domain=linguistics
Knowledge of Language~~creator=Noam Chomsky;domain=linguistics
The Sound Pattern of English~~creator=Noam Chomsky and Morris Halle;domain=phonology
Metaphors We Live By~~creator=George Lakoff and Mark Johnson;domain=cognitive linguistics
Women Fire and Dangerous Things~~creator=George Lakoff;domain=cognitive linguistics
The Body in the Mind~~creator=Mark Johnson;domain=cognitive linguistics
Language and Symbolic Power~~creator=Pierre Bourdieu;domain=sociolinguistics
Sociolinguistic Patterns~~creator=William Labov;domain=sociolinguistics
Principles of Linguistic Change~~creator=William Labov;domain=linguistics
The Social Stratification of English in New York City~~creator=William Labov;domain=sociolinguistics
The Language of New Media~~creator=Lev Manovich;domain=media studies
Speech Acts (Searle)~~creator=John Searle;domain=philosophy of language
Expression and Meaning~~creator=John Searle;domain=philosophy of language
Intentionality (Searle)~~creator=John Searle;domain=philosophy of mind
"""))
infer=G.infer
