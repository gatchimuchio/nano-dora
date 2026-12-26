# SPDX-License-Identifier: Apache-2.0
"""Synthetic cohort fertility, gross and survival-weighted female reproduction measures."""
from mmlu_r33q_support import *
def calc(w,f,s,a,r):
    matching(w,f,s,a);positive(*w);nonnegative(*f,*a);probability(*s,r)
    if any(y>x for x,y in zip(s,s[1:])) or any(y<=x for x,y in zip(a,a[1:])):raise ValueError("cohort order")
    t=dot(w,f);gross=t*r;v=tuple(x*y*z*r for x,y,z in zip(w,f,s));net=sum(v);positive(net,gross)
    return t,gross,net,dot(v,a)/net,net/gross
MODELS=(model('hypothetical female cohort fertility schedule with age intervals and survival probabilities at interval midpoints',{"w":vec("age interval widths in years"),"f":vec("births per woman year rates"),"s":vec("female survival probabilities by age interval"),"a":vec("age interval midpoints in years"),"r":rate("female fraction of births")},'cohort_fertility_reproduction','Synthetic cohort fertility, gross and survival-weighted female reproduction measures.',calc,
(('total fertility rate in births per woman', 'number', False), ('gross female reproduction rate', 'number', False), ('net female reproduction rate weighted by survival', 'number', False), ('mean maternal age of net female births', 'number', False), ('net to gross reproduction ratio', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
