# SPDX-License-Identifier: Apache-2.0
"""Exact bounded polynomial algebra and calculus from explicit mathematical prose.

The finite representation is a map exponent tuple -> rational coefficient.
No candidate participates in parsing, algebra, calculus, or root counting.
Expression grammar is a restricted polynomial language, not Python eval.
"""
from fractions import Fraction as F
from math import factorial, comb, gcd, lcm, isqrt
from functools import reduce
import ast
import re

MAX_TERMS=2048
MAX_DEGREE=24
MAX_VARS=4
MAX_BITS=1536
VAR=r"[a-z]"
LABEL=r"[a-z][a-z0-9_]{0,15}"
NUM=r"[+-]?(?:\d{1,40}(?:\.\d{1,40})?|\.\d{1,40})(?:/[1-9]\d{0,39})?"
NAT=r"\d{1,2}"

def coeff(v):
    v=F(v)
    if max(v.numerator.bit_length(),v.denominator.bit_length())>MAX_BITS:raise ValueError("coefficient budget")
    return v

class Poly:
    __slots__=("vars","terms")
    def __init__(self,vs,terms):
        self.vars=tuple(vs)
        if not 1<=len(vs)<=MAX_VARS or len(set(vs))!=len(vs):raise ValueError("variable domain")
        self.terms={e:coeff(v) for e,v in terms.items() if v}
        if len(self.terms)>MAX_TERMS or any(len(e)!=len(vs) or any(type(i)!=int or i<0 for i in e) or sum(e)>MAX_DEGREE for e in self.terms):
            raise ValueError("polynomial budget")
    @classmethod
    def constant(cls,vs,v):
        return cls(vs,{(0,)*len(vs):F(v)})
    @classmethod
    def variable(cls,vs,v):
        if v not in vs:raise ValueError("undeclared variable")
        return cls(vs,{tuple(int(x==v) for x in vs):F(1)})
    def __eq__(self,o):
        return isinstance(o,Poly) and self.vars==o.vars and self.terms==o.terms
    def _check(self,o):
        if not isinstance(o,Poly) or self.vars!=o.vars:raise ValueError("variable mismatch")
    def add(self,o,sign=1):
        self._check(o);d=dict(self.terms)
        for e,v in o.terms.items():d[e]=d.get(e,F(0))+sign*v
        return Poly(self.vars,d)
    def scale(self,c):
        return Poly(self.vars,{e:v*c for e,v in self.terms.items()})
    def mul(self,o):
        self._check(o)
        if len(self.terms)*len(o.terms)>MAX_TERMS*12:raise ValueError("multiplication budget")
        d={}
        for a,x in self.terms.items():
            for b,y in o.terms.items():
                e=tuple(i+j for i,j in zip(a,b))
                if sum(e)>MAX_DEGREE:raise ValueError("monomial degree")
                d[e]=d.get(e,F(0))+x*y
                if len(d)>MAX_TERMS:raise ValueError("term budget")
        return Poly(self.vars,d)
    def power(self,n):
        if type(n)!=int or not 0<=n<=MAX_DEGREE:raise ValueError("power")
        result=Poly.constant(self.vars,1);p=self
        while n:
            if n&1:result=result.mul(p)
            n//=2
            if n:p=p.mul(p)
        return result
    def degree(self,v=None):
        return max((sum(e) if v is None else e[self.vars.index(v)] for e in self.terms),default=-1)
    def constant_value(self):
        if self.degree()>0:raise ValueError("not constant")
        return self.terms.get((0,)*len(self.vars),F(0))
    def derivative(self,v,n=1):
        i=self.vars.index(v)
        if not 0<=n<=MAX_DEGREE:raise ValueError("order")
        d={}
        for e,c in self.terms.items():
            if e[i]<n:continue
            f=list(e);f[i]-=n
            d[tuple(f)]=c*F(factorial(e[i]),factorial(e[i]-n))
        return Poly(self.vars,d)
    def antiderivative(self,v):
        i=self.vars.index(v);d={}
        for e,c in self.terms.items():
            f=list(e);f[i]+=1;d[tuple(f)]=c/f[i]
        return Poly(self.vars,d)
    def evaluate(self,vals):
        if not set(vals)<=set(self.vars):raise ValueError("unknown substitution")
        d={}
        for e,c in self.terms.items():
            f=list(e)
            for i,v in enumerate(self.vars):
                if v in vals:c=coeff(c*vals[v]**e[i]);f[i]=0
            f=tuple(f);d[f]=d.get(f,F(0))+c
        return Poly(self.vars,d)
    def compose(self,subs):
        if not set(subs)<=set(self.vars):raise ValueError("unknown substitution")
        if any(v.vars!=self.vars for v in subs.values()):raise ValueError("variable mismatch")
        result=Poly.constant(self.vars,0)
        for e,c in self.terms.items():
            d=Poly.constant(self.vars,c)
            for v,n in zip(self.vars,e):
                if n:d=d.mul(subs.get(v,Poly.variable(self.vars,v)).power(n))
            result=result.add(d)
        return result
    def integral(self,v,a,b):
        p=self.antiderivative(v)
        return p.evaluate({v:b}).add(p.evaluate({v:a}),-1)
    def lead(self):
        if not self.terms:raise ValueError("zero leading term")
        e=max(self.terms,key=lambda e:(sum(e),e));return e,self.terms[e]
    def division(self,d):
        if len(self.vars)!=1:raise ValueError("univariate division")
        self._check(d)
        if not d.terms:raise ValueError("zero divisor")
        q=Poly.constant(self.vars,0);r=self
        while r.terms and r.degree()>=d.degree():
            (a,),v=r.lead();(b,),w=d.lead()
            t=Poly(self.vars,{(a-b,):v/w})
            q=q.add(t);r=r.add(t.mul(d),-1)
        return q,r
    def monic(self):
        return self.scale(1/self.lead()[1]) if self.terms else self
    def gcd(self,o):
        self._check(o);a,b=self,o
        while b.terms:a,b=b,a.division(b)[1]
        return a.monic()
    def shift(self,v,a):
        return self.compose({v:Poly.variable(self.vars,v).add(Poly.constant(self.vars,a))})
    def homogeneous(self,k):
        return Poly(self.vars,{e:c for e,c in self.terms.items() if sum(e)==k})
    def text(self):
        if not self.terms:return "0"
        items=[]
        for e,c in sorted(self.terms.items(),key=lambda x:(sum(x[0]),x[0]),reverse=True):
            factors=[v+("^"+str(n) if n!=1 else "") for v,n in zip(self.vars,e) if n]
            z="*".join(factors)
            body=(str(abs(c))+"*" if abs(c)!=1 else "")+z if z else str(abs(c))
            items.append(("-" if c<0 else "+" if items else "")+body)
        return "".join(items)

def expression(s,vs):
    if not isinstance(s,str) or not 1<=len(s)<=600:raise ValueError("expression length")
    s=s.strip().replace("−","-").replace("×","*").replace("·","*").replace("^","**")
    # No arbitrary identifiers; implicit multiplication only between a
    # numeral or declared single-symbol variable and another factor.
    s=re.sub(r"(?<=\d)(?=[a-z(])","*",s)
    s=re.sub(r"(?<=[a-z)])(?=[a-z(])","*",s)
    s=re.sub(r"(?<=\))(?=\d)","*",s)
    s=re.sub(r"(?<=[a-z])(?=\d)","*",s)
    if not re.fullmatch(r"[0-9a-z+*/().\s-]+",s):raise ValueError("unsupported expression")
    root=ast.parse(s,mode="eval").body
    if sum(1 for _ in ast.walk(root))>200:raise ValueError("expression complexity")
    def cv(n):
        if isinstance(n,ast.Constant) and type(n.value) in (int,float):
            literal=ast.get_source_segment(s,n)
            if literal is None or not re.fullmatch(r"(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)",literal):
                raise ValueError("numeric literal")
            return Poly.constant(vs,coeff(literal))
        if isinstance(n,ast.Name):return Poly.variable(vs,n.id)
        if isinstance(n,ast.UnaryOp):
            v=cv(n.operand)
            if isinstance(n.op,ast.UAdd):return v
            if isinstance(n.op,ast.USub):return v.scale(-1)
        if isinstance(n,ast.BinOp):
            a,b=cv(n.left),cv(n.right)
            if isinstance(n.op,ast.Add):return a.add(b)
            if isinstance(n.op,ast.Sub):return a.add(b,-1)
            if isinstance(n.op,ast.Mult):return a.mul(b)
            if isinstance(n.op,ast.Div):return a.scale(1/b.constant_value())
            if isinstance(n.op,ast.Pow):
                exponent=b.constant_value()
                if exponent.denominator!=1:raise ValueError("noninteger exponent")
                return a.power(int(exponent))
        raise ValueError("not a polynomial")
    return cv(root)

def number(s):
    if not re.fullmatch(NUM,s.strip()):raise ValueError("numeric contract")
    return coeff(s.strip())

def names(s):
    vs=tuple(x.strip() for x in s.split(","))
    if not 1<=len(vs)<=MAX_VARS or len(set(vs))!=len(vs) or any(not re.fullmatch(VAR,v) for v in vs):raise ValueError("variable list")
    return vs

def point(s,vs):
    s=s.strip()
    if s.startswith("(") and s.endswith(")"):
        parts=s[1:-1].split(",")
        if len(parts)!=len(vs):raise ValueError("point dimension")
        return dict(zip(vs,map(number,parts)))
    out={}
    for part in re.split(r",\s*|\s+and\s+",s):
        m=re.fullmatch(r"("+VAR+r")\s*=\s*("+NUM+r")",part.strip())
        if not m or m[1] in out or m[1] not in vs:raise ValueError("point assignment")
        out[m[1]]=number(m[2])
    if set(out)!=set(vs):raise ValueError("incomplete point")
    return out

def frac_sqrt(x):
    if x<0:raise ValueError("not real")
    a,b=isqrt(x.numerator),isqrt(x.denominator)
    if a*a!=x.numerator or b*b!=x.denominator:raise ValueError("irrational root")
    return F(a,b)

def roots_quadratic(p):
    if len(p.vars)!=1:raise ValueError("univariate")
    if not p.terms:raise ValueError("all real roots")
    n=p.degree()
    if n==0:return ()
    if n>2:raise ValueError("root degree")
    c=p.terms.get((0,),F(0));b=p.terms.get((1,),F(0))
    if n==1:return (-c/b,)
    a=p.terms[(2,)];disc=b*b-4*a*c
    if disc<0:return ()
    d=frac_sqrt(disc)
    return tuple(sorted(set(((-b-d)/(2*a),(-b+d)/(2*a)))))

def divisor_list(n):
    if not 1<=n<=10**7:raise ValueError("factor search bound")
    v=set()
    for i in range(1,isqrt(n)+1):
        if n%i==0:v.update((i,n//i))
    return sorted(v)

def rational_roots(p):
    if len(p.vars)!=1 or not p.terms:raise ValueError("univariate nonzero polynomial")
    if p.degree()==0:return ()
    result=set()
    while p.degree()>0 and not p.terms.get((0,),0):
        result.add(F(0));p=p.division(Poly.variable(p.vars,p.vars[0]))[0]
    if p.degree()==0:return tuple(sorted(result))
    denominator=reduce(lcm,(v.denominator for v in p.terms.values()),1)
    if denominator.bit_length()>256:raise ValueError("root denominator budget")
    ints=[int(v*denominator) for v in p.terms.values()]
    common=reduce(gcd,ints)
    c=abs(int(p.terms[(0,)]*denominator)//common);a=abs(int(p.lead()[1]*denominator)//common)
    top,bottom=divisor_list(c),divisor_list(a)
    if len(top)*len(bottom)>20000:raise ValueError("rational root search budget")
    for x in {F(n,d)*sign for n in top for d in bottom for sign in (-1,1)}:
        if not p.evaluate({p.vars[0]:x}).constant_value():result.add(x)
    return tuple(sorted(result))

def mult_at(p,x):
    if not p.terms:raise ValueError("zero polynomial multiplicity")
    v=p.vars[0];d=Poly.variable(p.vars,v).add(Poly.constant(p.vars,-x));n=0
    while p.degree()>0:
        q,r=p.division(d)
        if r.terms:break
        n+=1;p=q
    return n

def resultant(p,q):
    if len(p.vars)!=1 or not p.terms or not q.terms:raise ValueError("nonzero univariate")
    n,m=p.degree(),q.degree()
    if n+m>16:raise ValueError("resultant bound")
    a=[p.terms.get((i,),F(0)) for i in range(n,-1,-1)]
    b=[q.terms.get((i,),F(0)) for i in range(m,-1,-1)]
    mat=[[F(0)]* (n+m) for _ in range(n+m)]
    for i in range(m):mat[i][i:i+len(a)]=a
    for j in range(n):mat[m+j][j:j+len(b)]=b
    det=F(1)
    for k in range(n+m):
        i=next((i for i in range(k,n+m) if mat[i][k]),None)
        if i is None:return F(0)
        if i!=k:mat[k],mat[i]=mat[i],mat[k];det=-det
        v=mat[k][k];det=coeff(det*v)
        for i in range(k+1,n+m):
            a=mat[i][k]/v
            for j in range(k+1,n+m):mat[i][j]=coeff(mat[i][j]-a*mat[k][j])
            mat[i][k]=F(0)
    return det

def output(v):
    if isinstance(v,Poly):return v.text()
    if isinstance(v,(tuple,list)):return "["+", ".join(output(x) for x in v)+"]"
    if type(v) is bool:return "yes" if v else "no"
    return str(v)

def matching(c,v,vs,*,unordered=False):
    c=c.strip()
    if isinstance(v,Poly):
        # Antiderivative contracts explicitly request zero integration constant.
        return expression(c,vs)==v
    if type(v) is bool:return c.casefold() in (("yes","true") if v else ("no","false"))
    if isinstance(v,(tuple,list)):
        if not c or c[0] not in "[({" or c[-1] not in "])}":return False
        if not v:return not c[1:-1].strip()
        parts=c[1:-1].split(",")
        if unordered:
            return len(parts)==len(v) and sorted(map(number,parts))==sorted(v)
        return len(parts)==len(v) and all(matching(p,x,vs) for p,x in zip(parts,v))
    if type(v) is str:return c.casefold()==v.casefold()
    return number(c)==v

DECL=re.compile(r"(?:the )?polynomial ("+LABEL+r")\(("+VAR+r"(?:\s*,\s*"+VAR+r")*)\)\s*(?:=|is)\s*(.+)",re.I)
ASK=re.compile(r"(?:what (?:is|are)|is|find|calculate|compute|determine|evaluate)\s+(.+)",re.I)
def read(question):
    text=question.strip().rstrip("?.").casefold()
    pieces=re.split(r"\.(?=\s+[a-z])|;\s+|\n+",text)
    if not 2<=len(pieces)<=5:return None
    ask=ASK.fullmatch(pieces[-1].strip())
    if not ask:return None
    polynomials={};vs=None
    for part in pieces[:-1]:
        m=DECL.fullmatch(part.strip())
        if not m or m[1] in polynomials:return None
        v=names(m[2])
        if vs is None:vs=v
        if v!=vs:return None
        polynomials[m[1]]=expression(m[3],vs)
    return vs,polynomials,re.sub(r"^(?:the |a )","",ask[1].strip())

def choose_poly(ps,key):
    if key not in ps:raise ValueError("undeclared polynomial")
    return ps[key]

def query(vs,ps,q):
    # Result records are independent of candidate strings.
    LABEL_RE="("+LABEL+")"
    def p(k):return choose_poly(ps,k)
    def uni(k):
        if len(vs)!=1:raise ValueError("univariate required")
        return p(k)
    def ret(rule,obj):return rule,obj
    if m:=re.fullmatch(r"(?:value of )?"+LABEL_RE+r"(?: evaluated)? at (.+)",q):
        return ret("evaluation",p(m[1]).evaluate(point(m[2],vs)).constant_value())
    if m:=re.fullmatch(r"(total degree|degree|term count|number of (?:nonzero )?terms|constant term|leading coefficient|leading monomial|sum of coefficients|sum of absolute coefficients|coefficient norm squared|even part|odd part|homogeneous part of degree "+NAT+r") of "+LABEL_RE,q):
        op,n=m.groups();a=p(n)
        if op in ("degree","total degree"):
            if not a.terms:raise ValueError("zero degree undefined")
            return ret("total_degree",a.degree())
        if op in ("term count","number of terms","number of nonzero terms"):return ret("term_count",len(a.terms))
        if op=="constant term":return ret("constant_term",a.evaluate({v:F(0) for v in vs}).constant_value())
        if op=="leading coefficient":return ret("leading_coefficient",a.lead()[1])
        if op=="leading monomial":return ret("leading_monomial",Poly(vs,{a.lead()[0]:F(1)}))
        if op=="sum of coefficients":return ret("coefficient_sum",sum(a.terms.values(),F(0)))
        if op=="sum of absolute coefficients":return ret("coefficient_l1",sum(map(abs,a.terms.values()),F(0)))
        if op=="coefficient norm squared":return ret("coefficient_l2sq",sum((c*c for c in a.terms.values()),F(0)))
        if op.startswith("homogeneous"):return ret("homogeneous_part",a.homogeneous(int(op.split()[-1])))
        if op in ("even part","odd part"):
            if len(vs)!=1:raise ValueError("univariate parity")
            return ret(op.replace(" ","_"),Poly(vs,{e:c for e,c in a.terms.items() if e[0]%2==(op=="odd part")}))
    if m:=re.fullmatch(r"degree of "+LABEL_RE+r" (?:in|with respect to) ("+VAR+r")",q):
        a=p(m[1])
        if not a.terms:raise ValueError("zero degree undefined")
        return ret("partial_degree",a.degree(m[2]))
    if m:=re.fullmatch(r"coefficient of (.+) in "+LABEL_RE,q):
        mono=expression(m[1],vs)
        if len(mono.terms)!=1 or mono.lead()[1]!=1:raise ValueError("unit monomial required")
        return ret("coefficient",p(m[2]).terms.get(mono.lead()[0],F(0)))
    if m:=re.fullmatch(r"(sum|difference|product|quotient|remainder|monic greatest common divisor|gcd|resultant|composition) of "+LABEL_RE+r" and "+LABEL_RE,q):
        op,x,y=m.groups();a,b=p(x),p(y)
        if op=="sum":return ret("sum",a.add(b))
        if op=="difference":return ret("difference",a.add(b,-1))
        if op=="product":return ret("product",a.mul(b))
        if op=="quotient":return ret("quotient",a.division(b)[0])
        if op=="remainder":return ret("remainder",a.division(b)[1])
        if op in ("gcd","monic greatest common divisor"):return ret("gcd",a.gcd(b))
        if op=="resultant":return ret("resultant",resultant(a,b))
        if op=="composition":
            if len(vs)!=1:raise ValueError("univariate composition")
            return ret("composition",a.compose({vs[0]:b}))
    if m:=re.fullmatch(r"(?:power|square|cube) of "+LABEL_RE+r"(?: to (?:the )?power ("+NAT+r"))?",q):
        n=2 if q.startswith("square") else 3 if q.startswith("cube") else int(m[2]) if m[2] else None
        if n is None or m[2] and not q.startswith("power"):raise ValueError("power contract")
        return ret("power",p(m[1]).power(n))
    if m:=re.fullmatch(r"(?:partial )?(?:(first|second|third|fourth|"+NAT+r"(?:st|nd|rd|th)) )?derivative of "+LABEL_RE+r"(?: with respect to ("+VAR+r"))?(?: at (.+))?",q):
        order,name,v,x=m.groups()
        n={None:1,"first":1,"second":2,"third":3,"fourth":4}.get(order)
        if n is None:n=int(order[:-2])
        if v is None:
            if len(vs)!=1:raise ValueError("explicit derivative variable")
            v=vs[0]
        d=p(name).derivative(v,n)
        return ret("derivative_at" if x else "derivative",d.evaluate(point(x,vs)).constant_value() if x else d)
    if m:=re.fullmatch(r"mixed partial derivative of "+LABEL_RE+r" with respect to ([a-z](?:\s*,\s*[a-z]){1,7})(?: at (.+))?",q):
        name,order,x=m.groups();d=p(name)
        for v in order.split(","):d=d.derivative(v.strip())
        return ret("mixed_partial_at" if x else "mixed_partial",d.evaluate(point(x,vs)).constant_value() if x else d)
    if m:=re.fullmatch(r"(gradient|laplacian|hessian trace|directional derivative along \(.+\)) of "+LABEL_RE+r"(?: at (.+))?",q):
        op,n,x=m.groups();a=p(n)
        ds=[a.derivative(v) for v in vs]
        if op=="gradient":
            return ret("gradient_at" if x else "gradient",tuple(d.evaluate(point(x,vs)).constant_value() if x else d for d in ds))
        if op in ("laplacian","hessian trace"):
            value=reduce(lambda z,t:z.add(t),[a.derivative(v,2) for v in vs],Poly.constant(vs,0))
        else:
            vector=point(op[op.index("("):],vs)
            if sum(x*x for x in vector.values())!=1:raise ValueError("unit direction required")
            value=reduce(lambda z,t:z.add(t),[d.scale(vector[v]) for v,d in zip(vs,ds)],Poly.constant(vs,0))
        return ret("laplacian_at" if x and op in ("laplacian","hessian trace") else "laplacian" if op in ("laplacian","hessian trace") else "directional_at" if x else "directional",value.evaluate(point(x,vs)).constant_value() if x else value)
    if m:=re.fullmatch(r"(?:antiderivative|indefinite integral) of "+LABEL_RE+r"(?: with respect to ("+VAR+r"))? with zero integration constant",q):
        name,v=m.groups()
        if v is None:
            if len(vs)!=1:raise ValueError("integration variable")
            v=vs[0]
        return ret("antiderivative",p(name).antiderivative(v))
    if m:=re.fullmatch(r"definite integral of "+LABEL_RE+r"(?: with respect to ("+VAR+r"))? from ("+NUM+r") to ("+NUM+r")",q):
        name,v,a,b=m.groups()
        if v is None:
            if len(vs)!=1:raise ValueError("integration variable")
            v=vs[0]
        value=p(name).integral(v,number(a),number(b))
        return ret("definite_integral",value.constant_value() if len(vs)==1 else value)
    if m:=re.fullmatch(r"(tangent line|normal line|slope of tangent) to "+LABEL_RE+r" at ("+VAR+r")\s*=\s*("+NUM+r")",q):
        op,n,v,x=m.groups();a=uni(n);x=number(x);value=a.evaluate({v:x}).constant_value();slope=a.derivative(v).evaluate({v:x}).constant_value()
        if op=="slope of tangent":return ret("tangent_slope",slope)
        if op=="normal line":
            if not slope:raise ValueError("vertical normal not a polynomial")
            slope=-1/slope
        line=Poly.variable(vs,v).scale(slope).add(Poly.constant(vs,value-slope*x))
        return ret(op.replace(" ","_"),line)
    if m:=re.fullmatch(r"(?:taylor polynomial of order ("+NAT+r")|taylor coefficient of order ("+NAT+r")) of "+LABEL_RE+r" about ("+VAR+r")\s*=\s*("+NUM+r")",q):
        n,k,label,v,x=m.groups();a=uni(label);x=number(x);order=int(n or k)
        if not 0<=order<=MAX_DEGREE:raise ValueError("Taylor order")
        shifted=a.shift(v,x)
        if k is not None:return ret("taylor_coefficient",shifted.terms.get((order,),F(0)))
        truncated=Poly(vs,{e:c for e,c in shifted.terms.items() if e[0]<=order})
        return ret("taylor_polynomial",truncated.shift(v,-x))
    if m:=re.fullmatch(r"(real roots|rational roots|number of distinct rational roots|number of real roots|stationary x values|number of stationary points|square free part|monic form|discriminant) of "+LABEL_RE,q):
        op,n=m.groups();a=uni(n);v=vs[0]
        if op=="real roots":return ret("real_roots",roots_quadratic(a))
        if op=="rational roots":return ret("rational_roots",rational_roots(a))
        if op=="number of real roots":return ret("real_root_count",len(roots_quadratic(a)))
        if op=="number of distinct rational roots":return ret("rational_root_count",len(rational_roots(a)))
        if op.startswith("stationary") or op=="number of stationary points":
            roots=roots_quadratic(a.derivative(v))
            return ret("stationary_count" if op.startswith("number") else "stationary_x",len(roots) if op.startswith("number") else roots)
        if op=="monic form":return ret("monic",a.monic())
        if op=="square free part":return ret("square_free",a.division(a.gcd(a.derivative(v)))[0].monic())
        if op=="discriminant":
            if a.degree()<1:raise ValueError("constant discriminant")
            n=a.degree();return ret("discriminant",(-1)**(n*(n-1)//2)*resultant(a,a.derivative(v))/a.lead()[1])
    if m:=re.fullmatch(r"(?:multiplicity of root|root multiplicity at) ("+NUM+r") (?:in|of) "+LABEL_RE,q):
        return ret("root_multiplicity",mult_at(uni(m[2]),number(m[1])))
    if m:=re.fullmatch(r"(minimum value|maximum value|minimizer|maximizer|axis of symmetry|vertex x coordinate|vertex y coordinate) of "+LABEL_RE,q):
        op,n=m.groups();a=uni(n)
        if a.degree()!=2:raise ValueError("quadratic required")
        c=a.terms[(2,)];b=a.terms.get((1,),F(0));x=-b/(2*c);y=a.evaluate({vs[0]:x}).constant_value()
        if op.startswith("min") and c<=0 or op.startswith("max") and c>=0:raise ValueError("no finite extremum")
        return ret(op.replace(" ","_"),y if op.endswith("value") or op=="vertex y coordinate" else x)
    if m:=re.fullmatch(r"(?:is )?"+LABEL_RE+r" (?:an? )?(even polynomial|odd polynomial|homogeneous polynomial|constant polynomial|monic polynomial|zero polynomial|square free polynomial)",q):
        n,op=m.groups();a=p(n)
        if op=="even polynomial":v=len(vs)==1 and all(e[0]%2==0 for e in a.terms)
        elif op=="odd polynomial":v=len(vs)==1 and all(e[0]%2==1 for e in a.terms)
        elif op=="homogeneous polynomial":v=len({sum(e) for e in a.terms})<=1
        elif op=="constant polynomial":v=a.degree()<=0
        elif op=="monic polynomial":v=bool(a.terms) and a.lead()[1]==1
        elif op=="zero polynomial":v=not a.terms
        else:v=bool(a.terms) and len(vs)==1 and a.gcd(a.derivative(vs[0])).degree()==0
        return ret(op.replace(" ","_"),v)
    return None

def infer(question,choices,*,numeric_only=False):
    if not isinstance(question,str) or not 10<=len(question)<=3200 or not isinstance(choices,(tuple,list)) or not 2<=len(choices)<=26 or not all(isinstance(c,str) and 1<=len(c)<=600 for c in choices):
        return None
    if not re.match(r"^(?:the )?polynomial\s",question.strip(),re.I):return None
    try:
        data=read(question)
        if data is None:return None
        vs,ps,q=data;proof=query(vs,ps,q)
        if proof is None:return None
        rule,v=proof
        if numeric_only and (not isinstance(v,(F,int)) or type(v) is bool):return None
        matches=[]
        for i,c in enumerate(choices):
            try:
                if matching(c,v,vs,unordered=rule in ("real_roots","rational_roots","stationary_x")):matches.append(i)
            except (ArithmeticError,ValueError,TypeError,SyntaxError,IndexError,KeyError):continue
        if len(matches)!=1:return None
        witness="polynomials="+repr(tuple((k,p.text()) for k,p in sorted(ps.items())))+"; rule="+rule+"; derived="+output(v)
        return matches[0],"r46_polynomial_"+rule,witness,output(v)
    except (ArithmeticError,ValueError,TypeError,SyntaxError,IndexError,KeyError,RecursionError,re.error):
        return None
