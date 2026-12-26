# SPDX-License-Identifier: Apache-2.0
"""Natural-language serial workflow, parallel service resources, and batch capacity."""
from fractions import Fraction as F
import re
from mmlu_model_support import NUM,clean,number,result
TIME=r"(?:seconds?|minutes?|hours?|s|min|hr)"
T={"s":1,"second":1,"seconds":1,"min":60,"minute":60,"minutes":60,"hr":3600,"hour":3600,"hours":3600}
ITEM=r"(?:units?|items?|jobs?|customers?|products?|parts?)"
NAME=r"[a-z][a-z0-9 -]{0,45}"
def _bind(rule,trace,value,choices,kind,target_unit):
    hits=[];approx=[]
    for i,c in enumerate(choices):
        s=clean(c)
        if kind=="rate":m=re.fullmatch(rf"({NUM})\s*(?:{ITEM}\s*(?:per |/\s*)({TIME}))?",s)
        else:m=re.fullmatch(rf"({NUM})\s*({TIME})?",s)
        if not m:continue
        scale=T[m[2] or target_unit]
        v=number(m[1])/(scale if kind=="rate" else F(1,scale))
        if v==value:hits.append(i)
        elif "/" not in m[1]:
            step=F(1,10**len(m[1].partition(".")[2]))/(scale if kind=="rate" else F(1,scale))
            if abs(v-value)<step/2:approx.append(i)
    chosen=hits or approx
    return (chosen[0],rule,trace,str(value)) if len(chosen)==1 else None
def infer(question,choices):
    try:
        q=clean(question)
        m=re.fullmatch(r"(?:a|the) (?:production line|assembly line|process|workflow) has (?:\d{1,2}|two|three|four|five|six|several) (?:stages|stations|operations) in series[.;]\s*(.+)[.;]\s*((?:what is|which is|which stage is|which station is|calculate|determine|find) .+)",q)
        if m:
            # Every processing stage must declare its independent parallel
            # resources and per-resource processing time. Unparsed facts reject.
            body,t=m.groups();t=re.sub(r"^(?:what is|calculate|determine|find) (?:the )?","",t)
            expected=re.search(r"has (\d{1,2}|two|three|four|five|six|several) ",q)[1]
            stages={};demand=None
            for part in re.split(r"\s*[.;]\s*",body):
                r=re.fullmatch(rf"(?:the )?({NAME}?) (?:takes|requires) ({NUM}) ({TIME}) per {ITEM} and has (\d{{1,3}}) (identical parallel |parallel identical |parallel |identical )?(?:machines?|workers?|servers?|stations?)",part)
                if r:
                    name,raw,unit,n,parallel=r.groups();proc=number(raw)*T[unit];n=int(n)
                    if n>1 and (parallel is None or "parallel" not in parallel):return None
                    if name in stages or proc<=0 or n<=0: return None
                    stages[name]=(proc,n);continue
                r=re.fullmatch(rf"(?:customer |market |product )?demand (?:is|equals) ({NUM}) {ITEM} (?:per |/)({TIME})",part)
                if r and demand is None:
                    demand=number(r[1])/T[r[2]]
                    if demand<0:return None
                    continue
                return None
            n={"two":2,"three":3,"four":4,"five":5,"six":6,"several":len(stages)}.get(expected,int(expected) if expected.isdigit() else 0)
            if not 2<=n<=30 or len(stages)!=n:return None
            rates={name:F(k,t) for name,(t,k) in stages.items()};capacity=min(rates.values())
            trace="serial line capacity=min(parallel resources / per-resource processing time); rates per second"
            if t in ("which stage is the bottleneck","which station is the bottleneck","which is the bottleneck","bottleneck","bottleneck stage","bottleneck station"):
                bottleneck=[k for k,v in rates.items() if v==capacity]
                if len(bottleneck)!=1:return None
                name=bottleneck[0];hit=[i for i,c in enumerate(choices) if clean(c).removeprefix("the ").removesuffix(" stage").removesuffix(" station")==name]
                return (hit[0],"workflow_bottleneck",trace,name) if len(hit)==1 else None
            r=re.fullmatch(rf"(?:line |process |maximum |production )?capacity in {ITEM} per ({TIME})",t)
            if r:return _bind("workflow_capacity",trace,capacity,choices,"rate",r[1])
            r=re.fullmatch(rf"(?:actual |steady-state )?throughput in {ITEM} per ({TIME})",t)
            if r and demand is not None:return _bind("workflow_throughput",trace+"; min(demand,capacity)",min(capacity,demand),choices,"rate",r[1])
            r=re.fullmatch(rf"(?:cycle time at capacity|minimum steady-state cycle time) in ({TIME})",t)
            if r:return _bind("workflow_cycle_time",trace+"; inverse capacity",1/capacity,choices,"time",r[1])
            r=re.fullmatch(rf"(?:minimum processing time excluding waiting|total processing time per unit excluding waiting) in ({TIME})",t)
            if r:return _bind("workflow_processing_time","sum stage processing times per unit, excluding all queues",sum(dt for dt,k in stages.values()),choices,"time",r[1])
            r=re.fullmatch(rf"utilization of (?:the )?({NAME})",t)
            if r and demand is not None and r[1] in rates:
                return result("workflow_utilization",trace+"; actual throughput / stage capacity",min(demand,capacity)/rates[r[1]],choices,"rate",approximate=True)
        m=re.fullmatch(rf"(?:a|the) (?:batch process|machine) requires ({NUM}) ({TIME}) of setup time per batch and ({NUM}) ({TIME}) of processing time per {ITEM}[.;]\s*(?:each |the )?batch (?:contains|has) (\d{{1,7}}) {ITEM}[.;]\s*(?:what is|calculate|determine|find) (?:the )?(?:effective |average )?capacity in {ITEM} per ({TIME})",q)
        if m:
            setup=number(m[1])*T[m[2]];proc=number(m[3])*T[m[4]];n=int(m[5])
            if setup<0 or proc<=0 or n<=0:return None
            return _bind("workflow_batch_capacity","batch size/(setup time + batch size*unit processing time)",F(n,setup+n*proc),choices,"rate",m[6])
    except (ValueError,ZeroDivisionError,OverflowError):return None
    return None
