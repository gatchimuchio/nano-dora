# SPDX-License-Identifier: Apache-2.0
"""Explicit typed multi-stage calculation; prior exact outputs feed later inputs."""
import re
from fractions import Fraction as F
from mmlu_r31n_projection import project
from mmlu_r37n_model_compiler import ALL
def infer(q,choices,*,models=ALL,rule_prefix="r37_pipeline_"):
    if not isinstance(q,str) or len(q)>5000:return None
    raw=" ".join(q.strip().rstrip("?.").split())
    marks=list(re.finditer(r"(?:^|[.]\s+)step ([1-4])\s*:\s*",raw,re.I))
    if len(marks)<2 or len(marks)>4 or marks[0].start()!=0 or [int(m[1]) for m in marks]!=list(range(1,len(marks)+1)):return None
    env={};used=set();trace=[]
    try:
        for i,m in enumerate(marks):
            part=raw[m.end():marks[i+1].start() if i+1<len(marks) else len(raw)].strip(" .;")
            last=i==len(marks)-1
            if not last:
                label=re.search(r"\s+as\s+@([a-z][a-z0-9_]{0,15})$",part,re.I)
                if not label or label[1].lower() in env:return None
                name=label[1].lower();part=part[:label.start()]
            def ref(k):
                n=k[1].lower()
                if n not in env:raise ValueError("unknown or forward reference")
                used.add(n);return str(env[n])
            part=re.sub(r"@([a-z][a-z0-9_]{0,15})",ref,part)
            if "@" in part:return None
            matches=[r for model in models if (r:=project(part,model)) is not None]
            if len(matches)!=1:return None
            r=matches[0]
            if last:
                if set(env)!=used:return None
                p=r.output.bind(dict(r.fields),choices)
                if p:return p[0],rule_prefix+p[1],f"exact intermediate observations {trace}; final fields {r.fields}; {p[2]}",p[3]
                return None
            # Only scalar, dimensionless explicitly typed output is eligible
            # as a literal replacement. Other units need an explicit conversion.
            if r.output.kind!="rate" or r.output.units or r.output.approximate:return None
            v=r.output.solve(**dict(r.fields))
            if type(v) not in (int,F) or abs(v)>10**18 or F(v).denominator>10**18:return None
            env[name]=F(v);trace.append((name,str(v),r.output.law))
    except (ValueError,ArithmeticError,TypeError,KeyError,IndexError,re.error):return None
    return None
