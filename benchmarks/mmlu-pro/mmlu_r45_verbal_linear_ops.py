# SPDX-License-Identifier: Apache-2.0
"""Closed verbal affine constraints, exact elimination, identifiable projections.

No choice participates in premise parsing or equation solving. Every sentence
must match an explicit relation; comparison bases and ratio denominators are
checked, all units must agree, and incomplete conclusions abstain. A linear
projection can be proved even when independent variables remain free.
"""
from fractions import Fraction as F
from collections import defaultdict
from itertools import combinations
import re
from mmlu_r45_ops_common import answer, distinct_names, number, safe_infer, symbol
from mmlu_r45_matrix_ops import rref

NAME=r"[a-z][a-z0-9_]{0,23}"
N=r"[+-]?(?:\d{1,10}(?:\.\d{1,9})?|\.\d{1,9})(?:\s*/\s*[1-9]\d{0,11})?"
U=r"[a-z][a-z0-9_]{0,23}"
RESERVED=set('a an the is are has have equals equal to by and of sum difference average mean total number numbers quantity quantities value values amount amounts ratio product variable variables yes no none twice half thrice more less greater smaller fewer larger much times as percent percentage'.split())-{'a'}

def var(s):
    s=symbol(s)
    if s in RESERVED:raise ValueError('ambiguous variable name')
    return s

def names(s):
    return tuple(var(x) for x in distinct_names(s,limit=12))

def linear(*terms):
    z=defaultdict(F)
    for k,v in terms:z[k]+=F(v)
    return {k:x for k,x in z.items() if x}

def plus(a,b,scale=F(1)):
    return linear(*a.items(),*((k,v*scale) for k,v in b.items()))

def factor(s):return {'twice':F(2),'thrice':F(3),'half':F(1,2),'double':F(2),'triple':F(3)}[s] if s in ('twice','thrice','half','double','triple') else number(s)

def expr(s):
    s=s.strip()
    if re.fullmatch(N,s):return {},number(s)
    if re.fullmatch(NAME,s):return {var(s):F(1)},F(0)
    if z:=re.fullmatch(r'(?:the )?(sum|total|combined total|average|mean) (?:of )?(.+)',s):
        op,t=z.groups();ns=names(t);v=F(1,len(ns)) if op in ('average','mean') else F(1)
        if len(ns)<2:raise ValueError('plural expression')
        return linear(*((x,v) for x in ns)),F(0)
    if z:=re.fullmatch(r'('+N+r'|twice|thrice|half|double|triple)(?: times| of)?(?: as (?:much|large|old) as)? ('+NAME+r')',s):
        m,k=z.groups()
        if m not in ('twice','thrice','half','double','triple') and not any(x in s for x in (' times ',' of ',' as ')):raise ValueError('ambiguous multiplier')
        return {var(k):factor(m)},F(0)
    if z:=re.fullmatch(r'('+N+r')\s*(?:%| percent) of ('+NAME+r')',s):
        m,k=z.groups();return {var(k):number(m)/100},F(0)
    # A bounded sum/difference of separately recognized primitive or grouped
    # terms; ordinary prose "and" is handled only by explicit group grammar.
    for token,sign in ((' plus ',1),(' minus ',-1)):
        if token in s:
            head,tail=s.rsplit(token,1);a,x=expr(head);b,y=expr(tail)
            return plus(a,b,F(sign)),x+sign*y
    raise ValueError('unparsed verbal affine expression')

class Problem:
    def __init__(self):
        self.declared=None;self.domain='rational';self.unit=None;self.unit_marks=[]
        self.variables=set();self.rows=[];self.guards=[];self.tags=[]
    def equation(self,left,right,tag):
        a,x=left;b,y=right
        self.variables.update(a);self.variables.update(b)
        self.rows.append((plus(a,b,F(-1)),y-x));self.tags.append(tag)
    def rhs(self,s):
        if z:=re.fullmatch(r'('+N+r')(?: ('+U+r'))?',s):
            v,u=z.groups();self.unit_marks.append(u);return {},number(v)
        return expr(s)
    def read(self,s):
        if z:=re.fullmatch(r'(?:the )?(?:complete )?(numbers|quantities|variables|amounts|people) (?:are|are named|are denoted by) (.+)',s):
            if self.declared is not None:raise ValueError('duplicate scope')
            self.declared=set(names(z[2]));return
        if z:=re.fullmatch(r'all (?:numbers|quantities|variables|amounts|values) are (rational|real|nonnegative|positive|integers|nonnegative integers|positive integers)(?: numbers)?',s):
            if self.domain!='rational':raise ValueError('multiple domains')
            self.domain=z[1];return
        if z:=re.fullmatch(r'all (?:amounts|quantities|values) are (?:measured )?in ('+U+r')',s):
            if self.unit is not None:raise ValueError('duplicate unit')
            self.unit=z[1];return
        if z:=re.fullmatch(r'(?:the )?ratio of ('+NAME+r') to ('+NAME+r') (?:is|equals) ('+N+r')\s*:\s*('+N+r')',s):
            a,b,m,n=z.groups();a,b=var(a),var(b);m,n=number(m),number(n)
            if n==0:raise ValueError('undefined ratio')
            self.equation(({a:n},F(0)),({b:m},F(0)),'ratio');self.guards.append((b,'nonzero'));return
        if z:=re.fullmatch(r'('+NAME+r') (?:is|has) ('+N+r')\s*(?:%| percent) (greater|more|larger|higher|smaller|less|lower|fewer) than ('+NAME+r')',s):
            a,m,op,b=z.groups();a,b=var(a),var(b);p=number(m)/100
            if p<0:raise ValueError('negative comparison')
            sign=1 if op in ('greater','more','larger','higher') else -1
            self.equation(({a:F(1)},F(0)),({b:1+sign*p},F(0)),'relative_comparison');self.guards.append((b,'positive'));return
        if z:=re.fullmatch(r'('+NAME+r') (?:is|has) ('+N+r')(?: ('+U+r'))? (more|greater|larger|higher|less|smaller|lower|fewer) than (.+)',s):
            a,m,u,op,b=z.groups();a=var(a);m=number(m)
            if m<0:raise ValueError('negative comparison')
            x,y=expr(b);sg=1 if op in ('more','greater','larger','higher') else -1
            self.unit_marks.append(u);self.equation(({a:F(1)},F(0)),(x,y+sg*m),'absolute_comparison');return
        if z:=re.fullmatch(r'('+NAME+r') (exceeds|is greater than|is less than) ('+NAME+r') by ('+N+r')(?: ('+U+r'))?',s):
            a,op,b,m,u=z.groups();a,b=var(a),var(b);m=number(m)
            if m<0:raise ValueError('negative comparison')
            self.unit_marks.append(u);self.equation(({a:F(1)},F(0)),({b:F(1)},m*(-1 if op=='is less than' else 1)),'stated_difference');return
        if z:=re.fullmatch(r'('+NAME+r') and ('+NAME+r') (?:are equal|have equal amounts|have the same amount)',s):
            a,b=map(var,z.groups());self.equation(({a:F(1)},F(0)),({b:F(1)},F(0)),'equality');return
        if z:=re.fullmatch(r'(.+) together (?:have|has|total|sum to) (.+)',s):
            group,t=z.groups();ns=names(group)
            if len(ns)<2:raise ValueError('combination needs two quantities')
            self.equation((linear(*((x,F(1)) for x in ns)),F(0)),self.rhs(t),'combined_sum');return
        if z:=re.fullmatch(r'(.+) (?:is equal to|equals|is|are|has|have) (.+)',s):
            l,r=z.groups();a=expr(l);b=self.rhs(r)
            if not a[0] and not b[0]:raise ValueError('no unknown')
            self.equation(a,b,'affine_equality');return
        raise ValueError('unparsed premise')
    def reduce(self):
        if not self.rows or not 1<=len(self.variables)<=12 or len(self.rows)>40:raise ValueError('bounded equations')
        # Bare noun copulas are not evidence of quantitative identity. Without
        # a quantity declaration, require an actual numerical anchor or scale.
        if self.declared is None and self.unit is None and not self.unit_marks and not self.guards and not any(v or any(abs(c)!=1 for c in a.values()) for a,v in self.rows):
            raise ValueError('no quantitative context')
        if self.declared is not None:
            if not self.variables<=self.declared:raise ValueError('unknown named quantity')
            self.variables=self.declared
        units={u for u in self.unit_marks if u is not None}
        if self.unit is not None:units.add(self.unit)
        if len(units)>1 or self.unit is None and units and None in self.unit_marks:raise ValueError('incompatible or unstated units')
        self.names=tuple(sorted(self.variables));n=len(self.names)
        mat=tuple(tuple(a.get(x,F(0)) for x in self.names)+(v,) for a,v in self.rows)
        self.mat,self.piv=rref(mat,n)
        # Premise order is irrelevant; exact RREF must agree in nonzero rows.
        back,p2=rref(mat[::-1],n)
        normal=lambda a:tuple(r for r in a if any(r))
        if self.piv!=p2 or normal(back)!=normal(self.mat):raise ValueError('order-sensitive elimination')
        if any(not any(r[:n]) and r[-1] for r in self.mat):raise ValueError('inconsistent premises')
        vals={k:self.value({k:F(1)},allow_unknown=True) for k in self.names}
        # A domain restriction is not an equation. Do not infer from inequality
        # feasibility; require explicit full solution if nontrivial domain.
        if self.domain not in ('rational','real'):
            if any(v is None for v in vals.values()):raise ValueError('domain feasibility not proved')
            if 'integers' in self.domain and any(v.denominator!=1 for v in vals.values()):raise ValueError('noninteger')
            if self.domain.startswith('nonnegative') and any(v<0 for v in vals.values()):raise ValueError('negative')
            if self.domain.startswith('positive') and any(v<=0 for v in vals.values()):raise ValueError('nonpositive')
        for k,guard in self.guards:
            v=vals[k]
            if v is None or (v==0 if guard=='nonzero' else v<=0):raise ValueError('comparison base not established')
        if all(v is not None for v in vals.values()):
            if any(sum(c*vals[k] for k,c in a.items())!=b for a,b in self.rows):raise ValueError('failed substitution')
        return vals
    def value(self,a,c=F(0),allow_unknown=False):
        if not set(a)<=self.variables:raise ValueError('unknown quantity')
        q=[a.get(k,F(0)) for k in self.names]
        for i,j in enumerate(self.piv):
            m=q[j];c+=m*self.mat[i][-1]
            q=[x-m*y for x,y in zip(q,self.mat[i][:-1])]
        if any(q):
            if allow_unknown:return None
            raise ValueError('not identifiable')
        return c
    def eval(self,e):return self.value(*expr(e))

def solve(parts,q):
    p=Problem()
    for s in parts:p.read(s)
    vals=p.reduce();known=lambda k:p.eval(var(k));n=len(p.names)
    trace=f'closed verbal affine premises={p.tags}; variables={p.names}; exact rows={p.mat}; rank={len(p.piv)}'
    def ret(rule,v,kind='number'):return answer('verbal_'+rule,v,kind,trace)
    if z:=re.fullmatch(r'how (?:much|many) does ('+NAME+r') have',q):return ret('quantity',known(z[1]))
    if z:=re.fullmatch(r'(?:is|does) ('+NAME+r') (?:equal|equal to|more than|greater than|less than|have more than|have less than) ('+NAME+r')',q):
        a,b=z.groups();delta=p.value(linear((var(a),1),(var(b),-1)))
        op='equal' if 'equal' in q else 'less' if 'less' in q else 'greater'
        return ret('comparison_'+op,delta==0 if op=='equal' else delta<0 if op=='less' else delta>0,'bool')
    if z:=re.fullmatch(r'how much (more|less) does ('+NAME+r') have than ('+NAME+r')',q):
        op,a,b=z.groups();v=p.value(linear((var(a),1),(var(b),-1)))*(1 if op=='more' else -1)
        if v<0:return None
        return ret('comparison_amount_'+op,v)
    if z:=re.fullmatch(r'by what percentage is ('+NAME+r') (greater|more|larger|higher|less|smaller|lower) than ('+NAME+r')',q):
        a,op,b=z.groups();x,y=known(a),known(b)
        if y<=0:return None
        v=(x-y)/y*100*(1 if op in ('greater','more','larger','higher') else -1)
        if v<0:return None
        return ret('relative_change',v,'percentage')
    if z:=re.fullmatch(r'what percentage of ('+NAME+r') (?:is|equals) ('+NAME+r')',q):
        b,a=z.groups();return ret('percentage_of',100*known(a)/known(b),'percentage')
    if z:=re.fullmatch(r'(?:which|who) (?:has|is) (?:the )?(greatest|largest|highest|maximum|least|smallest|lowest|minimum)(?: (?:value|amount|quantity|number))?',q):
        if any(v is None for v in vals.values()):return None
        maximum=z[1] in ('greatest','largest','highest','maximum');v=(max if maximum else min)(vals.values());hits=[k for k,x in vals.items() if x==v]
        if len(hits)!=1:return None
        return ret('argmax' if maximum else 'argmin',hits[0],'symbol')
    query=re.sub(r'^(?:what (?:is|are) (?:the )?|find (?:the )?|calculate (?:the )?)','',q)
    if query in ('number of independent equations','rank of the equations','number of free variables','number of quantities','number of determined quantities','number of undetermined quantities'):
        d={'number of independent equations':len(p.piv),'rank of the equations':len(p.piv),'number of free variables':n-len(p.piv),'number of quantities':n,'number of determined quantities':sum(v is not None for v in vals.values()),'number of undetermined quantities':sum(v is None for v in vals.values())}
        return ret(query.replace(' ','_'),d[query])
    if query in ('solution type','is the solution unique','are all quantities determined'):
        v=len(p.piv)==n
        return ret('unique_solution',v,'bool') if query!='solution type' else ret('solution_type','unique solution' if v else 'infinitely many solutions','text')
    if z:=re.fullmatch(r'(?:value|amount|quantity) of ('+NAME+r')',query):return ret('quantity',known(z[1]))
    if z:=re.fullmatch(r'ratio of ('+NAME+r') to ('+NAME+r')',query):
        a,b=z.groups();return ret('ratio',known(a)/known(b),'ratio')
    if z:=re.fullmatch(r'(?:absolute )?difference between ('+NAME+r') and ('+NAME+r')',query):
        a,b=z.groups();return ret('absolute_difference',abs(p.value(linear((var(a),1),(var(b),-1)))))
    if z:=re.fullmatch(r'(sum of absolute values|sum of squares|sum|total|average|mean|product|maximum|minimum|range|median|sample variance|population variance|ascending order|descending order|values in order)(?: of) (.+)',query):
        op,group=z.groups();ns=p.names if group in ('all quantities','all numbers','all variables','all amounts') else names(group)
        if not set(ns)<=p.variables:return None
        if op in ('sum','total','average','mean'):
            v=p.value(linear(*((k,F(1)) for k in ns)))
            if op in ('average','mean'):v/=len(ns)
            return ret('mean' if op in ('average','mean') else 'sum',v)
        a=tuple(known(k) for k in ns);x=tuple(sorted(a));m=sum(a)/len(a)
        if op in ('ascending order','descending order'):
            if len(set(a))!=len(a):return None
            return ret(op.replace(' ','_'),tuple(sorted(ns,key=lambda k:vals[k],reverse=op=='descending order')),'symbols')
        if op=='values in order':return ret('ordered_values',a,'numeric_list')
        from math import prod
        if op=='sample variance' and len(a)<2:return None
        v={'product':lambda:prod(a),'maximum':lambda:max(a),'minimum':lambda:min(a),'range':lambda:max(a)-min(a),'median':lambda:(x[(len(x)-1)//2]+x[len(x)//2])/2,'sample variance':lambda:sum((v-m)**2 for v in a)/(len(a)-1),'population variance':lambda:sum((v-m)**2 for v in a)/len(a),'sum of squares':lambda:sum(v*v for v in a),'sum of absolute values':lambda:sum(abs(v) for v in a)}[op]()
        return ret(op.replace(' ','_'),v)
    # Exact affine projection, including differences and verbal weighted sums.
    a,c=expr(query)
    return ret('affine_projection',p.value(a,c))

def infer(question,choices,*,numeric_only=False):return safe_infer(solve,question,choices,numeric_only=numeric_only)
