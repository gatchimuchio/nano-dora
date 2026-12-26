# SPDX-License-Identifier: Apache-2.0
"""Evaluate enumerated propositions and bind exact subsets."""
import re
from mmlu_model_support import clean
from mmlu_r31n_kb import kb
from mmlu_r31n_claim_support import evaluate
LABELS=("i","ii","iii","iv","v","vi","vii","viii")
_L="|".join(reversed(LABELS))
def subset(text,labels):
    t=clean(text).strip(" ()")
    if t in ("all","all statements","all of the above","all of these"):return frozenset(labels)
    if t in ("none","none of the above","none of these","none of the statements"):return frozenset()
    t=re.sub(r"^(?:statements? |claims? )","",t);t=re.sub(r"\s+only$","",t)
    xs=tuple(x.strip(" ()") for x in re.split(r"\s*,\s*(?:and\s+)?|\s+and\s+",t))
    return frozenset(xs) if len(xs)==len(set(xs)) and set(xs)<=set(labels) else None
def read_claims(raw):
    ms=list(re.finditer(rf"(?<![\w])(?P<lab>{_L})[.):]\s+",raw))
    if not 2<=len(ms)<=8 or tuple(m["lab"] for m in ms)!=LABELS[:len(ms)]:return None
    prefix=raw[:ms[0].start()].strip(" ;:.")
    rows=tuple((m["lab"],raw[m.end():ms[i+1].start() if i+1<len(ms) else len(raw)].strip(" ;:.")) for i,m in enumerate(ms))
    if any(not s for _,s in rows):return None
    return prefix,rows
def infer(q,choices):
    q=clean(q)
    m=re.fullmatch(r"(.+?)[.;]\s*(?:which(?: of the following)?(?: (?:statements|claims|assertions|propositions|combination of statements))? (?:is|are) (true|false|correct|incorrect|accurate)|which statements? (?:is|are) (not true|not correct))",q)
    if not m:return None
    want=(m[2] or m[3]) in ("true","correct","accurate")
    data=read_claims(m[1])
    if not data:return None
    prefix,rows=data;topic=None;g=kb()
    if prefix:
        t=re.fullmatch(r"(?:consider|read|assess|evaluate) (?:the following )?(?:statements|claims|assertions|propositions)(?: (?:about|regarding|concerning) (.+))?",prefix)
        if not t:return None
        if t[1]:
            topic=g.known(t[1])
            if not topic:return None
    results=tuple((k,evaluate(s,topic,g)) for k,s in rows)
    if any(v is None for _,v in results):return None
    needed=frozenset(k for k,v in results if v[0]==want);ls=tuple(k for k,_ in rows)
    sets=[subset(c,ls) for c in choices]
    if None in sets:return None
    hits=[i for i,s in enumerate(sets) if s==needed]
    if len(hits)==1:return hits[0],"r31_enumerated_claim_truth",repr(results),",".join(sorted(needed))
    return None
