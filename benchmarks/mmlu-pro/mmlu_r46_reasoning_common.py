# SPDX-License-Identifier: Apache-2.0
"""R46 exact proof boundary, reusing the existing R45 primitive decoders."""
from mmlu_r45_ops_common import (answer, bind, distinct_names, integer, intlist,
                                  norm, number, numbers, number_matrix, split, symbol)
import re
from fractions import Fraction as F

V=r"[a-z][a-z0-9_]{0,23}"
N=r"[+-]?(?:\d{1,10}(?:\.\d{1,9})?|\.\d{1,9})(?:\s*/\s*[1-9]\d{0,11})?"

def safe_infer(reader,question,choices,*,numeric_only=False):
    try:
        p,q=split(question);proof=reader(p,q)
        a=bind(proof,choices,numeric_only=numeric_only)
        if a is None:return None
        b=bind(proof,tuple(reversed(choices)),numeric_only=numeric_only)
        if b!=(len(choices)-1-a[0],*a[1:]):return None
        # R45 primitive binding keeps its identifier convention; only the new
        # independently supplied operation identifier is changed to R46.
        return (a[0],'r46_'+a[1].removeprefix('r45_'),a[2],a[3])
    except (ValueError,ArithmeticError,TypeError,IndexError,KeyError,RecursionError,StopIteration,re.error):return None

def query_body(q):return re.sub(r'^(?:what (?:is|are) (?:the )?|find (?:the )?|calculate (?:the )?|give (?:the )?)','',q)

def op(rule,v,trace,kind='number'):return answer(rule,v,kind,trace)

def extrema(values, high):
    if not values:raise ValueError('no feasible value')
    return (max if high else min)(values)

def unique_extreme(scores,high):
    z=extrema(scores.values(),high);ks=[k for k,v in scores.items() if v==z]
    if len(ks)!=1:raise ValueError('nonunique extremum')
    return ks[0]

def cmp(a,rel,b):
    r={'=':a==b,'==':a==b,'!=':a!=b,'<':a<b,'<=':a<=b,'>':a>b,'>=':a>=b,
       'equals':a==b,'is equal to':a==b,'is not equal to':a!=b,'is less than':a<b,'is at most':a<=b,
       'is greater than':a>b,'is at least':a>=b,'is':a==b}
    if rel not in r:raise ValueError('unrecognized comparison')
    return r[rel]

REL=r"is not equal to|is equal to|is less than|is greater than|is at least|is at most|equals|is|<=|>=|!=|==|=|<|>"
