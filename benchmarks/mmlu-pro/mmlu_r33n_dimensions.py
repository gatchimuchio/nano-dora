# SPDX-License-Identifier: Apache-2.0
"""SI dimensional algebra with exact scales and conservative compound syntax."""
from fractions import Fraction as F
import re
Z=(0,0,0,0,0,0)
BASE={"kg":((1,0,0,0,0,0),F(1)),"g":((1,0,0,0,0,0),F(1,1000)),
      "m":((0,1,0,0,0,0),F(1)),"s":((0,0,1,0,0,0),F(1)),"A":((0,0,0,1,0,0),F(1)),
      "K":((0,0,0,0,1,0),F(1)),"mol":((0,0,0,0,0,1),F(1)),"Hz":((0,0,-1,0,0,0),F(1)),
      "N":((1,1,-2,0,0,0),F(1)),"Pa":((1,-1,-2,0,0,0),F(1)),
      "J":((1,2,-2,0,0,0),F(1)),"W":((1,2,-3,0,0,0),F(1)),
      "C":((0,0,1,1,0,0),F(1)),"V":((1,2,-3,-1,0,0),F(1)),
      "Ω":((1,2,-3,-2,0,0),F(1)),"ohm":((1,2,-3,-2,0,0),F(1)),
      "F":((-1,-2,4,2,0,0),F(1)),"H":((1,2,-2,-2,0,0),F(1)),
      "T":((1,0,-2,-1,0,0),F(1)),"L":((0,3,0,0,0,0),F(1,1000)),
      "min":((0,0,1,0,0,0),F(60)),"h":((0,0,1,0,0,0),F(3600)),"bar":((1,-1,-2,0,0,0),F(100000)),
      "1":(Z,F(1))}
PREFIX={"n":F(1,10**9),"µ":F(1,10**6),"μ":F(1,10**6),"m":F(1,1000),"c":F(1,100),"d":F(1,10),"k":F(1000),"M":F(10**6),"G":F(10**9)}
def atom(s):
    if s in BASE:return BASE[s]
    for p,k in PREFIX.items():
        if s.startswith(p) and s[len(p):] in BASE and s[len(p):] not in ("kg","min","h","1","bar"):
            d,v=BASE[s[len(p):]];return d,k*v
    return None
def combine(a,b,p=1):
    return tuple(x+p*y for x,y in zip(a[0],b[0])),a[1]*b[1]**p
def parse(raw):
    s=raw.strip().replace("·","*").replace("×","*").replace("²","^2").replace("³","^3")
    if len(s)>180:return None
    # A slash divides one factor or an explicit parenthesized product.
    s=re.sub(r"\s*([*/()^])\s*",r"\1",s)
    s=re.sub(r"\s+","*",s)
    ts=re.findall(r"[a-zA-ZΩµμ]+|\^[-+]?\d+|[*/()]|1",s)
    if "".join(ts)!=s or not ts or len(ts)>48:return None
    i=0
    def factor(depth):
        nonlocal i
        if depth>8 or i>=len(ts):raise ValueError
        t=ts[i];i+=1
        if t=="(":
            v=expr(depth+1)
            if i>=len(ts) or ts[i]!=")":raise ValueError
            i+=1
        else:
            v=atom(t)
            if v is None:raise ValueError
        if i<len(ts) and ts[i].startswith("^"):
            power=int(ts[i][1:]);i+=1
            if abs(power)>8:raise ValueError
            v=tuple(power*x for x in v[0]),v[1]**power
        return v
    def expr(depth):
        nonlocal i
        a=factor(depth);div=False
        while i<len(ts) and ts[i] in ("*","/"):
            t=ts[i];i+=1
            if div:raise ValueError("unparenthesized factors after division")
            if t=="/":div=True
            a=combine(a,factor(depth),-1 if div else 1)
        return a
    try:v=expr(0)
    except (ValueError,ArithmeticError):return None
    return v if i==len(ts) and all(abs(x)<=20 for x in v[0]) else None
