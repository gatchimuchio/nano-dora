# SPDX-License-Identifier: Apache-2.0
"""Evaluate syndrome, enumerate all weight at most two corrections, and refuse nonunique correction."""
from mmlu_r36q_support import *
def calc(H,w):
    scalar_grid(H);rows=tuple(ints(row,0,1) for row in H);w=ints(w,0,1);n=len(w)
    if not 1<=n<=30 or len(rows[0])!=n:raise ValueError("code size")
    s=tuple(dot(row,w)%2 for row in rows)
    hits=[]
    for k in range(3):
        for pos in combinations(range(n),k):
            if all(sum(row[i] for i in pos)%2==v for row,v in zip(rows,s)):hits.append(pos)
    if len(hits)!=1:raise ValueError("nonunique or unavailable correction")
    pos=hits[0];v=tuple(x^int(i in pos) for i,x in enumerate(w))
    return s,len(pos),v
MODELS=(model('binary linear block code with explicit parity check and at most two flipped bits',{'H':mat('binary parity check matrix'),'w':vec('received word bit vector')},'general_binary_syndrome_decoding','Evaluate syndrome, enumerate all weight at most two corrections, and refuse nonunique correction.',calc,
(('received syndrome bit vector', 'vector', False), ('unique corrected bit count', 'number', False), ('corrected codeword vector', 'vector', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
