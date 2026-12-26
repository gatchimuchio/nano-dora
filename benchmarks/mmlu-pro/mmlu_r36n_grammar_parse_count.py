# SPDX-License-Identifier: Apache-2.0
"""Count parse trees of a finite word in Chomsky normal form."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r36n_grammar_support import read,word,cyk
from mmlu_r35n_logic_support import bind_bool
from mmlu_model_support import result
@guarded
def infer(q,choices):
    r=read(q,True)
    if not r:return None
    s,ns,rs,t=r
    m=re.fullmatch(r'(How many parse trees generate|Is there more than one parse tree for) "([^"]*)"',t,re.I)
    if not m:return None
    x=word(m[2]);v=cyk(s,ns,rs,x)[0,len(x)].get(s,0);tr="CYK sum products of child parse counts across every production and split"
    if m[1].lower().startswith("how"):return result("r36_grammar_parse_count",tr,v,choices)
    return bind_bool(choices,v>1,"r36_grammar_word_ambiguity",tr)
