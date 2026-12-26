# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: normative ethics methods."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_normative_ethics_methods",concept_rows("""
act utilitarianism~~normative ethics and applied moral reasoning~individual actions are assessed by consequences;best act maximizes aggregate relevant welfare~function=evaluate particular choices by outcomes
rule utilitarianism~~normative ethics and applied moral reasoning~general rules are evaluated by consequences of adoption;action assessment refers to beneficial rule system~function=evaluate conduct through consequence-justified rules
capabilities justice~~normative ethics and applied moral reasoning~justice concerns substantive opportunities for valued lives;resources alone may not ensure effective capability~function=evaluate distribution through attainable functioning
contractualism scanlon~~normative ethics and applied moral reasoning~principles must withstand reasonable rejection by persons;justification is interpersonal rather than aggregate maximization alone~function=evaluate principles through reasonable rejectability
moral generalism~~normative ethics and applied moral reasoning~moral principles provide systematic guidance across cases;consistent reasons connect judgments~function=describe principle-oriented moral reasoning
agent relative reason~~normative ethics and applied moral reasoning~reason applies in virtue of agent's particular relationship;different agents may have distinct reasons in same situation~function=describe standpoint-dependent moral justification
agent neutral reason~~normative ethics and applied moral reasoning~reason applies independently of particular agent identity;all agents share relevant normative consideration~function=describe standpoint-independent moral justification
moral remainder~~normative ethics and applied moral reasoning~tragic choice can leave regret or unmet claim;justified action does not erase conflicting value~function=describe residual moral concern
threshold deontology~~normative ethics and applied moral reasoning~ordinary constraints govern action;extreme consequence threshold may alter permissibility~function=describe constraint-based morality with exceptional threshold
double effect doctrine~~normative ethics and applied moral reasoning~intended good effect differs from foreseen side effect;permissibility depends on proportionality and other conditions~function=distinguish intention and foreseen consequence
reflective equilibrium~~normative ethics and applied moral reasoning~particular judgments principles and background theories are revised mutually;coherence guides ethical reasoning~function=align considered judgments with theoretical commitments
"""),entity_rows("""

"""))
infer=G.infer
