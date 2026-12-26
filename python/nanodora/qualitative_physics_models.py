# SPDX-License-Identifier: Apache-2.0
"""Direction of change computed from positive-domain product relations.

Every law is a signed exponent relation product(x_i^p_i)=constant. A request
may invert any member; all changed independent variables must be named and
all remaining independent inputs held fixed. Exact factors use rational powers
without floating comparisons. Opposite unsized changes are indeterminate.
"""
from fractions import Fraction as F
import math
import re
from .quantum_linear import _single

def law(name,scope,formula,fields):
    return name,scope,formula,tuple((tuple(x.split("|")),F(p)) for x,p in fields)

_LAWS=(
    law("ideal_gas","positive ideal gas equilibrium|ideal gas law","PV=nRT",(("pressure|gas pressure",1),("volume|gas volume",1),("amount of gas|moles|gas amount",-1),("absolute temperature|temperature",-1))),
    law("newtonian_gravitation","Newtonian point mass gravitational force|two Newtonian point masses","F=Gm1m2/r^2",(("gravitational force|force",1),("first mass",-1),("second mass",-1),("separation|distance",2))),
    law("coulomb_magnitude","Coulomb force magnitude between nonzero point charges in vacuum|vacuum Coulomb force magnitude","F=k|q1q2|/r^2",(("force magnitude|Coulomb force|electrostatic force magnitude",1),("first charge magnitude",-1),("second charge magnitude",-1),("separation|distance",2))),
    law("circular_orbit_period","Newtonian circular test particle orbit|Newtonian circular orbit period","T^2=4pi^2 r^3/(GM)",(("orbital period|period",2),("orbital radius|radius",-3),("central mass",1))),
    law("circular_orbit_speed","Newtonian circular test particle orbital speed|Newtonian circular orbital speed","v^2=GM/r",(("orbital speed|speed",2),("orbital radius|radius",1),("central mass",-1))),
    law("surface_gravity","Newtonian spherical body surface gravity|Newtonian spherical surface gravity","g=GM/r^2",(("surface gravity|gravitational acceleration",1),("body mass|mass",-1),("body radius|radius",2))),
    law("kinetic_energy","nonrelativistic translational kinetic energy|classical translational kinetic energy","K=mv^2/2",(("kinetic energy",1),("mass",-1),("speed",-2))),
    law("momentum_magnitude","nonrelativistic linear momentum magnitude|classical linear momentum magnitude","p=mv",(("momentum magnitude|momentum",1),("mass",-1),("speed",-1))),
    law("rotation_energy","rigid body spin kinetic energy|rigid body rotational kinetic energy","K=I omega^2/2",(("rotational kinetic energy|kinetic energy",1),("moment of inertia",-1),("angular speed|angular velocity magnitude",-2))),
    law("angular_momentum","fixed axis rigid body angular momentum magnitude|rigid body axial angular momentum magnitude","L=I omega",(("angular momentum magnitude|angular momentum",1),("moment of inertia",-1),("angular speed",-1))),
    law("hooke_energy","ideal Hooke spring energy model|ideal linear spring potential energy","U=kx^2/2",(("spring potential energy|potential energy",1),("spring constant",-1),("displacement magnitude|extension magnitude",-2))),
    law("mass_spring_period","ideal undamped mass spring oscillator|undamped linear mass spring oscillator","T=2pi sqrt(m/k)",(("period|oscillation period",2),("mass",-1),("spring constant",1))),
    law("simple_pendulum_period","small angle simple pendulum|simple pendulum in small angle limit","T=2pi sqrt(L/g)",(("period|oscillation period",2),("length|pendulum length",-1),("gravitational acceleration|surface gravity",1))),
    law("debroglie","nonrelativistic matter wave de Broglie relation|nonrelativistic de Broglie matter wave","lambda=h/(mv)",(("wavelength|de Broglie wavelength",1),("mass",1),("speed",1))),
    law("photon_frequency","photon energy frequency relation|vacuum photon energy frequency relation","E=hf",(("photon energy|energy",1),("frequency|photon frequency",-1))),
    law("photon_wavelength","vacuum photon energy wavelength relation|vacuum photon wavelength energy relation","E=hc/lambda",(("photon energy|energy",1),("wavelength|photon wavelength",1))),
    law("rc_time","ideal RC time constant model|ideal RC circuit time constant","tau=RC",(("time constant",1),("resistance",-1),("capacitance",-1))),
    law("lc_frequency","ideal LC resonance frequency model|ideal LC oscillator resonance","f=1/(2pi sqrt(LC))",(("resonance frequency|frequency",2),("inductance",1),("capacitance",1))),
    law("joule_power_v","ohmic resistor voltage power relation|ideal ohmic resistor voltage-driven power","P=V^2/R",(("power dissipation|power",1),("voltage magnitude|voltage",-2),("resistance",1))),
    law("joule_power_i","ohmic resistor current power relation|ideal ohmic resistor current-driven power","P=I^2R",(("power dissipation|power",1),("current magnitude|current",-2),("resistance",-1))),
    law("parallel_capacitance","ideal parallel plate capacitance with uniform dielectric|ideal parallel plate capacitor with negligible fringing","C=eps A/d",(("capacitance",1),("permittivity|dielectric permittivity",-1),("plate area|area",-1),("plate separation|separation",1))),
    law("capacitor_energy","ideal capacitor voltage energy relation|linear capacitor stored energy at specified voltage","U=CV^2/2",(("stored energy|energy",1),("capacitance",-1),("voltage magnitude|voltage",-2))),
    law("solenoid","ideal long solenoid field|long uniform solenoid approximation","B=mu nI",(("magnetic field magnitude|magnetic field",1),("permeability",-1),("turn density|turns per unit length",-1),("current magnitude|current",-1))),
    law("thin_diffraction","paraxial double slit fringe spacing|paraxial two slit interference","dy=lambda L/d",(("fringe spacing",1),("wavelength",-1),("screen distance",-1),("slit separation",1))),
    law("poiseuille","fully developed laminar Newtonian flow in rigid circular pipe|laminar Poiseuille pipe flow","Q=pi deltaP r^4/(8eta L)",(("volumetric flow rate|flow rate",1),("pressure difference",-1),("pipe radius|radius",-4),("dynamic viscosity|viscosity",1),("pipe length|length",1))),
    law("planar_conduction","one dimensional steady homogeneous planar heat conduction|steady planar slab heat conduction","Qdot=kA deltaT/L",(("heat flow rate|heat transfer rate",1),("thermal conductivity",-1),("area",-1),("temperature difference",-1),("thickness|length",1))),
    law("thermal_brownian","unbiased isotropic free Brownian diffusion","r_rms=sqrt(2dDt)",(("rms displacement",2),("diffusion coefficient|diffusivity",-1),("elapsed time|time",-1),("spatial dimension",-1))),
    law("stokes_terminal","rigid sphere settling in Stokes creeping flow limit|Stokes terminal settling model","v=2 delta_rho g r^2/(9eta)",(("terminal speed|settling speed",1),("density contrast|positive density difference",-1),("gravitational acceleration",-1),("particle radius|radius",-2),("dynamic viscosity|viscosity",1))),
    law("blackbody_power","ideal blackbody thermal radiative power|blackbody emitted radiant power","P=sigma A T^4",(("radiated power|radiant power|power",1),("surface area|area",-1),("absolute temperature|temperature",-4))),
    law("wien","blackbody wavelength Wien displacement law|Wien wavelength displacement relation","lambda_max*T=b",(("peak wavelength|wavelength",1),("absolute temperature|temperature",1))),
    law("inverse_square_flux","isotropic point source radiant flux|isotropic radiating point source with no attenuation","F=P/(4pi r^2)",(("irradiance|flux",1),("source luminosity|luminosity|power",-1),("distance",2))),
    law("ideal_gas_sound","calorically perfect ideal gas sound speed|ideal gas adiabatic sound speed","v^2=gamma RT/M",(("sound speed",2),("heat capacity ratio",-1),("absolute temperature|temperature",-1),("molar mass",1))),
    law("debye_screening","classical electron Debye screening model|classical electron Debye length model","lambda_D=sqrt(eps0 kT/(ne^2))",(("Debye length|screening length",2),("electron temperature|temperature",-1),("electron density|number density",1))),
    law("plasma_frequency","cold electron plasma angular frequency|cold electron plasma frequency model","omega^2=ne^2/(eps0 m_e)",(("plasma frequency|plasma angular frequency",2),("electron density|number density",-1))),
    law("maxwell_rms","classical Maxwell Boltzmann rms speed|classical Maxwell-Boltzmann particle rms speed","v_rms^2=3kT/m",(("rms speed",2),("temperature|absolute temperature",-1),("particle mass|mass",1))),
    law("classical_skin_depth","classical good-conductor skin effect|classical skin depth in good conductor","delta^2=2/(omega mu sigma)",(("skin depth",2),("frequency|angular frequency",1),("permeability",1),("conductivity",1))),
    law("carrier_transport","single carrier Drude DC transport model|single carrier Drude conductivity","sigma=nq^2 tau/m",(("conductivity",1),("carrier number density|number density",-1),("carrier charge magnitude",-2),("relaxation time",-1),("effective mass|carrier mass",1))),
    law("fermi_gas","nonrelativistic zero temperature spin one-half Fermi gas|nonrelativistic degenerate spin one-half Fermi gas","EF=hbar^2(3pi^2 n)^(2/3)/(2m)",(("Fermi energy",3),("number density|particle density",-2),("particle mass|mass",3))),
    law("thinwall_hoop","closed-end thin-walled cylindrical pressure vessel|thin wall cylindrical hoop stress model","sigma_h=Pr/t",(("hoop stress",1),("gauge pressure|pressure",-1),("radius",-1),("wall thickness|thickness",1))),
    law("euler_buckling","Euler elastic column buckling model|slender elastic Euler column","Pcr=pi^2 EI/(KL)^2",(("critical buckling load|critical load",1),("Young modulus",-1),("second moment of area",-1),("effective length factor",2),("column length|length",2))),
    law("laplace_drop","spherical liquid droplet interface|spherical droplet Laplace pressure","deltaP=2gamma/r",(("Laplace pressure|pressure difference",1),("surface tension",-1),("radius",1))),
)
_FIXED=r"(?:[, ]+)(?:(?:while|with|and)\s+)?(?:all\s+other\s+(?:independent\s+)?(?:variables|inputs|parameters|quantities|factors)\s+(?:are\s+|remain\s+|are held\s+|are kept\s+)?(?:fixed|constant|unchanged)|all\s+else\s+(?:being\s+|remains?\s+)?equal|everything\s+else\s+(?:is\s+|remains?\s+)?(?:fixed|unchanged|constant))"
_Q1=r"(?:what happens to|how does|how will)\s+(?:the\s+)?(.+?)(?:\s+change)?\s+(?:when|if|as)\s+(.+)"
_Q2=r"(?:if|when|as)\s+(.+?)\s*[,;.]\s*(?:what happens to|how does|how will)\s+(?:the\s+)?(.+?)(?:\s+change)?"
_MODES={
    "increase": {"increases","increase","rises","gets larger","becomes larger","increased","higher","goes up"},
    "decrease": {"decreases","decrease","falls","gets smaller","becomes smaller","decreased","lower","goes down"},
    "none": {"unchanged","no change","remains unchanged","remains constant","stays the same","does not change","constant","same"},
    "unknown": {"cannot be determined","insufficient information","indeterminate","depends on the magnitude of the changes","depends on relative changes"}
}
def _clean(x):return " ".join(x.strip().lower().rstrip(" ?.").split())

def _fraction(raw):
    try:
        f=F(raw)
        return f if 0<f<=10**6 else None
    except (ValueError,ZeroDivisionError):return None

def _change(text,aliases):
    text=re.sub(r"^(?:the |its )","",text.strip(),flags=re.I)
    for name,index in sorted(aliases.items(),key=lambda kv:len(kv[0]),reverse=True):
        m=re.fullmatch(re.escape(name)+r"\s+(.+)",text)
        if not m:continue
        action=m[1]
        specific={"doubles":F(2),"is doubled":F(2),"is halved":F(1,2),"halves":F(1,2),
                  "triples":F(3),"is tripled":F(3),"is quadrupled":F(4),"quadruples":F(4),
                  "remains fixed":F(1),"stays fixed":F(1),"is unchanged":F(1),"remains unchanged":F(1)}
        if action in specific:return index,specific[action],0
        if action in ("increases","is increased","rises","is raised"):return index,None,1
        if action in ("decreases","is decreased","falls","is lowered"):return index,None,-1
        m=re.fullmatch(r"(?:is multiplied by|is scaled by)\s+([0-9./]+)",action)
        if m:
            ratio=_fraction(m[1])
            if ratio:return index,ratio,0
        m=re.fullmatch(r"(increases|decreases|is increased|is decreased) by ([0-9.]+)\s*(?:%|percent)",action)
        if m:
            amount=_fraction(m[2])
            if amount is not None:
                ratio=1+amount/100 if "increase" in m[1] else 1-amount/100
                if ratio>0:return index,ratio,0
    return None

def _direction(fields,target,changes):
    # Solve the monomial identity for the requested positive target.
    p=fields[target][1]
    exponents=[-fields[index][1]/p for index,_,_ in changes]
    denom=math.lcm(*(e.denominator for e in exponents))
    known=F(1);unknowns=[]
    for (_,factor,direction),e in zip(changes,exponents):
        if factor is None:unknowns.append(direction*(1 if e>0 else -1 if e<0 else 0))
        else:known*=factor**int(e*denom)
    known_sign=(known>1)-(known<1)
    signs=set(unknowns+[known_sign])-{0}
    return (1 if signs=={1} else -1 if signs=={-1} else 0 if not signs else None),tuple(exponents),known,denom

def find_qualitative_physics_models(question,choices):
    if not isinstance(question,str) or not 8<=len(question)<=2500 or not 2<=len(choices)<=26:return ()
    q=_clean(question)
    matches=[]
    for name,scopes,formula,fields in _LAWS:
        scope="|".join(re.escape(x.lower()) for x in sorted(scopes.split("|"),key=len,reverse=True))
        m=re.match(r"^(?:(?:consider|for|in|given|assume)\s+)?(?:(?:an?|the)\s+)?(?:"+scope+r")\s*[,.;:]\s*",q)
        if not m:continue
        body=q[m.end():]
        # Fixed others must be a literal statement, either at the tail of
        # the changes or before the follow-up question.
        q1=re.fullmatch(_Q1,body)
        q2=re.fullmatch(_Q2,body)
        if q1:target,ch=q1[1],q1[2]
        elif q2:ch,target=q2[1],q2[2]
        else:continue
        ch=ch.strip()
        fixed=re.search(_FIXED+r"$",ch)
        if fixed is None:continue
        ch=ch[:fixed.start()].strip().rstrip(",")
        aliases={alias.casefold():i for i,(a,_p) in enumerate(fields) for alias in a}
        target=aliases.get(target.strip())
        if target is None:continue
        changed=[_change(t,aliases) for t in re.split(r"\s*,\s*(?:and\s+)?|\s+and\s+",ch)]
        if not changed or any(x is None for x in changed):continue
        ids=[x[0] for x in changed]
        if target in ids or len(set(ids))!=len(ids):continue
        sign,powers,factor,denom=_direction(fields,target,changed)
        result={1:"increase",-1:"decrease",0:"none",None:"unknown"}[sign]
        options=_MODES[result]
        labels=set(a.casefold() for a in fields[target][0])
        choices_matching=[]
        for i,choice in enumerate(choices):
            if not isinstance(choice,str):return ()
            c=_clean(choice)
            if c in options or any(c==label+" "+word or c=="the "+label+" "+word for label in labels for word in options):
                choices_matching.append(i)
        trace=("explicit positive physical scope="+name,formula,
               f"target={fields[target][0][0]}; independent change witnesses={ch}",
               f"solved exponents={powers}; exact known factor raised to {denom}={factor}; sign={sign}")
        matches.append((choices_matching,name,result,trace))
    if len(matches)!=1:return ()
    hits,name,result,trace=matches[0]
    return _single(hits,"qualitative_product_relation:"+name,result,trace)
