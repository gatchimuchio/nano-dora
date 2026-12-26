# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: behavioral economics."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_behavioral_economics",concept_rows("""
mental accounting~~behavioral economic decision theory~money is assigned to separate psychological budgets;fungible funds are treated differently by source~function=describe compartmentalized spending decisions
disposition effect~~behavioral economic decision theory~investors sell appreciated assets readily;losing assets tend to be retained longer~function=describe asymmetric realization of investment outcomes
house money effect~~behavioral economic decision theory~prior gains change subsequent risk appetite;windfall is treated as less personal capital~function=describe increased risk taking after gains
certainty effect~~behavioral economic decision theory~moving from certainty to high probability is overweighted;relative probability changes receive unequal valuation~function=explain disproportionate preference for guaranteed outcomes
reflection effect~~behavioral economic decision theory~risk preference reverses with outcome sign;gain and loss domains use different valuations~function=explain sign-dependent attitude to risk
decoy effect~~behavioral economic decision theory~an asymmetrically dominated option enters a menu;the target alternative becomes relatively more attractive~function=explain context-sensitive preference reversal
compromise effect~~behavioral economic decision theory~an intermediate alternative lies between extremes;middle position attracts increased choice share~function=explain central option preference
present bias~~behavioral economic decision theory~immediate rewards receive disproportionate weight;delayed choice reversals occur as time approaches~function=describe preference for short-run rewards over future goals
naive hyperbolic discounting~~behavioral economic decision theory~future self-control problems are underestimated;present preference is projected incorrectly across time~function=explain recurring procrastination despite planned action
sophisticated hyperbolic discounting~~behavioral economic decision theory~future self-control problems are anticipated;commitment mechanisms are sought before temptation~function=explain advance constraint selection
projection bias~~behavioral economic decision theory~current tastes are projected into future circumstances;future preferences are inaccurately predicted from present state~function=explain state-dependent forecasting errors
choice overload~~behavioral economic decision theory~large option sets increase decision difficulty;additional alternatives can reduce completed selections~function=explain excessive assortment effects
partition dependence~~behavioral economic decision theory~categories are divided into alternative groupings;probability judgments depend on the partition presented~function=explain grouping-sensitive allocation
probability neglect~~behavioral economic decision theory~emotional salience dominates likelihood information;risk responses scarcely change with probability~function=explain insensitivity to event likelihood
salience theory~~behavioral economic decision theory~prominent attributes capture disproportionate attention;relative contrast alters valuation weights~function=describe attention-based context effects
narrow bracketing~~behavioral economic decision theory~decisions are evaluated separately;joint outcome distributions are overlooked~function=explain local evaluation of related choices
broad bracketing~~behavioral economic decision theory~multiple decisions are evaluated jointly;total outcomes guide evaluation~function=describe aggregate evaluation of choice portfolios
default effect~~behavioral economic decision theory~preselected option requires less active effort;selection persists without explicit switching~function=describe influence of initial choice settings
sludge~~behavioral economic decision theory~administrative friction obstructs desired action;forms or effort impose avoidable transaction costs~function=identify impediments within choice architecture
commitment device~~behavioral economic decision theory~current action constrains future choice;precommitment reduces anticipated temptation~function=support future adherence to stated preferences
zero price effect~~behavioral economic decision theory~price falls to exactly zero;demand changes disproportionately relative to small price differences~function=explain attraction of free goods
reference dependence~~behavioral economic decision theory~outcomes are coded relative to a benchmark;identical absolute results receive different subjective values~function=explain valuation contingent on reference points
choice architecture~~behavioral economic decision theory~decision environment organizes options;presentation influences action without removing alternatives~function=design context for informed voluntary decisions
"""),entity_rows("""

"""))
infer=G.infer
