# SPDX-License-Identifier: Apache-2.0
"""Lexicographic satisfaction of ranked soft premise tiers under hard premises."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r31n_logic_ast import parse,truth,worlds,formulas,variables
from mmlu_r35n_logic_support import bind_bool
from mmlu_model_support import clean,result
@guarded
def infer(q,choices):
    m=re.fullmatch(r"priority belief base: hard: (.+?)\. soft tiers: (.+?)\. (.+)",clean(q))
    if not m:return None
    hard=formulas(m[1]);tiers={}
    if not hard:return None
    for item in m[2].split(";"):
        a=re.fullmatch(r"\s*(\d{1,4})\s*:\s*(.+)",item)
        if not a:return None
        tier=int(a[1]);f=parse(a[2])
        if f is None or any(f in v for v in tiers.values()):return None
        tiers.setdefault(tier,[]).append(f)
    if not tiers or sum(map(len,tiers.values()))>16:return None
    ws=worlds((*hard,*(f for v in tiers.values() for f in v)));ms=[w for w in ws if all(truth(f,w) for f in hard)]
    if not ms:return None
    order=sorted(tiers);sc=[tuple(sum(truth(f,w) for f in tiers[k]) for k in order) for w in ms]
    best=max(sc);chosen=[w for w,x in zip(ms,sc) if x==best]
    tr="lexicographically maximize satisfied counts by ascending declared priority number"
    if m[3]=="how many optimal valuations exist":return result("r36_priority_defaults_count",tr,len(chosen),choices)
    a=re.fullmatch(r"is (.+) true in all optimal valuations",m[3])
    if a:
        f=parse(a[1])
        if f is not None and variables(f)<=set(ms[0]):return bind_bool(choices,all(truth(f,w) for w in chosen),"r36_priority_defaults_entailment",tr)
