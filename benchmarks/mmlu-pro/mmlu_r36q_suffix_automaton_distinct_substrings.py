# SPDX-License-Identifier: Apache-2.0
"""Construct a suffix automaton and sum length differences along suffix links for distinct nonempty substrings."""
from mmlu_r36q_support import *
def calc(x):
    x=ints(x,0,1000000);L=[0];lk=[-1];nxt=[{}];last=0
    for c in x:
        cur=len(L);L.append(L[last]+1);lk.append(0);nxt.append({});p=last
        while p>=0 and c not in nxt[p]:nxt[p][c]=cur;p=lk[p]
        if p>=0:
            q=nxt[p][c]
            if L[p]+1==L[q]:lk[cur]=q
            else:
                z=len(L);L.append(L[p]+1);lk.append(lk[q]);nxt.append(dict(nxt[q]))
                while p>=0 and nxt[p].get(c)==q:nxt[p][c]=z;p=lk[p]
                lk[q]=lk[cur]=z
        last=cur
    return len(L),sum(L[i]-L[lk[i]] for i in range(1,len(L))),sum(map(len,nxt)),max(L)
MODELS=(model('suffix automaton of finite numeric symbol sequence with clone states',{'x':vec('numeric symbol sequence')},'suffix_automaton_distinct_substrings','Construct a suffix automaton and sum length differences along suffix links for distinct nonempty substrings.',calc,
(('automaton state count including initial', 'number', False), ('distinct nonempty substring count', 'number', False), ('automaton transition count', 'number', False), ('maximum state length', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
