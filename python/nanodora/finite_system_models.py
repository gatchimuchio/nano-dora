# SPDX-License-Identifier: Apache-2.0
"""Exact finite-dimensional system reasoning, independent of benchmark data.

Matrices, polynomials and discrete signals are parsed from explicit question
observations. Rational elimination, recurrence and coefficient operations
retain exact values until choice matching. Fourier/complex evaluation uses
bounded floating-point arithmetic.
"""
from fractions import Fraction as F
import math,cmath,re
from .bulk_observation_support import sections,fractions,matrix,request_unit,result,reader
from .quantity_laws import _DIMLESS

def _scalar(x):
    a=fractions(x,maxn=1)
    return a[0] if a else None

def _integer(x,lo,hi):
    n=_scalar(x)
    return int(n) if n is not None and n.denominator==1 and lo<=n<=hi else None

def _ret(law,v,ask,trace):
    _,display=request_unit(ask)
    return result(law,v,_DIMLESS,"1",trace,display) if v is not None else None

def _target(ask):
    return request_unit(ask)[0].casefold().strip()

def _rank(rows):
    if not rows:return 0
    m=[list(r) for r in rows]
    rank=0
    for j in range(len(m[0])):
        p=next((i for i in range(rank,len(m)) if m[i][j]),None)
        if p is None:continue
        m[rank],m[p]=m[p],m[rank]
        pivot=m[rank][j]
        m[rank]=[x/pivot for x in m[rank]]
        for i in range(rank+1,len(m)):
            k=m[i][j]
            if k:m[i]=[a-k*b for a,b in zip(m[i],m[rank])]
        rank+=1
        if rank==len(m):break
    return rank

def _prod(a,b):
    return tuple(tuple(sum(x*y for x,y in zip(r,c)) for c in zip(*b)) for r in a)

def _pow(a,n):
    out=tuple(tuple(F(i==j) for j in range(len(a))) for i in range(len(a)))
    while n:
        if n&1:out=_prod(out,a)
        n//=2
        if n:a=_prod(a,a)
    return out

def _mat(d,name):
    return matrix(d[name],maxn=8,maxm=8)

def _square(a):
    return a is not None and len(a)==len(a[0])

def _ctrb(q):
    z=sections(q,("finite linear state space controllability model","linear time invariant controllability rank model"),("state matrix","input matrix"))
    if not z:return None
    d,ask=z;a,b=_mat(d,"state matrix"),_mat(d,"input matrix")
    if not _square(a) or b is None or len(b)!=len(a):return None
    terms=[b]
    for _ in range(len(a)-1):terms.append(_prod(a,terms[-1]))
    mat=tuple(tuple(v for term in terms for v in term[i]) for i in range(len(a)))
    r=_rank(mat);t=_target(ask)
    v={"controllability rank":r,"uncontrollable state dimension":len(a)-r}.get(t)
    return _ret("kalman_controllability_"+t,v,ask,(f"A={a}; B={b}","C=[B AB ... A^(n-1)B]",f"exact rational rank={r}"))

def _obsv(q):
    z=sections(q,("finite linear state space observability model","linear time invariant observability rank model"),("state matrix","output matrix"))
    if not z:return None
    d,ask=z;a,c=_mat(d,"state matrix"),_mat(d,"output matrix")
    if not _square(a) or c is None or len(c[0])!=len(a):return None
    terms=[c]
    for _ in range(len(a)-1):terms.append(_prod(terms[-1],a))
    mat=tuple(row for term in terms for row in term)
    r=_rank(mat);t=_target(ask)
    v={"observability rank":r,"unobservable state dimension":len(a)-r}.get(t)
    return _ret("kalman_observability_"+t,v,ask,(f"A={a}; C={c}","O=[C; CA; ...; CA^(n-1)]",f"exact rational rank={r}"))

def _state(q):
    z=sections(q,("discrete time affine state space evolution","finite affine discrete state transition"),("state matrix","initial state","constant additive state increment","step count"))
    if not z:return None
    d,ask=z;a=_mat(d,"state matrix");x=fractions(d["initial state"],maxn=8);u=fractions(d["constant additive state increment"],maxn=8)
    n=_integer(d["step count"],0,256)
    if not _square(a) or x is None or u is None or len(x)!=len(u) or len(x)!=len(a) or n is None:return None
    # Augment homogeneous coordinates: [[A,u],[0,1]]^k[x0;1].
    mat=tuple((*row,ui) for row,ui in zip(a,u))+((F(0),)*len(a)+(F(1),),)
    k=_pow(mat,n)
    end=tuple(sum(t*v for t,v in zip(row,(*x,F(1)))) for row in k[:-1])
    t=_target(ask);m=re.fullmatch(r"(?:final state component|state component) (\d+)",t)
    if m:
        i=int(m[1]);v=end[i-1] if 1<=i<=len(end) else None
    else:v={"final state squared norm":sum(j*j for j in end),"sum of final state components":sum(end)}.get(t)
    return _ret("affine_state_transition",v,ask,(f"A={a}; x0={x}; u={u}; k={n}","homogeneous augmented matrix exponentiation",f"x[k]={end}"))

def _routh(q):
    z=sections(q,("continuous time characteristic polynomial Routh Hurwitz model","real continuous time characteristic polynomial"),("coefficients in descending powers",))
    if not z:return None
    d,ask=z;a=fractions(d["coefficients in descending powers"],maxn=13)
    if a is None or len(a)<2 or a[0]==0 or a[-1]==0:return None
    n=len(a)-1;k=(len(a)+1)//2
    rows=[list(a[::2]),list(a[1::2])]
    rows[0]+=[F(0)]*(k-len(rows[0]));rows[1]+=[F(0)]*(k-len(rows[1]))
    # Zero first element or all-zero row requires a separate limiting or
    # auxiliary-polynomial analysis; abstain rather than certify a count.
    for i in range(2,n+1):
        b,c=rows[-2:]
        if not c[0]:return None
        nxt=[cflag for cflag in ((c[0]*b[j+1]-b[0]*c[j+1])/c[0] for j in range(k-1))]+[F(0)]
        if not nxt[0]:return None
        rows.append(nxt)
    col=[r[0] for r in rows]
    if 0 in col:return None
    r=sum((x<0)!=(y<0) for x,y in zip(col,col[1:]))
    t=_target(ask)
    v={"number of right half plane roots":r,"number of right half plane poles":r,"number of left half plane roots":n-r}.get(t)
    # At a zero row/first column we deliberately return no claim; otherwise
    # Routh first-column sign changes count roots in the open RHP.
    return _ret("routh_hurwitz_root_count",v,ask,(f"descending coefficients={a}",f"Routh first column={tuple(col)}",f"{r} sign changes"))

def _horner(c,s):
    v=0
    for a in c:v=v*s+a
    return v

def _transfer(q):
    z=sections(q,("continuous time rational transfer function frequency response","real coefficient rational transfer function on imaginary axis"),("numerator coefficients in descending powers","denominator coefficients in descending powers","angular frequency in radians per second"))
    if not z:return None
    d,ask=z;b=fractions(d["numerator coefficients in descending powers"],maxn=17);a=fractions(d["denominator coefficients in descending powers"],maxn=17)
    w=_scalar(d["angular frequency in radians per second"])
    if a is None or b is None or not a[0] or w is None or w<0:return None
    den=_horner(tuple(map(float,a)),1j*float(w))
    if not abs(den) or not math.isfinite(abs(den)):return None
    h=_horner(tuple(map(float,b)),1j*float(w))/den
    t=_target(ask)
    v={"real part":h.real,"imaginary part":h.imag,"magnitude":abs(h),"squared magnitude":abs(h)**2,
       "phase in radians":cmath.phase(h) if h!=0 else None,"gain in decibels":20*math.log10(abs(h)) if h!=0 else None}.get(t)
    return _ret("rational_transfer_frequency_response",v,ask,(f"B={b}; A={a}; omega={w}","H(j omega)=B(j omega)/A(j omega) by Horner evaluation",f"H={h}"))

def _filter(q):
    z=sections(q,("causal linear discrete time filter with zero initial conditions","zero initial state linear difference equation filter"),("numerator coefficients in increasing delay order","denominator coefficients in increasing delay order","input samples"))
    if not z:return None
    d,ask=z;b=fractions(d["numerator coefficients in increasing delay order"],maxn=32);a=fractions(d["denominator coefficients in increasing delay order"],maxn=32)
    x=fractions(d["input samples"],maxn=128)
    if a is None or b is None or x is None or not a[0]:return None
    y=[]
    for k in range(len(x)):
        v=sum(bi*x[k-i] for i,bi in enumerate(b) if i<=k)-sum(ai*y[k-i] for i,ai in enumerate(a) if 0<i<=k)
        y.append(v/a[0])
    t=_target(ask);m=re.fullmatch(r"output sample (\d+)",t)
    if m:
        k=int(m[1]);v=y[k] if 0<=k<len(y) else None
    else:v={"output energy":sum(v*v for v in y),"last output sample":y[-1],"sum of output samples":sum(y)}.get(t)
    return _ret("linear_discrete_filter_recurrence",v,ask,(f"a={a}; b={b}; x={x}","a0 y[k]=sum b_i x[k-i]-sum a_i y[k-i] with zero prehistory",f"y={y}"))

def _dft(q):
    z=sections(q,("unnormalized forward discrete Fourier transform","real signal unnormalized DFT"),("time samples","frequency bin"))
    if not z:return None
    d,ask=z;x=fractions(d["time samples"],maxn=128)
    if x is None:return None
    n=len(x);k=_integer(d["frequency bin"],0,n-1)
    if k is None:return None
    # Reduce equal/opposite trigonometric terms exactly before float
    # evaluation. An unresolved near-zero cancellation is not a zero proof.
    cos_terms={};sin_terms={}
    for j,tj in enumerate(x):
        p=(k*j)%n
        a=2*min(p,(-p)%n)
        if 2*a!=n:
            sign=1
            if 2*a>n:a=n-a;sign=-1
            cos_terms[a]=cos_terms.get(a,F(0))+sign*tj
        if p==0 or 2*p==n:continue
        sign=1 if 2*p<n else -1
        a=2*min(p,n-p);a=min(a,n-a)
        sin_terms[a]=sin_terms.get(a,F(0))-sign*tj
    def component(terms,trig,exact):
        terms={a:b for a,b in terms.items() if b}
        if not terms:return 0.
        value=math.fsum(float(b)*(1. if a==exact else trig(math.pi*a/n)) for a,b in terms.items())
        scale=math.fsum(abs(float(b)) for b in terms.values())
        return None if abs(value)<1e-14*scale else value
    re_part=component(cos_terms,math.cos,0)
    im_part=component(sin_terms,math.sin,n/2)
    t=_target(ask)
    if t=="real part":v=re_part
    elif t=="imaginary part":v=im_part
    elif re_part is None or im_part is None:return None
    elif t=="magnitude":v=math.hypot(re_part,im_part)
    elif t=="squared magnitude":v=re_part**2+im_part**2
    else:return None
    h=(re_part,im_part)
    return _ret("forward_discrete_fourier_transform",v,ask,(f"N={n}; x={x}; k={k}","sum x[j] exp(-i 2 pi k j/N)",f"X[k]={h}"))

def _correlation(q):
    z=sections(q,("finite real aperiodic signal cross correlation","zero padded real signal cross correlation"),("first signal samples","second signal samples","signed lag"))
    if not z:return None
    d,ask=z;x=fractions(d["first signal samples"],maxn=128);y=fractions(d["second signal samples"],maxn=128)
    k=_integer(d["signed lag"],-128,128)
    if x is None or y is None or k is None:return None
    val=sum(x[i]*y[i+k] for i in range(len(x)) if 0<=i+k<len(y))
    t=_target(ask);v=val if t in ("cross correlation sum","cross correlation value") else None
    return _ret("aperiodic_cross_correlation",v,ask,(f"x={x}; y={y}; lag={k}","sum x[i] y[i+k], zero padding outside observed support"))

def _finite_difference(q):
    z=sections(q,("uniform sampled time signal finite difference","uniformly sampled sequence central differences"),("sample values","sample interval","sample index"))
    if not z:return None
    d,ask=z;x=fractions(d["sample values"],maxn=128);h=_scalar(d["sample interval"])
    if x is None or h is None or h<=0:return None
    k=_integer(d["sample index"],1,len(x)-2)
    if k is None:return None
    t=_target(ask)
    v={"central first difference derivative":(x[k+1]-x[k-1])/(2*h),
       "central second difference derivative":(x[k+1]-2*x[k]+x[k-1])/h**2}.get(t)
    return _ret("centered_finite_difference",v,ask,(f"adjacent samples={x[k-1:k+2]}; h={h}","centered first or second derivative approximation"))

def find_finite_system_models(question,choices):
    return reader(question,choices,(_ctrb,_obsv,_state,_routh,_transfer,_filter,_dft,_correlation,_finite_difference))
