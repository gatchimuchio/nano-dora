# SPDX-License-Identifier: Apache-2.0
"""Closed quantitative models: classification, reliability, cache and IPv4.

The request is lowered before alternatives are inspected. Fractions are exact;
no nearest-answer guessing, implicit probability independence, or ambiguous
network endpoint conventions. This is a bounded language adapter to reusable
models, not a collection of answers.
"""
from fractions import Fraction
from functools import reduce
from ipaddress import IPv4Network
from operator import mul
import re

_N = r"(?:\d{1,10}(?:\.\d{1,9})?|\.\d{1,9})(?:/\d{1,10})?"
_P = rf"{_N}\s*%?"
_METRICS = {
    "precision": "precision", "positive predictive value": "precision",
    "recall": "recall", "sensitivity": "recall", "true positive rate": "recall",
    "specificity": "specificity", "true negative rate": "specificity",
    "false positive rate": "fpr", "false negative rate": "fnr",
    "negative predictive value": "npv", "accuracy": "accuracy",
    "f1": "f1", "f1 score": "f1", "f1-score": "f1",
    "balanced accuracy": "balanced",
}
_COUNT_NAMES = {
    "tp": "tp", "true positive": "tp", "true positives": "tp",
    "tn": "tn", "true negative": "tn", "true negatives": "tn",
    "fp": "fp", "false positive": "fp", "false positives": "fp",
    "fn": "fn", "false negative": "fn", "false negatives": "fn",
}
_ASK = r"(?:what is|calculate|compute|find|determine) (?:the )?"


def _prob(s):
    s = s.strip()
    v = Fraction(s[:-1].strip())/100 if s.endswith("%") else Fraction(s)
    if not 0 <= v <= 1:
        raise ValueError("probability outside [0,1]")
    return v


def classification_metrics(tp, fp, tn, fn, metric):
    if any(type(n) is not int or not 0 <= n <= 10**10 for n in (tp, fp, tn, fn)):
        raise ValueError("invalid count")
    functions = {
        "precision": lambda: Fraction(tp, tp+fp),
        "recall": lambda: Fraction(tp, tp+fn),
        "specificity": lambda: Fraction(tn, tn+fp),
        "fpr": lambda: Fraction(fp, fp+tn),
        "fnr": lambda: Fraction(fn, fn+tp),
        "npv": lambda: Fraction(tn, tn+fn),
        "accuracy": lambda: Fraction(tp+tn, tp+fp+tn+fn),
        "f1": lambda: Fraction(2*tp, 2*tp+fp+fn),
        "balanced": lambda: (Fraction(tp,tp+fn)+Fraction(tn,tn+fp))/2,
    }
    return functions[metric]()


def system_reliability(probabilities, topology):
    ps=tuple(map(Fraction,probabilities))
    if not 1 <= len(ps) <= 32 or any(not 0 <= p <= 1 for p in ps):
        raise ValueError("invalid component reliability")
    if topology == "series":
        return reduce(mul,ps,Fraction(1))
    if topology == "parallel":
        return 1-reduce(mul,(1-p for p in ps),Fraction(1))
    raise ValueError("topology unspecified")


def steady_availability(mttf, mttr):
    a,b = Fraction(mttf),Fraction(mttr)
    if a <= 0 or b < 0:
        raise ValueError("invalid time")
    return a/(a+b)


def memory_access_time(hit_rate, hit_time, miss_time, additional):
    h,t,m = map(Fraction,(hit_rate,hit_time,miss_time))
    if not 0 <= h <= 1 or t < 0 or m < 0:
        raise ValueError("invalid cache parameters")
    # For an additional penalty the hit lookup is paid even on miss.
    return t+(1-h)*m if additional else h*t+(1-h)*m


def _lower(q):
    q = " ".join(q.lower().replace("−","-").split()).rstrip("?. ")
    # A closed list of exactly four uniquely labelled confusion counts.
    ms = "|".join(sorted(_METRICS,key=len,reverse=True))
    nm = "|".join(sorted(_COUNT_NAMES,key=len,reverse=True))
    m = re.fullmatch(rf"(?:a |the )?(?:classifier|classification model|confusion matrix|binary classifier)(?: has| gives| reports|:)?\s*(.+?)[.;]\s*{_ASK}({ms})",q)
    if m:
        parts = re.split(r"\s*(?:,|;|\band\b)\s*",m[1])
        parts = [p for p in parts if p]
        counts = {}
        for p in parts:
            n = re.fullmatch(rf"({nm})\s*[:=]\s*(\d{{1,10}})",p)
            if n:
                name,num=n[1],n[2]
            else:
                n = re.fullmatch(rf"(\d{{1,10}})\s+({nm})",p)
                if not n:
                    return None
                name,num=n[2],n[1]
            role=_COUNT_NAMES[name]
            if role in counts:
                return None
            counts[role]=int(num)
        if set(counts)!={"tp","fp","tn","fn"}:
            return None
        metric=_METRICS[m[2]]
        v=classification_metrics(**counts,metric=metric)
        return "classifier_"+metric, f"{metric} over TP={counts['tp']}, FP={counts['fp']}, TN={counts['tn']}, FN={counts['fn']}",v,"probability"
    # Probability independence and topology must be explicitly stated.
    m = re.fullmatch(rf"(?:a |the )?system consists of independent components (?:connected|arranged) in (series|parallel) with reliabilities\s*[:=]?\s*({_P}(?:\s*,\s*{_P})+)[.;]\s*{_ASK}(?:system |overall )?reliability",q)
    if m:
        ps=tuple(_prob(x) for x in m[2].split(","))
        v=system_reliability(ps,m[1])
        return "independent_"+m[1],f"{m[1]}: {ps}",v,"probability"
    m = re.fullmatch(rf"(?:a |the )?(?:repairable )?system has (?:mean time to failure|mttf)\s*(?:of|=|:)\s*({_N})\s*(hours?|minutes?|days?|seconds?)\s*(?:,|and)\s*(?:mean time to repair|mttr)\s*(?:of|=|:)\s*({_N})\s*(hours?|minutes?|days?|seconds?)[.;]\s*{_ASK}(?:steady[- ]state )?availability",q)
    if m:
        units={"second":1,"minute":60,"hour":3600,"day":86400}
        a=Fraction(m[1])*units[m[2].rstrip("s")]
        b=Fraction(m[3])*units[m[4].rstrip("s")]
        return "renewal_availability",f"MTTF={a}s; MTTR={b}s; MTTF/(MTTF+MTTR)",steady_availability(a,b),"probability"
    m = re.fullmatch(rf"(?:a |the )?cache has (?:a )?hit rate\s*(?:of|=|:)\s*({_P})\s*,\s*(?:a )?hit time\s*(?:of|=|:)\s*({_N})\s*(ns|us|ms|s)\s*(?:,\s*(?:and\s+)?|and\s+)(an? )?(additional miss penalty|total miss time)\s*(?:of|=|:)\s*({_N})\s*(ns|us|ms|s)[.;]\s*{_ASK}(?:average|effective) (?:memory )?access time(?: in (ns|us|ms|s))?",q)
    if m:
        u={"ns":Fraction(1,10**9),"us":Fraction(1,10**6),"ms":Fraction(1,1000),"s":Fraction(1)}
        h,t,p=_prob(m[1]),Fraction(m[2])*u[m[3]],Fraction(m[6])*u[m[7]]
        dst=m[8] or m[3]
        v=memory_access_time(h,t,p,m[5]=="additional miss penalty")/u[dst]
        return "cache_weighted_latency",f"hit={h}; hit_time={t}s; {m[5]}={p}s",v,dst
    m = re.fullmatch(rf"{_ASK}(?:number of )?(usable host addresses|usable hosts|total addresses|network address|broadcast address) (?:in|of|for) (?:the )?(?:ipv4 )?(?:subnet |network )?(\d{{1,3}}(?:\.\d{{1,3}}){{3}}/\d{{1,2}})",q)
    if not m:
        m = re.fullmatch(r"(?:how many )?(usable host addresses|usable hosts|total addresses) (?:are (?:there )?)?in (?:the )?(?:ipv4 )?(?:subnet |network )?(\d{1,3}(?:\.\d{1,3}){3}/\d{1,2})",q)
    if m:
        net=IPv4Network(m[2],strict=False)
        if m[1].startswith("usable"):
            if net.prefixlen>30:
                return None   # /31 and /32 usable semantics require a link convention.
            v=Fraction(net.num_addresses-2)
        elif m[1]=="total addresses":
            v=Fraction(net.num_addresses)
        else:
            v=str(net.network_address if m[1]=="network address" else net.broadcast_address)
            return "ipv4_"+m[1].replace(" ","_"),f"{m[2]} & /{net.prefixlen} mask = {net}",v,"ipv4"
        return "ipv4_"+m[1].replace(" ","_"),f"{net}: 2^(32-{net.prefixlen})"+(" - 2" if m[1].startswith("usable") else ""),v,"count"


def _match(value, unit, choices):
    hits=[]
    for i, c in enumerate(choices):
        c=c.strip().lower().replace("μs","us").replace("µs","us")
        if unit=="ipv4":
            if not re.fullmatch(r"\d{1,3}(?:\.\d{1,3}){3}",c):
                return None
            equal=c==value
        else:
            m=re.fullmatch(rf"({_N})\s*(%|ns|us|ms|s|hosts?|addresses)?",c)
            if not m:
                return None
            n,u=Fraction(m[1]),m[2]
            if unit=="probability":
                if u not in (None,"%"):
                    return None
                equal=(n/100 if u=="%" else n)==value
            elif unit=="count":
                if u not in (None,"host","hosts","addresses"):
                    return None
                equal=n==value
            else:
                # Preserve explicitly requested output unit; support equivalent unit choices.
                scale={"ns":Fraction(1,10**9),"us":Fraction(1,10**6),"ms":Fraction(1,1000),"s":Fraction(1)}
                if u is not None and u not in scale:
                    return None
                equal=n*scale[u or unit]==value*scale[unit]
        if equal:
            hits.append(i)
    return hits[0] if len(hits)==1 else None


def infer(question, choices):
    if len(question)>1500 or not 2<=len(choices)<=26:
        return None
    try:
        task=_lower(question)
        if task:
            rule,expr,value,unit=task
            index=_match(value,unit,choices)
            if index is not None:
                return index,"system_"+rule,expr,f"{value} {unit}"
    except (ValueError,ZeroDivisionError,KeyError,OverflowError):
        return None
