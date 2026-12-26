# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: health social demography policy."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_health_social_demography_policy",concept_rows("""
risk adjustment payment~~health policy and population economics~payer transfers funds based on expected beneficiary health costs;compensation seeks to offset differences in risk mix~function=reduce incentive to select healthy enrollees
risk equalization pool~~health policy and population economics~institutions share contributions and transfers according to population risk;funding redistributes resources toward higher cost membership~function=improve insurer competition on efficiency
cream skimming in insurance~~health policy and population economics~provider seeks low expected cost individuals;selection exploits discrepancies between reimbursement and actual expected cost~function=identify adverse risk selection strategy
diagnosis related group payment~~health policy and population economics~inpatient cases are grouped by clinical category and resource pattern;fixed tariff per qualifying group often replaces itemized payment~function=align hospital reimbursement with case classification
capitation with shared savings~~health policy and population economics~provider receives per member payment plus opportunity to share measured savings;cost performance compared against agreed benchmark~function=align population care and cost management
catastrophic health expenditure~~health policy and population economics~household medical spending exceeds specified share of resources;indicator measures financial burden of care~function=assess financial protection
unmet healthcare need~~health policy and population economics~needed eligible service is delayed or forgone;cost access or availability may prevent utilization~function=identify gaps in service access
health adjusted life expectancy~~health policy and population economics~expected years lived are weighted by health states;combines survival with quality or functional health~function=summarize population health duration
amenable mortality~~health policy and population economics~deaths considered avoidable through timely effective healthcare;classification depends on specified conditions and age criteria~function=evaluate healthcare system performance
preventable mortality~~health policy and population economics~deaths considered avoidable primarily through prevention;indicator targets population level prevention opportunities~function=evaluate prevention policy outcomes
social gradient in health~~health policy and population economics~health outcomes vary systematically across socioeconomic positions;patterns extend across strata rather than only poorest group~function=describe social distribution of health
compression of morbidity hypothesis~~health policy and population economics~onset of chronic disability shifts closer to death;years of unhealthy life may decline despite longer survival~function=analyze quality of aging population
expansion of morbidity hypothesis~~health policy and population economics~longer survival increases duration lived with chronic disease;functional illness years rise along with longevity~function=analyze adverse demographic health trajectory
"""),entity_rows("""

"""))
infer=G.infer
