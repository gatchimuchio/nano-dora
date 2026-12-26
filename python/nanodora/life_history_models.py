# SPDX-License-Identifier: Apache-2.0
"""Finite life-history and community observation laws, using supplied observations only."""
from fractions import Fraction
import math
import re
from .bulk_observation_support import sections, fractions, request_unit, result, reader
from .quantity_laws import _DIMLESS
from .quantum_linear import _single


def _life(q):
    p=sections(q,('discrete cohort life table','cohort life table','discrete life history model'),
               ('ages','survivorship','fecundity'))
    if not p:return None
    f,ask=p; a=fractions(f['ages']); l=fractions(f['survivorship']); m=fractions(f['fecundity'])
    if not a or not l or not m or not len(a)==len(l)==len(m) or len(a)<2:return None
    if a[0]!=0 or l[0]!=1 or any(x>=y for x,y in zip(a,a[1:])) or any(x<y for x,y in zip(l,l[1:])) or min(l)<0 or min(m)<0:return None
    lm=tuple(x*y for x,y in zip(l,m)); r=sum(lm)
    lab,u=request_unit(ask);lab=lab.casefold()
    t=(f'ages={a}; cohort survival={l}; fecundity={m}; lifetime age contributions={lm}',
       'per-original-individual reproduction R0=sum(l_x*m_x); generation time weighted by reproductive contributions')
    if lab in ('net reproductive rate','net reproduction number','r0'):v=r
    elif lab in ('generation time','mean generation age','mean generation time') and r>0:v=sum(x*y for x,y in zip(a,lm))/r
    elif lab in ('intrinsic growth rate','intrinsic rate of increase') and r>0:
        # Euler-Lotka: strictly decreasing with r when positive-age reproduction
        # exists. Zero-age contribution must be <1 for a finite unique root.
        if lm[0]>=1 or not any(lm[1:]):return None
        def residual(z):
            vals=[float(y)*math.exp(-z*float(x)) if -z*float(x)<700 else math.inf for x,y in zip(a,lm) if y>0]
            return math.fsum(vals)-1
        lo,hi=-1.,1.
        for _ in range(32):
            if residual(lo)>0 and residual(hi)<0:break
            if residual(lo)<=0:lo*=2
            if residual(hi)>=0:hi*=2
        else:return None
        for _ in range(150):
            z=(lo+hi)/2
            if residual(z)>0:lo=z
            else:hi=z
        v=0 if r==1 else (lo+hi)/2
        t+=('exact discrete Euler-Lotka root sum(l_x*m_x*exp(-r*x))=1',)
    elif mt:=re.fullmatch(r'(?:conditional survival probability|conditional survivorship) from age (\d+) to age (\d+)',lab):
        i,j=map(int,mt.groups())
        if i not in a or j not in a or i>=j or l[a.index(i)]<=0:return None
        v=l[a.index(j)]/l[a.index(i)]
    else:return None
    return result('cohort_life_history_'+lab.replace(' ','_'),v,_DIMLESS,'1',t,u)


def _community(q):
    p=sections(q,('sampled ecological community','community abundance model','species diversity model'),('species counts',))
    if not p:return None
    f,ask=p;c=fractions(f['species counts']);lab,u=request_unit(ask);lab=lab.casefold()
    if not c or len(c)<2 or min(c)<0 or any(x.denominator!=1 for x in c) or not sum(c):return None
    n=sum(c); probs=[x/n for x in c if x];rich=len(probs);d=sum(p*p for p in probs);h=-sum(float(p)*math.log(float(p)) for p in probs)
    vals={'total abundance':n,'species richness':rich,'simpson concentration':d,'gini-simpson diversity':1-d,
          'inverse simpson diversity':1/d,'shannon diversity':h,'shannon entropy in natural log units':h,
          'effective number of species of order 1':math.exp(h),'effective number of species of order 2':1/d}
    if rich>1:vals['pielou evenness']=h/math.log(rich)
    if n>1:vals['probability that two individuals sampled without replacement belong to different species']=1-sum(x*(x-1) for x in c)/(n*(n-1))
    if lab not in vals:return None
    return result('observed_community_'+lab.replace(' ','_'),vals[lab],_DIMLESS,'1',
                  (f'counts={c}; total={n}; observed species proportions={probs}','Shannon uses natural logs; Simpson concentration=sum(p_i²); richness counts nonzero categories'),u)


def _overlap(q):
    p=sections(q,('two community abundance profiles','community dissimilarity model'),('community a counts','community b counts'))
    if not p:return None
    f,ask=p;a=fractions(f['community a counts']);b=fractions(f['community b counts']);lab,u=request_unit(ask);lab=lab.casefold()
    if not a or not b or len(a)!=len(b) or min(a+b)<0 or sum(a+b)==0:return None
    union=sum(x>0 or y>0 for x,y in zip(a,b));inter=sum(x>0 and y>0 for x,y in zip(a,b))
    vals={'jaccard similarity':Fraction(inter,union),'jaccard dissimilarity':1-Fraction(inter,union),
          'bray-curtis dissimilarity':sum(abs(x-y) for x,y in zip(a,b))/sum(a+b),
          'sorensen similarity':Fraction(2*inter,union+inter)}
    if lab not in vals:return None
    return result('community_profile_'+lab.replace(' ','_'),vals[lab],_DIMLESS,'1',(f'aligned species counts: A={a}; B={b}',
          f'shared present species={inter}; union={union}; Bray-Curtis=sum abs differences/sum counts'),u)


def _interaction(q,choices):
    # Classification from explicitly observed net ecological effects, no
    # causal assumptions about organism identity or unobserved mechanisms.
    q=' '.join(q.strip().rstrip('?.').lower().split())
    p=re.fullmatch(r'(?:two species )?([a-z]) and ([a-z]) interact\. (?:the interaction )?(?:benefits|harms|has no net effect on) [a-z] and (?:benefits|harms|has no net effect on) [a-z]\. (?:what is|classify) (?:the|this) (?:type of )?(?:ecological interaction|interaction)',q)
    if not p or p[1]==p[2]:return ()
    effects=re.findall(r'(benefits|harms|has no net effect on) ([a-z])',q)
    if len(effects)!=2 or {x[1] for x in effects}!={p[1],p[2]}:return ()
    v=tuple(sorted(x[0] for x in effects))
    typ={('benefits','benefits'):'mutualism',('benefits','has no net effect on'):'commensalism',
         ('harms','harms'):'competition',('harms','has no net effect on'):'amensalism',('has no net effect on','has no net effect on'):'neutralism'}.get(v)
    # +,- does not uniquely distinguish exploitation subclasses such as
    # predation, herbivory and parasitism.
    if not typ:return ()
    hits=[i for i,c in enumerate(choices) if c.strip().rstrip('.').casefold()==typ]
    return _single(hits,'net_ecological_interaction_sign_classification',typ,(f'net effects={effects}; class determined by sign pair',))


def find_life_history_models(question,choices):
    if not isinstance(question,str) or len(question)>4000:return ()
    a=reader(question,choices,(_life,_community,_overlap));b=_interaction(question,choices)
    return a or b if not a or not b else ()
