# SPDX-License-Identifier: Apache-2.0
"""Language inclusion, disjointness and equivalence via reachable product automaton."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r35n_dfa_language import read,product_search
from mmlu_r35n_logic_support import bind_bool
from mmlu_model_support import clean,result
@guarded
def infer(q,choices):
    m=re.fullmatch(r"compare complete dfas: a: (.+?)\. b: (.+?)\. (.+)",clean(q))
    if not m:return None
    a,b=read(m[1]),read(m[2])
    if not a or not b:return None
    modes={"are the languages equivalent":lambda x,y:x!=y,"is language a a subset of language b":lambda x,y:x and not y,"are the languages disjoint":lambda x,y:x and y,"what is the length of the shortest distinguishing word":lambda x,y:x!=y}
    if m[3] not in modes:return None
    d=product_search(a,b,modes[m[3]])
    tr="reachable product automaton search for an acceptance-status counterexample"
    if m[3].startswith("what"):return result("r35_dfa_distinguishing_length",tr,d,choices) if d is not None else None
    return bind_bool(choices,d is None,"r35_dfa_language_compare",tr)
