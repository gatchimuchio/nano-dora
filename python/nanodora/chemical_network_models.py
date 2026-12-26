# SPDX-License-Identifier: Apache-2.0
"""Closed finite-state first-order reaction networks, independent of species identity.

All transitions, initial concentrations and observation time are explicit.
Uniformization preserves positive probability flow and concentration totals.
No physical reaction protocol or actual chemical species are inferred.
"""
from collections import defaultdict
from fractions import Fraction
import math
import re
from .chemical_model_input import CONC,TIME,INV_TIME,RATE
from .finite_science_units import quantity
from .quantity_laws import _DIMLESS
from .bulk_observation_support import sections,exact_solve,request_unit,result,reader

_NAME=r"[A-Z][A-Z0-9]{0,3}"
_HEADERS=("closed first-order reaction network","closed unimolecular reaction network",
          "first-order reaction network","first-order conversion network")


def _split(raw):
    return [v.strip() for v in re.split(r",|;",raw)]


def read_network(question):
    p=sections(question,_HEADERS,("transitions","initial concentrations"),("elapsed time","time"))
    if not p:return None
    fields,ask=p
    init={}
    for item in _split(fields["initial concentrations"]):
        m=re.fullmatch(rf"({_NAME})\s*=\s*(.+)",item)
        if not m or m[1] in init:return None
        v=quantity(m[2],CONC)
        if not v or v[0]<0:return None
        init[m[1]]=v[0]
    if not 2<=len(init)<=12 or math.fsum(init.values())<=0:return None
    edges={}
    for item in _split(fields["transitions"]):
        m=re.fullmatch(rf"({_NAME})\s*(?:->|→)\s*({_NAME})\s*(?:=|:)\s*(.+)",item)
        if not m or m[1]==m[2] or m[1] not in init or m[2] not in init or (m[1],m[2]) in edges:return None
        v=quantity(m[3],INV_TIME)
        if not v or v[0]<0:return None
        edges[m[1],m[2]]=v[0]
    if not 1<=len(edges)<=80:return None
    tkeys={k for k in ("elapsed time","time") if k in fields}
    if len(tkeys)>1:return None
    t=None
    if tkeys:
        v=quantity(fields[tkeys.pop()],TIME)
        if not v or v[0]<0:return None
        t=v[0]
    names=tuple(sorted(init));n=len(names); idx={name:i for i,name in enumerate(names)}
    a=[[0.0]*n for _ in range(n)]
    for (s,d),k in edges.items():a[idx[d]][idx[s]]+=k
    for j in range(n):a[j][j]=-math.fsum(a[i][j] for i in range(n))
    return names,tuple(init[x] for x in names),tuple(tuple(r) for r in a),edges,t,ask


def propagate(a,x,t):
    n=len(x)
    lam=max(-a[j][j] for j in range(n))
    if lam==0 or t==0:return tuple(x)
    theta=lam*t
    if not math.isfinite(theta) or theta>50000:return None
    # Segment so every Poisson term sequence starts at a representable weight.
    steps=max(1,math.ceil(theta/24))
    if steps>3000:return None
    h=theta/steps
    p=tuple(tuple((1.0 if i==j else 0.0)+a[i][j]/lam for j in range(n)) for i in range(n))
    if any(y < -1e-13 for r in p for y in r):return None
    total=math.fsum(x)
    y=tuple(v/total for v in x)
    for _ in range(steps):
        term=y
        w=math.exp(-h);wtotal=w
        accum=[w*v for v in y]
        for k in range(1,220):
            term=tuple(math.fsum(p[i][j]*term[j] for j in range(n)) for i in range(n))
            w*=h/k;wtotal+=w
            for i in range(n):accum[i]+=w*term[i]
            if k>h and w<1e-16 and abs(1-wtotal)<2e-14:break
        else:return None
        mt=math.fsum(accum)
        if mt<=0 or abs(1-mt)>2e-12 or any(z< -1e-13 for z in accum):return None
        y=tuple(max(0.,z)/mt for z in accum)
    v=tuple(total*z for z in y)
    if abs(math.fsum(v)-total)>1e-10*total:return None
    return v


def steady(a,x):
    # Solve normalized stationary distribution plus conservation. Unique
    # stationary state exists iff the generator has exactly one closed class.
    n=len(x)
    af=[list(map(lambda z:Fraction(str(z)),row)) for row in a]
    # Rebuild each diagonal exactly from the other column entries.
    for j in range(n):af[j][j]=-sum(af[i][j] for i in range(n) if i!=j)
    p=exact_solve(af+[[1]*n],[0]*n+[1])
    if p is None or any(v<0 for v in p):return None
    total=math.fsum(x)
    return tuple(float(v)*total for v in p)


def _network(question):
    p=read_network(question)
    if not p:return None
    names,x,a,edges,t,ask=p
    label,display=request_unit(ask)
    if label is None:return None
    steady_state=bool(re.search(r"\b(?:steady-state|steady state|stationary|long-time)\b",label,re.I))
    label=re.sub(r"\b(?:steady-state|steady state|stationary|long-time)\s+","",label,flags=re.I)
    if steady_state and t is not None:return None
    if not steady_state and t is None:return None
    y=steady(a,x) if steady_state else propagate(a,x,t)
    if y is None:return None
    idx={name:i for i,name in enumerate(names)}
    totals=math.fsum(x)
    law="closed_first_order_network_"+("stationary" if steady_state else "transient")
    trace=(f"species={names}; explicit rates={tuple(sorted(edges.items()))}",f"initial SI concentrations={x}",
           f"time seconds={t}; final SI concentrations={y}",
           "closed first-order generator, nonnegative mass and concentration conservation")
    if m:=re.fullmatch(r"(?i:concentration of|fraction of|net formation rate of)\s+("+_NAME+")",label):
        species=m[1]
        if species not in idx:return None
        k=idx[species]
        if label.casefold().startswith("concentration"):return result(law+"_concentration",y[k],CONC,"mol/m^3",trace,display)
        if label.casefold().startswith("fraction"):return result(law+"_fraction",y[k]/totals,_DIMLESS,"1",trace,display)
        r=math.fsum(a[k][j]*y[j] for j in range(len(y)))
        return result(law+"_net_rate",r,RATE,"mol/m^3/s",trace,display)
    if m:=re.fullmatch(r"(?i:reaction rate|transition rate|flux)\s+(?:of\s+)?("+_NAME+r")\s*(?:->|→)\s*("+_NAME+")",label):
        key=(m[1],m[2])
        if key not in edges:return None
        return result(law+"_flux",edges[key]*y[idx[m[1]]],RATE,"mol/m^3/s",trace,display)
    return None


def find_chemical_network_models(question,choices):
    return reader(question,choices,(_network,))
