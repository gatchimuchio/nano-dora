# SPDX-License-Identifier: Apache-2.0
"""Candidate-blind algebraic reversal of authored R45 model expressions.

The symbolic value is a rational polynomial in one missing variable.  No
observed candidate is injected into expression construction.  All real
solutions within supported exact families are enumerated before model guards
and role constraints are applied.  General polynomial, irrational and
unsupported discontinuous inverses abstain rather than guess a branch.
"""
from fractions import Fraction as F
import ast
import math
from mmlu_r45_quantitative_core import run_expr, bounded

MAX_DEGREE=12
MAX_BITS=2048

def trim(p):
    p=list(p)
    while len(p)>1 and not p[-1]:p.pop()
    if len(p)>MAX_DEGREE+1:raise ValueError("degree budget")
    if any(max(x.numerator.bit_length(),x.denominator.bit_length())>MAX_BITS for x in p):raise ValueError("coefficient budget")
    return tuple(p)

def add(a,b,sign=1):
    return trim(tuple((a[i] if i<len(a) else F(0))+sign*(b[i] if i<len(b) else F(0)) for i in range(max(len(a),len(b)))))

def mul(a,b):
    if len(a)+len(b)-2>MAX_DEGREE:raise ValueError("degree budget")
    p=[F(0)]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):p[i+j]+=x*y
    return trim(p)

ZERO=(F(0),)
ONE=(F(1),)
X=(F(0),F(1))

def rational(a,b=ONE):
    a,b=trim(a),trim(b)
    if b==ZERO:raise ValueError("zero denominator")
    # Cancel common scalar only; domains are checked by the original model.
    k=b[-1]
    return trim(tuple(x/k for x in a)),trim(tuple(x/k for x in b))

def rat_add(a,b,sign=1):
    return rational(add(mul(a[0],b[1]),mul(b[0],a[1]),sign),mul(a[1],b[1]))

def rat_mul(a,b):
    return rational(mul(a[0],b[0]),mul(a[1],b[1]))

def rat_pow(a,n):
    if type(n) is not int or abs(n)>MAX_DEGREE:raise ValueError("power budget")
    if n<0:a=rational(a[1],a[0]);n=-n
    result=(ONE,ONE)
    while n:
        if n&1:result=rat_mul(result,a)
        n//=2
        if n:a=rat_mul(a,a)
    return result

def uses(node,name):
    return any(isinstance(n,ast.Name) and n.id==name for n in ast.walk(node))

def exact(value):
    if isinstance(value,F):return value
    if type(value) is int:return F(value)
    raise ValueError("non-exact coefficient")

def symbolic(node,name,vals):
    if not uses(node,name):
        return rational((exact(run_expr(node,vals)),))
    if isinstance(node,ast.Name):
        if node.id==name:return X,ONE
        raise ValueError("unknown role")
    if isinstance(node,ast.UnaryOp):
        a=symbolic(node.operand,name,vals)
        if isinstance(node.op,ast.UAdd):return a
        if isinstance(node.op,ast.USub):return rational(tuple(-x for x in a[0]),a[1])
    if isinstance(node,ast.IfExp):
        if uses(node.test,name):raise ValueError("unknown branch condition")
        return symbolic(node.body if run_expr(node.test,vals) else node.orelse,name,vals)
    if isinstance(node,ast.BinOp):
        if isinstance(node.op,ast.Pow):
            if uses(node.right,name):raise ValueError("unknown exponent")
            n=exact(run_expr(node.right,vals))
            if n.denominator!=1:raise ValueError("unsupported fractional power")
            return rat_pow(symbolic(node.left,name,vals),int(n))
        a,b=symbolic(node.left,name,vals),symbolic(node.right,name,vals)
        if isinstance(node.op,ast.Add):return rat_add(a,b)
        if isinstance(node.op,ast.Sub):return rat_add(a,b,-1)
        if isinstance(node.op,ast.Mult):return rat_mul(a,b)
        if isinstance(node.op,ast.Div):return rat_mul(a,rational(b[1],b[0]))
    raise ValueError("unsupported inverse structure")

def integer_root(n,k):
    if n<0 or not 1<=k<=100:raise ValueError("root domain")
    if n in (0,1) or k==1:return n
    if k==2:return math.isqrt(n)
    lo,hi=0,1<<((n.bit_length()+k-1)//k)
    while lo+1<hi:
        mid=(lo+hi)//2
        if mid**k<=n:lo=mid
        else:hi=mid
    return hi if hi**k==n else lo

def exact_root(x,k):
    if x<0:
        if k%2==0:raise ValueError("not real")
        return -exact_root(-x,k)
    a,b=integer_root(x.numerator,k),integer_root(x.denominator,k)
    if a**k!=x.numerator or b**k!=x.denominator:raise ValueError("nonrational root")
    return F(a,b)

def real_roots(p):
    p=trim(p)
    deg=len(p)-1
    if deg==0:
        if not p[0]:raise ValueError("indeterminate equation")
        return ()
    if deg==1:return (-p[0]/p[1],)
    if deg==2:
        a,b,c=p[2],p[1],p[0];disc=b*b-4*a*c
        if disc<0:return ()
        root=exact_root(disc,2)
        return tuple(dict.fromkeys(((-b+root)/(2*a),(-b-root)/(2*a))))
    # Factor known zero roots, then a pure power equation if it remains.
    zeros=0
    while zeros<len(p)-1 and not p[zeros]:zeros+=1
    if zeros:
        return tuple(dict.fromkeys((F(0),*real_roots(p[zeros:]))))
    if any(p[i] for i in range(1,deg)):raise ValueError("unsupported higher polynomial")
    rhs=-p[0]/p[-1]
    if rhs<0 and deg%2==0:return ()
    r=exact_root(rhs,deg)
    return (r,) if deg%2 or not r else (r,-r)

def power_roots(target, exponent):
    if not exponent:raise ValueError("constant power")
    if exponent.denominator!=1:
        if target<=0:raise ValueError("real fractional power domain")
        n,d=exponent.numerator,exponent.denominator
        if abs(n)>MAX_DEGREE or d>MAX_DEGREE:raise ValueError("fractional exponent budget")
        base=exact_root(target**(d if n>0 else -d),abs(n))
        return (base,)
    n=int(exponent)
    if abs(n)>100:raise ValueError("power budget")
    if n<0:
        if not target:return ()
        target=1/target;n=-n
    if n%2==0 and target<0:return ()
    x=exact_root(target,n)
    return (x,-x) if n%2==0 and x else (x,)

def invert_path(node,name,vals,target):
    """Invert a single occurrence path of injective or fully enumerated maps.

    Non-injective functions with an interval of preimages deliberately
    refuse. Piecewise conditions depending on the unknown also refuse.
    """
    if not uses(node,name):raise ValueError("constant expression")
    if isinstance(node,ast.Name) and node.id==name:return (target,)
    if isinstance(node,ast.UnaryOp):
        if isinstance(node.op,ast.UAdd):return invert_path(node.operand,name,vals,target)
        if isinstance(node.op,ast.USub):return invert_path(node.operand,name,vals,-target)
    if isinstance(node,ast.IfExp):
        if uses(node.test,name):raise ValueError("unknown branch")
        return invert_path(node.body if run_expr(node.test,vals) else node.orelse,name,vals,target)
    child=None;targets=()
    if isinstance(node,ast.BinOp):
        left,right=uses(node.left,name),uses(node.right,name)
        if left==right:raise ValueError("not a single inverse path")
        child=node.left if left else node.right
        constant=exact(run_expr(node.right if left else node.left,vals))
        if isinstance(node.op,ast.Add):targets=(target-constant,)
        elif isinstance(node.op,ast.Sub):targets=(target+constant,) if left else (constant-target,)
        elif isinstance(node.op,ast.Mult):
            if not constant:raise ValueError("constant product")
            targets=(target/constant,)
        elif isinstance(node.op,ast.Div):
            if left:
                if not constant:raise ValueError("zero denominator")
                targets=(target*constant,)
            else:
                if not target or not constant:raise ValueError("indeterminate division")
                targets=(constant/target,)
        elif isinstance(node.op,ast.Pow) and left:targets=power_roots(target,constant)
        elif isinstance(node.op,ast.Pow):
            if constant<=0 or constant==1 or target<=0:raise ValueError("non-injective exponent base")
            logbase=math.log(float(constant))
            if not logbase:raise ValueError("log base precision")
            n=round(math.log(float(target))/logbase)
            if abs(n)>100 or constant**n!=target:raise ValueError("no certified integer logarithm")
            targets=(F(n),)
        else:raise ValueError("unsupported inversion")
    elif isinstance(node,ast.Call) and isinstance(node.func,ast.Name):
        f=node.func.id;var_args=[i for i,x in enumerate(node.args) if uses(x,name)]
        if len(var_args)!=1:raise ValueError("multiple unknown operands")
        index=var_args[0];child=node.args[index]
        constants=[exact(run_expr(x,vals)) for i,x in enumerate(node.args) if i!=index]
        if f=="abs" and not constants:
            targets=() if target<0 else tuple(dict.fromkeys((target,-target)))
        elif f=="sqrt" and not constants:
            targets=() if target<0 else (target**2,)
        elif f in ("min","max") and constants:
            edge=(min if f=="min" else max)(constants)
            if target==edge:raise ValueError("interval of preimages")
            targets=(target,) if (target<edge if f=="min" else target>edge) else ()
        elif f in ("log2","log10") and not constants:
            if abs(target)>100:raise ValueError("log inverse budget")
            n,d=target.numerator,target.denominator
            if abs(n)>100 or d>MAX_DEGREE:raise ValueError("log inverse budget")
            targets=(exact_root(F(2 if f=="log2" else 10)**n,d),)
        elif f=="ln" and not constants and target==0:targets=(F(1),)
        elif f=="exp" and not constants and target==1:targets=(F(0),)
        else:raise ValueError("unsupported function inverse")
    else:raise ValueError("unsupported path")
    return tuple(dict.fromkeys(x for t in targets for x in invert_path(child,name,vals,t)))

def solve_expr(expr,known,var,target):
    """Enumerate exact roots of supported rational and single-path maps."""
    target=exact(target)
    if isinstance(expr,ast.IfExp) and uses(expr.test,var):
        roots=[];approximate=False
        for branch,polarity in ((expr.body,True),(expr.orelse,False)):
            found,approx=solve_expr(branch,known,var,target)
            approximate|=approx
            for root in found:
                if bool(run_expr(expr.test,{**known,var:root}))==polarity:roots.append(root)
        return tuple(dict.fromkeys(roots)),approximate
    try:
        a,b=symbolic(expr,var,known)
        p=add(a,mul((target,),b),-1)
        return real_roots(p),False
    except ValueError:
        return invert_path(expr,var,known,target),True

def _equal_exact(a,b):
    return isinstance(a,(F,int)) and type(a) is not bool and F(a)==F(b)

def inverse(model,unknown,observations):
    """Return one proven missing input, or None on unsupported or ambiguity."""
    if unknown not in model.inputs or set(observations)!=(set(model.inputs)-{unknown})|{"out"}:
        return None
    try:
        role=model.family.roles[unknown]
        target=observations["out"]
        if not model.family.roles["out"].allowed(target):return None
        known={k:v for k,v in observations.items() if k!="out"}
        if any(not model.family.roles[k].allowed(v) for k,v in known.items()):return None
        roots,allowed_approximation=solve_expr(model.expr,known,unknown,target)
        possible=[]
        for x in roots:
            bounded(x)
            if not role.allowed(x):continue
            vals={**known,unknown:x}
            # Determine domain exclusion separately from unsupported or
            # numerical failure; the original model is the authority.
            if not run_expr(model.guard,vals):continue
            try:v=model.value(vals)
            except ZeroDivisionError:continue
            if not (_equal_exact(v,target) or (allowed_approximation and type(v) is float and math.isclose(v,float(target),rel_tol=1e-13,abs_tol=1e-15))):
                # A root of the cross-multiplied equation can be extraneous due
                # to denominator poles.  A finite non-exact evaluation is
                # outside this inverse proof contract, so refuse.
                return None
            possible.append(x)
        possible=tuple(dict.fromkeys(possible))
        return possible[0] if len(possible)==1 else None
    except (ArithmeticError,ValueError,TypeError,KeyError,IndexError,OverflowError,RecursionError):
        return None
