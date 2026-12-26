# SPDX-License-Identifier: Apache-2.0
"""Classify linguistic relations using explicitly stated structural diagnostics."""
import re
from mmlu_model_support import clean

def _classify(s,task):
    # Labels are general diagnostic relations, not memorized examples.
    if task=="phonology":
        if re.fullmatch(r"(?:two sounds|two speech sounds|two segments) (?:occur|appear) in complementary distribution and (?:are phonetically similar|have phonetic similarity)(?: within a single language)?",s):return "allophones of one phoneme"
        if re.fullmatch(r"(?:two sounds|two speech sounds|two segments) contrast in the same phonological environment and (?:the substitution changes meaning|substituting one for the other changes meaning|replacement changes lexical meaning)",s):return "distinct phonemes"
        if re.fullmatch(r"(?:two words|a pair of words) (?:differ|differ from each other) in exactly one sound in the same position and (?:have different meanings|differ in meaning)",s):return "minimal pair"
        if re.fullmatch(r"(?:a sound|one sound|a segment) becomes (?:more )?similar to (?:an adjacent sound|a neighboring sound|a nearby segment) in one or more features",s):return "assimilation"
        if re.fullmatch(r"(?:a sound|one sound|a segment) becomes less similar to (?:an adjacent sound|a neighboring sound|a nearby segment) in one or more features",s):return "dissimilation"
        if re.fullmatch(r"(?:two neighboring sounds|two neighboring segments|two adjacent sounds|two adjacent segments) exchange their order",s):return "metathesis"
        if re.fullmatch(r"(?:a sound|a segment) is inserted (?:inside a word|between existing segments|between two sounds)",s):return "epenthesis"
        if re.fullmatch(r"(?:a sound|a segment) is omitted (?:from a word|in pronunciation|from the spoken form)",s):return "deletion"
    if task=="morphology":
        if re.fullmatch(r"(?:an affix|a morpheme) (?:is added to|attaches to) a stem,? changes (?:the |its )?(?:lexical category|word class) and (?:forms|creates) a new lexeme",s):return "derivational morphology"
        if re.fullmatch(r"(?:an affix|a morpheme) (?:is added to|attaches to) a stem to mark (?:a grammatical feature|grammatical number|tense|case|agreement) without (?:creating a new lexeme|changing lexical category)",s):return "inflectional morphology"
        if re.fullmatch(r"(?:a morpheme|a morphological unit) (?:has|occurs in) multiple surface forms in different environments,? (?:all|each) expressing the same grammatical function or meaning",s):return "allomorphy"
        if re.fullmatch(r"(?:two|multiple) existing (?:lexemes|word stems|free morphemes) are combined to form a new lexeme",s):return "compounding"
        if re.fullmatch(r"(?:part|all) of (?:the|a) base is repeated to mark a grammatical or lexical contrast",s):return "reduplication"
        if re.fullmatch(r"(?:a lexeme|a word) changes (?:its )?(?:word class|lexical category) without (?:any overt affix|adding any affix|changing its phonological form)",s):return "conversion"
    if task=="semantics":
        if re.fullmatch(r"(?:the truth of statement a|if statement a is true, it) guarantees (?:the truth of statement b|that statement b is true),? but not (?:the reverse|vice versa)",s):return "one-way entailment"
        if re.fullmatch(r"statement a entails statement b and statement b entails statement a",s):return "mutual entailment"
        if re.fullmatch(r"two statements cannot both be true but can both be false",s):return "contrariety"
        if re.fullmatch(r"two statements cannot both be true and cannot both be false",s):return "contradiction"
        if re.fullmatch(r"(?:an utterance|a sentence) takes (?:some information|a proposition) for granted,? and (?:that information|that proposition) survives ordinary sentential negation",s):return "presupposition"
        if re.fullmatch(r"a speaker conveys (?:a proposition|some information) not literally asserted,? by reliance on conversational cooperation,? and (?:the inference|the implication) can be explicitly cancelled",s):return "conversational implicature"
        if re.fullmatch(r"an utterance has (?:two|multiple) interpretations because (?:one word|a single word) has distinct meanings",s):return "lexical ambiguity"
        if re.fullmatch(r"an utterance has (?:two|multiple) interpretations because the words admit different (?:syntactic structures|constituent structures)",s):return "structural ambiguity"
    return None

ALIASES={"allophones":"allophones of one phoneme","separate phonemes":"distinct phonemes","derivation":"derivational morphology","inflection":"inflectional morphology","zero derivation":"conversion","syntactic ambiguity":"structural ambiguity","implicature":"conversational implicature","paraphrase":"mutual entailment","entailment":"one-way entailment","contraries":"contrariety","contradictories":"contradiction"}
def infer(question,choices):
    q=clean(question)
    m=re.fullmatch(r"(.+?)[.;]\s*(?:which|what) (?:phonological (?:relationship|process)|phonological phenomenon|morphological (?:process|phenomenon)|semantic (?:relationship|phenomenon)|pragmatic (?:relationship|phenomenon)|linguistic (?:process|phenomenon)) (?:is (?:illustrated|described|involved)|does this illustrate|is this)",q)
    if not m:return None
    task=q[len(m[1])+1:].strip()
    kinds=("phonology",) if "phonological" in task else ("morphology",) if "morphological" in task else ("semantics",) if "semantic" in task or "pragmatic" in task else ("phonology","morphology","semantics")
    labels={_classify(m[1],k) for k in kinds}-{None}
    if len(labels)!=1:return None
    label=labels.pop()
    hits=[i for i,c in enumerate(choices) if ALIASES.get(clean(c),clean(c))==label]
    return (hits[0],"linguistic_structural_diagnostic","bind distribution, substitution, form/function or truth conditions to the structural linguistic relation",label) if len(hits)==1 else None
