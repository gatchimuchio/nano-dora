# SPDX-License-Identifier: Apache-2.0
"""Market-share concentration, trade opportunity costs, markup and inequality."""
import re
from fractions import Fraction as F
from mmlu_model_support import clean,number,result,NUM,seq,SEQ

NAME=r"[a-z][a-z0-9-]{0,24}"
def infer(question,choices):
    q=clean(question)
    trace="evaluate declared model quantities with exact rational arithmetic; use only explicit units and scope"
    try:
        m=re.fullmatch(rf"(?:market shares|market share %ages)\s*[:=]\s*({SEQ})\s*(%)?[.;]\s*(.+)",q)
        if m:
            s=seq(m[1]);t=m[3]
            if m[2] or q.startswith("market share %ages"):s=tuple(v/100 for v in s)
            if not s or any(v<0 for v in s) or sum(s)!=1:return None
            x=re.fullmatch(r"(?:calculate|compute|what is) (?:the )?(?:herfindahl-hirschman index|hhi)(?: (on a 0 to 10000 scale|on a 0-10000 scale|on a 0 to 1 scale|on a 0-1 scale|as a fraction))?",t)
            if x and x[1]:
                v=sum(a*a for a in s)*(10000 if "10000" in x[1] else 1)
                return result("market_share_hhi",trace+"; sum squared shares on declared index scale",v,choices,approximate=True)
            x=re.fullmatch(r"(?:calculate|compute|what is) (?:the )?(\d{1,3})[- ]firm concentration ratio",t)
            if x and 1<=int(x[1])<=len(s):
                return result("market_share_concentration",trace+"; sum largest declared shares",sum(sorted(s,reverse=True)[:int(x[1])]),choices,"rate",approximate=True)
        m=re.fullmatch(rf"(?:unit selling price|price)\s*(?:=|:)\s*\$?({NUM})[;,]\s*marginal cost\s*(?:=|:)\s*\$?({NUM})[.;]\s*(?:calculate|what is) (?:the )?(lerner index|markup on marginal cost|markup as a share of price)",q)
        if m:
            p,c=number(m[1]),number(m[2])
            if p<=0 or c<0:return None
            denominator=c if m[3]=="markup on marginal cost" else p
            return result("market_markup",trace+"; price-cost margin divided by requested denominator",(p-c)/denominator,choices,"rate",approximate=True)
        m=re.fullmatch(rf"(?:per-worker output|production possibilities|equal-resource production)\s*:\s*({NAME}) (?:can produce|produces) ({NUM}) ({NAME}) or ({NUM}) ({NAME})[;,]\s*({NAME}) (?:can produce|produces) ({NUM}) ({NAME}) or ({NUM}) ({NAME})[.;]\s*(.+)",q)
        if m:
            a,v,x,w,y,b,i,u,j,z,t=m.groups()
            if a==b or x==y or {x,y}!={u,z}:return None
            table={a:{x:number(v),y:number(w)},b:{u:number(i),z:number(j)}}
            if any(v<=0 for row in table.values() for v in row.values()):return None
            r=re.fullmatch(rf"which (?:producer|country|person|worker) has (?:the )?(comparative|absolute) advantage in producing ({NAME})",t)
            if r and r[2] in {x,y}:
                good=r[2];other=next(g for g in (x,y) if g!=good)
                if r[1]=="comparative":vals={n:-row[other]/row[good] for n,row in table.items()}
                else:vals={n:row[good] for n,row in table.items()}
                if vals[a]==vals[b]:return None
                label=a if vals[a]>vals[b] else b
                hits=[i for i,c in enumerate(choices) if clean(c).removeprefix("country ").removeprefix("producer ")==label]
                return (hits[0],"trade_"+r[1]+"_advantage",trace+"; compare outputs or forgone quantities per requested output",label) if len(hits)==1 else None
            r=re.fullmatch(rf"(?:calculate|what is) (?:the )?opportunity cost of (?:one|1) ({NAME}) for ({NAME}) (?:in units of|measured in) ({NAME})",t)
            if r and r[2] in table and {r[1],r[3]}=={x,y}:
                row=table[r[2]]
                return result("trade_opportunity_cost",trace,row[r[3]]/row[r[1]],choices,units=(r[3],))
        m=re.fullmatch(rf"(?:individual incomes|equally weighted individual incomes)\s*[:=]\s*({SEQ})[.;]\s*(?:calculate|compute|what is) (?:the )?gini coefficient(?: of the population)?",q)
        if m:
            vals=seq(m[1])
            if len(vals)<2 or any(v<0 for v in vals) or sum(vals)==0:return None
            n=len(vals);s=sorted(vals)
            v=sum((2*(i+1)-n-1)*x for i,x in enumerate(s))/(n*sum(s))
            return result("income_inequality_gini",trace+"; equally weighted population Gini from ordered incomes",v,choices,approximate=True)
    except (ValueError,KeyError,ZeroDivisionError,OverflowError):return None
