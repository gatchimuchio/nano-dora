# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: history historiographical works."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_history_historiographical_works",concept_rows("""

"""),entity_rows("""
The Mediterranean and the Mediterranean World in the Age of Philip II~~creator=Fernand Braudel;domain=history
Civilization and Capitalism 15th to 18th Century~~creator=Fernand Braudel;domain=economic history
The Identity of France~~creator=Fernand Braudel;domain=history
The Historian's Craft~~creator=Marc Bloch;domain=historiography
Feudal Society (Bloch)~~creator=Marc Bloch;domain=history
The Royal Touch~~creator=Marc Bloch;domain=history
Strange Defeat~~creator=Marc Bloch;domain=history
The Problem of Unbelief in the Sixteenth Century~~creator=Lucien Febvre;domain=history
The Coming of the Book~~creator=Lucien Febvre and Henri-Jean Martin;domain=history
The Making of the English Working Class~~creator=E P Thompson;domain=social history
Whigs and Hunters~~creator=E P Thompson;domain=social history
Customs in Common~~creator=E P Thompson;domain=social history
The Poverty of Theory~~creator=E P Thompson;domain=history
The Age of Revolution Europe 1789 to 1848~~creator=Eric Hobsbawm;domain=history
The Age of Capital 1848 to 1875~~creator=Eric Hobsbawm;domain=history
The Age of Empire 1875 to 1914~~creator=Eric Hobsbawm;domain=history
Age of Extremes~~creator=Eric Hobsbawm;domain=history
Primitive Rebels~~creator=Eric Hobsbawm;domain=social history
Bandits (Hobsbawm)~~creator=Eric Hobsbawm;domain=social history
Industry and Empire~~creator=Eric Hobsbawm;domain=economic history
"""))
infer=G.infer
