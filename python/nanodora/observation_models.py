# SPDX-License-Identifier: Apache-2.0
"""Conditional observation models: optical geometry, electrochemical activities, stellar signals."""
import math
import re
from .stellar_relations import N,text,n,one,value,match_numeric
from .quantum_linear import mathtext,_single
from .observational_physics import C,RSUN


def meridian_airmass(q,choices):
    if not re.search(r'\bairmass\b',q,re.I) or not re.search(r'\b(?:optimal|minimum|lowest|best)\b',q,re.I):return ()
    lat=one(rf'\b({N})\s*degrees?\s+(north|south) latitude\b',q)
    if lat is None:return ()
    site=float(lat[0])*(-1 if lat[1].lower()=='south' else 1)
    if abs(site)>90:return ()
    stars=re.findall(rf'(?m)^\s*(Star\s*\d+)\s*:[^\n]*?\bDec\s*=\s*({N})\s*(?:deg|degrees?|°)\b',q,re.I)
    if len(stars)<2:return ()
    angles={re.sub(r'\s+','',k).lower():abs(site-float(d)) for k,d in stars if abs(float(d))<=90}
    if len(angles)!=len(stars):return ()
    m=min(angles.values())
    if m>=90:return ()
    hits=[i for i,c in enumerate(choices) if math.isclose(angles.get(re.sub(r'\s+','',c).lower(),math.inf),m,abs_tol=1e-6)]
    return _single(hits,'minimum_meridian_airmass_from_declination',f'minimum zenith distance={m:g} degrees',
                   ('compare each star at its own upper transit, since no observation time is given','zenith distance=abs(latitude-declination)','airmass increases monotonically with zenith distance'))


def redox_complexation(q,choices):
    # This accepts a theoretical fixed-free-ligand equilibrium, not a
    # composition-preparation or synthesis instruction.
    if not re.search(r'\bredox potential\b',q,re.I) or not re.search(r'\bcomplex formation constant\b',q,re.I) or not re.search(r'\bequilibrium concentration\b',q,re.I):return ()
    couple=one(r'\bE\s*0\s+for the\s+([A-Z][a-z]?)\((III|II)\)/([A-Z][a-z]?)\((II|I)\)\s+system is\s+([+-]?\d+(?:\.\d+)?)\s*V',q)
    if couple is None or couple[0]!=couple[2]:return ()
    atom,high,_,low,e0=couple
    if (high,low) not in (('III','II'),('II','I')):return ()
    acid=re.escape(atom)
    ox=n(rf'\bconcentration\s+(?:of\s+)?{acid}\({high}\)\s+ion\s+is\s+(?:equal to\s+)?({N})\s*M',q)
    red=n(rf'\bconcentration\s+(?:of\s+)?{acid}\({low}\)\s+ion\s+is\s+(?:equal to\s+)?({N})\s*M',q)
    temp=n(rf'\b(?:at\s+)?({N})\s*°\s*C\b',q)
    complex_=one(rf'\b{acid}\({high}\)-([A-Za-z0-9^+-]+)\s+complex is\s+([^.,; ]+)',q)
    if None in (ox,red,temp,complex_) or min(ox,red)<=0:return ()
    ligand,constant=complex_; beta=value(constant)
    free=one(rf'\bequilibrium concentration of\s+{re.escape(ligand)}\s+ions\s+is\s+([^ ,;]+)\s*M',q)
    if free is None:return ()
    free=value(re.sub(r'(?<=\d)[xX](?=10)', '*',free.rstrip('.')))
    if not (free>=0 and beta>=0 and temp>-273.15):return ()
    oxidized=ox/(1+beta*free)
    E=float(e0)+(8.31446261815324*(temp+273.15)/96485.33212331001)*math.log(oxidized/red)
    hits=[]
    for i,ch in enumerate(choices):
        a=re.fullmatch(rf'\s*({N})\s*V\s*',ch,re.I)
        if a and math.isclose(float(a[1]),E,abs_tol=.008):hits.append(i)
    return _single(hits,'one_ligand_conditional_nernst_potential',f'E={E:.8g} V',
                   ('ideal activities; one-electron couple','oxidized form participates in stated 1:1 complex; free ligand independently given','free oxidized metal=total/(1+beta*L)','Nernst potential from free oxidized/reduced ratio'))


def rv_harmonic_filter(q,choices):
    if not re.search(r'\bperiodogram\b',q,re.I) or not re.search(r'\b(?:radial velocity|RV)\b',q,re.I) or not re.search(r'\bplanet\b',q,re.I) or not re.search(r'\bprojected rotational velocity\b',q,re.I):return ()
    if not re.search(r'\b(?:same radius and mass as our Sun|same radius as (?:our|the) Sun)\b',q,re.I):return ()
    vel=n(rf'\bprojected rotational velocity\b[^.?!]{{0,30}}\b(?:was|is|of)\s+({N})\s*km/s',q)
    tilt=n(rf'\b(?:axis is inclined by|inclination of)\s+({N})\s*degrees?',q)
    periods=one(r'\bpeaks?\s+at\s+(?:around|approximately|about)?\s*((?:\d+(?:\.\d+)?\s*days?\s*,\s*)+\s*(?:and\s+)?\d+(?:\.\d+)?\s*days?)',q)
    activity=n(rf'\b(?:CaII|Ca II|H\s*alpha|Ha)\b[^.?!]{{0,150}}\bpeak at\s+(?:approximately|about|around)?\s*({N})\s*days?',q)
    if None in (vel,tilt,periods,activity) or not (vel>0 and 0<tilt<=90 and activity>0):return ()
    rotation=2*math.pi*RSUN*math.sin(math.radians(tilt))/(1000*vel*86400)
    rv=list(map(float,re.findall(r'\d+(?:\.\d+)?',periods)))
    if len(rv)<2:return ()
    # A measured chromospheric indicator must independently corroborate
    # one of the first three predicted rotation harmonics.
    if not any(math.isclose(activity,rotation/k,rel_tol=.04) for k in (1,2,3)):return ()
    def contamination(period):
        return any(math.isclose(period,rotation/k,rel_tol=.04) for k in (1,2,3)) or math.isclose(period,activity,rel_tol=.04)
    surviving=[p for p in rv if not contamination(p)]
    if len(surviving)!=1:return ()
    choices_p=[]
    for c in choices:
        m=re.fullmatch(rf'\s*(?:~|≈)?\s*({N})\s*days?\s*',c,re.I)
        if not m:return ()
        choices_p.append(float(m[1]))
    hits=[i for i,p in enumerate(choices_p) if math.isclose(p,surviving[0],rel_tol=.02)]
    # A missing activity harmonic does not imply planetary origin; this
    # ranks remaining observed RV candidates, not definitive confirmation.
    return _single(hits,'activity_correlated_rotation_harmonic_screen',f'rotation={rotation:.5g} d; surviving candidate={surviving[0]:g} d',
                   ('v sin i and stellar radius imply rotation period','chromospheric activity independently corroborates rotation harmonic','reject coincident first three harmonics','remaining RV candidate is comparatively preferred, not proven planetary'))


def redshift_filter(q,choices):
    if not re.search(r'\b(?:H_alpha|H-alpha|Hα|H alpha) emission\b',q,re.I) or not re.search(r'\b(?:Sloan|SDSS) band\b',q,re.I) or not re.search(r'\bspectral coverage\b',q,re.I):return ()
    band=one(r'["“\']([ugriz])["”\']\s+(?:Sloan|SDSS) band',q)
    if band is None:return ()
    # Approximate useful band windows (Angstrom); SDSS system-response
    # curves: https://www.sdss2.org/dr6/instruments/imager/index.php
    # Rest H-alpha is 6562.8 A in air; use the low-z Hubble law as stated.
    ranges={'u':(3200,3900),'g':(4000,5500),'r':(5550,6900),'i':(7000,8500),'z':(8500,10000)}
    if not re.search(r'\b(?:linearly|inearly)[- ]approximated distances\b',q,re.I):return ()
    lo,hi=ranges[band.lower()]
    hits=[];observations=[]
    for i,c in enumerate(choices):
        p=re.search(rf'\b({N})\s*Mpc\b',c,re.I)
        if not p:return ()
        d=float(p[1])
        if not 0<d<=1000:return ()
        # Robust under a reasonable H0 interval rather than a fitted value.
        wl=[6562.8*(1+h*d/(C/1000)) for h in (65,75)]
        observations.append((d,tuple(wl)))
        if lo<=min(wl)<=max(wl)<=hi:hits.append(i)
    return _single(hits,'redshifted_emission_band_coverage',str(sorted(observations)),
                   ('rest wavelength of H-alpha; linear Hubble law with H0=65..75 km/s/Mpc','compare approximate SDSS passband across the whole H0 interval'))


def harmonic_shell_dipole(q,choices):
    if not re.search(r'\bspherical shell\b',q,re.I) or not re.search(r'\bsurface charge density\b',q,re.I) or not re.search(r'\bno charges inside or outside\b',q,re.I) or not re.search(r'\bvacuum\b',q,re.I):return ()
    s=mathtext(q)
    a=n(rf'σ\(θ\)\s*=\s*({N})\s*cos\(θ\)',s)
    if a is None:return ()
    # l=1 analytic boundary-value solution. Require exact r, R powers
    # and cosine angular dependence; compare the numerical coefficient.
    hits=[]
    for i,ch in enumerate(choices):
        t=re.sub(r'\s+','',mathtext(ch))
        m=re.fullmatch(r'φ_in=\(([-\d.]+)r/(\d+)ε0\)cos\(θ\),φ_out=\(([-\d.]+)R\^\{?3\}?/(\d+)ε0r\^\{?2\}?\)cos\(θ\)',t)
        if m and all(math.isclose(float(m[k])/float(m[k+1]),a/3,rel_tol=1e-10) for k in (1,3)):hits.append(i)
    return _single(hits,'laplace_dipole_surface_charge_boundary_solution',f'phi_in={a:g}r cos(theta)/(3 eps0); phi_out={a:g}R^3 cos(theta)/(3 eps0 r^2)',
                   ('axisymmetric l=1 Laplace solutions regular at origin and vanishing at infinity','continuity of potential at sphere','normal electric field jump equals sigma/eps0'))


def find_observation_models(question,choices):
    q=text(question)
    if re.search(r'\b(?:weapon|bomb|explosive|toxin|pathogen|infection|virus|synthesis|production protocol)\b',q,re.I):return ()
    out=[]
    for f in (meridian_airmass,redox_complexation,rv_harmonic_filter,redshift_filter,harmonic_shell_dipole):
        try:out.extend(f(q,choices))
        except (TypeError,ValueError,ArithmeticError,IndexError,SyntaxError):pass
    return tuple(out)
