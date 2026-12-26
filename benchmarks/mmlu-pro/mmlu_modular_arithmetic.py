# SPDX-License-Identifier: Apache-2.0
"""Exact modular inverse, CRT, congruences and unit-group order."""
from math import gcd
import re
from mmlu_extended_model_support import *

def phi(n):
    rem=n;p=2;v=n
    while p*p<=rem:
        if rem%p==0:
            v-=v//p
            while rem%p==0:rem//=p
        p+=1 if p==2 else 2
    if rem>1:v-=v//rem
    return v

def combine(a,m,b,n):
    g=gcd(m,n)
    if (b-a)%g:return None
    n1=n//g
    k=0 if n1==1 else ((b-a)//g*pow(m//g,-1,n1))%n1
    size=m*n1
    return (a+m*k)%size,size

def infer(question,choices):
    q=clean(question)
    try:
        if m:=re.fullmatch(rf"{ASK}(?:least nonnegative )?(?:multiplicative|modular) inverse of (\d{{1,10}}) (?:modulo|mod) (\d{{1,10}})",q):
            a,n=map(int,m.groups())
            if not 2<=n<=10**9 or gcd(a,n)!=1:return None
            return result("modular_inverse","Bezout identity and unique residue in [0,n)",pow(a,-1,n),choices)
        if m:=re.fullmatch(rf"{ASK}(?:least nonnegative residue of )?(\d{{1,10}})\s*\^\s*(\d{{1,10}})\s*(?:modulo|mod)\s*(\d{{1,10}})",q):
            a,k,n=map(int,m.groups())
            if not 2<=n<=10**9:return None
            return result("modular_exponentiation","binary exponentiation with modular reduction at every product",pow(a,k,n),choices)
        if m:=re.fullmatch(rf"{ASK}(?:euler'?s totient of |(?:phi|φ)\s*\()(\d{{1,10}})\)?",q):
            n=bounded_int(m[1],1,10**9)
            return result("modular_totient","prime factorization and n*product(1-1/p)",phi(n),choices)
        if m:=re.fullmatch(rf"{ASK}(?:multiplicative )?order of (\d{{1,10}}) (?:modulo|mod) (\d{{1,10}})",q):
            a,n=map(int,m.groups())
            if not 2<=n<=10**9 or gcd(a,n)!=1:return None
            k=phi(n);i=2;rest=k;ps=[]
            while i*i<=rest:
                if rest%i==0:
                    ps.append(i)
                    while rest%i==0:rest//=i
                i+=1 if i==2 else 2
            if rest>1:ps.append(rest)
            for p in ps:
                while k%p==0 and pow(a,k//p,n)==1:k//=p
            return result("modular_unit_order","reduce Euler's exponent by each removable prime factor",k,choices)
        if m:=re.fullmatch(rf"(?:(?:solve|{ASK}least nonnegative solution of) )?chinese remainder theorem\s*:\s*(.+)\s*[.;]\s*{ASK}(least nonnegative solution|combined modulus)",q):
            a,n=0,1
            for part in m[1].split(";"):
                t=re.fullmatch(r"\s*x\s*(?:≡|=)\s*([+-]?\d{1,10})\s*\(?\s*mod(?:ulo)?\s+(\d{1,10})\s*\)?\s*",part)
                if not t:return None
                b,k=map(int,t.groups())
                if not 2<=k<=10**9:return None
                z=combine(a,n,b,k)
                if z is None:return None
                a,n=z
                if n>10**18:return None
            return result("modular_crt","merge congruences via gcd compatibility and modular inverse",a if m[2].startswith("least") else n,choices)
        if m:=re.fullmatch(rf"linear congruence\s*:\s*(\d{{1,10}})\s*x\s*(?:=|≡)\s*([+-]?\d{{1,10}})\s*\(?\s*mod(?:ulo)?\s+(\d{{1,10}})\s*\)?\s*[.;]\s*{ASK}(number of incongruent solutions|least nonnegative solution)",q):
            a,b,n=map(int,m.groups()[:3])
            if not 2<=n<=10**9:return None
            g=gcd(a,n);v=0
            if m[4].startswith("number"):v=g if b%g==0 else 0
            elif b%g:return None
            elif n//g>1:v=(b//g*pow(a//g,-1,n//g))%(n//g)
            return result("modular_linear_congruence","divide coefficients and modulus by gcd if compatible",v,choices)
    except (ValueError,TypeError,ZeroDivisionError,OverflowError):return None
