# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: philosophy modality metaphysics."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_philosophy_modality_metaphysics",concept_rows("""
haecceitism~~modal metaphysics~possibilities can differ solely in which particular individual occupies role;individual identity is irreducible to qualitative structure~function=defend nonqualitative distinctions among possibilities
antihaecceitism~~modal metaphysics~possible differences exhausted by qualitative descriptions under view;permutation of qualitatively identical individuals adds no new possibility~function=restrict modal distinctions to qualitative structure
counterpart semantics~~modal metaphysics~individual in one possible world represented by suitably similar entity elsewhere;modal predications explained through counterpart relation rather than literal transworld identity~function=interpret de re modal claims
transworld identity~~modal metaphysics~same individual can be identified across alternative possible worlds;modal properties concern that individual across worlds~function=model stable identity under possible alternatives
rigid designation~~modal metaphysics~expression designates same entity in every relevant possible world;reference remains fixed despite contingent description changes~function=distinguish reference from accidental attributes
contingent identity statement~~modal metaphysics~putative identity is claimed to differ across possible circumstances;status challenged under rigid designator theory~function=test relation between identity and modal invariance
origin essentialism~~modal metaphysics~individual could not originate from radically different origin under proposed thesis;origin plays role in counterfactual identity~function=characterize modal constraints on origins
actualist ersatz worlds~~modal metaphysics~possible alternatives represented by abstract structures or descriptions;only actual concrete world is admitted~function=represent modality without concrete plurality
compossibility relation~~modal metaphysics~properties or states can coexist within same possible world;individual possibility does not ensure joint possibility~function=assess joint modal consistency
necessity de re~~modal metaphysics~modal predicate attributed to thing itself;quantified individual is evaluated through relevant alternatives~function=distinguish object directed necessity
necessity de dicto~~modal metaphysics~necessity applied to proposition or dictum as whole;scope differs from necessity predicated of designated object~function=distinguish propositional modal scope
"""),entity_rows("""

"""))
infer=G.infer
