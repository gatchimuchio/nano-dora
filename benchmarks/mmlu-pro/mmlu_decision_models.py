# SPDX-License-Identifier: Apache-2.0
"""Finite decision matrices and value-of-information identities."""
from fractions import Fraction as F
from mmlu_model_support import clean,seq,NUM,result,ASK
from mmlu_record_model import parse,require,nonnegative,rates,output
import re
MATRIX=r"\[\s*\[[^\[\]]+\](?:\s*,\s*\[[^\[\]]+\])*\s*\]"
STATES=r"\[[^\[\]]+\]"
CRITERIA={"maximin","maximax","minimax regret","expected monetary value","expected value","expected payoff","expected regret","expected opportunity loss","expected value of perfect information","evpi"}
def _matrix(s):
    rows=tuple(seq(r) for r in re.findall(STATES,s))
    if not 2<=len(rows)<=30 or not 2<=len(rows[0])<=30 or len({len(x) for x in rows})!=1:raise ValueError("invalid finite matrix")
    return rows
def _labels(s,n):
    labels=tuple(x.strip() for x in s[1:-1].split(","))
    if len(labels)!=n or len(set(labels))!=n or any(not re.fullmatch(r"[a-z][a-z0-9 -]{0,49}",x) for x in labels):raise ValueError("invalid labels")
    return labels
def _scores(rows,criterion,probabilities=None):
    cols=tuple(max(c) for c in zip(*rows))
    regret=tuple(tuple(c-x for x,c in zip(row,cols)) for row in rows)
    if criterion=="maximin":return tuple(min(r) for r in rows),True
    if criterion=="maximax":return tuple(max(r) for r in rows),True
    if criterion=="minimax regret":return tuple(max(r) for r in regret),False
    if probabilities is None or len(probabilities)!=len(cols):raise ValueError("missing state probabilities")
    rates(*probabilities)
    if sum(probabilities)!=1:raise ValueError("not a probability distribution")
    def expect(x):return sum(v*p for v,p in zip(x,probabilities))
    if criterion in ("expected monetary value","expected value","expected payoff"):return tuple(expect(r) for r in rows),True
    if criterion in ("expected regret","expected opportunity loss"):return tuple(expect(r) for r in regret),False
    if criterion in ("expected value of perfect information","evpi"):return expect(cols)-max(expect(r) for r in rows),None
    raise ValueError("unsupported criterion")
def _unique_label(v,choices):
    hit=[i for i,c in enumerate(choices) if clean(c)==v]
    return hit[0] if len(hit)==1 else None
BAYES_FIELDS={
 "prior_probability":(("prior","prior event probability","prior disease probability"),"rate"),
 "positive_if_event":(("likelihood of positive given event","sensitivity","probability of positive given event"),"rate"),
 "positive_if_nonevent":(("likelihood of positive given no event","false positive rate","probability of positive given no event"),"rate"),
 "specificity":((),"rate"),
}
def infer(question,choices):
    try:
        q=clean(question)
        # Only an explicitly named payoff table with row-ordered action labels is used.
        m=re.fullmatch(rf"(?:a decision maker has |decision model: )?(?:payoff matrix|payoffs)\s*(?:=|:)\s*({MATRIX})\s*[;,]\s*(?:actions|alternatives|row labels)\s*(?:=|:)\s*({STATES})(?:\s*[;,]\s*(?:state probabilities|probabilities)\s*(?:=|:)\s*({STATES}))?\s*[;.]\s*(?:{ASK})(.+)",q)
        if m:
            rows=_matrix(m[1]);labels=_labels(m[2],len(rows));p=seq(m[3]) if m[3] else None
            t=m[4]
            t=t.removeprefix("best action under ").removeprefix("optimal action under ").removeprefix("action under ")
            action=m[4]!=t
            qualifier=t.split(" ",1)[0]
            best=qualifier in ("best","optimal","minimum","maximum")
            if best:t=t.split(" ",1)[1]
            if t not in CRITERIA:return None
            scores,maximize=_scores(rows,t,p)
            trace="derive row minima/maxima, statewise regret or probability-weighted utility on the given finite matrix"
            if maximize is None:
                if action:return None
                return output("decision","evpi",trace,scores,choices,"cash")
            if qualifier=="minimum" and maximize or qualifier=="maximum" and not maximize:return None
            val=(max if maximize else min)(scores)
            if action:
                inds=[i for i,x in enumerate(scores) if x==val]
                if len(inds)!=1:return None
                v=labels[inds[0]];j=_unique_label(v,choices)
                return None if j is None else (j,"decision_"+t.replace(" ","_"),trace,v)
            if not best:return None
            return output("decision",t.replace(" ","_"),trace,val,choices,"cash")
        p=parse(question,BAYES_FIELDS)
        if p:
            d,t=p
            if t not in ("posterior probability of event given positive","posterior probability of disease given positive","posterior probability of event given negative","probability of a true event given positive"):return None
            if "specificity" in d:
                prior,se,sp=require(d,"prior_probability","positive_if_event","specificity");fp=1-sp
            else:prior,se,fp=require(d,"prior_probability","positive_if_event","positive_if_nonevent")
            rates(prior,se,fp)
            if t.endswith("negative"):se=1-se;fp=1-fp
            return output("decision","bayes_posterior","Bayes normalization of joint likelihood-weighted priors",prior*se/(prior*se+(1-prior)*fp),choices,"rate")
    except (ValueError,ZeroDivisionError,OverflowError):return None
    return None
