# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: property equitable interests."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_property_equitable_interests",concept_rows("""
fee simple subject to condition subsequent~~property and equitable legal concepts~grantor holds right to terminate after stated condition occurs;estate does not automatically end on violation~function=distinguish discretionary termination of defeasible estate
possibility of reverter~~property and equitable legal concepts~future interest remains with grantor following automatic expiration of determinable estate;possession returns when limiting event occurs~function=identify retained future property interest
right of entry property~~property and equitable legal concepts~grantor may reclaim estate after violation of condition subsequent;affirmative election is generally required~function=characterize power to terminate defeasible estate
vested remainder~~property and equitable legal concepts~future interest is held by ascertained person without unmet condition precedent;possession begins naturally after preceding estate ends~function=identify fixed future entitlement
contingent remainder~~property and equitable legal concepts~future interest depends on unmet condition precedent or unascertained holder;entitlement may fail before preceding estate terminates~function=describe uncertain future property interest
prescriptive easement~~property and equitable legal concepts~use of land satisfies open continuous and adverse criteria for statutory period;right may arise without express grant under applicable law~function=recognize established nonpossessory use
real covenant running with land~~property and equitable legal concepts~contractual land use obligation may bind successors if legal elements met;remedy traditionally includes damages in common law classification~function=describe successor binding property obligation
equitable servitude~~property and equitable legal concepts~land use promise is enforceable in equity against successor under conditions;injunctive relief can prevent inconsistent use~function=define equitable restriction benefiting land
constructive trust remedy~~property and equitable legal concepts~court treats holder of property as holding for rightful beneficiary to prevent unjust retention;trust can arise without express intention to create one~function=provide restitutionary equitable remedy
tracing equitable property~~property and equitable legal concepts~claimant identifies substitute asset or proceeds derived from original interest;process follows value through transactions under applicable rules~function=connect proprietary claim to transformed assets
"""),entity_rows("""

"""))
infer=G.infer
