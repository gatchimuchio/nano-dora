# SPDX-License-Identifier: Apache-2.0
"""Exact complex nodal analysis of arbitrary finite passive sinusoidal RLC graphs.

The graph, angular frequency, RMS phasor voltage boundaries and, optionally,
current injections are question observations. Real and imaginary equations
are solved together over rationals. Every observed branch and Kirchhoff
equation participates; singular resonances are not resolved by guesses.
"""
from fractions import Fraction as F
import math,re
from .bulk_observation_support import exact_solve
from .resistive_network import _segments,_read,_NODE,_PAIR
from .physics_model_support import R,ANGLE,ANGULAR_RATE,POWER,physical_unit,exact_choice
from .quantity_laws import _ASK,_DIMLESS,_VOLTAGE,_CURRENT,_RESISTANCE

_CAP=(-1,-2,4,0,0,2)
_IND=(1,2,-2,0,0,-2)
_HEAD=re.compile(r"^(?:(?:for|given|consider)\s+)?(?:(?:an?|the)\s+)?(?:sinusoidal steady state RMS phasor RLC network|passive AC RLC network with RMS phasors|linear AC RLC network RMS phasor model)(?:\s+(?:has|with|having)\s+|\s*[:,]\s*)",re.I)
_FREQ=re.compile(r"(?:angular frequency|omega)\s*(?:=|:)\s*(.+)",re.I)
_EDGE=re.compile(rf"(resistor|inductor|capacitor)\s*{_PAIR}\s*(?:=|:)\s*(.+)",re.I)
_FIXED=re.compile(rf"(?:RMS phasor voltage|phasor voltage|voltage phasor) at ({_NODE})\s*(?:=|:)\s*\(([^,]+),([^,]+)\)",re.I)
_INJECT=re.compile(rf"(?:RMS phasor current injection|current phasor injection) at ({_NODE})\s*(?:=|:)\s*\(([^,]+),([^,]+)\)",re.I)
_Z=(F(0),F(0))
_V=R(_VOLTAGE,"V","voltage")
_I=R(_CURRENT,"A","current")
_P=R(POWER,"W","power")
_Q=R(POWER,"W","reactive power")
_TH=R(ANGLE,"rad","phase")
_ADM={"resistor":_RESISTANCE,"capacitor":_CAP,"inductor":_IND}

def _add(x,y):
    return x[0]+y[0],x[1]+y[1]
def _sub(x,y):
    return x[0]-y[0],x[1]-y[1]
def _mul(x,y):
    return x[0]*y[0]-x[1]*y[1],x[0]*y[1]+x[1]*y[0]
def _conj(x):
    return x[0],-x[1]
def _sq(x):
    return x[0]**2+x[1]**2

def _read_phasor(m,dim):
    a,b=_read(m[2],dim),_read(m[3],dim)
    return None if a is None or b is None else (a,b)

def _observations(body):
    w=None;raw=[];fixed={};inj={}
    for s in _segments(body):
        if m:=_FREQ.fullmatch(s):
            if w is not None:return None
            w=_read(m[1],ANGULAR_RATE)
            if w is None or w<=0:return None
        elif m:=_EDGE.fullmatch(s):
            kind,a,b=m[1].casefold(),m[2],m[3]
            v=_read(m[4],_ADM[kind])
            if a==b or v is None or v<=0:return None
            raw.append((kind,a,b,v))
        elif m:=_FIXED.fullmatch(s):
            p=_read_phasor(m,_VOLTAGE)
            if p is None or m[1] in fixed:return None
            fixed[m[1]]=p
        elif m:=_INJECT.fullmatch(s):
            p=_read_phasor(m,_CURRENT)
            if p is None or m[1] in inj:return None
            inj[m[1]]=p
        else:return None
    if w is None or not 1<=len(raw)<=64 or not fixed:return None
    nodes=sorted({n for _,a,b,_ in raw for n in (a,b)})
    if len(nodes)>24 or not (set(fixed)|set(inj))<=set(nodes) or set(fixed)&set(inj):return None
    # All vertices must belong to a component anchored by a known voltage.
    reachable=set(fixed)
    for _ in nodes:
        for _,a,b,_ in raw:
            if a in reachable or b in reachable:reachable.update((a,b))
    if set(nodes)!=reachable:return None
    edges=[]
    for kind,a,b,v in raw:
        y=(1/v,F(0)) if kind=="resistor" else (F(0),w*v) if kind=="capacitor" else (F(0),-1/(w*v))
        edges.append((a,b,y))
    return w,tuple(raw),tuple(edges),tuple(nodes),fixed,inj

def _solve(edges,nodes,fixed,inj):
    unknown=[a for a in nodes if a not in fixed]
    ix={a:i for i,a in enumerate(unknown)};n=len(unknown)
    # Complex equation A v = b expanded as [ReA -ImA; ImA ReA].
    matrix=[[_Z]*n for _ in unknown];rhs=[inj.get(a,_Z) for a in unknown]
    for a,b,y in edges:
        for u,v in ((a,b),(b,a)):
            if u not in ix:continue
            i=ix[u];matrix[i][i]=_add(matrix[i][i],y)
            if v in fixed:rhs[i]=_add(rhs[i],_mul(y,fixed[v]))
            else:
                j=ix[v];matrix[i][j]=_sub(matrix[i][j],y)
    if n:
        # exact_solve accepts at most 32 real unknowns.
        if n>16:return None
        real=tuple(tuple(y[0] for y in row)+tuple(-y[1] for y in row) for row in matrix)
        imag=tuple(tuple(y[1] for y in row)+tuple(y[0] for y in row) for row in matrix)
        vector=tuple(y[0] for y in rhs)+tuple(y[1] for y in rhs)
        sol=exact_solve(real+imag,vector)
        if sol is None:return None
        volt={**fixed,**{a:(sol[i],sol[i+n]) for a,i in ix.items()}}
    else:volt=dict(fixed)
    outward={a:_Z for a in nodes};powers=_Z
    for a,b,y in edges:
        delta=_sub(volt[a],volt[b]);i=_mul(y,delta)
        outward[a]=_add(outward[a],i);outward[b]=_sub(outward[b],i)
        powers=_add(powers,_mul(delta,_conj(i)))
    if any(outward[a]!=inj.get(a,_Z) for a in unknown):return None
    supplied=_Z
    for a in (*fixed,*inj):
        supplied=_add(supplied,_mul(volt[a],_conj(outward[a])))
    if powers!=supplied or powers[0]<0:return None
    return volt,outward,powers

def _project(text,phasor,dim):
    if text=="real part":return phasor[0],dim
    if text=="imaginary part":return phasor[1],dim
    if text=="magnitude":return math.hypot(float(phasor[0]),float(phasor[1])),dim
    if text=="phase" and phasor!=_Z:return math.atan2(float(phasor[1]),float(phasor[0])),_TH
    return None

def _request(ask,edges,volt,outward,powers):
    m=re.fullmatch(rf"(real part|imaginary part|magnitude|phase) of voltage phasor at ({_NODE})",ask,re.I)
    if m and m[2] in volt:return _project(m[1].casefold(),volt[m[2]],_V)
    m=re.fullmatch(rf"(real part|imaginary part|magnitude|phase) of net outward current phasor at ({_NODE})",ask,re.I)
    if m and m[2] in outward:return _project(m[1].casefold(),outward[m[2]],_I)
    m=re.fullmatch(rf"(real part|imaginary part|magnitude|phase) of current phasor from ({_NODE}) to ({_NODE})",ask,re.I)
    if m and m[2] in volt and m[3] in volt and m[2]!=m[3]:
        y=_Z;matched=False
        for a,b,v in edges:
            if {a,b}=={m[2],m[3]}:y=_add(y,v);matched=True
        if matched:return _project(m[1].casefold(),_mul(y,_sub(volt[m[2]],volt[m[3]])),_I)
    if ask.casefold() in ("total real power dissipated","total average real power","total real power"):
        return powers[0],_P
    if ask.casefold()=="total reactive power":return powers[1],_Q
    if ask.casefold()=="total apparent power":return math.hypot(float(powers[0]),float(powers[1])),_P
    return None

def find_ac_network_models(question,choices):
    if not isinstance(question,str) or not 8<=len(question)<=12000:return ()
    asks=tuple(_ASK.finditer(question))
    if len(asks)!=1:return ()
    a=asks[0];given=question[:a.start()].strip().rstrip(" .;,?!:")
    h=_HEAD.match(given)
    if h is None:return ()
    try:
        obs=_observations(given[h.end():])
        if obs is None:return ()
        w,raw,edges,nodes,fixed,inj=obs
        found=_solve(edges,nodes,fixed,inj)
        if found is None:return ()
        volt,outward,powers=found
        ask=re.sub(r"^(?:the|its)\s+","",question[a.end():].strip().rstrip(" .?!"),flags=re.I)
        label,sep,rawunit=ask.partition(" in ")
        wanted=_request(label,edges,volt,outward,powers)
        if wanted is None:return ()
        val,role=wanted;val=float(val)
        display=physical_unit(rawunit) if sep else None
        if sep and (display is None or display.dimensions!=role.dimensions or display.offset):return ()
        index=exact_choice(choices,val,role,display)
        if index is None:return ()
        return ((index,"exact_ac_network",val,role.si,(f"omega={w} rad/s; RMS complex phasors (real,imaginary)",
          f"components={raw}; fixed voltages={fixed}; injected currents={inj}",
          "Y_R=1/R; Y_L=-j/(omega L); Y_C=j omega C; exact complex KCL and source/load complex power balance",
          f"verified voltages={volt}; net outward currents={outward}; total complex power={powers}",f"derived {label}={val:.17g} {role.si}")),)
    except (ArithmeticError,ValueError,TypeError,IndexError,re.error):return ()
