# SPDX-License-Identifier: Apache-2.0
"""Finite population dynamics, transition observations, and genetic mixing."""
from fractions import Fraction
import math
import re
from .quantity_laws import _DIMLESS
from .bulk_observation_support import sections,fractions,matrix,exact_solve,request_unit,result,reader


def _multiply(a,b):
    return tuple(tuple(sum(x*y for x,y in zip(row,col)) for col in zip(*b)) for row in a)


def _project(a,x,n):
    z=tuple((v,) for v in x)
    # exact binary exponentiation instead of iterative rounding
    while n:
        if n&1:z=_multiply(a,z)
        n//=2
        if n:a=_multiply(a,a)
    return tuple(v[0] for v in z)


def _populations(question):
    p=sections(question,("stage-structured population model","leslie population model","age-structured population model","stage population projection"),
               ("projection matrix","initial population","steps"),("stages",))
    if not p:return None
    fields,ask=p;a=matrix(fields['projection matrix']);x=fractions(fields['initial population']);n=fractions(fields['steps'],maxn=1)
    if not a or not x or not n or len(a)!=len(x) or len(a[0])!=len(x) or any(z<0 for row in a for z in row) or any(z<0 for z in x) or n[0].denominator!=1 or not 0<=n[0]<=256:return None
    n=int(n[0]);y=_project(a,x,n)
    names=tuple(str(i+1) for i in range(len(x)))
    if 'stages' in fields:
        names=tuple(z.strip() for z in fields['stages'].strip('[]').split(','))
        if len(names)!=len(x) or len(set(names))!=len(x) or not all(re.fullmatch(r'[A-Za-z][\w-]*',z) for z in names):return None
    label,display=request_unit(ask)
    if label is None:return None
    t=(f"stage matrix rows=destination, columns=source; stages={names}; initial={x}; n={n}",f"projected population={y}","exact nonnegative matrix projection")
    if label.casefold() in ('total population','final population','total abundance'):return result('finite_population_total',sum(y),_DIMLESS,'1',t,display)
    if label.casefold() in ('population growth factor','fold change in total population') and sum(x)>0:return result('finite_population_growth_factor',sum(y)/sum(x),_DIMLESS,'1',t,display)
    if label.casefold() in ('population growth fraction','population fractional change') and sum(x)>0:return result('finite_population_growth_fraction',(sum(y)-sum(x))/sum(x),_DIMLESS,'1',t,display)
    m=re.fullmatch(r'(population|abundance|fraction) (?:of|in) (?:stage\s+)?([\w-]+)',label,re.I)
    if not m or m[2] not in names:return None
    k=names.index(m[2]);v=y[k]
    if m[1].casefold()=='fraction':
        if sum(y)==0:return None
        v/=sum(y)
    return result('finite_population_stage_'+m[1].lower(),v,_DIMLESS,'1',t,display)


def _markov(question):
    p=sections(question,("finite biological markov chain","biological state transition model","discrete biological state process"),("transition matrix",),("initial distribution","steps","states"))
    if not p:return None
    fields,ask=p;a=matrix(fields['transition matrix']);
    if not a or len(a)!=len(a[0]) or any(z<0 for row in a for z in row) or any(sum(row)!=1 for row in a):return None
    names=tuple(str(i+1) for i in range(len(a)))
    if 'states' in fields:
        names=tuple(z.strip() for z in fields['states'].strip('[]').split(','))
        if len(names)!=len(a) or len(set(names))!=len(names) or not all(re.fullmatch(r'[A-Za-z][\w-]*',z) for z in names):return None
    label,display=request_unit(ask)
    if label is None:return None
    t=(f"row-stochastic transition matrix={a}, states={names}",)
    m=re.fullmatch(r'(?:stationary probability|stationary fraction) of (?:state\s+)?([\w-]+)',label,re.I)
    if m and m[1] in names and 'steps' not in fields and 'initial distribution' not in fields:
        n=len(a);ata=tuple(tuple(a[j][i]-(i==j) for j in range(n)) for i in range(n));v=exact_solve(ata+((1,)*n,),(0,)*n+(1,))
        if v is not None and all(x>=0 for x in v):return result('discrete_biological_stationary_probability',v[names.index(m[1])],_DIMLESS,'1',t+(f"unique normalized exact stationary distribution={v}",),display)
        return None
    m=re.fullmatch(r'(?:probability|fraction) of (?:state\s+)?([\w-]+)',label,re.I)
    if m and m[1] in names and 'steps' in fields and 'initial distribution' in fields:
        x=fractions(fields['initial distribution']);n=fractions(fields['steps'],maxn=1)
        if not x or len(x)!=len(a) or any(z<0 for z in x) or sum(x)!=1 or not n or n[0].denominator!=1 or not 0<=n[0]<=256:return None
        v=_project(tuple(zip(*a)),x,int(n[0]))
        if sum(v)==1:return result('discrete_biological_transient_probability',v[names.index(m[1])],_DIMLESS,'1',t+(f"initial={x}; final={v}; steps={n[0]}",),display)
        return None
    # First hitting probability/expected steps: explicitly named absorbing
    # boundary; reject non-unique harmonic/Poisson solutions.
    m=re.fullmatch(r'(?:expected steps|expected time in steps) from ([\w-]+) to hit ([\w-]+)',label,re.I)
    if m and m[1] in names and m[2] in names and 'steps' not in fields and 'initial distribution' not in fields:
        k=names.index(m[2]);j=names.index(m[1]);idx=tuple(i for i in range(len(a)) if i!=k)
        if j==k:return result('discrete_biological_hitting_steps',0,_DIMLESS,'1',t,display)
        u=exact_solve(tuple(tuple((i==j)-a[i][j] for j in idx) for i in idx),(1,)*len(idx))
        if u is not None and all(y>=0 for y in u):return result('discrete_biological_hitting_steps',u[idx.index(j)],_DIMLESS,'1',t+(f"exact first hitting solution={u}; target={m[2]}",),display)
    return None


def _alleles(question):
    p=sections(question,("population migration and inbreeding model","multideme allele migration model","two-allele migration model"),
               ("allele frequencies","migration matrix"),("generations","inbreeding coefficients","deme weights"))
    if not p:return None
    fields,ask=p;v=fractions(fields['allele frequencies']);a=matrix(fields['migration matrix'])
    if not v or not a or len(a)!=len(v) or len(a[0])!=len(v) or any(x<0 or x>1 for x in v) or any(x<0 for row in a for x in row) or any(sum(row)!=1 for row in a):return None
    n=fractions(fields.get('generations','1'),maxn=1)
    f=fractions(fields['inbreeding coefficients']) if 'inbreeding coefficients' in fields else (Fraction(0),)*len(v)
    if not n or n[0].denominator!=1 or not 0<=n[0]<=256 or not f or len(f)!=len(v) or any(x<0 or x>1 for x in f):return None
    p1=_project(a,v,int(n[0]));label,display=request_unit(ask)
    if label is None:return None
    def geno(j,k):
        p=p1[j];q=1-p;h=2*p*q*(1-f[j])
        return {'aa':q*q+f[j]*p*q,'AA':p*p+f[j]*p*q,'heterozygote':h,'heterozygosity':h,'allele A':p}[k]
    t=(f"migration row weights sum to 1; before={v}; after={p1}; generations={n[0]}",f"inbreeding F coefficients={f}; genotype probabilities p²+Fpq, 2pq(1-F), q²+Fpq")
    m=re.fullmatch(r'(?:frequency of )?(allele A|AA|aa|heterozygote|heterozygosity) in deme (\d+)',label)
    if m and 1<=int(m[2])<=len(v):
        if 'deme weights' in fields:return None
        return result('migration_inbreeding_deme_frequency',geno(int(m[2])-1,m[1]),_DIMLESS,'1',t,display)
    m=re.fullmatch(r'(?:overall |weighted )(?:frequency of )?(allele A|AA|aa|heterozygote|heterozygosity)',label)
    if m and 'deme weights' in fields:
        weights=fractions(fields['deme weights'])
        if not weights or len(weights)!=len(v) or sum(weights)!=1 or any(x<0 for x in weights):return None
        return result('migration_inbreeding_weighted_frequency',sum(w*geno(j,m[1]) for j,w in enumerate(weights)),_DIMLESS,'1',t+(f"deme weights={weights}",),display)
    return None


def find_population_matrix_models(question,choices):return reader(question,choices,(_populations,_markov,_alleles))
