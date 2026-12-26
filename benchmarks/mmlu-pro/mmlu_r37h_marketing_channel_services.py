# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: marketing channel services."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_marketing_channel_services",concept_rows("""
channel length~~distribution and service marketing~distribution sequence contains number of intermediary levels;direct channel omits independent intermediate selling organizations~function=describe path from producer to buyer
channel bypass~~distribution and service marketing~seller reaches customers without previously used intermediary;functions may transfer to seller or new service provider~function=restructure access to end buyers
reintermediation~~distribution and service marketing~new intermediary emerges after earlier intermediary removal;service may reduce search payment or transaction friction~function=explain new platform functions in channels
vertical marketing system~~distribution and service marketing~channel participants coordinate activities through ownership contract or influence;arrangement reduces fragmentation across distribution stages~function=coordinate distribution policy
administered vertical system~~distribution and service marketing~dominant channel member informally coordinates independent firms;influence rather than shared ownership governs alignment~function=facilitate coordinated channel activity
contractual vertical system~~distribution and service marketing~independent channel members coordinate through formal agreements;franchise and voluntary chains are illustrations~function=align distribution activity through contract
horizontal channel conflict~~distribution and service marketing~firms operating at same distribution stage dispute prices territory or customers;conflict occurs between peer intermediaries~function=identify competition within channel level
vertical channel conflict~~distribution and service marketing~different channel stages disagree over terms or responsibilities;producer and retailer may face conflicting objectives~function=identify incentive mismatch between channel levels
service simultaneity~~distribution and service marketing~service production and consumption occur in same interaction;customer participation affects delivery process~function=characterize inseparable service encounter
service blueprint visibility line~~distribution and service marketing~customer facing activities are distinguished from hidden backstage activities;diagram clarifies which actions customer observes~function=design service process transparency
queue service guarantee~~distribution and service marketing~provider promises specified corrective response when waiting standard is missed;commitment defines remedy linked to service performance~function=communicate service quality commitment
customer lifetime value cohorting~~distribution and service marketing~customers grouped by acquisition period or behavior;expected contribution of each group tracked longitudinally~function=compare long run profitability by acquisition cohort
"""),entity_rows("""

"""))
infer=G.infer
