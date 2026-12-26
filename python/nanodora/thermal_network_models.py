# SPDX-License-Identifier: Apache-2.0
"""Exact steady conduction on a finite thermal-resistance graph.

Uniform slab/contact links can be arbitrarily combined in series/parallel.
Absolute boundary temperatures and external heat injections are explicit.
Exact conservation at each node and global heat balance precede matching.
"""
from fractions import Fraction as F
import re
from .resistive_network import _segments,_read,_NODE,_PAIR
from .bulk_observation_support import exact_solve
from .physics_model_support import R,POWER,physical_unit,exact_choice
from .quantity_laws import _ASK,_TEMPERATURE,_LENGTH

_KW=(-1,-2,3,1,0,0)
_WK=(1,2,-3,-1,0,0)
_COND=(1,1,-3,-1,0,0)
_AREA=(0,2,0,0,0,0)
_HEAD=re.compile(r"^(?:(?:for|given|consider)\s+)?(?:(?:an?|the)\s+)?(?:steady linear thermal resistance network|steady conductive thermal network|steady heat conduction network)(?:\s+(?:has|with|having)\s+|\s*[:,]\s*)",re.I)
_LINK=re.compile(rf"(thermal resistance|thermal conductance)\s*{_PAIR}\s*(?:=|:)\s*(.+)",re.I)
_SLAB=re.compile(rf"(?:uniform slab|conduction slab)\s*{_PAIR}\s*(?:=|:)\s*\(([^,]+),([^,]+),([^,]+)\)",re.I)
_FIXED=re.compile(rf"(?:absolute temperature|temperature) at ({_NODE})\s*(?:=|:)\s*(.+)",re.I)
_INJ=re.compile(rf"(?:heat injection|heat input) at ({_NODE})\s*(?:=|:)\s*(.+)",re.I)
_TEMP=R(_TEMPERATURE,"K","temperature")
_HEAT=R(POWER,"W","heat flow")
_RES=R(_KW,"K/W","thermal resistance")
_CON=R(_WK,"W/K","thermal conductance")

def _read_body(body):
    edges=[];fixed={};inj={}
    for s in _segments(body):
        if m:=_LINK.fullmatch(s):
            dim=_KW if m[1].casefold()=="thermal resistance" else _WK
            v=_read(m[4],dim)
            if v is None or v<=0 or m[2]==m[3]:return None
            edges.append((m[2],m[3],1/v if dim==_KW else v,s))
        elif m:=_SLAB.fullmatch(s):
            # Explicit ordered tuple (thickness, cross-sectional area,
            # constant thermal conductivity) with dimensional checks.
            d,a,k=_read(m[3],_LENGTH),_read(m[4],_AREA),_read(m[5],_COND)
            if None in (d,a,k) or min(d,a,k)<=0 or m[1]==m[2]:return None
            edges.append((m[1],m[2],k*a/d,s))
        elif m:=_FIXED.fullmatch(s):
            t=_read(m[2],_TEMPERATURE)
            if t is None or t<0 or m[1] in fixed:return None
            fixed[m[1]]=t
        elif m:=_INJ.fullmatch(s):
            power=_read(m[2],POWER)
            if power is None or m[1] in inj:return None
            inj[m[1]]=power
        else:return None
    if not 1<=len(edges)<=64:return None
    nodes=tuple(sorted({v for a,b,_,_ in edges for v in (a,b)}))
    if len(nodes)>32 or not (set(fixed)|set(inj))<=set(nodes) or set(fixed)&set(inj):return None
    return tuple(edges),nodes,fixed,inj

def _solve(edges,nodes,fixed,inj,*,physical=True):
    touched=set(fixed)
    for _ in nodes:
        for a,b,_,_ in edges:
            if a in touched or b in touched:touched.update((a,b))
    if touched!=set(nodes):return None
    unknown=[a for a in nodes if a not in fixed]
    ix={a:i for i,a in enumerate(unknown)};n=len(unknown)
    matrix=[[F(0)]*n for _ in unknown];rhs=[inj.get(a,F(0)) for a in unknown]
    for a,b,g,_ in edges:
        for u,v in ((a,b),(b,a)):
            if u not in ix:continue
            i=ix[u];matrix[i][i]+=g
            if v in ix:matrix[i][ix[v]]-=g
            else:rhs[i]+=g*fixed[v]
    if unknown:
        sol=exact_solve(tuple(map(tuple,matrix)),tuple(rhs))
        if sol is None:return None
        ts={**fixed,**dict(zip(unknown,sol))}
    else:ts=dict(fixed)
    if physical and any(t<0 for t in ts.values()):return None
    out={a:F(0) for a in nodes}
    for a,b,g,_ in edges:
        q=g*(ts[a]-ts[b]);out[a]+=q;out[b]-=q
    if any(out[a]!=inj.get(a,F(0)) for a in unknown) or sum(out.values())!=0:return None
    return ts,out

def find_thermal_network_models(question,choices):
    if not isinstance(question,str) or not 8<=len(question)<=12000:return ()
    asks=tuple(_ASK.finditer(question))
    if len(asks)!=1:return ()
    a=asks[0];given=question[:a.start()].strip().rstrip(" .;,?!:")
    h=_HEAD.match(given)
    if h is None:return ()
    try:
        obs=_read_body(given[h.end():])
        if obs is None:return ()
        edges,nodes,fixed,inj=obs
        ask=re.sub(r"^(?:the|its)\s+","",question[a.end():].strip().rstrip(" .?!"),flags=re.I)
        label,sep,rawunit=ask.partition(" in ")
        m=re.fullmatch(rf"equivalent thermal (resistance|conductance) between ({_NODE}) and ({_NODE})",label,re.I)
        if m:
            if fixed or inj or m[2]==m[3] or not {m[2],m[3]}<=set(nodes):return ()
            known={m[2]:F(1),m[3]:F(0)}
            calculated=_solve(edges,nodes,known,{},physical=False)
            if calculated is None:return ()
            ts,out=calculated;g=out[m[2]]
            if g<=0:return ()
            val,role=(1/g,_RES) if m[1].casefold()=="resistance" else (g,_CON)
            trace=("unit temperature difference excitation, no external injections",)
        else:
            calculated=_solve(edges,nodes,fixed,inj)
            if calculated is None:return ()
            ts,out=calculated;trace=()
            m=re.fullmatch(rf"(?:absolute )?temperature at ({_NODE})",label,re.I)
            if m and m[1] in ts:val,role=ts[m[1]],_TEMP
            elif (m:=re.fullmatch(rf"net outward heat flow at ({_NODE})",label,re.I)) and m[1] in out:val,role=out[m[1]],_HEAT
            elif (m:=re.fullmatch(rf"(?:net |signed )?heat flow from ({_NODE}) to ({_NODE})",label,re.I)) and m[1] in ts and m[2] in ts and m[1]!=m[2]:
                g=sum(x for a,b,x,_ in edges if {a,b}=={m[1],m[2]})
                if not g:return ()
                val,role=g*(ts[m[1]]-ts[m[2]]),_HEAT
            else:return ()
        display=physical_unit(rawunit) if sep else None
        if sep and (display is None or display.dimensions!=role.dimensions or display.offset):return ()
        v=float(val);i=exact_choice(choices,v,role,display)
        if i is None:return ()
        return ((i,"steady_thermal_network",v,role.si,(f"typed links={edges}; boundary={fixed}; injections={inj}",*trace,
          "Q_ab=G_ab(T_a-T_b), slab G=kA/L. Exact nodal heat balances and global conservation verified.",
          f"node temperatures={ts}; net outward heat flows={out}",f"derived {label}={val} {role.si}")),)
    except (ArithmeticError,ValueError,TypeError,IndexError,re.error):return ()
