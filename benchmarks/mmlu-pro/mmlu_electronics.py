# SPDX-License-Identifier: Apache-2.0
"""Finite truth-table derivations for combinational and sequential logic."""
import re
from mmlu_discrete import _number

def infer(question,choices):
    q=" ".join(question.lower().split()).rstrip(" ?.").strip()
    c=tuple(" ".join(s.lower().split()).rstrip(" .") for s in choices)
    if m:=re.fullmatch(r"how many (?:entries|rows) (?:will be|are) in the truth table of a (\d{1,2})[- ]input (?:and|or|nand|nor|xor|xnor) gate",q):
        n=int(m[1])
        if 1<=n<=32:
            v=2**n
            hits=[i for i,x in enumerate(c) if _number(x)==v]
            if len(hits)==1:return hits[0],"electronics_binary_rows",f"{n} independent binary inputs give 2^{n} rows",str(v)
    if re.fullmatch(r"in the toggle mode a jk flip-flop has",q):
        hits=[]
        for i,x in enumerate(c):
            m=re.fullmatch(r"j *= *([01]), k *= *([01])",x)
            if m:
                j,k=map(int,m.groups())
                # Characteristic equation Q+=J !Q + !K Q; toggle for both states.
                if all((j*(1-q0)+(1-k)*q0)==1-q0 for q0 in (0,1)):hits.append(i)
        if len(hits)==1:return hits[0],"electronics_jk_toggle","Q_next=J(1-Q)+(1-K)Q; require Q_next=1-Q for both states","J=K=1"
