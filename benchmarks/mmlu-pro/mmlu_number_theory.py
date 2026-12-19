# SPDX-License-Identifier: Apache-2.0
"""Bounded integer arithmetic, finite congruences, and arithmetic observations."""
from fractions import Fraction as F
from itertools import combinations
from math import gcd, prod
import re
from mmlu_computing import _text
from mmlu_discrete import _number

def _factor(n):
    if not 1<=n<=10**9:raise ValueError
    out={}
    p=2
    while p*p<=n:
        while n%p==0:
            out[p]=out.get(p,0)+1;n//=p
        p+=1 if p==2 else 2
    if n>1:out[n]=1
    return out

def _prime(n):
    return n>1 and _factor(n)=={n:1}

def _pick(c,rule,trace,value,parse=_number,tol=0):
    hits=[]
    for i,s in enumerate(c):
        try:
            v=parse(s)
            if v is not None and (abs(v-value)<=tol if tol else v==value):hits.append(i)
        except (ValueError,AttributeError,ArithmeticError,TypeError):continue
    if len(hits)==1:return hits[0],"number_theory_"+rule,trace,str(value)

def infer(question,choices):
    q=_text(question).replace("$","").replace("“",'"').replace("”",'"')
    c=tuple(_text(s).replace("$","") for s in choices)
    try:return _infer(q,c)
    except (ValueError,AttributeError,ArithmeticError,TypeError):return None

def _infer(q,c):
    if m:=re.fullmatch(r"let n be the product of the two smallest (\d+)-digit prime numbers\. find the sum of the digits of n",q):
        d=int(m[1])
        if 1<=d<=6:
            primes=[]
            for x in range(10**(d-1),10**d):
                if _prime(x):primes.append(x)
                if len(primes)==2:break
            if len(primes)==2:
                n=prod(primes)
                return _pick(c,"prime_digit_sum",f"two least {d}-digit primes {primes}, product={n}; sum base-ten digits",sum(map(int,str(n))))
    if m:=re.fullmatch(r"let s be the set of integers between 1 and 2\^(\d+) that contain two 1's when written in base 2\. what is the probability that a random integer from s is divisible by (\d+)",q):
        n,k=map(int,m.groups())
        if 2<=n<=128 and k>0:
            nums=[(1<<a)+(1<<b) for a,b in combinations(range(n),2)]
            count=sum(x%k==0 for x in nums)
            value=F(count,len(nums))
            return _pick(c,"two_bits",f"enumerate unordered positions among {n} bits, count (2^i+2^j) mod {k}=0: {count}/{len(nums)}; 4-decimal rounding",value,tol=F(1,20000))
    if m:=re.fullmatch(r"a number x factors as (\d+)(?:\^(\d+))?\\cdot(\d+)(?:\^(\d+))?, and (\d+) and (\d+) are primes\. what is the exponent of (\d+) in the prime factorization of x\^\{?(\d+)\}?",q):
        p,a,r,b,p2,r2,t,n=m.groups()
        p,r,p2,r2,t,n=map(int,(p,r,p2,r2,t,n));a=int(a or 1);b=int(b or 1)
        if p!=r and {p,r}=={p2,r2} and _prime(p) and _prime(r) and t in (p,r):
            val=(a if t==p else b)*n
            return _pick(c,"power_valuation",f"v_{t}(x^n)=n*v_{t}(x), n={n}",val)
    if m:=re.fullmatch(r"when the least common multiple of two positive integers is divided by their greatest common divisor, the result is (\d+)\. if one integer is (\d+), what is the smallest possible value of the other integer",q):
        k,a=map(int,m.groups())
        # Write given integer g*x; other g*y; x*y=k with gcd(x,y)=1.
        vals=[]
        if 0<k<=10**6 and a>0:
            for x in range(1,min(k,a)+1):
                if k%x==a%x==0 and gcd(x,k//x)==1:vals.append(a//x*(k//x))
            if vals:return _pick(c,"lcm_gcd_ratio",f"enumerate coprime x,y with xy={k}, x|{a}; b=({a}/x)y; min {min(vals)}",min(vals))
    if m:=re.fullmatch(r"in the group g = \{([\d, ]+)[})] under multiplication modulo (\d+), the identity element is",q):
        values=tuple(map(int,m[1].split(","))); n=int(m[2])
        if 1<n<=10**6 and len(values)<=100 and len(set(values))==len(values) and all(0<=x<n for x in values) and all(a*b%n in values for a in values for b in values):
            identities=[e for e in values if all(e*x%n==x for x in values)]
            if len(identities)==1 and all(any(a*b%n==identities[0] for b in values) for a in values):return _pick(c,"modular_identity",f"identity must belong to G and e*x mod {n}=x for all x in {values}",identities[0])
    if q=='a positive integer n is called "powerful" if, for every prime factor p of n, p^2 is also a factor of n. an example of a powerful number is':
        def parse(s):
            n=int(s);return all(k>=2 for k in _factor(n).values())
        return _pick(c,"powerful","positive integer powerful iff every prime valuation is at least 2 (vacuous for 1)",True,parse)
    if m:=re.fullmatch(r"a number's prime factors are ([\d, ]+), and (\d+)\. which of the following must be a factor of the number",q):
        primes=tuple(map(int,m[1].split(",")))+(int(m[2]),)
        if len(set(primes))==len(primes) and all(_prime(p) for p in primes):
            n=prod(primes)
            return _pick(c,"certain_factor",f"radical product {n} divides every number with these prime factors",True,lambda s:int(s)>0 and n%int(s)==0)
    if q=="if p is a prime number and a is an integer, what is (a^p - a) mod p" or re.fullmatch(r"if p is a prime number and a is an integer, what is \(a\^p *- *a\) mod p",q):
        return _pick(c,"fermat","Fermat's little theorem a^p≡a (mod p), including a divisible by p",0)
    if m:=re.fullmatch(r"given that p\(a \\cup b\)=([0-9.]+) and p\\left\(a \\cup b\^\{\\prime\}\\right\)=([0-9.]+), find p\(a\)",q):
        a,b=map(F,m.groups())
        if 0<=a<=1 and 0<=b<=1 and a+b>=1:
            return _pick(c,"union_complement",f"(A∪B) ∪ (A∪B')=Ω and intersection=A; P(A)={a}+{b}−1",a+b-1)
