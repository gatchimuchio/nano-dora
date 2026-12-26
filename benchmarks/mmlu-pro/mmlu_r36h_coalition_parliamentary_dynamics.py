# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: coalition parliamentary dynamics."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_coalition_parliamentary_dynamics",concept_rows("""
minimal winning coalition~~coalition formation and parliamentary institutions~coalition has enough seats to command majority;removal of any member party eliminates majority~function=identify coalition without redundant numerical partner
minimum connected winning coalition~~coalition formation and parliamentary institutions~winning members occupy contiguous ideological positions under ordering model;each partner is needed to sustain majority in formulation~function=analyze ideological connected majority formation
minority cabinet~~coalition formation and parliamentary institutions~governing parties lack legislative seat majority;cabinet survives through outside tolerance or issue support~function=describe executive without majority membership
oversized coalition~~coalition formation and parliamentary institutions~governing coalition includes party beyond arithmetic majority necessity;supermajority goals or stability may motivate extra inclusion~function=explain coalition with numerically redundant participants
confidence and supply agreement~~coalition formation and parliamentary institutions~outside party agrees to support confidence and budget votes;party need not receive cabinet positions or endorse all policies~function=sustain minority government through bounded support
constructive no confidence vote~~coalition formation and parliamentary institutions~legislature cannot remove head of government without agreeing successor;replacement majority is required contemporaneously~function=reduce instability from purely negative majorities
investiture vote~~coalition formation and parliamentary institutions~candidate cabinet obtains parliamentary authorization under specified rules;vote precedes or confirms government assumption of office~function=establish legislative confidence at formation
negative parliamentarism~~coalition formation and parliamentary institutions~government can take office absent majority actively opposing it under applicable rule;affirmative majority approval is not always necessary~function=permit executive formation by tolerance
formateur coalition politics~~coalition formation and parliamentary institutions~designated actor is tasked with negotiating formation of cabinet;selection usually follows election and exploratory bargaining~function=coordinate government formation
informateur coalition politics~~coalition formation and parliamentary institutions~actor explores viable governing arrangements before final formation;consultations precede or inform appointment of negotiator~function=identify coalition possibilities
portfolio allocation proportionality~~coalition formation and parliamentary institutions~cabinet posts tend to track coalition parties seat contributions under empirical regularity;distribution concerns offices rather than all policy gains~function=analyze division of governmental positions
ministerial drift~~coalition formation and parliamentary institutions~department controlled by coalition partner pursues preferred policy away from coalition agreement;delegation and information asymmetry complicate monitoring~function=explain deviation within coalition government
parliamentary agenda control~~coalition formation and parliamentary institutions~procedural authority determines which proposals reach decision and in what order;control can shape outcomes without majority preference change~function=explain institutional power over policy selection
guillotine procedure legislature~~coalition formation and parliamentary institutions~rule limits debate time before vote on business;agenda progress occurs despite continuing opposition debate~function=manage duration of legislative consideration
party discipline legislature~~coalition formation and parliamentary institutions~representatives are pressured or encouraged to vote with party position;sanctions or career incentives support cohesion~function=coordinate parliamentary party voting
"""),entity_rows("""

"""))
infer=G.infer
