# SPDX-License-Identifier: Apache-2.0
"""Operations research: cost optima, precedence networks and normal-form games."""
from fractions import Fraction as F
from math import sqrt
import re

from mmlu_model_support import ASK, NUM, SEQ, clean, field, number, result, time_result


def eoq(demand, order, holding):
    if min(demand,order,holding)<=0:raise ValueError("invalid inventory")
    return sqrt(2*demand*order/holding)


def critical_path(durations, predecessor):
    if set(durations)!=set(predecessor) or len(durations)>100 or min(durations.values())<0:
        raise ValueError("invalid project graph")
    if any(p not in durations for ps in predecessor.values() for p in ps):
        raise ValueError("unknown predecessor")
    finish={}; path={}
    remaining=set(durations)
    while remaining:
        ready=sorted(x for x in remaining if set(predecessor[x])<=finish.keys())
        if not ready:raise ValueError("cyclic precedence")
        for x in ready:
            candidates=predecessor[x]
            if candidates:
                pred=max(candidates,key=lambda p:(finish[p],p))
                finish[x]=finish[pred]+durations[x]
                path[x]=(*path[pred],x)
            else:
                finish[x]=durations[x]; path[x]=(x,)
            remaining.remove(x)
    return max(finish.values()),finish,path


def game_nash(rows):
    if not 2<=len(rows)<=12 or not 2<=len(rows[0])<=12 or any(len(r)!=len(rows[0]) for r in rows):
        raise ValueError("invalid two-player game")
    n,m=len(rows),len(rows[0])
    return tuple((i,j) for i in range(n) for j in range(m)
                 if rows[i][j][0]==max(rows[k][j][0] for k in range(n))
                 and rows[i][j][1]==max(rows[i][k][1] for k in range(m)))


def game_dominant(rows, player):
    n,m=len(rows),len(rows[0])
    if player==0:
        return tuple(i for i in range(n) if all(rows[i][j][0]>rows[k][j][0] for k in range(n) if k!=i for j in range(m)))
    return tuple(j for j in range(m) if all(rows[i][j][1]>rows[i][k][1] for k in range(m) if k!=j for i in range(n)))


def matrix_game(q):
    m=re.search(r"\bpayoff matrix\s*(?:\(row,?\s*column\)|\(row player,?\s*column player\))\s*[:=]\s*\[\s*((?:\[[^\[\]]+\]\s*,?\s*){2,12})\s*\]",q)
    if not m:return None
    rows=[]
    for r in re.findall(r"\[([^\[\]]+)\]",m[1]):
        pairs=re.findall(rf"\(\s*({NUM})\s*,\s*({NUM})\s*\)",r)
        if not pairs or not re.fullmatch(rf"\s*\(\s*{NUM}\s*,\s*{NUM}\s*\)(?:\s*,\s*\(\s*{NUM}\s*,\s*{NUM}\s*\))*\s*",r):return None
        rows.append(tuple(tuple(number(v) for v in p) for p in pairs))
    return tuple(rows)


def infer(question,choices):
    q=clean(question)
    if re.search(r"\b(?:except|not|unless|backorders|quantity discounts|stockouts)\b",q):return None
    f=lambda names:field(q,names)
    c=lambda names:field(q,names,cash=True)
    try:
        if re.search(r"\b(?:eoq|economic order quantity)\b",q):
            ask=re.search(ASK+r"(?:the )?(eoq|economic order quantity|optimal order quantity|annual ordering cost|annual holding cost|total annual (?:ordering and holding|inventory management) cost)\b",q)
            if ask:
                d=f("annual demand|yearly demand")
                o=c("ordering cost per order|order cost|ordering cost|setup cost per order")
                h=c("annual holding cost per unit|holding cost per unit per year|annual carrying cost per unit")
                x=eoq(d,o,h)
                mode=ask[1]
                v=x if mode in ("eoq","economic order quantity","optimal order quantity") else float(d*o)/x if mode=="annual ordering cost" else float(h)*x/2 if mode=="annual holding cost" else float(d*o)/x+float(h)*x/2
                return result("operations_eoq",f"D={d}; S={o}; H={h}; Q*=sqrt(2DS/H)={x}; quantity={mode}",v,choices,"number" if "quantity" in mode or mode=="eoq" else "cash",approximate=True,units=("units","items"))
        if "reorder point" in q and re.search(ASK+r"reorder point",q):
            m=re.search(rf"\b(?:daily demand|demand per day)\s*(?:of|is|=|:)\s*({NUM})\s*(?:units?|items?)?(?: per day)?",q)
            l=re.search(rf"\blead time\s*(?:of|is|=|:)\s*({NUM})\s*days?\b",q)
            if not m or not l:return None
            v=number(m[1])*number(l[1])
            if "safety stock" in q:
                if re.search(r"\b(?:zero|no) safety stock\b",q):s=F(0)
                else:s=f("safety stock")
            else:return None
            if min(v,s)<0:return None
            return result("operations_reorder",f"demand/day={m[1]}; days={l[1]}; safety={s}; R=dL+SS",v+s,choices,units=("units","items"))
        if re.search(r"\b(?:pert|program evaluation and review technique)\b",q):
            ask=re.search(ASK+r"(?:activity )?(expected (?:time|duration)|variance|standard deviation)",q)
            if ask:
                a=f("optimistic (?:time|duration|estimate)|optimistic")
                m=f("most likely (?:time|duration|estimate)|most likely")
                b=f("pessimistic (?:time|duration|estimate)|pessimistic")
                if not 0<=a<=m<=b:return None
                mean=(a+4*m+b)/6; std=(b-a)/6
                v=mean if ask[1].startswith("expected") else std**2 if ask[1]=="variance" else std
                return time_result("operations_pert",f"a={a}; m={m}; b={b}; E=(a+4m+b)/6; SD=(b-a)/6",v,choices,q,approximate=True,power=2 if ask[1]=="variance" else 1)
        if re.search(r"\b(?:critical path|cpm|project duration)\b",q) and re.search(ASK+r"(?:minimum |earliest |total )?(?:project (?:completion time|duration)|critical path duration|completion time)",q):
            # Explicit activity tuple: (name,duration,predecessors), '-' means source.
            m=re.search(r"\b(?:name|activity),\s*duration,\s*predecessors?\s*\)?\s*[:=]\s*\[\s*((?:\([^()]+\)\s*,?\s*){1,100})\s*\]",q)
            if not m:return None
            durations={};pred={}
            for triple in re.findall(r"\(([^()]+)\)",m[1]):
                fields=[v.strip() for v in triple.split(",")]
                if len(fields)!=3:return None
                a,v,p=fields
                if not re.fullmatch(r"[a-z][a-z0-9]*",a) or a in durations:return None
                durations[a]=number(v)
                pred[a]=() if p in ("-","none") else tuple(x.strip() for x in p.split("+"))
            value,finish,path=critical_path(durations,pred)
            return time_result("operations_critical_path",f"durations={durations}; predecessors={pred}; earliest finish={finish}; project duration=max(finish)",value,choices,q)
        if "payoff matrix" in q and re.search(r"\b(?:nash equilibri(?:um|a)|pure strategy|pure-strategy|strictly dominant)\b",q):
            rows=matrix_game(q)
            if not rows:return None
            eq=game_nash(rows)
            if re.search(ASK+r"number of (?:pure[- ]strategy )?nash equilibria|how many (?:pure[- ]strategy )?nash equilibria",q):
                return result("operations_nash_count",f"all simultaneous best replies={eq}",len(eq),choices)
            if re.search(r"\b(?:pure[- ]strategy )?nash equilibrium\b",q) and len(eq)==1 and re.search(r"\b(?:1[- ]indexed|one[- ]based|one[- ]indexed)\b",q):
                i,j=eq[0]
                hits=[k for k,x in enumerate(choices) if re.fullmatch(rf"\(\s*{i+1}\s*,\s*{j+1}\s*\)",clean(x))]
                if len(hits)==1:return hits[0],"operations_nash_pair",f"one-based simultaneous best reply={i+1,j+1}",str((i+1,j+1))
            p=re.search(ASK+r"(?:strictly dominant strategy (?:of|for) (?:the )?)(row|column) player",q)
            if p and re.search(r"\b(?:1[- ]indexed|one[- ]based|one[- ]indexed)\b",q):
                dom=game_dominant(rows,0 if p[1]=="row" else 1)
                if len(dom)==1:return result("operations_dominant",f"strictly dominant {p[1]} choice={dom[0]+1}",dom[0]+1,choices)
    except (ValueError, TypeError, ZeroDivisionError, OverflowError):return None
