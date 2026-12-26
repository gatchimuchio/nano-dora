# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: development economics."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_development_economics",concept_rows("""
poverty trap~~development economics mechanisms~low resources limit investment capacity;weak investment perpetuates low future resources~function=explain self-reinforcing persistent poverty
big push theory~~development economics mechanisms~several complementary industries face coordination barriers;simultaneous investment creates mutually supporting demand~function=explain coordinated industrial transition
balanced growth strategy~~development economics mechanisms~multiple sectors expand together;market size grows through complementary demand~function=describe simultaneous sectoral development
unbalanced growth strategy~~development economics mechanisms~investment concentrates on strategic sectors;bottlenecks induce follow-up investment~function=describe sequential development through linkages
structural transformation~~development economics mechanisms~employment moves across sectors;productivity differences alter aggregate composition~function=explain changes from agrarian toward industrial and service economies
demographic dividend~~development economics mechanisms~working age population share rises;lower dependency can release resources for investment~function=describe conditional growth potential from age structure
economic convergence~~development economics mechanisms~poorer economies grow faster conditional on fundamentals;income gaps tend to narrow~function=evaluate catch-up growth
club convergence~~development economics mechanisms~economies organize into different steady state groups;convergence occurs within similar groups~function=describe multiple long-run development paths
middle income trap~~development economics mechanisms~low wage advantages erode as income rises;innovation and productivity growth fail to compensate~function=explain stagnation during development transition
resource curse~~development economics mechanisms~abundant natural resource revenue is accompanied by weak performance;institutions or volatility impair broad development~function=describe paradox of resource wealth
dutch disease~~development economics mechanisms~resource export revenue appreciates the real exchange rate;other tradable sectors lose competitiveness~function=explain sectoral crowding from resource booms
prebisch singer hypothesis~~development economics mechanisms~primary commodity terms of trade deteriorate over long horizons;manufactured imports become relatively expensive~function=describe proposed unequal trade price trends
export oriented industrialization~~development economics mechanisms~production expands to serve external markets;international demand drives industrial learning~function=describe outward-oriented industrial strategy
human development index~~development economics mechanisms~life expectancy education and income dimensions are combined;normalized component indices form a composite measure~function=summarize broad human development outcomes
multidimensional poverty index~~development economics mechanisms~several simultaneous deprivations are recorded;weighted deprivation threshold identifies poverty~function=measure nonmonetary poverty incidence and intensity
informal economy~~development economics mechanisms~productive activity occurs outside ordinary regulatory registration;workers often lack formal protection~function=describe economic activity outside formal arrangements
social protection floor~~development economics mechanisms~basic income security and essential service access are guaranteed;coverage is intended for vulnerable life stages~function=provide minimum social protection
microfinance~~development economics mechanisms~small scale financial services target underserved clients;loans or savings substitute for conventional bank access~function=expand financial inclusion
financial repression~~development economics mechanisms~policy limits market-based domestic finance;regulated rates or mandatory holdings channel resources~function=describe administratively constrained credit allocation
food security pillars~~development economics mechanisms~availability access utilization and stability are jointly considered;shortfalls in any dimension undermine secure nutrition~function=characterize sustainable access to adequate food
effective demand constraint~~development economics mechanisms~resources remain unemployed despite productive potential;insufficient aggregate purchases limit output~function=explain demand-limited production
"""),entity_rows("""

"""))
infer=G.infer
