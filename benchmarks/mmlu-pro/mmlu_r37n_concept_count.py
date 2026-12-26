# SPDX-License-Identifier: Apache-2.0
"""Count distinct formal concepts."""
from mmlu_r37n_concept_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    os,ats,rows,t=r
    m=re.fullmatch(r"how many formal concepts (?:exist|are there)",t)
    if not m:return None
    return result("r37_concept_count","enumerate distinct closed intents",len(all_intents(rows,ats)),choices)
