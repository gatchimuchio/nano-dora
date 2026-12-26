# SPDX-License-Identifier: Apache-2.0
"""Exact stationary/absorbing finite Markov chains and finite-horizon Bellman equations."""
from fractions import Fraction as F
import re
from mmlu_model_support import clean,number,NUM,seq,SEQ,result,vector_result
MAT=r"\[\s*\[[^\[\]]+\](?:\s*,\s*\[[^\[\]]+\]){0,14}\s*\]"
def _mat(raw):
    a=tuple(seq(x) for x in re.findall(SEQ,raw))
    if not a or len(a)>15 or len({len(r) for r in a})!=1:raise ValueError("matrix")
    return a
def _check(P):
    if len(P)!=len(P[0]) or any(min(r)<0 or sum(r)!=1 for r in P):raise ValueError("non-stochastic")
    return len(P)
def _solve(A,b):
    n=len(A);r=[list(row)+[v] for row,v in zip(A,b)]
    for j in range(n):
        k=next((k for k in range(j,n) if r[k][j]),None)
        if k is None:raise ValueError("singular system")
        r[j],r[k]=r[k],r[j];d=r[j][j];r[j]=[v/d for v in r[j]]
        for k in range(n):
            if k!=j:
                d=r[k][j];r[k]=[a-d*b for a,b in zip(r[k],r[j])]
    x=tuple(row[-1] for row in r)
    if any(sum(a*v for a,v in zip(row,x))!=v for row,v in zip(A,b)):raise ValueError("residual")
    return x
def infer(question,choices):
    q=clean(question)
    try:
        m=re.fullmatch(rf"(?:finite )?markov chain(?: model)?:\s*(?:row[- ]stochastic )?transition matrix\s*[:=]\s*({MAT})\s*[.;]\s*(?:find|calculate|what is) (?:the )?(.+)",q)
        if m:
            P=_mat(m[1]);n=_check(P);t=m[2]
            if t=="stationary distribution" or re.fullmatch(r"stationary probability of state \d+",t):
                A=[tuple(P[i][j]-int(i==j) for i in range(n)) for j in range(n-1)]+[tuple(F(1) for _ in range(n))]
                pi=_solve(A,[F(0)]*(n-1)+[F(1)])
                if min(pi)<0 or any(sum(pi[i]*P[i][j] for i in range(n))!=pi[j] for j in range(n)):return None
                if t=="stationary distribution":return vector_result("markov_stationarity","solve πP=π with sum π=1; certify unique solution",pi,choices)
                j=int(t.split()[-1])-1
                if not 0<=j<n:return None
                return result("markov_stationary_probability","solve πP=π with sum π=1",pi[j],choices,"rate",approximate=True)
            hit=re.fullmatch(r"expected (?:number of )?(?:steps|transitions) (?:until|to) (?:first )?(?:hitting|reach) state (\d+) starting (?:at|in|from) state (\d+)",t)
            prob=re.fullmatch(r"probability of absorption at state (\d+) starting (?:at|in|from) state (\d+)",t)
            if not (hit or prob):return None
            j,i=(int(v)-1 for v in (hit or prob).groups())
            if not 0<=i<n or not 0<=j<n:return None
            if hit:
                if i==j:v=F(0)
                else:
                    # restrict to states reachable before target from initial state
                    states={i};todo=[i]
                    while todo:
                        x=todo.pop()
                        for y,p in enumerate(P[x]):
                            if y!=j and p and y not in states:states.add(y);todo.append(y)
                    R=sorted(states);A=[tuple(F(x==y)-P[x][y] for y in R) for x in R];v=_solve(A,[F(1) for _ in R])[R.index(i)]
                    if v<0:return None
                return result("markov_first_hit_expectation","reachable transient set; solve h=1+Qh with h(target)=0; singular systems abstain",v,choices,approximate=True,units=("steps","transitions"))
            absorb={k for k in range(n) if P[k][k]==1}
            if j not in absorb:return None
            if i in absorb:v=F(i==j)
            else:
                states={i};todo=[i]
                while todo:
                    x=todo.pop()
                    for y,p in enumerate(P[x]):
                        if y not in absorb and p and y not in states:states.add(y);todo.append(y)
                R=sorted(states);A=[tuple(F(x==y)-P[x][y] for y in R) for x in R];v=_solve(A,[P[x][j] for x in R])[R.index(i)]
                if not 0<=v<=1:return None
            return result("markov_absorption_probability","solve absorption probabilities by first-step recursion, target absorbing",v,choices,"rate",approximate=True)
        m=re.fullmatch(rf"finite-horizon discounted markov decision process:\s*action a transition matrix\s*=\s*({MAT});\s*action a immediate rewards\s*=\s*({SEQ});\s*action b transition matrix\s*=\s*({MAT});\s*action b immediate rewards\s*=\s*({SEQ});\s*discount factor\s*=\s*({NUM});\s*horizon\s*=\s*(\d+)\s*[.;]\s*(?:find|calculate|what is) (?:the )?(optimal value|optimal first action) (?:at|from) state (\d+)",q)
        if m:
            P,R,Q,S,g,H=_mat(m[1]),seq(m[2]),_mat(m[3]),seq(m[4]),number(m[5]),int(m[6]);n=_check(P);j=int(m[8])-1
            if _check(Q)!=n or len(R)!=n or len(S)!=n or not 0<=j<n or not 0<=g<=1 or not 1<=H<=50:return None
            v=[F(0)]*n;A=B=None
            for _ in range(H):
                A=[R[i]+g*sum(p*x for p,x in zip(P[i],v)) for i in range(n)]
                B=[S[i]+g*sum(p*x for p,x in zip(Q[i],v)) for i in range(n)]
                v=[max(a,b) for a,b in zip(A,B)]
            trace="finite horizon Bellman optimality: zero terminal value; maximize immediate reward plus discounted next-state value"
            if m[7]=="optimal value":return result("markov_decision_value",trace,v[j],choices,approximate=True)
            if A[j]==B[j]:return None
            target="a" if A[j]>B[j] else "b"
            hits=[i for i,c in enumerate(choices) if clean(c) in (target,"action "+target)]
            return (hits[0],"markov_decision_action",trace,target) if len(hits)==1 else None
    except (ValueError,IndexError,ZeroDivisionError,OverflowError):return None
