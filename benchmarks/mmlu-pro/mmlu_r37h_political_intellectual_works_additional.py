# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: political intellectual works additional."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_political_intellectual_works_additional",concept_rows("""

"""),entity_rows("""
The Civic Culture~~creator=Gabriel Almond and Sidney Verba;domain=political science
Party Systems and Voter Alignments~~creator=Seymour Martin Lipset and Stein Rokkan;domain=political sociology
Polyarchy Participation and Opposition~~creator=Robert Dahl;domain=political science
A Preface to Democratic Theory~~creator=Robert Dahl;domain=political theory
Who Governs (Dahl)~~creator=Robert Dahl;domain=political science
Democracy and Its Critics~~creator=Robert Dahl;domain=political theory
On Democracy (Dahl)~~creator=Robert Dahl;domain=political theory
The Theory of Democracy Revisited~~creator=Giovanni Sartori;domain=political theory
Parties and Party Systems~~creator=Giovanni Sartori;domain=political science
Comparative Constitutional Engineering~~creator=Giovanni Sartori;domain=political science
Patterns of Democracy~~creator=Arend Lijphart;domain=political science
Democracy in Plural Societies~~creator=Arend Lijphart;domain=political science
The Politics of Accommodation~~creator=Arend Lijphart;domain=political science
The Third Wave (Huntington)~~creator=Samuel Huntington;domain=political science
The Soldier and the State~~creator=Samuel Huntington;domain=civil military relations
Coercion Capital and European States~~creator=Charles Tilly;domain=political sociology
From Mobilization to Revolution~~creator=Charles Tilly;domain=political sociology
Durable Inequality~~creator=Charles Tilly;domain=sociology
"""))
infer=G.infer
