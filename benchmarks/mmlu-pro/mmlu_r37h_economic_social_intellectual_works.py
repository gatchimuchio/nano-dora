# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: economic social intellectual works."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_economic_social_intellectual_works",concept_rows("""

"""),entity_rows("""
The Engineers and the Price System~~creator=Thorstein Veblen;domain=economics
Imperialism A Study~~creator=John A Hobson;domain=political economy
Business Cycles (Schumpeter)~~creator=Joseph Schumpeter;domain=economics
Power and Prosperity~~creator=Mancur Olson;domain=political economy
The Calculus of Consent~~creator=James Buchanan and Gordon Tullock;domain=political economy
The Social Costs of Private Enterprise~~creator=K William Kapp;domain=economics
A Study in Public Finance~~creator=Arthur Cecil Pigou;domain=economics
The Accumulation of Capital (Luxemburg)~~creator=Rosa Luxemburg;domain=political economy
American Capitalism (Galbraith)~~creator=John Kenneth Galbraith;domain=economics
"""))
infer=G.infer
