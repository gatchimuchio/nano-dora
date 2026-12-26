# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: anthropological ethnographic works."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_anthropological_ethnographic_works",concept_rows("""

"""),entity_rows("""
Crime and Custom in Savage Society~~creator=Bronislaw Malinowski;domain=anthropology
The Sexual Life of Savages in North-Western Melanesia~~creator=Bronislaw Malinowski;domain=anthropology
Growing Up in New Guinea~~creator=Margaret Mead;domain=anthropology
Male and Female (Mead)~~creator=Margaret Mead;domain=anthropology
Witchcraft Oracles and Magic Among the Azande~~creator=E E Evans-Pritchard;domain=anthropology
The Nuer~~creator=E E Evans-Pritchard;domain=anthropology
Kinship and Marriage Among the Nuer~~creator=E E Evans-Pritchard;domain=anthropology
Nuer Religion~~creator=E E Evans-Pritchard;domain=anthropology
Natural Symbols~~creator=Mary Douglas;domain=anthropology
How Institutions Think~~creator=Mary Douglas;domain=anthropology
Risk and Culture~~creator=Mary Douglas and Aaron Wildavsky;domain=anthropology
Local Knowledge (Geertz)~~creator=Clifford Geertz;domain=anthropology
"""))
infer=G.infer
