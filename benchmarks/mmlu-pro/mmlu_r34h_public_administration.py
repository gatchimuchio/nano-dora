# SPDX-License-Identifier: Apache-2.0
"""Independent typed concept knowledge: public administration."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows
G=KnowledgeGraph("r34h_public_administration",concept_rows("""
street level bureaucracy~~public administration~frontline public workers exercise discretion while implementing policy;resource constraints and daily interaction shape practical outcomes~function=explain implementation at service delivery level
policy feedback theory~~public administration~existing public policies reshape political resources and interpretations;later political behavior influenced by earlier policy design~function=analyze policy effects on subsequent politics
policy diffusion~~public administration~jurisdictions adopt policies partly in response to other jurisdictions choices;learning competition imitation or coercion transmits innovations~function=explain cross jurisdiction policy spread
policy entrepreneurship~~public administration~actor invests resources and reputation to advance policy proposal;links opportunities to viable solutions~function=explain strategic promotion of policy change
punctuated equilibrium theory of policy~~public administration~long periods of incremental change interrupted by major shifts;institutional friction and attention dynamics create discontinuity~function=explain uneven temporal policy change
principal agent accountability~~public administration~delegated authority creates information and incentive asymmetry;principal uses monitoring and incentives to control agent~function=explain challenges of delegated governance
co production of public services~~public administration~service users and public providers jointly contribute to outputs;outcome depends on active contribution beyond official provision~function=explain collaborative service production
whole of government approach~~public administration~coordination across departmental organizational boundaries;addresses problems spanning individual agency mandates~function=reduce fragmentation of public action
public value framework~~public administration~public managers consider social value legitimacy and operational capacity;public outcomes extend beyond efficiency measures~function=evaluate legitimate valuable public action
performance budgeting~~public administration~budget resources linked with measured program results;output or outcome indicators inform allocations~function=connect public expenditures to performance
zero based budgeting~~public administration~expenditure units justify spending afresh from zero baseline;allocation not presumed from prior year increments~function=reassess justification of spending programs
incremental budgeting~~public administration~new budget built from historical allocation with marginal changes;prior baseline anchors resource decisions~function=describe gradual budget adjustment
line item budget~~public administration~public spending classified by objects such as salaries and materials;control emphasizes categories of expenditure rather than outcomes~function=track input categories of public spending
program budgeting~~public administration~expenditures grouped by objectives or service programs;focus on activities directed toward policy purpose~function=compare resources by program goal
regulatory impact assessment~~public administration~anticipated effects of regulatory alternatives systematically examined;costs benefits risks and affected groups considered before adoption~function=inform regulation choice through evidence
"""),())
infer=G.infer
