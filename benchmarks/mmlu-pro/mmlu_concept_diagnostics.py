# SPDX-License-Identifier: Apache-2.0
"""Independent directional semantic diagnostics shared by concept modules.

A concept is established by multiple declared semantic predicates in one
bounded passage, then bound to a unique canonical option. Reverse questions
are evaluated by classifying each option independently against the same rules.
No token-vote score, no benchmark/input identifiers or remembered decisions.
"""
from __future__ import annotations
from dataclasses import dataclass
import re
from mmlu_model_support import clean

@dataclass(frozen=True)
class Concept:
    label: str
    signals: tuple[str,...]
    aliases: tuple[str,...]=()
    excludes: tuple[str,...]=()

def _label(s):
    return re.sub(r"^(?:an?|the) ", "", clean(s).strip(" '\".:;,()"))

def _asserted(text,pattern):
    for m in re.finditer(pattern,text,re.I):
        # A matched signal must not be under directly preceding explicit
        # negation. A criterion whose meaning is negative includes the
        # relevant negator within its own pattern.
        pre=text[max(0,m.start()-42):m.start()]
        if not re.search(r"(?:\bnot|\bnever|\bwithout|\bno)\s+(?:[a-z-]+\s+){0,3}$",pre):
            return True
    return False

def _normalize(text):
    s=clean(text)
    if len(s)>1600 or re.search(r"\b(?:fictional definition|the word means something different here)\b",s):
        return ""
    return s

def candidates(text,rules):
    s=_normalize(text)
    if not s or len(re.split(r"[;.!?]",s))>12:return ()
    found=[]
    for r in rules:
        if len(r.signals)<2:raise ValueError("a diagnostic needs independent semantic constraints")
        if all(_asserted(s,p) for p in r.signals) and not any(_asserted(s,p) for p in r.excludes):
            found.append(r)
    return tuple(found)

def infer_concepts(question,choices,rules,module,domains):
    q=_normalize(question)
    if not q or len(choices)<2 or len(choices)>26:return None
    concepts={}
    for r in rules:
        for key in (r.label,*r.aliases):
            k=_label(key)
            if k in concepts and concepts[k]!=r:return None
            concepts[k]=r
    opts=[concepts.get(_label(c)) for c in choices]
    # Name-to-definition: each choice is classified in isolation.
    # No selection based solely on the presence of a concept's name.
    m=re.fullmatch(r"(?:which|what) (?:one |of the following )?(?:statements?|scenarios?|descriptions?|examples?|situations?|definitions?|cases?|one) (?:best )?(?:illustrates?|describes?|defines?|exemplifies?|is an example of|represents?) (.+)",q)
    if not m:m=re.fullmatch(r"which (?:of the following|of these) (?:is |are )?(?:best |most accurately |most closely )?(?:illustrates?|describes?|defines?|exemplifies?|represents?|fits?|aligns? with|most consistent with|consistent with|an example of) (.+)",q)
    if not m:m=re.fullmatch(r"(?:which|what) (?:is|would be) (?:an? example|the definition|the best description) of (.+)",q)
    if not m:m=re.fullmatch(r"what (?:does) (.+?) mean",q)
    if not m:m=re.fullmatch(r"(?:what is|define|which of the following best defines) (.+)",q)
    if m and (target:=concepts.get(_label(m[1]))):
        cls=[candidates(c,rules) for c in choices]
        hits=[i for i,rs in enumerate(cls) if rs==(target,)]
        if len(hits)==1:
            return hits[0],module+"_definition","derive semantic predicates of each alternative; unique concept="+target.label,target.label
        return None
    # Description-to-name. Ask only for a concept; don't accidentally answer
    # questions asking for a consequence, chronology, numerical result, exception.
    if re.search(r"\b(?:not true|not an example|least likely|except for|which.*\bnot\b)\b",q):return None
    # Suffix can be broad if >=2 alternatives are independently recognized
    # legal/psychological/etc labels. Otherwise the ask must name the domain.
    ask=r"(?:which|what) (?:of the following )?(?:of these )?(?:one |best )?([a-z -]{1,75}?) (?:is (?:best )?(?:illustrated|described|represented|demonstrated|involved|shown|exemplified|this|at work)|(?:best )?(?:applies|fits|explains|describes|characterizes)(?: this| the (?:case|scenario|situation))?)"
    stem=None;scope=""
    m=re.fullmatch(r"(.+?)[.;!?]\s*"+ask,q)
    if m:stem,scope=m[1],m[2]
    else:
        m=re.fullmatch(r"(.+?)[.;!?]\s*(?:what is (?:this|the preceding|the above) (?:called|an example of)|which term best fits)(?: this)?",q)
        if m:stem=m[1]
    if stem is None:
        m=re.fullmatch(r"(.+?)[.;!?]\s*(?:this|the preceding (?:case|example|scenario)|the scenario|the situation) (?:is (?:an? )?example of|illustrates|demonstrates|exemplifies|represents|is known as) (?:which|what)(?: of the following)?(?: ([a-z -]{1,75}))?",q)
        if m:stem,scope=m[1],m[2] or ""
    if stem is None:
        m=re.fullmatch(r"(.+?)[.;!?]\s*which of the following (?:best |most accurately )?(?:explains|describes|characterizes|fits|applies to) (?:this|the) (?:situation|example|scenario|case|phenomenon|process)",q)
        if m:stem=m[1]
    if stem is None:
        m=re.fullmatch(r"(?:which|what) (?:of the following )?([a-z -]{1,75}?) (?:refers to|involves|is illustrated by|is characterized by|describes|is defined as) (.+)",q)
        if m:scope,stem=m[1],m[2]
    if stem is None or (sum(r is not None for r in opts)<2 and not any(re.search(x,scope) for x in domains)):return None
    if re.search(r"\b(?:least|false|incorrect|exception|not)\b",scope):return None
    matches=candidates(stem,rules)
    if len(matches)!=1:return None
    concept=matches[0]
    hits=[i for i,opt in enumerate(opts) if opt==concept]
    if len(hits)!=1:return None
    return hits[0],module+"_diagnostic","all directional predicates established: "+concept.label,concept.label
