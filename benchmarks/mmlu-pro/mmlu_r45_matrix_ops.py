# SPDX-License-Identifier: Apache-2.0
"""Exact bounded matrix algebra and linear-system proof operations.

Every matrix is a complete named rectangular array; all arithmetic is rational.
Row and column indices are explicitly one-based. Undefined operations abstain.
"""
from fractions import Fraction
from itertools import product
import re
from mmlu_r45_ops_common import answer, number_matrix, safe_infer, number, integer
V=r"([a-z][a-z0-9_]{0,23})"
F=Fraction

def shape(A):return len(A),len(A[0])
def eye(n):return tuple(tuple(F(i==j) for j in range(n)) for i in range(n))
def zeros(m,n):return tuple(tuple(F(0) for j in range(n)) for i in range(m))
def tr(A):return tuple(zip(*A))
def matmap(f,A):return tuple(tuple(f(a) for a in r) for r in A)
def pairmap(f,A,B):
    if shape(A)!=shape(B):raise ValueError("shape mismatch")
    return tuple(tuple(f(a,b) for a,b in zip(r,s)) for r,s in zip(A,B))
def add(A,B):return pairmap(lambda a,b:a+b,A,B)
def sub(A,B):return pairmap(lambda a,b:a-b,A,B)
def mul(A,B):
    if len(A[0])!=len(B):raise ValueError("shape mismatch")
    C=tr(B)
    return tuple(tuple(sum((x*y for x,y in zip(r,s)),F(0)) for s in C) for r in A)
def scale(A,k):return matmap(lambda a:k*a,A)
def square(A):
    if len(A)!=len(A[0]):raise ValueError("square matrix required")
    return len(A)
def rref(A,ncols=None):
    rows=[list(r) for r in A];nr,nc=shape(A);pivot=[];i=0
    for j in range(nc if ncols is None else ncols):
        k=next((k for k in range(i,nr) if rows[k][j]),None)
        if k is None:continue
        rows[i],rows[k]=rows[k],rows[i];f=rows[i][j]
        rows[i]=[x/f for x in rows[i]]
        for k in range(nr):
            if k==i:continue
            f=rows[k][j]
            if f:rows[k]=[a-f*b for a,b in zip(rows[k],rows[i])]
        pivot.append(j);i+=1
        if i==nr:break
    return tuple(tuple(r) for r in rows),tuple(pivot)
def rank(A):return len(rref(A)[1])
def det(A):
    n=square(A);rows=[list(r) for r in A];v=F(1)
    for j in range(n):
        k=next((k for k in range(j,n) if rows[k][j]),None)
        if k is None:return F(0)
        if k!=j:rows[j],rows[k]=rows[k],rows[j];v=-v
        f=rows[j][j];v*=f
        for k in range(j+1,n):
            q=rows[k][j]/f
            if q:rows[k]=[a-q*b for a,b in zip(rows[k],rows[j])]
    return v
def augment(A,B):
    if len(A)!=len(B):raise ValueError("row count mismatch")
    return tuple(a+b for a,b in zip(A,B))
def inv(A):
    n=square(A);out,piv=rref(augment(A,eye(n)),n)
    if len(piv)!=n:raise ValueError("singular matrix")
    return tuple(r[n:] for r in out)
def minor(A,i,j):
    square(A);m,n=shape(A)
    if not (1<=i<=m and 1<=j<=n):raise ValueError("index")
    if m==1:return F(1)
    return det(tuple(tuple(a for l,a in enumerate(row,1) if l!=j) for k,row in enumerate(A,1) if k!=i))
def power(A,k):
    n=square(A)
    if not 0<=k<=30:raise ValueError("power boundary")
    out=eye(n)
    while k:
        if k&1:out=mul(out,A)
        k//=2
        if k:A=mul(A,A)
    return out
def solve_linear(A,B):
    if len(B)!=len(A) or len(B[0])!=1:raise ValueError("single RHS column required")
    n=len(A[0]);r,p=rref(augment(A,B),n)
    if any(not any(row[:n]) and row[n] for row in r):return "inconsistent",None,0
    free=n-len(p)
    if free:return "infinitely many solutions",None,free
    x=zeros(n,1);res=[[F(0)] for _ in range(n)]
    for i,j in enumerate(p):res[j][0]=r[i][-1]
    return "unique solution",tuple(tuple(z) for z in res),0
def adjugate(A):
    n=square(A)
    if n>7:raise ValueError("adjugate dimension boundary")
    return tuple(tuple((-1)**(i+j)*minor(A,j,i) for j in range(1,n+1)) for i in range(1,n+1))
def kronecker(A,B):
    m,n=shape(A);p,q=shape(B)
    if m*p>20 or n*q>20:raise ValueError("Kronecker dimension boundary")
    return tuple(tuple(A[i//p][j//q]*B[i%p][j%q] for j in range(n*q)) for i in range(m*p))
def parse(parts):
    a={}
    for s in parts:
        z=re.fullmatch(r"matrix "+V+r" (?:is|=|is:) (.+)",s)
        if not z:return None
        k,t=z.groups()
        if k in a:return None
        M=number_matrix(t);m,n=shape(M)
        if m>12 or n>12:return None
        a[k]=M
    if not a:return None
    return a
def solve(parts,q):
    a=parse(parts)
    if a is None:return None
    trace=f"one-based closed exact matrices={sorted(a.items())}"
    def ret(rule,v,kind="number"):return answer("matrix_"+rule,v,kind,trace)
    query=re.sub(r"^(?:what is the |what are the |what is |calculate the |find the |give the )","",q)
    if z:=re.fullmatch(r"(number of rows|number of columns|number of entries|number of zero entries|number of nonzero entries|rank|nullity|determinant|trace|sum of all entries|sum of squared entries|frobenius norm squared|entrywise absolute sum|maximum absolute row sum|maximum absolute column sum|number of zero rows|number of zero columns|number of pivots|number of free columns) of (?:matrix )?"+V,query):
        op,k=z.groups();A=a[k];m,n=shape(A)
        def sqtrace():
            square(A);return sum(A[i][i] for i in range(m))
        d={"number of rows":lambda:m,"number of columns":lambda:n,"number of entries":lambda:m*n,
           "number of zero entries":lambda:sum(not x for r in A for x in r),
           "number of nonzero entries":lambda:sum(bool(x) for r in A for x in r),
           "rank":lambda:rank(A),"nullity":lambda:n-rank(A),"determinant":lambda:det(A),"trace":sqtrace,
           "sum of all entries":lambda:sum(x for r in A for x in r),
           "sum of squared entries":lambda:sum(x*x for r in A for x in r),
           "frobenius norm squared":lambda:sum(x*x for r in A for x in r),
           "entrywise absolute sum":lambda:sum(abs(x) for r in A for x in r),
           "maximum absolute row sum":lambda:max(sum(map(abs,r)) for r in A),
           "maximum absolute column sum":lambda:max(sum(map(abs,r)) for r in tr(A)),
           "number of zero rows":lambda:sum(not any(r) for r in A),
           "number of zero columns":lambda:sum(not any(r) for r in tr(A)),
           "number of pivots":lambda:len(rref(A)[1]),"number of free columns":lambda:n-len(rref(A)[1])}
        return ret(op.replace(" ","_"),d[op]())
    if z:=re.fullmatch(r"(transpose|inverse|reduced row echelon form|adjugate|gram matrix of columns|gram matrix of rows) of (?:matrix )?"+V,query):
        op,k=z.groups();A=a[k]
        v={"transpose":lambda:tr(A),"inverse":lambda:inv(A),"reduced row echelon form":lambda:rref(A)[0],
           "adjugate":lambda:adjugate(A),"gram matrix of columns":lambda:mul(tr(A),A),"gram matrix of rows":lambda:mul(A,tr(A))}[op]()
        return ret(op.replace(" ","_"),v,"matrix")
    if z:=re.fullmatch(r"(row sums|column sums|diagonal entries|pivot column indices|free column indices) of (?:matrix )?"+V,query):
        op,k=z.groups();A=a[k];m,n=shape(A)
        v={"row sums":lambda:tuple(sum(r) for r in A),"column sums":lambda:tuple(sum(r) for r in tr(A)),
           "diagonal entries":lambda:tuple(A[i][i] for i in range(min(m,n))),
           "pivot column indices":lambda:tuple(j+1 for j in rref(A)[1]),
           "free column indices":lambda:tuple(j+1 for j in range(n) if j not in rref(A)[1])}[op]()
        return ret(op.replace(" ","_"),v,"numeric_list")
    if z:=re.fullmatch(r"(?:entry|element) at row (\d{1,2}) column (\d{1,2}) of (?:matrix )?"+V,query):
        i,j,k=z.groups();A=a[k];i=int(i);j=int(j)
        if not 1<=i<=len(A) or not 1<=j<=len(A[0]):return None
        return ret("entry",A[i-1][j-1])
    if z:=re.fullmatch(r"(minor|cofactor) at row (\d{1,2}) column (\d{1,2}) of (?:matrix )?"+V,query):
        op,i,j,k=z.groups();i=int(i);j=int(j);v=minor(a[k],i,j)
        return ret(op,v if op=="minor" else (-1)**(i+j)*v)
    if z:=re.fullmatch(r"(?:sum of|number of nonzero entries in|number of zero entries in) (row|column) (\d{1,2}) of (?:matrix )?"+V,query):
        which,i,k=z.groups();A=a[k] if which=="row" else tr(a[k]);i=int(i)
        if not 1<=i<=len(A):return None
        row=A[i-1]
        if query.startswith("sum of"):op="sum";v=sum(row)
        elif query.startswith("number of nonzero"):op="nonzero";v=sum(bool(x) for x in row)
        else:op="zero";v=sum(not x for x in row)
        return ret(which+"_"+op,v)
    if z:=re.fullmatch(r"(row|column) (\d{1,2}) of (?:matrix )?"+V,query):
        op,i,k=z.groups();i=int(i);A=a[k] if op=="row" else tr(a[k])
        if not 1<=i<=len(A):return None
        return ret(op,A[i-1],"numeric_list")
    if z:=re.fullmatch(r"(sum|difference|product|hadamard product|kronecker product|commutator) of (?:matrix )?"+V+" and (?:matrix )?"+V,query):
        op,i,j=z.groups();A=a[i];B=a[j]
        v={"sum":lambda:add(A,B),"difference":lambda:sub(A,B),"product":lambda:mul(A,B),
           "hadamard product":lambda:pairmap(lambda x,y:x*y,A,B),"kronecker product":lambda:kronecker(A,B),
           "commutator":lambda:sub(mul(A,B),mul(B,A))}[op]()
        return ret(op.replace(" ","_"),v,"matrix")
    if z:=re.fullmatch(r"matrix "+V+r" raised to the power (\d{1,2})",query):
        k,n=z.groups();return ret("power",power(a[k],int(n)),"matrix")
    if z:=re.fullmatch(r"(?:scalar multiple of|product of scalar) (.+) (?:times|and) matrix "+V,query):
        x,k=z.groups();return ret("scale",scale(a[k],number(x)),"matrix")
    if z:=re.fullmatch(r"is (?:matrix )?"+V+r" (square|zero|diagonal|identity|scalar|symmetric|skew symmetric|upper triangular|lower triangular|invertible|singular|orthogonal|idempotent|involutory|nilpotent|row stochastic|column stochastic|positive definite|positive semidefinite|full row rank|full column rank|of rank one|a permutation matrix)",q):
        k,op=z.groups();A=a[k];m,n=shape(A);sq=m==n;t=tr(A)
        diag=lambda:sq and all(not A[i][j] for i,j in product(range(m),repeat=2) if i!=j)
        def psd():
            if not sq or A!=t:return False
            # Exact principal-minor characterization, limited by subset budget.
            from itertools import combinations
            if n>8:raise ValueError("principal-minor bound")
            return all(det(tuple(tuple(A[i][j] for j in s) for i in s))>=0 for k in range(1,n+1) for s in combinations(range(n),k))
        if op in ("positive definite","positive semidefinite") and (not sq or A!=t):return None
        if op in ("invertible","singular") and not sq:return None
        d={"square":lambda:sq,"zero":lambda:not any(x for r in A for x in r),"diagonal":diag,
           "identity":lambda:sq and A==eye(m),"scalar":lambda:diag() and len({A[i][i] for i in range(m)})==1,
           "symmetric":lambda:sq and A==t,"skew symmetric":lambda:sq and A==scale(t,F(-1)),
           "upper triangular":lambda:sq and all(not A[i][j] for i in range(m) for j in range(i)),
           "lower triangular":lambda:sq and all(not A[i][j] for i in range(m) for j in range(i+1,m)),
           "invertible":lambda:sq and det(A)!=0,"singular":lambda:sq and det(A)==0,
           "orthogonal":lambda:sq and mul(t,A)==eye(m),
           "idempotent":lambda:sq and mul(A,A)==A,"involutory":lambda:sq and mul(A,A)==eye(m),
           "nilpotent":lambda:sq and power(A,m)==zeros(m,m),
           "row stochastic":lambda:all(sum(r)==1 and all(x>=0 for x in r) for r in A),
           "column stochastic":lambda:all(sum(r)==1 and all(x>=0 for x in r) for r in t),
           "positive definite":lambda:sq and A==t and all(det(tuple(tuple(A[i][j] for j in range(k)) for i in range(k)))>0 for k in range(1,m+1)),
           "positive semidefinite":psd,"full row rank":lambda:rank(A)==m,"full column rank":lambda:rank(A)==n,
           "of rank one":lambda:rank(A)==1,
           "a permutation matrix":lambda:sq and all(set(r)<={F(0),F(1)} and sum(r)==1 for r in A+t)}
        return ret(op.replace(" ","_"),bool(d[op]()),"bool")
    if z:=re.fullmatch(r"do matrices "+V+" and "+V+" commute",q):
        A,B=(a[k] for k in z.groups())
        return ret("commute",mul(A,B)==mul(B,A),"bool")
    if z:=re.fullmatch(r"is (.+) an eigenvalue of (?:matrix )?"+V,q):
        x,k=z.groups();A=a[k];n=square(A)
        return ret("eigenvalue_test",det(sub(A,scale(eye(n),number(x))))==0,"bool")
    if z:=re.fullmatch(r"(algebraic multiplicity of eigenvalue (.+)) of (?:matrix )?"+V,query):
        # Not infer algebraic multiplicity from rank alone.
        return None
    if z:=re.fullmatch(r"geometric multiplicity of eigenvalue (.+) of (?:matrix )?"+V,query):
        x,k=z.groups();A=a[k];n=square(A);return ret("geometric_multiplicity",n-rank(sub(A,scale(eye(n),number(x)))))
    if z:=re.fullmatch(r"(?:solution|solution type|number of free variables|rank of augmented matrix) of (?:the )?linear system "+V+r"x\s*=\s*"+V,query):
        i,j=z.groups();A=a[i];B=a[j]
        if query.startswith("rank of augmented"):return ret("augmented_rank",rank(augment(A,B)))
        v,x,n=solve_linear(A,B)
        if query.startswith("solution type"):return ret("solution_type",v,"text")
        if query.startswith("number of free"):
            if v=="inconsistent":return None
            return ret("solution_freedom",n)
        if x is None:return None
        return ret("unique_solution",tuple(r[0] for r in x),"numeric_list")
    return None

def infer(question,choices,*,numeric_only=False):return safe_infer(solve,question,choices,numeric_only=numeric_only)
