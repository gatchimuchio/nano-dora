# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: commercial contract remedies."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_commercial_contract_remedies",concept_rows("""
expectation damages measure~~common law commercial contracting concepts~compensation places injured party in position as if promised performance occurred;benefit of bargain guides calculation subject to limits~function=measure contractual compensatory remedy
reliance damages measure~~common law commercial contracting concepts~expenditure made in reliance on contract is compensated;goal approximates position before reliance rather than full expected benefit~function=recover reliance loss
restitution interest contract~~common law commercial contracting concepts~benefit conferred on other party is returned or valued;recovery focuses on unjust retention rather than expectation~function=restore transferred benefit
foreseeability limitation damages~~common law commercial contracting concepts~contractual loss must have been reasonably foreseeable at formation under applicable rule;remote consequential harm may be excluded~function=limit damages to anticipated risks
certainty requirement damages~~common law commercial contracting concepts~claimed loss must be established with sufficient evidentiary certainty;speculative amount may be denied even after breach~function=ensure sufficiently supported loss award
mitigation principle damages~~common law commercial contracting concepts~claimant cannot recover losses reasonably avoidable after breach;reasonable efforts reduce compensable loss without requiring extraordinary measures~function=limit unnecessary contract loss
cover remedy sale of goods~~common law commercial contracting concepts~buyer obtains reasonable substitute goods after seller breach;difference between substitute and contract price can inform damages~function=compensate replacement purchase expense
specific performance contract~~common law commercial contracting concepts~court orders promised performance rather than monetary substitute;equitable remedy is generally reserved for inadequate damages under applicable law~function=enforce actual contractual obligation
negative injunction contract~~common law commercial contracting concepts~court prohibits conduct violating enforceable restriction;order restrains action rather than compelling affirmative performance~function=enforce negative obligation through equitable remedy
penalty clause doctrine~~common law commercial contracting concepts~stipulated breach consequence is punitive or disproportionate under applicable test;court may deny enforcement of penalty depending on jurisdiction~function=distinguish compensatory allocation from punishment
novation contract~~common law commercial contracting concepts~all necessary parties agree to substitute new obligation or party;prior obligation is discharged and replaced~function=transfer or restructure contractual relationship
delegation performance~~common law commercial contracting concepts~obligor arranges another person to perform contractual duty;original liability may remain absent discharge or novation~function=distinguish delegated performance from release
assignment contractual right~~common law commercial contracting concepts~entitlement to performance is transferred to another party;obligation to perform is not necessarily transferred with right~function=transfer contractual benefit
third party beneficiary contract~~common law commercial contracting concepts~contract intends enforceable benefit for nonparty under applicable doctrine;incidental beneficiary generally lacks same enforcement rights~function=identify nonparty entitlement
"""),entity_rows("""

"""))
infer=G.infer
