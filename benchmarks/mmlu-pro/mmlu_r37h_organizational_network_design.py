# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: organizational network design."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_organizational_network_design",concept_rows("""
boundary spanning role~~organizational structures and knowledge flows~worker connects organization or unit with external actors;access to information and resources traverses group boundary~function=coordinate across organizational interfaces
organizational ambidexterity~~organizational structures and knowledge flows~organization combines exploitation of existing capabilities with exploration of new opportunities;structure or context supports both modes~function=balance present efficiency and innovation
structural ambidexterity~~organizational structures and knowledge flows~separate organizational units pursue exploration and exploitation;higher level coordination integrates conflicting objectives~function=manage innovation through differentiated structures
contextual ambidexterity~~organizational structures and knowledge flows~same employees or unit allocate time between alignment and adaptability;local discretion supports simultaneous exploration and exploitation~function=support dual performance through context
knowledge broker~~organizational structures and knowledge flows~actor connects parties with complementary information;transfer enables knowledge use across organizational barriers~function=improve flow between separated expertise groups
community of practice~~organizational structures and knowledge flows~participants share domain of professional interest;regular interactions develop collective practical knowledge~function=support informal learning among practitioners
transactive memory system~~organizational structures and knowledge flows~team members know who holds particular expertise;shared directory of knowledge supports coordinated retrieval~function=allocate cognition across group members
structural inertia~~organizational structures and knowledge flows~organizational routines and commitments slow adaptation;reliability pressures can reinforce existing arrangement~function=explain persistence despite changed conditions
liability of newness~~organizational structures and knowledge flows~recently founded organization faces elevated failure hazard;limited routines legitimacy and relationships undermine stability~function=analyze early organizational vulnerability
liability of smallness~~organizational structures and knowledge flows~small organization faces constraints on resources and resilience;limited slack affects ability to withstand shocks~function=analyze size related survival disadvantage
knowledge leakage~~organizational structures and knowledge flows~valuable know how crosses unintended organizational boundary;information exposure erodes intended exclusivity~function=identify risk of unintended expertise transfer
tacit knowledge transfer~~organizational structures and knowledge flows~knowledge difficult to articulate is conveyed through interaction and practice;observation apprenticeship or joint activity support transmission~function=enable transfer of experiential skill
organizational forgetting~~organizational structures and knowledge flows~previously retained expertise or routines become unavailable;turnover neglect or intentional unlearning contributes~function=explain loss of institutional knowledge
"""),entity_rows("""

"""))
infer=G.infer
