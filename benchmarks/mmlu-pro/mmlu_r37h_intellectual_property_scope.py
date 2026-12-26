# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: intellectual property scope."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_intellectual_property_scope",concept_rows("""
patent enablement~~intellectual property doctrine~application teaches skilled person how to practice claimed invention;disclosure must support scope without undue experimentation under applicable standard~function=exchange technical information for exclusionary rights
copyright originality~~intellectual property doctrine~work results from independent creation with required minimal creative contribution;novelty against all prior works is generally unnecessary~function=identify protectable authorship threshold
merger doctrine~~intellectual property doctrine~idea has only a very limited range of feasible expressions;protecting expression could effectively monopolize underlying idea~function=avoid exclusive ownership of idea through expression
scenes a faire doctrine~~intellectual property doctrine~standard elements follow convention or functional necessity of genre;shared stock elements receive limited independent protection~function=distinguish common elements from original expression
moral right attribution~~intellectual property doctrine~author may claim recognition of authorship under applicable framework;right can differ from ownership of economic exploitation rights~function=protect authorship identity
moral right integrity~~intellectual property doctrine~author may object to prejudicial distortion of work in qualifying circumstances;protection varies among jurisdictions~function=protect association with integrity of authored work
trade dress protection~~intellectual property doctrine~distinctive overall commercial presentation identifies source;functional features generally excluded from trademark monopoly~function=protect source identifying product appearance
genericide~~intellectual property doctrine~trademark becomes generic name for goods or services;loss of distinct source identification threatens protection~function=explain erosion of trademark distinctiveness
secondary meaning~~intellectual property doctrine~descriptive sign acquires source identifying association through use;consumers connect sign to particular commercial origin~function=establish acquired trademark distinctiveness
compulsory license~~intellectual property doctrine~law authorizes use of protected subject matter without voluntary license in specified circumstances;terms and compensation follow governing legal conditions~function=balance exclusive rights with authorized access
"""),entity_rows("""

"""))
infer=G.infer
