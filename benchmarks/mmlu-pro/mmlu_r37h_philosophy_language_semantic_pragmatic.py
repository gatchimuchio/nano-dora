# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: philosophy language semantic pragmatic."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_philosophy_language_semantic_pragmatic",concept_rows("""
descriptivist reference theory~~philosophy of language~proper name reference fixed through associated description or cluster;referent satisfies identifying descriptive content~function=explain reference via descriptive beliefs
causal historical reference theory~~philosophy of language~name use traces through historical communication chain to initial referent;speakers may refer despite mistaken descriptions~function=explain preservation of reference through transmission
direct reference theory~~philosophy of language~term contributes referent itself to proposition;descriptive mode not required as semantic contribution~function=model object based propositional content
Frege puzzle~~philosophy of language~identity statements with same referent can differ in cognitive informativeness;difference motivates distinction of sense and reference~function=explain informational identity variation
empty name problem~~philosophy of language~meaningful expressions appear to use names without existing referents;truth and content analysis faces missing referent~function=test reference centered semantic theories
fictional character ontology~~philosophy of language~philosophical account evaluates status of entities in fictional discourse;theory may distinguish abstract artifact from nonexistent concrete person~function=analyze reference in fiction
metalinguistic negotiation~~philosophy of language~disputants use apparent assertion to advocate how term ought to be used;conflict concerns classification policy as well as fact~function=explain normative disagreement about language
contextualist semantics~~philosophy of language~truth conditions of utterance vary with contextual parameters beyond bare sentence;context helps determine proposition expressed~function=model context dependent content
semantic minimalism~~philosophy of language~sentence has relatively stable minimal semantic content across contexts;pragmatic enrichment supplies additional communicated meaning~function=distinguish semantic core from use variation
relativism about taste~~philosophy of language~truth assessment for taste statement may depend on evaluator standard;different evaluators can assess same content differently under account~function=represent assessor relative evaluation
linguistic presupposition accommodation~~philosophy of language~hearer adjusts background assumptions to make utterance interpretable;new presupposed content enters shared context if accepted~function=explain implicit background updating
"""),entity_rows("""

"""))
infer=G.infer
