# SPDX-License-Identifier: Apache-2.0
"""Typed natural-language question projections for concept and facts."""
from dataclasses import dataclass
import mmlu_regex_cache as re
from mmlu_model_support import clean
from mmlu_concept_graph import _RELATION,_REL_VERBS
_REL=dict(_RELATION)
_REL.update({"primary role":"function","major function":"function","main task":"function","job":"function",
 "responsibility":"function","primary responsibility":"function","site of action":"location","produced substance":"product",
 "material used":"input","cause":"source","origin":"source","constituent":"component","unit of measurement":"unit",
 "transport medium":"carrier"})
_REL_VERB=dict(_REL_VERBS)
_REL_VERB.update({"comes from":"source","originates from":"source","contains":"component",
 "is responsible for":"function","serves to":"function","is used to":"function","is used for":"function","has the role of":"function"})
_R=r"(?:"+"|".join(map(re.escape,sorted(_REL,key=len,reverse=True)))+r")"
_V=r"(?:"+"|".join(map(re.escape,sorted(_REL_VERB,key=len,reverse=True)))+r")"
_WH=r"(?:which(?: one)?(?: of the following| of these)?|what)"
_TYPE=r"(?:[a-z-]+ ){0,3}(?:term|concept|process|mechanism|principle|phenomenon|method|technique|theory|strategy|category|system|approach|structure|component|policy|type|effect|classification|practice|model|stage|feature|property|statement|description|example)"
@dataclass(frozen=True)
class Query:
    mode:str
    target:str
    relation:str=""
    polarity:bool=True

def project(question):
    if not isinstance(question,str) or len(question)>1800:return None
    q=clean(question).strip(" :")
    if not q:return None
    m=re.fullmatch(rf"{_WH}(?: (?:statement|assertion|claim|description))? (?:is|are) (true|false|correct|incorrect) (?:about|regarding|concerning|of) (.+)",q)
    if m:return Query("statement",m[2],"",m[1] in ("true","correct"))
    m=re.fullmatch(r"(.+?)[.:;]\s*which of the following statements? (?:is|are) (true|false|correct|incorrect)",q)
    if m and len(m[1].split())<=12:return Query("statement",m[1],"",m[2] in ("true","correct"))
    if re.search(r"\b(?:except|least likely|incorrect|not true|not correct|which.*\bnot\b)\b",q):return None
    forms=(
      rf"{_WH}(?: {_TYPE})? (?:is|are) (?:the |a |an )?({_R}) of (.+)",
      rf"(?:the )?({_R}) of (.+?) (?:is|are)(?: to)?",
      rf"{_WH} (?:best |most accurately )?(?:describes|explains|identifies) (?:the )?({_R}) of (.+)",
      rf"{_WH} (?:is|are) (?:the )?(?:most important |principal )?({_R}) (?:performed by|provided by|served by|associated with) (.+)",
    )
    for f in forms:
        m=re.fullmatch(f,q)
        if m:return Query("relation",m[2],_REL[m[1]])
    m=re.fullmatch(rf"{_WH}(?: {_TYPE})? ({_V}) (.+)",q)
    if m:return Query("inverse",m[2],_REL_VERB[m[1]])
    for f in (
        rf"{_WH}(?: {_TYPE})? (?:is|are|would be) (?:an? |the )?(?:type|member|kind|form|example|subtype|instance|class) of (.+)",
        rf"{_WH}(?: {_TYPE})? (?:belongs|belong) to (?:the )?(?:class|category|group) of (.+)",
    ):
        m=re.fullmatch(f,q)
        if m:return Query("taxonomy",m[1])
    m=re.fullmatch(rf"{_WH}(?: {_TYPE})? (?:is|are) (?:a |an |the )?(?:typical |defining )?(?:characteristic|feature|property) of (.+)",q)
    if m:return Query("characteristic",m[1])
    for f in (
        rf"{_WH}(?: (?:statement|description|definition))? (?:best |most accurately |most closely )?(?:describes|defines|characterizes|explains|identifies|represents) (.+)",
        rf"{_WH}(?: {_TYPE})? (?:is|are|would be) (?:the )?(?:best |most accurate )?(?:definition|description|meaning) (?:of|for) (.+)",
        r"(.+?) (?:is|are) (?:best |most accurately )?(?:defined|described|characterized) as(?: which of the following)?",
        r"(.+?) (?:refers to|means|denotes|is the term for)(?: which of the following)?",
        r"what (?:does|do) (.+?) mean",
        r"how (?:is|are) (.+?) defined",
        r"define (.+)",
    ):
        m=re.fullmatch(f,q)
        if m:return Query("describe",m[1])
    for f in (
        rf"{_WH}(?: {_TYPE})? (?:refers to|represents|is used to describe|is defined as|is characterized by|is illustrated by|is demonstrated by|best describes|describes|defines|explains|involves) (.+)",
        r"what (?:is|would be) (?:the )?(?:term|name|word|concept|process|mechanism|theory) (?:used )?(?:for|to describe|to identify|that describes|that refers to|by which) (.+)",
        r"(.+?)[.;:]\s*(?:this|the (?:above|preceding) (?:scenario|case|example|description)|the scenario|the situation) (?:is (?:an? )?example of|illustrates|demonstrates|exemplifies|represents|is known as) (?:which|what)(?: of the following)?(?: [a-z -]{1,75})?",
        rf"(.+?)[.;:]\s*{_WH}(?: {_TYPE})? (?:best )?(?:describes|explains|fits|applies to|characterizes|represents) (?:this|the) (?:scenario|situation|example|case|description|phenomenon|process)",
        rf"(.+?)[.;:]\s*{_WH}(?: {_TYPE})? (?:is (?:being )?(?:illustrated|described|demonstrated|used|applied|involved|shown)|applies|fits|is this)",
        r"(.+?) (?:is|are) (?:called|known as|referred to as)(?: which of the following| what|\s*_+)?",
        r"(.+?)[.;:]\s*what (?:is|would be) (?:this|the above) (?:called|an example of)",
    ):
        m=re.fullmatch(f,q)
        if m:return Query("diagnose",m[1])
    m=re.fullmatch(r"what (?:is|are) (.+)",q)
    return Query("describe",m[1]) if m else None
