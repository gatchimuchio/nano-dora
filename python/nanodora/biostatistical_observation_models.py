# SPDX-License-Identifier: Apache-2.0
"""Exact observations from explicit cohort, diagnostic and survival tables."""
from fractions import Fraction
import math
import re
from .quantity_laws import _DIMLESS
from .bulk_observation_support import sections,fractions,matrix,request_unit,result,reader


def _ratio(a,b):return a/b if b else None


def _table(question):
    p=sections(question,("binary diagnostic test table","diagnostic contingency table","diagnostic test confusion matrix"),("counts",))
    if p:
        fields,ask=p;raw=fields['counts'];found={}
        for x in raw.split(','):
            m=re.fullmatch(r'\s*(TP|FN|FP|TN)\s*=\s*(\d+)\s*',x,re.I)
            if not m or m[1].upper() in found:return None
            found[m[1].upper()]=Fraction(m[2])
        if set(found)!={'TP','FN','FP','TN'}:return None
        tp,fn,fp,tn=(found[k] for k in ('TP','FN','FP','TN'));s=_ratio(tp,tp+fn);sp=_ratio(tn,fp+tn);total=tp+tn+fp+fn
        label,display=request_unit(ask)
        if label is None:return None
        key=label.casefold();v={'sensitivity':s,'specificity':sp,'false positive rate':_ratio(fp,fp+tn),'false negative rate':_ratio(fn,tp+fn),
            'positive predictive value':_ratio(tp,tp+fp),'negative predictive value':_ratio(tn,tn+fn),'prevalence':_ratio(tp+fn,total),'accuracy':_ratio(tp+tn,total),
            'f1 score':_ratio(2*tp,2*tp+fp+fn),'diagnostic odds ratio':_ratio(tp*tn,fn*fp)}
        if s is not None and sp is not None:
            v.update({'positive likelihood ratio':_ratio(s,1-sp),'negative likelihood ratio':_ratio(1-s,sp),'balanced accuracy':(s+sp)/2,'youden index':s+sp-1})
        val=v.get(key)
        if val is not None:return result('diagnostic_table_'+key.replace(' ','_'),val,_DIMLESS,'1',(f"TP={tp}; FN={fn}; FP={fp}; TN={tn}",f"exact {key}={val}"),display)
    p=sections(question,("cohort outcome table","prospective cohort contingency table","randomized cohort event table","cohort risk table"),
               ("exposed events","exposed nonevents","unexposed events","unexposed nonevents"))
    if not p:return None
    fields,ask=p
    a,b,c,d=(fractions(fields[k],maxn=1) for k in ('exposed events','exposed nonevents','unexposed events','unexposed nonevents'))
    if not all((a,b,c,d)) or any(x[0]<0 or x[0].denominator!=1 for x in (a,b,c,d)):return None
    a,b,c,d=(x[0] for x in (a,b,c,d));r1=_ratio(a,a+b);r0=_ratio(c,c+d);pall=_ratio(a+c,a+b+c+d)
    label,display=request_unit(ask)
    if label is None:return None
    key=label.casefold();v={'exposed risk':r1,'unexposed risk':r0,'overall risk':pall,'odds ratio':_ratio(a*d,b*c)}
    if r0 is not None and r1 is not None:
        v.update({'risk ratio':_ratio(r1,r0),'relative risk':_ratio(r1,r0),'risk difference':r1-r0,'absolute risk reduction':r0-r1,'relative risk reduction':_ratio(r0-r1,r0),
                  'attributable fraction among exposed':_ratio(r1-r0,r1),'number needed to treat':_ratio(1,r0-r1) if r1<r0 else None,'number needed to harm':_ratio(1,r1-r0) if r1>r0 else None})
        if pall is not None:v['population attributable fraction']=_ratio(pall-r0,pall)
    val=v.get(key)
    if val is not None:
        if key.startswith('number needed'):val=math.ceil(val)
        return result('cohort_outcome_'+key.replace(' ','_'),val,_DIMLESS,'1',(f"cohort cells=(exposed events,nonevents,unexposed events,nonevents)=({a},{b},{c},{d})",f"exact {key}={val}"),display)
    return None


def _stratified(question):
    p=sections(question,("stratified cohort outcome tables","stratified cohort contingency tables","mantel-haenszel cohort analysis"),("strata",))
    if not p:return None
    fields,ask=p;a=matrix(fields['strata'])
    # Row layout explicitly exposed event, exposed nonevent, unexposed event,
    # unexposed nonevent; each row is an independent stratum.
    if not a or len(a[0])!=4 or any(v<0 or v.denominator!=1 for row in a for v in row) or any(sum(row)==0 for row in a):return None
    label,display=request_unit(ask)
    if label is None:return None
    key=label.casefold();od_num=sum(i*l/sum(row) for row in a for i,j,k,l in (row,));od_den=sum(j*k/sum(row) for row in a for i,j,k,l in (row,))
    rr_num=sum(i*(k+l)/sum(row) for row in a for i,j,k,l in (row,));rr_den=sum(k*(i+j)/sum(row) for row in a for i,j,k,l in (row,))
    i,j,k,l=map(sum,zip(*a));v={'mantel-haenszel odds ratio':_ratio(od_num,od_den),'mantel-haenszel risk ratio':_ratio(rr_num,rr_den),'crude odds ratio':_ratio(i*l,j*k)}
    ri=_ratio(i,i+j);rk=_ratio(k,k+l)
    if ri is not None and rk is not None:v['crude risk ratio']=_ratio(ri,rk)
    val=v.get(key)
    if val is not None:return result('stratified_cohort_'+key.replace(' ','_'),val,_DIMLESS,'1',(f"explicit strata rows={a}; columns=[exposed event,exposed nonevent,unexposed event,unexposed nonevent]",f"exact {key}={val}"),display)
    return None


def _fisher(question):
    p=sections(question,("fisher exact test table","fixed-margin two-by-two table"),("table",))
    if not p:return None
    fields,ask=p;a=matrix(fields['table'])
    if not a or len(a)!=2 or len(a[0])!=2 or any(v<0 or v.denominator!=1 for row in a for v in row):return None
    x,b,c,d=map(int,a[0]+a[1]);n=x+b+c+d;r=x+b;col=x+c
    if n<=0 or n>5000 or not 0<r<n or not 0<col<n:return None
    bounds=(max(0,r+col-n),min(r,col));den=math.comb(n,r)
    weights={k:math.comb(col,k)*math.comb(n-col,r-k) for k in range(bounds[0],bounds[1]+1)}
    if sum(weights.values())!=den:return None
    label,display=request_unit(ask)
    if label is None:return None
    key=label.casefold();s=None
    if key in ('two-sided fisher exact p-value','two-sided p-value','two-sided p value'):s=sum(w for w in weights.values() if w<=weights[x])
    elif key in ('upper tail p-value','upper-tail p-value','right-sided p-value'):s=sum(w for k,w in weights.items() if k>=x)
    elif key in ('lower tail p-value','lower-tail p-value','left-sided p-value'):s=sum(w for k,w in weights.items() if k<=x)
    elif key in ('observed table probability','probability of observed table'):s=weights[x]
    if s is not None:return result('fixed_margin_hypergeometric_'+key.replace(' ','_'),Fraction(s,den),_DIMLESS,'1',(f"margins fixed n={n}; first row={r}; first column={col}; observed first cell={x}; support={bounds}","exact conditional hypergeometric mass; two-sided uses probability ordering"),display)
    return None


def _survival(question):
    p=sections(question,("kaplan-meier survival table","product-limit survival model"),("at-risk counts","event counts","censor counts","times"))
    if not p:return None
    fields,ask=p
    risks,deaths,censors,times=(fractions(fields[k]) for k in ('at-risk counts','event counts','censor counts','times'))
    if not all((risks,deaths,censors,times)) or len({len(risks),len(deaths),len(censors),len(times)})!=1 or any(x<0 or x.denominator!=1 for v in (risks,deaths,censors) for x in v) or times[0]<0 or any(t1<=t0 for t0,t1 in zip(times,times[1:])):return None
    if any(r0-d-c!=r1 for r0,d,c,r1 in zip(risks,deaths,censors,risks[1:])) or any(r<=0 or d+c>r for r,d,c in zip(risks,deaths,censors)):return None
    curves=[];y=Fraction(1);h=Fraction(0)
    for r,d,c in zip(risks,deaths,censors):
        y*=1-d/r;h+=d/r;curves.append((y,h))
    label,display=request_unit(ask)
    if label is None:return None
    t=(f"time steps={times}; risk sets={risks}; events={deaths}; censors={censors}",f"exact product-limit and Nelson-Aalen cumulative hazard={curves}","events counted before censoring at tied times; all risk-set flows conserve cohort")
    m=re.fullmatch(r'(?:survival probability|surviving fraction|survival fraction|nelson-aalen cumulative hazard|cumulative incidence) at time ([+-]?(?:\d+(?:\.\d*)?|\.\d+))',label,re.I)
    if m:
        target=Fraction(m[1]);row=next((v for i,v in enumerate(curves[::-1]) if times[-i-1]<=target),(Fraction(1),Fraction(0)))
        if target>times[-1]:return None
        val=row[1] if label.lower().startswith('nelson') else (1-row[0] if label.lower().startswith('cumulative incidence') else row[0])
        return result('product_limit_survival_observation',val,_DIMLESS,'1',t,display)
    if label.casefold()=='median survival time':
        ans=next((times[i] for i,row in enumerate(curves) if row[0]<=Fraction(1,2)),None)
        if ans is not None:return result('product_limit_median_time',ans,_DIMLESS,'1',t,display)
    return None


def find_biostatistical_observation_models(question,choices):return reader(question,choices,(_table,_stratified,_fisher,_survival))
