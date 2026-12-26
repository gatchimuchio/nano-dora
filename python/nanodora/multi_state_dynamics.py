# SPDX-License-Identifier: Apache-2.0
"""Independent finite state evolution with checked matrix semantics.

All vectors are finite dimensionless components (e.g. normalized concentrations
or probabilities). Dynamics matrices explicitly use per-second coefficients;
Markov matrices use rows as source states. State numbers in requests are 1-based.
No fitting, external solvers, executable expressions or choice-derived inputs.
"""
import math
import json
import re
from .physics_model_support import R, TIME, header_body, physical_quantity, exact_choice
from .quantity_laws import _DIMLESS

_MAX_DIM=12
_MAX_NORM=80.
_VALUE=R(_DIMLESS,"1","component")
_MAX_ENTRY=1e10

def _array(raw):
    def invalid(x):
        raise ValueError("nonfinite number")
    try:
        return json.loads(raw,parse_constant=invalid)
    except (ValueError,RecursionError,OverflowError):
        return None

def _vector(raw,n=None):
    if not isinstance(raw,list) or not 1<=len(raw)<=_MAX_DIM or n is not None and len(raw)!=n:
        raise ValueError("wrong vector shape")
    if any(type(v) not in (float,int) or abs(v)>_MAX_ENTRY or not math.isfinite(v) for v in raw):
        raise ValueError("invalid vector")
    return [float(v) for v in raw]

def _matrix(raw):
    if not isinstance(raw,list) or not 1<=len(raw)<=_MAX_DIM:
        raise ValueError("matrix dimension")
    return [_vector(row,len(raw)) for row in raw]

def _identity(n):
    return [[float(i==j) for j in range(n)] for i in range(n)]

def _matmul(a,b):
    n=len(a)
    return [[math.fsum(a[i][k]*b[k][j] for k in range(n)) for j in range(n)] for i in range(n)]

def _matvec(a,b):
    return [math.fsum(x*y for x,y in zip(row,b)) for row in a]

def _norm(a):
    return max(math.fsum(abs(x) for x in row) for row in a)

def _scale(a,x):
    return [[v*x for v in row] for row in a]

def _exp(a):
    """Matrix exponential, bounded scaling/squaring and absolutely converged series."""
    norm=_norm(a)
    if not math.isfinite(norm) or norm>_MAX_NORM:
        raise ValueError("out of supported numerical regime")
    s=max(0,math.ceil(math.log2(norm/.5))) if norm else 0
    a=_scale(a,2.**(-s))
    power=_identity(len(a))
    result=_identity(len(a))
    for k in range(1,40):
        power=_scale(_matmul(power,a),1/k)
        result=[[math.fsum((x,y)) for x,y in zip(row,term)] for row,term in zip(result,power)]
        if _norm(power)<1e-18:
            break
    else:
        raise ValueError("failed series convergence")
    for _ in range(s):
        result=_matmul(result,result)
    if not math.isfinite(_norm(result)):
        raise ValueError("nonfinite exponential")
    return result

def _power(a,n):
    result=_identity(len(a))
    while n:
        if n&1:
            result=_matmul(result,a)
        n//=2
        if n:
            a=_matmul(a,a)
    return result

def _distribution(a):
    if not all(0<=v<=1 for v in a) or abs(math.fsum(a)-1)>1e-9:
        raise ValueError("invalid probability distribution")
    return a

def _source_to_target(a):
    return [list(row) for row in zip(*a)]

def _transition(a):
    return [_distribution(row) for row in a]

def _generator(a):
    for i,row in enumerate(a):
        if row[i]>0 or any(x<0 for j,x in enumerate(row) if i!=j):
            raise ValueError("invalid generator signs")
        if abs(math.fsum(row))>1e-9*max(1,max(abs(x) for x in row)):
            raise ValueError("generator must sum to zero")
    return a

def _time(raw):
    pair=physical_quantity(raw,TIME)
    if pair is None or pair[0]<0:
        raise ValueError("invalid elapsed time")
    return pair[0]

def _steps(raw):
    if not re.fullmatch(r"[0-9]{1,9}",raw):
        raise ValueError("invalid steps")
    return int(raw)

def _fields(body):
    result={}
    for segment in body.split(";"):
        field,sep,value=segment.partition("=")
        field=field.strip().casefold()
        if not sep or not value.strip() or field in result:
            raise ValueError("invalid or duplicate field")
        result[field]=value.strip()
    return result

def _linear(d):
    if set(d)!={"rate matrix in 1/s","source vector in 1/s","initial state","elapsed time"}:
        raise ValueError("missing model observations")
    a=_matrix(_array(d["rate matrix in 1/s"]))
    n=len(a)
    b=_vector(_array(d["source vector in 1/s"]),n)
    x=_vector(_array(d["initial state"]),n)
    t=_time(d["elapsed time"])
    aug=[[*row,z] for row,z in zip(a,b)]+[[0.]*(n+1)]
    result=_matvec(_exp(_scale(aug,t)),[*x,1.])
    if abs(result[-1]-1)>1e-10:
        raise ValueError("augmented coordinate invariant")
    return result[:-1],"x(t)=(exp(t * [[A,b],[0,0]]) * [x0,1])[:-1]"

def _discrete(d):
    if set(d)!={"transition matrix","initial distribution","steps"}:
        raise ValueError("missing model observations")
    a=_transition(_matrix(_array(d["transition matrix"])))
    p=_distribution(_vector(_array(d["initial distribution"]),len(a)))
    steps=_steps(d["steps"])
    result=_matvec(_source_to_target(_power(a,steps)),p)
    # Allow floating arithmetic residual; not renormalized.
    if any(x< -1e-10 or x>1+1e-10 for x in result) or abs(math.fsum(result)-1)>1e-9:
        raise ValueError("probability invariant")
    return result,"row-source convention: p(t)=p(0) P^steps"

def _continuous(d):
    if set(d)!={"generator matrix in 1/s","initial distribution","elapsed time"}:
        raise ValueError("missing model observations")
    a=_generator(_matrix(_array(d["generator matrix in 1/s"])))
    p=_distribution(_vector(_array(d["initial distribution"]),len(a)))
    t=_time(d["elapsed time"])
    result=_matvec(_source_to_target(_exp(_scale(a,t))),p)
    if any(x< -1e-10 or x>1+1e-10 for x in result) or abs(math.fsum(result)-1)>1e-9:
        raise ValueError("probability invariant")
    return result,"row-source convention: p(t)=p(0) exp(t Q)"

def _linear_discrete(d):
    if set(d)!={"transition matrix","source vector","initial state","steps"}:
        raise ValueError("missing model observations")
    a=_matrix(_array(d["transition matrix"]))
    n=len(a)
    b=_vector(_array(d["source vector"]),n)
    x=_vector(_array(d["initial state"]),n)
    steps=_steps(d["steps"])
    if steps>1000000 or (_norm(a)>1 and steps*math.log(_norm(a))>_MAX_NORM):
        raise ValueError("unstable/numerically unsupported regime")
    aug=[[*row,z] for row,z in zip(a,b)]+[[0.]*n+[1.]]
    result=_matvec(_power(aug,steps),[*x,1.])
    if abs(result[-1]-1)>1e-10:
        raise ValueError("augmented coordinate invariant")
    return result[:-1],"x(k)=( [[A,b],[0,1]]^k * [x0,1])[:-1]"

_MODELS=(
    ("affine_linear_continuous_state",("linear autonomous state model","affine linear continuous state model"),_linear,False),
    ("affine_linear_discrete_state",("affine linear discrete state model","linear autonomous recurrence model"),_linear_discrete,False),
    ("discrete_markov_chain",("finite discrete Markov chain","finite discrete time Markov chain"),_discrete,True),
    ("continuous_markov_chain",("finite continuous time Markov chain","finite continuous-time Markov chain"),_continuous,True),
)

def find_multi_state_dynamics(question,choices):
    output=[]
    for law,headers,op,probability in _MODELS:
        parsed=header_body(question,headers)
        if parsed is None:
            continue
        body,request=parsed
        pattern=(r"(?:probability of state|state probability)\s+([1-9][0-9]?)"
                 if probability else r"(?:state component|component)\s+([1-9][0-9]?)")
        index=re.fullmatch(pattern,request,re.I)
        if index is None:
            continue
        try:
            fields=_fields(body)
            result,formula=op(fields)
            i=int(index[1])-1
            if i>=len(result) or not all(math.isfinite(x) for x in result):
                continue
            found=exact_choice(choices,result[i],_VALUE)
        except (ArithmeticError,TypeError,ValueError,OverflowError):
            continue
        if found is not None:
            trace=tuple(f"observed {k}={v}" for k,v in fields.items())
            output.append((found,law,result[i],"1",(*trace,formula,f"derived component {i+1}={result[i]:.17g}")))
    return tuple(output)
