# SPDX-License-Identifier: Apache-2.0
"""Small-amplitude acoustics, rigid rotors and introductory quantum mechanics.

Models operate on typed quantities and explicit roles in the question. Each
result must select exactly one offered representation in the requested unit.
"""
from __future__ import annotations

import math
import re
from fractions import Fraction

from mmlu_thermal import _N, _parts
from mmlu_thermofluid import _text

_H=6.62607015e-34
_C=299792458.
_E=1.602176634e-19
_ME=9.1093837139e-31
_NUM=rf"({_N})"
_SCI=rf"({_N}(?: *[×x] *10\^-?\d{{1,2}})?)"
_SCALES={
    "freq":{"hz":1,"khz":1e3,"ghz":1e9,"s^-1":1,"vps":1,"cycles/sec":1},
    "speed":{"m/s":1,"m/sec":1,"ft/sec":.3048,"ft/s":.3048,"mph":.44704,"mi/h":.44704},
    "length":{"m":1,"cm":.01,"nm":1e-9,"ft":.3048,"å":1e-10,"mm":.001},
    "energy":{"j":1,"kj":1000,"ev":_E},
    "ratio":{"":1},
}


def _v(s):
    n,u,_=_parts(s)
    if u:
        raise ValueError("not a scalar")
    return n


def _pick(c,tag,formula,v,dim,*,implicit=None,rel=.003):
    if not math.isfinite(v):
        return None
    hits=[]
    for i,s in enumerate(c):
        try:
            n,u,step=_parts(s)
        except (ValueError,ArithmeticError):
            continue
        if not u and implicit is not None:
            u=implicit
        units=_SCALES[dim]
        if u not in units:
            continue
        value=v/units[u]
        if math.isclose(n,value,rel_tol=1e-12,abs_tol=1e-30) or abs(n-value)<max(abs(value)*rel,min(.5*step,.025*abs(value))):
            hits.append(i)
    if len(hits)==1:
        return hits[0],"waves_"+tag,formula+f"; SI {dim}, displayed rounding, rel tolerance {rel:g}",str(v)


def _acoustic(q,c):
    if m:=re.fullmatch(
        r"the driver of a police car hears an echo of the car['’]s siren from a wall toward which the car is moving with a speed of "
        +_NUM+r" m/s\. if the speed of sound is "+_NUM+r" m/s and the frequency of the siren is "+_NUM+
        r" hz, the driver hears the echo at a frequency nearest to which of the following",q):
        u,v,f=map(float,m.groups())
        if 0<u<v and f>0:
            return _pick(c,"moving_echo",f"stationary reflector, moving source and receiver: f*(v+u)/(v-u)={f}*({v}+{u})/({v}-{u})",f*(v+u)/(v-u),"freq")
    if m:=re.fullmatch(r"if the frequency of one source of sound is "+_NUM+
        r" hz and a (?:second|s) sound source is "+_NUM+r" hz, then when the two waves interfere with each other, the beat frequency will be",q):
        f1,f2=map(float,m.groups())
        if min(f1,f2)>0:
            return _pick(c,"beats",f"|f1-f2|=|{f1}-{f2}|",abs(f1-f2),"freq")
    if m:=re.fullmatch(r"at "+_NUM+r"°c, a pipe open at both ends resonates at a frequency of "+_NUM+
        r" (?:hz|hertz)\. at what frequency does the same pipe resonate on a particularly (?:cold|hot) day when the speed of sound is "
        +_NUM+r" percent (lower|higher) than it would be at "+_NUM+r"°c",q):
        temp,f,pct,temp2=float(m[1]),float(m[2]),float(m[3]),float(m[5])
        ratio=1+(pct/100 if m[4]=="higher" else -pct/100)
        if temp==temp2 and f>0 and ratio>0:
            return _pick(c,"pipe_speed_change",f"unchanged length and mode: f2=f1*v2/v1={f}*{ratio}",f*ratio,"freq")
    if m:=re.fullmatch(r"using the speed of sound at sea level as approximately "+_NUM+
        r" miles per hour, what is the velocity of a jet plane traveling at mach number "+_NUM,q):
        v,mach=map(float,m.groups())
        if min(v,mach)>0:
            return _pick(c,"mach",f"v=Mach*c={mach}*{v} mph",mach*v*.44704,"speed")
    if m:=re.fullmatch(r"an airplane is flying at mach "+_NUM+r" and carries a sound source that emits a "+_NUM+
        r"-hz signal\. what frequency sound does a listener hear if he is in the path of the air-plane after the airplane has passed",q):
        mach,f=map(float,m.groups())
        if 0<mach<1 and f>0:
            # "after passed" means source moving away; stationary listener.
            return _pick(c,"receding_mach",f"f/(1+Mach)={f}/(1+{mach})",f/(1+mach),"freq",rel=.004)
    if m:=re.fullmatch(r"(a sound is returned as an echo from a distant cliff in "+_NUM+
        r" (?:s|sec))\. (?:\1\. )?how far away is the cliff, assuming the velocity of sound in air to be "
        +_NUM+r" ft/sec",q):
        t,v=float(m[2]),float(m[3])
        if min(t,v)>0:
            return _pick(c,"echo_range",f"round trip: d=v*t/2={v}*{t}/2 ft",v*t*.3048/2,"length")
    if m:=re.fullmatch(r"(what is the frequency of a "+_NUM+r"-cm sound wave in sea water)\? "
        r"(?:\1\? )?the velocity of sound in sea water is (?:\\upsilon|v)="+_SCI+r" cm/sec",q):
        lam=float(m[2]);v=_v(m[3])
        if min(lam,v)>0:
            return _pick(c,"fluid_wave",f"f=v/lambda={v}/{lam} cm/s/cm",v/lam,"freq")
    if m:=re.fullmatch(r"a researcher notices that the frequency of a note emitted by an automobile horn appears to drop from "
        +_NUM+r" cycles \\bullet s\^-1 to "+_NUM+r" cycles \\bullet s\^-1 as the automobile passes him\. "
        r"from this observation he is able to calculate the speed of the car, knowing that the speed of sound in air is "+
        _NUM+r" ft \\bullet s\^-1\. what value does he obtain for the speed",q):
        high,low,v=map(float,m.groups())
        if high>low>0 and v>0:
            return _pick(c,"passage_doppler",f"stationary observer: u=v*(fapproach-frecede)/(fapproach+frecede)={v}*({high}-{low})/({high}+{low}) ft/s",
                         .3048*v*(high-low)/(high+low),"speed")
    if m:=re.fullmatch(r"in a sinusoidal sound wave of moderate loudness, the maximum pressure variations are about "+
        _SCI+r" pa above and below atmospheric pressure\. find the corresponding maximum displacement if the frequency is "+
        _NUM+r" hz\. in air at normal atmospheric pressure and density, the speed of sound is "+_NUM+
        r" m/s and the bulk modulus is "+_SCI+r" pa\. \(unit: 10\^(-\d+)\)",q):
        p,f,v,B,exp=_v(m[1]),float(m[2]),float(m[3]),_v(m[4]),int(m[5])
        if min(p,f,v,B)>0 and -20<=exp<=0:
            a=p*v/(2*math.pi*f*B)
            return _pick(c,"pressure_amplitude",f"p=B*(omega/v)*a: a={p}*{v}/(2*pi*{f}*{B}), displayed in 10^{exp} m",a/10**exp,"ratio")
    if m:=re.fullmatch(r"sound waves moving at "+_NUM+r" m/s diffract out of a speaker enclosure with an opening that is a long rectangular slit "+
        _NUM+r" m across\. at about what frequency will the sound first disappear at an angle of "+_NUM+
        r"(?:°|q) from the normal to the speaker face",q):
        v,w,theta=map(float,m.groups())
        if min(v,w)>0 and 0<theta<90:
            return _pick(c,"slit_minimum",f"first far-field slit minimum: f=v/(w*sin(theta))={v}/({w}*sin({theta} deg))",
                         v/(w*math.sin(math.radians(theta))),"freq",rel=.015)


def _pendulum(q,c):
    if m:=re.fullmatch(r"two simple pendulums a and b consist of identical masses suspended from strings of length l_a and l_b, respectively\. "
        r"the two pendulums oscillate in equal gravitational fields\. if the period of pendulum b is (twice|three times|four times|half) "
        r"the period of pendulum a, which of the following is true of the lengths of the two pendulums",q):
        scale={"twice":Fraction(2),"three times":Fraction(3),"four times":Fraction(4),"half":Fraction(1,2)}[m[1]]
        ratio=scale**2
        hits=[]
        for i,s in enumerate(c):
            if s=="l_b=l_a":
                val=Fraction(1)
            elif t:=re.fullmatch(r"l_b=(\d+(?:/\d+)?) *l_a",s):
                val=Fraction(t[1])
            elif t:=re.fullmatch(r"l_b=l_a/(\d+)",s):
                val=Fraction(1,int(t[1]))
            else:
                continue
            if val==ratio:hits.append(i)
        if len(hits)==1:
            return hits[0],"waves_pendulum_ratio",f"T proportional to sqrt(L) in small-angle limit; (Tb/Ta)^2={scale}^2",str(ratio)
    if m:=re.fullmatch(r"consider a damped harmonic oscillator\. after (one|two|three|four|five|six|seven|eight|nine|ten|\d+) cycles? the amplitude "
        r"of the oscillator has dropped to 1/e of its initial value\. find the ratio of the frequency of the damped oscillator to its natural frequency",q):
        words="one two three four five six seven eight nine ten".split()
        n=int(m[1]) if m[1].isdigit() else words.index(m[1])+1
        if not 0<n<=100:return
        k=2*n;hits=[]
        for i,s in enumerate(c):
            p=re.fullmatch(r"\\frac\{(\d+) \\pi\}\{\\sqrt\{(\d+) \\pi\^2\+1\}\}",s)
            if p and int(p[1])==k and int(p[2])==k*k:hits.append(i)
        if len(hits)==1:
            return hits[0],"waves_damped_ratio",f"exp(-beta*n*2*pi/omega_d)=1/e -> beta/omega_d=1/(2*pi*{n}); omega_d/omega_0=2*pi*n/sqrt((2*pi*n)^2+1)",f"{k}*pi/sqrt({k*k}*pi^2+1)"


def _quantum(q,c):
    if m:=re.fullmatch(r"the j=(\d+) to (\d+) rotational transition in a certain diatomic molecule occurs at "+_NUM+
        r" ghz, where 1 ghz \\equiv 10\^9 hz\. find the frequency of the j=(\d+) to (\d+) absorption in this molecule",q):
        a,b,f,d,e=int(m[1]),int(m[2]),float(m[3]),int(m[4]),int(m[5])
        if b==a+1 and e==d+1 and f>0:
            return _pick(c,"rotor",f"rigid rotor E_J=B*J*(J+1); f'/f={e}/{b}",f*1e9*e/b,"freq")
    if m:=re.fullmatch(r"when a particle of mass "+_SCI+r" g in a certain one-dimensional box goes from the n=(\d+) level to "
        r"the n=(\d+) level, it emits a photon of frequency "+_SCI+r" s\^-1\. find the length of the box",q):
        mass=_v(m[1])*1e-3;ni,nf=int(m[2]),int(m[3]);f=_v(m[4])
        if ni>nf>0 and min(mass,f)>0:
            v=math.sqrt(_H*(ni**2-nf**2)/(8*mass*f))
            return _pick(c,"box_length",f"1D infinite well: L=sqrt(h*(ni^2-nf^2)/(8*m*f)), {ni},{nf},{mass},{f}",v,"length",rel=.007)
    if m:=re.fullmatch(r"when an electron in a certain excited energy level in a one-dimensional box of length "+_NUM+
        r" (å|nm) makes a transition to the ground state, a photon of wavelength "+_NUM+
        r" nm is emitted\. find the quantum number of the initial state",q):
        L=float(m[1])*_SCALES["length"][m[2]];lam=float(m[3])*1e-9
        if min(L,lam)>0:
            n=math.sqrt(1+8*_ME*_C*L*L/(_H*lam))
            if round(n)>1 and abs(n-round(n))<.02:
                return _pick(c,"box_initial_state",f"infinite well: n=sqrt(1+8*m*c*L^2/(h*lambda)), {L},{lam}",float(round(n)),"ratio")
    if m:=re.fullmatch(r"calculate the de broglie wavelength, in (nm|cm|m), of an electron with kinetic energy "+_NUM+r" ev",q):
        energy=float(m[2])*_E
        if 0<energy<.001*_ME*_C*_C:
            lam=_H/math.sqrt(2*_ME*energy)
            return _pick(c,"de_broglie",f"nonrelativistic lambda=h/sqrt(2*m*KE); KE={energy} J",lam,"length",implicit=m[1])
    if m:=re.fullmatch(r"a ground-state hydrogen atom absorbs a photon of light that has a wavelength of "+_NUM+
        r" nm\. it then gives off a photon that has a wavelength of "+_NUM+r" nm\. what is the final state of the hydrogen atom",q):
        a,b=map(float,m.groups())
        if min(a,b)>0:
            r=1.0967758e7
            exc=1-1/(r*a*1e-9)
            fin=exc+1/(r*b*1e-9)
            if 0<exc<fin<=1:
                n1,n2=1/math.sqrt(exc),1/math.sqrt(fin)
                if n1>n2 and all(abs(n-round(n))<.025 for n in (n1,n2)):
                    return _pick(c,"hydrogen_transition",f"Rydberg: n_exc^-2=1-1/(R*lambda_abs); n_fin^-2=n_exc^-2+1/(R*lambda_emit); {n1},{n2}",float(round(n2)),"ratio")
    if m:=re.fullmatch(r"astronomers have found that many stellar objects contain hydrogen atoms that emit photons\. find the wavelength of this radiation "
        r"and express the value in centimeters \(the conventional unit used by astronomers to measure radio photon spectra\) if the approximate value "
        r"for the frequency of the(?: emitted photons|emmittedphotons) is "+_SCI+r" hz",q):
        freq=_v(m[1])
        if freq>0:return _pick(c,"photon_wavelength",f"vacuum lambda=c/f={_C}/{freq}",_C/freq,"length")
    if m:=re.fullmatch(r"what is the energy of a photon of (?:green|blue|red|yellow|violet) light \(frequency="+_SCI+r" *vps\)",q):
        freq=_v(m[1])
        if freq>0:return _pick(c,"photon_energy",f"E=h*f={_H}*{freq}",_H*freq,"energy",rel=.007)


def infer(question: str, choices: tuple[str,...]) -> tuple[int,str,str,str] | None:
    if not isinstance(question,str) or not isinstance(choices,tuple) or not 2<=len(choices)<=26 or len(question)>700:
        return None
    if not all(isinstance(x,str) and 0<len(x)<=240 for x in choices):
        return None
    if not re.search(r"\b(?:sound|siren|oscillator|pendulums|rotational transition|photon|de broglie|mach)\b",question,re.I):
        return None
    if re.search(r"\b(?:except|not|incorrect|false|weapon|radioactive|reactor|nuclear|explosive)\b",question,re.I):
        return None
    q=_text(question);c=tuple(map(_text,choices))
    try:
        proposals=[p for solver in (_acoustic,_pendulum,_quantum) if (p:=solver(q,c))]
        return proposals[0] if len(proposals)==1 else None
    except (ArithmeticError,ValueError,KeyError,IndexError):
        return None
