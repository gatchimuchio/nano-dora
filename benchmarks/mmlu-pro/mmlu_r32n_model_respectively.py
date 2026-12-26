# SPDX-License-Identifier: Apache-2.0
"""Preserve positional field-to-quantity correspondence in 'respectively' records."""
import re
from mmlu_model_support import clean
from mmlu_r31n_projection import split_goal,_context_pattern,read_field,_BLOCK
from mmlu_r31n_quant_compiler import MODELS as PREV
from mmlu_r32n_model_compiler import MODELS
def lists(s):
    out=[];buf="";stack=[]
    for pos,c in enumerate(s):
        if c in "[(":stack.append(c)
        elif c in "])":
            if not stack or (stack.pop(),c) not in (("[","]"),("(",")")):return ()
        if c=="," and not stack and not (buf[-1:].isdigit() and re.match(r"\d{3}(?!\d)",s[pos+1:])):out.append(buf.strip());buf=""
        else:buf+=c
    if stack:return ()
    out.append(buf.strip())
    if any(not x for x in out):return ()
    if out[-1].lower().startswith("and "):out[-1]=out[-1][4:]
    elif len(out[-1].split(" and "))==2:
        a,b=out.pop().split(" and ");out.extend((a,b))
    return tuple(out)
def observe(raw,model):
    split=split_goal(raw)
    if not split:return None
    data,target=split
    ctx=_context_pattern(model.context).fullmatch(data.strip())
    if not ctx:return None
    text=ctx[1].strip()
    if _BLOCK.search(text):return None
    m=re.fullmatch(r"(.+?) (?:are|were|have values of|have respective values of) (.+?),?\s+respectively",text,re.I)
    if not m:return None
    ks,vs=lists(m[1]),lists(m[2].strip(" ,"))
    if len(ks)!=len(model.fields) or len(vs)!=len(model.fields) or len(ks)<2:return None
    vals={}
    for k,v in zip(ks,vs):
        name=re.sub(r"^(?:the|a|an) ","",k,flags=re.I)
        matches=[(key,f) for key,f in model.fields.items() if re.fullmatch(f.names,name,re.I)]
        if len(matches)!=1:return None
        key,f=matches[0]
        if key in vals:return None
        phrase=name+" = "+v
        hit=read_field(f,phrase)
        if hit is None or hit[1]!=len(phrase):return None
        vals[key]=hit[0]
    outputs=[o for k,o in model.outputs.items() if re.fullmatch(k,target)]
    if len(outputs)!=1:return None
    return vals,outputs[0]
def infer(q,choices):
    if len(q)>4000 or "respectively" not in q.lower():return None
    raw=" ".join(q.strip().rstrip("?.").split())
    try:
        rows=[r for m in (*PREV,*MODELS) if (r:=observe(raw,m)) is not None]
        if len(rows)!=1:return None
        vs,out=rows[0];p=out.bind(vs,choices)
        if p:return p[0],"r32_respective_"+p[1],f"explicit ordered field/value pairing {sorted(vs.items())}; {p[2]}",p[3]
    except (ValueError,ArithmeticError,TypeError,KeyError,IndexError,re.error):return None
    return None
