# SPDX-License-Identifier: Apache-2.0
"""Explicit finite vector electrodynamics and relativistic momentum models."""
import math
import re
from fractions import Fraction as F
from .physics_model_support import R,physical_quantity,physical_unit,exact_choice,FIELD_B,POWER
from .quantity_laws import _QTY,_number,_ASK,Unit,_DIMLESS,_LENGTH,_SPEED,_VOLTAGE,_ENERGY,_MASS,_FORCE,_CURRENT
from .composed_quantity_laws import _CHARGE,_FIELD,_MOMENTUM
from .quantum_inference import _split

C=299792458.
KC=8.9875517923e9
MU0_OVER2PI=2e-7

_COORD_HEAD=re.compile(r"(?:(?:for|given|consider)\s+)?(?:(?:an?|the)\s+)?(point charge configuration in vacuum|"
                       r"configuration of point charges in vacuum|parallel infinitely long straight wires along the z axis in vacuum|"
                       r"configuration of infinite straight wires parallel to the z axis in vacuum)"
                       r"(?:\s+(?:has|with|having)\s+|\s*[:,]\s*)",re.I)
_CHARGE_POS=re.compile(r"(?:point charge|charge|q)\s*(\d{1,2})\s*(?:=|:)\s*(.*?)\s+at\s+(.+)",re.I)
_WIRE_POS=re.compile(r"(?:wire current|current|I)\s*(\d{1,2})\s*(?:=|:)\s*(.*?)\s+at\s+(.+)",re.I)
_OBS=re.compile(r"(?:observation point|field point|probe position)\s*(?:=|:)\s*(.+)",re.I)
_TEST=re.compile(r"(?:test charge magnitude and sign|test charge|probe charge)\s*(?:=|:)\s*(.+)",re.I)
_FORCE_HEAD=re.compile(r"(?:(?:for|given|consider)\s+)?(?:(?:an?|the)\s+)?(?:charged particle in instantaneous uniform electromagnetic fields|"
                       r"Lorentz force model for a charged particle)(?:\s+(?:has|with|having)\s+|\s*[:,]\s*)",re.I)
_FOUR_HEAD=re.compile(r"(?:(?:for|given|consider)\s+)?(?:(?:an?|the)\s+)?(?:collection of future-directed particle four-momenta in coordinate order "
                      r"\(E/c,\s*p_x,\s*p_y,\s*p_z\)|system of particles with explicit four-momenta \(E/c,\s*px,\s*py,\s*pz\))"
                      r"(?:\s+(?:has|with|having)\s+|\s*[:,]\s*)",re.I)
_FOUR_VECTOR=re.compile(r"(?:four-momentum|momentum|p)\s*(\d{1,2})\s*(?:=|:)\s*(.+)",re.I)

def _qty(raw,dims):
    p=physical_quantity(raw,dims)
    if p is None:
        raise ValueError("invalid quantity")
    return p[0]

def _vector(raw,n,dims,read=physical_unit):
    m=re.fullmatch(r"\s*[\[(](.*)[\])]\s*(.+)",raw,re.S)
    if not m:
        raise ValueError("explicit vector plus shared unit required")
    u=read(m[2])
    if u is None or u.dimensions!=dims or u.offset:
        raise ValueError("vector dimensional mismatch")
    fields=_split(m[1])
    if len(fields)!=n:
        raise ValueError("wrong vector size")
    values=[]
    for fld in fields:
        p=_QTY.fullmatch(fld)
        if p is None or p["unit"] is not None:
            raise ValueError("numeric vector entries with one shared unit")
        value=float(_number(p["number"])[0]*u.scale)
        if not math.isfinite(value) or abs(value)>1e90:
            raise ValueError("unsupported value")
        values.append(value)
    return tuple(values)

def _sub(a,b):
    return tuple(x-y for x,y in zip(a,b))

def _dot(a,b):
    return math.fsum(x*y for x,y in zip(a,b))

def _cross(a,b):
    return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])

def _scale(a,b):
    return tuple(x*b for x in a)

def _sum(vs,n):
    return tuple(math.fsum(v[i] for v in vs) for i in range(n))

def _body(question,head):
    if not isinstance(question,str) or len(question)>12000:
        return None
    asks=tuple(_ASK.finditer(question))
    if len(asks)!=1:
        return None
    a=asks[0]
    given=question[:a.start()].strip().rstrip(" .?!;")
    h=head.match(given)
    if h is None:
        return None
    request=re.sub(r"^(?:the|its)\s+","",question[a.end():].strip().rstrip(" .?!"),flags=re.I)
    name,sep,u=request.partition(" in ")
    return h[1] if h.lastindex else "",given[h.end():],name.casefold(),u if sep else None

def _finish(choices,value,dims,si,unitname,law,trace):
    display=physical_unit(unitname) if unitname else None
    if unitname and (display is None or display.dimensions!=dims or display.offset):
        return ()
    i=exact_choice(choices,value,R(dims,si,"output"),display)
    return ((i,law,value,si,trace),) if i is not None else ()

def _component(request,phrase,vec):
    x=re.fullmatch(rf"(?:{phrase})\s+([xyz])(?:[- ]component)?|([xyz])[- ]component of (?:the )?(?:{phrase})",request)
    if x is not None:
        axis=x[1] or x[2]
        ix="xyz".index(axis)
        if ix>=len(vec):
            return 0. if len(vec)==2 and ix==2 else None
        return vec[ix]
    if request in {phrase+" magnitude",phrase+" strength","magnitude of the "+phrase,"magnitude of "+phrase}:
        return math.hypot(*vec)
    return None


def find_vector_sources(question,choices):
    parsed=_body(question,_COORD_HEAD)
    if parsed is None:
        return ()
    header,body,request,unitname=parsed
    wires="wire" in header.casefold()
    n=2 if wires else 3
    sources={};obs=None;test=None
    try:
        for part in _split(body,";"):
            if m:=(_WIRE_POS if wires else _CHARGE_POS).fullmatch(part):
                i=int(m[1])
                if i in sources or len(sources)>=32:
                    return ()
                sources[i]=(_qty(m[2],_CURRENT if wires else _CHARGE),_vector(m[3],n,_LENGTH))
            elif m:=_OBS.fullmatch(part):
                if obs is not None:
                    return ()
                obs=_vector(m[1],n,_LENGTH)
            elif not wires and (m:=_TEST.fullmatch(part)):
                if test is not None:
                    return ()
                test=_qty(m[1],_CHARGE)
            else:
                return ()
        if not sources or len({pos for amp,pos in sources.values()})!=len(sources):
            return ()
        if not wires and request in {"total electrostatic potential energy","electrostatic potential energy of charge configuration"}:
            if obs is not None or test is not None:
                return ()
            data=list(sources.values())
            value=math.fsum(KC*q1*q2/math.hypot(*_sub(p1,p2))
                            for i,(q1,p1) in enumerate(data) for q2,p2 in data[i+1:])
            dims,si,law=_ENERGY,"J","pairwise_electrostatic_energy"
            trace=("U=Σ_(i<j) k q_i q_j/r_ij",)
        else:
            if obs is None or (wires and test is not None):
                return ()
            contributions=[];potentials=[]
            for amp,pos in sources.values():
                d=_sub(obs,pos)
                r=math.hypot(*d)
                if r==0:
                    return ()
                if wires:
                    contributions.append((-MU0_OVER2PI*amp*d[1]/r**2,MU0_OVER2PI*amp*d[0]/r**2))
                else:
                    contributions.append(_scale(d,KC*amp/r**3))
                    potentials.append(KC*amp/r)
            vector=_sum(contributions,n)
            if wires:
                value=_component(request,"magnetic field",vector)
                dims,si,law=FIELD_B,"T","parallel_straight_wire_biot_savart"
                trace=("B_i=(μ0/2π) I_i (z_hat×r_i)/r_i²","signed currents along +z",f"B={vector}")
            elif request in {"electric potential","electrostatic potential","potential relative to infinity","electric potential relative to infinity"} and test is None:
                value=math.fsum(potentials)
                dims,si,law=_VOLTAGE,"V","coulomb_potential_superposition"
                trace=("φ=Σ k q_i/r_i with zero at infinity",)
            elif test is not None:
                if request in {"test charge potential energy","potential energy of test charge"}:
                    value=test*math.fsum(potentials)
                    dims,si,law=_ENERGY,"J","test_charge_energy"
                    trace=("U=q_test Σ k q_i/r_i",)
                else:
                    force=_scale(vector,test)
                    value=_component(request,"force on test charge",force)
                    dims,si,law=_FORCE,"N","test_charge_vector_force"
                    trace=("F=q_test Σ k q_i r_i/r_i³",f"F={force}")
            else:
                value=_component(request,"electric field",vector)
                dims,si,law=_FIELD,"V/m","coulomb_vector_superposition"
                trace=("E=Σ k q_i r_i/r_i³",f"E={vector}")
            if value is None:
                return ()
        source_trace=tuple(f"source {i}: strength={amp}; location={pos} m" for i,(amp,pos) in sources.items())
        obs_trace=() if obs is None else (f"observation position={obs} m",)
        if test is not None:
            obs_trace+=(f"test charge={test} C",)
        return _finish(choices,value,dims,si,unitname,law,source_trace+obs_trace+trace)
    except (ValueError,ArithmeticError,TypeError,IndexError):
        return ()


def find_lorentz_vectors(question,choices):
    p=_body(question,_FORCE_HEAD)
    if p is None:
        return ()
    _,body,request,unitname=p
    fields={}
    roles={"charge":_CHARGE,"velocity":_SPEED,"electric field":_FIELD,"magnetic field":FIELD_B}
    try:
        for part in _split(body,";"):
            m=re.fullmatch(r"(charge|velocity|electric field|magnetic field)\s*[:=]\s*(.+)",part,re.I)
            if m is None or (k:=m[1].casefold()) in fields:
                return ()
            fields[k]=_qty(m[2],roles[k]) if k=="charge" else _vector(m[2],3,roles[k])
        if set(fields)!=set(roles):
            return ()
        q,v,e,b=(fields[k] for k in ("charge","velocity","electric field","magnetic field"))
        if math.hypot(*v)>=C:
            return ()
        force=tuple(q*(x+y) for x,y in zip(e,_cross(v,b)))
        if request in {"instantaneous power","power supplied to charge","instantaneous power delivered to particle"}:
            value=q*_dot(e,v)
            dims,si,formula=POWER,"W","P=q E·v"
        else:
            value=_component(request,"lorentz force",force)
            if value is None:
                return ()
            dims,si,formula=_FORCE,"N","F=q(E+v×B)"
        return _finish(choices,value,dims,si,unitname,"instantaneous_lorentz_vector",
                       (f"q={q}; v={v}; E={e}; B={b}",formula,f"F={force}"))
    except (ValueError,ArithmeticError,TypeError,IndexError):
        return ()


_REL_UNIT={}
for prefix,mult in (("",1),("k",10**3),("M",10**6),("G",10**9),("T",10**12)):
    ene=F("1.602176634e-19")*mult
    _REL_UNIT[prefix+"eV"]=Unit(_ENERGY,ene)
    _REL_UNIT[prefix+"eV/c"]=Unit(_MOMENTUM,ene/F(299792458))
    _REL_UNIT[prefix+"eV/c^2"]=Unit(_MASS,ene/F(299792458)**2)

def _rel_unit(raw):
    raw=raw.strip().replace("²","^2")
    return _REL_UNIT.get(raw) or physical_unit(raw)

def _rel_match(choices,value,dims,requested):
    display=_rel_unit(requested) if requested else None
    if requested and (display is None or display.dimensions!=dims):
        return None
    hits=[]
    for i,choice in enumerate(choices):
        m=_QTY.fullmatch(choice.strip())
        if m is None:
            return None
        u=_rel_unit(m["unit"]) if m["unit"] else display
        if u is None and not m["unit"] and dims==_DIMLESS:
            u=Unit(_DIMLESS,F(1))
        if u is None:
            return None
        if u.dimensions!=dims:
            continue
        x,precision=_number(m["number"])
        candidate=float(x*u.scale)
        tol=max(abs(value)*1e-9,min(abs(value)*.015,float(precision*u.scale)),0)
        if abs(candidate-value)<=tol:
            hits.append(i)
    return hits[0] if len(hits)==1 else None

def _mass_energy(momentum):
    et=momentum[0]
    mag=math.hypot(*momentum[1:])
    if et<=0 or mag>et+1e-10*et:
        raise ValueError("not future timelike or null")
    return C*math.sqrt(max(0.,(et-mag)*(et+mag)))

def find_four_momentum(question,choices):
    parsed=_body(question,_FOUR_HEAD)
    if parsed is None:
        return ()
    _,body,request,unitname=parsed
    ps={};beta=None
    try:
        for part in _split(body,";"):
            if m:=_FOUR_VECTOR.fullmatch(part):
                k=int(m[1])
                if k in ps or len(ps)>=32:
                    return ()
                vector=_vector(m[2],4,_MOMENTUM,_rel_unit)
                _mass_energy(vector)
                ps[k]=vector
            elif m:=re.fullmatch(r"(?:frame boost beta along x|boost beta along x)\s*[:=]\s*(.+)",part,re.I):
                if beta is not None:
                    return ()
                beta=_qty(m[1],_DIMLESS)
                if abs(beta)>=1:
                    return ()
            else:
                return ()
        if not ps:
            return ()
        total=_sum(tuple(ps.values()),4)
        invariant=_mass_energy(total)
        if request.startswith("boosted "):
            if beta is None:
                return ()
            gamma=1/math.sqrt(1-beta*beta)
            et=gamma*(total[0]-beta*total[1])
            px=gamma*(total[1]-beta*total[0])
            event=(et,px,total[2],total[3])
            check=_mass_energy(event)
            if abs(check-invariant)>max(1e-40,1e-7*invariant):
                return ()
            options={"boosted total energy":(et*C,_ENERGY,"J"),"boosted energy":(et*C,_ENERGY,"J"),
                     "boosted x momentum":(px,_MOMENTUM,"kg m/s"),"boosted total momentum magnitude":(math.hypot(*event[1:]),_MOMENTUM,"kg m/s")}
            if request not in options:
                return ()
            value,dims,si=options[request]
            trace=(f"sum p_i={total} kg m/s",f"boost β={beta}; γ={gamma}; p'={event}","invariant mass checked before/after boost")
        else:
            if beta is not None:
                return ()
            options={"invariant mass":(invariant/C**2,_MASS,"kg"),"invariant mass energy":(invariant,_ENERGY,"J"),
                     "center-of-momentum energy":(invariant,_ENERGY,"J"),"center-of-mass energy":(invariant,_ENERGY,"J"),
                     "total energy":(total[0]*C,_ENERGY,"J"),"total momentum magnitude":(math.hypot(*total[1:]),_MOMENTUM,"kg m/s"),
                     "center-of-momentum x velocity":(C*total[1]/total[0],_SPEED,"m/s")}
            if request not in options:
                return ()
            value,dims,si=options[request]
            trace=(f"sum p_i={total} kg m/s","M²c²=(Σ E/c)²−|Σp|²")
        i=_rel_match(choices,value,dims,unitname)
        return ((i,"finite_relativistic_four_momentum",value,si,tuple(f"p{k}={x} kg m/s" for k,x in ps.items())+trace),) if i is not None else ()
    except (ValueError,ArithmeticError,TypeError,KeyError,IndexError):
        return ()
