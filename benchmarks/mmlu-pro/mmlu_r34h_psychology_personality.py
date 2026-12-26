# SPDX-License-Identifier: Apache-2.0
"""Independent typed concept knowledge: psychology personality."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows
G=KnowledgeGraph("r34h_psychology_personality",concept_rows("""
lexical hypothesis in personality~~personality psychology~important individual differences become encoded in ordinary language;personality descriptors analyzed to derive trait dimensions~function=motivate language based trait taxonomy
personality trait rank order stability~~personality psychology~relative differences among individuals preserved over time;population mean can change despite rank stability~function=describe longitudinal consistency of individual ordering
mean level personality change~~personality psychology~average trait score shifts with age or life transition;does not require individual rank changes~function=characterize aggregate trait development
person situation interaction~~personality psychology~behavior jointly determined by personal dispositions and situational characteristics;trait expression varies according to context~function=explain conditional behavior patterns
behavioral signature~~personality psychology~individual shows stable if then patterns across situation types;cross situational variability can be predictable rather than random~function=describe person distinctive conditional response
idiographic personality research~~personality psychology~detailed investigation of unique individual patterns;aims to characterize person specific organization rather than population regularity~function=study individual organization of traits
nomothetic personality research~~personality psychology~general laws or dimensions sought across many persons;individuals compared on shared constructs~function=study population level regularities
trait activation theory~~personality psychology~situational cues enable expression of relevant personality traits;trait behavior link stronger under characteristic opportunities~function=predict contextual expression of personality
self monitoring trait~~personality psychology~individual adjusts expressive behavior according to social context;attention to interpersonal presentation varies between persons~function=describe sensitivity to social presentation demands
need for cognition~~personality psychology~disposition to engage in and enjoy effortful thinking;persons differ in willingness to analyze complex information~function=describe intrinsic preference for cognitive effort
need for closure~~personality psychology~motivational preference for definite answer over ambiguity;individual seeks quick stable resolution under uncertainty~function=describe motivation for certainty
locus of control expectancy~~personality psychology~generalized belief about whether outcomes depend on own actions or external forces;internal versus external perceived control~function=describe generalized outcome controllability beliefs
self discrepancy theory~~personality psychology~actual self representation compared with ideal or ought representations;different discrepancies associated with distinct emotional experiences~function=explain affect associated with self standards
regulatory focus theory~~personality psychology~promotion focus emphasizes aspirations and gains;prevention focus emphasizes duties and security~function=distinguish motivational systems
implicit theory of ability~~personality psychology~belief about whether personal characteristics can develop or are fixed;expectations influence interpretation of setbacks~function=explain effects of beliefs about malleability
autonomous motivation~~personality psychology~behavior experienced as willingly endorsed;action aligned with own interests or integrated values~function=distinguish volitional motivation
controlled motivation~~personality psychology~behavior driven by perceived pressure or contingent rewards;action experienced as externally or internally compelled~function=identify pressure based motivation
introjected regulation~~personality psychology~internalized pressure produces action driven by guilt or contingent self esteem;regulation not fully accepted as personal value~function=describe partial motivational internalization
identified regulation~~personality psychology~individual consciously values an instrumental activity;action personally endorsed despite lack of inherent enjoyment~function=describe self endorsed instrumental motivation
integrated regulation~~personality psychology~identified value incorporated into coherent self identity;activity consistent with broader personal commitments~function=describe highly internalized extrinsic motivation
"""),())
infer=G.infer
