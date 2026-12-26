# SPDX-License-Identifier: Apache-2.0
"""Attribute closure and functional dependency entailment."""
import re
from mmlu_model_support import clean,result
from mmlu_r33n_fd_support import read,attrs,fd,close
def infer(q,choices):
    data=read(q)
    if not data:return None
    u,fs,t=data
    m=re.fullmatch(r"(?:what is|find|compute) (?:the )?(?:attribute )?closure of (.+)",t)
    if m:
        a=attrs(m[1])
        if a is None or not a<=u:return None
        v=close(a,fs);hits=[i for i,c in enumerate(choices) if attrs(clean(c))==v]
        if len(hits)==1:return hits[0],"r33_attribute_closure",f"{sorted(a)} closed under declared dependencies",repr(sorted(v))
    m=re.fullmatch(r"which(?: of the following)?(?: (?:functional dependency|dependency))? (is implied|follows|must hold|is not implied|does not follow)",t)
    if m:
        rows=[fd(clean(c),u) for c in choices]
        if None in rows:return None
        want=m[1] in ("is implied","follows","must hold")
        hits=[i for i,(a,b) in enumerate(rows) if (b<=close(a,fs))==want]
        if len(hits)==1:return hits[0],"r33_fd_entailment","attribute closure under each complete dependency",clean(choices[hits[0]])
    return None
