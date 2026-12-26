# SPDX-License-Identifier: Apache-2.0
"""Exact nodal analysis on an explicitly described passive resistor graph.

The resistor endpoints are observed graph vertices. Kirchhoff conservation
supplies a rational linear system, solved by elimination and verified
against every row before any candidate comparison. No graph topology,
ground, boundary voltage, or component value is guessed.
"""
from fractions import Fraction as F
import re
import math
from .physics_model_support import R,physical_unit,target_request,exact_choice
from .quantity_laws import _QTY,_number,_RESISTANCE,_VOLTAGE,_CURRENT,_ASK
from .physics_model_support import POWER

_NODE=r"[A-Za-z][A-Za-z0-9_]{0,11}|[0-9]{1,3}"
_PAIR=rf"\(\s*({_NODE})\s*,\s*({_NODE})\s*\)"
_EDGE=re.compile(rf"(?:resistor\s*|R\s*|resistance\s*){_PAIR}\s*(?:=|:)\s*(.+)",re.I)
_BOUNDARY=re.compile(rf"(?:voltage|potential)\s+at\s+({_NODE})\s*(?:=|:)\s*(.+)",re.I)
_REQ_EQ=re.compile(rf"equivalent resistance between\s+({_NODE})\s+and\s+({_NODE})",re.I)
_REQ_POT=re.compile(rf"(?:voltage|potential)\s+at\s+({_NODE})",re.I)
_REQ_CURRENT=re.compile(rf"(?:net|total) current (?:from|leaving)\s+({_NODE})",re.I)
_REQ_BRANCH=re.compile(rf"(?:signed |total )?current from\s+({_NODE})\s+to\s+({_NODE})",re.I)
_HEAD=re.compile(r"(?:(?:for|given|consider)\s+)?(?:(?:an?|the)\s+)?(?:passive resistor network|DC resistor network|ideal resistor network)(?:\s+(?:has|with|having)\s+|\s*[:,]\s*)",re.I)

def _read(raw,dims):
    m=_QTY.fullmatch(raw.strip())
    if not m or not m["unit"]:
        return None
    unit=physical_unit(m["unit"])
    if unit is None or unit.dimensions!=dims or unit.offset:
        return None
    val=_number(m["number"])[0]*unit.scale
    return val if abs(val)<=10**50 and (not val or abs(val)>=F(1,10**50)) else None

def _segments(body):
    # Delimiters inside endpoint parentheses cannot separate clauses.
    parts=[]; start=depth=0
    for i,c in enumerate(body):
        if c=="(":
            depth+=1
        elif c==")":
            depth-=1
            if depth<0:
                raise ValueError("malformed endpoints")
        elif c in ";," and depth==0:
            parts.append(body[start:i].strip())
            start=i+1
    if depth:
        raise ValueError("malformed endpoints")
    parts.append(body[start:].strip())
    return tuple(re.sub(r"^and\s+","",p,flags=re.I) for p in parts)


def _observations(body):
    edges=[]; fixed={}
    for raw in _segments(body):
        if m:=_EDGE.fullmatch(raw):
            a,b=m[1],m[2]
            r=_read(m[3],_RESISTANCE)
            if a==b or r is None or r<=0:
                return None
            edges.append((a,b,r))
        elif m:=_BOUNDARY.fullmatch(raw):
            node=m[1]
            voltage=_read(m[2],_VOLTAGE)
            if node in fixed or voltage is None:
                return None
            fixed[node]=voltage
        else:
            return None
    if not 1<=len(edges)<=64:
        return None
    nodes=sorted({a for a,b,r in edges}|{b for a,b,r in edges})
    if len(nodes)>32 or not set(fixed)<=set(nodes):
        return None
    connected={nodes[0]}
    for _ in nodes:
        for a,b,r in edges:
            if a in connected or b in connected:
                connected.update((a,b))
    if len(connected)!=len(nodes):
        return None
    return tuple(edges),fixed,tuple(nodes)


def _solve_linear(matrix,rhs):
    n=len(matrix)
    d=[[F(m) for m in row]+[F(r)] for row,r in zip(matrix,rhs)]
    for k in range(n):
        j=next((j for j in range(k,n) if d[j][k]),None)
        if j is None:
            raise ValueError("singular nodal matrix")
        d[j],d[k]=d[k],d[j]
        pivot=d[k][k]
        d[k]=[x/pivot for x in d[k]]
        for j in range(n):
            if j!=k and (ratio:=d[j][k]):
                d[j]=[a-ratio*b for a,b in zip(d[j],d[k])]
    solution=tuple(row[-1] for row in d)
    if any(sum(a*b for a,b in zip(row,solution))!=r for row,r in zip(matrix,rhs)):
        raise ValueError("failed Kirchhoff residual")
    return solution


def _nodal(edges,nodes,fixed,injections):
    interior=tuple(v for v in nodes if v not in fixed)
    ix={v:i for i,v in enumerate(interior)}
    n=len(ix)
    matrix=[[F(0) for _ in range(n)] for _ in range(n)]
    rhs=[F(injections.get(a,0)) for a in interior]
    for a,b,r in edges:
        g=1/r
        for u,v in ((a,b),(b,a)):
            if u not in ix:
                continue
            i=ix[u]
            matrix[i][i]+=g
            if v in fixed:
                rhs[i]+=g*fixed[v]
            else:
                matrix[i][ix[v]]-=g
    volts={**fixed,**dict(zip(interior,_solve_linear(matrix,rhs)))}
    net={n:F(0) for n in nodes}
    for a,b,r in edges:
        flow=(volts[a]-volts[b])/r
        net[a]+=flow;net[b]-=flow
    if any(net[n]!=injections.get(n,0) for n in interior):
        raise ValueError("KCL failed")
    power=sum((volts[a]-volts[b])**2/r for a,b,r in edges)
    if power!=sum(net[n]*volts[n] for n in nodes):
        raise ValueError("power conservation failed")
    return volts,net,power


def find_resistive_network(question,choices):
    if not isinstance(question,str) or len(question)>12000:
        return ()
    asks=tuple(_ASK.finditer(question))
    if len(asks)!=1:
        return ()
    m=asks[0]
    given=question[:m.start()].strip().rstrip(" .,;:?")
    request=re.sub(r"^(?:the|its)\s+","",question[m.end():].strip().rstrip(" .?!"),flags=re.I)
    req,sep,units=request.partition(" in ")
    head=_HEAD.match(given)
    if head is None:
        return ()
    try:
        observed=_observations(given[head.end():])
        if observed is None:
            return ()
        edges,fixed,nodes=observed
        if match:=_REQ_EQ.fullmatch(req):
            a,b=match[1],match[2]
            if a==b or a not in nodes or b not in nodes or fixed:
                return ()
            volts,net,power=_nodal(edges,nodes,{b:F(0)},{a:F(1)})
            out=volts[a]
            if net[a]!=1 or net[b]!=-1 or out!=power or out<=0:
                return ()
            dims,si,law=_RESISTANCE,"Ω","test current 1 A; R_eq=(V_a−V_b)/I"
        else:
            if not fixed:
                return ()
            volts,net,power=_nodal(edges,nodes,fixed,{})
            if match:=_REQ_POT.fullmatch(req):
                out=volts[match[1]]
                dims,si,law=_VOLTAGE,"V","unique node solution"
            elif match:=_REQ_CURRENT.fullmatch(req):
                out=net[match[1]]
                dims,si,law=_CURRENT,"A","sum of outward resistor currents"
            elif match:=_REQ_BRANCH.fullmatch(req):
                a,b=match[1],match[2]
                rs=[r for x,y,r in edges if {x,y}=={a,b}]
                if len(rs)!=1 and not (rs and req.casefold().startswith("total current")):
                    return ()
                out=sum((volts[a]-volts[b])/r for r in rs)
                dims,si,law=_CURRENT,"A","I_ab=sum((V_a−V_b)/R_ab)"
            elif req.casefold() in {"total dissipated power","total power dissipated","total power dissipation"}:
                out=power
                dims,si,law=POWER,"W","Σ (V_a−V_b)²/R_ab = Σ V_a I_a"
            else:
                return ()
        role=R(dims,si,"output")
        display=physical_unit(units) if sep else None
        if sep and (display is None or display.dimensions!=dims or display.offset):
            return ()
        value=float(out)
        i=exact_choice(choices,value,role,display)
        if i is None:
            return ()
        trace=tuple(f"R({a},{b})={r} Ω" for a,b,r in edges)+tuple(
            f"V({a})={volts[a]} V; outward current={net[a]} A" for a in nodes)+(
            "Kirchhoff equations and power balance verified exactly",law,f"value={out} {si}")
        return ((i,"resistive_network_nodal",value,si,trace),)
    except (ArithmeticError,ValueError,TypeError,KeyError):
        return ()
