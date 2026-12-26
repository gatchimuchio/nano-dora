# SPDX-License-Identifier: Apache-2.0
"""S5 epistemic model: individual, everyone, common and distributed knowledge."""
import re
from functools import lru_cache
from mmlu_model_support import clean
from mmlu_r35n_logic_support import names,edges,valuation,NAME,boolean
OPS={"know":2,"everyone":1,"common":1,"distributed":1}
def read(q):
    m=re.fullmatch(r"epistemic model\s*:\s*worlds\s*=\s*(\{[^{}]+\})\s*;\s*(.+?)\s*;\s*valuation\s*:\s*(.+)\.\s*(.+)",clean(q))
    if not m:return None
    ns=names(m[1]);rels={}
    if not 1<=len(ns)<=24:return None
    for s in re.split(r"\s*;\s*",m[2]):
        a=re.fullmatch(rf"relation ({NAME})\s*=\s*(\{{[^{{}}]*\}})",s)
        if not a or a[1] in rels:return None
        es=edges(a[2],ns);adj={w:frozenset(b for x,b in es if x==w) for w in ns}
        if any(w not in adj[w] for w in ns) or any(adj[w]!=adj[u] for w in ns for u in adj[w]):return None
        rels[a[1]]=adj
    if not 1<=len(rels)<=8:return None
    return ns,rels,valuation(m[3],ns),m[4]
def evaluator(ns,rels,vs):
    @lru_cache(maxsize=4096)
    def run(t,w):
        op=t[0]
        if op=="constant":return t[1]
        if op=="atom":return w in vs[t[1]]
        if op=="know":return all(run(t[2],u) for u in rels[t[1]][w])
        if op in ("everyone","common","distributed"):
            sets=[adj[w] for adj in rels.values()]
            if op=="distributed":us=set.intersection(*(set(v) for v in sets))
            else:
                us=set().union(*sets)
                if op=="common":
                    for _ in ns:
                        reached=us|set().union(*(adj[x] for x in us for adj in rels.values()))
                        if reached==us:break
                        us=reached
            return all(run(t[1],u) for u in us)
        return boolean(op,tuple(run(x,w) for x in t[1:]))
    return run
