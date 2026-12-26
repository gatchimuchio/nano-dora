# SPDX-License-Identifier: Apache-2.0
"""Finite social-choice rules over complete strict voter rankings.

Election method and tie conventions are explicit. No empirical political
assumptions or identities specific to particular election problems.
"""
import re
from fractions import Fraction
from mmlu_model_support import clean,result

NAME=r"[a-z][a-z0-9_-]{0,23}"

def profile(raw):
    votes={}
    for row in re.split(r"[;,]\s*",raw):
        m=re.fullmatch(rf"\s*(\d{{1,8}})\s*(?:voters?|ballots?)?\s*(?::|prefer|rank)\s*({NAME}(?:\s*>\s*{NAME})+)\s*",row)
        if not m:raise ValueError("unparsed ballot")
        n=int(m[1]);p=tuple(re.split(r"\s*>\s*",m[2]))
        if not n or len(set(p))!=len(p):raise ValueError("invalid ballot")
        votes[p]=votes.get(p,0)+n
    if not 1<=len(votes)<=100:raise ValueError("profile size")
    names=set(next(iter(votes)))
    if not 2<=len(names)<=20 or any(set(p)!=names for p in votes):raise ValueError("not complete rankings")
    return votes,names

def scores(votes,names,rule):
    if rule not in ("plurality","borda","veto"):raise ValueError("unsupported scoring rule")
    result={n:0 for n in names}
    for ranking,weight in votes.items():
        k=len(ranking)
        for i,n in enumerate(ranking):
            result[n]+=weight*({"plurality":int(i==0),"borda":k-1-i,"veto":int(i!=k-1)}[rule])
    return result

def pairwise(votes,a,b):
    if a==b:raise ValueError("same candidate")
    return sum(w for p,w in votes.items() if p.index(a)<p.index(b))

def winner(votes,names,rule):
    total=sum(votes.values())
    if rule=="condorcet":
        hits=[a for a in names if all(2*pairwise(votes,a,b)>total for b in names-{a})]
        return hits[0] if len(hits)==1 else None
    if rule in ("plurality","borda","veto","majority"):
        sc=scores(votes,names,"plurality" if rule=="majority" else rule)
        top=[a for a in names if sc[a]==max(sc.values())]
        if rule=="majority" and 2*max(sc.values())<=total:return None
        return top[0] if len(top)==1 else None
    if rule=="instant runoff":
        remaining=set(names)
        while remaining:
            sc={a:0 for a in remaining}
            for p,w in votes.items():sc[next(a for a in p if a in remaining)]+=w
            high=[a for a in sc if 2*sc[a]>total]
            if len(high)==1:return high[0]
            low=[a for a in sc if sc[a]==min(sc.values())]
            if len(low)!=1:return None
            remaining.remove(low[0])
        return None
    if rule=="two-round runoff":
        sc=scores(votes,names,"plurality")
        winners=[a for a in names if 2*sc[a]>total]
        if len(winners)==1:return winners[0]
        levels=sorted(sc.values(),reverse=True)
        top=[a for a in sc if sc[a]>=levels[1]]
        if len(top)!=2:return None
        a,b=top;h=pairwise(votes,a,b)
        return a if 2*h>total else b if 2*h<total else None
    raise ValueError("unknown method")

METHOD=r"(plurality|borda(?: count)?|condorcet|instant[- ]runoff|two[- ]round runoff|majority|veto)"
def infer(question,choices):
    q=clean(question)
    m=re.fullmatch(r"(?:voter rankings|voting profile|ballot profile|preference profile)\s*:\s*(.+)[.;]\s*(.+)",q)
    if not m:return None
    try:
        votes,names=profile(m[1]);t=m[2];total=sum(votes.values())
        trace="aggregate complete strict rankings by voter multiplicity; apply declared social-choice rule without assuming unresolved tie breaking"
        a=re.fullmatch(rf"(?:which candidate wins (?:under|using)|who wins (?:under|using)|which is the winner under) (?:the )?{METHOD}(?: voting| rule| method)?",t)
        if a:
            rule=a[1].replace("instant-runoff","instant runoff").replace("two round","two-round").removesuffix(" count")
            label=winner(votes,names,rule)
            if label is None:return None
            hits=[i for i,c in enumerate(choices) if clean(c).removeprefix("candidate ")==label]
            return (hits[0],"social_choice_"+rule.replace(" ","_"),trace,label) if len(hits)==1 else None
        a=re.fullmatch(r"which candidate is (?:the )?condorcet winner",t)
        if a:
            label=winner(votes,names,"condorcet")
            if label is None:return None
            hits=[i for i,c in enumerate(choices) if clean(c).removeprefix("candidate ")==label]
            return (hits[0],"social_choice_condorcet",trace,label) if len(hits)==1 else None
        a=re.fullmatch(rf"(?:how many voters prefer|number of voters preferring) ({NAME}) (?:to|over) ({NAME})",t)
        if a and a[1] in names and a[2] in names:return result("social_choice_pairwise",trace,pairwise(votes,a[1],a[2]),choices,units=("voters","ballots"))
        a=re.fullmatch(rf"(?:what is|calculate) (?:the )?(plurality|borda|veto) score (?:of|for) ({NAME})",t)
        if a and a[2] in names:return result("social_choice_score",trace,scores(votes,names,a[1])[a[2]],choices,units=("points","votes"))
        a=re.fullmatch(rf"(?:what is|calculate) (?:the )?first-choice vote share (?:of|for) ({NAME})",t)
        if a and a[1] in names:return result("social_choice_share",trace,Fraction(scores(votes,names,"plurality")[a[1]],total),choices,"rate",approximate=True)
        if t in ("does a condorcet winner exist","is there a condorcet winner"):
            label="yes" if winner(votes,names,"condorcet") else "no"
            hits=[i for i,c in enumerate(choices) if clean(c)==label]
            return (hits[0],"social_choice_exists",trace,label) if len(hits)==1 else None
    except (ValueError,OverflowError,ZeroDivisionError,KeyError):return None
