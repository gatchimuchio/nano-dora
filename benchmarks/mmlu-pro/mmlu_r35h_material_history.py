# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: material history."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_material_history",concept_rows("""
terminus post quem~~Historical methods~earliest possible date;dated object within deposit~function=bound an event after its youngest relevant evidence
terminus ante quem~~Historical methods~latest possible date;subsequent dated event~function=bound an event before later evidence
stratigraphic superposition~~Historical methods~undisturbed sedimentary sequence;lower layers precede upper layers~function=establish relative depositional order
seriation~~Historical methods~changing artifact frequencies;ordered assemblages~function=derive relative sequence from style distributions
dendrochronology~~Historical methods~annual growth rings;regional reference chronology~function=date wood by matching ring patterns
cliometrics~~Historical methods~economic models;historical quantitative evidence~function=test explanations of historical economic change
oral history~~Historical methods~recorded testimony;remembered lived experience~function=document and interpret retrospective personal accounts
material culture studies~~Historical methods~objects and practices;social meanings of artifacts~function=interpret cultural life through material evidence
historical demography~~Historical methods~past population structure;birth death and marriage records~function=reconstruct long-term population patterns
periodization~~Historical methods~division of historical time;interpreted turning points~function=organize events into analytically defined periods
source criticism~~Historical methods~provenance and context;assessment of reliability~function=evaluate historical testimony and its limitations
counterfactual history~~Historical methods~alternative historical conditions;specified causal assumptions~function=explore contingency in historical explanations
"""),entity_rows("""

"""))
infer=G.infer
