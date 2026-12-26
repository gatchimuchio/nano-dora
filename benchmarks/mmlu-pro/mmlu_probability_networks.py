# SPDX-License-Identifier: Apache-2.0
"""Enumerate exact binary Bayesian networks from explicit conditional probabilities."""
from fractions import Fraction as F
from itertools import product
import re
from mmlu_model_support import clean,number,NUM,seq,SEQ,result

# Node syntax: a parents=[] probs=[p]; b parents=[a] probs=[p0,p1].
# Rows are ordered lexicographically by parent assignments (0 before 1).
def infer(question,choices):
    q=clean(question)
    m=re.fullmatch(r"binary bayesian network with lexicographic parent assignment order 0 before 1:\s*(.+?)\s*[.;]\s*(?:find|calculate|what is) (?:the )?probability of (.+)",q)
    if not m:return None
    try:
        nodes={}
        for rec in re.split(r"\s*;\s*",m[1]):
            n=re.fullmatch(rf"([a-z][a-z0-9_]*)\s+parents\s*[:=]\s*\[([a-z0-9_, ]*)\]\s+probabilities\s*[:=]\s*({SEQ})",rec)
            if not n:return None
            k=n[1];parents=tuple(x.strip() for x in n[2].split(",")) if n[2].strip() else ();p=seq(n[3])
            if k in nodes or len(parents)>7 or len(set(parents))!=len(parents) or len(p)!=2**len(parents) or min(p)<0 or max(p)>1:return None
            nodes[k]=(parents,p)
        if not 1<=len(nodes)<=13 or any(x not in nodes for ps,p in nodes.values() for x in ps):return None
        order=[];remaining=set(nodes)
        while remaining:
            ready=sorted(x for x in remaining if set(nodes[x][0])<=set(order))
            if not ready:return None
            order.extend(ready);remaining-=set(ready)
        def event(raw):
            groups={}
            for s in re.split(r"\s*(?:,|and)\s*",raw):
                a=re.fullmatch(r"([a-z][a-z0-9_]*)\s*=\s*(0|1|true|false)",s)
                if not a or a[1] not in nodes or a[1] in groups:return None
                groups[a[1]]=int(a[2] in ("1","true"))
            return groups
        query=m[2].split(" given ")
        if len(query)>2:return None
        target=event(query[0]);evidence=event(query[1]) if len(query)==2 else {}
        if target is None or evidence is None:return None
        want=den=total=F(0)
        for bits in product((0,1),repeat=len(nodes)):
            values=dict(zip(order,bits));p=F(1)
            for x in order:
                ps,table=nodes[x];index=0
                for y in ps:index=2*index+values[y]
                probability=table[index];p*=probability if values[x] else 1-probability
                if not p:break
            total+=p
            if all(values[x]==v for x,v in evidence.items()):
                den+=p
                if all(values[x]==v for x,v in target.items()):want+=p
        if total!=1 or den<=0 or not 0<=want<=den:return None
        return result("probability_network_conditional","exact assignment enumeration and CPT product; divide target/evidence joint mass by evidence mass",want/den,choices,"rate",approximate=True)
    except (ValueError,KeyError,IndexError,ZeroDivisionError,OverflowError):return None
