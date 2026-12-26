# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: social science economic works."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_social_science_economic_works",concept_rows("""

"""),entity_rows("""
The Livelihood of Man~~creator=Karl Polanyi;genre=economic anthropology
American Capitalism (Galbraith work)~~creator=John Kenneth Galbraith;genre=economic work
The Economics of Innocent Fraud~~creator=John Kenneth Galbraith;genre=economic work
A Tract on Monetary Reform~~creator=John Maynard Keynes;genre=economic work
Essays in Persuasion~~creator=John Maynard Keynes;genre=essay collection
Risk Uncertainty and Profit~~creator=Frank Knight;genre=economic work
The Economics of Welfare~~creator=Arthur Cecil Pigou;genre=economic work
The Theory of Monopolistic Competition~~creator=Edward Chamberlin;genre=economic work
The Economics of Imperfect Competition~~creator=Joan Robinson;genre=economic work
The Accumulation of Capital (Robinson work)~~creator=Joan Robinson;genre=economic work
The Logic of Collective Action~~creator=Mancur Olson;genre=political economy
The Rise and Decline of Nations~~creator=Mancur Olson;genre=political economy
Poverty and Famines~~creator=Amartya Sen;genre=economic work
Choice Welfare and Measurement~~creator=Amartya Sen;genre=economic work
Inequality Reexamined~~creator=Amartya Sen;genre=economic work
The Fatal Conceit~~creator=Friedrich Hayek;genre=economic philosophy
Individualism and Economic Order~~creator=Friedrich Hayek;genre=economic essays
"""))
infer=G.infer
