# SPDX-License-Identifier: Apache-2.0
"""Independent domain concept and entity relations; benchmark-blind declarations."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r30h_psychology_social",concept_rows("""
fundamental attribution error~~attribution bias~other persons behavior|observes another individual;overemphasizes disposition|underweights situational context~function=bias explanation toward personal dispositions
actor-observer asymmetry~~attribution bias~own versus others behavior|explains personal and other conduct differently;own attributed to situation|others attributed to disposition~function=describe actor-observer attribution difference
self-serving bias~~attribution bias~success attributed internally|credits self for success;failure attributed externally|blames circumstances for failure~function=protect positive self-evaluation
false consensus effect~~social judgment bias~overestimates agreement from others|assumes others share views;own beliefs used as reference|perceived consensus inflated~function=overestimate shared beliefs
false uniqueness effect~~social judgment bias~underestimates prevalence of own desirable traits|assumes personal virtues rare;favorable attributes perceived uncommon|self-enhancing distinction~function=underestimate commonness of favorable attributes
halo effect~~social judgment bias~positive overall impression|favorable perception of person;influences evaluation of unrelated traits|one positive feature generalizes~function=generalize favorable trait judgments
horn effect~~social judgment bias~negative overall impression|unfavorable perception of person;influences evaluation of unrelated traits|one negative feature generalizes~function=generalize unfavorable trait judgments
just-world belief~~social judgment bias~assumption people get what they deserve|belief outcomes are deserved;interprets unfair suffering as deserved|blaming victims for outcomes~function=preserve belief in fair outcomes
availability heuristic~~judgment heuristic~ease of recalling examples|readily recalled instances;estimate likelihood from recall ease|salient examples dominate~function=estimate frequency by retrieval accessibility
representativeness heuristic~~judgment heuristic~similarity to prototype|matches typical category example;judges probability by likeness|neglect of base rates~function=estimate probability from resemblance
anchoring heuristic~~judgment heuristic~initial numerical value|starting estimate;subsequent judgments remain close|insufficient adjustment~function=bias estimates toward starting value
confirmation bias~~reasoning bias~seeks supporting evidence|interprets data supporting initial belief;discounts contradictory evidence|selective search~function=maintain prior belief through selective evidence
hindsight bias~~judgment bias~after outcome known|retrospective knowledge;believes outcome predictable beforehand|overestimates prior predictability~function=inflate perceived predictability retrospectively
overconfidence effect~~judgment bias~confidence exceeds accuracy|judged certainty exceeds actual correctness;systematic miscalibration|overestimates own accuracy~function=describe excessive subjective confidence
framing effect~~decision phenomenon~equivalent alternatives presented differently|identical outcomes described differently;choices change by formulation|gain versus loss description~function=describe presentation-dependent choices
loss aversion~~decision mechanism~losses weighted more heavily than gains|equivalent loss feels stronger;reference point comparison|asymmetric valuation~function=describe disproportionate loss valuation
status quo bias~~decision bias~prefers current arrangement|maintains default option;alternative changes rejected disproportionally|inertia despite alternatives~function=bias choice toward current state
endowment effect~~decision phenomenon~owns the item|item is possessed;assigns higher value after ownership|willingness to accept exceeds willingness to pay~function=describe ownership-driven valuation
sunk cost fallacy~~decision bias~irrecoverable prior investment|past costs cannot be recovered;continues despite unfavorable future prospects|past investment drives decision~function=identify irrelevant past-cost influence
cognitive dissonance~~social cognition theory~inconsistent cognitions|actions conflict with beliefs;psychological discomfort|motivated to reduce inconsistency~function=motivate reduction of cognitive inconsistency
self-perception theory~~social cognition theory~observes own behavior|infers own attitudes from actions;internal attitude cues weak|interprets behavior context~function=infer attitude from behavior
elaboration likelihood model~~persuasion theory~central and peripheral routes|two persuasion routes;motivation and ability determine processing|quality arguments versus surface cues~function=explain dual-route persuasion
central route persuasion~~persuasion mechanism~high motivation or ability|high involvement;careful evaluation of arguments|deep message processing~function=persuade through reasoned evaluation
peripheral route persuasion~~persuasion mechanism~low motivation or ability|low involvement;superficial cues|source attractiveness or slogans~function=persuade through simple cues
foot-in-the-door technique~~compliance technique~small initial request accepted|agrees to minor request;later larger related request|consistency pressure~function=increase compliance through initial commitment
door-in-the-face technique~~compliance technique~large initial request refused|rejects large request;subsequent smaller request|reciprocal concession~function=increase compliance through perceived concession
lowball technique~~compliance technique~initial attractive offer accepted|commitment obtained;cost increased after commitment|continues due to prior commitment~function=retain agreement after terms worsen
normative social influence~~social influence mechanism~desire for acceptance|avoid social rejection;conform to group behavior|public compliance~function=motivate conformity through approval
informational social influence~~social influence mechanism~uncertain correct interpretation|ambiguous situation;others used as information|believes group judgment accurate~function=motivate conformity through information
obedience~~social influence phenomenon~direct command from authority|explicit authority order;behavior changes to comply|obedient action~function=explain compliance with authority command
group polarization~~group decision phenomenon~discussion among like-minded individuals|group interaction;initial tendency becomes more extreme|shift toward stronger shared position~function=amplify group members initial tendency
groupthink~~group decision phenomenon~cohesive decision-making group|pressure for consensus;discourages dissent and critical evaluation|ill-considered agreement~function=explain consensus-induced decision defects
social loafing~~group performance phenomenon~works collectively|group task;individual effort decreases|contribution less identifiable~function=explain reduced individual group effort
deindividuation~~group behavior phenomenon~anonymity within group|reduced personal identifiability;reduced individual self-awareness|behavior guided by group cues~function=describe behavior under reduced individuality
social facilitation~~group performance phenomenon~presence of other people|audience or coactors;enhances dominant response|well learned task improves~function=amplify dominant response in social presence
diffusion of responsibility~~group behavior mechanism~multiple potential helpers|other witnesses present;personal responsibility feels reduced|less individual obligation~function=distribute perceived duty among observers
bystander effect~~group behavior phenomenon~others witness emergency|multiple bystanders;less likely individual helps|helping probability falls~function=describe reduced helping in groups
pluralistic ignorance~~social judgment phenomenon~people privately reject norm|private disagreement;mistakenly believe others accept norm|public conformity maintains norm~function=explain persistence of privately rejected norm
social identity theory~~group cognition theory~self-concept from group membership|identity derived from social categories;in-group comparison|intergroup differentiation~function=explain identity through group affiliation
realistic conflict theory~~intergroup theory~competition for scarce resources|conflicting group interests;intergroup hostility|competition produces prejudice~function=explain conflict through resource competition
contact hypothesis~~intergroup theory~intergroup contact|equal status and cooperative goals;prejudice reduced under favorable conditions|institutional support~function=explain favorable contact effects
stereotype threat~~social cognition phenomenon~risk of confirming group stereotype|negative group stereotype relevant;performance impaired by apprehension|situational threat to evaluation~function=explain stereotype-related performance impairment
self-fulfilling prophecy~~social cognition mechanism~expectation influences behavior|initial belief about person;behavior elicits confirming response|expectation creates outcome~function=explain expectation-induced outcomes
social comparison theory~~social judgment theory~evaluate own abilities or opinions|assess self;compare with other people|lack objective standards~function=explain evaluation through comparison
upward social comparison~~social judgment mechanism~compare self with better-performing person|comparison with superior target;evaluate own standing|aspiration or discouragement~function=compare toward superior reference
downward social comparison~~social judgment mechanism~compare self with worse-performing person|comparison with less fortunate target;evaluate own standing|self-enhancement~function=compare toward inferior reference
mere exposure effect~~social preference phenomenon~repeated exposure to stimulus|familiarity increases;liking increases without reinforcement|repeated encounters~function=explain familiarity-based preference
reciprocity norm~~social norm~someone provides benefit|receives favor;feels obligation to return favor|repay kindness~function=promote reciprocal exchange
self-handicapping~~social cognition mechanism~creates obstacle before performance|arranges impediment;protects self-image if failure|excuse available in advance~function=protect self-evaluation by creating excuse
learned helplessness~~learning phenomenon~repeated uncontrollable adverse events|no control over outcomes;later fails to act even when control possible|reduced attempt to escape~function=explain perceived uncontrollability and passivity
approach-approach conflict~~motivational conflict~two desirable goals|both alternatives attractive;cannot choose both|choice between positive outcomes~function=describe conflict between attractive alternatives
avoidance-avoidance conflict~~motivational conflict~two undesirable goals|both options unpleasant;must choose one|choice between negative outcomes~function=describe conflict between undesirable alternatives
approach-avoidance conflict~~motivational conflict~one goal has positive and negative aspects|same target attractive and aversive;ambivalence toward one alternative|simultaneous attraction and avoidance~function=describe ambivalence toward one goal
five factor personality model~big five model~personality taxonomy~openness conscientiousness extraversion agreeableness neuroticism|five broad traits;personality dimensions|trait taxonomy~function=organize personality traits into five domains
openness to experience~~personality domain~curiosity and imagination|interest in novel ideas;receptiveness to experiences|creativity and exploration~function=describe intellectual and experiential openness
conscientiousness~~personality domain~organized and dependable|self-discipline;goal-directed responsibility|orderliness and persistence~function=describe self-regulated reliability
extraversion~~personality domain~sociability and assertiveness|outgoing social engagement;positive emotionality|energetic interaction~function=describe social engagement and positive activation
agreeableness~~personality domain~cooperation and compassion|trust and kindness;interpersonal harmony|concern for others~function=describe cooperative orientation
neuroticism~~personality domain~emotional instability|tendency toward negative affect;anxiety and emotional reactivity|stress sensitivity~function=describe negative emotional reactivity
"""),entity_rows("""

"""))
infer=G.infer
