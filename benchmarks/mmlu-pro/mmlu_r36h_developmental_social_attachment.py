# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: developmental social attachment."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_developmental_social_attachment",concept_rows("""
developmental equifinality~~developmental and family psychology mechanisms~different initial risk pathways lead to similar developmental outcome;single final state does not establish one cause~function=distinguish convergent trajectories
developmental multifinality~~developmental and family psychology mechanisms~similar initial circumstances produce differing later outcomes;developmental context and interactions moderate pathway~function=explain divergent trajectories
differential susceptibility~~developmental and family psychology mechanisms~individual sensitivity magnifies outcome differences across supportive and adverse environments;same sensitivity can predict better and worse functioning~function=distinguish environmental responsiveness from vulnerability alone
diathesis stress model~~developmental and family psychology mechanisms~predisposition interacts with experienced stress;risk may emerge when combined burden exceeds threshold~function=conceptualize susceptibility and stress interaction
protective factor moderation~~developmental and family psychology mechanisms~condition reduces association between risk exposure and adverse outcome;benefit is particularly relevant under risk~function=identify buffering mechanism
cumulative risk index~~developmental and family psychology mechanisms~number of distinct risk exposures is combined into score;total exposure burden is considered beyond individual risk type~function=summarize aggregate developmental adversity
evocative gene environment correlation~~developmental and family psychology mechanisms~individual characteristics elicit responses from others;genetically influenced behavior shapes experienced environment~function=explain nonrandom environment exposure
active gene environment correlation~~developmental and family psychology mechanisms~individual selects activities and contexts fitting own characteristics;environment is partly shaped by personal preferences~function=describe self selection into environments
passive gene environment correlation~~developmental and family psychology mechanisms~parents provide both heritable predispositions and associated rearing context;child does not initially choose linked environment~function=explain familial covariance of genes and environment
attachment internal working model~~developmental and family psychology mechanisms~repeated relationship experience shapes expectations about self and others;expectations guide later relationship interpretation~function=describe relational representation
secure base behavior~~developmental and family psychology mechanisms~attachment figure availability supports exploratory activity;child can return for reassurance under threat~function=describe balance of exploration and attachment
caregiver sensitivity~~developmental and family psychology mechanisms~caregiver notices interprets and responds appropriately to child signals;responsiveness is contingent on expressed need~function=describe attuned caregiving interaction
maternal mind mindedness~~developmental and family psychology mechanisms~caregiver treats child as agent with internal states;comments appropriately connect behavior with presumed mental experience~function=characterize mental state oriented interaction
parentification~~developmental and family psychology mechanisms~child assumes developmentally excessive adultlike responsibilities in family;instrumental or emotional caregiving roles reverse generational expectations~function=identify role burden in family system
family triangulation~~developmental and family psychology mechanisms~conflict between two family members draws third person into interaction;third role stabilizes or reroutes unresolved tension~function=describe relational system dynamics
"""),entity_rows("""

"""))
infer=G.infer
