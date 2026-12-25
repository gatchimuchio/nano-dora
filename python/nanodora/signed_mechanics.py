# SPDX-License-Identifier: Apache-2.0
"""Signed one-dimensional mechanical models with explicit state and target.

Kinematic equations coordinate the same initial/final state. Degenerate or
multivalued paths do not assign guessed signs or times. Collisions require all
initial masses and velocities and an explicit collision model.
"""
import math
import re

from .finite_science_units import Value,quantity,unit,match,_TIME
from .quantity_laws import _LENGTH,_SPEED,_ACCELERATION,_MASS,_ENERGY,_DIMLESS
from .composed_quantity_laws import _MOMENTUM


def _close(a,b):
    return abs(a-b)<=1e-9*max(abs(a),abs(b),1e-100)


_KIN={
 "u":(_SPEED,"m/s",("initial velocity","initial signed velocity","u")),
 "v":(_SPEED,"m/s",("final velocity","final signed velocity","v")),
 "a":(_ACCELERATION,"m/s^2",("acceleration","constant acceleration","a")),
 "t":(_TIME,"s",("elapsed time","time interval","duration","time","t")),
 "s":(_LENGTH,"m",("signed displacement","displacement","s")),
}
_COLLISION={
 "m1":(_MASS,"kg",("mass of object 1","first mass","mass 1","m1")),
 "m2":(_MASS,"kg",("mass of object 2","second mass","mass 2","m2")),
 "u1":(_SPEED,"m/s",("initial velocity of object 1","first initial velocity","initial velocity 1","u1")),
 "u2":(_SPEED,"m/s",("initial velocity of object 2","second initial velocity","initial velocity 2","u2")),
 "e":(_DIMLESS,"1",("coefficient of restitution","restitution coefficient","e")),
}
_OUTPUT={
 "v1":(_SPEED,"m/s",("final velocity of object 1","first final velocity","final velocity 1","v1")),
 "v2":(_SPEED,"m/s",("final velocity of object 2","second final velocity","final velocity 2","v2")),
 "v":(_SPEED,"m/s",("common final velocity","common velocity")),
 "loss":(_ENERGY,"J",("kinetic energy lost","kinetic energy loss","loss of kinetic energy")),
 "finalk":(_ENERGY,"J",("final total kinetic energy","total final kinetic energy")),
 "i1":(_MOMENTUM,"kg m/s",("impulse on object 1","impulse on the first object")),
 "i2":(_MOMENTUM,"kg m/s",("impulse on object 2","impulse on the second object")),
}


def _role(raw,table):
    keys=[k for k,(_,_,names) in table.items() if any(n.casefold()==raw.casefold() for n in names)]
    return keys[0] if len(keys)==1 else None


def _provided(raw,table):
    vals={}
    for p in re.split(r"\s*(?:,\s*(?:and\s+)?|;\s*|\s+and\s+)\s*",raw,flags=re.I):
        m=re.fullmatch(r"(.+?)\s*(?:=|:)\s*(.+)",p)
        if not m:
            return None
        key=_role(m[1].strip(),table)
        if key in vals or key is None:
            return None
        parsed=quantity(m[2],table[key][0])
        if parsed is None or abs(parsed[0])>1e50:
            return None
        vals[key]=parsed[0]
    return vals


def _target(raw,table):
    name,sep,units=raw.partition(" in ")
    key=_role(name.strip(),table)
    if key is None:
        return None
    dims,si,_=table[key]
    display=unit(units) if sep else None
    if sep and (display is None or display.dimensions!=dims):
        return None
    return key,dims,si,display


def _linear(coef,constant):
    if coef==0:
        return None if constant==0 else ()
    x=-constant/coef
    return (x,) if math.isfinite(x) else ()


def _sqrt(value):
    if value<0:
        return ()
    x=math.sqrt(value)
    return (0.,) if x==0 else (-x,x)


def _quadratic(a,b,c):
    if a==0:
        return _linear(b,c)
    d=b*b-4*a*c
    if d<0:
        return ()
    root=math.sqrt(d)
    if root==0:
        return (-b/(2*a),)
    # Stable quadratic evaluation even with very disparate roots.
    t=-.5*(b+math.copysign(root,b))
    if t==0:
        return (0.,-b/a)
    return t/a,c/t


def _equation(name,values):
    roles={"velocity":("u","v","a","t"),"position":("u","a","t","s"),
           "energy":("u","v","a","s")}[name]
    unknown=set(roles)-values.keys()
    if len(unknown)>1:
        return None,None
    if not unknown:
        u=values["u"];a=values["a"]
        if name=="velocity":
            okay=_close(values["v"],u+a*values["t"])
        elif name=="position":
            t=values["t"]
            okay=_close(values["s"],u*t+.5*a*t*t)
        else:
            okay=_close(values["v"]**2,u*u+2*a*values["s"])
        return None,None if okay else ()
    k=next(iter(unknown))
    u=values.get("u");v=values.get("v");a=values.get("a");t=values.get("t");s=values.get("s")
    if name=="velocity":
        if k=="u":
            r=(v-a*t,)
        elif k=="v":
            r=(u+a*t,)
        elif k=="a":
            r=_linear(-t,v-u)
        else:
            r=_linear(-a,v-u)
    elif name=="position":
        if k=="s":
            r=(u*t+.5*a*t*t,)
        elif k=="u":
            r=_linear(-t,s-.5*a*t*t)
        elif k=="a":
            r=_linear(-.5*t*t,s-u*t)
        else:
            r=_quadratic(.5*a,u,-s)
    else:
        if k=="s":
            r=_linear(-2*a,v*v-u*u)
        elif k=="a":
            r=_linear(-2*s,v*v-u*u)
        elif k=="u":
            r=_sqrt(v*v-2*a*s)
        else:
            r=_sqrt(u*u+2*a*s)
    if r is None:
        return k,None
    return k,tuple(x for x in r if math.isfinite(x) and abs(x)<=1e100 and (k!="t" or x>=0))


def _kinematics(raw,target):
    request=_target(target,_KIN)
    initial=_provided(raw,_KIN)
    if request is None or initial is None:
        return None
    wanted,dims,si,display=request
    if len(initial)<3 or wanted in initial or initial.get("t",0)<0:
        return None
    values=dict(initial)
    trace=[f"{k}={v:.17g} {_KIN[k][1]}" for k,v in initial.items()]
    for _ in range(6):
        sets={}
        origins={}
        for equation in ("velocity","position","energy"):
            key,possibilities=_equation(equation,values)
            if possibilities is None:
                continue
            if not possibilities:
                return None
            if key is None:
                continue
            if key in sets:
                sets[key]=tuple(x for x in sets[key] if any(_close(x,y) for y in possibilities))
                if not sets[key]:
                    return None
                origins[key].append(equation)
            else:
                sets[key]=possibilities
                origins[key]=[equation]
        new=False
        for key,options in sets.items():
            if len(options)==1 or all(_close(x,options[0]) for x in options):
                values[key]=options[0]
                trace.append(f"{key}={options[0]:.17g} {_KIN[key][1]} via {'+'.join(origins[key])}")
                new=True
        if not new:
            break
    if wanted not in values:
        return None
    # Reject incomplete branches when the inferred solution cannot be
    # reconciled with a full signed trajectory. In particular v^2 equations
    # alone do not license a sign or an impossible future time.
    if set(values)!=set(_KIN):
        return None
    if any(options==() for name in ("velocity","position","energy")
           for _,options in (_equation(name,values),)):
        return None
    if values["t"]<0:
        return None
    return Value("signed_constant_acceleration",values[wanted],dims,si,
                 (*trace,"v=u+at; s=ut+at^2/2; v^2=u^2+2as verified",f"requested={wanted}"),display)


def _collision(model,raw,target):
    request=_target(target,_OUTPUT)
    initial=_provided(raw,_COLLISION)
    if request is None or initial is None:
        return None
    wanted,dims,si,display=request
    if "specified restitution" in model:
        if set(initial)!={"m1","m2","u1","u2","e"}:
            return None
        e=initial["e"]
    else:
        if set(initial)!={"m1","m2","u1","u2"}:
            return None
        e=1. if " perfectly elastic " in " "+model+" " else 0.
    if not 0<=e<=1:
        return None
    m1,m2,u1,u2=(initial[k] for k in ("m1","m2","u1","u2"))
    if min(m1,m2)<=0 or u1==u2 or wanted=="v" and e!=0:
        return None
    p=m1*u1+m2*u2
    delta=e*(u1-u2)
    v1=(p-m2*delta)/(m1+m2)
    v2=(p+m1*delta)/(m1+m2)
    kinetic=.5*(m1*u1*u1+m2*u2*u2)
    after=.5*(m1*v1*v1+m2*v2*v2)
    # Independent relative motion energy expression, nonnegative and stable.
    loss=.5*(m1*m2/(m1+m2))*(u1-u2)**2*(1-e*e)
    if (not _close(m1*v1+m2*v2,p) or not _close(v2-v1,delta)
            or not _close(after+loss,kinetic)):
        return None
    out={"v":v1,"v1":v1,"v2":v2,"loss":loss,"finalk":after,
         "i1":m1*(v1-u1),"i2":m2*(v2-u2)}
    trace=tuple(f"{k}={v:.17g} {_COLLISION[k][1]}" for k,v in initial.items())+(
        f"collision_model={model}; e={e}",f"final velocities={(v1,v2)} m/s",
        "momentum conservation, signed restitution and relative kinetic energy loss verified",f"requested={wanted}")
    return Value("signed_one_dimensional_collision",out[wanted],dims,si,trace,display)


def observe(question):
    q=" ".join(question.strip().split())
    if not 1<=len(q)<=2000 or re.search(r"\b(?:not|except|unless|instead|approximately|revised|or|respectively)\b",q,re.I):
        return None
    h=re.fullmatch(r"(?:(?:given|for)\s+)?(?:(?:an?|the)\s+)?(particle in one-dimensional constant-acceleration motion|"
                   r"object in one-dimensional constant-acceleration motion|one-dimensional constant-acceleration motion|"
                   r"one-dimensional perfectly elastic collision|one-dimensional perfectly inelastic collision|"
                   r"one-dimensional collision with specified restitution)"
                   r"\s*(?:has|with|having|:)\s*(.+?)\.\s*"
                   r"(?:find|determine|calculate|what is)\s+(?:the\s+)?(.+?)\s*[?.]?",q,re.I)
    if not h:
        return None
    model=h[1].casefold()
    if "collision" in model:
        return _collision(model,h[2],h[3])
    return _kinematics(h[2],h[3])


def find_signed_mechanics(question,choices):
    try:
        value=observe(question)
        return match(value,choices) if value else ()
    except (ArithmeticError,ValueError,re.error):
        return ()
