# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: historical institutions."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_historical_institutions",concept_rows("""
janissaries~~Historical social institutions~Ottoman standing infantry corps;direct sultanic service~function=provide centrally organized military service
timar system~~Historical social institutions~Ottoman revenue assignment;conditional service obligations~function=support provincial military administration
mansabdari~~Historical social institutions~Mughal graded rank;military and administrative obligations~function=allocate official standing and service obligations
jizya~~Historical social institutions~historical poll tax;specified non-Muslim subjects~function=collect revenue under certain Islamic polities
waqf~~Historical social institutions~dedicated endowment;specified religious or charitable purpose~function=preserve resources for continuing public or charitable use
guild apprenticeship~~Historical social institutions~recognized craft master;fixed training arrangement~function=transmit occupational skill within guild systems
open-field system~~Historical social institutions~intermingled cultivated strips;communal farming arrangements~function=organize agricultural use under shared local rules
mercantile charter~~Historical social institutions~state-granted corporate privileges;authorized commercial rights~function=structure chartered trade and enterprise
devshirme~~Historical social institutions~Ottoman levy of boys;training for imperial service~function=recruit selected subjects into state service
scholar-official system~~Historical social institutions~classical examination and learning;imperial civil administration~function=recruit educated officials in historical China
extraterritoriality~~Historical social institutions~foreign legal jurisdiction;territorial host state~function=exempt defined persons from certain local jurisdiction
settler colonialism~~Historical social institutions~permanent settlement;displacement of indigenous sovereignty~function=establish enduring control through settlement
corvée~~Historical social institutions~mandatory unpaid labor obligation;state or lordly demand~function=mobilize compelled labor for designated work
"""),entity_rows("""

"""))
infer=G.infer
