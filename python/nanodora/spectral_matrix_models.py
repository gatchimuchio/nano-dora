# SPDX-License-Identifier: Apache-2.0
"""Finite spectroscopic inverse observations and independent isotope/spin groups."""
from fractions import Fraction
import math
import re
from collections import defaultdict
from .chemical_model_input import CONC,LENGTH
from .finite_science_units import quantity
from .quantity_laws import _DIMLESS
from .bulk_observation_support import sections,fractions,matrix,exact_solve,request_unit,result,reader


def _mixture(question):
    p=sections(question,("multicomponent absorption spectrum","beer-lambert mixture","multicomponent spectroscopic mixture"),
               ("extinction coefficient matrix","absorbances","path length"),("components",))
    if not p:return None
    fields,ask=p
    # Coefficients have explicit conventional units M^-1 cm^-1. Rows are
    # wavelengths and columns components in the supplied order.
    raw=fields['extinction coefficient matrix']
    m=re.fullmatch(r'(.+?)\s*(?:M\^?-1\s*cm\^?-1|L\s*mol\^?-1\s*cm\^?-1)',raw,re.I)
    if not m:return None
    a=matrix(m[1]);b=fractions(fields['absorbances']);l=quantity(fields['path length'],LENGTH)
    if not a or not b or l is None or l[0]<=0 or len(a)!=len(b) or any(x<0 for row in a for x in row) or any(x<0 for x in b):return None
    path=Fraction(str(l[0]*100));n=len(a[0])
    x=exact_solve(a,tuple(v/path for v in b))
    if x is None or any(v<0 for v in x):return None
    names=tuple(str(i+1) for i in range(n))
    if 'components' in fields:
        names=tuple(v.strip() for v in fields['components'].strip('[]').split(','))
        if len(names)!=n or len(set(names))!=n or not all(re.fullmatch(r'[A-Za-z][\w-]*',v) for v in names):return None
    label,display=request_unit(ask)
    if label is None:return None
    t=(f"A=epsilon*l*c; rows={len(a)}, components={names}, path={float(path)} cm",f"exact molar concentrations={x}","all supplied wavelengths fit the nonnegative unique solution")
    if label.casefold()=='total concentration':return result('beer_lambert_matrix_total',sum(x)*1000,CONC,'mol/m^3',t,display)
    m=re.fullmatch(r'(concentration|mole fraction) of (?:component\s+)?([\w-]+)',label,re.I)
    if not m or m[2] not in names:return None
    j=names.index(m[2])
    if m[1].casefold()=='concentration':return result('beer_lambert_matrix_component',1000*x[j],CONC,'mol/m^3',t,display)
    if sum(x)>0:return result('beer_lambert_matrix_molar_fraction',x[j]/sum(x),_DIMLESS,'1',t,display)
    return None


def _isotopes(question):
    p=sections(question,("independent isotope groups","molecular isotope distribution","isotope mass shift distribution"),("groups",))
    if not p:return None
    fields,ask=p
    # A group is N atoms with two isotopes, specified by heavy-atom mass
    # shift and heavy isotope probability. Distinct groups are independent.
    dist={0:Fraction(1)};groups=[]
    for field in fields['groups'].split(';'):
        m=re.fullmatch(r'\s*(\d+)\s+atoms?\s*\(\s*(?:mass )?shift\s*=\s*(\d+)\s*(?:Da|u)?\s*,\s*(?:heavy )?(?:probability|abundance)\s*=\s*([^)]*)\)\s*',field,re.I)
        if not m:return None
        n,s=map(int,m.group(1,2));v=m[3].strip();percent=v.endswith('%')
        f=fractions(v[:-1] if percent else v,maxn=1)
        if not f or not 1<=n<=100 or not 1<=s<=16:return None
        f=f[0]/(100 if percent else 1)
        if not 0<=f<=1:return None
        groups.append((n,s,f))
        if len(groups)>8 or sum(x[0]*x[1] for x in groups)>1200:return None
        nxt=defaultdict(Fraction)
        for i in range(n+1):
            weight=math.comb(n,i)*f**i*(1-f)**(n-i)
            if weight:
                for old,p0 in dist.items():nxt[old+i*s]+=p0*weight
        dist=dict(nxt)
    if sum(dist.values())!=1:return None
    label,display=request_unit(ask)
    if label is None:return None
    t=(f"independent groups (atom count, mass shift, heavy abundance)={groups}","exact binomial convolution; total probability=1")
    m=re.fullmatch(r'(?:probability|fraction|relative abundance) of (?:peak )?M\s*\+\s*(\d+)',label,re.I)
    if m:return result('independent_isotope_peak_probability',dist.get(int(m[1]),0),_DIMLESS,'1',t,display)
    m=re.fullmatch(r'(?:intensity )?ratio (?:of )?M\s*\+\s*(\d+)\s*(?:to|/)\s*M(?:\s*\+\s*(\d+))?',label,re.I)
    if m:
        den=dist.get(int(m[2] or 0),0)
        if den:return result('independent_isotope_intensity_ratio',dist.get(int(m[1]),0)/den,_DIMLESS,'1',t,display)
    if label.casefold()=='number of populated peaks':return result('independent_isotope_peak_count',len(dist),_DIMLESS,'1',t,display)
    if label.casefold()=='most probable mass shift':
        mode=[k for k,v in dist.items() if v==max(dist.values())]
        if len(mode)==1:return result('independent_isotope_peak_mode',mode[0],_DIMLESS,'1',t,display)
    return None


def _splitting(question):
    p=sections(question,("first-order nmr spin splitting","independent spin-half coupling groups","first-order spin-half nmr spectrum"),("coupling groups",))
    if not p:return None
    fields,ask=p
    dist={Fraction(0):1};groups=[]
    # Each coupling group has n equivalent spin-1/2 nuclei with equal J.
    for field in re.split(r'\s*;\s*',fields['coupling groups']):
        m=re.fullmatch(r'\s*(\d+)\s+(?:spin-half|spin-1/2|equivalent)\s*(?:nucleus|nuclei|spins?|protons?)?\s*\(\s*J\s*=\s*(.+?)\s*Hz\s*\)\s*',field,re.I)
        if not m:return None
        n=int(m[1]);v=fractions(m[2].strip(),maxn=1)
        if not 1<=n<=20 or not v or v[0]<=0:return None
        j=v[0];groups.append((n,j))
        if len(groups)>8 or math.prod(n+1 for n,j in groups)>100000:return None
        nxt=defaultdict(int)
        for k in range(n+1):
            off=(Fraction(k)-Fraction(n,2))*j
            for old,w in dist.items():nxt[old+off]+=w*math.comb(n,k)
        dist=dict(nxt)
    total=2**sum(n for n,j in groups)
    if sum(dist.values())!=total:return None
    label,display=request_unit(ask)
    if label is None:return None
    t=(f"groups={groups}",f"exact frequency offsets and merged multinomial intensities={tuple(sorted(dist.items()))[:40]}","line coincidences merged; total degeneracy conserved")
    if label.casefold() in ('number of lines','number of resolved lines','number of distinct lines'):
        return result('first_order_spin_splitting_line_count',len(dist),_DIMLESS,'1',t,display)
    if label.casefold() in ('total multiplet width','span','multiplet width'):
        return result('first_order_spin_splitting_width',max(dist)-min(dist),(0,0,-1,0,0,0),'Hz',t,display)
    if label.casefold() in ('central line relative intensity','fractional intensity of central line'):
        return result('first_order_spin_splitting_central_fraction',Fraction(dist.get(0,0),total),_DIMLESS,'1',t,display)
    m=re.fullmatch(r'(?:fractional intensity|relative abundance) of (?:line at )?([+-]?(?:\d+(?:\.\d*)?|\.\d+))\s*Hz(?: from center)?',label,re.I)
    if m:return result('first_order_spin_splitting_line_fraction',Fraction(dist.get(Fraction(m[1]),0),total),_DIMLESS,'1',t,display)
    return None


def find_spectral_matrix_models(question,choices):return reader(question,choices,(_mixture,_isotopes,_splitting))
