# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: philosophy epistemic structures."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_philosophy_epistemic_structures",concept_rows("""
doxastic justification~~epistemology of justification concepts~belief is held on appropriate justificatory grounds;having available reasons alone does not suffice~function=distinguish justified believing from justified proposition
propositional justification~~epistemology of justification concepts~subject possesses adequate reason to believe proposition;subject may not actually hold belief on those grounds~function=characterize available epistemic support
basing relation epistemology~~epistemology of justification concepts~belief is formed or sustained because of cited reason;mere coexistence of evidence and belief is insufficient~function=connect warrant with actual belief basis
epistemic defeater rebutting~~epistemology of justification concepts~new information supports contrary proposition;original claim becomes less justified despite previous evidence~function=defeat justification through opposing evidence
epistemic defeater undercutting~~epistemology of justification concepts~new information challenges connection between evidence and proposition;contrary proposition need not receive direct support~function=defeat inferential support relation
epistemic closure principle~~epistemology of justification concepts~knowledge of proposition and known entailment can transmit knowledge under conditions;conclusion follows from known premise with recognized implication~function=analyze knowledge transmission
closure failure skepticism~~epistemology of justification concepts~subject knows ordinary proposition but purportedly lacks knowledge of entailed denial of skeptical hypothesis;tension arises if epistemic closure is accepted~function=test coherence of anti skeptical knowledge claims
relevant alternatives theory~~epistemology of justification concepts~knowing requires excluding relevant alternatives rather than every logically possible one;context or standards determine alternatives requiring elimination~function=respond to demanding skeptical possibilities
sensitivity condition knowledge~~epistemology of justification concepts~when proposition fails in relevant alternative worlds corresponding belief through method is absent;counterfactual verdict tests truth tracking~function=exclude accidentally correct belief in nearby false situations
safety condition knowledge~~epistemology of justification concepts~nearby worlds in which subject forms same belief through method generally preserve truth;truth persists under minor circumstance variation~function=exclude epistemic luck
fake barn epistemic case~~epistemology of justification concepts~subject correctly identifies object in environment containing deceptive lookalikes;belief may be true and visually justified yet unsafe~function=challenge simple justified true belief analysis
epistemic invariantism~~epistemology of justification concepts~truth condition for knowledge attribution remains stable across conversational contexts;practical or linguistic changes do not alter knowledge standard in theory~function=distinguish invariant account from contextualism
pragmatic encroachment theory~~epistemology of justification concepts~practical stakes can affect whether evidence suffices for knowledge;epistemic status is not wholly independent of action consequences under theory~function=examine role of practical interests
conciliationism disagreement~~epistemology of justification concepts~subject should reduce confidence in some peer disagreements;others comparable epistemic standing counts as higher order evidence~function=describe conciliatory belief updating
"""),entity_rows("""

"""))
infer=G.infer
