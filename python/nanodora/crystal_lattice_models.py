# SPDX-License-Identifier: Apache-2.0
"""Cubic lattice geometry, unit-cell conservation and kinematic diffraction."""
import math
import re
from .chemical_model_input import role,read_state,checked_value,close_columns,reader
from .finite_science_units import Value,match
from .quantity_laws import _DIMLESS,_MASS,_LENGTH,_VOLUME,_DENSITY,_NUMBER

AVOGADRO=6.02214076e23
MOLAR_MASS=(1,0,0,0,-1,0)
_POS=lambda x:x>0
_FAMILIES={
  "simple cubic":(1,6,1.),
  "body-centered cubic":(2,8,math.sqrt(3)/2),
  "face-centered cubic":(4,12,math.sqrt(2)/2),
  "diamond cubic":(8,4,math.sqrt(3)/4),
}
_ALIASES={
 "simple cubic":("simple cubic","sc"),
 "body-centered cubic":("body-centered cubic","body-centred cubic","bcc"),
 "face-centered cubic":("face-centered cubic","face-centred cubic","fcc"),
 "diamond cubic":("diamond cubic",),
}


def _geometry(question,family):
    n,coord,neighbor=_FAMILIES[family]
    names=_ALIASES[family]
    basic=tuple(f"ideal monatomic {x} lattice" for x in names)+tuple(f"monatomic {x} unit cell" for x in names)
    contact=tuple(f"touching-sphere monatomic {x} lattice" for x in names)+tuple(f"monatomic hard-sphere {x} lattice" for x in names)
    roles={
        "a":role(_LENGTH,"m","lattice parameter","unit cell edge length","cell edge length","edge length","lattice constant","a"),
        "d":role(_LENGTH,"m","nearest-neighbor distance","nearest neighbor distance"),
        "molar":role(MOLAR_MASS,"kg/mol","molar mass","atomic molar mass"),
        "rho":role(_DENSITY,"kg/m^3","crystal density","mass density","density"),
        "v":role(_VOLUME,"m^3","unit cell volume","cell volume"),
        "m":role(_MASS,"kg","unit cell mass","cell mass"),
    }
    target_only={
        "n":role(_DIMLESS,"1","number of atoms per conventional unit cell","atoms per unit cell","atoms per conventional unit cell"),
        "coord":role(_DIMLESS,"1","coordination number","nearest-neighbor coordination number"),
    }
    # A packing calculation requires touching equal spheres; radius is not a
    # uniquely defined electronic radius merely from a lattice parameter.
    is_contact=any(x.casefold() in question.casefold() for x in contact)
    if is_contact:
        roles["r"]=role(_LENGTH,"m","hard-sphere radius","atomic radius","radius","r")
        target_only["pack"]=role(_DIMLESS,"1","atomic packing factor","packing fraction","packing efficiency")
    headers=contact if is_contact else basic
    targets={**roles,**target_only}
    # Geometry invariants do not require a supplied scalar. Recognize just
    # the complete closed family header and a single invariant request.
    q=" ".join(question.strip().split())
    prefix=r"(?:(?:for|in|consider)\s+)?(?:(?:an?|the)\s+)?(?:"+"|".join(map(re.escape,headers))+r")\s*[,.]?\s*"
    m=re.fullmatch(prefix+r"(?:calculate|find|determine|what is)\s+(?:the\s+)?(.+?)\s*[?.]?",q,re.I)
    if m:
        ans={name.casefold():key for key,v in target_only.items() for name in v.aliases}
        target=ans.get(m[1].casefold())
        if target:
            v={"n":n,"coord":coord,"pack":n*4*math.pi*(neighbor/2)**3/3}[target]
            return checked_value("cubic_"+family.replace(" ","_")+"_"+target,v,target,targets[target],None,{},f"conventional cell: Z={n}; nearest-neighbor coordination={coord}; d/a={neighbor}")
    p=read_state(question,headers,roles,targets)
    if p is None:return None
    s,target,spec,display=p
    if target in s:return None
    limits={k:_POS for k in roles}
    forms=[
      ("a",("v",),lambda v:v**(1/3)),("v",("a",),lambda a:a**3),
      ("d",("a",),lambda a:a*neighbor),("a",("d",),lambda d:d/neighbor),
      ("m",("molar",),lambda b:n*b/AVOGADRO),
      ("molar",("m",),lambda m:m*AVOGADRO/n),
      ("rho",("m","v"),lambda m,v:m/v),
      ("m",("rho","v"),lambda rho,v:rho*v),
      ("v",("rho","m"),lambda rho,m:m/rho),
    ]
    if is_contact:forms.extend((("r",("d",),lambda d:d/2),("d",("r",),lambda r:2*r)))
    v=close_columns(s,limits,forms)
    if not v:return None
    out={**v,"n":n,"coord":coord}
    if is_contact:out["pack"]=n*4*math.pi*(neighbor/2)**3/3
    if target not in out:return None
    return checked_value("cubic_"+family.replace(" ","_")+"_"+target,out[target],target,spec,display,s,
                         f"Z={n}; coordination={coord}; d/a={neighbor}; rho=Z*M/(N_A*a^3)")


def _factor(family,h,k,l):
    if family=="simple cubic":return 1
    if family=="body-centered cubic":return 4 if (h+k+l)%2==0 else 0
    if not h%2==k%2==l%2:return 0
    if family=="face-centered cubic":return 16
    if h%2:return 32
    return 64 if (h+k+l)%4==0 else 0


def _diffraction(question,family):
    headers=tuple(f"ideal monatomic {x} diffraction model" for x in _ALIASES[family])+tuple(f"kinematic {x} diffraction model" for x in _ALIASES[family])
    roles={
      "a":role(_LENGTH,"m","lattice parameter","lattice constant","unit cell edge length","a"),
      "h":role(_DIMLESS,"1","miller h","h index","h"),
      "k":role(_DIMLESS,"1","miller k","k index","k"),
      "l":role(_DIMLESS,"1","miller l","l index","l"),
      "n":role(_DIMLESS,"1","diffraction order","bragg order","order"),
      "lambda":role(_LENGTH,"m","incident wavelength","wavelength","lambda","λ"),
      "theta":role(_DIMLESS,"1","bragg angle degrees","bragg angle in degrees"),
    }
    targets={**roles,
      "d":role(_LENGTH,"m","interplanar spacing","plane spacing","d spacing"),
      "allowed":role(_DIMLESS,"1","reflection allowance indicator","allowed reflection indicator"),
      "factor":role(_DIMLESS,"1","squared normalized structure factor","squared structure factor per atomic form factor squared"),
      "twotheta":role(_DIMLESS,"1","scattering angle degrees","diffraction angle degrees"),
    }
    # Angle units are distinct from a dimensionless fraction. Normalize
    # only explicitly labeled angular quantities and requested degree units.
    q=re.sub(r"\bbragg angle\s*(=|:|is|of)\s*([+-]?(?:\d+(?:\.\d*)?|\.\d+))\s*(?:degrees|deg|°)(?!\w)",
             r"bragg angle degrees \1 \2",question,flags=re.I)
    q=re.sub(r"\b(bragg|scattering|diffraction) angle in degrees\b",r"\1 angle degrees",q,flags=re.I)
    parsed=read_state(q,headers,roles,targets)
    if not parsed:return None
    s,target,spec,display=parsed
    if target in s or not {"h","k","l"}<=s.keys():return None
    hkls=tuple(s[x] for x in "hkl")
    if not all(x.is_integer() and abs(x)<=1000 for x in hkls) or not any(hkls):return None
    h,k,l=map(int,hkls)
    order=s.get("n",1.0)
    if not order.is_integer() or not 1<=order<=1000:return None
    n=int(order)
    factor=_factor(family,n*h,n*k,n*l)
    if any(s.get(x,1)<=0 for x in ("a","lambda")):return None
    if "theta" in s and not 0<s["theta"]<=90:return None
    if target in ("factor","allowed"):
        if set(s)-{"h","k","l","n","a"}:return None
        result=factor if target=="factor" else int(factor!=0)
    elif target=="d":
        if set(s)-{"h","k","l","a","n"} or "a" not in s:return None
        result=s["a"]/math.sqrt(h*h+k*k+l*l)
    elif target in ("theta","twotheta","lambda","a"):
        # A kinematically forbidden reciprocal-vector reflection cannot
        # establish an observed Bragg angle in the ideal monatomic model.
        if factor==0 or "n" not in s:return None
        divisor=math.sqrt(h*h+k*k+l*l)
        if target in ("theta","twotheta"):
            if set(s)!={"h","k","l","n","a","lambda"}:return None
            x=n*s["lambda"]*divisor/(2*s["a"])
            if not 0<x<=1:return None
            result=math.degrees(math.asin(x))*(2 if target=="twotheta" else 1)
        elif target=="lambda":
            if set(s)!={"h","k","l","n","a","theta"}:return None
            result=2*s["a"]*math.sin(math.radians(s["theta"]))/(n*divisor)
        else:
            if set(s)!={"h","k","l","n","lambda","theta"}:return None
            result=n*s["lambda"]*divisor/(2*math.sin(math.radians(s["theta"])))
    else:return None
    return checked_value("cubic_diffraction_"+family.replace(" ","_")+"_"+target,result,target,spec,display,s,
                         f"reflection ({n*h},{n*k},{n*l}); F^2/f^2={factor}",
                         "d=a/sqrt(h^2+k^2+l^2); n*lambda=2d sin(theta)")


def find_crystal_lattice_models(question,choices):
    # Degree-bearing choices are legal only for a proven degree request.
    try:
        observations=[v for f in _FAMILIES for observe in (_geometry,_diffraction) if (v:=observe(question,f)) is not None]
        if len(observations)!=1:return ()
        value=observations[0]
        if value.law.endswith(("_theta","_twotheta")):
            choices=tuple(re.sub(r"\s*(?:degrees|deg|°)\s*$","",c,flags=re.I).strip() for c in choices)
            if not all(re.fullmatch(_NUMBER,c) for c in choices):return ()
        return match(value,choices)
    except (ArithmeticError,ValueError,TypeError,re.error):return ()
