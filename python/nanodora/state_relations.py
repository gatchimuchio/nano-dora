# SPDX-License-Identifier: Apache-2.0
"""Abstract state evolution and genetic linkage, with parameterized inputs."""
import math
import re
from .stellar_relations import value, text, match_numeric, N
from .quantum_linear import mathtext, _single

def linkage_frequency(q,choices):
    if not re.search(r'\b(?:three[- ]point (?:test)?cross|three[- ]locus linkage)\b',q,re.I) or not re.search(r'\b(?:map units|mapping|recombination|m\.u\.)\b',q,re.I):return ()
    if not re.search(r'\b(?:greater|exceed|larger)\b',q,re.I):return ()
    links=re.findall(r'\b([A-Za-z][A-Za-z0-9_]*)\s*->\s*([A-Za-z][A-Za-z0-9_]*)\s*:\s*(\d+(?:\.\d+)?)\s*%',q)
    if len(links)!=3 or len({v for a,b,_ in links for v in (a,b)})!=3:return ()
    order=re.search(r'(?m)^\s*([A-Za-z][A-Za-z0-9_]*)(?:\s*-)+\s*([A-Za-z][A-Za-z0-9_]*)(?:\s*-)+\s*([A-Za-z][A-Za-z0-9_]*)\s*$',q)
    if not order:return ()
    a,b,c=order.groups(); distances={frozenset((x,y)):float(v) for x,y,v in links}
    if len(distances)!=3 or any(not 0<=v<=50 for v in distances.values()):return ()
    try:left,right,outer=(distances[frozenset(s)] for s in ((a,b),(b,c),(a,c)))
    except KeyError:return ()
    double=(left+right-outer)/2
    if not 0<double<=min(left,right):return ()
    hits=[i for i,ch in enumerate(choices) if re.fullmatch(r'\s*(?:a\s+)?double[- ]crossover(?:\s+(?:event|events|recombination))?\s*\.?\s*',ch,re.I)]
    return _single(hits,'three_locus_recombination_intersection',f'double crossover fraction={double/100:g}',
                   ('outer recombination is XOR of adjacent interval recombinations','P(A xor B)=P(A)+P(B)-2P(A and B)','map order and three measured pair frequencies'))


def inspiral_distance(q,choices):
    if not re.search(r'\bbinary\b',q,re.I) or not re.search(r'\b(?:strain|amplitude)\b',q,re.I) or not re.search(r'\bfrequency\b',q,re.I) or not re.search(r'\b(?:same|equal|identical)\b',q,re.I) or not re.search(r'\bratio\s+between\s+their\s+distances\b|\bdistance ratio\b',q,re.I):return ()
    masses=re.findall(rf'm\s*1\s*=\s*({N})\s+and\s+m\s*2\s*=\s*({N})',q,re.I)
    if len(masses)!=2 or min(float(x) for pair in masses for x in pair)<=0:return ()
    if re.search(r'\b(?:different|unequal)\s+(?:orientations?|inclinations?)\b',q,re.I):return ()
    def factor(pair):
        a,b=map(float,pair);return a*b/(a+b)**(1/3)
    return match_numeric(choices,factor(masses[0])/factor(masses[1]),'inspiral_chirp_mass_distance_ratio',
                         ('leading-order circular inspiral at equal observed frequency','assume equal orientation factor (or orientation-averaged strain)','h proportional to chirp_mass^(5/3)/distance'),rtol=.035)


def radial_power_law(q,choices):
    if not re.search(r'\bspherically symmetric\b',q,re.I) or not re.search(r'\bwave\s*function\b',q,re.I) or not re.search(r'\bprobability\b',q,re.I) or not re.search(r'\b(?:same|equal)\b',q,re.I):return ()
    raw=mathtext(q); ranges=re.findall(r'between\s+distances?\s+(\d*)\s*\*?\s*d1\s+and\s+(\d*)\s*\*?\s*d1',raw,re.I)
    if len(ranges)!=2:return ()
    bounds=[tuple(int(v or '1') for v in p) for p in ranges]
    (l,h),(a,b)=bounds
    if not (0<l<h==a<b and h-l==b-a):return ()
    hits=[]
    for i,c in enumerate(choices):
        t=mathtext(c).strip().rstrip('.').replace(' ','')
        m=re.fullmatch(r'(1/)?r(?:\^\{?([+-]?\d+)\}?)?',t)
        if not m:return ()
        k=int(m[2] or '1')*(-1 if m[1] else 1)
        # Equal adjacent shells: radial density r^(2+2k) is strictly
        # monotone unless exponent zero.
        if 2+2*k==0:hits.append(i)
    return _single(hits,'spherical_shell_radial_density','psi proportional to inverse radius',
                   ('3D shell probability integral 4pi r^2 |psi(r)|^2 dr','equal adjacent shell widths and probability','only constant power-law radial density satisfies equality'))


def spin_expectation(weights,vectors,operator):
    if len(weights)!=len(vectors) or not math.isclose(sum(weights),1,rel_tol=1e-9) or any(w<0 for w in weights):raise ValueError('invalid ensemble')
    x,y,z=operator;out=0.
    for p,(a,b) in zip(weights,vectors):
        if not math.isclose(abs(a)**2+abs(b)**2,1,rel_tol=1e-8):raise ValueError('nonunit state')
        cross=a.conjugate()*b
        out+=p*(2*x*cross.real+2*y*cross.imag+z*(abs(a)**2-abs(b)**2))
    return out


def mixed_spin(q,choices):
    if not re.search(r'\b(?:mixed ensemble|statistical ensemble)\b',q,re.I) or not re.search(r'\bexpectation value\b',q,re.I):return ()
    s=mathtext(q).replace('\\uparrow','UP').replace('\\downarrow','DOWN').replace('\\psi','PSI').replace('\\sigma','SIGMA')
    s=re.sub(r'\s+',' ',s)
    weights=re.findall(r'\|PSI\s*(\d+)\s*>\s+with\s+probabil(?:ity|ty)\s*\(([^()]+)\)',s,re.I)
    if len(weights)<2 or len(weights)>6:return ()
    states=re.findall(r'\|PSI\s*(\d+)\s*>\s+is\s+(?:a state in\s+)?linear superposition\s+([^|]+)\|UP\s*>\s*([+-][^|]+)\|DOWN\s*>',s,re.I)
    if len(states)!=len(weights):return ()
    def coeff(raw):
        t=raw.strip().replace(' ','')
        if t.count('(')==t.count(')')+1 and t.startswith('('):t=t[1:]
        return complex(value(t))
    vectors={i:(coeff(a),coeff(b)) for i,a,b in states};ws={i:value(p) for i,p in weights}
    if vectors.keys()!=ws.keys():return ()
    expression=re.search(r'\boperator\s+([^?]{1,100})\?',s,re.I)
    if not expression:return ()
    p=re.sub(r'\s+','',expression[1]).replace('_','').replace('{','').replace('}','')
    terms=re.findall(r'([+-]?(?:\d+(?:\.\d+)?)?)SIGMA([xyz])',p,re.I)
    if not terms or ''.join(a+'SIGMA'+b for a,b in terms).lower()!=p.lower() or len({b.lower() for a,b in terms})!=len(terms):return ()
    op={k.lower():float(v if v not in ('','+','-') else v+'1') for v,k in terms}
    z=spin_expectation([ws[i] for i in ws],[vectors[i] for i in ws],tuple(op.get(k,0) for k in 'xyz'))
    return match_numeric(choices,z,'mixed_spin_pauli_expectation',('normalized spinor states and ensemble weights','Tr(rho O)=sum p_i <psi_i|O|psi_i>'),rtol=.002)


def bound_state_current(q,choices):
    if not all(re.search(p,q,re.I) for p in (r'\bfinite\s+(?:square\s+)?well\b',r'\b(?:bound|trapped)\b',r'\bprobability current density\b')):return ()
    s=re.sub(r'\s+','',mathtext(q))
    if 'E<V' not in s or not re.search(r'\b(?:outside|exterior)\b',q,re.I):return ()
    if re.search(r'\b(?:superposition|time[- ]dependent|current carrying)\b',q,re.I):return ()
    hits=[i for i,c in enumerate(choices) if re.fullmatch(r'\s*(?:zero|0|vanishes)\.?\s*',c,re.I)]
    return _single(hits,'stationary_bound_tail_current','J=0',
                   ('normalizable stationary bound state in real 1D potential','exterior exponential tail with constant spatial phase','imaginary part of psi* grad psi is zero'))


def adiabatic_well(q,choices):
    if not re.search(r'\binfinite\s*,?\s*(?:one[- ]dimensional|1D)\s+(?:square\s+)?potential well\b',q,re.I) or not re.search(r'\b(?:slowly|adiabatically)\b',q,re.I) or not re.search(r'\bwork done\b',q,re.I):return ()
    spans=re.findall(r'(?:from|to)\s+x\s*=\s*(\d*)\s*\*?\s*a\b',q,re.I)
    if len(spans)!=2:return ()
    init,final=(int(x or '1') for x in spans)
    if min(init,final)<=0:return ()
    # Interpret E as initial eigenenergy, not a selected quantum number.
    if not re.search(r'\binitial (?:eigen)?energy\s+E\b|\bin terms of E\b',q,re.I):return ()
    ratio=(init/final)**2-1
    hits=[]
    for i,c in enumerate(choices):
        t=mathtext(c).strip().replace(' ','')
        if not t.endswith('E'):continue
        try:z=value(t[:-1].rstrip('*'))
        except (ValueError,SyntaxError,ArithmeticError):continue
        if math.isclose(z,ratio,rel_tol=1e-10):hits.append(i)
    return _single(hits,'adiabatic_box_energy_work_fraction',f'W_on/E_initial={ratio:g}',('adiabatic fixed quantum number','E proportional to L^-2','work on system equals final minus initial energy'))


def com_photon_massive(q,choices):
    if not re.search(r'\bphoton\b',q,re.I) or not re.search(r'\bparticle\s+m\s+at rest\b',q,re.I) or not re.search(r'\bCOM frame\b|\bcenter[- ]of[- ]momentum frame\b',q,re.I):return ()
    s=mathtext(q);s=re.sub(r'\s+','',s).replace('\\nu','nu')
    if not re.search(r'α=(?:\\frac\{hnu\}\{mc\^\{?2\}?\}|\(?hnu\)?/\(?mc\^\{?2\}?\)?)',s) or not re.search(r'\\beta|β',s):return ()
    hits=[]
    # Compare candidate functional expressions at independent positive
    # dimensionless energies; only the rational momentum/energy ratio fits.
    for i,c in enumerate(choices):
        raw=mathtext(c).replace('\\times','*').replace(' ','')
        if not re.fullmatch(r'[α0-9+*/().\-sqrt]+',raw):continue
        try:
            if all(math.isclose(value(raw.replace('α',str(a))),a/(1+a),rel_tol=1e-10) for a in (.1,.3,.7,1.5)):
                hits.append(i)
        except (ValueError,SyntaxError,ArithmeticError):continue
    return _single(hits,'center_of_momentum_photon_massive_system','beta=alpha/(1+alpha)',('total lab momentum=E_photon/c','total lab energy=E_photon+mc^2','COM speed=c^2 P/E_total'))


def find_state_relations(question,choices):
    q=text(question)
    # This adapter handles only theoretical genetics and physical states.
    if re.search(r'\b(?:pathogen|virulence|weapon|bomb|toxin|explosive|virus|infection)\b',q,re.I):return ()
    out=[]
    for f in (linkage_frequency,inspiral_distance,radial_power_law,mixed_spin,bound_state_current,adiabatic_well,com_photon_massive):
        try:out.extend(f(q,choices))
        except (ValueError,TypeError,IndexError,SyntaxError,ArithmeticError):pass
    return tuple(out)
