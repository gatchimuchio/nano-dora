# SPDX-License-Identifier: Apache-2.0
"""Directional natural-language role queries over independently declared facts."""
import re
from mmlu_r37n_kb import kb, term
from mmlu_model_support import clean

# Do not conflate cause, origin, location, source, or role.
ROLES={
 "primary function":"function","main function":"function","function":"function","responsibility":"function","purpose":"function","role":"function",
 "site of action":"location","site":"location","location":"location","place":"location","product":"product","output":"product","end product":"product",
 "input":"input","substrate":"input","raw material":"input","component":"component","constituent":"component","cause":"cause","effect":"effect","consequence":"effect",
 "unit of measurement":"unit","unit":"unit","carrier":"carrier","target":"target","source":"source","origin":"origin","opposite":"opposite",
 "creator":"creator","author":"creator","composer":"creator","artist":"creator","writer":"creator","architect":"creator","sculptor":"creator",
 "capital city":"capital","capital":"capital","language family":"family","family":"family","language":"language","genre":"genre","era":"era","period":"era",
 "year":"year","founder":"founder","headquarters":"seat","headquarter city":"seat","seat":"seat","field":"domain","domain":"domain","religious tradition":"domain",
 "starting year":"start_year","ending year":"end_year","receptor":"receptor","inhibitor":"inhibitor","activator":"activator","stimulus":"stimulus",
 "innervation":"innervation","blood supply":"supply","precursor":"precursor","mechanism":"mechanism","feature":"feature",
}
VERBS={
 "produces":"product","generates":"product","secretes":"product","synthesizes":"product","yields":"product","requires":"input","uses":"input","consumes":"input",
 "is situated in":"location","is located in":"location","is found in":"location","takes place in":"location","occurs in":"location","took place in":"location","contains":"component","consists of":"component","is composed of":"component",
 "serves to":"function","is used to":"function","is used for":"function","is responsible for":"function","performs the function of":"function",
 "causes":"effect","results in":"effect","leads to":"effect","is caused by":"cause","arises from":"cause","is measured in":"unit","is transported by":"carrier","targets":"target","acts on":"target",
 "originates in":"origin","originated in":"origin","originates from":"origin","has the capital":"capital","was written by":"creator","was composed by":"creator","was painted by":"creator","was authored by":"creator","was designed by":"creator",
 "was founded by":"founder","is headquartered in":"seat","is seated in":"seat","is inhibited by":"inhibitor","is activated by":"activator","binds to":"receptor","is stimulated by":"stimulus","is innervated by":"innervation",
 "is supplied by":"supply","is derived from":"precursor",
}
PASSIVE={"produced":"product","generated":"product","secreted":"product","synthesized":"product","consumed":"input","used":"input","required":"input","written":"creator","composed":"creator","painted":"creator","designed":"creator","founded":"founder"}
def alt(d):return "|".join(map(re.escape,sorted(d,key=len,reverse=True)))
R,V,P=map(alt,(ROLES,VERBS,PASSIVE))
WH=r"(?:which(?: one)?(?: of (?:the following|these))?|what)"
KIND=r"(?:[a-z-]+ ){0,3}(?:term|concept|entity|object|item|process|mechanism|structure|organ|enzyme|substance|factor|compound|protein|cell|component|method|system|phenomenon|event|country|city|writer|author|book|work|artist|theory|institution|organization|feature|statement|description|document|device|material|property|metal|element|language|tradition|principle|unit|person|scientist|school|discipline|practice|procedure)"
BLOCK=r"\b(?:not|never|except|least|incorrect|false|instead|unless|might|could have|would have|rather than)\b"

def outcome(g,choices,vals,law,trace):
    i=g.select(choices,vals)
    return None if i is None else (i,law,trace,term(choices[i]))

def infer(q,choices):
    q=clean(q).strip(" :")
    if len(q)>700 or re.search(BLOCK,q):return None
    g=kb()
    # Possessive and inverted role requests, including cloze completions.
    for p in (rf"{WH}(?: {KIND})? (?:is|are|was|were) (?:the )?({R}) (?:of|for) (.+)",
              rf"{WH} (?:is|are|was|were) (.+?)'s ({R})"):
        # The possessive pattern reverses captures.
        m=re.fullmatch(p,q)
        if m:
            role,subject=(m[2],m[1]) if "'s" in p else (m[1],m[2]);r=ROLES[role];n=g.known(subject)
            if n and (vs:=g.values(n,r)):return outcome(g,choices,vs,"r37_role_forward",f"{n} --{r}--> {vs}")
    m=re.fullmatch(rf"(?:the )?({R}) of (.+?) (?:is|are|was|were)(?: (?:which of the following|what|to|___))?",q)
    if m:
        r,n=ROLES[m[1]],g.known(m[2])
        if n and (vs:=g.values(n,r)):return outcome(g,choices,vs,"r37_role_completion",f"{n} --{r}--> {vs}")
    # 'X is produced by which ...' is the inverse of 'which produces X'.
    m=re.fullmatch(rf"(.+?) (?:is|are|was|were) ({P}) by {WH}(?: {KIND})?",q)
    if m:
        r=PASSIVE[m[2]];vs=g.values(m[1],r) if r in {"creator","founder"} else g.subjects(r,m[1]);return outcome(g,choices,vs,"r37_role_passive_inverse",f"{m[1]} via {r}: {vs}")
    m=re.fullmatch(rf"{WH}(?: {KIND})? (?:is|are|was|were) ({P}) by (.+)",q)
    if m:
        r=PASSIVE[m[1]];n=g.known(m[2]);vs=g.subjects(r,m[2]) if r in {"creator","founder"} else g.values(n,r) if n else ()
        return outcome(g,choices,vs,"r37_role_passive_forward",f"{n} --{r}--> {vs}")
    m=re.fullmatch(rf"{WH}(?: {KIND})? ({V}) (.+)",q)
    if m:
        r=VERBS[m[1]];vs=g.subjects(r,m[2]);return outcome(g,choices,vs,"r37_role_inverse",f"{r} -> {m[2]} from {vs}")
    m=re.fullmatch(rf"(?:who|what|which(?: {KIND})?) (?:is|was) responsible for (?:creating|writing|composing|painting|designing) (.+)",q)
    if m:
        n=g.known(m[1]);vs=g.values(n,"creator") if n else ()
        return outcome(g,choices,vs,"r37_creator_role",f"{n} --creator--> {vs}")
    return None
