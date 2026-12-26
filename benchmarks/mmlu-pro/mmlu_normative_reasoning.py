# SPDX-License-Identifier: Apache-2.0
"""Identify explicitly expressed grounds of moral or interpretive assessment.

No legal advice, moral conclusions from unstated or presumed normative
commitments, or classification on isolated keywords.
"""
import re
from mmlu_model_support import clean

GROUNDS=(
 ("consequentialism",r"(?:an agent|an ethicist|the decision maker|a moral theory) (?:judges|evaluates|assesses) (?:an action|actions) as (?:right or wrong|morally right or wrong) solely (?:on the basis of|by|according to) (?:its|their) consequences"),
 ("act utilitarianism",r"(?:an agent|an ethicist|the decision maker|a moral theory) (?:selects|chooses|judges as right) (?:the individual action|the particular action|the specific action) that maximizes (?:total welfare|aggregate welfare|overall happiness|aggregate happiness) among (?:all affected persons|everyone affected|all available alternatives)"),
 ("rule utilitarianism",r"(?:an agent|an ethicist|the decision maker|a moral theory) (?:accepts|selects|chooses) (?:a rule|the rule|moral rules) based on (?:the|its|their) consequences of general (?:adoption|compliance|acceptance),? (?:then|and) evaluates individual actions by conformity to (?:that rule|those rules)"),
 ("deontology",r"(?:an agent|an ethicist|the decision maker|a moral theory) (?:judges|evaluates|assesses) (?:an action|actions) by conformity to (?:a duty|duties|moral obligations|moral requirements) even if violating (?:the duty|those duties|them) would produce better consequences"),
 ("virtue ethics",r"(?:an agent|an ethicist|the decision maker|a moral theory) (?:judges|evaluates|assesses) (?:an action|actions) primarily by the (?:character|virtues|character traits) expressed by (?:the agent|the acting person|the action) rather than (?:rules or consequences|consequences or rules)"),
 ("ethical egoism",r"(?:an agent|an ethicist|the decision maker|a moral theory) (?:holds|maintains|argues) that (?:each person|each agent|people) ought morally to maximize (?:their own|his or her own) self-interest"),
 ("psychological egoism",r"(?:an agent|a psychologist|a philosopher|a theory) (?:holds|claims|maintains) as a descriptive matter that every (?:human action|intentional human action|intentional action) is ultimately motivated by (?:the actor's own interest|self-interest)"),
 ("moral relativism",r"(?:an ethicist|a moral theory|a philosopher) (?:holds|maintains|argues) that the truth of moral judgments depends (?:on|upon) (?:a culture's standards|the standards of a culture|a social group's norms) and that no culture-independent moral standard determines their truth"),
 ("procedural justice",r"(?:an evaluator|an observer|a decision maker) assesses fairness by the consistency and impartiality of the decision process rather than the distribution of outcomes"),
 ("distributive justice",r"(?:an evaluator|an observer|a decision maker) assesses fairness by the allocation of (?:benefits and burdens|resources and opportunities|goods and burdens) among individuals rather than the decision process"),
 ("textualism",r"(?:an interpreter|a court|a judge) (?:interprets|construes) an enacted text by its ordinary public meaning rather than (?:the drafters' subjective intentions|the author's subjective intention|extrinsic purpose)"),
 ("purposivism",r"(?:an interpreter|a court|a judge) (?:interprets|construes) an enacted text by the purpose it was designed to achieve rather than a strictly literal reading"),
)
ALIASES={"duty ethics":"deontology","virtue theory":"virtue ethics","rule-based utilitarianism":"rule utilitarianism","act-based utilitarianism":"act utilitarianism","procedural fairness":"procedural justice","distributive fairness":"distributive justice"}
def infer(question,choices):
    q=clean(question)
    m=re.fullmatch(r"(.+?)[.;]\s*(?:which|what) (?:ethical (?:theory|approach|position)|moral (?:theory|approach|position)|ethical framework|theory of justice|form of justice|interpretive (?:approach|method)) (?:is (?:illustrated|described|being applied)|does this illustrate|is this)",q)
    if not m:return None
    labels={label for label,regex in GROUNDS if re.fullmatch(regex,m[1])}
    if len(labels)!=1:return None
    label=labels.pop();hits=[i for i,c in enumerate(choices) if ALIASES.get(clean(c),clean(c))==label]
    return (hits[0],"normative_ground_identification","identify exactly the stated basis of moral judgment, fairness assessment, or interpretation; distinguish factual motivation from normative duty",label) if len(hits)==1 else None
