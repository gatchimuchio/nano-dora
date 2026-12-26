# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: semantics lexicology."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_semantics_lexicology",concept_rows("""
hypernymy~~lexical and formal semantics~broader lexical class subsumes narrower types;direction runs from general category to member kind~function=describe superordinate lexical relation
cohyponymy~~lexical and formal semantics~different terms share immediate broader category;neither ordinarily subsumes other~function=identify coordinate lexical classification
holonymy~~lexical and formal semantics~whole term includes designated component;relation reverses meronym relation~function=describe containing lexical whole
gradable antonymy~~lexical and formal semantics~opposites lie along continuous dimension;intermediate states are possible~function=describe scalar lexical opposition
complementary antonymy~~lexical and formal semantics~two opposed categories partition relevant domain;denial of one entails other under specified assumptions~function=describe mutually complementary opposition
relational antonymy~~lexical and formal semantics~opposed expressions describe reversed roles;buying and selling involve converse perspectives~function=describe reciprocal lexical relations
auto antonym~~lexical and formal semantics~single lexical form has opposing conventional meanings;context disambiguates directional sense~function=describe internally opposed polysemy
semantic satiation~~lexical and formal semantics~word repetition temporarily reduces felt meaningfulness;continued exposure disrupts ordinary semantic access~function=describe transient loss of lexical familiarity
lexical blocking~~lexical and formal semantics~established expression prevents expected productive formation;competing form is absent despite morphological possibility~function=describe conventional restriction on word formation
coercion semantics~~lexical and formal semantics~context adjusts expected semantic type;expression acquires compatible interpretation without overt form change~function=explain context-induced type adjustment
scope ambiguity~~lexical and formal semantics~multiple operators admit different relative domains;interpretation changes with logical ordering~function=describe ambiguity of operator nesting
referential opacity~~lexical and formal semantics~substituting co-referential expressions may change truth evaluation;attitude context blocks ordinary replacement~function=describe identity substitution limitation
extensional context~~lexical and formal semantics~co-referential substitution preserves truth value;evaluation depends on denoted object itself~function=describe substitution-transparent sentence position
intensional context~~lexical and formal semantics~modal or attitude content affects evaluation;denotation alone may not determine substitution outcome~function=describe meaning-sensitive evaluation context
degree semantics~~lexical and formal semantics~gradable expressions relate objects to ordered measure;comparison involves degree variables or standards~function=model scalar meaning
event semantics~~lexical and formal semantics~predicate introduces eventuality variable;modifiers constrain participants or event circumstances~function=model event-based compositional interpretation
"""),entity_rows("""

"""))
infer=G.infer
