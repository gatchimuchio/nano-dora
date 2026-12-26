# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: labor search institutions."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_labor_search_institutions",concept_rows("""
labor force participation margin~~labor market search and matching mechanisms~decision concerns whether to enter labor force;employment status is considered separately from conditional hours~function=analyze extensive labor supply margin
reservation wage search~~labor market search and matching mechanisms~job seeker sets threshold acceptable wage;offers below threshold are rejected in favor of search~function=model wage acceptance choice
on the job search~~labor market search and matching mechanisms~currently employed worker continues looking for alternatives;job offer may induce employer transition~function=describe mobility without intervening unemployment
job finding hazard~~labor market search and matching mechanisms~conditional probability of leaving unemployment for work during interval;denominator includes people still at risk of transition~function=measure transition intensity into employment
vacancy posting cost~~labor market search and matching mechanisms~firm incurs expense before worker match is established;expected vacancy duration affects hiring profitability~function=explain labor demand search frictions
labor market tightness~~labor market search and matching mechanisms~vacancies are scaled by job seekers;ratio affects worker and firm contact probabilities~function=compare relative recruiting pressure
bargaining wage determination~~labor market search and matching mechanisms~firm and worker divide surplus from match;outside options affect negotiated wage~function=explain negotiated pay under search frictions
holdup in employment~~labor market search and matching mechanisms~specific investment becomes sunk before renegotiation;bargaining counterpart can claim part of generated surplus~function=explain underinvestment in relationship specific skills
hedonic wage schedule~~labor market search and matching mechanisms~market wage varies with job attribute quantities;observed slope reflects marginal compensation at equilibrium~function=estimate labor pricing of job characteristics
firm specific human capital~~labor market search and matching mechanisms~training raises productivity especially at current employer;return declines after changing firms~function=explain attachment and shared training cost
general human capital~~labor market search and matching mechanisms~acquired skills enhance productivity across employers;workers can carry skill value to competing firms~function=analyze portable training value
wage compression~~labor market search and matching mechanisms~wage dispersion is narrower than productivity dispersion;marginal wage return to skill is reduced~function=analyze pay structure effects on training and hiring
union wage premium~~labor market search and matching mechanisms~similar union covered workers receive different wages from uncovered workers;comparison attempts to hold productivity determinants constant~function=estimate collective bargaining pay differential
efficiency wage shirking model~~labor market search and matching mechanisms~higher wages increase cost of job loss;monitoring is incomplete and dismissal disciplines effort~function=explain equilibrium pay above outside alternative
insider outsider wage theory~~labor market search and matching mechanisms~incumbent workers possess bargaining advantage;replacing incumbents entails turnover and training costs~function=explain barriers to wage adjustment
"""),entity_rows("""

"""))
infer=G.infer
