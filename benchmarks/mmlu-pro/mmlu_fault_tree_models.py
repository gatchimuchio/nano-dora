# SPDX-License-Identifier: Apache-2.0
"""Exact independent-component reliability with reusable leaves and nested gates."""
from fractions import Fraction as F
from itertools import product
import re
from mmlu_extended_model_support import *

def predicate(raw,components):
    tokens=re.findall(r"[a-z][a-z0-9_]*|[()]",raw)
    if "".join(tokens)!="".join(raw.split()) or len(tokens)>160:raise ValueError("invalid gate expression")
    pos=0
    def primary(depth=0):
        nonlocal pos
        if depth>40 or pos>=len(tokens):raise ValueError("invalid token")
        t=tokens[pos];pos+=1
        if t=="not":return ("not",primary(depth+1))
        if t=="(":
            node=expr(depth+1)
            if pos>=len(tokens) or tokens[pos]!=")":raise ValueError("missing close")
            pos+=1;return node
        if t in components:return ("leaf",t)
        raise ValueError("unknown leaf")
    def chain(child,op,depth):
        nonlocal pos
        node=child(depth)
        while pos<len(tokens) and tokens[pos]==op:
            pos+=1;node=(op,node,child(depth))
        return node
    def conjunction(depth):return chain(primary,"and",depth)
    def expr(depth):return chain(conjunction,"or",depth)
    node=expr(0)
    if pos!=len(tokens):raise ValueError("trailing tokens")
    return node

def evaluate(t,v):
    if t[0]=="leaf":return v[t[1]]
    if t[0]=="not":return not evaluate(t[1],v)
    if t[0]=="and":return evaluate(t[1],v) and evaluate(t[2],v)
    if t[0]=="or":return evaluate(t[1],v) or evaluate(t[2],v)
    raise ValueError("gate")

def infer(question,choices):
    q=clean(question)
    try:
        if m:=re.fullmatch(rf"reliability model:\s*independent component success probabilities\s*=\s*\[([^\[\]]+)\]\s*;\s*system works iff\s*(.+)\s*[.;]\s*{ASK}(system reliability|system failure probability)",q):
            p={}
            for a in m[1].split(","):
                x=re.fullmatch(rf"\s*({ID})\s*=\s*({NUM})\s*(%)?\s*",a)
                if not x or x[1] in p or x[1] in ("and","or","not"):return None
                v=number(x[2])/(100 if x[3] else 1)
                if not 0<=v<=1:return None
                p[x[1]]=v
            if not 1<=len(p)<=12:return None
            ast=predicate(m[2],p);prob=F(0)
            for bits in product((False,True),repeat=len(p)):
                state=dict(zip(p,bits))
                if evaluate(ast,state):
                    mass=F(1)
                    for k,pv in p.items():mass*=pv if state[k] else 1-pv
                    prob+=mass
            if m[3]=="system failure probability":prob=1-prob
            return result("fault_tree_full_state","enumerate independent leaf states; repeated component identity uses the same state",prob,choices,"rate",approximate=True)
        if m:=re.fullmatch(rf"(?:a |the )?system consists of (\d{{1,3}}) identical independent components, each with (?:a )?(?:reliability|success probability) (?:of )?({NUM})\s*(%)?[.;]\s*(?:the )?system works if (?:at least )?(\d{{1,3}}) components work[.;]\s*{ASK}(system reliability|system failure probability)",q):
            from math import comb
            n=bounded_int(m[1],1,300);p=number(m[2])/(100 if m[3] else 1);k=bounded_int(m[4],1,n)
            if not 0<=p<=1:return None
            if "at least " not in q:return None
            v=sum(comb(n,j)*p**j*(1-p)**(n-j) for j in range(k,n+1))
            if m[5].endswith("failure probability"):v=1-v
            return result("fault_tree_k_out_of_n","sum binomial mass for all successful count states",v,choices,"rate",approximate=True)
    except (ValueError,TypeError,KeyError,ZeroDivisionError,OverflowError,RecursionError):return None
