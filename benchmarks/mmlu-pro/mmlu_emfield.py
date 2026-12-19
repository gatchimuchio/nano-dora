# SPDX-License-Identifier: Apache-2.0
"""Ideal magnetic fields, charge conservation and DC machine models.

Only closed textbook tasks are admitted; all requested components must match
one choice. Values are calculated from the question, not from an answer table.
"""
from __future__ import annotations
import math
import re
from mmlu_electrical import _text, _positive, _value, _slot, _E, _MASS, _C
from mmlu_circuits import _VAL, _NUM, _scalar, _literal_count, _same, _WORDS

_N = rf"({_VAL})"
_COUNT = rf"(\d+|{'|'.join(_WORDS)})"
_V, _I, _R, _B, _S, _P = (_slot(d) for d in ("voltage","current","ohm","magnetic","speed","power"))

def _pick(c,rule,trace,expected,parse,tol=.006):
    hits=[]
    for i,s in enumerate(c):
        try:
            got=parse(s)
            if _same(got,expected,tol):
                hits.append(i)
        except (ValueError, AttributeError, ArithmeticError, KeyError, TypeError):
            continue
    if len(hits)==1:
        return hits[0],"emfield_"+rule,trace+f"; relative tolerance={tol:g}",str(expected)

def _unit(d):
    return lambda s:_value(s,d)

def _number(s,unit):
    m=re.fullmatch(rf"({_VAL}) *{unit}",s)
    return _scalar(m[1])

def _fields(q,c):
    if m:=re.fullmatch(rf"a nonrelativistic particle with a charge (twice|{_VAL} times) that of an electron moves through a uniform magnetic field\. the field has a strength of (π/\d+|{_VAL}) tesla and is perpendicular to the velocity of the particle\. what is the particle's mass if it has a cyclotron frequency of {_N} hertz",q):
        n=2 if m[1]=="twice" else _scalar(m[1].removesuffix(" times"))
        b=math.pi/int(m[2][2:]) if m[2].startswith("π/") else _scalar(m[2])
        f=_scalar(m[3])
        if min(n,b,f)>0:
            return _pick(c,"cyclotron_mass",f"m=|q|B/(2πf); |q|={n}e, B={b} T, f={f} Hz",n*_E*b/(2*math.pi*f),lambda s:_number(s,"kg"),.025)
    if q=="each of the following ionized isotopes is projected with the same speed into a uniform magnetic field b such that the isotope's initial velocity is perpendicular to b. which combination of mass and charge would result in a circular path with the largest radius":
        ratios=[]
        for s in c:
            m=re.fullmatch(rf"m={_N} u, q=([+-]?\d+) e",s)
            if not m or int(m[2])==0 or _scalar(m[1])<=0:
                return None
            ratios.append(_scalar(m[1])/abs(int(m[2])))
        return _pick(c,"radius_rank","r=mv/(|q|B); common v and B, maximum m/|q|",max(ratios),
                     lambda s:ratios[c.index(s)],0)
    if m:=re.fullmatch(rf"traveling at an initial speed of {_S}, a (proton|electron) enters a region of constant magnetic field(?:, b,)? of magnitude {_B}\. if the \2's initial velocity vector makes an angle of {_N}° with the (?:magnetic field|direction of b), compute the \2's speed {_N} s after entering the magnetic field",q):
        v=_positive(m[1],"speed")
        if _positive(m[3],"magnetic") and 0<=_scalar(m[4])<=180 and _scalar(m[5])>=0:
            return _pick(c,"magnetic_no_work",f"magnetic force perpendicular to v, dK/dt=0; speed={v} m/s",v,_unit("speed"),0)
    if m:=re.fullmatch(rf"a charge distribution that is spherically symmetric but not uniform radially produces an electric field of magnitude e=k r\^(\d+), directed radially outward from the center of the sphere\. here r is the radial distance from that center, and k is a constant\. what is the volume density \\rho of the charge distribution",q):
        n=int(m[1])
        if 1<=n<=12:
            def parse(s):
                a=re.fullmatch(r"(\d+) k \\varepsilon_0(?: r(?:\^(\d+))?)?",s)
                return int(a[1]),int(a[2] or 1) if s.endswith(" r") or a[2] else 0
            return _pick(c,"radial_divergence",f"ρ=ε0/r² d(r²E)/dr=(n+2)ε0 k r^(n−1); n={n}",(n+2,n-1),parse,0)
    if m:=re.fullmatch(rf"a capacitor loses half its remaining charge every s\. if after {_COUNT} s its charge is q what was its initial charge",q):
        n=_literal_count(m[1])
        if 1<=n<=30:
            return _pick(c,"charge_decay",f"q=Q0(1/2)^{n}; Q0/q=2^{n}",2**n,lambda s:_number(s,"q"),0)
    if m:=re.fullmatch(rf"what is the radius of the cyclotron orbit in a field of magnetic induction of {_B} for an (electron|proton) traveling with velocity {_S} in a direction normal to b(?:\^\\ding\{{\d+\}})?\??(?: \(this radius is termed the ?gyroradius\))?",q):
        b,v=_positive(m[1],"magnetic"),_positive(m[3],"speed")
        if v<_C*.01:
            return _pick(c,"gyroradius",f"nonrelativistic r=mv/(eB); species={m[2]}, v={v}, B={b}",_MASS[m[2]]*v/(_E*b),_unit("length"),.015)
    if m:=re.fullmatch(rf"a bar with a cross-sectional area of {_N} square centimeters and a permeability of {_N} units is placed in a magnetic field of intensity {_N} oersteds\. what is the total number of lines of magnetic flux in the iron",q):
        a,mu,h=map(_scalar,m.groups())
        if min(a,mu,h)>0:
            return _pick(c,"cgs_flux",f"CGS B=μH in gauss; Φ=BA in maxwells; A={a}, μ={mu}, H={h}",a*mu*h,lambda s:_number(s,"lines of flux"),0)
    if m:=re.fullmatch(rf"a single turn loop is situated in air, with a uniform magnetic field normal to its plane\. the area of the loop is {_N} meter\^2\. what is the ?emf ?appearing at the terminals of the loop, if the rate of change of flux density is {_N} webers/meter\^2/s",q):
        a,b=map(_scalar,m.groups())
        if a>0 and b>=0:
            return _pick(c,"faraday_loop",f"emf magnitude=A|dB/dt|; A={a} m², rate={b} T/s",a*b,_unit("voltage"),0)

def _machines(q,c):
    if m:=re.fullmatch(rf"a {_P} {_V} self-excited generator, when delivering rated load, has an armature-circuit voltage drop that is {_N}% of the terminal voltage and a shunt-field current equal to {_N}% of rated load current\. calculate the resistance of the armature circuit and that of the field circuit",q):
        p,v=_positive(m[1],"power"),_positive(m[2],"voltage")
        drop,shunt=map(_scalar,m.groups()[2:])
        if 0<drop<100 and 0<shunt<100:
            load=p/v; f=load*shunt/100
            def parse(s):
                a=re.fullmatch(rf"armature circuit resistance: {_R}, field circuit resistance: {_R}",s)
                return tuple(_positive(x,"ohm") for x in a.groups())
            return _pick(c,"shunt_resistance",f"IL=P/V={load}; IF={f}; IA=IL+IF; RA=ΔV/IA; RF=V/IF",(v*drop/100/(load+f),v/f),parse)
    if m:=re.fullmatch(rf"a {_COUNT} pole d-c generator has an armature winding containing a total of {_COUNT} conductors connected in {_COUNT} parallel paths\. if the flux per pole is {_N} maxwells and the speed of rotation of the armature is {_N} rpm, \(a\) calculate the average generated voltage, \(b\) calculate the rated current in each conductor \(per path\) if the power delivered by the armature is {_P}",q):
        poles,z,paths=map(_literal_count,m.groups()[:3])
        phi,n=map(_scalar,m.groups()[3:5]); p=_positive(m[6],"power")
        if min(poles,z,paths,phi,n)>0 and z%paths==0:
            e=poles*z*phi*1e-8*n/(60*paths)
            def parse(s):
                a=re.fullmatch(rf"\(a\) {_V}, \(b\) {_I}",s)
                return _positive(a[1],"voltage"),_positive(a[2],"current")
            return _pick(c,"generated_voltage",f"E=PZΦN/(60A); Φ={phi} Mx, N={n}, poles={poles}, Z={z}, A={paths}; Ipath=power/(E A)",(e,p/(e*paths)),parse)
    if m:=re.fullmatch(rf"a {_COUNT} pole dc generator has an armature containing a total of {_COUNT} conductors connected in {_COUNT} parallel paths\. the flux per pole is {_N} lines, and the speed of the prime mover is {_N} rpm\. the resistance of each conductor is {_R}, and the current-carrying capacity of each conductor is {_I}\. calculate: \(a\) the average generated voltage per path and the generated armature voltage \(b\) the armature current delivered to an external load \(c\) the armature resistance \(d\) the terminal voltage of the generator",q):
        poles,z,paths=map(_literal_count,m.groups()[:3])
        phi,n=map(_scalar,m.groups()[3:5]); r,i=_positive(m[6],"ohm"),_positive(m[7],"current")
        if min(poles,z,paths,phi,n)>0 and z%paths==0:
            e=poles*z*phi*1e-8*n/(60*paths); a=i*paths; ra=r*z/paths**2
            def parse(s):
                m=re.fullmatch(rf"average generated voltage per path and the generated armature voltage: {_V}, armature current delivered to an external load: {_I}, armature resistance: {_R}, terminal voltage of the generator: {_V}",s)
                return tuple(_value(x,d) for x,d in zip(m.groups(),("voltage","current","ohm","voltage")))
            if e>a*ra:
                return _pick(c,"generator_terminal",f"E=PZΦN/(60A)={e}; IA=A Ipath={a}; RA=Rconductor*Z/A²={ra}; V=E−IA RA",(e,a,ra,e-a*ra),parse)
    if m:=re.fullmatch(rf"a {_P} {_V} compound generator is delivering {_I} at {_V}\. the shunt-field current is {_I}\. the armature resistance is {_R}, and the series-field resistance is {_R}\. the stray power at this load is {_P}\. the generator is connected long-shunt\. determine generator efficiency at this load",q):
        rating,rv,i,v,f,ra,rs,l=(_positive(x,d) for x,d in zip(m.groups(),("power","voltage","current","voltage","current","ohm","ohm","power")))
        if v*i<=rating and rv==v:
            a=i+f; p=v*i; losses=a*a*(ra+rs)+v*f+l
            return _pick(c,"long_shunt",f"long-shunt IA=IL+IF={a}; output={p} W; losses=IA²(RA+RS)+V IF+stray={losses} W",100*p/(p+losses),lambda s:_number(s,"%"),.002)
    if m:=re.fullmatch(rf"the following data apply to a {_P} {_V} {_COUNT} pole {_N}-rpm compound generator \(long-shunt connection\): no-load rotational losses={_P} armature resistance at {_N}°c={_R} series-field resistance at {_N}°c={_R} commutating pole field resistance at {_N}°c={_R} shunt-field current={_I} assume a stray-load loss equal to {_N}% of the output and calculate the rated-load efficiency",q):
        p,v=_positive(m[1],"power"),_positive(m[2],"voltage")
        loss=_positive(m[5],"power"); resistances=[_positive(m[i],"ohm") for i in (7,9,11)]
        f=_positive(m[12],"current"); stray=_scalar(m[13])/100
        if m[6]==m[8]==m[10] and 0<=stray<1:
            a=p/v+f; losses=loss+a*a*sum(resistances)+v*f+stray*p
            return _pick(c,"rated_efficiency",f"IA=P/V+IF={a}; sum I²R, field power, rotation and stray={losses} W; η=P/(P+losses)",p/(p+losses),_scalar,.002)

def infer(question,choices):
    q=_text(question).replace("’","'").rstrip(" ?.").replace("-kw "," kw ")
    c=tuple(_text(x).rstrip(" .") for x in choices)
    # Reject malformed / nonphysical quantities and unresolved choices.
    try:
        return _fields(q,c) or _machines(q,c)
    except (ValueError,ArithmeticError,AttributeError,KeyError,TypeError):
        return None
