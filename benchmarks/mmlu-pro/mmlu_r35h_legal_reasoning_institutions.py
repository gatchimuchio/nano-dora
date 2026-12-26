# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: legal reasoning institutions."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_legal_reasoning_institutions",concept_rows("""
stare decisis horizontal~~legal reasoning and institutional concepts~court follows its own prior decisions subject to exceptions;institutional consistency structures precedent practice~function=describe same-level precedential discipline
stare decisis vertical~~legal reasoning and institutional concepts~lower tribunal follows controlling higher tribunal authority;hierarchy determines precedential force~function=describe hierarchical rule continuity
persuasive authority~~legal reasoning and institutional concepts~legal source lacks mandatory force;reasoning may nonetheless influence decision~function=distinguish nonbinding sources
binding authority~~legal reasoning and institutional concepts~legal rule is mandatory within relevant hierarchy;decision maker cannot disregard it merely by preference~function=identify controlling legal source
judicial comity~~legal reasoning and institutional concepts~institution respects another tribunal's role or decisions;deference reflects cooperation rather than identical legal obligation~function=describe interjurisdictional respect
jurisdictional competence~~legal reasoning and institutional concepts~authority to decide depends on prescribed legal scope;tribunal must possess applicable power~function=identify authorized decision boundary
exclusive jurisdiction~~legal reasoning and institutional concepts~specified tribunal alone has authority for dispute class;alternative forums lack concurrent power~function=identify exclusive allocation of competence
concurrent jurisdiction~~legal reasoning and institutional concepts~multiple tribunals can hear specified dispute class;jurisdictional overlap permits alternative forum~function=identify simultaneous legal competence
forum selection clause~~legal reasoning and institutional concepts~agreement specifies intended adjudication forum;contract language concerns venue or jurisdiction~function=describe contractual forum designation
choice of law clause~~legal reasoning and institutional concepts~agreement designates governing substantive law;legal rules selected separately from dispute forum~function=describe contractual law designation
exhaustion of remedies~~legal reasoning and institutional concepts~specified administrative routes precede further review;available process must ordinarily be completed first~function=identify procedural sequencing requirement
ripeness doctrine~~legal reasoning and institutional concepts~dispute must have developed sufficiently for adjudication;premature contingent claims are deferred~function=describe maturity requirement
mootness doctrine~~legal reasoning and institutional concepts~live controversy disappears before decision;effective relief becomes unavailable subject to exceptions~function=describe loss of adjudicative controversy
legal standing~~legal reasoning and institutional concepts~claimant must possess required connection to controversy;institutional criteria determine entitlement to challenge~function=identify authorized claimant
justiciability~~legal reasoning and institutional concepts~issue must be appropriate for judicial resolution;procedural and institutional limits constrain adjudication~function=describe boundaries of judicial determination
judicial minimalism~~legal reasoning and institutional concepts~court resolves dispute narrowly;broad theoretical commitments are avoided when unnecessary~function=describe case-limited adjudication
"""),entity_rows("""

"""))
infer=G.infer
