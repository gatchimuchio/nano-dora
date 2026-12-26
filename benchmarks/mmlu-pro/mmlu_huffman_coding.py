# SPDX-License-Identifier: Apache-2.0
"""Prefix code weighted length, Kraft sum and entropy."""
from fractions import Fraction as F
from heapq import heapify,heappop,heappush
from math import log2
import re
from mmlu_extended_model_support import *

def infer(question,choices):
    q=clean(question)
    try:
        if m:=re.fullmatch(rf"(?:binary )?huffman coding\s*:\s*(?:symbol )?(frequencies|probabilities)\s*[:=]\s*({V})\s*[.;]\s*{ASK}(total encoded bits|average codeword length|expected codeword length|minimum weighted path length|coding efficiency)",q):
            x=seq(m[2]);t=m[3];mass=sum(x)
            if not 2<=len(x)<=100 or min(x)<=0:return None
            if m[1]=="probabilities" and mass!=1 or m[1]=="frequencies" and any(v.denominator!=1 for v in x):return None
            queue=list(x);heapify(queue);w=F(0)
            while len(queue)>1:a=heappop(queue)+heappop(queue);w+=a;heappush(queue,a)
            if t in ("total encoded bits","minimum weighted path length"):
                if t=="total encoded bits" and m[1]!="frequencies":return None
                v=w
            elif t=="coding efficiency":v=-sum(float(a/mass)*log2(float(a/mass)) for a in x)/(w/mass)
            else:v=w/mass
            return result("prefix_huffman","repeatedly merge the two least weights; sum all merged weights",v,choices,"rate" if t=="coding efficiency" else "number",approximate=t=="coding efficiency",units=("bits","bits/symbol") if t!="coding efficiency" else ())
        if m:=re.fullmatch(rf"(?:binary )?prefix code\s*:\s*codeword lengths\s*[:=]\s*({V})\s*[.;]\s*(?:{ASK}(kraft sum)|(?:is (?:a )?binary prefix code possible))",q):
            x=seq(m[1]);l=tuple(bounded_int(n,1,1000) for n in x)
            v=sum((F(1,2**n) for n in l),F(0))
            if m[2]:return result("prefix_kraft","sum the binary tree leaf fractions 2^-length",v,choices)
            return yes_no("prefix_code_possible","Kraft inequality is necessary and sufficient",v<=1,choices)
        if m:=re.fullmatch(rf"(?:discrete source|discrete random variable)\s*:\s*(?:symbol )?probabilities\s*[:=]\s*({V})\s*[.;]\s*{ASK}(entropy in bits|perplexity)",q):
            p=seq(m[1])
            if min(p)<0 or sum(p)!=1:return None
            h=-sum(float(x)*log2(float(x)) for x in p if x)
            return result("prefix_entropy","sum -p log2(p) over positive mass",h if m[2].startswith("entropy") else 2**h,choices,approximate=True,units=("bits",) if m[2].startswith("entropy") else ())
    except (ValueError,TypeError,ZeroDivisionError,OverflowError,IndexError):return None
