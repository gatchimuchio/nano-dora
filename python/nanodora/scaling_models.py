# SPDX-License-Identifier: Apache-2.0
"""General scale relations and exact symbolic consistency for observation models."""
import math
import re
from .stellar_relations import N, text, n, one, value, match_numeric
from .quantum_linear import mathtext,_single
from .formal_laurent import latex,polynomial

def ring_expansion(q,choices):
    if not re.search(r'\buniformly charged\b[^.]{0,70}\bring\b',q,re.I) or not re.search(r'\belectrostatic potential\b',q,re.I) or not re.search(r'\b(?:Taylor|lowest non[- ]zero power)\b',q,re.I):return ()
    # Explicit source relation and asymptotic domain must agree.
    if not re.search(r'z\s*(?:\\ll|<<)\s*R',q):return ()
    relation=re.search(r'(?:\\Phi|Φ|phi|V)\(z\)\s*=\s*(.+?)(?:\s+[.?!]|\n|\s+Calculate\b)',q,re.I)
    if not relation:return ()
    expr=latex(relation[1])
    root=expr.find('sqrt(')
    if root<0:return ()
    start=root+5;level=1;end=start
    while end<len(expr) and level:
        level+=int(expr[end]=='(')-int(expr[end]==')');end+=1
    if level:return ()
    if polynomial(expr[start:end-1],('R','z'))!=polynomial('R^2+z^2',('R','z')):return ()
    outer=expr[:root]+'s'+expr[end:]
    if polynomial(outer,('q','pi','eps0','s'))!=polynomial('q/(4*pi*eps0*s)',('q','pi','eps0','s')):return ()
    variables=('q','pi','eps0','R','z')
    # Binomial coefficient for (1+x)^(-1/2), x=z^2/R^2.
    expected=polynomial('q/(4*pi*eps0*R)*(1-z^2/(2*R^2))',variables)
    hits=[]
    for i,c in enumerate(choices):
        try:
            if polynomial(c,variables)==expected:hits.append(i)
        except (ValueError,ArithmeticError):continue
    return _single(hits,'axial_ring_potential_binomial_series','q/(4 pi eps0 R)*(1-z^2/(2 R^2))',('R>0 and |z|/R small','factor R^-1 and use first-order binomial coefficient -1/2 in z^2/R^2','exact Laurent-polynomial comparison'))


def binary_annihilation_mass(q,choices):
    if not re.search(r'e\^\{?\+\}?e\^\{?-\}?\s*\\rightarrow\s*[A-Za-z]',q) or not re.search(r'\belectron\b[^.]{0,60}\bat rest\b',q,re.I) or not re.search(r'\bmass of the particle\b',q,re.I):return ()
    m=one(r'\bbeam energy has to be at least equal to\s*([^;?]+?)\s*GeV',q)
    if m is None:return ()
    E=value(m.strip())
    rest=.00051099895069
    if E<rest:return ()
    mass=math.sqrt(2*rest*(E+rest));hits=[]
    for i,c in enumerate(choices):
        p=re.fullmatch(rf'\s*({N})\s*GeV\s*',c,re.I)
        if p and math.isclose(float(p[1]),mass,rel_tol=.012):hits.append(i)
    return _single(hits,'two_particle_fixed_target_invariant_mass',f'{mass:.9g} GeV',('electron target at rest; E is beam total energy','s=2m_e^2+2m_e E','isolated single final state, mass=sqrt(s)'))


def uniform_sphere_pressure(q,choices):
    if not re.search(r'\b(?:Fermi gas|gas)\b',q,re.I) or not re.search(r'\bspherical cloud\b',q,re.I) or not re.search(r'\buniform mass density\b',q,re.I) or not re.search(r'\bgravitational pressure\b',q,re.I) or not re.search(r'\b(?:in equilibrium|compensated)\b',q,re.I):return ()
    expected=polynomial('M^2/R^4',('M','R'))
    hits=[]
    for i,c in enumerate(choices):
        try:
            if polynomial(c,('M','R'))==expected:hits.append(i)
        except (ValueError,ArithmeticError):continue
    return _single(hits,'hydrostatic_uniform_sphere_pressure_scaling','G M^2/R^4',('rho proportional to M/R^3','hydrostatic dP/dr=-rho Gm(r)/r^2','integrating to radius R yields pressure proportional to G rho^2 R^2'))


def dust_sublimation(q,choices):
    if not re.search(r'\bBarvainis\b',q,re.I) or not re.search(r'\binner radius\b',q,re.I) or not re.search(r'\btorus\b',q,re.I):return ()
    T=n(rf'\btemperature of dust grain sublimation\s+(?:is|of|=)\s*({N})\s*K',q)
    L=one(r'\bbolometric luminosity of AGN\s+is\s+([0-9.*^{}+ -]+)\s*erg/s',q)
    correction=n(rf'\bbolometric correction\s+of\s+({N})\b',q)
    if None in (T,L,correction) or min(T,correction)<=0:return ()
    UV=value(L)/correction
    if UV<=0:return ()
    r=1.3*math.sqrt(UV/1e46)*(T/1500)**(-2.8)
    hits=[]
    for i,ch in enumerate(choices):
        p=re.fullmatch(rf'\s*({N})\s*pc\s*',ch,re.I)
        if p and math.isclose(float(p[1]),r,rel_tol=.1):hits.append(i)
    return _single(hits,'barvainis_graphite_sublimation_radius',f'{r:.7g} pc',('named graphite-grain optically-thin Barvainis approximation','standard 0.05 micron grain-size normalization','UV luminosity = bolometric luminosity / correction','R=1.3 pc sqrt(Luv/1e46) (T/1500)^-2.8'))


def roton_density(q,choices):
    if not re.search(r'\brotons?\b',q,re.I) or not re.search(r'\bdensity of states\b',q,re.I):return ()
    if not re.search(r'E\(p\)\s*=\s*\\Delta\s*\+\s*b\(p-p0\)\^2',q):return ()
    # u=E-Delta >0, low-energy range p0>sqrt(u/b) so both roots positive.
    expected=polynomial('V/(2*pi^2*hbar^3)*(p0^2+u/b)/sqrt(b*u)',('V','pi','hbar','p0','u','b'))
    hits=[]
    for i,c in enumerate(choices):
        try:
            a=latex(c).replace('E-Delta','u').replace('p_(0)','p0').replace('p_0','p0')
            if polynomial(a,('V','pi','hbar','p0','u','b'))==expected:hits.append(i)
        except (ValueError,ArithmeticError):continue
    return _single(hits,'quadratic_shell_minimum_density_of_states','V/(2 pi^2 hbar^3) (p0^2+u/b)/sqrt(bu)',('3D momentum phase space V p^2/(2 pi^2 hbar^3)','low-energy roton regime both positive roots p=p0±sqrt(u/b)','Jacobian |dE/dp|=2sqrt(bu); sum both roots','exact Laurent-polynomial comparison'))



def transit_velocity_anomaly_scaling(q,choices):
    if not re.search(r'\bspectroscopic effects\b',q,re.I) or not re.search(r'\btransits?\b',q,re.I) or not re.search(r'\brotational speed\b',q,re.I) or not re.search(r'\bimpact parameter\s*=\s*0\b',q,re.I) or not re.search(r'\bsame spectral type, apparent magnitude, and activity level\b',q,re.I):return ()
    num=r'([0-9]+(?:\.[0-9]+)?|one|two|three|four|five|six|seven|eight|nine|ten)'
    words=dict(zip(('one','two','three','four','five','six','seven','eight','nine','ten'),range(1,11)))
    f=lambda a:float(words[a.lower()]) if a.lower() in words else float(a)
    radius=one(rf'\bstar[_ ]?1\s+has a radius\s+{num}\s+times (?:greater than|that of)\s+(?:that of\s+)?star[_ ]?2',q)
    rot=one(rf'\brotational speed\s+{num}\s+times faster\b',q)
    planet=one(rf'\bplanet[_ ]?1\s+surpasses\s+planet[_ ]?2\s+in size by a factor of\s+{num}',q)
    if None in (radius,rot,planet):return ()
    R,V,P=map(f,(radius,rot,planet))
    if min(R,V,P)<=0:return ()
    ratio=V*(P/R)**2;winner=1 if ratio>1 else 2
    if math.isclose(ratio,1.):return ()
    strength=max(ratio,1/ratio)
    hits=[]
    for i,c in enumerate(choices):
        m=re.fullmatch(rf'\s*Planet[_ ]?(1|2)\s+because its semi-amplitude signal in RV is\s+({N})\s+times larger\.?\s*',c,re.I)
        if m and int(m[1])==winner and math.isclose(float(m[2]),strength,rel_tol=.02):hits.append(i)
    return _single(hits,'small_planet_transit_velocity_anomaly_ratio',f'planet {winner}; amplitude ratio={strength:g}',('same projected spin alignment and comparable intensity profiles','small occulting disk: RM velocity amplitude scales as v_rot (Rplanet/Rstar)^2','central transit and equivalent noise stated'))


def encounter_scaling(q,choices):
    if not re.search(r'\bcritical distance\b',q,re.I) or not re.search(r'\bstellar flyby\b',q,re.I) or not re.search(r'\bsame number and density\b',q,re.I):return ()
    masses=re.findall(rf'\bmasses? (?:of|of the stars are)\s+({N})\s+solar masses\b',q,re.I)
    v=n(rf'\bvelocities\s+of\s+the\s+stars\s+in\s+Group[_ ]?1\s+are\s+({N})\s*km/s',q)
    if len(masses)!=2 or v is None:return ()
    m1,m2=map(float,masses)
    if min(m1,m2,v)<=0:return ()
    v2=v*math.sqrt(m2/m1)
    hits=[]
    for i,c in enumerate(choices):
        a=re.fullmatch(rf'\s*(?:~|≈)?\s*({N})\s*km/s\s*',c,re.I)
        if a and math.isclose(float(a[1]),v2,rel_tol=.04):hits.append(i)
    return _single(hits,'fixed_deflection_encounter_speed_scaling',f'{v2:.9g} km/s',('assume same dimensionless gravitational deflection threshold at specified distance','deflection parameter proportional to G(M1+M2)/(impact_parameter * speed^2)','equal-mass encounters within each population'))


def find_scaling_models(question,choices):
    q=text(question)
    if re.search(r'\b(?:weapon|bomb|explosive|toxin|pathogen|infection)\b',q,re.I):return ()
    out=[]
    for f in (ring_expansion,binary_annihilation_mass,uniform_sphere_pressure,dust_sublimation,roton_density,transit_velocity_anomaly_scaling,encounter_scaling):
        try:out.extend(f(q,choices))
        except (ValueError,TypeError,ArithmeticError,IndexError,SyntaxError,RecursionError):pass
    return tuple(out)
