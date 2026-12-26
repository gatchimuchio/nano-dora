# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: sociological intellectual works additional."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_sociological_intellectual_works_additional",concept_rows("""

"""),entity_rows("""
The Religion of China~~creator=Max Weber;domain=sociology of religion
The Religion of India (Weber)~~creator=Max Weber;domain=sociology of religion
Ancient Judaism (Weber)~~creator=Max Weber;domain=sociology of religion
General Economic History (Weber)~~creator=Max Weber;domain=economic history
Suicide A Study in Sociology~~creator=Emile Durkheim;domain=sociology
On Individuality and Social Forms~~creator=Georg Simmel;domain=sociology
Asylums (Goffman)~~creator=Erving Goffman;domain=sociology
Interaction Ritual (Goffman)~~creator=Erving Goffman;domain=sociology
Frame Analysis (Goffman)~~creator=Erving Goffman;domain=sociology
Behavior in Public Places~~creator=Erving Goffman;domain=sociology
Relations in Public~~creator=Erving Goffman;domain=sociology
"""))
infer=G.infer
