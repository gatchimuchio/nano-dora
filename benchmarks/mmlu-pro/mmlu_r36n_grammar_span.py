# SPDX-License-Identifier: Apache-2.0
"""Nonterminals generating an explicit word span."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r36n_grammar_support import read,word,cyk
@guarded
def infer(q,choices):
    r=read(q,True)
    if not r:return None
    s,ns,rs,t=r
    m=re.fullmatch(r'Which nonterminal generates the span \[(\d{1,2}),(\d{1,2})\) of "([^"]*)"',t,re.I)
    if not m:return None
    x=word(m[3]);i,j=int(m[1]),int(m[2])
    if not 0<=i<j<=len(x):return None
    v=set(cyk(s,ns,rs,x)[i,j]);hits=[k for k,c in enumerate(choices) if c.strip() in v]
    if len(hits)==1:return hits[0],"r36_grammar_span","CYK table on explicit zero-based half-open word interval",choices[hits[0]].strip()
