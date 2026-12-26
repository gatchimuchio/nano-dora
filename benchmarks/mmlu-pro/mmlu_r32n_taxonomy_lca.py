# SPDX-License-Identifier: Apache-2.0
"""Find the most specific shared class in the explicit taxonomy."""
import re
from mmlu_model_support import clean
from mmlu_r32n_kb import kb,term
def ancestors(g,n):
    n=g.resolve(n)
    if not n:return set()
    seen=set();todo=list(g.parents[n])
    while todo:
        v=todo.pop()
        if v in seen:continue
        seen.add(v);todo.extend(g.parents[v])
    return seen-{n}
def infer(q,choices):
    q=clean(q)
    m=re.fullmatch(r"(?:what|which(?: of the following)?) (?:is|represents) (?:the )?(?:most specific|nearest|lowest) (?:common|shared) (?:category|class|ancestor|parent class) of (.+?) and (.+)",q)
    if not m:return None
    g=kb();a,b=g.known(m[1]),g.known(m[2])
    if not a or not b or a==b:return None
    common=ancestors(g,a)&ancestors(g,b)
    minimal={x for x in common if not any(x in ancestors(g,y) for y in common-{x})}
    if len(minimal)!=1:return None
    i=g.select(choices,minimal)
    if i is not None:return i,"r32_taxonomy_common_minimal",f"{a}, {b}: shared classes {sorted(common)}; minimal {sorted(minimal)}",term(choices[i])
    return None
