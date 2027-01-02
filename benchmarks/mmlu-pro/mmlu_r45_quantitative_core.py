# SPDX-License-Identifier: Apache-2.0
"""R45: 承認済みの定量能力記述だけを評価する候補非依存の式計算器。
固定判断コア・実評価入力は扱わない。役割、単位、条件、計算、候補照合を分離。
"""
from dataclasses import dataclass
from fractions import Fraction as F
import ast
import math
import re
from mmlu_r40q_natural import Role,Family,bind,observation_sets,scoped_states,split_question,target_roles
from mmlu_r37n_numeric_guard import safe_numeric_text

DOMAINS={"a":"any","p":"positive","n":"nonnegative","q":"prob",
         "c":"positive_count","z":"count","cash":"any","pc":"positive","nc":"nonnegative"}
def role(value):
    name,desc=value.rsplit("@",1)
    d,_,unit=desc.partition(":")
    if d in {"cash","pc","nc"}:
        unit="cash"
    elif not unit:
        unit="rate" if d=="q" else "1"
    return Role(name,unit,DOMAINS[d])

def bounded(x):
    if type(x) is bool:return x
    if type(x) is int:x=F(x)
    if isinstance(x,F) and max(x.numerator.bit_length(),x.denominator.bit_length())>2048:
        raise ValueError("rational result budget")
    if not math.isfinite(float(x)) or abs(x)>10**90:
        raise ValueError("numeric range")
    return x

def _integer(x):
    if type(x) is bool or int(x)!=x:return None
    return int(x)

def pow_safe(a,b):
    n=_integer(b)
    if n is not None:
        if abs(n)>100:raise ValueError("exponent budget")
        return a**n
    if a<=0 or abs(float(b))>100:raise ValueError("invalid real power")
    return float(a)**float(b)

def combination(n,k):
    n,k=_integer(n),_integer(k)
    if n is None or k is None or not 0<=k<=n<=200:raise ValueError("combination budget")
    return math.comb(n,k)

def permute(n,k):
    n,k=_integer(n),_integer(k)
    if n is None or k is None or not 0<=k<=n<=200:raise ValueError("permutation budget")
    return math.perm(n,k)

def fact(n):
    n=_integer(n)
    if n is None or not 0<=n<=60:raise ValueError("factorial budget")
    return math.factorial(n)

def _sqrt(x):
    if x<0:raise ValueError("domain")
    if isinstance(x,F):
        a,b=math.isqrt(x.numerator),math.isqrt(x.denominator)
        if a*a==x.numerator and b*b==x.denominator:return F(a,b)
    return math.sqrt(float(x))

FUNCS={"abs":abs,"min":min,"max":max,"sqrt":_sqrt,"ln":lambda x:math.log(float(x)),
       "log10":lambda x:math.log10(float(x)),"log2":lambda x:math.log2(float(x)),
       "exp":lambda x:math.exp(float(x)) if abs(x)<=100 else (_ for _ in ()).throw(ValueError("exponential budget")),
       "sin":lambda x:math.sin(float(x)),"cos":lambda x:math.cos(float(x)),
       "tan":lambda x:math.tan(float(x)),"atan":lambda x:math.atan(float(x)),
       "asin":lambda x:math.asin(float(x)),"acos":lambda x:math.acos(float(x)),
       "ceil":math.ceil,"floor":math.floor,"comb":combination,"perm":permute,"fact":fact,
       "gcd":lambda a,b:math.gcd(int(a),int(b)) if _integer(a) is not None and _integer(b) is not None else (_ for _ in ()).throw(ValueError("integer required")),
       "lcm":lambda a,b:math.lcm(int(a),int(b)) if _integer(a) is not None and _integer(b) is not None else (_ for _ in ()).throw(ValueError("integer required"))}
_CONST={"pi":math.pi,"e":math.e}
_BIN={ast.Add:lambda a,b:a+b,ast.Sub:lambda a,b:a-b,ast.Mult:lambda a,b:a*b,
      ast.Div:lambda a,b:a/b,ast.Mod:lambda a,b:a%b,ast.FloorDiv:lambda a,b:a//b,
      ast.Pow:pow_safe}
_CMPS={ast.Lt:lambda a,b:a<b,ast.LtE:lambda a,b:a<=b,ast.Gt:lambda a,b:a>b,
        ast.GtE:lambda a,b:a>=b,ast.Eq:lambda a,b:a==b,ast.NotEq:lambda a,b:a!=b}

def compile_expr(s,names):
    tree=ast.parse(s,mode="eval").body
    nodes=list(ast.walk(tree))
    if len(nodes)>200:raise ValueError("formula budget")
    allowed=(ast.Expression,ast.Constant,ast.Name,ast.Load,ast.BinOp,ast.UnaryOp,ast.Call,ast.Compare,
             ast.BoolOp,ast.IfExp,ast.UAdd,ast.USub,ast.Not,ast.And,ast.Or,*_BIN,*_CMPS)
    for n in nodes:
        if not isinstance(n,allowed):raise ValueError("unsupported expression")
        if isinstance(n,ast.Name) and n.id not in names|set(FUNCS)|set(_CONST):raise ValueError(n.id)
        if isinstance(n,ast.Call) and (not isinstance(n.func,ast.Name) or n.func.id not in FUNCS or n.keywords):
            raise ValueError("only declared pure functions")
        if isinstance(n,ast.Constant) and type(n.value) not in (int,float,bool):
            raise ValueError("numeric literal expected")
    return tree

def run_expr(n,v):
    if isinstance(n,ast.Constant):
        return n.value if type(n.value) is bool else bounded(F(str(n.value)))
    if isinstance(n,ast.Name):
        return v[n.id] if n.id in v else _CONST[n.id]
    if isinstance(n,ast.UnaryOp):
        a=run_expr(n.operand,v)
        if isinstance(n.op,ast.UAdd):return bounded(+a)
        if isinstance(n.op,ast.USub):return bounded(-a)
        if isinstance(n.op,ast.Not):return not a
    if isinstance(n,ast.BinOp):
        return bounded(_BIN[type(n.op)](run_expr(n.left,v),run_expr(n.right,v)))
    if isinstance(n,ast.Compare):
        a=run_expr(n.left,v)
        for op,b in zip(n.ops,n.comparators):
            z=run_expr(b,v)
            if not _CMPS[type(op)](a,z):return False
            a=z
        return True
    if isinstance(n,ast.BoolOp):
        return all(run_expr(x,v) for x in n.values) if isinstance(n.op,ast.And) else any(run_expr(x,v) for x in n.values)
    if isinstance(n,ast.IfExp):
        return run_expr(n.body if run_expr(n.test,v) else n.orelse,v)
    if isinstance(n,ast.Call):
        return bounded(FUNCS[n.func.id](*(run_expr(x,v) for x in n.args)))
    raise ValueError("invalid formula")

@dataclass(frozen=True)
class Model:
    name:str
    family:Family
    scope:str
    inputs:tuple
    target:str
    formula:str
    constraint:str
    expr:object
    guard:object
    sample:tuple
    expected:F
    approx:bool
    free:bool
    target_filter:object
    def value(self,vals):
        if set(vals)!=set(self.inputs):raise ValueError("incomplete observations")
        if any(not self.family.roles[k].allowed(v) for k,v in vals.items()):raise ValueError("observation domain")
        if not run_expr(self.guard,vals):raise ValueError("model constraint")
        value=run_expr(self.expr,vals)
        if type(value) is bool or not self.family.roles["out"].allowed(value):raise ValueError("output domain")
        return value

def catalog(rows):
    models=[]
    for row in rows:
        name,scope,fields,target,formula,guard,sample,expected,*flags=row
        fields=fields.split(";")
        inputs=tuple("abcdefghijklmnpqrstuvwxyz"[:len(fields)])
        if len(inputs)!=len(fields):raise ValueError("role limit")
        roles={k:role(v) for k,v in zip(inputs,fields)}
        roles["out"]=role(target)
        family=Family(name,re.escape(scope),roles,())
        st=tuple(F(v) for v in sample.split())
        if len(st)!=len(fields):raise ValueError("sample")
        chosen=set(flags[0].split()) if flags else set()
        models.append(Model(name,family,scope,inputs,target,formula,guard,
                            compile_expr(formula,set(inputs)),compile_expr(guard,set(inputs)),
                            st,F(expected),"approx" in chosen,"free" in chosen,
                            re.compile(r"^(?:(?:the|its|a|an)\s+)*(?:"+roles["out"].names+r")(?=\s|$)",re.I)))
    if len({m.name for m in models})!=len(models):raise ValueError("duplicate model")
    return tuple(models)

def _splits(question):
    result=list(split_question(question))
    m=re.fullmatch(r"(?:what (?:is|are)|calculate|compute|find|determine)\s+(.+?)\s+given\s+(.+)",question.strip().rstrip("?"),re.I)
    if m:
        row=("given "+m[2],m[1])
        if row not in result:result.append(row)
    return result

def _states(state,model):
    yield from scoped_states(state,model.family)
    if not model.free:return
    m=re.fullmatch(r"(?:given|observations:|the following data:|the following observations:)\s*(.+)",state.strip(),re.I)
    if m:yield m[1].strip()
    elif state.strip().lower().startswith(("the ","its ")):yield state.strip()

def solve(question,choices,models):
    if not 2<=len(choices)<=26 or not safe_numeric_text(question,choices) or len(question)>5000:return None
    try:
        found=[]
        for state,target in _splits(question):
            for model in models:
                if not model.target_filter.match(target.strip()):continue
                ts=target_roles(target,model.family)
                if len(ts)!=1 or ts[0][0]!="out":continue
                for body in _states(state,model):
                    for obs in observation_sets(body,model.family):
                        if set(dict(obs))!=set(model.inputs):continue
                        row=(model,ts[0][1],obs)
                        if row not in found:found.append(row)
        if len(found)!=1:return None
        model,requested,obs=found[0]
        value=model.value(dict(obs))
        i=bind(value,model.family.roles["out"],requested,choices,model.approx)
        if i is None:return None
        return i,"r45_quantitative_"+model.name,(
            "scope="+model.name+"; observations="+repr(obs)+"; conditions="+model.constraint+
            "; independent formula="+model.formula+"; derived="+str(value)),str(value)
    except (ValueError,ArithmeticError,OverflowError,TypeError,IndexError,KeyError,re.error):
        return None
