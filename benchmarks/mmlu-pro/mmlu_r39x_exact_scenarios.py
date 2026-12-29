# SPDX-License-Identifier: Apache-2.0
"""Independent scenario and typed-chain projection for R38/R39 model inventory.

R37 routes keep their prior inventory. A new route requires an explicitly
identified model, complete observations, unique scope and the same exact
scalar output law across comparable states.
"""
import re
from fractions import Fraction as F
from mmlu_r31n_projection import project
from mmlu_r38q_registry import ALL as R38_ALL,MODELS as R38
from mmlu_r39q_registry import MODELS as R39
from mmlu_r37n_model_pipeline import infer as pipeline
from mmlu_r34n_constraints import guarded
from mmlu_model_support import clean,number,result
from mmlu_r35n_logic_support import bind_text

ALL=(*R38_ALL,*R39)
LATEST={id(m) for m in (*R38,*R39)}

def _evaluate(scenarios):
    if not 2<=len(scenarios)<=30:raise ValueError("scenario bound")
    records=[]
    for raw in scenarios:
        rs=[x for m in ALL if (x:=project(raw,m)) is not None]
        if len(rs)!=1:raise ValueError("nonunique model or observation")
        records.append(rs[0])
    first=records[0];out=first.output
    if id(first.model) not in LATEST or any(r.model is not first.model or r.output is not out for r in records):raise ValueError("not one new common model output")
    if out.approximate or out.kind not in ("number","rate","cash"):raise ValueError("not exact scalar")
    vals=tuple(out.solve(**dict(r.fields)) for r in records)
    if any(type(v) not in (F,int) or abs(v)>10**18 or F(v).denominator>10**18 for v in vals):raise ValueError("bounded exact outputs")
    return out,tuple(F(v) for v in vals)

@guarded
def infer(q,choices):
    raw=" ".join(q.strip().rstrip("?.").split())
    # Old pipeline is tried first by R37; here it uses the enlarged model
    # inventory and the same explicit dimensionless substitution contract.
    if raw.lower().startswith("step 1:"):
        return pipeline(q,choices,models=ALL,rule_prefix="r39_pipeline_")
    m=re.fullmatch(r"Compare exact scenarios: A: (.+?)\. B: (.+?)\. (Which scenario has the (?:larger|smaller) output|Find output B minus output A|Find the ratio of output B to output A|Find the relative change from output A to output B)",raw,re.I)
    if m:
        out,(a,b)=_evaluate(m.groups()[:2]);ask=m[3].lower()
        trace=f"one identical exact law {out.law}; A={a}, B={b}"
        if "which scenario" in ask:
            if a==b:return None
            label="a" if (a>b)==("larger" in ask) else "b"
            return bind_text(choices,{label,"scenario "+label},"r39_model_comparison",trace)
        if "minus" in ask:return result("r39_model_delta",trace,b-a,choices,out.kind,units=out.units)
        if not a:return None
        if "ratio" in ask:return result("r39_model_ratio",trace,b/a,choices,"number")
        return result("r39_model_relative_change",trace,(b-a)/a,choices,"rate")
    if m:=re.fullmatch(r"Weighted scenarios: (.+)\. Find the weighted mean output",raw,re.I):
        scenarios=[];weights=[]
        for s in m[1].split(" || "):
            a=re.fullmatch(r"weight=(.+?): (.+)",s,re.I)
            if not a:return None
            w=number(a[1])
            if not 0<w<=1:return None
            weights.append(w);scenarios.append(a[2])
        if sum(weights)!=1:return None
        out,vals=_evaluate(scenarios)
        return result("r39_model_weighted",f"exact common law {out.law}; weights={weights}; outputs={vals}",sum(w*x for w,x in zip(weights,vals)),choices,out.kind,units=out.units)
    if m:=re.fullmatch(r"Exact scenarios with a common model: (.+)\. Which scenario has the (largest|smallest) output",raw,re.I):
        names=[];records=[]
        for s in re.split(r"\. Scenario ",m[1],flags=re.I):
            a=re.fullmatch(r"(?:Scenario )?([a-z][a-z0-9_]{0,15}): (.+)",s,re.I)
            if not a or a[1].lower() in names:return None
            names.append(a[1].lower());records.append(a[2])
        if not 3<=len(names)<=8:return None
        out,vals=_evaluate(records)
        v=(max if m[2].lower()=="largest" else min)(vals)
        found=[n for n,nv in zip(names,vals) if nv==v]
        if len(found)!=1:return None
        label=found[0]
        return bind_text(choices,{label,"scenario "+label},"r39_model_scenario_rank",f"exact common law {out.law}; named outputs={tuple(zip(names,vals))}")
    return None
