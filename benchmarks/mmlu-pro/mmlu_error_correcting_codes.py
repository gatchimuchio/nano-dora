# SPDX-License-Identifier: Apache-2.0
"""Exact Hamming(7,4) and bounded linear binary code computations."""
import re
from itertools import product
from mmlu_extended_model_support import *

def syndrome(bits):
    return sum((1<<j) for j in range(3) if sum(b for i,b in enumerate(bits,1) if (i>>j)&1)%2)

def encode(data):
    bits=[0]*7
    for i,d in zip((3,5,6,7),data):bits[i-1]=d
    s=syndrome(bits)
    for j in range(3):bits[(1<<j)-1]=(s>>j)&1
    return tuple(bits)

def infer(question,choices):
    q=clean(question)
    try:
        if m:=re.fullmatch(r"hamming\s*\(7,\s*4\) code with even parity and positions numbered left to right from 1\s*:\s*(encode data bits\s*[:=]?\s*([01]{4})|received bits\s*[:=]\s*([01]{7})\s*[.;]\s*(?:find|calculate|what is) (?:the )?(syndrome position|corrected codeword assuming at most one error|decoded data assuming at most one error))",q):
            if m[2]:
                v="".join(map(str,encode(tuple(map(int,m[2])))))
                return unique("error_code_hamming_encode","assign data at 3,5,6,7 and solve even parity for 1,2,4",v,choices,lambda x:x)
            b=list(map(int,m[3]));s=syndrome(b)
            if m[4]=="syndrome position":return result("error_code_hamming_syndrome","XOR the positions of ones, with even parity",s,choices)
            if s:b[s-1]^=1
            if syndrome(b):return None
            v="".join(map(str,b if m[4].startswith("corrected") else [b[i-1] for i in (3,5,6,7)]))
            return unique("error_code_hamming_decode","locate error by syndrome, flip that bit, verify zero syndrome",v,choices,lambda x:x)
        if m:=re.fullmatch(rf"binary linear code\s*:\s*generator matrix\s*=\s*({M})\s*[.;]\s*{ASK}(minimum hamming distance|number of codewords|dimension|maximum guaranteed correctable bit errors|maximum guaranteed detectable bit errors)",q):
            g=matrix(m[1]);k,n=len(g),len(g[0])
            if not 1<=k<=12 or not 1<=n<=128 or any(x not in (0,1) for r in g for x in r):return None
            words=set()
            for coeff in product((0,1),repeat=k):
                words.add(tuple(sum(u*r[j] for u,r in zip(coeff,g))%2 for j in range(n)))
            d=min((sum(r) for r in words if any(r)),default=None)
            t=m[2]
            if t=="number of codewords":v=len(words)
            elif t=="dimension":v=len(words).bit_length()-1
            elif d is None:return None
            else:v=d if t=="minimum hamming distance" else (d-1)//2 if t.startswith("maximum guaranteed correctable") else d-1
            return result("error_code_linear","enumerate the binary span; minimum nonzero codeword weight equals minimum distance",v,choices)
    except (ValueError,TypeError,ZeroDivisionError,OverflowError,IndexError):return None
