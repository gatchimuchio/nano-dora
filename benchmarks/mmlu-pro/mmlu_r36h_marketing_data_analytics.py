# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: marketing data analytics."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_marketing_data_analytics",concept_rows("""
incrementality experiment~~marketing measurement and customer decision analytics~marketing treatment is randomly withheld from comparison group;incremental outcome difference estimates causal effect rather than attributed exposure~function=measure true additional marketing impact
geo lift test~~marketing measurement and customer decision analytics~regions are assigned campaign exposure or comparison conditions;aggregate outcomes differ while preperiod trends are considered~function=estimate incremental geographically targeted effect
media mix modeling~~marketing measurement and customer decision analytics~aggregate outcomes are modeled against spending and contextual factors;lagged response and diminishing returns may be represented~function=estimate channel contributions and scenario response
adstock carryover~~marketing measurement and customer decision analytics~past advertising continues influencing later periods;decay weighting represents delayed persistence~function=capture cumulative advertising exposure effects
response saturation curve~~marketing measurement and customer decision analytics~additional marketing spend yields declining marginal response beyond threshold;nonlinear response changes budget tradeoffs~function=model diminishing returns to investment
last touch attribution~~marketing measurement and customer decision analytics~conversion credit is assigned to final observed interaction;earlier interactions receive no credit under rule~function=allocate conversion credit heuristically
multi touch attribution~~marketing measurement and customer decision analytics~conversion credit is distributed among multiple observed interactions;assignment rule may use sequence or model weights~function=describe contribution signals across customer journey
attribution bias~~marketing measurement and customer decision analytics~observed marketing contact correlates with underlying purchase tendency;credited conversions may occur without campaign~function=identify confounding in descriptive marketing metrics
recency frequency monetary segmentation~~marketing measurement and customer decision analytics~customer groups use last transaction timing purchase count and monetary amount;behavioral profile guides targeted outreach~function=differentiate customers using transaction history
customer share of wallet~~marketing measurement and customer decision analytics~supplier sales are compared with total customer spending in category;measure concerns captured fraction rather than market wide share~function=assess relationship purchasing penetration
customer lifetime contribution margin~~marketing measurement and customer decision analytics~future expected margin is discounted across relationship duration;cost of servicing and retention can be included~function=evaluate expected economic contribution per customer
churn propensity modeling~~marketing measurement and customer decision analytics~historical customer signals predict probability of termination;risk score distinguishes prospective retention need~function=target retention investigation or intervention
customer acquisition payback period~~marketing measurement and customer decision analytics~cumulative contribution margin is compared with acquisition expenditure;elapsed time to recovery determines payback metric~function=measure funding duration of acquisition
conjoint part worth utility~~marketing measurement and customer decision analytics~preference choices identify relative utilities of attribute levels;product profiles vary across designed combinations~function=estimate tradeoffs among product attributes
maximum difference scaling~~marketing measurement and customer decision analytics~respondent selects most and least preferred alternatives in sets;relative preference estimates use repeated contrasts~function=measure item importance or appeal
choice based conjoint~~marketing measurement and customer decision analytics~respondent chooses among hypothetical product profiles;model relates decisions to experimentally varied attributes~function=estimate relative preference and substitution
"""),entity_rows("""

"""))
infer=G.infer
