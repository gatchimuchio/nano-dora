# SPDX-License-Identifier: Apache-2.0
"""Linear system solving, least squares, subspace projections, and quadratic form tests."""
from fractions import Fraction as F
from math import isqrt
import re
from mmlu_extended_model_support import *
from mmlu_finite_models import matrix_product,rref,determinant

def solve(a,b):
    if len(a)!=len(b):raise ValueError("dimension")
    rows,rank=rref(tuple((*r,y) for r,y in zip(a,b)))
    n=len(a[0])
    if rank!=n or any(not any(r[:-1]) and r[-1] for r in rows):raise ValueError("no unique solution")
    if tuple(rows[i][j] for i in range(n) for j in range(n))!=tuple(F(i==j) for i in range(n) for j in range(n)):raise ValueError("not full-column-rank")
    x=tuple(r[-1] for r in rows[:n])
    if tuple(sum(aij*xj for aij,xj in zip(r,x)) for r in a)!=tuple(b):raise ValueError("residual")
    return x

def infer(question,choices):
    q=clean(question)
    try:
        if m:=re.fullmatch(rf"(?:linear system|least squares model)\s*:\s*a\s*=\s*({M})\s*;\s*b\s*=\s*({V})\s*[.;]\s*{ASK}(solution(?: vector)?|least squares (?:solution|coefficients)|squared residual norm|orthogonal projection of b onto column space of a)",q):
            a,b=matrix(m[1]),seq(m[2]);t=m[3]
            if len(a)!=len(b):return None
            if t.startswith("solution"):
                x=solve(a,b)
                return vector_result("linear_model_system","RREF of augmented matrix and exact residual verification",x,choices)
            aT=tuple(zip(*a));gram=matrix_product(aT,a);rhs=tuple(sum(x*y for x,y in zip(r,b)) for r in aT)
            x=solve(gram,rhs);p=tuple(sum(xj*aij for xj,aij in zip(x,r)) for r in a)
            if any(sum((u-v)*a[i][j] for i,(u,v) in enumerate(zip(b,p))) for j in range(len(x))):return None
            law="linear_model_least_squares";proof="solve the full-rank normal equations and verify residual orthogonality"
            if t=="squared residual norm":return result(law,proof,sum((u-v)**2 for u,v in zip(b,p)),choices)
            return vector_result(law,proof,p if t.startswith("orthogonal") else x,choices)
        if m:=re.fullmatch(rf"(?:symmetric |real symmetric )?matrix\s*(?:a\s*)?[:=]\s*({M})\s*[.;]\s*(?:is (?:the )?matrix )?(positive definite|positive semidefinite|negative definite)",q):
            a=matrix(m[1]);n=len(a)
            if n!=len(a[0]) or n>8 or a!=tuple(zip(*a)):return None
            t=m[2]
            if t=="positive semidefinite":
                from itertools import combinations
                ok=all(determinant(tuple(tuple(a[i][j] for j in subset) for i in subset))>=0 for k in range(1,n+1) for subset in combinations(range(n),k))
                detail="all principal minors are nonnegative"
            else:
                if t.startswith("negative"):a=tuple(tuple(-x for x in r) for r in a)
                ok=all(determinant(tuple(r[:k] for r in a[:k]))>0 for k in range(1,n+1))
                detail="all leading principal minors of sign-adjusted symmetric matrix are positive"
            return yes_no("linear_model_definiteness",detail,ok,choices)
        if m:=re.fullmatch(rf"{ASK}(?:dimension of (?:the )?null space|nullity) of (?:the )?matrix\s*({M})",q):
            a=matrix(m[1])
            return result("linear_model_rank_nullity","number of columns minus exact rank",len(a[0])-rref(a)[1],choices)
        if m:=re.fullmatch(rf"{ASK}(?:orthogonal )?projection of(?: vector)? ({V}) onto(?: vector| the span of)? ({V})",q):
            a,b=seq(m[1]),seq(m[2])
            if len(a)!=len(b) or not any(b):return None
            c=sum(x*y for x,y in zip(a,b))/sum(x*x for x in b)
            return vector_result("linear_model_vector_projection","v (u·v)/(v·v)",tuple(c*x for x in b),choices)
        if m:=re.fullmatch(rf"(?:matrix )?a\s*=\s*({M})\s*[.;]\s*{ASK}(largest|smallest) real eigenvalue",q):
            a=matrix(m[1])
            if len(a)!=2 or len(a[0])!=2:return None
            tr=a[0][0]+a[1][1];d=tr*tr-4*determinant(a)
            if d<0:return None
            u,w=isqrt(d.numerator),isqrt(d.denominator)
            if u*u!=d.numerator or w*w!=d.denominator:return None
            k=F(u,w)
            return result("linear_model_eigenvalue","solve lambda^2 - tr(A)lambda + det(A)=0", (tr+(k if m[2]=="largest" else -k))/2,choices)
    except (ValueError,TypeError,ZeroDivisionError,OverflowError,IndexError):return None
