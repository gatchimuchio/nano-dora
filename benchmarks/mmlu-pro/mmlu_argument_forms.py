# SPDX-License-Identifier: Apache-2.0
"""Classify actual premise/conclusion structures, verified by model semantics."""
import re
from mmlu_condition_entailment import parse,atoms,truth,models
from mmlu_quantified_reasoning import _parse as quant_parse,_sat,NEG
from mmlu_model_support import clean
def _neg(t):return t[1] if t[0]=="not" else ("not",t)
def _canonical(t):
    if t[0]=="atom":return t
    if t[0]=="not":return _neg(_canonical(t[1]))
    a,b=map(_canonical,t[1:])
    if t[0] in ("and","or","iff"):a,b=sorted((a,b),key=repr)
    return t[0],a,b
def _propositional_form(p,c,valid):
    labels=set()
    c=_canonical(c);p=tuple(map(_canonical,p))
    if len(p)==2:
        for t,f in (p,p[::-1]):
            if t[0]=="implies":
                a,b=t[1:]
                if valid and f==a and c==b:labels.add("modus ponens")
                if valid and f==_neg(b) and c==_neg(a):labels.add("modus tollens")
                if not valid and f==b and c==a:labels.add("affirming the consequent")
                if not valid and f==_neg(a) and c==_neg(b):labels.add("denying the antecedent")
                if valid and f[0]=="implies" and b==f[1] and c==("implies",a,f[2]):labels.add("hypothetical syllogism")
            if valid and t[0]=="or":
                a,b=t[1:]
                if (f==_neg(a) and c==b) or (f==_neg(b) and c==a):labels.add("disjunctive syllogism")
        if valid and c==_canonical(("and",*p)):labels.add("conjunction")
    if len(p)==1 and valid:
        t=p[0]
        if t[0]=="and" and c in t[1:]:labels.add("simplification")
        if c[0]=="or" and t in c[1:]:labels.add("addition")
        if t[0]=="implies" and c==("implies",_neg(t[2]),_neg(t[1])):labels.add("contraposition")
        if t[0]=="not" and t[1][0] in ("and","or"):
            op,a,b=t[1]
            if c==_canonical(("or" if op=="and" else "and",_neg(a),_neg(b))):labels.add("de morgan's law")
    if len(p)==1 and not valid and p[0][0]=="implies" and c[0]=="implies":
        _,a,b=p[0]
        if c==("implies",b,a):labels.add("illicit converse")
        if c==("implies",_neg(a),_neg(b)):labels.add("illicit inverse")
    if len(p)==3 and valid:
        conditionals=[t for t in p if t[0]=="implies"];disjunctions=[t for t in p if t[0]=="or"]
        if len(conditionals)==2 and len(disjunctions)==1:
            _,a,b=conditionals[0];_,d,e=conditionals[1];s=disjunctions[0]
            if s==_canonical(("or",a,d)) and c==_canonical(("or",b,e)):labels.add("constructive dilemma")
            if s==_canonical(("or",_neg(b),_neg(e))) and c==_canonical(("or",_neg(a),_neg(d))):labels.add("destructive dilemma")
    return next(iter(labels)) if len(labels)==1 else None
def _quantified_form(p,c,valid):
    if len(p)!=1:return None
    k,a,b=p[0];q,x,y=c
    if not valid:
        if k=="all" and q=="all" and (x,y)==(b,a):return "illicit conversion"
        if k=="some_not" and q=="some_not" and (x,y)==(b,a):return "illicit conversion"
        if k in ("all","no") and q in ("some","some_not") and {x,y}<={a,b}:
            # The existential import must actually repair the inference;
            # a conclusion contradicting the universal is a different error.
            if any(_sat((*p,("some",z,z))) and not _sat((*p,("some",z,z),(NEG[q],x,y))) for z in (a,b)):
                return "existential fallacy"
    if valid and k==q and k in ("no","some") and (x,y)==(b,a):return "conversion"
    return None
ALIASES={"affirming consequent":"affirming the consequent","denying antecedent":"denying the antecedent","modus ponendo ponens":"modus ponens","modus tollendo tollens":"modus tollens","fallacy of affirming the consequent":"affirming the consequent","fallacy of denying the antecedent":"denying the antecedent","illicit conversion of a universal affirmative":"illicit conversion","disjunctive argument":"disjunctive syllogism"}
def infer(question,choices):
    try:
        q=clean(question)
        m=re.fullmatch(r"(.+)[.;]\s*(?:conclusion\s*:\s*|therefore,?\s+|hence,?\s+)(.+)[.;]\s*(is (?:this|the) argument (?:deductively )?valid|which (?:inference form|argument form|rule of inference|formal fallacy|fallacy|logical form) (?:is (?:used|illustrated|committed)|does this argument (?:use|illustrate|commit)|occurs))",q)
        if not m:return None
        premises,conclusion,target=m.groups()
        premises=re.sub(r"^(?:argument|premises|given premises)\s*:\s*","",premises)
        source=re.split(r"[.;]\s*",premises)
        if not 1<=len(source)<=12:return None
        # Quantified statements take their finite-model meaning, not the
        # propositional interpretation of a whole universal as opaque.
        quantified=tuple(quant_parse(x) for x in source);cq=quant_parse(conclusion)
        if cq is not None and all(x is not None for x in quantified):
            if not _sat(quantified):return None
            k,a,b=cq;valid=not _sat((*quantified,(NEG[k],a,b)))
            label=_quantified_form(quantified,cq,valid);trace="test finite unary predicate-type models with existential witness constraints"
        else:
            if any(x is not None for x in (*quantified,cq)):return None
            p=tuple(parse(x) for x in source);c=parse(conclusion)
            n=set().union(*(atoms(t) for t in (*p,c)));ws=models(p,n)
            if not ws:return None
            valid=all(truth(c,w) for w in ws)
            label=_propositional_form(p,c,valid);trace=f"{len(ws)} premise-true worlds; test conclusion and verify inference form structurally"
        if target.startswith("is "):
            wanted={"yes","valid","deductively valid"} if valid else {"no","invalid","deductively invalid"}
            hits=[i for i,c in enumerate(choices) if clean(c) in wanted]
            if len(hits)!=1:return None
            return hits[0],"argument_deductive_validity",trace,"valid" if valid else "invalid"
        if not label or ("fallacy" in target and valid) or ("rule of inference" in target and not valid):return None
        hits=[i for i,c in enumerate(choices) if ALIASES.get(clean(c),clean(c))==label]
        return (hits[0],"argument_form",trace,label) if len(hits)==1 else None
    except (ValueError,KeyError,OverflowError):return None
