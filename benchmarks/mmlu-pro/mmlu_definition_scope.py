# SPDX-License-Identifier: Apache-2.0
"""Compare explicit definitions by their extensions under finite feature worlds."""
from itertools import product
import re
from mmlu_condition_entailment import parse,atoms,truth
from mmlu_model_support import clean
def _definition(s):
    s=clean(s)
    m=re.fullmatch(r"(.+?) if and only if (.+)",s)
    if not m:return None
    head=parse(m[1]);body=parse(m[2])
    if head[0]!="atom":return None
    return head,body
def _worlds(trees):
    names=sorted(set().union(*(atoms(t) for t in trees)))
    if not 1<=len(names)<=12:raise ValueError("feature model budget")
    return tuple(dict(zip(names,p)) for p in product((False,True),repeat=len(names)))
def _ext(tree,worlds):return frozenset(i for i,w in enumerate(worlds) if truth(tree,w))
def _rel(ref,cand):
    if ref==cand:return "equivalent"
    if ref<cand:return "too broad"
    if cand<ref:return "too narrow"
    if not ref&cand:return "disjoint"
    return "overlaps without inclusion"
def infer(question,choices):
    try:
        q=clean(question)
        m=re.fullmatch(r"(?:reference definition|correct definition|intended definition)\s*:\s*(.+?)[.;]\s*which (?:of the following )?(?:proposed |alternative |candidate )?definition (?:is )?(too broad|too narrow|equivalent(?: to the reference)?|circular|neither too broad nor too narrow|both too broad and too narrow)",q)
        if m:
            ref=_definition(m[1])
            cand=[_definition(c) for c in choices]
            if ref is None or any(c is None or c[0]!=ref[0] for c in cand):return None
            if ref[0][1] in atoms(ref[1]):return None
            mode=m[2]
            if mode.startswith("equivalent") or mode=="neither too broad nor too narrow":mode="equivalent"
            worlds=_worlds((ref[1],*(c[1] for c in cand)));r=_ext(ref[1],worlds)
            if not r:return None
            hits=[]
            for i,(head,body) in enumerate(cand):
                circular=head[1] in atoms(body)
                if mode=="circular":valid=circular
                elif circular:valid=False
                else:
                    extension=_ext(body,worlds);rel=_rel(r,extension)
                    valid=(bool(extension-r) and bool(r-extension)) if mode=="both too broad and too narrow" else rel==mode
                if valid:hits.append(i)
            if len(hits)!=1:return None
            j=hits[0]
            return j,"definition_scope_"+mode.replace(" ","_"),"compare full extensions of reference and proposed necessary/sufficient feature conditions; preserve category identity",repr(cand[j][1])
        m=re.fullmatch(r"definition of ([a-z][a-z0-9-]*)\s*:\s*(.+?)[.;]\s*definition of ([a-z][a-z0-9-]*)\s*:\s*(.+?)[.;]\s*which (?:set )?relationship (?:holds|applies) between \1 and \3",q)
        if m:
            a,b=m[1],m[3];x,y=parse(m[2]),parse(m[4]);ws=_worlds((x,y));u,v=_ext(x,ws),_ext(y,ws)
            if not u or not v or a==b:return None
            if u==v:label=f"{a} and {b} are equal"
            elif u<v:label=f"{a} is a proper subset of {b}"
            elif v<u:label=f"{b} is a proper subset of {a}"
            elif not u&v:label=f"{a} and {b} are disjoint"
            else:label=f"{a} and {b} overlap but neither contains the other"
            hits=[i for i,c in enumerate(choices) if clean(c)==label]
            return (hits[0],"definition_class_relation","compare the extensions of explicit feature definitions over all shared feature worlds",label) if len(hits)==1 else None
        m=re.fullmatch(r"(?:classification definitions|category definitions)\s*:\s*(.+)[.;]\s*(?:case facts|feature facts)\s*:\s*(.+)[.;]\s*which category must (?:the case|the object|the individual) belong to",q)
        if m:
            definitions={}
            for part in re.split(r"[.;]\s*",m[1]):
                d=re.fullmatch(r"([a-z][a-z0-9-]*)\s*(?:if and only if|:)\s*(.+)",part)
                if d is None or d[1] in definitions:return None
                definitions[d[1]]=parse(d[2])
            facts=[parse(x) for x in re.split(r"[.;]\s*",m[2])]
            ws=tuple(w for w in _worlds((*facts,*definitions.values())) if all(truth(f,w) for f in facts))
            if not ws:return None
            certain=[name for name,tree in definitions.items() if all(truth(tree,w) for w in ws)]
            if len(certain)!=1:return None
            hits=[i for i,c in enumerate(choices) if clean(c)==certain[0]]
            return (hits[0],"definition_feature_classification","only one declared class contains every possible feature world consistent with the case facts",certain[0]) if len(hits)==1 else None
    except (ValueError,KeyError,OverflowError):return None
    return None
