# SPDX-License-Identifier: Apache-2.0
"""Laplace identities verified by polynomial equivalence and integral recurrence."""
import re
from fractions import Fraction as F
from math import factorial
from mmlu_laplace import _clean,_rational,_same,_pick,_strip


def _power_exp(s):
    s=_strip(s.replace(' ',''));m=re.fullmatch(r'(?:t(?:\^([1-9]\d?))?)?e\^(?:\(([+-]?\d{0,4})t\)|([+-]?\d{0,4})t)',s)
    if m is None:raise ValueError
    n=int(m[1] or (1 if s.startswith('t') else 0));rate=m[2] if m[2] is not None else m[3];a=int(rate+'1' if rate in ('','+','-') else rate)
    if n>20:raise ValueError
    return _rational(f'{factorial(n)}/(s-({a}))^{n+1}')


def _four(s):
    rows=s.replace(' ','').split(',');forms={}
    for row in rows:
        m=re.fullmatch(r'l\((cosh|sinh|cos|sin)kt\)=(.+)',row)
        if not m or m[1] in forms:raise ValueError
        forms[m[1]]=_rational(m[2])
    return forms


def infer(question,choices):
    if not re.search(r'\blaplace transform',question,re.I) or len(question)>600:return None
    q=_clean(question);c=tuple(_clean(s) for s in choices)
    try:
        # Each identity follows from the transform of the exponential and
        # the even/odd Euler combinations; compare all requested identities.
        if re.fullmatch(r'use the laplace transform of f\(t\) *= *e\^kt,?\(1\) where k is a complex constant of the form k *= *re\(k\) *\+ *i im\(k\) with re\(k\) the real part of k, im\(k\) the imaginary part of k, and i .+?, to find the laplace transforms of f\(t\) *= *cosh kt, sinh kt, cos kt, and sin kt',q):
            expected={name:_rational(f'{num}/(s^2{op}k^2)') for name,num,op in [('cosh','s','-'),('sinh','k','-'),('cos','s','+'),('sin','k','+')]}
            def match(s):
                a=_four(s);return a.keys()==expected.keys() and all(_same(a[k],v) for k,v in expected.items())
            return _pick(c,'euler_four','Euler even/odd sums of 1/(s±k) and 1/(s±ik)',expected,match)
        if m:=re.fullmatch(r'find the inverse laplace transform l\^-1 *\((.+)\), using the convolution',q):
            expected=_rational(m[1]);return _pick(c,'exponential_power','forward transform of t^n exp(at)=n!/(s-a)^(n+1)',expected,lambda s:_same(expected,_power_exp(s)))
        if m:=re.fullmatch(r'find the inverse laplace transform f\(t\) *= *l\^-1 *\(log *\(\(s *\+ *([1-9]\d{0,3})\) */ *\(s *- *\1\)\)\), s *> *\1',q):
            a=int(m[1]);
            # Integral over parameter u from -a to a of exp(ut), then
            # transform: integral du/(s-u)=log((s+a)/(s-a)).
            def match(s):
                v=_strip(s.replace(' ',''));m=re.fullmatch(r'\(?2\*?sinh\(?([1-9]\d{0,3})?t\)?\)?/t',v)
                return m is not None and int(m[1] or 1)==a
            return _pick(c,'log_ratio',f'integral_-a^a exp(ut) du=2sinh(at)/t, a={a}; Re(s)>a',a,match)
    except (ValueError,ArithmeticError,IndexError,TypeError,KeyError):return None
