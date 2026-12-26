# SPDX-License-Identifier: Apache-2.0
"""Membership by CYK dynamic programming on supplied CNF grammar."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r36n_grammar_support import read,word,cyk
from mmlu_r35n_logic_support import bind_bool
@guarded
def infer(q,choices):
    r=read(q,True)
    if not r:return None
    s,ns,rs,t=r
    def count(w):
        x=word(w);return cyk(s,ns,rs,x)[0,len(x)].get(s,0)
    m=re.fullmatch(r'Does the grammar generate "([^"]*)"',t,re.I)
    if m:return bind_bool(choices,count(m[1])>0,"r36_grammar_membership","CYK count of parses rooted at declared start symbol")
    if t.lower()=="which word is generated":
        hits=[i for i,c in enumerate(choices) if count(c.strip().strip('"'))]
        if len(hits)==1:return hits[0],"r36_grammar_word_select","CYK membership for each complete literal word",choices[hits[0]]
