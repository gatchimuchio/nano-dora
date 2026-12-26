# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: property and legal forms."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_property_and_legal_forms",concept_rows("""
bundle of rights property~~general property and legal relationship concepts~ownership decomposes into distinct legal incidents;possession exclusion use and transfer may be separated~function=analyze divisible property interests
possessory interest~~general property and legal relationship concepts~person has legally recognized interest in possession;title ownership may belong to different party~function=distinguish possession from ownership
nonpossessory interest~~general property and legal relationship concepts~legal entitlement concerns property without right to general possession;limited use or security rights may exist~function=describe constrained property entitlement
reversionary interest~~general property and legal relationship concepts~prior estate owner retains future entitlement;possession returns when granted estate concludes~function=describe residual future interest
restrictive covenant property~~general property and legal relationship concepts~land use is limited by enforceable undertaking;burden concerns specified conduct on property~function=describe privately structured land-use restraint
servient estate~~general property and legal relationship concepts~land is burdened by another's easement;specific use right operates against parcel~function=identify burdened land
dominant estate~~general property and legal relationship concepts~land receives benefit of appurtenant easement;right supports use of benefiting parcel~function=identify benefited land
license property use~~general property and legal relationship concepts~permission permits specified use of another's property;permission ordinarily lacks estate ownership~function=describe permission without general possessory title
bailor~~general property and legal relationship concepts~party delivers personal property for temporary custody;retains underlying ownership interest when appropriate~function=identify delivering party
bailee~~general property and legal relationship concepts~party receives property for limited custody purpose;duties concern return or handling under applicable law~function=identify receiving custodian
equitable interest~~general property and legal relationship concepts~beneficial entitlement arises from equitable relationship;formal title may be held by another~function=describe beneficial legal position
beneficiary trust~~general property and legal relationship concepts~person receives benefit under trust arrangement;trustee manages property according to duties~function=identify beneficial interest holder
trust protector~~general property and legal relationship concepts~designated person holds specified powers over trust administration;authority is defined by instrument and applicable law~function=describe supplemental trust governance
"""),entity_rows("""

"""))
infer=G.infer
