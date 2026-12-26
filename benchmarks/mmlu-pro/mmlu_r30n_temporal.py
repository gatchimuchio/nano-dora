# SPDX-License-Identifier: Apache-2.0
"""Chronological comparison with known point dates and explicit intervals."""
from itertools import pairwise
import re
from mmlu_model_support import clean,result
from mmlu_r30n_kb import kb,term
K=r"(?:event|publication|work|document|treaty|declaration|organization|institution|movement|development|invention|historical event|book|agreement|law|artwork)"
def distance(a,b):return abs(a-b)-(1 if a*b<0 else 0)
def date_text(s):
    m=re.fullmatch(r"([1-9][0-9]{0,3})(?: (bc|bce|ad|ce))?",term(s))
    return None if not m else (-int(m[1]) if m[2] in ("bc","bce") else int(m[1]))
def infer(q,choices):
    q=clean(q);g=kb()
    m=re.fullmatch(rf"which(?: of the following)?(?: {K})? (?:is|was|occurred|happened|was published|was founded|was signed|was established|came) (?:the )?(earliest|latest|first|last)(?: chronologically| in time)?",q)
    if m:
        dates=[g.date(c) for c in choices]
        if None in dates:return None
        value=(min if m[1] in ("first","earliest") else max)(dates);hits=[i for i,d in enumerate(dates) if d==value]
        if len(hits)==1:return hits[0],"r30_chronology_extreme",repr(sorted(zip(choices,dates))),str(value)
    m=re.fullmatch(rf"which(?: of the following)?(?: {K})? (?:occurred|happened|was published|was founded|was signed|took place) (before|after|closest to) (.+)",q)
    if m:
        anchor=g.date(m[2]);ds=[g.date(c) for c in choices]
        if anchor is None or None in ds:return None
        d=[distance(x,anchor) for x in ds]
        hits=[i for i,x in enumerate(ds) if (x<anchor if m[1]=="before" else x>anchor if m[1]=="after" else d[i]==min(d))]
        if len(hits)==1:return hits[0],"r30_chronology_relative",f"anchor={anchor}; known dates={sorted(ds)}",str(ds[hits[0]])
    m=re.fullmatch(r"how many years (?:elapsed|passed|were there) between (.+?) and (.+)",q)
    if m:
        a,b=(g.date(x) for x in m.groups())
        if a is not None and b is not None:return result("r30_chronology_duration",f"calendar points {a}, {b}, no year zero",distance(a,b),choices,units=("years",))
    m=re.fullmatch(r"(?:which(?: of the following)? (?:sequence|order|arrangement) (?:is|shows|represents) (?:the )?(?:correct |proper )?(?:chronological order|order from earliest to latest|order from latest to earliest)|(?:which|what) is the correct chronological order(?: of the events)?)",q)
    if m:
        lists=[tuple(term(x) for x in re.split(r"\s*(?:->|→|;|,)\s*",c)) for c in choices]
        if any(not 2<=len(a)<=10 or len(set(a))!=len(a) for a in lists):return None
        ns=[tuple(g.known(x) for x in a) for a in lists]
        if any(None in a or len(set(a))!=len(a) for a in ns) or len({frozenset(a) for a in ns})!=1:return None
        dates=[tuple(g.date(x) for x in a) for a in ns]
        if any(None in a for a in dates):return None
        reverse="latest to earliest" in q
        hits=[i for i,a in enumerate(dates) if all(x>y if reverse else x<y for x,y in pairwise(a))]
        if len(hits)==1:return hits[0],"r30_chronological_sequence",repr(dates[hits[0]]),repr(ns[hits[0]])
    m=re.fullmatch(rf"which(?: of the following)?(?: {K})? (?:occurred|happened|was published|was founded|was signed|took place) between (.+?) and (.+)",q)
    if m:
        bounds=[date_text(x) for x in m.groups()];dates=[g.date(c) for c in choices]
        if None in bounds or None in dates or bounds[0]>=bounds[1]:return None
        hits=[i for i,d in enumerate(dates) if bounds[0]<d<bounds[1]]
        if len(hits)==1:return hits[0],"r30_chronology_interval",f"open interval {bounds}; dates {sorted(dates)}",str(dates[hits[0]])
    return None
