# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: health economics systems."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_health_economics_systems",concept_rows("""
quality adjusted life year~~health economics and service organization concepts~duration of life is weighted by health related quality value;health outcomes combine length and quality on a defined scale~function=compare health benefits across interventions in policy analysis
disability adjusted life year~~health economics and service organization concepts~premature mortality years are combined with disability weighted lived time loss;greater total represents larger health burden~function=summarize population disease burden
incremental cost effectiveness ratio~~health economics and service organization concepts~additional intervention cost is divided by incremental outcome;comparison uses specified alternative as reference~function=express economic cost per additional outcome
net monetary benefit evaluation~~health economics and service organization concepts~health gain is valued using policy willingness to pay threshold;incremental costs are subtracted from valued incremental benefit~function=compare alternatives on common decision scale
cost minimization analysis~~health economics and service organization concepts~alternatives are established equivalent on relevant outcomes;least costly option is then selected~function=evaluate expenditure when effectiveness is equal
cost consequence analysis~~health economics and service organization concepts~costs and several outcomes are displayed separately;no single aggregation weighting is imposed~function=present transparent multidimensional economic consequences
budget impact analysis~~health economics and service organization concepts~expected uptake and cost changes are projected for a specific budget holder;affordability is assessed over chosen time horizon~function=estimate financial consequences of adopting an intervention
case mix adjustment~~health economics and service organization concepts~provider performance is compared controlling for patient characteristics;differences in severity are separated from outcome variation~function=support risk adjusted service assessment
diagnosis related group~~health economics and service organization concepts~inpatient episodes are classified according to resource relevant clinical features;prospective payment can be based on group membership~function=organize hospital activity and reimbursement
capitation payment~~health economics and service organization concepts~provider receives fixed amount per enrolled person for period;payment does not vary directly with each service delivered~function=align financing with covered population
fee for service payment~~health economics and service organization concepts~individual service delivery generates separate payment;higher service quantity raises revenue conditional on fees~function=describe volume based provider reimbursement
bundled payment~~health economics and service organization concepts~defined episode receives combined payment across related services;providers share financial consequences within episode boundary~function=encourage coordination across service components
global hospital budget~~health economics and service organization concepts~institution receives predetermined spending allocation over period;marginal activity does not automatically increase fixed revenue~function=control aggregate institutional expenditure
risk equalization health insurance~~health economics and service organization concepts~payments are adjusted for expected enrollee health cost;insurers receive compensation for differing risk composition~function=reduce incentives to select low risk members
cream skimming health insurance~~health economics and service organization concepts~insurer targets individuals expected to have low cost relative to premiums;high cost risks may be deterred through selection strategies~function=identify inefficient risk selection
supplier induced demand~~health economics and service organization concepts~provider influences quantity patients request under information asymmetry;additional services benefit provider economically~function=analyze incentives in professional service provision
moral hazard insurance utilization~~health economics and service organization concepts~covered individual faces lower marginal out of pocket cost;service use can increase after insurance coverage~function=explain utilization response to insured prices
"""),entity_rows("""

"""))
infer=G.infer
