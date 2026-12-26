# SPDX-License-Identifier: Apache-2.0
"""Independent complete-record projection with typed quantities.

Natural prose ("a ... has ... and ...", "find ...") and explicit model
records share a single grammar. Each observation is consumed exactly once;
missing, duplicate, extra and incompatible fields abstain. The numerical
calculation never receives candidate answers.
"""
from dataclasses import dataclass
from fractions import Fraction as F
import math
import mmlu_regex_cache as re
from mmlu_model_support import clean,number,NUM,SEQ,seq,result,vector_result
from mmlu_extended_model_support import M,matrix,bounded_int,unique

# Query boundary is a sentence delimiter, not a decimal point.
_ASK=r"(?:find|calculate|compute|determine|give|what (?:is|are|will be)|how many|how much)\s+(?:the\s+)?"
_QUERY=re.compile(rf"\s*[.;]\s*{_ASK}(.+)")
_SEP=re.compile(r"\s*(?:;|,(?:\s*and\b)?|\band\b|\.(?=\s))\s*")

@dataclass(frozen=True)
class Field:
    names:str
    units:tuple=()
    required_unit:bool=False
    kind:str="scalar"

    def read(self,s):
        if self.kind=="vector": raw=SEQ
        elif self.kind=="matrix": raw=M
        else: raw=NUM
        u=r"("+"|".join(re.escape(k) for k,_ in sorted(self.units,key=lambda x:-len(x[0])))+r")" if self.units else ""
        # "a mass of ...", "mass ...", "a ... with mass ...".
        fmt=rf"(?:an? |the )?(?:{self.names})\s*(?:(?:=|:|\b(?:is|are|was|were|of|equals?|equal to)\b)\s*)?"
        currency=r"(?:\$\s*|usd\s*)?" if self.kind=="cash" else ""
        pattern=fmt+currency+rf"({raw})"+(rf"\s*{u}" if self.required_unit else rf"(?:\s*{u})?" if u else "")+r"(?![\w%/]|[.,]\d)"
        m=re.match(pattern,s)
        if not m:return None
        if self.kind=="vector": value=seq(m[1])
        elif self.kind=="matrix": value=matrix(m[1])
        else:
            value=number(m[1])
            if u and m[2] is not None:value*=dict(self.units)[m[2]]
        return value,m.end()

@dataclass(frozen=True)
class Output:
    law:str
    trace:str
    solve:object
    kind:str="number"
    units:tuple=()
    approximate:bool=False

    def bind(self, vals, choices):
        val=self.solve(**vals)
        if self.kind=="vector":
            return vector_result(self.law,self.trace,val,choices)
        if self.kind=="label":
            return unique(self.law,self.trace,str(val),choices,lambda s:s)
        return result(self.law,self.trace,val,choices,self.kind,units=self.units,approximate=self.approximate)

@dataclass(frozen=True)
class Model:
    context:str
    fields:dict
    outputs:dict

    def observe(self,q):
        query=_QUERY.search(q)
        if not query:return None
        # Context-specific complete statement, with no unparsed qualifications.
        ctx=re.fullmatch(rf"(?:for |consider )?(?:an? |the )?(?:{self.context})(?:\s*[:,]\s*|\s+(?:has|have|with|where|uses|contains|consists of|is characterized by|is defined by)\s+)(.+)",q[:query.start()])
        if not ctx:return None
        out=[v for k,v in self.outputs.items() if re.fullmatch(k,query[1])]
        if len(out)!=1:return None
        rest=ctx[1]; seen={}
        while rest:
            hits=[]
            for name,field in self.fields.items():
                item=field.read(rest)
                if item is not None:
                    value,end=item
                    sep=_SEP.match(rest,end)
                    if end==len(rest) or sep:hits.append((name,value,sep.end() if sep else end))
            if len(hits)!=1:return None
            name,val,end=hits[0]
            if name in seen:return None
            seen[name]=val
            rest=rest[end:]
        if set(seen)!=set(self.fields):return None
        return out[0],seen

def scalar(names,units=(),required=False):return Field(names,tuple(units),required)
def cash(names):return Field(names,(("usd",F(1)),("dollars",F(1))),False,"cash")
def rate(names):return Field(names,(("%",F(1,100)),),False)
def vec(names):return Field(names,kind="vector")
def mat(names):return Field(names,kind="matrix")
def unit(names,*labels):return Field(names,tuple((s,F(1)) for s in labels),True)
def out(law,trace,f,kind="number",units=(),approx=False):return Output("r30_"+law,trace,f,kind,units,approx)
def positive(*x):
    if any(t<=0 for t in x):raise ValueError("positive quantity required")
def nonnegative(*x):
    if any(t<0 for t in x):raise ValueError("nonnegative quantity required")
def probability(*x):
    if any(not 0<=t<=1 for t in x):raise ValueError("invalid probability")
def integer(x,lo=0,hi=100000):return bounded_int(x,lo,hi)
def infer_models(q,choices,models):
    if not isinstance(q,str) or not 2<=len(choices)<=26 or len(q)>3000 or any(not isinstance(c,str) for c in choices):return None
    # Avoid case-sensitive unit ambiguity: models are defined on spelled
    # quantities or conventional unit symbols whose case is immaterial.
    q=clean(q)
    found=[]
    try:
        for model in models:
            obs=model.observe(q)
            if obs is not None:
                output,fields=obs
                proof=output.bind(fields,choices)
                if proof is not None:found.append(proof)
    except (ValueError,TypeError,ArithmeticError,IndexError,KeyError,re.error):return None
    return found[0] if len(found)==1 else None
