# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: linguistics morphosyntax interfaces."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_linguistics_morphosyntax_interfaces",concept_rows("""
lexical integrity hypothesis~~morphosyntactic and grammatical concepts~syntactic operations cannot generally access arbitrary internal structure of word;word formation and syntax are partly distinct organizational levels~function=analyze boundaries between morphology and syntax
head marking language~~morphosyntactic and grammatical concepts~grammatical relation is marked on head of phrase or clause;possessed noun or verb can encode dependent role~function=classify locus of relational marking
dependent marking language~~morphosyntactic and grammatical concepts~grammatical relation is marked on dependent element;case marking on noun can indicate relation to governor~function=classify alternative locus of relational marking
zero marking language construction~~morphosyntactic and grammatical concepts~grammatical relation lacks overt marking at selected position;word order or other cues distinguish relevant roles~function=describe absence of explicit morphological marking
fluid intransitive alignment~~morphosyntactic and grammatical concepts~intransitive subject marking varies with semantic or volitional interpretation;same predicate can permit different alignment based on event construal~function=describe flexible subject coding
differential subject marking~~morphosyntactic and grammatical concepts~subject coding varies across noun properties or discourse conditions;subject function alone does not determine overt marking~function=analyze conditioned subject expression
causative alternation~~morphosyntactic and grammatical concepts~related predicate forms express causing event versus event occurring;argument structure differs by external cause involvement~function=connect external causation to intransitive change
inverse voice system~~morphosyntactic and grammatical concepts~marking identifies direction of relation when argument hierarchy conflicts with expected alignment;core grammatical roles are interpreted relative to hierarchy~function=encode interaction of person prominence and transitivity
switch reference system~~morphosyntactic and grammatical concepts~clause marker indicates whether subject referent continues or changes across clauses;reference tracking is encoded grammatically~function=track participant continuity
logophoric pronoun~~morphosyntactic and grammatical concepts~pronoun refers to individual whose speech thought or perspective is represented;reference depends on discourse point of view~function=encode reported consciousness center
evidential marking~~morphosyntactic and grammatical concepts~grammatical form indicates information source such as observation inference or report;source distinction need not directly equal certainty level~function=encode provenance of assertion
mirativity grammatical~~morphosyntactic and grammatical concepts~form conveys unexpectedness or newly realized information under relevant language analysis;marking concerns information surprise rather than merely source~function=encode speaker information state
"""),entity_rows("""

"""))
infer=G.infer
