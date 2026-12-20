# SPDX-License-Identifier: Apache-2.0
"""Exact polynomial geometry, path substitution and oriented field integrals.

A task lowers to a function and separately bound geometric domain. The
integration state consists of sparse polynomials, limits and domain moments.
No options or task identifiers participate in determining a value.
"""
from fractions import Fraction as F
from math import comb, factorial, gamma, pi, isfinite
import re

from mmlu_algebra import _poly, _op, _const, _scalar, _INVALID

NUM = r"[+-]?(?:\d{1,8}(?:\.\d{1,8})?|\.\d{1,8})"


def poly(s, variables):
    p = _poly(s.strip())
    if any(set(k) - set(variables) for k in p):
        raise ValueError("unbound variable")
    return p


def partial(p, v):
    return {k.replace(v, "", 1): a*k.count(v) for k,a in p.items() if v in k}


def substitute(p, variables):
    out = {}
    for k,a in p.items():
        term = _const(a)
        for v in k:
            term = _op(term, "*", variables.get(v, {v:F(1)}))
        out = _op(out, "+", term)
    return out


def integrate(p, v, a, b):
    a,b=F(a),F(b)
    out={}
    for k,c in p.items():
        degree=k.count(v)+1
        key=k.replace(v,"")
        out[key]=out.get(key,F(0))+c*(b**degree-a**degree)/degree
    return {k:c for k,c in out.items() if c}


def box_integral(p, limits):
    for v,(a,b) in limits.items():
        if a>=b:
            raise ValueError("invalid geometric interval")
        p=integrate(p,v,a,b)
    return _scalar(p)


def line_integral(field, path, a=0, b=1):
    if len(field)!=len(path) or not 1<=len(path)<=3:
        raise ValueError("incompatible path")
    names="xyz"[:len(path)]
    if any(set(k)-set(names) for p in field for k in p):
        raise ValueError("unbound field component")
    if any(set(k)-{"t"} for p in path for k in p):
        raise ValueError("path parameter not t")
    s={}
    for component, coordinate in zip(field,path):
        s=_op(s,"+",_op(substitute(component,dict(zip(names,path))),"*",partial(coordinate,"t")))
    return _scalar(integrate(s,"t",a,b))


def segment(a,b):
    return tuple(_op(_const(x),"+",{"t":F(y-x)} if y!=x else {}) for x,y in zip(a,b,strict=True))


def nonnegative_on_interval(p, lo, hi):
    """Bernstein coefficients bound a polynomial across the whole interval.
    Negative coefficients are inconclusive, not evidence of a sign change.
    """
    if lo>=hi or any(set(k)-{"x"} for k in p):
        raise ValueError("invalid interval")
    q=substitute(p,{"x": {"":F(lo),"x":F(hi-lo)}})
    deg=max(map(len,q),default=0)
    return all(sum(q.get("x"*j,0)*F(comb(i,j),comb(deg,j)) for j in range(i+1))>=0
               for i in range(deg+1))


def area(p,q,lo,hi):
    diff=_op(p,"-",q)
    if nonnegative_on_interval(diff,lo,hi):
        return box_integral(diff,{"x":(lo,hi)})
    neg=_op(_const(-1),"*",diff)
    if nonnegative_on_interval(neg,lo,hi):
        return box_integral(neg,{"x":(lo,hi)})
    # Subdivision can certify non-negativity even when the original
    # Bernstein enclosure is too wide. Do not cross an unresolved root.
    mid=(lo+hi)/2
    if all(nonnegative_on_interval(diff,a,b) for a,b in ((lo,mid),(mid,hi))):
        return box_integral(diff,{"x":(lo,hi)})
    if all(nonnegative_on_interval(neg,a,b) for a,b in ((lo,mid),(mid,hi))):
        return box_integral(neg,{"x":(lo,hi)})
    raise ValueError("unresolved graph crossing")


def divergence(field):
    out={}
    for v,p in zip("xyz",field,strict=True):
        out=_op(out,"+",partial(p,v))
    return out


def curl(field):
    a,b,c=field
    return (_op(partial(c,"y"),"-",partial(b,"z")),
            _op(partial(a,"z"),"-",partial(c,"x")),
            _op(partial(b,"x"),"-",partial(a,"y")))


def disk_moment(key,radius_squared):
    """Integral of x^m y^n on centered disk, as a coefficient of pi."""
    m,n=key.count("x"),key.count("y")
    if m+n!=len(key) or radius_squared<=0:
        raise ValueError("invalid disk moment")
    if m%2 or n%2:
        return F(0)
    a,b=m//2,n//2
    return (F(factorial(2*a)*factorial(2*b),4**(a+b)*factorial(a)*factorial(b)*factorial(a+b+1))
            *F(radius_squared)**(a+b+1))


def disk_flux(field, height, radius_squared):
    """Upward flux through z=height(x,y); vector area=(-h_x,-h_y,1)."""
    d=tuple(substitute(p,{"z":height}) for p in field)
    flux=d[2]
    for p,v in zip(d[:2],"xy"):
        flux=_op(flux,"-",_op(p,"*",partial(height,v)))
    return sum(a*disk_moment(k,radius_squared) for k,a in flux.items())


def ball_sector_integral(p, radius, signs):
    """Volume moments over a ball with arbitrary coordinate halfspaces.

    Using spherical symmetry and the positive-octant beta integral.
    A full coordinate cancels odd powers and doubles even moments.
    """
    if radius<=0 or set(signs)-set("xyz") or any(s not in (-1,1) for s in signs.values()):
        raise ValueError("invalid ball sector")
    total=0.0
    for k,a in p.items():
        if set(k)-set("xyz"):
            raise ValueError("invalid coordinate")
        exponents=tuple(k.count(v) for v in "xyz")
        if any(e%2 and v not in signs for v,e in zip("xyz",exponents)):
            continue
        factor=1
        for v,e in zip("xyz",exponents):
            factor*=signs[v]**e if v in signs else 2
        # Integral over positive octant of unit 3-ball.
        moment=radius**(3+sum(exponents))*gamma((exponents[0]+1)/2)*gamma((exponents[1]+1)/2)*gamma((exponents[2]+1)/2)/(8*gamma((sum(exponents)+5)/2))
        total+=float(a)*factor*moment
    return total


def _clean(s):
    s=s.lower().replace("$","").replace("−","-").replace(r"\leq","<=").replace(r"\le","<=")
    s=s.replace(r"\geq",">=").replace(r"\ge",">=").replace(r"\left","").replace(r"\right","")
    return " ".join(s.split()).rstrip(". ?")


def _field_parts(s):
    # Full expression: components are explicitly associated with basis vectors.
    m=re.fullmatch(r"(.+?)\s*\\vec\{i\}\s*([+-])\s*(.+?)\s*\\vec\{j\}\s*([+-])\s*(.+?)\s*\\vec\{k\}",s)
    if not m:
        raise ValueError("unbound field")
    return (m[1],m[2]+"("+m[3]+")",m[4]+"("+m[5]+")")


def _field(s):
    return tuple(poly(x,"xyz") for x in _field_parts(s))


def rectangular_flux(parts, limits):
    """Closed rectangular flux computed from six independently bound faces.

    Polynomial fields use exact rational face integrals. Sinusoids of the
    normal coordinate are supported if all face evaluations are exact.
    """
    contributions=[]
    for v,part in zip("xyz",parts,strict=True):
        a,b=limits[v]
        if a>=b:raise ValueError
        other={k:ab for k,ab in limits.items() if k!=v}
        raw=part.strip()
        if re.fullmatch(r"[+-]\(.+\)",raw):
            raw=raw[0]+raw[2:-1]
        m=re.fullmatch(rf"([+-]?)(sin|cos)\(\\pi\s*{v}\)",raw)
        if m:
            if a.denominator!=1 or b.denominator!=1:raise ValueError
            fa=0 if m[2]=="sin" else (-1 if int(a)%2 else 1)
            fb=0 if m[2]=="sin" else (-1 if int(b)%2 else 1)
            val=F(fb-fa)*(-1 if m[1]=="-" else 1)
            for lo,hi in other.values():val*=hi-lo
        else:
            p=poly(part,"xyz")
            diff=_op(substitute(p,{v:_const(b)}),"-",substitute(p,{v:_const(a)}))
            val=box_integral(diff,other)
        contributions.append(val)
    return tuple(contributions)


def _match_scalar(s,value):
    s=s.strip()
    if isinstance(value,F) and re.fullmatch(r"[+-]?\d+(?:/\d+)?",s):
        return F(s)==value
    if not re.fullmatch(NUM,s) or not isfinite(float(value)):
        return False
    # Respect displayed precision; never nearest-choice across a gap.
    places=len(s.partition(".")[2])
    if places==0:
        return float(value)==float(s)
    if isinstance(value,F):
        return abs(value-F(s))*10**places < F(1,2)
    return abs(float(value)-float(s))*10**places < .5-1e-8


def _lower(q):
    if m:=re.fullmatch(rf"(?:find|compute|calculate) the area of the region between the graphs of (?:the functions )?f\(x\)\s*=\s*(.+?),\s*g\(x\)\s*=\s*(.+?),\s*({NUM})\s*<=\s*x\s*<=\s*({NUM})",q):
        p,g=poly(m[1],"x"),poly(m[2],"x")
        lo,hi=F(m[3]),F(m[4])
        return "area",f"certified sign of f-g on [{lo},{hi}]; integrate absolute difference of {p} and {g}",area(p,g,lo,hi)
    point=rf"\(({NUM}),\s*({NUM})\)"
    if m:=re.fullmatch(rf"(?:compute|evaluate|calculate) the line integral of \\int_([a-z])\s*(.+?)\s*dx,\s*\\int_([a-z])\s*\2\s*dx,\s*where \1 is a straight line from {point} to {point} and \3 is the parabola y\s*=\s*(.+?) from {point} to {point}(?:\. return the answer as a list)?",q):
        a,b=(F(m[4]),F(m[5])),(F(m[6]),F(m[7]))
        if m[1]==m[3] or a!=tuple(map(F,m.group(9,10))) or b!=tuple(map(F,m.group(11,12))):
            raise ValueError("paths have different endpoints")
        f=poly(m[2],"xy")
        curve=poly(m[8],"x")
        if tuple(_scalar(substitute(curve,{"x":_const(x)})) for x in (a[0],b[0]))!=(a[1],b[1]):
            raise ValueError("curve misses endpoints")
        line=segment(a,b)
        curved=(line[0],substitute(curve,{"x":line[0]}))
        result=tuple(line_integral((f,{}),p) for p in (line,curved))
        return "paths",f"substitute both oriented paths {line}, {curved} into {f} dx; integrate t=0..1",result
    # Solid cross-sections, geometric area formulas on independently bound chords.
    if m:=re.fullmatch(rf"(?:compute|evaluate|calculate|find) the double integral of (?:the function )?f\(x,y\)\s*=\s*(.+?) over \[({NUM}),\s*({NUM})\]\s*(?:x|×|\\times)\s*\[({NUM}),\s*({NUM})\]",q):
        p=poly(m[1],"xy");a,b,c,d=map(F,m.groups()[1:]);limits={"x":(a,b),"y":(c,d)}
        return "rectangle_integral",f"iterated exact integral of {p} on {limits}",box_integral(p,limits)
    if m:=re.fullmatch(rf"the base of a solid is the region bounded by x\^2\s*=\s*({NUM})y and the line y\s*=\s*({NUM}), and each plane section perpendicular to the y-axis is a square\. the volume of the solid is",q):
        k,h=map(F,m.groups())
        if k<=0 or h<=0:raise ValueError
        return "section_square",f"chord length squared=4*{k}*y; integrate from 0 to {h}",2*k*h*h
    if m:=re.fullmatch(rf"the base of a solid is a circular disk with radius ({NUM})\s*\. find the volume of the solid if parallel cross-sections perpendicular to the base are isosceles right triangles with hypotenuse lying along the base",q):
        r=F(m[1])
        if r<=0:raise ValueError
        return "section_triangle",f"chord²/4={r}²-x²; integrate [-{r},{r}]",F(4,3)*r**3
    if m:=re.fullmatch(rf"passing to polar coordinates, calculate the double integral \\iint_([a-z])\s*y\s*dxdy with y\s*>\s*0, where \1 is a semicircle of a diameter ({NUM}) with center at point [a-z]\((.+?),\s*0\) above the x axis",q):
        d=F(m[2])
        x=_scalar(poly(m[3],""))
        if d<=0:raise ValueError
        r=d/2
        return "semidisk_moment",f"center ({x},0), radius {r}; integral r'^2 sin θ over [0,r]×[0,π]",F(2,3)*r**3
    if m:=re.fullmatch(rf"use stoke'?s theorem to evaluate \\iint_s curl \\vec\{{f\}} \\cdot d \\vec\{{r\}} where \\vec\{{f\}}\s*=\s*(.+?) and s is the part of z\s*=\s*(.+?) above the plane z\s*=\s*({NUM})\. assume that s is oriented upwards",q):
        field=_field(m[1]);h=poly(m[2],"xy");level=F(m[3])
        if set(h)-{"","xx","yy"} or not h.get("xx",0)<0 or h.get("xx")!=h.get("yy"):
            raise ValueError("projection is not a centered disk")
        r2=(h.get("",0)-level)/(-h["xx"])
        coef=disk_flux(curl(field),h,r2)
        return "stokes",f"upward graph {h}, projected disk radius²={r2}; integrate curl(F) dot (-h_x,-h_y,1)={coef}π",float(coef)*pi
    if m:=re.fullmatch(rf"use divergence the(?:o)?rem to evaluate \\iint_s \\vec\{{f\}} \\cdot d \\vec\{{s\}} where \\vec\{{f\}}\s*=\s*(.+?) and the surface s consists of the sphere of radius ({NUM}) with ([xyz])\s*(<=|>=)\s*0 and ([xyz])\s*(<=|>=)\s*0\. note all three surfaces of this solid are included in s",q):
        if m[3]==m[5]:raise ValueError
        field=_field(m[1]);d=divergence(field);r=F(m[2]);s={m[3]:-1 if m[4]=="<=" else 1,m[5]:-1 if m[6]=="<=" else 1}
        return "ball_flux",f"closed ball sector radius {r}, signs {s}; integral of divergence {d} by coordinate moments",ball_sector_integral(d,float(r),s)
    if m:=re.fullmatch(rf"use divergence the(?:o)?rem to evaluate \\iint_s \\vec\{{f\}} \\cdot d \\vec\{{s\}} where \\vec\{{f\}}\s*=\s*(.+?) and s is the su(?:r)?face of the box with ({NUM})\s*<=\s*x\s*<=\s*({NUM}),\s*({NUM})\s*<=\s*y\s*<=\s*({NUM}) and ({NUM})\s*<=\s*z\s*<=\s*({NUM})\. note that all six sides of the box are included in s",q):
        bounds=list(map(F,m.groups()[1:]));limits=dict(zip("xyz",zip(bounds[::2],bounds[1::2])))
        parts=_field_parts(m[1])
        contributions=rectangular_flux(parts,limits)
        return "box_flux",f"closed box {limits}; opposing face fluxes {contributions}; sum by divergence theorem",sum(contributions)


def infer(question,choices):
    if len(question)>4000 or not re.search(r"\b(?:integral|volume|area)\b|\\iint",question,re.I):
        return None
    try:
        result=_lower(_clean(question))
        if not result:
            return None
        name,trace,value=result
        hits=[]
        for i,c in enumerate(choices):
            c=_clean(c)
            if isinstance(value,tuple):
                if not re.fullmatch(r"\[.+\]",c):
                    continue
                parts=c[1:-1].split(",")
                ok=len(parts)==len(value) and all(_match_scalar(s,v) for s,v in zip(parts,value))
            else:
                ok=_match_scalar(c,value)
            if ok:hits.append(i)
        if len(hits)==1:
            return hits[0],"integral_geometry_"+name,trace,str(value)
    except _INVALID:
        return None
    return None
