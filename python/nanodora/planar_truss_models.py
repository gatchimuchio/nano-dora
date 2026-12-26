# SPDX-License-Identifier: Apache-2.0
"""Exact planar pin-jointed static truss analysis from a complete finite graph.

Unnormalized member direction vectors retain rational coordinates. Solve
member force-per-length coefficients and support reactions by exact joint
equilibrium; determine the signed tension only after all residuals vanish.
"""
import math,re
from fractions import Fraction as F
from .resistive_network import _segments,_read,_NODE,_PAIR
from .bulk_observation_support import exact_solve
from .physics_model_support import R,physical_unit,exact_choice
from .quantity_laws import _ASK,_LENGTH,_FORCE

_HEAD=re.compile(r"^(?:(?:for|given|consider)\s+)?(?:(?:an?|the)\s+)?(?:complete planar ideal pin jointed truss static equilibrium|complete statically determinate planar pin-jointed truss|ideal two dimensional pin jointed truss with all loads and supports specified)(?:\s+(?:has|with|having)\s+|\s*[:,]\s*)",re.I)
_JOINT=re.compile(rf"joint ({_NODE})\s*(?:=|:)\s*\(([^,]+),([^,]+)\)",re.I)
_LOAD=re.compile(rf"applied force at ({_NODE})\s*(?:=|:)\s*\(([^,]+),([^,]+)\)",re.I)
_MEMBER=re.compile(rf"member\s*{_PAIR}",re.I)
_SUPPORT=re.compile(rf"(x|y) support reaction at ({_NODE})",re.I)
_FORCE_R=R(_FORCE,"N","force")

def _observations(body):
    joints={};loads={};members=[];supports=[]
    for s in _segments(body):
        if m:=_JOINT.fullmatch(s):
            x,y=_read(m[2],_LENGTH),_read(m[3],_LENGTH)
            if x is None or y is None or m[1] in joints:return None
            joints[m[1]]=(x,y)
        elif m:=_LOAD.fullmatch(s):
            x,y=_read(m[2],_FORCE),_read(m[3],_FORCE)
            if x is None or y is None or m[1] in loads:return None
            loads[m[1]]=(x,y)
        elif m:=_MEMBER.fullmatch(s):
            edge=tuple(sorted((m[1],m[2])))
            if edge[0]==edge[1] or edge in members:return None
            members.append(edge)
        elif m:=_SUPPORT.fullmatch(s):
            key=(m[1].casefold(),m[2])
            if key in supports:return None
            supports.append(key)
        else:return None
    if not 2<=len(joints)<=24 or len(members)+len(supports)>32 or not members or len(set(joints.values()))!=len(joints):return None
    if not (set(loads)|{a for a,b in members}|{b for a,b in members}|{n for _,n in supports})<=set(joints):return None
    seen={next(iter(joints))}
    for _ in joints:
        for a,b in members:
            if a in seen or b in seen:seen.update((a,b))
    if seen!=set(joints):return None
    return joints,loads,tuple(members),tuple(supports)

def _solve(joints,loads,members,supports):
    ix={a:i for i,a in enumerate(joints)}
    n=len(members)+len(supports)
    # Unique mechanical equilibrium must also have enough independent
    # constraints to prevent a free first-order mechanism (rank transpose).
    if n!=2*len(joints):return None
    rows=[[F(0)]*n for _ in range(2*len(joints))]
    rhs=[]
    for a in joints:rhs.extend(-v for v in loads.get(a,(F(0),F(0))))
    lengths={}
    for i,(a,b) in enumerate(members):
        dx,dy=(v-u for u,v in zip(joints[a],joints[b]));lengths[a,b]=(dx,dy)
        for k,t in enumerate((dx,dy)):
            rows[2*ix[a]+k][i]=t
            rows[2*ix[b]+k][i]=-t
    for i,(axis,a) in enumerate(supports,len(members)):
        rows[2*ix[a]+(axis=="y")][i]=F(1)
    sol=exact_solve(tuple(map(tuple,rows)),tuple(rhs))
    if sol is None:return None
    axial={ab:float(v)*math.hypot(*(float(t) for t in lengths[ab])) for ab,v in zip(members,sol)}
    reaction=dict(zip(supports,sol[len(members):]))
    return sol,axial,reaction

def find_planar_truss_models(question,choices):
    if not isinstance(question,str) or not 8<=len(question)<=12000:return ()
    asks=tuple(_ASK.finditer(question))
    if len(asks)!=1:return ()
    request=asks[0];source=question[:request.start()].strip().rstrip(" .;,?!:")
    h=_HEAD.match(source)
    if h is None:return ()
    try:
        obs=_observations(source[h.end():])
        if obs is None:return ()
        j,l,m,s=obs;result=_solve(j,l,m,s)
        if result is None:return ()
        coefficients,axial,reactions=result
        ask=re.sub(r"^(?:the|its)\s+","",question[request.end():].strip().rstrip(" .?!"),flags=re.I)
        label,sep,raw=ask.partition(" in ")
        if q:=re.fullmatch(rf"(signed tension|axial force magnitude) of member\s*{_PAIR}",label,re.I):
            edge=tuple(sorted((q[2],q[3])))
            if edge not in axial:return ()
            value=axial[edge] if q[1].casefold()=="signed tension" else abs(axial[edge])
        elif q:=_SUPPORT.fullmatch(label):
            key=(q[1].casefold(),q[2])
            if key not in reactions:return ()
            value=float(reactions[key])
        else:return ()
        display=physical_unit(raw) if sep else None
        if sep and (display is None or display.dimensions!=_FORCE or display.offset):return ()
        i=exact_choice(choices,value,_FORCE_R,display)
        if i is None:return ()
        return ((i,"exact_planar_truss_joint_equilibrium",value,"N",(
          f"joints={j}; known force vectors={l}; members={m}; supports={s}",
          "positive member tension pulls each joint toward its adjacent joint; independent signed support directions",
          f"unique exact force-per-length coefficients and reactions={coefficients}; every joint residual zero",
          f"signed axial tensions={axial}; support reactions={reactions}",f"derived {label}={value:.17g} N")),)
    except (ArithmeticError,ValueError,TypeError,IndexError,re.error):return ()
