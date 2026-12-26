# SPDX-License-Identifier: Apache-2.0
"""Closed-loop control, stability and state-space propagation."""
from fractions import Fraction as F
import re
from mmlu_extended_model_support import *
from mmlu_record_model import parse,require

def infer(question,choices):
    q=clean(question)
    try:
        if m:=re.fullmatch(rf"(?:continuous-time )?control system\s*:\s*denominator coefficients in descending powers\s*=\s*({V})\s*[.;]\s*(?:is the system asymptotically stable|{ASK}number of right half-plane poles)",q):
            c=seq(m[1]);n=len(c)
            if not 2<=n<=12 or not c[0]:return None
            w=(n+1)//2;first=list(c[::2]);second=list(c[1::2]);second.extend([F(0)]*(w-len(second)))
            rows=[first,second]
            for i in range(2,n):
                u,v=rows[-2],rows[-1]
                if not v[0]:return None # imaginary-axis and zero-first-column cases intentionally abstain
                rows.append([(v[0]*u[j+1]-u[0]*v[j+1])/v[0] for j in range(w-1)]+[F(0)])
            col=[r[0] for r in rows]
            if any(not x for x in col):return None
            k=sum(a*b<0 for a,b in zip(col,col[1:]))
            trace="construct Routh array; number of sign changes in first column counts RHP poles"
            if q.endswith("stable"):return yes_no("control_routh_stability",trace,k==0,choices)
            return result("control_routh_count",trace,k,choices)
        if m:=re.fullmatch(rf"negative feedback control\s*:\s*forward gain\s*=\s*({NUM})\s*;\s*feedback gain\s*=\s*({NUM})\s*[.;]\s*{ASK}(closed-loop gain|loop gain|forward-path gain sensitivity)",q):
            g,h=map(number,m.groups()[:2]);p=g*h
            if p==-1:return None
            v={"closed-loop gain":g/(1+p),"loop gain":p,"forward-path gain sensitivity":1/(1+p)}[m[3]]
            if m[3].endswith("sensitivity") and not g:return None
            return result("control_feedback","negative feedback transfer is G/(1+GH); logarithmic sensitivity 1/(1+GH)",v,choices)
        if m:=re.fullmatch(rf"discrete state-space model\s*:\s*a\s*=\s*({M})\s*;\s*b\s*=\s*({V})\s*;\s*initial state\s*=\s*({V})\s*;\s*scalar input samples\s*=\s*({V})\s*[.;]\s*{ASK}(?:state after (\d{{1,3}}) steps|final state)",q):
            a=matrix(m[1]);b,x,u=seq(m[2]),seq(m[3]),seq(m[4]);n=len(x)
            if n!=len(a) or n!=len(a[0]) or n!=len(b) or len(u)>100:return None
            k=bounded_int(m[5],0,len(u)) if m[5] else len(u)
            for s in u[:k]:
                x=tuple(sum(ai*xj for ai,xj in zip(r,x))+bi*s for r,bi in zip(a,b))
                if any(abs(v)>10**18 or v.denominator>10**18 for v in x):return None
            return vector_result("control_state_space","apply x[k+1]=A*x[k]+B*u[k] in stated input order",x,choices)
        if m:=re.fullmatch(rf"first-order unity-feedback system with open-loop transfer function g\(s\)\s*=\s*({NUM})\s*/\s*\(s\s*\+\s*({NUM})\)\s*[.;]\s*{ASK}(closed-loop time constant|closed-loop pole|steady-state unit step output)",q):
            k,a=number(m[1]),number(m[2])
            if a+k<=0:return None
            v={"closed-loop time constant":1/(a+k),"closed-loop pole":-(a+k),"steady-state unit step output":k/(a+k)}[m[3]]
            return result("control_first_order","unity negative feedback K/(s+a+K)",v,choices)
    except (ValueError,TypeError,ZeroDivisionError,OverflowError,IndexError):return None
