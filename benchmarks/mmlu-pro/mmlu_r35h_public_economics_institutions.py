# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: public economics institutions."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_public_economics_institutions",concept_rows("""
condorcet winner~~collective choice and political economy~alternative defeats every other in pairwise majority contests;pairwise comparisons produce consistent dominant candidate~function=identify majority-dominant collective choice
condorcet paradox~~collective choice and political economy~individual preferences are individually transitive;aggregate pairwise majority relation forms a cycle~function=explain intransitive collective preference
borda count~~collective choice and political economy~rank positions receive predetermined points;total points determine social ranking~function=aggregate ranked preferences by scoring
approval voting~~collective choice and political economy~voters may indicate support for multiple candidates;candidate with greatest approval count wins~function=aggregate unrestricted candidate approvals
alternative vote~~collective choice and political economy~rankings determine successive elimination rounds;lowest candidates leave until majority condition met~function=implement preferential single-winner selection
cumulative voting~~collective choice and political economy~voter may allocate multiple votes unevenly;vote concentration supports minority representation~function=permit concentrated voting power
plurality voting~~collective choice and political economy~each voter selects one candidate;largest vote total wins without requiring majority~function=identify winner by highest count
strategic voting~~collective choice and political economy~ballot deviates from sincere preferred option;anticipated collective outcomes motivate deviation~function=describe tactical preference expression
agenda setting power~~collective choice and political economy~authority determines issues permitted for decision;excluded proposals cannot receive ordinary consideration~function=describe control over choice menu
rational irrationality~~collective choice and political economy~cost of mistaken political beliefs is privately diluted;voters consume preferred beliefs despite weak evidence~function=describe expressive preference mechanism in voting
decentralization theorem~~collective choice and political economy~local preferences differ across jurisdictions;centralized uniform provision loses welfare absent spillovers or scale effects~function=explain efficiency case for differentiated local public services
tiebout sorting~~collective choice and political economy~households choose jurisdictions with preferred tax-service bundles;residential mobility reveals local public good preferences~function=describe competition among local governments
matching grant~~collective choice and political economy~higher government contribution depends on local spending;effective local marginal cost falls~function=encourage targeted subnational expenditure
block grant~~collective choice and political economy~funds are allocated for broad purposes;recipient chooses within permitted program area~function=provide discretionary financing within designated scope
equalization transfer~~collective choice and political economy~subnational fiscal capacities differ;transfers offset differences in revenue ability or needs~function=reduce disparities in feasible public services
revolving door phenomenon~~collective choice and political economy~personnel move between regulator and regulated organization;career incentives and information links can affect independence~function=identify cross-sector employment relationship
"""),entity_rows("""

"""))
infer=G.infer
