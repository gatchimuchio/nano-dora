# SPDX-License-Identifier: Apache-2.0
"""Finite scientific mathematics: exact probability, polynomial, matrix and sample models."""
import math
import re
from fractions import Fraction as F
from .quantity_laws import _DIMLESS
from .bulk_observation_support import sections,fractions,matrix,exact_solve,request_unit,result,reader

def _number(s):
    x=fractions(s,maxn=1)
    return x[0] if x else None

def _integer(s,minimum=0,maximum=5000):
    v=_number(s)
    return int(v) if v is not None and v.denominator==1 and minimum<=v<=maximum else None

def _return(name,value,request,trace):
    label,display=request_unit(request)
    return result(name,value,_DIMLESS,"1",trace,display) if value is not None else None

def _event(ask,weights):
    ask,display=request_unit(ask)
    q=ask.casefold()
    if q in ("mean","expected value"):
        return sum(k*p for k,p in weights.items())
    if q=="variance":
        m=sum(k*p for k,p in weights.items())
        return sum((k-m)**2*p for k,p in weights.items())
    # Explicit count event; probabilities have support zero outside valid range.
    m=re.fullmatch(r"probability of (exactly|at least|at most|fewer than|more than) (\d+) (?:successes|success|events|event|drawn successes)",q)
    if not m:return None
    mode,k=m[1],int(m[2])
    if mode=="exactly":return weights.get(k,F(0))
    return sum(v for n,v in weights.items() if
              (n>=k if mode=="at least" else n<=k if mode=="at most" else n<k if mode=="fewer than" else n>k))

def _poisson_binomial(q):
    p=sections(q,("independent nonidentical Bernoulli trials","Poisson binomial distribution"),("success probabilities",))
    if not p:return None
    d,ask=p; probs=fractions(d["success probabilities"],maxn=64)
    if not probs or any(not 0<=v<=1 for v in probs):return None
    weights=[F(1)]
    for v in probs:
        new=[F(0)]*(len(weights)+1)
        for j,w in enumerate(weights):new[j]+=w*(1-v);new[j+1]+=w*v
        weights=new
    if sum(weights)!=1:return None
    return _return("poisson_binomial_exact",_event(ask,dict(enumerate(weights))),ask,
                   (f"independent probabilities={probs}","exact coefficients of product((1-p_i)+p_i z)"))

def _hypergeometric(q):
    p=sections(q,("hypergeometric sampling without replacement","uniform sampling without replacement"),("population size","number of marked items","sample size"))
    if not p:return None
    d,ask=p
    N,K,n=(_integer(d[x],maximum=2500) for x in ("population size","number of marked items","sample size"))
    if None in (N,K,n) or N<1 or K>N or n>N:return None
    lo,hi=max(0,n-(N-K)),min(n,K)
    den=math.comb(N,n)
    w={x:F(math.comb(K,x)*math.comb(N-K,n-x),den) for x in range(lo,hi+1)}
    if sum(w.values())!=1:return None
    return _return("hypergeometric_exact",_event(ask,w),ask,(f"N={N}, K={K}, n={n}","P(X=k)=choose(K,k)choose(N-K,n-k)/choose(N,n)"))

def _discrete(q):
    p=sections(q,("finite discrete random variable","finite probability distribution"),("values","probabilities"))
    if not p:return None
    d,ask=p;x=fractions(d["values"]);w=fractions(d["probabilities"])
    if not x or not w or len(x)!=len(w) or len(set(x))!=len(x) or any(v<0 for v in w) or sum(w)!=1:return None
    m=sum(a*b for a,b in zip(x,w));variance=sum((a-m)**2*b for a,b in zip(x,w))
    label,_=request_unit(ask);key=label.casefold()
    values={"mean":m,"expected value":m,"variance":variance,"second raw moment":sum(a*a*b for a,b in zip(x,w)),
            "third central moment":sum((a-m)**3*b for a,b in zip(x,w)),
            "standard deviation":math.sqrt(float(variance)),
            "entropy in bits":-math.fsum(float(a)*math.log2(float(a)) for a in w if a)}
    return _return("finite_probability_"+key.replace(" ","_"),values.get(key),ask,(f"support={x}; mass={w}","exact normalized finite probability measure"))

def _joint(q):
    p=sections(q,("finite joint probability distribution","finite joint distribution of two discrete random variables"),("x values","y values","joint probabilities"))
    if not p:return None
    d,ask=p;x=fractions(d["x values"]);y=fractions(d["y values"]);mat=matrix(d["joint probabilities"])
    if not x or not y or not mat or len(mat)!=len(x) or len(mat[0])!=len(y) or len(x)!=len(set(x)) or len(y)!=len(set(y)):return None
    if any(v<0 for row in mat for v in row) or sum(map(sum,mat))!=1:return None
    px=tuple(map(sum,mat));py=tuple(map(sum,zip(*mat)))
    ex=sum(v*p for v,p in zip(x,px));ey=sum(v*p for v,p in zip(y,py))
    cov=sum((x[i]-ex)*(y[j]-ey)*mat[i][j] for i in range(len(x)) for j in range(len(y)))
    vx=sum((v-ex)**2*p for v,p in zip(x,px));vy=sum((v-ey)**2*p for v,p in zip(y,py))
    mi=math.fsum(float(p)*math.log2(float(p/(px[i]*py[j]))) for i,row in enumerate(mat) for j,p in enumerate(row) if p)
    key=request_unit(ask)[0].casefold()
    values={"covariance":cov,"correlation coefficient":float(cov)/math.sqrt(float(vx*vy)) if vx*vy else None,
            "mutual information in bits":mi,"expected product":cov+ex*ey,"mean x":ex,"mean y":ey,"variance x":vx,"variance y":vy}
    return _return("finite_joint_"+key.replace(" ","_"),values.get(key),ask,(f"row x={x}, column y={y}; joint={mat}","exact marginalization and covariance; base-two entropy"))

def _regression(q):
    p=sections(q,("ordinary least squares regression with intercept","unweighted linear least squares fit with intercept"),("x observations","y observations"),("prediction x",))
    if not p:return None
    d,ask=p;x=fractions(d["x observations"],maxn=64);y=fractions(d["y observations"],maxn=64)
    if not x or not y or len(x)!=len(y) or len(x)<2:return None
    n=len(x);xm=sum(x)/n;ym=sum(y)/n
    xx=sum((a-xm)**2 for a in x);yy=sum((b-ym)**2 for b in y);xy=sum((a-xm)*(b-ym) for a,b in zip(x,y))
    if not xx:return None
    slope=xy/xx;intercept=ym-slope*xm
    sse=sum((b-intercept-slope*a)**2 for a,b in zip(x,y))
    key=request_unit(ask)[0].casefold()
    values={"slope":slope,"intercept":intercept,"residual sum of squares":sse,
            "coefficient of determination":1-sse/yy if yy else None,"r squared":1-sse/yy if yy else None}
    if "prediction x" in d:
        at=_number(d["prediction x"])
        if at is None:return None
        values["predicted y"]=intercept+slope*at
    return _return("ordinary_least_squares_"+key.replace(" ","_"),values.get(key),ask,(f"x={x}; y={y}",f"exact normal equations: slope={slope}, intercept={intercept}"))

def _poly(q):
    p=sections(q,("unique polynomial interpolation model","exact polynomial interpolation through data points"),("x nodes","y values"),("evaluation point","integration lower bound","integration upper bound"))
    if not p:return None
    d,ask=p;x=fractions(d["x nodes"],maxn=16);y=fractions(d["y values"],maxn=16)
    if not x or not y or len(x)!=len(y) or len(set(x))!=len(x):return None
    poly=exact_solve(tuple(tuple(v**j for j in range(len(x))) for v in x),y)
    if poly is None:return None
    key=request_unit(ask)[0].casefold()
    v=None
    if key in ("interpolated value","polynomial value","first derivative","second derivative"):
        if set(d)!={"x nodes","y values","evaluation point"}:return None
        at=_number(d["evaluation point"])
        if at is None:return None
        order={"interpolated value":0,"polynomial value":0,"first derivative":1,"second derivative":2}[key]
        v=sum(a*math.prod(range(i-order+1,i+1))*at**(i-order) for i,a in enumerate(poly) if i>=order)
    elif key in ("definite integral","integral"):
        if set(d)!={"x nodes","y values","integration lower bound","integration upper bound"}:return None
        a,b=(_number(d[k]) for k in ("integration lower bound","integration upper bound"))
        if a is None or b is None:return None
        v=sum(p*(b**(i+1)-a**(i+1))/(i+1) for i,p in enumerate(poly))
    elif (m:=re.fullmatch(r"coefficient of x\^(\d+)",key)):
        if len(d)!=2:return None
        i=int(m[1]);v=poly[i] if i<len(poly) else F(0)
    return _return("exact_vandermonde_"+key.replace(" ","_"),v,ask,(f"distinct x={x}; y={y}",f"exact power coefficients={poly}"))

def _quadrature(q):
    p=sections(q,("uniformly spaced sampled quadrature","uniform grid numerical integration model"),("sample values","grid spacing"))
    if not p:return None
    d,ask=p;y=fractions(d["sample values"],maxn=128);h=_number(d["grid spacing"])
    if not y or len(y)<2 or h is None or h<=0:return None
    key=request_unit(ask)[0].casefold();v=None;trace=""
    if key in ("composite trapezoid integral","trapezoidal integral","trapezoid approximation"):
        v=h*(sum(y[1:-1])+(y[0]+y[-1])/2);trace="uniform trapezoid weights 1/2,1,...,1/2"
    if key in ("composite simpson integral","simpson integral","simpson approximation") and (len(y)-1)%2==0:
        v=h/3*(y[0]+y[-1]+4*sum(y[1:-1:2])+2*sum(y[2:-1:2]));trace="uniform Simpson weights 1,4,2,...,4,1"
    return _return("sampled_quadrature_"+key.replace(" ","_"),v,ask,(f"grid spacing={h}; samples={y}",trace))

def _rank_det(a):
    n=len(a);m=len(a[0]);b=[list(row) for row in a];rank=0;det=F(1)
    for j in range(m):
        p=next((i for i in range(rank,n) if b[i][j]),None)
        if p is None:continue
        if p!=rank:
            b[p],b[rank]=b[rank],b[p];det=-det
        pivot=b[rank][j];det*=pivot
        for i in range(rank+1,n):
            f=b[i][j]/pivot
            for k in range(j,m):b[i][k]-=f*b[rank][k]
        rank+=1
        if rank==n:break
    return rank,det if n==m and rank==n else F(0) if n==m else None

def _matrix(q):
    p=sections(q,("finite real matrix exact algebra model","exact rational matrix model"),("matrix",))
    if not p:return None
    d,ask=p;a=matrix(d["matrix"],maxn=16,maxm=16)
    if not a:return None
    rank,det=_rank_det(a);n=len(a);m=len(a[0]);key=request_unit(ask)[0].casefold()
    values={"matrix rank":rank,"rank":rank,"determinant":det,"nullity":m-rank,
            "trace":sum(a[i][i] for i in range(n)) if n==m else None,
            "squared frobenius norm":sum(x*x for row in a for x in row)}
    v=values.get(key)
    if (z:=re.fullmatch(r"inverse entry \((\d+),\s*(\d+)\)",key)) and n==m and det:
        i,j=map(int,z.groups())
        if 1<=i<=n and 1<=j<=n:
            sol=exact_solve(a,[F(k==j-1) for k in range(n)])
            if sol is not None:v=sol[i-1]
    return _return("exact_matrix_"+key.replace(" ","_"),v,ask,(f"matrix={a}",f"exact elimination: rank={rank}; determinant={det}"))

def _vector(q):
    p=sections(q,("real Euclidean vector pair model","finite real Euclidean vector pair"),("first vector","second vector"))
    if not p:return None
    d,ask=p;u=fractions(d["first vector"]);v=fractions(d["second vector"])
    if not u or not v or len(u)!=len(v):return None
    dot=sum(a*b for a,b in zip(u,v));uu=sum(a*a for a in u);vv=sum(b*b for b in v)
    key=request_unit(ask)[0].casefold()
    vals={"dot product":dot,"squared distance":sum((a-b)**2 for a,b in zip(u,v)),
          "cosine similarity":float(dot)/math.sqrt(float(uu*vv)) if uu*vv else None,
          "projection coefficient of first vector onto second":dot/vv if vv else None,
          "squared orthogonal residual of first vector onto second":uu-dot*dot/vv if vv else None}
    return _return("euclidean_vector_"+key.replace(" ","_"),vals.get(key),ask,(f"u={u}, v={v}",f"exact inner products uv={dot}, uu={uu}, vv={vv}"))

def find_finite_math_models(question,choices):
    return reader(question,choices,(_poisson_binomial,_hypergeometric,_discrete,_joint,_regression,_poly,_quadrature,_matrix,_vector))
