# SPDX-License-Identifier: Apache-2.0
"""Balanced complete two-level factorial cells and exact contrasts."""
import re
from fractions import Fraction as F
from itertools import product
from mmlu_r35n_logic_support import NAME
from mmlu_r36n_criteria_support import NUM
from mmlu_model_support import clean,result
from mmlu_r34n_constraints import guarded
def read(q):
    m=re.fullmatch(r"balanced two-level factorial design: factors=\(([^)]+)\); replicates=(\d{1,6}); means: (.+)\. (.+)",clean(q))
    if not m:return None
    fs=tuple(x.strip() for x in m[1].split(","))
    if not 1<=len(fs)<=6 or len(set(fs))!=len(fs) or not all(re.fullmatch(NAME,x) for x in fs):raise ValueError("factors")
    n=int(m[2])
    if not 1<=n<=100000:raise ValueError("replicates")
    cells={}
    for row in m[3].split(";"):
        a=re.fullmatch(rf"\s*\(([+,\-\s]+)\)\s*=\s*({NUM})\s*",row)
        if not a:raise ValueError("cell")
        k=tuple(x.strip() for x in a[1].split(","))
        if k in cells or len(k)!=len(fs) or any(x not in ("+","-") for x in k):raise ValueError("levels")
        cells[k]=F(a[2])
    if set(cells)!=set(product(("+","-"),repeat=len(fs))):raise ValueError("incomplete factorial")
    return fs,n,cells,m[4]
def contrast(fs,cells,effects):
    es=tuple(x.strip() for x in effects.split(","))
    if not es or len(set(es))!=len(es) or not set(es)<=set(fs):raise ValueError("effect")
    idx=[fs.index(x) for x in es]
    return sum(v*(-1)**sum(k[i]=="-" for i in idx) for k,v in cells.items())
