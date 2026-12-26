# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: economic history institutional systems."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_economic_history_institutional_systems",concept_rows("""
domestic putting out system~~economic history institutions~merchant distributes raw materials to dispersed household producers;finished goods are collected and marketed centrally~function=organize production before centralized factories
proto industrialization~~economic history institutions~rural households produce manufactures for external markets;work supplements agriculture and precedes or accompanies industrial transition~function=analyze dispersed early market oriented manufacture
factory discipline industrial history~~economic history institutions~centralized workplace introduces controlled hours and monitored tasks;production organization reshapes workers time and autonomy~function=explain labor organization under factory production
enclosure movement institutional~~economic history institutions~common or scattered land use rights are converted or consolidated into exclusive holdings;access and agricultural organization change with legal restructuring~function=describe transformation of agrarian property arrangements
crop lien system~~economic history institutions~credit is secured by future crop proceeds;merchant or lender can claim harvest value before producer receives surplus~function=explain seasonal agricultural financing dependency
share tenancy~~economic history institutions~tenant cultivates land and pays agreed share of output;landowner and cultivator share some production risk~function=characterize agricultural tenancy arrangement
metayage agriculture~~economic history institutions~landlord and farmer divide produce according to agreement;tenancy payment is linked to harvested output rather than fixed cash rent~function=describe share based farming tenure
feudal commutation~~economic history institutions~labor or in kind obligations are converted into monetary payments;relationship changes without immediate abolition of land tenure~function=trace monetization of agrarian duties
manorial demesne~~economic history institutions~portion of manor is retained for lord direct use;dependent labor or managed production distinguishes it from tenant holdings~function=identify lord managed agrarian estate
copyhold tenure~~economic history institutions~tenancy rights were evidenced by copy of manorial court roll;local custom governed obligations and inheritance historically~function=classify English customary landholding
mercantilist charter company~~economic history institutions~state grants trading privileges to incorporated merchant enterprise;exclusive commercial rights can accompany delegated overseas functions~function=explain state supported long distance commerce
staple port institution~~economic history institutions~specified goods must be marketed through designated place;rules concentrate trade and facilitate regulation or taxation~function=organize controlled commercial center
bimetallic monetary regime~~economic history institutions~gold and silver both serve as legally defined monetary standards;fixed mint ratio can differ from market relative value~function=describe historical dual metallic standard
free banking regime~~economic history institutions~competitive private banks issue circulating liabilities under specified legal structure;central monopoly issuance may be absent or limited~function=analyze plural note issuing institutions
compulsory saving war finance~~economic history institutions~household purchasing power is restricted or deferred through mandated financial arrangements;government diverts resources while limiting immediate civilian demand~function=describe historical forced saving finance mechanism
"""),entity_rows("""

"""))
infer=G.infer
