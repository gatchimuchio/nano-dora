# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: political representation systems."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_political_representation_systems",concept_rows("""
district magnitude~~comparative politics and representation~number of legislative seats allocated within electoral district;larger magnitudes affect proportionality and party competition~function=characterize electoral district structure
effective electoral threshold~~comparative politics and representation~practical vote share required to gain representation under system;district size and allocation formula influence barrier~function=estimate entry difficulty for parties
district magnitude tradeoff~~comparative politics and representation~larger electoral districts may improve proportionality while changing local accountability;system design balances representation and territorial connection~function=compare electoral design objectives
candidate centered electoral system~~comparative politics and representation~voters have substantial influence over individual nominees;candidate personal reputation affects electoral incentives~function=explain individual politician accountability incentives
party centered electoral system~~comparative politics and representation~party label and list position dominate electoral choice;party organization influences candidates' access to seats~function=explain party discipline incentives
single nontransferable vote~~comparative politics and representation~each voter selects one candidate in multiseat district;top vote recipients occupy available seats~function=describe candidate focused plurality multiseat rule
limited vote system~~comparative politics and representation~voter has fewer votes than available district seats;multiple winners are chosen by vote totals~function=allow partial minority representation in some districts
cumulative voting system~~comparative politics and representation~voters can concentrate multiple available votes on single candidate;concentration supports coordinated minority representation~function=allocate multiseat votes flexibly
mixed member majoritarian system~~comparative politics and representation~district and list seats allocated in parallel independently;list seats generally do not compensate district disproportionality~function=combine plurality and proportional tiers without adjustment
overhang seat~~comparative politics and representation~party gains more constituency seats than proportional entitlement;system may retain excess seats and adjust chamber allocation~function=identify mismatch of constituency and proportional totals
compensatory seat~~comparative politics and representation~list allocation offsets disproportionality produced by constituency tier;overall seat shares move closer to target party proportions~function=restore proportional representation across tiers
electoral volatility~~comparative politics and representation~aggregate party vote shares change between successive elections;measure reflects shifting distribution rather than necessarily individual switching~function=quantify party system electoral instability
party system fragmentation~~comparative politics and representation~votes or seats distributed among multiple parties;effective numbers account for relative party strength~function=measure dispersion of political competition
"""),entity_rows("""

"""))
infer=G.infer
