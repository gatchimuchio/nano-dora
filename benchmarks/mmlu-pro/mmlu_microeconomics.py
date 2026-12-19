# SPDX-License-Identifier: Apache-2.0
"""Marginal and average quantities, elasticities, and equilibrium calculations."""
import re
from fractions import Fraction as F
from math import exp
from mmlu_atoms import _clean,_N
from mmlu_solution import _rounded
from mmlu_algebra import _poly

def _unique(c,tag,proof,value,parse):
    hits=[]
    for i,s in enumerate(c):
        try:
            if parse(s)==value:hits.append(i)
        except (ValueError,ArithmeticError,TypeError,IndexError):pass
    if len(hits)==1:return hits[0],"microeconomics_"+tag,proof,str(value)

def _rounded_pick(c,tag,proof,v,pattern):
    hits=[]
    for i,s in enumerate(c):
        m=re.fullmatch(pattern,s)
        if m and all(_rounded(x,float(y)) for x,y in zip(m.groups(),v,strict=True)):hits.append(i)
    if len(hits)==1:return hits[0],"microeconomics_"+tag,proof,str(v)

def infer(question,choices):
    q=_clean(question);c=tuple(_clean(x) for x in choices)
    try:return _infer(q,c)
    except (ValueError,ArithmeticError,TypeError,IndexError,KeyError):return None

def _infer(q,c):
    n=_N
    # Linear demand Q=a-bP and constant marginal cost c. The firm
    # maximizes (P-c)(a-bP) on the nonnegative quantity interval.
    if m:=re.fullmatch(rf"(?:a monopolist|a single firm monopolizes the entire market for [a-z ]+) can produce at constant average and marginal costs of ac=mc=({n})\. (?:originally, )?the firm faces a market demand curve given by q=({n}) *- *(?:({n}) *)?p\. (calculate|find|determine) (?:the )?(consumer surplus obtained by consumers under perfect competition \(where price=marginal cost\)|profit-maximizing price for the firm|profit-maximizing quantity for the firm)",q):
        cost, intercept, slope=F(m[1]),F(m[2]),F(m[3] or 1)
        if slope<=0 or cost<0 or intercept<=slope*cost:return None
        choke=intercept/slope
        if m[5].startswith("consumer surplus"):
            value=(choke-cost)*(intercept-slope*cost)/2
            return _unique(c,"linear_competitive_surplus","P=MC, triangle under linear demand",value,F)
        price=(choke+cost)/2
        value=price if "price" in m[5] else intercept-slope*price
        return _unique(c,"linear_monopoly","stationary point of (P-MC)(a-bP), concave profit",value,F)
    if m:=re.fullmatch(r"find the break-even point for the cost of production c and the revenue r received for each of the following: (.+)",q):
        parts=re.findall(rf"\(([a-z])\) c=({n})x \+ ({n}),r=({n})x",m[1])
        if not parts or m[1]!=" ".join(f"({k}) c={a}x + {b},r={r}x" for k,a,b,r in parts):return None
        result=[]
        for _,a,b,r in parts:
            a,b,r=map(F,(a,b,r))
            if r<=a:return None
            result.append(b/(r-a))
        def parse(s):
            values=[]
            for x in s.split(", "):
                if not x.endswith(" units"):return None
                x=x[:-6]
                if m:=re.fullmatch(r"(\d+)\((\d+)/(\d+)\)",x):values.append(F(m[1])+F(int(m[2]),int(m[3])))
                else:values.append(F(x))
            return tuple(values)
        return _unique(c,"breakeven","for each linear cost a*x+b and revenue r*x, solve x=b/(r-a)",tuple(result),parse)
    if m:=re.fullmatch(rf"the total cost of producing x ([a-z]+) is c\(x\)=(.+)\. what is the average cost if ({n}) \1 are made\? what is the marginal cost of producing \3 \1",q):
        p=_poly(m[2]);x=F(m[3])
        if x>0 and all(set(k)<={"x"} for k in p):
            total=sum(v*x**len(k) for k,v in p.items());marginal=sum(len(k)*v*x**(len(k)-1) for k,v in p.items() if k)
            return _rounded_pick(c,"average_marginal","average C(x)/x; marginal derivative dC/dx",(total/x,marginal),rf"average cost: ({n})/unit, marginal cost: ({n})")
    if m:=re.fullmatch(rf"the marginal cost of producing an item is y'=({n}) \+ x \+ \[\(e\^-x\)/({n})\]\. what does it cost to produce one item if the fixed cost is ({n})",q):
        a,b,fixed=map(float,m.groups())
        if b>0:
            v=fixed+a+.5+(1-exp(-1))/b
            return _rounded_pick(c,"integrated_cost","C(1)=C(0)+integral from 0 to 1 of marginal cost",(v,),rf"({n})")
    if m:=re.fullmatch(rf"[a-z][a-z ,.']+ acts as a monopsonist\. the supply curve for [a-z ]+ is given by l=({n})w, where l is the number of workers hired and w is their hourly wage\. assume also that [a-z]+'s labor demand \(marginal revenue product\) curve is given by l=({n}) - ({n})mrp_l\. how many workers will [a-z]+ hire to maximize his profits",q):
        a,b,d=map(F,m.groups())
        if min(a,b,d)>0:
            l=b*a/(a+2*d)
            return _unique(c,"monopsony","w=L/a; marginal expenditure=2L/a; MRP=(b-L)/d; equate",l,F)
    if m:=re.fullmatch(rf"you are told that the cross-price elasticity between goods ([a-z]) and ([a-z]) is ([+-]?{n})\. this means that",q):
        a,b,e=m[1],m[2],F(m[3]);kind="substitute" if e>0 else "complementary" if e<0 else "independent"
        if a!=b:
            return _unique(c,"cross_sign","cross elasticity sign distinguishes substitute, complementary, independent goods",kind,lambda s: k[1] if (k:=re.fullmatch(rf"goods {a} and {b} are (substitute|complementary|independent) goods",s)) else None)
    if m:=re.fullmatch(rf"if a business wants to increase its revenue and it knows that the demand price elasticity of its product is equal to ({n}), it should",q):
        e=F(m[1])
        if e>0 and e!=1:
            v=("increase","inelastic") if e<1 else ("decrease","elastic")
            return _unique(c,"revenue_elasticity","local d(PQ)/dP=Q*(1-absolute price elasticity)",v,lambda s:k.groups() if (k:=re.fullmatch(r"(increase|decrease|maintain) (?:current )?price because demand is (inelastic|elastic|unit elastic)",s)) else None)
    if m:=re.fullmatch(r"how will the cross elasticity of demand differ, depending upon whether product ([a-z]) is a complement of or substitute for product ([a-z])",q):
        a,b=m.groups()
        if a==b:return None
        def parse(s):
            m=re.fullmatch(rf"if good {a} is a complement of good {b}, the cross elasticity of demand for {a} with respect to the price of {b} will be (positive|negative)\. if good {a} is a substitute for good {b}, the cross elasticity of demand for {a} with respect to the price of {b} will be (positive|negative)",s)
            if m:return m.groups()
        return _unique(c,"cross_relation","complements: demand decreases when other price increases; substitutes: demand increases",("negative","positive"),parse)
    if m:=re.fullmatch(r"at price=([a-z]|\d+), quantity demanded, q_d=(\d+)\. at price=(\d+), qd=(\d+)\. find the elasticity of demand using a\) p=(\d+), q_d=(\d+) as a base b\) p=(\d+), q_d=(\d+) as a base c\) average values as a base",q):
        q1,p2,q2,p1,x1,x2,y2=map(int,m.groups()[1:])
        if min(q1,q2,p1,p2)>0 and (x1,x2,y2)==(q1,p2,q2) and (not m[1].isdigit() or int(m[1])==p1) and p1!=p2:
            step=abs(F(q2-q1,p2-p1))
            coeffs=(step*F(p1,q1),step*F(p2,q2),step*F(p1+p2,q1+q2))
            values=tuple("perfectly inelastic" if e==0 else "inelastic" if e<1 else "unitarily elastic" if e==1 else "elastic" for e in coeffs)
            def parse(s):
                m=re.fullmatch(r"a\) demand is ([a-z ]+), b\) demand is ([a-z ]+), c\) demand is ([a-z ]+)",s)
                if m:return m.groups()
            return _unique(c,"arc_elasticity","absolute elasticity=|deltaQ/deltaP|*(P/Q); endpoint and midpoint ratios",values,parse)
