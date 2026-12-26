# SPDX-License-Identifier: Apache-2.0
"""Philosophy of language and analytic semantics."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows
G=KnowledgeGraph("philosophy_language_r32",concept_rows("""
illocutionary act~~speech act~action performed in saying something|communicative force beyond literal words;promising warning or asserting|performative force~function=identify force of an utterance
perlocutionary act~~speech act~effect on audience produced by utterance|persuasion or intimidation resulting from speech;consequent psychological response|effect rather than conventional force~function=identify effects of an utterance on a hearer
locutionary act~~speech act~act of uttering meaningful expression|producing words with semantic content;what was said rather than intended force|literal linguistic production~function=identify semantic utterance
conversational implicature~~pragmatics~inference beyond literal content|speaker implies rather than semantically entails;cancelable given further context|defeasible inferred meaning~function=infer unstated conversational meaning
conventional implicature~~pragmatics~extra meaning encoded by linguistic convention|lexical item carries non-at-issue content;not derived solely from conversation|conventionally associated implication~function=identify conventionally conveyed non-main content
presupposition trigger~~pragmatics~expression taking background proposition for granted|definite descriptions or factive verbs;presupposition often persists under negation|background requirement~function=identify background content
truth conditional semantics~~semantic theory~meaning related to conditions making sentence true|specifies circumstances of truth;compositional treatment of sentence content|truth conditions~function=specify truth conditions
compositionality principle~~semantic principle~meaning of complex expression determined by parts|semantic contributions and syntactic combination;systematic combination of meanings|structure and constituent meanings~function=derive meaning of complex expressions
semantic externalism~~semantic theory~meanings partly depend on external environment|reference not determined solely inside mind;social or natural context matters|external determinants of content~function=explain external dependence of content
semantic internalism~~semantic theory~meaning determined by internal cognitive factors|content grounded in mental structure;external conditions not constitutive|internal determinants~function=ground content in internal states
rigid designator~~reference concept~designates same object in every possible world where it exists|reference held constant across counterfactual worlds;not a contingent identifying description|transworld reference~function=preserve referent across possible worlds
indexical expression~~reference concept~reference depends on context of utterance|i here now are context sensitive;speaker place or time fixes referent|contextual reference~function=bind expression to utterance context
de re belief~~intentionality concept~belief about a particular object|reference to object independent of description;object-specific attribution|object directed belief~function=distinguish object directed from sentence directed belief
de dicto belief~~intentionality concept~belief attributed under a specific description|content depends on proposition as expressed;substitution of co-referring descriptions may fail|description dependent belief~function=distinguish propositional content attribution
use mention distinction~~semantic distinction~using expression to refer versus discussing expression itself|word as linguistic object contrasted with referent;quotation can mark mention|language-object distinction~function=separate expression and denoted object
type token distinction in language~~semantic distinction~abstract linguistic kind versus individual occurrence|repeated word occurrences instantiate same type;two tokens can share one type|occurrence and kind~function=distinguish abstract expression from occurrence
semantic underdetermination~~semantic concept~encoded meaning insufficient to determine complete proposition|context needed beyond linguistic content;contextual enrichment|incomplete semantic specification~function=identify required contextual information
anaphoric reference~~reference concept~later expression refers back to prior discourse entity|pronoun retrieves previously introduced referent;antecedent dependent interpretation|discourse reference~function=preserve reference across discourse
cataphoric reference~~reference concept~earlier expression points forward to later discourse entity|referent resolved by subsequent phrase;forward dependent pronoun|forward discourse reference~function=resolve upcoming antecedent
definite description~~reference concept~phrase purporting to pick out unique entity|the followed by identifying property;existence and uniqueness often relevant|uniquely identifying description~function=identify object by descriptive condition
semantic entailment~~semantic relation~truth of first proposition guarantees second in every interpretation|premise truth guarantees conclusion truth in every interpretation;not merely pragmatic inference|truth preservation~function=establish necessary truth consequence
metalinguistic negation~~pragmatic phenomenon~rejects wording or implication rather than ordinary truth value|objection to expression choice;correction of pronunciation register or implicature|negation targeting formulation~function=reject form or use of an expression
"""),())
infer=G.infer
