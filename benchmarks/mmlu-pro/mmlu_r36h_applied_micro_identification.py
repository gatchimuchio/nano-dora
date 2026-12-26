# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: applied micro identification."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_applied_micro_identification",concept_rows("""
regression discontinuity design~~applied microeconometric research designs~treatment assignment changes at known threshold;potential outcomes are assumed smooth around cutoff~function=identify local treatment effect
sharp regression discontinuity~~applied microeconometric research designs~treatment probability jumps from zero to one at cutoff;observations near threshold are compared~function=estimate local effect with deterministic assignment
fuzzy regression discontinuity~~applied microeconometric research designs~probability rather than certainty of treatment jumps at threshold;outcome jump is scaled by treatment probability jump~function=identify complier local average treatment effect
difference in discontinuities~~applied microeconometric research designs~a cutoff discontinuity is compared before and after policy;stable preexisting discontinuity is subtracted from later discontinuity~function=separate new policy threshold effect
event study design~~applied microeconometric research designs~outcomes are indexed relative to intervention date;lead and lag coefficients trace timing differences~function=estimate dynamic policy association under identifying assumptions
synthetic control method~~applied microeconometric research designs~comparison unit is weighted composite of untreated units;preintervention trajectory guides weight selection~function=estimate counterfactual aggregate trajectory
placebo intervention test~~applied microeconometric research designs~same analysis is applied at fictitious date or untreated unit;spurious effect estimates reveal diagnostic weaknesses~function=assess robustness to design artifacts
negative control outcome~~applied microeconometric research designs~outcome cannot plausibly be affected by treatment;shared confounding can still induce observed association~function=diagnose residual systematic bias
negative control exposure~~applied microeconometric research designs~exposure has no plausible causal effect on outcome;shared causes can generate association~function=detect uncontrolled confounding
encouragement design~~applied microeconometric research designs~randomly assigned incentive changes treatment uptake;assignment is used to identify effect for induced participants under assumptions~function=estimate effects when compliance is incomplete
partial identification~~applied microeconometric research designs~available assumptions bound effect rather than determine point value;set of estimands remains compatible with data~function=report inferentially justified ranges
manski bounds~~applied microeconometric research designs~unobserved counterfactual outcomes are constrained by feasible range;extreme assignments produce identification interval~function=bound treatment effects with weak assumptions
sensitivity parameter confounding~~applied microeconometric research designs~unobserved confounding strength is varied over scenarios;causal estimate robustness is examined against assumed departures~function=quantify dependence on identifying assumptions
monotone treatment response~~applied microeconometric research designs~treatment cannot lower individual potential outcome;inequality restriction limits compatible causal effects~function=sharpen partial identification bounds
monotone instrumentality~~applied microeconometric research designs~instrument shifts treatment use in same direction for all units;defiers are ruled out in binary framework~function=identify complier effects with instrumental variable assumptions
local randomization approach~~applied microeconometric research designs~units sufficiently close to cutoff are treated as plausibly randomized;window design uses balance rather than global regression~function=estimate local cutoff effect
"""),entity_rows("""

"""))
infer=G.infer
