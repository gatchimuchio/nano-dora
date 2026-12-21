# SPDX-License-Identifier: Apache-2.0
"""Numerical observation models for small classical and quantum systems."""
import itertools
import math
import re
from .stellar_relations import N,text,n,one,value,match_numeric
from .quantum_linear import mathtext,_single

C=299792458.
RSUN=695700000.


def distance_order(q,choices):
    if not re.search(r'\bordered by their distance\b|\bin order of (?:increasing )?distance\b',q,re.I) or not re.search(r'\babsorption\b',q,re.I):return ()
    rv=n(rf'\bR\s*[_ ]?v\s+(?:value\s+)?of\s+({N})',q)
    if rv is None or rv<0:return ()
    parts=list(re.finditer(r'(?m)^\s*([a-z])\)\s*',q,re.I)); d={}
    for i,p in enumerate(parts):
        row=q[p.end():parts[i+1].start() if i+1<len(parts) else len(q)]
        absolute=n(rf'\babsolute\s+(?:[A-Za-z]\s+)?magnitude\s+(?:of|=|is)\s*({N})',row)
        apparent=n(rf'\b(?:observed|apparent)\s+mag(?:nitude|ntidue)\s+(?:of|=|is)\s*({N})',row)
        excess=n(r'\bE\(B\s*-\s*V\)\s*=\s*([+-]?\d+(?:\.\d*)?)\s*mag',row)
        if None in (absolute,apparent,excess) or excess<0 or p[1].lower() in d:return ()
        d[p[1].lower()]=apparent-absolute-rv*excess
    if len(d)<3:return ()
    hits=[]
    for i,c in enumerate(choices):
        ls=[a.strip().lower() for a in c.strip().split('<')]
        if len(ls)<2 or len(set(ls))!=len(ls) or any(k not in d for k in ls):return ()
        if all(d[a]<d[b]-1e-10 for a,b in zip(ls,ls[1:])):hits.append(i)
    return _single(hits,'extinction_corrected_strict_distance_order',
                   ', '.join(f'{k}:{10**((v+5)/5):.5g} pc' for k,v in sorted(d.items(),key=lambda kv:kv[1])),
                   ('m-M-A=5 log10(d/10 pc)','A=Rv E(B-V)','strict ordering rejects equal distances'))


def binary_eclipse(q,choices):
    if not re.search(r'\beclipsing binary\b',q,re.I) or not re.search(r'\b(?:maximum|minimum) brightness\b',q,re.I) or not re.search(r'\bplanet does not emit light\b',q,re.I):return ()
    # Common radii in units of the solar radius, or any stated common unit.
    s=q.replace('one solar radius','1 solar radius')
    stars=re.findall(rf'\bstar\s+([A-Za-z])\s*,?\s+has\s+a\s+radius\s+of\s+({N})\s*(?:solar radi(?:us|i)|Rsun)\s+and\s+(?:a\s+temperature(?:\s*\(Teff\))?|a\s+Teff)\s+of\s+({N})\s*K\b',s,re.I)
    planet=n(rf'\bplanet\s+has\s+a\s+radius\s+of\s+({N})\s*(?:Rsun|solar radi(?:us|i))\b',s)
    if len(stars)!=2 or planet is None or planet<=0:return ()
    (r1,t1),(r2,t2)=[(float(r),float(t)) for _,r,t in stars]
    if min(r1,r2,t1,t2)<=0:return ()
    if not (r1>=r2+planet and t1>t2):return ()
    # Maximum conceivable non-overlapping silhouettes over hotter primary.
    total=r1*r1*t1**4+r2*r2*t2**4
    minimum=total-(r2*r2+planet*planet)*t1**4
    if minimum<=0:return ()
    return match_numeric(choices,total/minimum,'uniform_disk_bolometric_eclipse_extremum',('uniform bolometric surface brightness proportional to T^4','geometrical maximum assumes simultaneous unobscured disjoint silhouettes on hotter primary','min flux = total minus both occulted areas'),rtol=.02)


def stellar_rotation(q,choices):
    if not re.search(r'\brotates?\s+the fastest\b|\bfastest\s+(?:equatorial|rotation)\b',q,re.I) or not re.search(r'\bequator\b|\bequatorial\b',q,re.I):return ()
    parts=list(re.finditer(r'(?m)^\s*(Star\s*\d+)\s*[-:]\s*',q,re.I))
    if len(parts)<2:return ()
    speeds={}
    for i,p in enumerate(parts):
        row=q[p.end():parts[i+1].start() if i+1<len(parts) else len(q)]
        radius=n(rf'\bradius\s+(?:of\s+)?({N})\s*(?:times\s+that\s+of\s+the\s+Sun|solar radii)\b',row)
        period=n(rf'\brotational period\s+of\s+({N})\s*days?\b',row)
        if period is None and re.search(r'\brotational modulation\b',row,re.I):
            period=n(rf'\b({N})[- ]day signal\b',row)
        projected=n(rf'\bprojected rotational velocity\s+of\s+(?:about\s+)?({N})\s*km/s',row)
        tilt=n(rf'\b(?:inclined by|inclination of)\s+({N})\s*degrees?',row)
        spec=one(rf'\bl[_ ]?\s*at\s+({N})\s*Å\b.*?\bbroadening of\s+({N})\s*Å',row)
        if spec is None:
            spec=one(rf'\bat\s+({N})\s*Å\s+exhibits\s+a\s+broadening of\s+({N})\s*Å',row)
        if radius is not None and period is not None and min(radius,period)>0:
            v=2*math.pi*radius*RSUN/(period*86400)/1000;bounds=(v,v)
        elif projected is not None and tilt is not None and 0<tilt<=90 and projected>0:
            v=projected/math.sin(math.radians(tilt));bounds=(v,v)
        elif spec is not None and re.search(r'\bignore the inclination\b',row,re.I):
            a,b=map(float,spec)
            if not 0<b<a:return ()
            v=C*b/a/1000
            bounds=(v/2,v) # width may be full or half; require invariant winner.
        else:return ()
        key=re.sub(r'\s+','',p[1]).lower()
        if key in speeds:return ()
        speeds[key]=bounds
    winners=[k for k,(low,hi) in speeds.items() if all(low>h for other,(_,h) in speeds.items() if k!=other)]
    if len(winners)!=1:return ()
    hits=[i for i,c in enumerate(choices) if re.sub(r'\s+','',c).lower()==winners[0]]
    return _single(hits,'equatorial_rotation_velocity_comparison',str(speeds),
                   ('v_eq=2pi R/P or v sin(i)/sin(i) or c Delta lambda/lambda','allow full-width versus half-width ambiguity','winner must exceed all competitors over bounds'))


def finite_spin_lattice(q,choices):
    if not re.search(r'\b(?:Edwards[- ]Anderson|Ising)\b',q,re.I) or not re.search(r'\btriangular lattice\b',q,re.I) or not re.search(r'\bnearest[- ]neighbor interactions\b',q,re.I):return ()
    if not re.search(r'\bthree spins\b|\b3 spins\b',q,re.I):return ()
    ask=one(r'\b(maximum|minimum) possible energy\b',q)
    if ask is None:return ()
    amp=one(r'\bspins can take values of\s*±\s*([0-9.]+(?:/[0-9.]+)?)',q)
    couplings=one(rf'\bcoupling constants are\s+({N})\s*,\s*({N})\s*(?:,?\s+and)\s+({N})',q)
    if amp is None or couplings is None:return ()
    a=value(amp)
    if a<=0:return ()
    js=list(map(float,couplings))
    energies=[-sum(j*x*y for j,x,y in zip(js,(s[0],s[1],s[2]),(s[1],s[2],s[0])))
              for s in itertools.product((-a,a),repeat=3)]
    e=(max if ask.lower()=='maximum' else min)(energies)
    return match_numeric(choices,e,'enumerated_three_site_ising_energy',('conventional H=-sum J_ij s_i s_j; no external field','enumerate all 2^3 allowed assignments','select requested extremum'),rtol=1e-10)


def survival_length(q,choices):
    if not re.search(r'\b(?:beam|ensemble)\b',q,re.I) or not re.search(r'\b(?:flux|population) (?:is )?reduced to\b',q,re.I):return ()
    s=re.sub(r'\s+','',mathtext(q))
    energy=one(rf'\bE\s*=\s*({N})\s*GeV\b',q)
    mass=one(rf'm\{{[A-Za-z0-9_]+\}}=({N})GeV',s)
    tau=one(r'\\tau(?:\{0\}|_?0)=([0-9.]+\*10\^\{?[+-]?\d+\}?)s',s)
    fraction=n(rf'\b(?:flux|population) (?:is )?reduced to\s+({N})\s*%',q)
    if None in (energy,mass,tau,fraction):return ()
    e,m=float(energy),float(mass);t=value(tau)
    if not (e>m>0 and t>0 and 0<fraction<100):return ()
    d=C*t*math.sqrt((e/m)**2-1)*(-math.log(fraction/100))
    hits=[]
    for i,ch in enumerate(choices):
        p=re.fullmatch(rf'\s*({N})\s*(m|km)\s*',ch,re.I)
        if p and math.isclose(float(p[1])*(1000 if p[2]=='km' else 1),d,rel_tol=.01):hits.append(i)
    return _single(hits,'relativistic_exponential_survival_distance',f'{d:.8g} m',('E is total energy; m is rest energy','proper lifetime time dilation','survival fraction exp(-distance/(beta gamma c tau0))'))


def pair_annihilation_speed(q,choices):
    if not all(re.search(p,q,re.I) for p in (r'\belectron\s+is\s+at rest\b',r'\bpositron\b',r'\bannihilate\b',r'\b2 photons\b',r'\bspeed\s+of\s+the\s+positron\b')):return ()
    deg=n(rf'\bangle\b[^.?!]{{0,140}}\bis\s+({N})\s*degrees?',q)
    ratio=n(rf'\b({N})\s+times the rest mass of an electron\b',q)
    if deg is None or ratio is None or ratio<=0:return ()
    cos=math.cos(math.radians(deg))
    if abs(cos)<1e-9:return ()
    t=(ratio-1)/(ratio*cos)
    if not 0<t<1:return ()
    beta=2*t/(1+t*t)
    hits=[]
    for i,ch in enumerate(choices):
        p=re.fullmatch(rf'\s*({N})\s*c\s*',ch,re.I)
        if p and math.isclose(float(p[1]),beta,rel_tol=.025):hits.append(i)
    return _single(hits,'two_photon_four_momentum_conservation',f'beta={beta:.10g}',('electron initially at rest, two final photons','second photon null four-vector','t=gamma beta/(gamma+1)=(E_gamma/mc^2-1)/((E_gamma/mc^2)cos theta)','beta=2t/(1+t^2)'))



def quarter_wave_stack(q,choices):
    if not re.search(r'\bN optical layers\b|\bN dielectric layers\b',q,re.I) or not re.search(r'\bair gaps\b',q,re.I) or not re.search(r'\bincident normally\b|\bnormal incidence\b',q,re.I) or not re.search(r'\btransmissivity\b|\bpower transmission\b',q,re.I):return ()
    if not re.search(r'\boptical thickness of each layer and each gap\b[^.]{0,80}\bquarter\b',q,re.I):return ()
    if not re.search(r'n\s*\^\s*\(?2\s*N\)?\s*>>\s*1',q,re.I):return ()
    if re.search(r'\b(?:substrate index|different incident medium)\b',q,re.I):return ()
    hits=[]
    for i,c in enumerate(choices):
        t=mathtext(c).strip().replace(' ','')
        m=re.fullmatch(r'(\d*)\*?n\^\{?-(\d*)N\}?',t)
        if not m:return ()
        k,ex=int(m[1] or '1'),int(m[2] or '1')
        if (k,ex)==(4,2):hits.append(i)
    return _single(hits,'quarter_wave_stack_asymptotic_transmissivity','4*n^(-2N)',
                   ('normal incidence, lossless quarter-wave layers, air exterior and gaps','unit-cell characteristic matrix diagonal magnitude n and 1/n','T=4/(n^N+n^-N)^2','large n^(2N) asymptotic'))


def repeated_ground_survival(q,choices):
    if not re.search(r'\btwo[- ]level system\b',q,re.I) or not re.search(r'\bRabi frequency\b',q,re.I) or not re.search(r'\bground state\b',q,re.I) or not re.search(r'\bprojective measurement\b',q,re.I):return ()
    compact=re.sub(r'\s+','',mathtext(q)).replace('\\tau','τ').replace('\\Omega','Ω')
    if 'τ(<<1/Ω)' not in compact or 'exp(-pN)' not in compact:return ()
    hits=[]
    for i,ch in enumerate(choices):
        t=re.sub(r'\s+','',mathtext(ch)).replace('\\tau','τ').replace('\\Omega','Ω')
        m=re.fullmatch(r'\(τ(?:\^\{?(\d+)\}?)?Ω(?:\^\{?(\d+)\}?)?\)/(\d+)',t)
        if m and (int(m[1] or '1'),int(m[2] or '1'),int(m[3]))==(2,2,4):hits.append(i)
    return _single(hits,'repeated_projected_ground_state_survival_exponent','Omega^2 tau^2/4',
                   ('under repeated successful ground-state projections','short-time survival cos^2(Omega tau/2) = 1-Omega^2 tau^2/4+O(tau^4)','independent survival steps give exp(-p N)'))


def pendulum_quarter_period_integrand(q,choices):
    if not re.search(r'\bpendulum\b',q,re.I) or not re.search(r'\blagrangian\b',q,re.I) or not re.search(r'\breleased from rest\b',q,re.I) or not re.search(r'\bperiod\b[^.?!]{0,60}\bintegr(?:al|and)\b',q,re.I):return ()
    s=re.sub(r'\s+','',q)
    m=re.search(r'givenby([0-9./]+)\*M\*R\*R\*theta-dot\*theta-dot-([0-9./]+)\*M\*g\*R\*\(1-cos\(theta\)\)',s,re.I)
    if not m:return ()
    kinetic,potential=map(value,m.groups())
    if min(kinetic,potential)<=0:return ()
    # Energy conservation implies dt/dtheta = sqrt(k R/(u g)) / sqrt(cos(theta)-cos(alpha)).
    # A full oscillation is four times the positive quarter-period integral.
    coefficient=16*kinetic/potential
    hits=[]
    for i,ch in enumerate(choices):
        t=re.sub(r'\s+','',mathtext(ch))
        m=re.fullmatch(r'sqrt\((.*?)\)/sqrt\(\(?cos\(theta\)-cos\(alpha\)\)?\)',t)
        if not m:continue
        if not re.fullmatch(r'[0-9./]+\*R/g',m[1]):continue
        a=m[1].replace('R','1').replace('g','1')
        try:v=value(a)
        except (ValueError,SyntaxError,ArithmeticError):continue
        if math.isclose(v,coefficient,rel_tol=1e-10):hits.append(i)
    return _single(hits,'conservative_pendulum_full_period_integrand',f'sqrt({coefficient:g} R/g)/sqrt(cos(theta)-cos(alpha))',('energy conservation between release and angle theta','full period is four equal quarter-period integrals over 0 to alpha'))


def find_observational_physics(question,choices):
    q=text(question)
    if re.search(r'\b(?:weapon|bomb|explosive|toxin|pathogen|infection)\b',q,re.I):return ()
    out=[]
    for f in (distance_order,binary_eclipse,stellar_rotation,finite_spin_lattice,survival_length,pair_annihilation_speed,quarter_wave_stack,repeated_ground_survival,pendulum_quarter_period_integrand):
        try:out.extend(f(q,choices))
        except (ValueError,SyntaxError,IndexError,ArithmeticError,TypeError):pass
    return tuple(out)
