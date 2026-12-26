# SPDX-License-Identifier: Apache-2.0
"""Exact half-open interval algebra and concurrency for named time spans."""
from collections import defaultdict
from fractions import Fraction as F
import re
from mmlu_model_support import clean,NUM,number,result

_NAME=r"[a-z][a-z0-9-]{0,24}"
def relation(a,b):
    x,y=a;u,v=b
    if y<u:return "before"
    if y==u:return "meets"
    if x>v:return "after"
    if x==v:return "met by"
    if x==u and y==v:return "equals"
    if x==u:return "starts" if y<v else "started by"
    if y==v:return "finishes" if x>u else "finished by"
    if x<u<y<v:return "overlaps"
    if u<x<v<y:return "overlapped by"
    if u<x<y<v:return "during"
    if x<u<v<y:return "contains"
    raise ValueError("invalid relation")
def infer(question,choices):
    try:
        q=clean(question)
        m=re.fullmatch(r"(?:(?:half-open )?intervals|time intervals|schedule of half-open intervals):\s*(.+)\.\s*(.+)",q)
        if not m:return None
        data,target=m.groups();intervals={}
        for part in data.split(";"):
            v=re.fullmatch(rf"\s*({_NAME})\s*=\s*\[\s*({NUM})\s*,\s*({NUM})\s*\)\s*",part)
            if not v:return None
            a,x,y=v[1],number(v[2]),number(v[3])
            if a in intervals or x>=y:return None
            intervals[a]=(x,y)
        if not 2<=len(intervals)<=60:return None
        m=re.fullmatch(rf"(?:what is (?:the )?(?:allen )?(?:interval )?relation (?:of|from)|find (?:the )?relation of) ({_NAME}) to ({_NAME})",target)
        if m and m[1] in intervals and m[2] in intervals:
            r=relation(intervals[m[1]],intervals[m[2]])
            hits=[i for i,c in enumerate(choices) if clean(c)==r]
            return (hits[0],"interval_relation",str((intervals[m[1]],intervals[m[2]])),r) if len(hits)==1 else None
        m=re.fullmatch(rf"(?:find|calculate|what is) (?:the )?(?:overlap duration|intersection length) (?:of|between) ({_NAME}) and ({_NAME})",target)
        if m and m[1] in intervals and m[2] in intervals:
            (a,b),(c,d)=intervals[m[1]],intervals[m[2]]
            v=max(F(0),min(b,d)-max(a,c))
            return result("interval_intersection","max(0,min(end)-max(start))",v,choices)
        events=defaultdict(int)
        for a,b in intervals.values():events[a]+=1;events[b]-=1
        times=sorted(events);active=0;peak=0;union=F(0);common=F(0)
        for a,b in zip(times,times[1:]):
            active+=events[a];peak=max(peak,active)
            if active:union+=b-a
            if active==len(intervals):common+=b-a
        if target in ("find maximum number of simultaneous intervals","calculate maximum concurrency","what is the maximum concurrency"):
            return result("interval_concurrency","half-open event sweep, equal-time endpoint deltas aggregated",peak,choices)
        if target in ("find union length","calculate union length","what is the total covered duration"):
            return result("interval_union","measure of each interval between endpoints with positive active count",union,choices)
        if target in ("find common intersection length","calculate common intersection length","what is the duration when all intervals overlap"):
            return result("interval_common","measure of endpoint segments covered by all declared intervals",common,choices)
    except (ArithmeticError,ValueError,TypeError):return None
