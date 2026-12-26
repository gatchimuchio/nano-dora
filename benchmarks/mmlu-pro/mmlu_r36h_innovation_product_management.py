# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: innovation product management."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_innovation_product_management",concept_rows("""
minimum viable product experiment~~innovation and product development mechanisms~limited functional offering tests critical uncertain assumptions;learning outcome guides subsequent development rather than feature completeness~function=reduce cost of early validation
customer discovery~~innovation and product development mechanisms~potential users and buying context are investigated directly;hypotheses about needs are tested before scaling solution~function=validate problem and market assumptions
problem solution fit~~innovation and product development mechanisms~solution addresses a validated customer problem;evidence concerns value proposition before broad sustained adoption~function=assess alignment between need and proposed offering
product market fit signal~~innovation and product development mechanisms~target customers repeatedly obtain value and sustain demand;retention and willingness to adopt indicate market alignment~function=evaluate durable demand for offered solution
cohort retention analysis~~innovation and product development mechanisms~users grouped by start period are followed across equal elapsed intervals;behavior persistence is compared among cohorts~function=measure engagement and churn dynamics
activation metric~~innovation and product development mechanisms~measure tracks users reaching initial meaningful value event;onboarding success precedes longer term retention~function=monitor early realized user value
leading product indicator~~innovation and product development mechanisms~early observable behavior precedes desired later outcome;indicator may guide action before lagging metric arrives~function=support timely product adjustments
lagging product indicator~~innovation and product development mechanisms~measurement reflects outcome after underlying activities occur;feedback arrives later than operational intervention opportunities~function=evaluate realized product performance
feature toggle release~~innovation and product development mechanisms~implemented capability is exposed through configurable runtime switch;deployment can be separated from user availability~function=manage controlled delivery and rollback of features
canary deployment~~innovation and product development mechanisms~new release is initially exposed to small subset of traffic;observed errors guide decision to expand rollout~function=limit exposure during production validation
blue green deployment~~innovation and product development mechanisms~parallel environments support active and candidate release;traffic switch enables replacement and potential rollback~function=reduce release transition disruption
technical debt principal~~innovation and product development mechanisms~cost to remediate suboptimal technical choice is distinguished;future extra maintenance effort is not included in principal itself~function=estimate obligation for code remediation
technical debt interest~~innovation and product development mechanisms~future additional effort arises because earlier suboptimal design remains;cost recurs or grows during continued change~function=measure ongoing penalty of deferred remediation
product cannibalization~~innovation and product development mechanisms~new offering displaces sales of existing offering from same firm;incremental growth depends on net rather than gross new sales~function=account for internal substitution effects
stage gate innovation~~innovation and product development mechanisms~development progresses through defined review points;evidence determines continuation revision or termination~function=allocate resources progressively under uncertainty
technology s curve~~innovation and product development mechanisms~performance improvement often accelerates then slows as limits approach;alternative technology may begin new performance trajectory~function=analyze maturation of technological trajectory
"""),entity_rows("""

"""))
infer=G.infer
