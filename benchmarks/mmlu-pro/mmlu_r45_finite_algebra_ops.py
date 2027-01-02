# SPDX-License-Identifier: Apache-2.0
"""Explicit finite binary-operation tables, algebraic axioms and group actions.

All entries and the underlying set are provided; no assumption of a known
named abstract structure, associativity, commutativity or inverses is made.
"""
from functools import cached_property
from itertools import product,combinations
import re
from mmlu_r45_ops_common import answer,distinct_names,safe_infer,symbol
V=r"([a-z][a-z0-9_]{0,23})"

class Algebra:
    def __init__(self,S,T,sets):
        self.S=frozenset(S);self.T=T;self.sets=sets
        if set(T)!=set(product(S,S)) or any(x not in self.S for x in T.values()):raise ValueError("non-total operation table")
        if any(not A<=self.S for A in sets.values()):raise ValueError("subset outside carrier")
        self.trace=f"complete binary operation table on {sorted(S)}; entries={sorted(T.items())}; subsets={[(k,sorted(v)) for k,v in sorted(sets.items())]}"
    def op(self,a,b):return self.T[a,b]
    @cached_property
    def left_id(self):return frozenset(e for e in self.S if all(self.op(e,a)==a for a in self.S))
    @cached_property
    def right_id(self):return frozenset(e for e in self.S if all(self.op(a,e)==a for a in self.S))
    @cached_property
    def identities(self):return self.left_id & self.right_id
    def identity(self):
        if len(self.identities)!=1:raise ValueError("no two-sided identity")
        return next(iter(self.identities))
    @cached_property
    def associative(self):return all(self.op(self.op(a,b),c)==self.op(a,self.op(b,c)) for a,b,c in product(self.S,repeat=3))
    @cached_property
    def commutative(self):return all(self.op(a,b)==self.op(b,a) for a,b in product(self.S,repeat=2))
    @cached_property
    def left_cancellative(self):return all(len({self.op(a,b) for b in self.S})==len(self.S) for a in self.S)
    @cached_property
    def right_cancellative(self):return all(len({self.op(b,a) for b in self.S})==len(self.S) for a in self.S)
    @cached_property
    def idem(self):return frozenset(x for x in self.S if self.op(x,x)==x)
    @cached_property
    def zeros(self):return frozenset(z for z in self.S if all(self.op(z,x)==z and self.op(x,z)==z for x in self.S))
    def inverses(self,x):
        if x not in self.S:raise ValueError("unknown element")
        e=self.identity()
        return frozenset(y for y in self.S if self.op(x,y)==e and self.op(y,x)==e)
    @cached_property
    def units(self):
        if not self.associative or not self.identities:raise ValueError("monoid required")
        return frozenset(x for x in self.S if self.inverses(x))
    @cached_property
    def group(self):return self.associative and bool(self.identities) and self.units==self.S
    def inverse(self,a):
        A=self.inverses(a)
        if len(A)!=1:raise ValueError("non-unique inverse")
        return next(iter(A))
    def require_group(self):
        if not self.group:raise ValueError("group axioms required")
    def pow(self,x,n):
        if x not in self.S or not self.associative or not 0<=n<=10000:raise ValueError("bounded associative powers required")
        if n==0:return self.identity()
        y=x
        while n>1:y=self.op(y,x);n-=1
        return y
    def order(self,x):
        self.require_group();e=self.identity();y=e
        for i in range(1,len(self.S)+1):
            y=self.op(y,x)
            if y==e:return i
        raise ValueError("finite order inconsistent")
    def generated(self,A):
        self.require_group()
        if not A<=self.S:raise ValueError("outside carrier")
        A=set(A)|{self.identity()}
        while True:
            B=A|{self.op(x,y) for x,y in product(A,repeat=2)}
            if A==B:return frozenset(B)
            A=B
    def subgroup(self,A):
        self.require_group()
        return bool(A) and self.identity() in A and all(self.op(x,y) in A for x,y in product(A,repeat=2)) and all(self.inverse(x) in A for x in A)
    def normal(self,A):
        self.require_group()
        return self.subgroup(A) and all(self.op(self.op(g,x),self.inverse(g)) in A for g,x in product(self.S,A))
    def center(self):
        self.require_group();return frozenset(x for x in self.S if all(self.op(x,y)==self.op(y,x) for y in self.S))
    def conj(self,x):
        self.require_group();return frozenset(self.op(self.op(g,x),self.inverse(g)) for g in self.S)
    def left_coset(self,a,H):
        self.require_group()
        if not self.subgroup(H):raise ValueError("subgroup required")
        return frozenset(self.op(a,h) for h in H)
    def right_coset(self,H,a):
        self.require_group()
        if not self.subgroup(H):raise ValueError("subgroup required")
        return frozenset(self.op(h,a) for h in H)
    def subgroups(self):
        self.require_group()
        if len(self.S)>12:raise ValueError("subgroup enumeration bound")
        e=self.identity();others=self.S-{e}
        return sum(self.subgroup(frozenset(A)|{e}) for n in range(len(others)+1) for A in combinations(others,n))

def parse(parts):
    z=re.fullmatch(r"(?:a|the) complete binary operation table is defined on (?:the set )?(.+)",parts[0])
    if not z:return None
    S=distinct_names(z[1],limit=16)
    if len(parts)<2:return None
    p=re.fullmatch(r"(?:the )?(?:complete )?operation entries are:? (.+)",parts[1])
    if not p:return None
    pat=r"\(([a-z][a-z0-9_]{0,23})\s*,\s*([a-z][a-z0-9_]{0,23})\s*,\s*([a-z][a-z0-9_]{0,23})\)"
    if not re.fullmatch(pat+r"(?:\s*,\s*"+pat+r")*",p[1]):return None
    T={}
    for a,b,x in re.findall(pat,p[1]):
        if (a,b) in T:return None
        T[a,b]=x
    sets={}
    for s in parts[2:]:
        m=re.fullmatch(r"subset "+V+r" (?:is|=) (.+)",s)
        if not m or m[1] in sets:return None
        sets[m[1]]=frozenset(distinct_names(m[2],empty=True,limit=16))
    return Algebra(S,T,sets)

def solve(parts,q):
    a=parse(parts)
    if a is None:return None
    def ret(rule,v,kind="number"):return answer("algebra_"+rule,v,kind,a.trace)
    query=re.sub(r"^(?:what is the |what are the |what is |calculate the |find the )","",q)
    common={
      "number of elements":lambda:len(a.S),"number of idempotent elements":lambda:len(a.idem),
      "number of left identities":lambda:len(a.left_id),"number of right identities":lambda:len(a.right_id),
      "number of two sided identities":lambda:len(a.identities),"number of absorbing elements":lambda:len(a.zeros),
      "number of units":lambda:len(a.units),
      "number of ordered pairs violating commutativity":lambda:sum(a.op(x,y)!=a.op(y,x) for x,y in product(a.S,repeat=2)),
      "number of ordered triples violating associativity":lambda:sum(a.op(a.op(x,y),z)!=a.op(x,a.op(y,z)) for x,y,z in product(a.S,repeat=3)),
      "number of subgroups":a.subgroups,"order of the group":lambda:(a.require_group(),len(a.S))[1],
      "center size":lambda:len(a.center())}
    if query in common:return ret(query.replace(" ","_"),common[query]())
    sets={"left identities":lambda:a.left_id,"right identities":lambda:a.right_id,
          "two sided identities":lambda:a.identities,"absorbing elements":lambda:a.zeros,
          "idempotent elements":lambda:a.idem,"units":lambda:a.units,"center":a.center}
    if query in sets:return ret(query.replace(" ","_"),sets[query](),"set")
    if query in ("two sided identity","identity element"):return ret("identity",a.identity(),"symbol")
    checks={"is the operation associative":lambda:a.associative,
      "is the operation commutative":lambda:a.commutative,
      "is the operation left cancellative":lambda:a.left_cancellative,
      "is the operation right cancellative":lambda:a.right_cancellative,
      "is the operation idempotent":lambda:a.idem==a.S,
      "does the operation have an absorbing element":lambda:bool(a.zeros),
      "does the operation have a two sided identity":lambda:bool(a.identities),
      "is the algebra a semigroup":lambda:a.associative,
      "is the algebra a monoid":lambda:a.associative and bool(a.identities),
      "is the algebra a group":lambda:a.group,
      "is the algebra an abelian group":lambda:a.group and a.commutative,
      "is the algebra a quasigroup":lambda:a.left_cancellative and a.right_cancellative,
      "is the algebra a loop":lambda:a.left_cancellative and a.right_cancellative and bool(a.identities),
      "is the group cyclic":lambda:a.group and any(a.order(x)==len(a.S) for x in a.S)}
    if q in checks:return ret(q.replace(" ","_"),bool(checks[q]()),"bool")
    if z:=re.fullmatch(r"operation result of "+V+" and "+V,query):
        return ret("operation_result",a.op(z[1],z[2]),"symbol")
    if z:=re.fullmatch(r"is "+V+" idempotent",q):
        if z[1] not in a.S:return None
        return ret("idempotent_membership",z[1] in a.idem,"bool")
    if z:=re.fullmatch(r"do "+V+" and "+V+" commute",q):
        return ret("commutation",a.op(z[1],z[2])==a.op(z[2],z[1]),"bool")
    if z:=re.fullmatch(r"(two sided inverses|number of two sided inverses|inverse) of "+V,query):
        op,x=z.groups();S=a.inverses(x)
        if op=="inverse":
            if len(S)!=1:return None
            return ret("unique_inverse",next(iter(S)),"symbol")
        return ret("inverse_count" if op.startswith("number") else "inverses",len(S) if op.startswith("number") else S,"number" if op.startswith("number") else "set")
    if z:=re.fullmatch(r"power (\d{1,5}) of "+V,query):
        return ret("power",a.pow(z[2],int(z[1])),"symbol")
    if z:=re.fullmatch(r"order of element "+V,query):
        return ret("element_order",a.order(z[1]))
    if z:=re.fullmatch(r"(subgroup generated by|size of the subgroup generated by) (?:element )?"+V,query):
        op,x=z.groups();S=a.generated({x})
        return ret("generated_size" if op.startswith("size") else "generated_subgroup",len(S) if op.startswith("size") else S,"number" if op.startswith("size") else "set")
    if z:=re.fullmatch(r"(subgroup generated by|size of the subgroup generated by) subset "+V,query):
        op,x=z.groups();S=a.generated(a.sets[x])
        return ret("generated_subset_size" if op.startswith("size") else "generated_subset_subgroup",len(S) if op.startswith("size") else S,"number" if op.startswith("size") else "set")
    if z:=re.fullmatch(r"is subset "+V+" a (subgroup|normal subgroup)",q):
        x,op=z.groups();H=a.sets[x]
        return ret(op.replace(" ","_"),a.subgroup(H) if op=="subgroup" else a.normal(H),"bool")
    if z:=re.fullmatch(r"index of subgroup "+V,query):
        H=a.sets[z[1]]
        if not a.subgroup(H):return None
        return ret("subgroup_index",len(a.S)//len(H))
    if z:=re.fullmatch(r"left coset of subgroup "+V+" by "+V,query):
        return ret("left_coset",a.left_coset(z[2],a.sets[z[1]]),"set")
    if z:=re.fullmatch(r"right coset of subgroup "+V+" by "+V,query):
        return ret("right_coset",a.right_coset(a.sets[z[1]],z[2]),"set")
    if z:=re.fullmatch(r"(centralizer|centralizer size|conjugacy class|conjugacy class size) of "+V,query):
        op,x=z.groups()
        a.require_group()
        S=frozenset(g for g in a.S if a.op(x,g)==a.op(g,x)) if op.startswith("centralizer") else a.conj(x)
        return ret(op.replace(" ","_"),len(S) if op.endswith("size") else S,"number" if op.endswith("size") else "set")
    return None

def infer(question,choices,*,numeric_only=False):return safe_infer(solve,question,choices,numeric_only=numeric_only)
