# SPDX-License-Identifier: Apache-2.0
"""Maximum total weight of compatible half-open interval jobs."""
import re,bisect
from fractions import Fraction as F
from mmlu_r34n_constraints import guarded
from mmlu_r36n_interval_support import NAME,NUM
from mmlu_model_support import clean,result
@guarded
def infer(q,choices):
    m=re.fullmatch(r"weighted interval jobs: (.+)\. (.+)",clean(q))
    if not m:return None
    jobs=[];seen=set()
    for raw in m[1].split(";"):
        a=re.fullmatch(rf"\s*({NAME})=\[({NUM}),\s*({NUM})\),\s*weight=({NUM})\s*",raw)
        if not a or a[1] in seen:return None
        s,e,w=map(F,a.groups()[1:])
        if s>=e:return None
        seen.add(a[1]);jobs.append((e,s,w))
    if not 1<=len(jobs)<=150:return None
    jobs.sort();ends=[e for e,s,w in jobs];dp=[0];counts=[1]
    for i,(e,s,w) in enumerate(jobs):
        j=bisect.bisect_right(ends,s,0,i);a=dp[-1];b=w+dp[j]
        dp.append(max(a,b));counts.append((counts[-1] if a>=b else 0)+(counts[j] if b>=a else 0))
    tr="sort jobs by end, combine optimal compatible prefix with each job or exclude it; allow empty schedule"
    if m[2]=="what is the maximum compatible total weight":return result("r36_interval_scheduling",tr,dp[-1],choices)
    if m[2]=="how many optimal compatible job subsets exist":return result("r36_interval_scheduling_count",tr,counts[-1],choices)
