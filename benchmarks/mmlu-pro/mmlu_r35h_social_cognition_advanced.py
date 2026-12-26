# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: social cognition advanced."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_social_cognition_advanced",concept_rows("""
minimal group paradigm~~social cognition and intergroup processes~participants are sorted by trivial distinction;favoritism can emerge without prior conflict~function=isolate category effects on allocation
common ingroup identity model~~social cognition and intergroup processes~separate groups recategorize into shared identity;ingroup boundary expands to former outgroup~function=describe reduction of intergroup bias through recategorization
cross categorization~~social cognition and intergroup processes~persons share some categories but differ on others;multiple memberships complicate simple group boundaries~function=describe overlapping categorization effects
outgroup homogeneity effect~~social cognition and intergroup processes~members of other group seem more alike;ingroup variability is perceived as greater~function=explain asymmetry of perceived group diversity
linguistic intergroup bias~~social cognition and intergroup processes~ingroup favorable actions are described abstractly;outgroup favorable actions receive concrete descriptions~function=explain language-based stereotype reinforcement
ultimate attribution error~~social cognition and intergroup processes~outgroup negative behavior is attributed dispositionally;counterstereotypic positive acts receive situational explanations~function=describe discriminatory causal attribution pattern
stereotype lift~~social cognition and intergroup processes~awareness of unfavorable outgroup stereotype raises comparison performance;favorable comparative identity changes motivation~function=describe performance benefit from comparative stereotype
social identity complexity~~social cognition and intergroup processes~individual perceives overlap among own group memberships;lower overlap permits differentiated inclusion boundaries~function=describe complexity of group self-representation
spiral of silence~~social cognition and intergroup processes~people fear social isolation for unpopular views;perceived minority opinions are expressed less~function=describe feedback between perceived opinion climate and expression
third person effect~~social cognition and intergroup processes~media influence is judged greater on others;own vulnerability is rated lower~function=explain asymmetry in perceived communication impact
hostile media perception~~social cognition and intergroup processes~opposing partisans view same coverage as biased against them;neutral information is evaluated through partisan lens~function=describe divergent evaluations of common reporting
selective exposure~~social cognition and intergroup processes~individual preferentially encounters attitude-consistent information;contradictory content is avoided~function=describe self-selected information environment
attitude inoculation~~social cognition and intergroup processes~weak opposing arguments precede stronger persuasion attempt;refutation practice builds resistance~function=strengthen evaluation of later persuasive messages
sleeper effect persuasion~~social cognition and intergroup processes~message and discounting cue lose association over time;delayed persuasion can rise under suitable circumstances~function=describe time-dependent message influence
overjustification effect~~social cognition and intergroup processes~salient external reward accompanies previously enjoyable activity;intrinsic interest may decline under controlling reward~function=explain changed attribution of motivation
bystander audience inhibition~~social cognition and intergroup processes~observer hesitates before potential helping action;fear of others' evaluation suppresses response~function=explain public ambiguity in helping
social compensation~~social cognition and intergroup processes~individual increases effort when teammates appear weak;collective outcome remains personally important~function=describe additional effort compensating for others
"""),entity_rows("""

"""))
infer=G.infer
