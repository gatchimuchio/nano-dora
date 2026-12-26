# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: philosophy value wellbeing."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_philosophy_value_wellbeing",concept_rows("""
prudential value~~ethics and value theory~goodness for particular person's well being;distinct from moral or impersonal value of outcome~function=evaluate benefits to individual
perfectionist theory of wellbeing~~ethics and value theory~human flourishing depends on development of valuable capacities;wellbeing extends beyond subjective desire or pleasure~function=evaluate excellence based welfare
desire fulfillment theory~~ethics and value theory~wellbeing depends on satisfaction of relevant desires;preference conditions may constrain qualifying satisfaction~function=explain welfare through fulfilled preferences
objective list theory~~ethics and value theory~independent goods contribute to well being;value of goods need not depend solely on individual liking~function=identify plural substantive welfare dimensions
hedonistic paradox~~ethics and value theory~direct exclusive pursuit of pleasure can undermine obtaining pleasure;indirect engagement may better achieve enjoyable experience~function=explain self defeating pursuit of enjoyment
adaptive preference~~ethics and value theory~preference changes in response to constrained opportunity;satisfaction may reflect adjusted expectation rather than improved conditions~function=critique preference based welfare inference
experience machine argument~~ethics and value theory~simulated pleasant life is compared with authentic activity and achievement;refusal suggests value beyond experience alone~function=test experiential account of well being
critical level utilitarianism~~ethics and value theory~individual welfare contribution evaluated relative to specified critical threshold;population value aggregates excess or shortfall relative to level~function=address welfare comparison across population sizes
prioritarian value theory~~ethics and value theory~benefits to worse off individuals receive greater moral weight;priority does not require equality as independent goal~function=evaluate welfare with distributive priority
sufficientarian value theory~~ethics and value theory~moral concern emphasizes people reaching adequate threshold;inequality above threshold may have different importance~function=evaluate attainment of sufficiency
person affecting restriction~~ethics and value theory~outcome worse only insofar as worse for some relevant person under version;population identity changes challenge comparisons~function=bound moral evaluation to affected persons
mere addition paradox~~ethics and value theory~adding lives with positive welfare and subsequent redistribution yields puzzling rankings;combines apparently plausible population comparisons~function=expose tension among population ethics principles
"""),entity_rows("""

"""))
infer=G.infer
