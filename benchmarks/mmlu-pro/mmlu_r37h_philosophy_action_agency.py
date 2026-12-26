# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: philosophy action agency."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_philosophy_action_agency",concept_rows("""
basic action~~philosophy of action and agency~agent performs action without performing another action as its means;action is immediate within relevant description~function=distinguish foundational act from instrumental sequence
nonbasic action~~philosophy of action and agency~agent does something by performing another action;means relation connects acts under descriptions~function=analyze mediated intentional action
deviant causal chain~~philosophy of action and agency~intention produces intended result through abnormal unintended route;mere causal connection fails to establish intentional performance~function=test sufficiency of causal accounts of action
causal theory of action~~philosophy of action and agency~belief and desire explain action by appropriately causing behavior;intentionality depends on suitable relation of reasons and action~function=explain agency through mental causation
event causal libertarianism~~philosophy of action and agency~free action arises from indeterministic causal relation among events;agent's deliberation contributes without deterministically settling outcome~function=model freedom under nondeterministic event causation
agent causal libertarianism~~philosophy of action and agency~agent as substance originates action;causation not reducible solely to prior events~function=explain irreducible sourcehood account of agency
source compatibilism~~philosophy of action and agency~free action can coexist with determinism when action originates appropriately in agent;ownership or responsiveness matters more than alternate possibilities~function=explain freedom through source conditions
reasons responsiveness~~philosophy of action and agency~action mechanism can recognize and respond to relevant reasons in appropriate cases;capacity contributes to moral responsibility account~function=assess normative sensitivity of control
Frankfurt style counterexample~~philosophy of action and agency~counterfactual intervener prevents alternate choice if needed;actual agent acts independently without intervention~function=challenge necessity of alternative possibility for responsibility
manipulation argument for incompatibilism~~philosophy of action and agency~agent's motives produced through engineered or controlled history;comparison with determinism challenges sufficient responsibility conditions~function=test responsibility against causal history
constitutive luck~~philosophy of action and agency~character traits and dispositions depend on factors beyond agent control;traits influence actions subject to moral assessment~function=identify moral luck in personal constitution
circumstantial luck~~philosophy of action and agency~situations providing opportunities for actions arise beyond agent control;moral assessment can differ despite shared dispositions~function=identify moral luck in encountered conditions
resultant luck~~philosophy of action and agency~actual consequences vary due to factors outside agent's control;evaluation may differ despite same intentions or effort~function=identify moral luck in outcome
causal luck~~philosophy of action and agency~antecedent causes shaping agent's decisions lie beyond agent control;responsibility question arises from prior causal history~function=identify moral luck in causal determination
"""),entity_rows("""

"""))
infer=G.infer
