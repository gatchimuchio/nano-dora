# SPDX-License-Identifier: Apache-2.0
"""Isolated diatomic vibrational and rigid-rotor level calculations."""
import math
import re
from .chemical_model_input import role,read_state,checked_value,close_columns,reader
from .quantity_laws import _DIMLESS,_ENERGY,_LENGTH,_MASS,_FREQUENCY,_NUMBER,_number

H=6.62607015e-34
HBAR=H/(2*math.pi)
C=299792458.
AMU=1.66053906660e-27
INERTIA=(1,2,0,0,0,0)
FORCE_CONSTANT=(1,0,-2,0,0,0)
INV_LENGTH=(0,-1,0,0,0,0)
MOLAR_MASS=(1,0,0,0,-1,0)
AVOGADRO=6.02214076e23
_POS=lambda x:x>0

def _normalized_mass(question):
    # Dimensioned conversion is made only at a named particle-mass role.
    # The remainder of the original state is preserved verbatim.
    return re.sub(r"(\b(?:first atom mass|second atom mass|mass of first atom|mass of second atom|mass 1|mass 2|reduced mass|m1|m2|μ)\s*(?:=|:|is|of)\s*)("
                  +_NUMBER+r")\s*(?:amu|u|Da|daltons?)\b",
                  lambda m:m[1]+f"{float(_number(m[2])[0])*AMU:.17g} kg",question,flags=re.I)

def _mass_roles():
    return {
       "m1":role(_MASS,"kg","first atom mass","mass of first atom","mass 1","m1"),
       "m2":role(_MASS,"kg","second atom mass","mass of second atom","mass 2","m2"),
       "mu":role(_MASS,"kg","reduced mass","μ"),
       "mm1":role(MOLAR_MASS,"kg/mol","molar mass of first atom","first atomic molar mass"),
       "mm2":role(MOLAR_MASS,"kg/mol","molar mass of second atom","second atomic molar mass"),
    }

def _mass_closure():
    return [("m1",("mm1",),lambda m:m/AVOGADRO),("m2",("mm2",),lambda m:m/AVOGADRO),
            ("mm1",("m1",),lambda m:m*AVOGADRO),("mm2",("m2",),lambda m:m*AVOGADRO),
            ("mu",("m1","m2"),lambda a,b:a*b/(a+b))]


def _vibration(question):
    roles={**_mass_roles(),
      "k":role(FORCE_CONSTANT,"N/m","harmonic force constant","bond force constant","force constant","k"),
      "f":role(_FREQUENCY,"Hz","vibrational frequency","frequency","nu","ν"),
      "w":role(INV_LENGTH,"1/m","vibrational wavenumber","wavenumber"),
      "n":role(_DIMLESS,"1","vibrational quantum number","quantum number","v"),
    }
    targets={
       **roles,
       "reduced_molar_mass":role(MOLAR_MASS,"kg/mol","reduced molar mass"),
       "zero":role(_ENERGY,"J","zero-point energy","zero point energy"),
       "spacing":role(_ENERGY,"J","adjacent vibrational level spacing","vibrational level spacing","fundamental energy spacing"),
       "energy":role(_ENERGY,"J","vibrational energy","energy of specified vibrational level"),
       "lambda":role(_LENGTH,"m","fundamental transition wavelength","vibrational transition wavelength"),
    }
    p=read_state(_normalized_mass(question),("diatomic harmonic vibration model","ideal harmonic diatomic vibrator",
                                            "isolated diatomic harmonic oscillator model"),roles,targets)
    if not p:return None
    s,target,spec,display=p
    if target in s:return None
    limits={k:_POS for k in roles}
    limits["n"]=lambda x:0<=x<=10000 and x.is_integer()
    forms=_mass_closure()+[
      ("f",("k","mu"),lambda k,mu:math.sqrt(k/mu)/(2*math.pi)),
      ("w",("f",),lambda f:f/C),
      ("f",("w",),lambda w:w*C),
      ("k",("mu","f"),lambda mu,f:mu*(2*math.pi*f)**2),
      ("mu",("k","f"),lambda k,f:k/(2*math.pi*f)**2),
    ]
    v=close_columns(s,limits,forms)
    if not v:return None
    out=dict(v)
    if "mu" in v:out["reduced_molar_mass"]=v["mu"]*AVOGADRO
    if "f" in v:
        f=v["f"]
        out.update(zero=H*f/2,spacing=H*f,lambda_=C/f)
        out["lambda"]=out.pop("lambda_")
        if "n" in v:out["energy"]=H*f*(v["n"]+0.5)
    if target not in out:return None
    return checked_value("diatomic_harmonic_"+target,out[target],target,spec,display,s,
                         "mu=m1*m2/(m1+m2); nu=sqrt(k/mu)/(2pi); E_v=h*nu*(v+1/2)")


def _rotation(question):
    roles={**_mass_roles(),
       "r":role(_LENGTH,"m","internuclear distance","bond length","r"),
       "i":role(INERTIA,"kg m^2","moment of inertia","rotational moment of inertia","I"),
       "b":role(INV_LENGTH,"1/m","rotational wavenumber constant","rotational constant","rotational constant B"),
       "j":role(_DIMLESS,"1","rotational quantum number","lower rotational quantum number","J"),
    }
    targets={**roles,
       "energy":role(_ENERGY,"J","rotational energy","specified rotational level energy"),
       "spacing":role(_ENERGY,"J","adjacent rotational level spacing","rotational level spacing"),
       "frequency":role(_FREQUENCY,"Hz","adjacent transition frequency","rotational transition frequency"),
       "wavenumber":role(INV_LENGTH,"1/m","adjacent transition wavenumber","rotational transition wavenumber"),
       "lambda":role(_LENGTH,"m","adjacent transition wavelength","rotational transition wavelength"),
    }
    p=read_state(_normalized_mass(question),("ideal rigid diatomic rotor model","isolated rigid diatomic rotor model",
                                            "rigid diatomic rotation model"),roles,targets)
    if not p:return None
    s,target,spec,display=p
    if target in s:return None
    limits={k:_POS for k in roles}
    limits["j"]=lambda v:0<=v<=10000 and v.is_integer()
    forms=_mass_closure()+[
       ("i",("mu","r"),lambda mu,r:mu*r*r),
       ("r",("mu","i"),lambda mu,i:math.sqrt(i/mu)),
       ("mu",("i","r"),lambda i,r:i/(r*r)),
       ("b",("i",),lambda i:H/(8*math.pi**2*C*i)),
       ("i",("b",),lambda b:H/(8*math.pi**2*C*b)),
    ]
    v=close_columns(s,limits,forms)
    if not v:return None
    out=dict(v)
    if {"j","b"}<=v.keys():
        j,b=v["j"],v["b"]
        wave=2*b*(j+1)
        out.update(energy=H*C*b*j*(j+1),spacing=H*C*wave,
                   frequency=C*wave,wavenumber=wave,lambda_=1/wave)
        out["lambda"]=out.pop("lambda_")
    if target not in out:return None
    return checked_value("diatomic_rigid_rotor_"+target,out[target],target,spec,display,s,
                         "I=mu*r^2; B=h/(8pi^2*c*I); E_J=hcBJ(J+1); E_{J+1}-E_J=2hcB(J+1)")


def _isotope_shift(question):
    roles={
       "old":role(_MASS,"kg","original reduced mass","initial reduced mass"),
       "new":role(_MASS,"kg","substituted reduced mass","new reduced mass"),
       "f0":role(_FREQUENCY,"Hz","original vibrational frequency","initial vibrational frequency"),
       "f1":role(_FREQUENCY,"Hz","substituted vibrational frequency","new vibrational frequency"),
       "w0":role(INV_LENGTH,"1/m","original vibrational wavenumber"),
       "w1":role(INV_LENGTH,"1/m","substituted vibrational wavenumber","new vibrational wavenumber"),
       "ratio":role(_DIMLESS,"1","frequency ratio new to original","wavenumber ratio new to original","new to original frequency ratio"),
    }
    p=read_state(question,("harmonic isotopic substitution model at unchanged force constant",
                           "diatomic isotope shift model at unchanged force constant"),roles,roles)
    if not p:return None
    s,target,spec,display=p
    if target in s:return None
    forms=(
        ("ratio",("old","new"),lambda a,b:math.sqrt(a/b)),
        ("ratio",("f0","f1"),lambda a,b:b/a),
        ("ratio",("w0","w1"),lambda a,b:b/a),
        ("f1",("f0","ratio"),lambda a,r:a*r),
        ("f0",("f1","ratio"),lambda b,r:b/r),
        ("w1",("w0","ratio"),lambda a,r:a*r),
        ("w0",("w1","ratio"),lambda b,r:b/r),
        ("f0",("w0",),lambda w:C*w),("w0",("f0",),lambda f:f/C),
        ("f1",("w1",),lambda w:C*w),("w1",("f1",),lambda f:f/C),
        ("old",("new","ratio"),lambda m,r:m*r*r),
        ("new",("old","ratio"),lambda m,r:m/(r*r)),
    )
    v=close_columns(s,{k:_POS for k in roles},forms)
    if not v or target not in v:return None
    return checked_value("diatomic_harmonic_isotopic_shift_"+target,v[target],target,spec,display,s,
                         "unchanged harmonic force constant; nu'/nu=sqrt(mu/mu')")


def find_molecular_motion_models(question,choices):
    return reader(question,choices,(_vibration,_rotation,_isotope_shift))
