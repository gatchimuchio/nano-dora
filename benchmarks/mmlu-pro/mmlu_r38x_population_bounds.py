# SPDX-License-Identifier: Apache-2.0
"""Integral population bounds, feasibility, and impossibility over declared classes.

R38 extends exact-count closure to interval observations and extrema. Counts
are assigned to disjoint membership atoms; no distributional independence or
closed-world assumption is introduced. The search is bounded and suspends if
it cannot exhaust all admissible aggregate assignments.
"""
import re
from mmlu_model_support import clean, result
from mmlu_set_population import CAT, COUNT, PEOPLE, VERB, _categories, _membership, _n

def feasible_counts(n, bounds, query):
    if not bounds or len(bounds)>20 or not 0<=n<=400:
        raise ValueError("size")
    # Atom columns indistinguishable both to constraints and target can be
    # collapsed without changing any attainable integral total.
    vectors=sorted(set(zip(*(x[0] for x in bounds),query)))
    lo=tuple(x[1] for x in bounds)+(0,)
    hi=tuple(x[2] for x in bounds)+(n,)
    todo=set()
    calls=0
    def rec(active, rem, vals):
        nonlocal calls
        calls+=1
        if calls>220000:raise ValueError("search budget")
        if rem<0:return
        if not active:
            if rem==0 and all(a<=v<=b for a,b,v in zip(lo,hi,vals)):
                todo.add(vals[-1])
            return
        for k,(a,b,v) in enumerate(zip(lo,hi,vals)):
            if v>b or v+rem<a:return
            if all(not vectors[j][k] for j in active) and v<a:return
            if all(vectors[j][k] for j in active) and not a<=v+rem<=b:return
        if len(active)==1:
            rec((),0,tuple(v+rem*x for v,x in zip(vals,vectors[active[0]])))
            return
        def limits(j):
            row=vectors[j]; others=tuple(k for k in active if k!=j)
            lower,upper=0,rem
            for k,(a,b,v) in enumerate(zip(lo,hi,vals)):
                if row[k]:
                    upper=min(upper,b-v)
                    if not any(vectors[t][k] for t in others):lower=max(lower,a-v)
                else:
                    if all(vectors[t][k] for t in others):lower=max(lower,rem+v-b)
                    if any(vectors[t][k] for t in others):upper=min(upper,rem+v-a)
            return max(0,lower),min(rem,upper)
        j=min(active,key=lambda x:(limits(x)[1]-limits(x)[0],x))
        a,b=limits(j);ns=tuple(k for k in active if k!=j)
        for x in range(a,b+1):
            rec(ns,rem-x,tuple(v+x*z for v,z in zip(vals,vectors[j])))
    rec(tuple(range(len(vectors))),n,(0,)*len(lo))
    return frozenset(todo)

def infer(question,choices):
    q=clean(question)
    intro=re.fullmatch(rf"(?:a (?:survey|study) of|in a (?:survey|study|class) of) ({COUNT}) {PEOPLE} (?:covers|considers|asks about|concerns|about)\s+({CAT}(?:(?:,\s*(?:and |or )?|\s+and\s+|\s+or\s+){CAT}){{1,3}})\s*[.;:]\s*(.+)",q)
    if intro is None:return None
    try:
        n=_n(intro[1]);cats=_categories(intro[2])
        mid=re.fullmatch(rf"(.+)[.;]\s*(?:what is the (minimum|maximum|exact) (?:possible )?(?:number|count) of {PEOPLE} (?:who )?(?:{VERB}|are in)|how many(?: {PEOPLE})? (?:{VERB}|are in)) (.+)",intro[3])
        if mid is None:return None
        ty=mid[2] or "exact"
        target=_membership(mid[3],cats)
        if target is None:return None
        bounds=[]
        for row in re.split(r"[.;]|,\s+(?=(?:exactly |at least |at most )?\d)",mid[1]):
            s=re.fullmatch(rf"\s*(?:(exactly|at least|at most) )?({COUNT})(?: {PEOPLE})? (?:{VERB}|are in) (.+)",row)
            if s is None:return None
            v=_n(s[2]);coeff=_membership(s[3],cats)
            if coeff is None or not 0<=v<=n:return None
            bounds.append((coeff,0 if s[1]=="at most" else v,n if s[1]=="at least" else v))
        values=feasible_counts(n,bounds,target)
        if not values or ty=="exact" and len(values)!=1:return None
        out=max(values) if ty=="maximum" else min(values)
        return result("r38_population_"+ty+"_bounds",f"integral membership assignments; feasible target counts={sorted(values)}",out,choices,units=("people","students","participants","members","respondents","employees","households"))
    except (ValueError,OverflowError,TypeError):return None
