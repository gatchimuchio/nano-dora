# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: religious studies."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_religious_studies",concept_rows("""
orthodoxy~~Comparative religious concepts~accepted doctrinal belief;normative theological teaching~function=distinguish approved belief from alternative teachings
immanence~~Comparative religious concepts~divine presence within world;ongoing relation to creation~function=express proximity of sacred reality
transcendence~~Comparative religious concepts~reality beyond ordinary experience;independence from finite world~function=express sacred reality beyond worldly limits
monolatry~~Comparative religious concepts~worship of one god;possible existence of other gods~function=describe exclusive worship without denying other deities
hermeneutics of scripture~~Comparative religious concepts~authoritative sacred text;interpretive principles~function=interpret religious textual meaning in context
canon formation~~Comparative religious concepts~selection of authoritative texts;community recognition~function=establish corpus accepted by religious communities
ritual purity~~Comparative religious concepts~practices governing sacred eligibility;distinction from impurity~function=regulate participation in defined religious contexts
"""),entity_rows("""

"""))
infer=G.infer
