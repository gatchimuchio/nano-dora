# SPDX-License-Identifier: Apache-2.0
"""Exact bounded atom-count model for natural-language overlapping populations.

All membership observations refer to declared categories, and every numerical
clause becomes a nonnegative-integral region sum. Return a unique consequence
only, not a convenient solution or option-driven guess.
"""
from fractions import Fraction as F
import re
from mmlu_model_support import clean,result

CAT=r"[a-z][a-z0-9-]*(?: [a-z][a-z0-9-]*){0,2}"
VERB=r"(?:study|studies|take|takes|like|likes|prefer|prefers|drink|drinks|play|plays|own|owns|belong to|participate in|attend|attends|use|uses)"
PEOPLE=r"(?:people|persons|students|participants|customers|employees|members|respondents|households|patients)"
COUNT=r"(?:\d{1,7}|\d{1,3}(?:,\d{3}){1,2})"
def _n(s):return int(s.replace(",",""))
def _categories(s):
    a=tuple(x.strip() for x in re.split(r",\s*(?:and |or )?|\s+(?:and|or)\s+",s))
    if not 2<=len(a)<=4 or len(a)!=len(set(a)) or any(not re.fullmatch(CAT,c) or set(c.split())&{"and","or","not","only","all","none","either","both","neither"} for c in a):raise ValueError("bad category list")
    return a

def _membership(s,cats):
    s=s.strip().removeprefix("the ")
    n=len(cats);universe=range(1<<n)
    if s in ("at least one","at least one category","at least one subject","at least one activity","either category","one or more","at least one of the categories"):
        return tuple(int(x!=0) for x in universe)
    if s in ("none","none of these","none of the categories","no category","neither","neither category","neither subject","none of the subjects","zero categories"):
        return tuple(int(x==0) for x in universe)
    m=re.fullmatch(r"(?:exactly |only |at least |at most )?(one|two|three|four|1|2|3|4) (?:of (?:these|the) )?(?:category|categories|subjects?|activity|activities|groups?)",s)
    if m:
        k={"one":1,"two":2,"three":3,"four":4}.get(m[1],int(m[1]) if m[1].isdigit() else 0)
        f=(lambda x:x>=k) if s.startswith("at least ") else (lambda x:x<=k) if s.startswith("at most ") else (lambda x:x==k)
        return tuple(int(f(x.bit_count())) for x in universe)
    if s in ("all","all categories","all subjects","all activities","all three","all four","both","both categories","both subjects"):
        if s=="all three" and n!=3 or s=="all four" and n!=4 or s.startswith("both") and n!=2:return None
        return tuple(int(x==(1<<n)-1) for x in universe)
    only=s.startswith("only ");neg=s.startswith(("not ","neither "));either=s.startswith("either ")
    if only:s=s[5:]
    if neg:s=s.split(" ",1)[1]
    if either:s=s[7:]
    both=s.startswith("both ")
    s=s.removeprefix("both ")
    connector=" or " if " or " in s else " nor " if " nor " in s else " and "
    vals=s.split(connector)
    if both and (connector!=" and " or len(vals)!=2):return None
    if either and (connector!=" or " or len(vals)!=2):return None
    if s.startswith("either "):return None
    if not vals or any(v not in cats for v in vals) or len(set(vals))!=len(vals):return None
    mask=sum(1<<cats.index(v) for v in vals)
    if only:
        if connector!=" and " and len(vals)>1:return None
        return tuple(int(x==mask) for x in universe)
    if neg:
        if len(vals)>1 and connector!=" nor ":return None
        return tuple(int(x&mask==0) for x in universe)
    if connector==" nor ":return None
    if either or connector==" or ":return tuple(int(bool(x&mask)) for x in universe)
    return tuple(int(x&mask==mask) for x in universe)

def _rref(rows,m):
    a=[[F(x) for x in row] for row in rows];piv=[];j=0
    for c in range(m):
        at=next((k for k in range(j,len(a)) if a[k][c]),None)
        if at is None:continue
        a[j],a[at]=a[at],a[j]
        d=a[j][c];a[j]=[x/d for x in a[j]]
        for k,row in enumerate(a):
            if k!=j and row[c]:
                f=row[c];a[k]=[x-f*y for x,y in zip(row,a[j])]
        piv.append(c);j+=1
    if any(not any(row[:m]) and row[m] for row in a):raise ValueError("inconsistent counts")
    return tuple(a[:len(piv)]),tuple(piv)
def _solve(rows,target,n):
    m=len(target)
    reduced,pivs=_rref(rows,m)
    free=[i for i in range(m) if i not in pivs]
    v=list(map(F,target));base=F(0)
    for row,p in zip(reduced,pivs):
        f=v[p];base+=f*row[m];v=[x-f*y for x,y in zip(v,row[:m])]
    determined=not any(v)
    # Use full-rank exact solution or a bounded enumeration with original constraints.
    if not free:
        x=[row[m] for row in reduced]
        if any(y<0 or y.denominator!=1 for y in x):raise ValueError("no integral counts")
        return base if determined else None
    # Region column equivalence compression: equal source signatures and equal query bits
    # are exchangeable integer counts, so enumerate their aggregate without loss.
    groups={}
    for j in range(m):
        key=tuple(r[j] for r in rows)+(target[j],)
        groups.setdefault(key,[]).append(j)
    bits=tuple(groups);rhs=tuple(r[-1] for r in rows)
    states=0;found=set()
    def dfs(active,res,score):
        nonlocal states
        states+=1
        if states>120000:raise ValueError("integer search budget")
        if any(x<0 for x in res):return
        if not active:
            if not any(res):found.add(score)
            return
        for i,x in enumerate(res):
            if x and not any(bits[j][i] for j in active):return
        def bounds(j):
            low=0;high=n
            for i,r in enumerate(res):
                if bits[j][i]:
                    high=min(high,r)
                    if sum(bits[k][i] for k in active)==1:low=max(low,r)
            return low,high
        j=min(active,key=lambda z:bounds(z)[1]-bounds(z)[0]);lo,hi=bounds(j);remaining=tuple(k for k in active if k!=j)
        if lo>hi:return
        for x in range(lo,hi+1):
            dfs(remaining,tuple(r-x*b for r,b in zip(res,bits[j][:-1])),score+x*bits[j][-1])
            if determined and found or len(found)>1:return
    dfs(tuple(range(len(bits))),rhs,0)
    if len(found)!=1:return None
    val=found.pop()
    if determined and val!=base:raise ValueError("inconsistent derivation")
    return val

def infer(question,choices):
    try:
        q=clean(question)
        intro=re.fullmatch(rf"(?:a (?:survey|study) of|in a (?:survey|study|class) of) ({COUNT}) {PEOPLE} (?:covers|considers|asks about|concerns|about)\s+({CAT}(?:(?:,\s*(?:and |or )?|\s+and\s+|\s+or\s+){CAT}){{1,3}})\s*[.;:]\s*(.+)",q)
        if not intro:return None
        n=_n(intro[1]);cats=_categories(intro[2]);m=1<<len(cats)
        if not 1<=n<=10**6:return None
        p=re.fullmatch(rf"(.+)[.;]\s*(?:how many|what number of)(?: {PEOPLE})? (?:{VERB}|are in) (.+)",intro[3])
        if not p:return None
        data,target=p.groups();query=_membership(target,cats)
        if query is None:return None
        rows=[(1,)*m+(n,)]
        for s in re.split(r"[.;]|,\s+(?=\d)",data):
            c=re.fullmatch(rf"({COUNT})(?: {PEOPLE})? (?:{VERB}|are in) (.+)",s.strip())
            if c is None:return None
            count=_n(c[1]);coeff=_membership(c[2],cats)
            if coeff is None or not 0<=count<=n:return None
            rows.append(coeff+(count,))
        if not 2<=len(rows)<=25:return None
        value=_solve(rows,query,n)
        if value is None:return None
        return result("set_population_atoms",f"nonnegative integer counts in {m} declared membership atoms; requested count is invariant over feasible assignments",value,choices,units=("people","students","participants","respondents","members","employees","households"))
    except (ValueError,OverflowError,ZeroDivisionError):return None
