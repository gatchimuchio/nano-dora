# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: political economy state capacity."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_political_economy_state_capacity",concept_rows("""
fiscal capacity state~~comparative political economy mechanisms~government can extract predictable revenue through institutional tax systems;collection is distinct from announced legal tax rates~function=measure ability to finance collective activity
legal capacity state~~comparative political economy mechanisms~public authorities sustain predictable enforcement of rights and contracts;formal rules are supported by functioning institutions~function=measure ability to administer credible legal order
infrastructural power state~~comparative political economy mechanisms~government can implement decisions throughout territory through organizational networks;formal coercive authority alone does not ensure penetration~function=describe practical state implementation capacity
despotic power state~~comparative political economy mechanisms~ruler can make decisions with limited routine negotiation with civil society;decision autonomy differs from territorial implementation ability~function=distinguish unconstrained command from administrative reach
rentier state model~~comparative political economy mechanisms~public revenues depend heavily on external rents rather than broad domestic taxation;distribution of rents shapes political bargaining under theory~function=analyze fiscal incentives in resource dependent states
developmental state~~comparative political economy mechanisms~bureaucratic institutions coordinate industrial transformation with strategic priorities;embedded ties to industry combine with relative administrative autonomy~function=explain state led economic upgrading
embedded autonomy~~comparative political economy mechanisms~public agency has coherent independent internal organization and external productive relationships;connections provide information without complete capture~function=characterize effective developmental administration
clientelistic exchange~~comparative political economy mechanisms~political support is exchanged for contingent targeted benefits;relationship depends on monitoring or expectation of reciprocal loyalty~function=explain selective distribution for political backing
programmatic redistribution~~comparative political economy mechanisms~benefits follow general eligibility rules rather than personal political support;policy appeals to broad categories of voters~function=contrast rule based allocation with contingent exchange
patronage appointment~~comparative political economy mechanisms~public employment or position is allocated on political connection or loyalty;merit criteria may be displaced by partisan distribution~function=describe selective office allocation
selectorate theory~~comparative political economy mechanisms~political leader depends on group capable of selecting or retaining leader;size of essential winning coalition affects incentive for targeted versus broad goods~function=analyze political survival incentives
credible commitment institution~~comparative political economy mechanisms~arrangement constrains future opportunistic reversal of promises;actors can rely more confidently on long term commitments~function=reduce strategic uncertainty in cooperation
common pool budget problem~~comparative political economy mechanisms~individual spending programs benefit distinct constituencies;financing burden is shared across wider tax base~function=explain excessive aggregate demands under fragmented budgeting
tax morale~~comparative political economy mechanisms~intrinsic willingness to comply with tax obligations differs from deterrence incentives;legitimacy trust and norms can influence compliance~function=analyze voluntary compliance motivations
"""),entity_rows("""

"""))
infer=G.infer
