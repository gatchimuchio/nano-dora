# SPDX-License-Identifier: Apache-2.0
"""Finite epistemic models over explicit possible worlds and information partitions."""
import re
from collections import deque
from mmlu_model_support import clean,result
NAME=r"[a-z][a-z0-9_-]{0,23}"
def _set(text):
    parts=re.split(r"\s*,\s*",text);names=set(parts)
    if len(names)!=len(parts) or any(not re.fullmatch(NAME,n) for n in names):raise ValueError("world label")
    return names
def _partition(raw,worlds):
    blocks=re.findall(r"\[([^\[\]]+)\]",raw)
    if not blocks or not re.fullmatch(r"\s*\[[^\[\]]+\](?:\s*\|\s*\[[^\[\]]+\])*\s*",raw):raise ValueError("partition grammar")
    cells={}
    for raw in blocks:
        s=_set(raw)
        if not s<=worlds or set(cells)&s:raise ValueError("partition overlap")
        for x in s:cells[x]=s
    if set(cells)!=worlds:raise ValueError("incomplete partition")
    return cells
def _common(partitions,actual):
    reachable={actual};queue=deque([actual])
    while queue:
        w=queue.popleft()
        for p in partitions.values():
            for v in p[w]-reachable:reachable.add(v);queue.append(v)
    return reachable
def infer(question,choices):
    q=clean(question)
    m=re.fullmatch(r"(?:epistemic model|possible worlds model)\s*:\s*worlds\s*[:=]\s*\[([^\[\]]+)\][;,]\s*p is true in\s*\[([^\[\]]+)\][;,]\s*actual world\s*[:=]\s*("+NAME+r")[;,]\s*information partitions\s*[:=]\s*(.+)[.;]\s*(.+)",q)
    if not m:return None
    try:
        worlds=_set(m[1]);true=_set(m[2]);actual=m[3]
        if not 1<=len(worlds)<=50 or not true<=worlds or actual not in worlds:return None
        parts={}
        for p in re.split(r"\s*;\s*",m[4]):
            z=re.fullmatch(rf"({NAME})\s*=\s*(.+)",p)
            if not z or z[1] in parts:return None
            parts[z[1]]=_partition(z[2],worlds)
        if not 1<=len(parts)<=20:return None
        t=m[5];trace="evaluate knowledge by universal truth over explicitly indistinguishable worlds; common knowledge uses transitive union of information partitions"
        p=re.fullmatch(rf"does ({NAME}) know (?:that )?(p|not p)",t)
        if p and p[1]!="everyone":
            if p[1] not in parts:return None
            event=true if p[2]=="p" else worlds-true
            v=parts[p[1]][actual]<=event
        else:
            p=re.fullmatch(rf"does ({NAME}) know that ({NAME}) knows (?:that )?(p|not p)",t)
            if p and p[1]!="everyone":
                a,b,claim=p.groups()
                if a not in parts or b not in parts:return None
                event=true if claim=="p" else worlds-true
                v=all(parts[b][w]<=event for w in parts[a][actual])
            else:
                p=re.fullmatch(r"(?:is it common knowledge that|does everyone know that) (p|not p)",t)
                if p and p[1]!="everyone":
                    event=true if p[1]=="p" else worlds-true
                    v=_common(parts,actual)<=event if t.startswith("is it common") else all(a[actual]<=event for a in parts.values())
                else:
                    p=re.fullmatch(rf"how many worlds are possible for ({NAME})",t)
                    if p and p[1] in parts:return result("epistemic_information_set",trace,len(parts[p[1]][actual]),choices,units=("worlds",))
                    return None
        label="yes" if v else "no";hits=[i for i,c in enumerate(choices) if clean(c)==label]
        return (hits[0],"epistemic_knowledge_operator",trace,label) if len(hits)==1 else None
    except (ValueError,KeyError):return None
