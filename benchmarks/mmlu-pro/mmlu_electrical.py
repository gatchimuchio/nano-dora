# SPDX-License-Identifier: Apache-2.0
"""Closed textbook models for charges, waves and ideal electrical machines.

Questions bind named roles and dimensions. A result must agree with every
component of exactly one option. No practical design or operation is inferred.
"""
from __future__ import annotations

import cmath
from fractions import Fraction as F
import math
import re

from mmlu_circuits import _clean, _NUM, _VAL, _scalar, _quantity, _same, _literal_count, _WORDS

_K = 8.9875517923e9  # vacuum Coulomb constant, N m² / C²
_E = 1.602176634e-19
_MASS = {"electron": 9.1093837e-31, "proton": 1.6726219e-27}
_C = 299792458
_MU = 4e-7*math.pi
_COUNT = rf"(?:[1-9][0-9]{{0,5}}|{'|'.join(_WORDS)})"
_PREFIX = r"(?:mega|[pnumk]?)"
_UNITS = {
    "rpm": "rpm",
    "length": r"(?:mega|[pnumck]?)m", "force": _PREFIX+"n",
    "charge": _PREFIX+"c", "field": r"(?:n/c|v/m)",
    "moment": r"c\*m", "surface": r"c/m\^2", "linear": _PREFIX+"c/m",
    "current": _PREFIX+"a", "voltage": _PREFIX+"v", "ohm": _PREFIX+"ohm",
    "ratio": r"(?:percent|%)",
    "frequency": _PREFIX+"hz", "capacitance": _PREFIX+"f",
    "time": r"(?:(?:mega|[pnum]?)(?:s|sec)|min|hr)", "power": _PREFIX+"w",
    "magnetic": r"(?:(?:mega|[mun]?)t|wb/m\^2)", "speed": r"m/(?:s|sec)",
    "acceleration": r"m/(?:s|sec)\^2", "energy": _PREFIX+"j",
}
_BASE = {"charge":"c", "current":"a", "voltage":"v", "ohm":"ohm",
         "ratio":"ratio",
         "frequency":"hz", "capacitance":"f", "power":"w", "energy":"j"}
_SCALE = {"p":1e-12, "n":1e-9, "u":1e-6, "m":1e-3, "c":1e-2, "":1, "k":1e3, "mega":1e6}
_FIND = r"(?:find|compute|determine|calculate|what is)"
_WHAT = rf"{_FIND} (?:the )?"
_MAG = _WHAT + r"(?:magnitude of (?:the )?)?"
_EQ = r"(?:is(?: equal to)?|of)"
_EFIELD = r"(?:electric|electrostatic) field(?: strength)?"
_DIST = r"(?:a distance of )?"


def _text(s):
    # Math runs next to an exponent in a separate pair of TeX delimiters
    # have an implicit multiplication sign. Keep the exponent distinct.
    s = re.sub(r"(?<=\d)\$\s*\$(?=10\^)", " * ", s)
    s = s.replace(r"^{\circ}", "°").replace(r"\cdot","*").replace(r"\angle","∠")
    # Protect mega before case folding, including TeX unit wrappers.
    s = re.sub(r"\\mathrm\{~?([a-zA-Z]+)\}", r"\1", s)
    s = re.sub(r"(?<![a-zA-Z])M(?=(?:C|N|J|m|s|sec|T)\b)", "mega", s)
    s = _clean(s).replace("weber/", "wb/")
    s = re.sub(r"\bvolts_?rms\b","v_rms",s)
    s = re.sub(r"(?<=\d) (?:x )?(?=10\^)", "*", s)
    s = re.sub(r"\s*([*/∠])\s*", r"\1", s)
    s = re.sub(r"\bu (?=[mcfahntv]\b)", "u", s)
    s = re.sub(r"(?<=\d) *- *(?=(?:cycle|pole|hz|v|w|a|ohm|hp|kv|kva)\b)", " ", s)
    s = re.sub(r"\b([a-z]+)-pole\b",r"\1 pole",s)
    s = re.sub(r"(?<=\d)(?=[a-z])", " ",s)
    s = re.sub(r"\b(m|u|n)?sec(?:ond)?s?\b",r"\1s",s)
    s = re.sub(r"(?<=\d) (?=e[+-])","",s)
    s = re.sub(r" \.(?= |$)", ".", s).replace(" ?", "?")
    return " ".join(s.split())


def _slot(dimension, signed=False):
    sign = r"[+-]?" if signed else ""
    return rf"({sign}{_VAL} *(?:{_UNITS[dimension]}))"


def _value(text, dimension):
    value, unit = re.fullmatch(rf"([+-]?{_VAL}) *({_UNITS[dimension]})", text).groups()
    sign = -1 if value.startswith("-") else 1
    value = value.lstrip("+-")
    if dimension in _BASE:
        return sign*_quantity(value+" "+unit, _BASE[dimension])
    amount = sign*_scalar(value)
    if dimension=="time":
        if unit in ("min","hr"):
            return amount*(60 if unit=="min" else 3600)
        return amount*_SCALE[unit.removesuffix("sec").removesuffix("s")]
    if dimension in ("length","force","linear","magnetic") and unit!="wb/m^2":
        return amount*_SCALE[unit.removesuffix("/m")[:-1]]
    return amount


def _positive(text, dimension):
    value = _value(text,dimension)
    if value<=0:
        raise ValueError
    return value


def _clause(text,*phrases):
    return re.fullmatch(" ".join(phrases),text)


def _choose(c, tag, model, expected, read, tol=.003):
    hits = []
    for index, item in enumerate(c):
        try:
            value = _value(item,read) if isinstance(read,str) else read(item)
        except (AttributeError, ValueError, ArithmeticError, KeyError):
            continue
        if _same(value,expected,tol):
            hits.append(index)
    if len(hits)==1:
        precision = f" (relative tolerance {tol:g})" if tol else ""
        return hits[0], "electrical_"+tag, model+precision, str(expected)


_Q, _D, _EF = _slot("charge"), _slot("length"), _slot("field")
_F, _B, _T = _slot("force"), _slot("magnetic"), _slot("time")
_V, _I, _R = _slot("voltage"), _slot("current"), _slot("ohm")
_CQ = _slot("charge",True)


def _electrostatics(q,c):
    separate = rf"separated by {_DIST}{_D}"
    source = r"(?:a |an )?(?:charged particle|point charge)"
    charge = rf"point charge (?:q_[0-9]+=)?{_CQ}"
    if m := _clause(q,r"(?:what must be|find|calculate) the distance between",
                    charge,"and",charge,r"for the electrostatic force",r"between them to have",
                    rf"a magnitude of {_F}"):
        a,b = _value(m[1],"charge"),_value(m[2],"charge")
        force = _positive(m[3],"force")
        if a*b:
            return _choose(c,"separation",f"vacuum r=sqrt(k|q1 q2|/F), q=({a},{b}) C, F={force} N",
                           math.sqrt(_K*abs(a*b)/force),"length")
    if m := _clause(q, r"(?:what would be|what is|calculate) the magnitude",
                    r"of the (?:electric|electrostatic) force",rf"between two {_Q} point charges",
                    separate+r"(?: if (?:such|these) point charges existed \(they do not\)"
                    r" and (?:this|the) configuration could be set up)?"):
        charge, dist = _positive(m[1],"charge"), _positive(m[2],"length")
        return _choose(c,"point_force",f"vacuum k(q/r)^2, q={charge} C, r={dist} m",
                       _K*(charge/dist)**2,"force")
    if m := _clause(q,source,r"(?:produces|creates) an electric field",
                    rf"with a magnitude of {_EF}",rf"at a point (?:that is )?{_D}",
                    r"(?:away )?from the particle\.",_WHAT+r"magnitude of (?:the )?(?:particle's )?charge"):
        field, dist = _positive(m[1],"field"),_positive(m[2],"length")
        return _choose(c,"field_charge",f"point charge magnitude E r²/k, E={field} N/C, r={dist} m",
                       field*dist**2/_K,"charge",.009)
    if m := _clause(q,r"an unknown charge (?:sits|lies) on",
                    rf"a conducting (?:solid )?sphere of radius {_D}\.",
                    rf"if the electric field {_D}",r"from the cent(?:er|re) of the sphere",
                    rf"has (?:the )?magnitude {_EF}",r"and is directed radially (inward|outward),",
                    _WHAT+r"net charge on the sphere"):
        radius, dist = (_positive(x,"length") for x in m.groups()[:2])
        signed = _positive(m[3],"field")*(-1 if m[4]=="inward" else 1)
        if dist>radius:
            return _choose(c,"external_sphere",f"E r²/k outside sphere R={radius} m, E={signed}, r={dist}",
                           signed*dist**2/_K,"charge")
    if m := _clause(q,r"(?:a charged cloud (?:system|layer) (?:produces|creates) an electric field "
                    r"in (?:the )?air near earth's surface\. )?a particle",
                    rf"of charge {_CQ}",r"is acted on by a(?:n)? (?:downward |upward )?electrostatic force",
                    rf"of {_F}(?: when placed in this field)?\.",_MAG+_EFIELD):
        charge, force = abs(_value(m[1],"charge")), _positive(m[2],"force")
        return _choose(c,"force_field",f"E=|F/q|, electrostatic F={force} N, |q|={charge} C",
                       force/charge,"field")
    pair = r"an electric dipole (?:consists|consisting) of"
    equal = r"(?:a pair of equal (?:but|and) opposite point )?charges of magnitude"
    if m := _clause(q,pair,equal,_Q, separate+r"\.",_WHAT+_EFIELD,
                    r"at the point (?:midway|halfway) between the charges"):
        magnitude,dist = _positive(m[1],"charge"),_positive(m[2],"length")
        return _choose(c,"dipole_field",f"midpoint fields add, 2kq/(d/2)², q={magnitude} C, d={dist} m",
                       8*_K*magnitude/dist**2,"field")
    if m := _clause(q,pair,equal,_Q,separate+rf"(?: is in an electric field of strength {_EF})?\.",
                    _MAG+r"(?:electric )?dipole moment"):
        magnitude,dist = _positive(m[1],"charge"),_positive(m[2],"length")
        return _choose(c,"moment",f"two charges, p=q d, |q|={magnitude} C, separation={dist} m",
                       magnitude*dist,"moment")
    if m := _clause(q,r"(?:how much work is required|find the work required)",
                    rf"to turn an electric dipole ({_NUM})°",r"in a uniform electric field",
                    rf"of magnitude (?:e=)?{_EF}",r"if the dipole moment",
                    rf"has a magnitude of (?:p=)?{_slot('moment')}",rf"and the initial angle is ({_NUM})°"):
        rotation, angle = math.radians(float(m[1])), math.radians(float(m[4]))
        field,p = _positive(m[2],"field"),_positive(m[3],"moment")
        final = math.cos(angle+rotation)
        if math.isclose(final,math.cos(angle-rotation),abs_tol=1e-12):
            return _choose(c,"dipole_work",f"external work Δ(-p E cos θ), p={p}, E={field}, angles={m[4]}±{m[1]}°",
                           p*field*(math.cos(angle)-final),"energy")
    if m := _clause(q,r"two (?:electrically )?charged balls are separated",r"by a (?:short|fixed) distance,",
                    rf"producing a force of {_F}",r"between them\. keeping the charge",
                    r"of each ball the same,",r"the mass of one of the balls",
                    r"(?:but not the other )?is (?:doubled|tripled|halved)\.",
                    _WHAT+r"new electric force between the balls"):
        force = _positive(m[1],"force")
        return _choose(c,"mass_independence","fixed charge and separation, Coulomb force independent of mass",
                       force,"force",0)


def _fields(q,c):
    particle = r"(?:a|an) (electron|proton)"
    magnetic = r"(?:a )?(?:uniform )?magnetic field"
    if m := _clause(q, particle, "is released from rest in", rf"a uniform electric field of magnitude {_EF}\.",
                    _WHAT+r"acceleration of the (electron|proton)(?:\. \(ignore gravitation\.\))?"):
        if m[1]==m[3]:
            field = _positive(m[2],"field")
            return _choose(c,"acceleration",f"initial |q|E/m, {m[1]}, field={field} N/C",
                           _E*field/_MASS[m[1]],"acceleration")
    if m := _clause(q,r"(?:in a cloud chamber, )?"+particle,r"crosses at right angles",magnetic,
                    rf"of {_B}\.",r"(?:from the photograph of the (?:proton|electron)'s path )?the radius",
                    rf"of curvature is (?:measured as )?{_D}\.", _WHAT+"speed of the (electron|proton)"):
        field, radius = _positive(m[2],"magnetic"),_positive(m[3],"length")
        speed = _E*field*radius/_MASS[m[1]]
        if m[1]==m[4] and speed<.1*_C:
            return _choose(c,"orbit",f"nonrelativistic {m[1]} perpendicular to B, v=|q|Br/m, B={field}, r={radius}",
                           speed,"speed",.009)
    if m := _clause(q,_WHAT+r"force on an electrically charged oil drop",
                    r"when it moves at a speed",rf"of ({_VAL}) \(?m/s\)?",
                    r"(?:across|perpendicular to) "+magnetic, rf"whose strength is {_B}\.",
                    rf"assume that the charge on the *oil *drop is {_CQ}"):
        speed, field, charge = _scalar(m[1]), _positive(m[2],"magnetic"), abs(_value(m[3],"charge"))
        return _choose(c,"lorentz",f"perpendicular |q|vB, q={charge}, v={speed}, B={field}",
                       charge*speed*field,"force")
    if m := _clause(q,r"(?:a |an )?(?:long, )?straight wire",r"has fixed (negative|positive) charge",
                    r"with a linear charge density",rf"of magnitude {_slot('linear')}\.",
                    r"the wire is to be enclosed by",r"a coaxial, thin-walled nonconducting cylindrical shell",
                    rf"of radius {_D}\.",r"the shell is to have (positive|negative) charge",
                    "on its outside surface",r"with a surface charge density \\sigma",
                    r"that makes the net external",r"electric field zero\. (?:calculate|find) \\sigma"):
        density, radius = _positive(m[2],"linear"), _positive(m[3],"length")
        if m[1]!=m[4]:
            sigma = density*(1 if m[4]=="positive" else -1)/(2*math.pi*radius)
            return _choose(c,"coaxial",f"zero enclosed line charge, σ=-λ/(2πr), λ={m[1]} {density}, r={radius}",
                           sigma,"surface",.01)
    if m := _clause(q,r"(?:the )?energy stored in the magnetic field",
                    rf"in a (?:long )?solenoid {_D} long",rf"and {_D} (?:in )?diameter",
                    rf"wound with ({_COUNT}) turns of wire",rf"carrying a current (?:at|of) {_I},? is"):
        length,d = _positive(m[1],"length"),_positive(m[2],"length")
        n, amps = _literal_count(m[3]), _positive(m[4],"current")
        if length>=8*d:
            energy = _MU*(n*amps)**2*math.pi*(d/2)**2/(2*length)
            return _choose(c,"solenoid",f"long air core μ0 (NI)²A/(2l), N={n}, I={amps}, d={d}, l={length}",
                           energy,"energy",.015)
    wave = rf"an electromagnetic wave of *{_slot('frequency')} *is radiated"
    target = rf"to reach a point {_D} away(?: from it)?"
    request = _WHAT+r"time taken *by (?:this|the) wave"
    m = (_clause(q,wave,rf"by an antenna\. {request}",target)
         or _clause(q,wave,rf"by an antenna *{target}\.",request,"to reach the point"))
    if m:
        hz, d = _positive(m[1],"frequency"), _positive(m[2],"length")
        return _choose(c,"transit",f"free space distance/c, d={d} m, independent of f={hz} Hz",
                       d/_C,"time")
    if m := _clause(q,rf"{_FIND} the *gyrofrequency *of",particle,r"in "+magnetic,
                    rf"of ({_NUM}) kilogauss, or ({_VAL}) gauss\?"
                    rf"(?: \(a field of {_NUM} to {_NUM} kilogauss is typical of (?:ordinary |common )?laboratory iron core electromagnets\.\))?"):
        gauss = _scalar(m[3])
        if _scalar(m[2])*1000==gauss>0:
            return _choose(c,"cyclotron",f"nonrelativistic {m[1]}, |q|B/(2πm), B={gauss} G",
                           _E*float(gauss)*1e-4/(2*math.pi*_MASS[m[1]]),
                           lambda s: _value(s.replace("cps","hz"),"frequency"),.006)


def _network(q,c):
    cap = _slot("capacitance")
    if m := _clause(q, rf"a {cap} capacitor is connected", r"(?:directly )?to a battery\.",
                    r"when the capacitor is fully charged,", rf"it stores {_Q} of charge\.",
                    rf"an experimenter replaces the {cap} capacitor", rf"with ({_COUNT}) {cap} capacitors",
                    r"in (series|parallel) connected to the same battery\.",
                    r"(?:once the capacitors are fully charged, )?what charge",
                    r"is stored on each capacitor"):
        original, charge, repeat, new = (_positive(m[i],unit) for i,unit in (
            (1,"capacitance"),(2,"charge"),(3,"capacitance"),(5,"capacitance")))
        n = _literal_count(m[4])
        if original==repeat and n>=2:
            divisor = n if m[6]=="series" else 1
            return _choose(c,"capacitor_bank",f"V=Q/C={charge/original} V, identical {m[6]} bank, "
                           f"each Q={new}V/{divisor} C",new*charge/original/divisor,"charge")
    if m := _clause(q,rf"a coil (?:that has|with) a resistance of {_R}",
                    r"is connected to a cell *that",rf"develops an *emf *of {_V}\.",
                    _WHAT+r"current flowing *if",r"the internal resistance of the cell is",
                    rf"\(a\) {_R}, *and \(b\) {_R}"):
        r, v = _positive(m[1],"ohm"),_positive(m[2],"voltage")
        internal = [_positive(m[i],"ohm") for i in (3,4)]
        return _choose(c,"internal_r",f"each I=E/(R+r), E={v} V, R={r} Ω, r={internal}",
                       tuple(v/(r+x) for x in internal),lambda s:_pair(s,"current"))
    if m := _clause(q,rf"a 0 *- *{_V} voltmeter",r"has a (?:guaranteed )?accuracy",
                    rf"of ({_NUM}) *% of full[- ]scale reading\.",
                    rf"the voltage measured by the voltmeter is {_V}\.",
                    r"(?:the limiting error is in percentage|find the limiting percentage error)"):
        span, pct, reading = _positive(m[1],"voltage"), _scalar(m[2]), _positive(m[3],"voltage")
        if reading<=span and 0<pct<100:
            return _choose(c,"full_scale",f"relative error {pct}% × {span}/{reading}",
                           pct*span/reading/100, "ratio",.004)
    if m := _clause(q,rf"for a ({_NUM}) *k(?:ohm)? resistor",r"at a (?:room )?temperature",
                    rf"of ({_NUM})°c,",_WHAT+r"rms *thermal noise voltage",
                    r"for the following bandwidth range",
                    rf"\(a\) 0 to {_slot('frequency')}",rf"and \(b\) {_slot('frequency')} to {_slot('frequency')}"):
        r,t = float(m[1])*1000,float(m[2])+273.15
        a,b,d = [_positive(x,"frequency") for x in m.groups()[2:]]
        if d>b and r>0:
            return _choose(c,"johnson",f"open circuit √(4kTRΔf), R={r}, T={t} K, Δf={a},{d-b}",
                           tuple(math.sqrt(4*1.380649e-23*t*r*delta) for delta in (a,d-b)),
                           lambda s:_pair(re.sub(r"v_?rms","v",s),"voltage"))


def _pair(text, first, second=None):
    left,right = re.split(r",? *(?:and |\(?b\) )",text)
    return _value(left.removeprefix("(a) "),first),_value(right,second or first)


def _poles(text):
    n = _literal_count(text)
    if n%2 or n<2:
        raise ValueError
    return n


def _sync(f,p):
    return 120*_scalar(f)/_poles(p)


def _machines(q,c):
    # Machine scalar identities use electrical frequency in Hz and shaft
    # speed in revolutions per minute. Slip is a fraction unless marked %.
    freq = rf"({_NUM}) (?:cycle|cps|hz)"
    poles = rf"({_COUNT}) pole"
    machine = r"(?:induction )?motor"
    speed = _WHAT+"synchronous speed of"
    q = re.sub(r"(?<=\w)-(?=pole\b)", " ", q)
    if m := _clause(q, r"\(a\) a "+freq, r"alternator has "+poles+r"s\.",
                    _WHAT+r"speed *of the *alternator\?",r"\(b\) a "+freq,
                    rf"alternator has a speed of ({_NUM}) rpm\.",r"how many poles *has it"):
        rpm = _sync(m[1],m[2])
        count = 120*_scalar(m[3])/_scalar(m[4])
        if rpm>0 and count>0 and count%2==0:
            def values(s):
                t = re.fullmatch(rf"\(a\) ({_NUM}) rpm,? \(b\) ({_NUM}) poles",s)
                return tuple(map(_scalar,t.groups()))
            return _choose(c,"sync_pair",f"Ns=120f/P in rpm, f={m[1]},{m[3]} Hz",
                           (rpm,count), values,0)
    if m := _clause(q, r"\(a\) "+speed+r" an?", poles, machine,
                    r"when supplied with power", "from a "+freq+r" source\.",
                    r"\(b\) "+speed,freq,machine+"s having",poles+r"s\.",
                    r"\(c\) the rotor speed of a",poles,freq,
                    machine+rf" is ({_NUM}) rpm\.",_WHAT+r"percent slip\.",
                    r"\(d\) "+_WHAT+"speed of a",freq+", *"+poles,machine,
                    rf"if the slip (?:s )?is ({_NUM})"):
        n1,n2,n3,n4 = _sync(m[2],m[1]), _sync(m[3],m[4]), _sync(m[6],m[5]), _sync(m[8],m[9])
        s3,s4 = 1-_scalar(m[7])/n3, _scalar(m[10])
        if 0<=s3<1 and 0<=s4<1 and min(n1,n2,n3,n4)>0:
            return _choose(c,"slip_vector",f"synchronous rpm=120f/P, Ns={n1,n2,n3,n4}, s=1-N/Ns",
                           (n1,n2,100*s3,n4*(1-s4)),
                           lambda s:tuple(_scalar(x.strip()) for x in s.split(",")),.0015)
    if m := _clause(q, _WHAT+"synchronous speed of an?",poles, machine,
                     r"(?:at|supplied by|with) (?:a )?"+freq+r"(?: source)?"):
        n = _sync(m[2],m[1])
        if n:
            return _choose(c,"rpm",f"Ns=120f/P, f={m[2]} Hz, P={m[1]}",n,"rpm",.001)
    if m := _clause(q,r"an induction motor (?:carries|has)",rf"a rotor current per phase of {_I}",
                    rf"(?:when loaded )?until the slip is ({_NUM}) *(?:%|percent)\.",
                    rf"if the rotor effective resistance is {_R}",r"per phase, "+_WHAT+"internal power",
                    "developed per phase"):
        amps,ohms = _positive(m[1],"current"),_positive(m[3],"ohm")
        slip = _scalar(m[2])/100
        if 0<slip<1:
            return _choose(c,"rotor",f"per phase I²R(1-s)/s, I={amps} A, R={ohms} Ω, s={slip}",
                           amps**2*ohms*(1-slip)/slip,"power")
    if m := _clause(q,r"in a d-?c machine", poles,r"(wave|lap) winding is used\.",
                    r"(?:the )?number of parallel paths (?:are|is)"):
        count = _poles(m[1])
        return _choose(c,"paths",f"simplex {m[2]} winding, poles={count}, paths P for lap or 2 for wave",
                       count if m[2]=="lap" else 2,_scalar,0)
    if m := _clause(q,r"in a lap winding d-?c machine",rf"number of conductors (?:are|is) ({_COUNT})",
                    rf"and number of parallel paths (?:are|is) ({_COUNT})\.",_WHAT+"average pitch"):
        z,p = _literal_count(m[1]), _poles(m[2])
        if z%p==0 and z>p and z%2==0:
            return _choose(c,"lap_pitch",f"simplex lap, average pitch Z/P, Z={z}, P={p}",
                           F(z,p),_scalar,0)
    if m := _clause(q, "a "+poles, r"generator has a lap winding\.",rf"if there are ({_COUNT}) inductors *on",
                    "the surface of the armature,",rf"and if the flux is ({_VAL}) lines per pole,",
                    "what will be the voltage",r"between the brushes *at a speed",rf"of ({_NUM}) revolutions per minute\?",
                    r"\(b\) what voltage will the generator",r"in part \(a\) develop if *the winding *be",
                    r"wave connected, other conditions remaining as before"):
        p,z = _poles(m[1]), _literal_count(m[2])
        flux,n = _scalar(m[3])*F(1,10**8),_scalar(m[4])
        if z%p==0 and n*flux>0:
            lap = flux*z*n/60
            return _choose(c,"windings",f"E=PΦZN/(60A), Φ={flux}, Z={z}, N={n}, simplex paths {p} and 2",
                           (lap,lap*p/2),lambda s:_pair(s,"voltage"))
    if m := _clause(q,rf"a {_V} shunt motor has an armature", rf"whose resistance is {_R}\.",
                    r"assuming a voltage across",rf"the brush contacts of {_V},",
                    r"what armature current will flow",rf"\(a\) when the counter *emf *is {_V}\?",
                    r"\(b\) if the motor load is increased",rf"so that the counter *emf *drops to {_V}"):
        v,brush,e1,e2 = (_positive(m[i],"voltage") for i in (1,3,4,5))
        r = _positive(m[2],"ohm")
        if v-brush>e1>e2:
            return _choose(c,"back_emf",f"Ia=(V-Vb-E)/Ra, V={v}, Vb={brush}, E={e1},{e2}, Ra={r}",
                           ((v-brush-e1)/r,(v-brush-e2)/r),lambda s:_pair(s,"current"))
    if m := _clause(q,rf"a (?:certain )?{_V} shunt generator",rf"has an armature and brush resistance of {_R}",
                    rf"at full load of {_I}\.",rf"the resistance of the shunt field is {_R},",
                    r"and the stray power losses",rf"are found to be {_slot('power')}\.",
                    _WHAT+"full-load efficiency of the generator"):
        v,r,i,rfld,w = [_positive(t,d) for t,d in zip(m.groups(),("voltage","ohm","current","ohm","power"))]
        loss = r*(i+v/rfld)**2+v*v/rfld+w
        return _choose(c,"generator_efficiency",f"shunt generator VI/(VI+Ia²Ra+V²/Rf+stray), "
                       f"useful={v*i} W, losses={loss} W",v*i/(v*i+loss),"ratio")
    if m := _clause(q,rf"a ({_NUM}) kva (?:distribution )?transformer",rf"has a {_V} secondary winding\.",
                    r"the equivalent internal resistance",r"of this transformer, referred to that winding,",
                    rf"is {_R}\.",rf"the core loss *of this transformer is {_slot('power')}\.",
                    r"at what *kva *load will",r"this transformer *operate at maximum efficiency"):
        va = _scalar(m[1])*1000
        v,r,p = (_positive(m[i],d) for i,d in ((2,"voltage"),(3,"ohm"),(4,"power")))
        apparent = v*math.sqrt(p/r)
        return _choose(c,"transformer_peak",f"single-phase maximum η at I²R=Pcore, V={v}, R={r}, "
                       f"Pcore={p}, rated={va} VA",apparent,
                       lambda s: float(va*_quantity(s.removesuffix(" of rated load"),"ratio"))
                       if s.endswith(" of rated load") else _quantity(s,"va"))


def infer(question: str, choices: tuple[str,...]) -> tuple[int,str,str,str] | None:
    if (not isinstance(question,str) or not 1<=len(question)<=600 or
            not isinstance(choices,tuple) or not 2<=len(choices)<=26 or
            not all(isinstance(s,str) and 0<len(s)<=500 for s in choices)):
        return
    if not re.search(r"charg|electr|voltage|alternator|transformer|generator|induction|winding|"
                     r"capacitor|resistor|coil|magnetic|impedance|load|voltmeter|motor|vswr",question,re.I):
        return
    q = _text(question)
    c = tuple(map(_text,choices))
    if not q or any(not s for s in c) or len(set(c))!=len(c):
        return
    try:
        for model in (_electrostatics,_fields,_network,_machines,_waves):
            answer = model(q,c)
            if answer is not None:
                return answer
    except (ValueError, ArithmeticError, AttributeError, IndexError, KeyError):
        return


def _sign(s):
    return -1 if s=="-" else 1


def _radical(value):
    a,_,b=value.partition("√")
    return float(a)*(math.sqrt(float(b)) if b else 1)


def _waves(q,c):
    if m := _clause(q,rf"when a generator is (?:being )?driven at ({_NUM}) rpm,",
                    rf"the generated *emf *is {_V}\.",_WHAT+r"generated *emf *\(a\)",
                    rf"if the field flux is (decreased|increased) by ({_NUM}) *(?:%|percent)",
                    r"with the speed remaining unchanged,","and \\(b\\) if the speed is",
                    rf"(reduced|increased) to ({_NUM}) rpm,","the field flux remaining unchanged"):
        n, emf, pct, other = _scalar(m[1]),_positive(m[2],"voltage"), _scalar(m[4]),_scalar(m[6])
        if min(n,emf,pct,other)>0 and pct<100 and ((other<n)==(m[5]=="reduced")):
            frac = 1+(1 if m[3]=="increased" else -1)*pct/100
            return _choose(c,"scaling",f"generator E proportional to nΦ, independent changes ×{frac}, ×{other/n}",
                           (emf*frac,emf*other/n),lambda s:_pair(s,"voltage"))
    impedance = rf"({_NUM}) *([+-]) *j({_NUM}) *ohm"
    rad = rf"{_NUM}(?:√{_NUM})?"
    if m := _clause(q,rf"a voltage of ({_NUM})∠([+-]?{_NUM})° *v *is applied",
                    "to an impedance of "+impedance+r"\.",_WHAT+"current in both rectangular",
                    "and polar forms"):
        phasor = cmath.rect(float(m[1]),math.radians(float(m[2])))
        z = complex(float(m[3]),_sign(m[4])*float(m[5]))
        current = phasor/z
        def both(s):
            v = _clause(s,rf"({rad})∠([+-]?{_NUM})° *a in polar form", "and",
                        rf"({rad}) *([+-]) *j({rad}) *a in rectangular form")
            polar = cmath.rect(_radical(v[1]),math.radians(float(v[2])))
            return (abs(polar-current), abs(complex(_radical(v[3]),_sign(v[4])*_radical(v[5]))-current))
        if abs(current)>0:
            hits = []
            for i,s in enumerate(c):
                try:
                    if max(both(s))<=.002*abs(current):
                        hits.append(i)
                except (AttributeError,TypeError):
                    continue
            if len(hits)==1:
                return hits[0],"electrical_phasor",f"I=V/Z, Z={z}, both representations within 0.2% of |I|",str(current)
    if m := _clause(q, r"(?:the )?vswr(?: \(voltage standing wave ratio\))? on a", _R,
                    rf"(?:\(characteristic impedance\) )?transmission line is ({_NUM})\.",
                    rf"the distance between successive voltage minima is {_D}",
                    "while the distance from the load",rf"to the first minima is {_D}\.",
                    _WHAT+"reflection coefficient and load impedance"):
        z, vswr = _positive(m[1],"ohm"),float(m[2])
        half, distance = (_positive(x,"length") for x in m.groups()[2:])
        if 0<distance<half and vswr>1:
            gamma = -cmath.rect((vswr-1)/(vswr+1),2*math.pi*distance/half)
            load = z*(1+gamma)/(1-gamma)
            def parse(s):
                opt = re.fullmatch(rf"\\gamma_l=\[\(([+-]) *j\)/({_NUM})\], z_l=({_NUM}) *([+-]) *({_NUM}) *j ohm",s)
                if not opt:
                    raise ValueError
                return _sign(opt[1])/float(opt[2]),float(opt[3]),_sign(opt[4])*float(opt[5])
            if abs(gamma.real)<1e-10:
                return _choose(c,"standing_wave",f"lossless ΓL=-|Γ|exp(j4πd/λ), λ={2*half}, d={distance}, "
                               f"ZL={z}(1+Γ)/(1-Γ), imag Γ and Re/Im ZL",
                               (gamma.imag,load.real,load.imag),parse)
    if m := _clause(q,rf"a {_V} pulse is incident",rf"on a {_R} load(?: \(z_l=r_l\))?",
                    r"in a line with characteristic resistance",rf"of (?:z_0=r_0=)?{_R}\.",
                    _WHAT+r"following:? a\) incident current pulse,",r"b\) reflection coefficient,",
                    r"c\) reflected voltage pulse,",r"d\) reflected current pulse,",
                    r"e\) net voltage and current at the load"):
        v,load,z = _positive(m[1],"voltage"), _positive(m[2],"ohm"), _positive(m[3],"ohm")
        g,i = (load-z)/(load+z),v/z
        wanted = (i,g,g*v,-g*i,v*(1+g),i*(1-g))
        def pulses(s):
            pieces = s.split(", ")
            keys = ("incident current pulse","reflection coefficient","reflected voltage pulse",
                    "reflected current pulse","net voltage at the load","net current at the load")
            if tuple(p.partition(":")[0] for p in pieces)!=keys:
                raise ValueError
            fields = [p.partition(": ")[2] for p in pieces]
            return tuple(_value(field,unit) if unit else float(field) for field,unit in zip(
                fields,("current",None,"voltage","current","voltage","current")))
        return _choose(c,"pulse",f"real termination Γ=({load}-{z})/({load}+{z}), "
                       f"I+={i}, V-=ΓV+, I-=-ΓI+, then sum",wanted,pulses)
    if m := _clause(q,_WHAT+"ratio of reflected power",r"to incident power,? for a",
                    rf"{_R} load on a {_R} line\.",rf"suppose a {_R} load is used",
                    rf"instead of the {_R} load,",r"what does it signify for",
                    rf"an incident power of {_slot('power')}"):
        a,z,b,repeat = [_positive(x,"ohm") for x in m.groups()[:4]]
        incident = _positive(m[5],"power")
        if repeat==a and a!=b:
            def option(s):
                p=_clause(s,rf"({_NUM}) percent of the power is reflected;",
                          rf"source supplies (all the )?{_slot('power')} power",
                          rf"to the load with {_R}")
                if not p or (p[2] and z!=b):
                    raise ValueError
                return _scalar(p[1])/100,_value(p[3],"power"),_value(p[4],"ohm")
            ratio1,ratio2 = ((load-z)**2/(load+z)**2 for load in (a,b))
            return _choose(c,"reflected_power",f"real loads R={a},{b}, Γ=(R-Z0)/(R+Z0), "
                           f"Z0={z}, first Γ², second P(1-Γ²), R2", (ratio1,incident*(1-ratio2),b),option)
