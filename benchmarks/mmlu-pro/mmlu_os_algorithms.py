# SPDX-License-Identifier: Apache-2.0
"""Finite operating-system and memory algorithm simulation."""
from collections import deque
from fractions import Fraction as F
import re

from mmlu_model_support import ASK, NUM, SEQ, clean, field, number, result, seq, time_result


def page_faults(references, frames, policy):
    if not 1<=frames<=128 or not 1<=len(references)<=2000 or min(references)<0:
        raise ValueError("invalid page model")
    slots=[]; last={}; faults=0
    for i,page in enumerate(references):
        if page in slots:
            last[page]=i
            continue
        faults+=1
        if len(slots)==frames:
            if policy=="fifo":victim=slots[0]
            elif policy=="lru":victim=min(slots,key=lambda p:last[p])
            elif policy=="optimal":
                def next_use(p):
                    try:return references.index(p,i+1)
                    except ValueError:return len(references)
                victim=max(slots,key=next_use)
            else:raise ValueError("unsupported policy")
            slots.remove(victim)
            last.pop(victim)
        slots.append(page); last[page]=i
    return faults


def scheduling(processes,policy,quantum=None):
    # process tuple = (arrival, burst), no I/O, priority or overhead.
    if not 1<=len(processes)<=128 or any(a<0 or b<=0 or int(a)!=a or int(b)!=b for a,b in processes):
        raise ValueError("invalid process durations")
    arrivals=[int(p[0]) for p in processes]; bursts=[int(p[1]) for p in processes]
    if sum(bursts)>10**6:raise ValueError("too many steps")
    pending=deque(sorted(range(len(processes)),key=lambda i:(arrivals[i],i)))
    ready=deque(); done={}; first={}; t=0; remaining=list(bursts)
    if policy=="rr" and (quantum is None or not 0<quantum<=10**6):raise ValueError("invalid quantum")
    while len(done)<len(processes):
        if not ready and pending:t=max(t,arrivals[pending[0]])
        while pending and arrivals[pending[0]]<=t:ready.append(pending.popleft())
        if policy=="sjf":
            i=min(ready,key=lambda j:(bursts[j],arrivals[j],j));ready.remove(i)
        else:i=ready.popleft()
        first.setdefault(i,t)
        dt=min(remaining[i],quantum) if policy=="rr" else remaining[i]
        t+=dt;remaining[i]-=dt
        while pending and arrivals[pending[0]]<=t:ready.append(pending.popleft())
        if remaining[i]==0:done[i]=t
        else:ready.append(i)
    turnaround=tuple(done[i]-arrivals[i] for i in range(len(processes)))
    waiting=tuple(turnaround[i]-bursts[i] for i in range(len(processes)))
    response=tuple(first[i]-arrivals[i] for i in range(len(processes)))
    return waiting,turnaround,response


def disk_seek(start, requests, method):
    if min((start,*requests))<0 or len(requests)>1000:raise ValueError("invalid cylinders")
    remaining=list(requests);travel=0;pos=start
    while remaining:
        if method=="fcfs":i=0
        elif method=="sstf":
            distances=[abs(c-pos) for c in remaining]
            closest=[i for i,d in enumerate(distances) if d==min(distances)]
            if len({remaining[i] for i in closest})!=1:raise ValueError("seek direction tie")
            i=closest[0]
        else:raise ValueError("unknown method")
        dest=remaining.pop(i); travel+=abs(dest-pos);pos=dest
    return travel


def infer(question,choices):
    q=clean(question)
    if re.search(r"\b(?:except|not|unless|initially full|preemptive sjf|priority scheduling)\b",q):
        # 'non-preemptive' is explicitly permitted below
        if "non-preemptive sjf" not in q:return None
    try:
        if re.search(r"\bpage (?:replacement|faults?)\b",q) and re.search(ASK+r"(?:number of |total )?(?:page )?(?:faults|hits)",q):
            if not re.search(r"\b(?:initially empty|empty initially|all frames (?:are |start )?empty)\b",q):return None
            policy="fifo" if "fifo" in q or "first-in first-out" in q else "lru" if "lru" in q or "least recently used" in q else "optimal" if "optimal" in q else None
            if not policy:return None
            fm=re.search(r"\b(\d+)\s+(?:page )?frames\b",q)
            refs=re.search(r"\b(?:page reference string|reference string|page references|reference sequence)\s*(?:=|:|is|of)?\s*(\[[^\[\]]+\]|\d+(?:\s*,\s*\d+){1,1000})",q)
            if not fm or not refs:return None
            s=refs[1]; a=seq(s if s.startswith("[") else "["+s+"]")
            if any(x.denominator!=1 for x in a):return None
            faults=page_faults(a,int(fm[1]),policy)
            hits=re.search(ASK+r"(?:number of |total )?(?:page )?hits",q)
            val=len(a)-faults if hits else faults
            return result("os_page_"+policy,f"refs={a}; empty frames={fm[1]}; faults={faults}; hits={len(a)-faults}",val,choices,units=("pages","faults","page faults","hits","page hits"))
        if re.search(r"\b(?:fcfs|first[- ]come first[- ]served|sstf|shortest seek time first)\b",q) and re.search(r"\b(?:disk|cylinder|head)\b",q) and re.search(ASK+r"(?:total )?(?:head movement|seek distance|number of cylinders traversed)",q):
            method="sstf" if "sstf" in q or "shortest seek time first" in q else "fcfs"
            start=field(q,"initial (?:head )?position|head position|starting cylinder|current cylinder|initial cylinder")
            requests=re.search(rf"\b(?:request queue|requests|cylinder requests)\s*(?:=|:|are|is)\s*({SEQ})",q)
            if not requests:return None
            a=seq(requests[1])
            if any(v.denominator!=1 for v in (start,*a)):return None
            v=disk_seek(start,a,method)
            return result("os_disk_"+method,f"head={start}; requests={a}; policy={method}; total movement={v}",v,choices,units=("cylinders","tracks"))
        if re.search(r"\b(?:cpu scheduling|process scheduling)\b",q) and not re.search(r"\b(?:context switch|overhead)\b",q.replace("zero context switch overhead","")):
            ask=re.search(ASK+r"(?:mean|average) (waiting time|turnaround time|response time)",q)
            if not ask:return None
            if "round robin" in q or "round-robin" in q:
                pol="rr";quant=field(q,"time quantum|quantum")
                if quant.denominator!=1:return None
                quantum=int(quant)
            elif "non-preemptive" in q and ("sjf" in q or "shortest job first" in q):
                pol="sjf";quantum=None
            elif "fcfs" in q or "first come first served" in q:
                pol="fcfs";quantum=None
            else:return None
            # Pair order is explicitly defined; stable input order resolves simultaneous arrivals.
            m=re.search(r"\b(?:arrival[, ]+burst|arrival time[, ]+burst time)\s*\)?\s*[:=]?\s*\[\s*((?:\([^()]+\)(?:\s*,\s*)?){1,128})\s*\]",q)
            if not m:return None
            a=tuple(seq("["+s[1:-1]+"]") for s in re.findall(r"\([^()]+\)",m[1]))
            if any(len(v)!=2 for v in a):return None
            w,turn,resp=scheduling(a,pol,quantum)
            v={"waiting time":w,"turnaround time":turn,"response time":resp}[ask[1]]
            return time_result("os_cpu_"+pol,f"processes={a}; quantum={quantum}; waits={w}; turns={turn}; responses={resp}",F(sum(v),len(v)),choices,q,approximate=True)
    except (ValueError, TypeError, ZeroDivisionError, OverflowError):
        return None
