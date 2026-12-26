# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: social science methods field."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_social_science_methods_field",concept_rows("""
ethnomethodological breaching experiment~~interpretive social research mechanisms~routine interaction expectations are intentionally disrupted;participant reactions expose implicit normative rules~function=study everyday production of social order
conversation analysis turn allocation~~interpretive social research mechanisms~interaction participants coordinate speaker transitions at possible completion points;turn succession follows locally organized practices~function=analyze structure of ordinary talk
repair sequence conversation~~interpretive social research mechanisms~participant identifies and resolves trouble in speaking hearing or understanding;self and other repair follow organized patterns~function=describe conversational correction
member checking qualitative~~interpretive social research mechanisms~researcher seeks participant feedback on relevant descriptions or interpretations;feedback contributes evidence rather than automatic final validation~function=assess credibility of qualitative interpretation
negative case analysis~~interpretive social research mechanisms~instances inconsistent with emerging explanation are deliberately examined;interpretation is revised or bounded to account for counterevidence~function=strengthen explanatory scope
theoretical sampling~~interpretive social research mechanisms~data collection targets emerging analytic categories rather than fixed representative distribution;subsequent cases are selected to develop theory~function=support grounded theory development
constant comparison qualitative~~interpretive social research mechanisms~incident and category interpretations are repeatedly compared across data;similarities and differences refine emerging conceptual distinctions~function=build analytic categories iteratively
analytic memoing~~interpretive social research mechanisms~researcher records developing conceptual relationships and decisions;memos connect observations to provisional explanations~function=document interpretive development
reflexive positionality~~interpretive social research mechanisms~researcher examines own social standpoint and effects on inquiry;knowledge production relationship is explicitly considered~function=make interpretive influence visible
audit trail qualitative~~interpretive social research mechanisms~documentation preserves collection coding and analytic decision history;later reviewer can trace evolution of interpretations~function=support transparency and dependability
triangulation methods~~interpretive social research mechanisms~different sources or methods examine same phenomenon;convergence and divergence inform scope rather than mechanically proving truth~function=compare evidence from distinct observation pathways
thick description~~interpretive social research mechanisms~behavior is described together with culturally meaningful context;same physical action can have distinct interpreted meaning~function=render situated social activity intelligible
emic analysis~~interpretive social research mechanisms~categories reflect distinctions meaningful within studied community;interpretation attends to participant perspective~function=examine culture using internal terms
etic analysis~~interpretive social research mechanisms~researcher applies comparative analytical categories across settings;framework may not mirror local participant categories~function=support cross cultural comparison
multi sited ethnography~~interpretive social research mechanisms~research follows linked actors objects or meanings across locations;field is defined relationally rather than single bounded site~function=investigate translocal social processes
"""),entity_rows("""

"""))
infer=G.infer
