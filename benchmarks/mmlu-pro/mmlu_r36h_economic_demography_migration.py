# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: economic demography migration."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_economic_demography_migration",concept_rows("""
cohort component projection~~economic demography and migration mechanisms~separate birth death and migration schedules advance age sex cohorts;future population is assembled from components of change~function=project population structure
population momentum~~economic demography and migration mechanisms~age structure sustains growth after fertility reaches replacement level;large cohorts entering reproductive years generate many births~function=explain delayed response to changed fertility rates
net reproduction rate~~economic demography and migration mechanisms~expected lifetime daughters account for fertility and survival;value one represents generation replacement under fixed modeled conditions~function=evaluate female generation replacement
gross reproduction rate~~economic demography and migration mechanisms~lifetime daughter births assume women survive reproductive ages;age specific fertility is summarized without female survival adjustment~function=compare fertility generation potential
completed cohort fertility~~economic demography and migration mechanisms~total births accumulated by same birth cohort through reproductive life;period timing effects do not alter final observed cohort total~function=measure lifetime fertility realization
tempo effect fertility~~economic demography and migration mechanisms~postponement or advancement of births changes period fertility measures;completed lifetime number need not change~function=distinguish timing from total fertility
second demographic transition~~economic demography and migration mechanisms~family formation changes toward later marriage and diverse unions;sustained low fertility accompanies changing value orientations~function=describe proposed demographic and cultural transition
rural urban migration model~~economic demography and migration mechanisms~expected urban earnings incorporate probability of employment;migration may persist alongside urban unemployment~function=explain migration under expected rather than posted wages
migration network effect~~economic demography and migration mechanisms~prior migrants supply information and social support;cost and uncertainty of subsequent migration decline~function=explain cumulative migration corridors
brain circulation~~economic demography and migration mechanisms~skilled migrants maintain or return knowledge links across countries;skills and networks move across borders repeatedly~function=describe transnational circulation of expertise
brain waste~~economic demography and migration mechanisms~migrant skills exceed requirements of available employment;credential barriers can cause occupational mismatch~function=measure underutilization of migrant human capital
remittance insurance mechanism~~economic demography and migration mechanisms~migrant transfers rise when origin household suffers shocks;cross household location diversification mitigates income risk~function=explain risk sharing through migration
migration selectivity~~economic demography and migration mechanisms~propensity to migrate differs across observed and unobserved characteristics;migrant population is not random sample of origin~function=analyze selection effects in comparison
diaspora externality~~economic demography and migration mechanisms~overseas community lowers information and trust costs across borders;trade investment or knowledge exchange can expand~function=explain origin destination links beyond remittances
"""),entity_rows("""

"""))
infer=G.infer
