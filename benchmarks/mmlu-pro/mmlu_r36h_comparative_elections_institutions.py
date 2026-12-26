# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: comparative elections institutions."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_comparative_elections_institutions",concept_rows("""
single member plurality district~~comparative electoral institutions~one representative is elected from district;candidate receiving most votes wins without majority requirement~function=characterize district based plurality election
absolute majority runoff system~~comparative electoral institutions~initial ballot requires majority threshold;second round among qualifying candidates occurs if threshold unmet~function=select winner through staged majority contest
alternative vote system~~comparative electoral institutions~voters rank candidates for single seat;lowest candidates are eliminated and preferences transferred iteratively~function=elect by preferential elimination
single transferable vote system~~comparative electoral institutions~ranked ballots are used in multimember district;quota election and transfer of surplus or eliminated votes allocate seats~function=combine candidate preference and proportional representation
open list proportional representation~~comparative electoral institutions~seats are allocated proportionally to party lists;voters can influence ordering or selection of party candidates~function=combine party proportionality with candidate preference
closed list proportional representation~~comparative electoral institutions~party determines candidate order on list;votes determine number of seats received by party~function=allocate seats while keeping list order fixed
mixed member proportional system~~comparative electoral institutions~district seats coexist with list seats compensating overall party shares;list allocation adjusts for constituency outcomes~function=combine territorial representation with proportional compensation
parallel mixed electoral system~~comparative electoral institutions~district and list seats are allocated separately;list allocation does not fully compensate district disproportionality~function=combine independent electoral tiers
largest remainder seat allocation~~comparative electoral institutions~parties first receive integer quota based seats;remaining seats go to largest unused fractional remainders~function=apportion seats proportionally by quotas
highest averages seat allocation~~comparative electoral institutions~successive seats assigned using party votes divided by rule specified divisors;quotient ranking determines next seat~function=apportion representation through divisor sequence
natural electoral threshold~~comparative electoral institutions~district magnitude and allocation formula create implicit barriers to seat entry;no explicit legal minimum vote share is required~function=explain effective representation threshold
effective number of parties~~comparative electoral institutions~party number is weighted by distribution of vote or seat shares;reciprocal concentration measure discounts tiny parties~function=compare electoral fragmentation
electoral volatility index~~comparative electoral institutions~absolute changes in party vote shares between elections are summed and halved;measure captures aggregate redistribution of support~function=quantify change in party competition
malapportionment districts~~comparative electoral institutions~representation per voter differs because districts have unequal constituency sizes;seat allocation deviates from equal population principle~function=identify territorial weight imbalance
partisan gerrymandering~~comparative electoral institutions~district boundaries are intentionally structured for partisan advantage;distribution of voters across districts alters seats relative to votes~function=describe strategic boundary bias
packing electoral districts~~comparative electoral institutions~opponent supporters are concentrated into small number of overwhelmingly won districts;surplus vote margins leave fewer supporters elsewhere~function=describe geographic concentration tactic
"""),entity_rows("""

"""))
infer=G.infer
