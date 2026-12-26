# SPDX-License-Identifier: Apache-2.0
"""Ordered arbitrary paraxial optical systems in a uniform medium.

Exact rational ABCD propagation through stated thin lenses and free-space
segments. Position/slope conventions and the order of elements are retained.
"""
from fractions import Fraction as F
import re
from .resistive_network import _segments,_read
from .physics_model_support import R,ANGLE,INV_LENGTH,physical_unit,exact_choice
from .quantity_laws import _ASK,_DIMLESS,_LENGTH

_HEAD=re.compile(r"^(?:(?:for|given|consider)\s+)?(?:(?:an?|the)\s+)?(?:ordered paraxial optical ray transfer system in one uniform medium|paraxial thin lens ray transfer train in uniform medium|paraxial ABCD optical system in one medium)(?:\s+(?:has|with|having)\s+|\s*[:,]\s*)",re.I)
_ELEMENT=re.compile(r"(free space segment length|thin lens focal length)\s*(?:=|:)\s*(.+)",re.I)
_INITIAL=re.compile(r"(initial ray height|initial ray angle)\s*(?:=|:)\s*(.+)",re.I)
_LENGTH_R=R(_LENGTH,"m","length")
_ANGLE_R=R(ANGLE,"rad","angle")
_INV_R=R(INV_LENGTH,"m^-1","inverse length")
_N=R(_DIMLESS,"1","dimensionless")
_ID=(F(1),F(0),F(0),F(1))

def _product(m,n):
    a,b,c,d=m;e,f,g,h=n
    return a*e+b*g,a*f+b*h,c*e+d*g,c*f+d*h

def _read_body(body):
    ray={};elements=[]
    for s in _segments(body):
        if m:=_ELEMENT.fullmatch(s):
            v=_read(m[2],_LENGTH)
            if v is None:return None
            if m[1].casefold()=="free space segment length":
                if v<0:return None
                elements.append((F(1),v,F(0),F(1)))
            else:
                if not v:return None
                elements.append((F(1),F(0),-1/v,F(1)))
        elif m:=_INITIAL.fullmatch(s):
            key=m[1].casefold()
            if key in ray:return None
            v=_read(m[2],_LENGTH if "height" in key else ANGLE)
            if v is None:return None
            ray[key]=v
        else:return None
    if len(elements)<1 or len(elements)>64 or len(ray) not in (0,2):return None
    return tuple(elements),ray

def find_paraxial_ray_models(question,choices):
    if not isinstance(question,str) or not 8<=len(question)<=12000:return ()
    asks=tuple(_ASK.finditer(question))
    if len(asks)!=1:return ()
    ask=asks[0];given=question[:ask.start()].strip().rstrip(" .;,?!:");h=_HEAD.match(given)
    if h is None:return ()
    try:
        obs=_read_body(given[h.end():])
        if obs is None:return ()
        elements,ray=obs;net=_ID
        if ray:
            y,t=ray["initial ray height"],ray["initial ray angle"]
            if abs(t)>F("0.1"):return ()
        trace=[]
        for mat in elements:
            net=_product(mat,net)
            if net[0]*net[3]-net[1]*net[2]!=1:return ()
            if ray:
                a,b,c,d=mat;y,t=a*y+b*t,c*y+d*t
                if abs(t)>F("0.1"):return ()
                trace.append((y,t))
        a,b,c,d=net
        req=re.sub(r"^(?:the|its)\s+","",question[ask.end():].strip().rstrip(" .?!"),flags=re.I)
        key,sep,raw=req.partition(" in ");k=key.casefold()
        if ray:
            v={"final ray height":(y,_LENGTH_R),"final ray angle":(t,_ANGLE_R)}.get(k)
        else:
            v={"matrix a":(a,_N),"matrix b":(b,_LENGTH_R),"matrix c":(c,_INV_R),"matrix d":(d,_N),
               "effective focal length":(-1/c,_LENGTH_R) if c else None,
               "signed back focal distance":(-a/c,_LENGTH_R) if c else None,
               "optical power":(-c,_INV_R)}.get(k)
        if v is None:return ()
        value,role=v;display=physical_unit(raw) if sep else None
        if sep and (display is None or display.dimensions!=role.dimensions or display.offset):return ()
        f=float(value);i=exact_choice(choices,f,role,display)
        if i is None:return ()
        return ((i,"ordered_paraxial_optical_ray_transfer",f,role.si,(
          "ray vector [height, angle]; thin lens [[1,0],[-1/f,1]]; propagation [[1,L],[0,1]]",
          f"ordered element matrices={elements}; total ABCD={net}; determinant=1",
          f"initial ray={ray}; exact propagated rays={trace}",f"derived {key}={value} {role.si}")),)
    except (ArithmeticError,ValueError,TypeError,IndexError,re.error):return ()
