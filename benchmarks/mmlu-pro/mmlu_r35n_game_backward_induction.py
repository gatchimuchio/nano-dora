# SPDX-License-Identifier: Apache-2.0
"""Perfect information finite rooted two-player tree with exact terminal payoffs."""
import re
from fractions import Fraction
from mmlu_r34n_constraints import guarded
from mmlu_r35n_logic_support import NAME,names,bind_text
from mmlu_model_support import clean,result
from mmlu_r35n_game_matrix import NUM
@guarded
def infer(q,choices):
    m=re.fullmatch(rf"game tree: root=({NAME}); nodes: (.+); terminals: (.+)\. (.+)",clean(q))
    if not m:return None
    root,internal,terminal,t=m.groups();d={};pay={};parents={}
    for item in internal.split(";"):
        a=re.fullmatch(rf"\s*({NAME})=(row|column)\(([^()]+)\)\s*",item)
        if not a or a[1] in d:raise ValueError("internal node")
        children=tuple(x.strip() for x in a[3].split(","))
        if len(children)<2 or len(set(children))!=len(children) or not all(re.fullmatch(NAME,x) for x in children):raise ValueError("child list")
        d[a[1]]=(0 if a[2]=="row" else 1,children)
        for c in children:parents[c]=parents.get(c,0)+1
    for item in terminal.split(";"):
        a=re.fullmatch(rf"\s*({NAME})=\(({NUM}),\s*({NUM})\)\s*",item)
        if not a or a[1] in pay or a[1] in d:raise ValueError("terminal")
        pay[a[1]]=(Fraction(a[2]),Fraction(a[3]))
    ns=set(d)|set(pay)
    if root not in d or len(ns)>50 or set(parents)!=ns-{root} or any(v!=1 for v in parents.values()):raise ValueError("not a rooted tree")
    visited=set()
    def walk(n):
        if n in visited:raise ValueError("cycle")
        visited.add(n)
        if n in pay:return {n}
        who,cs=d[n];results=[walk(c) for c in cs]
        if any(len(s)!=1 for s in results):raise ValueError("ambiguous subgame")
        outcomes=[next(iter(s)) for s in results]
        v=max(pay[o][who] for o in outcomes)
        return {o for o in outcomes if pay[o][who]==v}
    outs=walk(root)
    if visited!=ns or len(outs)!=1:return None
    o=next(iter(outs));tr="backward induction with utility maximization at every node and no unspecified ties"
    if t=="which terminal is reached by backward induction":return bind_text(choices,{o},"r35_game_backward_terminal",tr)
    x=re.fullmatch(r"what is the (row|column) payoff under backward induction",t)
    if x:return result("r35_game_backward_payoff",tr,pay[o][0 if x[1]=="row" else 1],choices)
