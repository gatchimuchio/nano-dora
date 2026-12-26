# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: legislatures executive delegation."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_legislatures_executive_delegation",concept_rows("""
ministerial responsibility convention~~comparative government institutions~minister is answerable for conduct of department or policy under constitutional practice;accountability can require explanation correction or resignation depending context~function=organize executive responsibility to legislature
collective cabinet responsibility~~comparative government institutions~cabinet members publicly support agreed government decisions;member who cannot support may be expected to leave cabinet~function=maintain unified parliamentary executive accountability
portfolio allocation~~comparative government institutions~ministerial offices distributed among coalition participants;control of departments conveys policy influence and responsibility~function=allocate executive authority in coalition
shadow cabinet~~comparative government institutions~opposition assigns spokespersons corresponding to government departments;team scrutinizes executive and presents alternative leadership~function=structure official opposition oversight
committee gatekeeping~~comparative government institutions~legislative committee influences whether proposal reaches plenary agenda;procedural authority affects policy filtering~function=control pathway of bills to chamber decision
discharge petition~~comparative government institutions~specified legislative majority or threshold can force proposal from committee;procedure bypasses committee agenda blockage~function=provide route around legislative gatekeeping
conference committee~~comparative government institutions~members of different legislative chambers reconcile competing bill versions;negotiated text may return for chamber approval~function=resolve bicameral legislative disagreement
suspensive veto~~comparative government institutions~executive rejection delays enactment but can be overcome by specified procedure;veto lacks permanent absolute blocking effect~function=balance review power against legislative final authority
delegation drift~~comparative government institutions~agent policy diverges from preferences of initial political delegator;bureaucratic discretion and monitoring gaps contribute~function=analyze administrative control problem
"""),entity_rows("""

"""))
infer=G.infer
