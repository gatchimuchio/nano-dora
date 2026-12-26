# SPDX-License-Identifier: Apache-2.0
"""Abstract binary cellular state logic, with explicit complete acyclic models.

No named biological entities, biological implementation or interventions.
"""
import re
from itertools import product
from .bulk_observation_support import sections,fractions,request_unit,result
from .quantity_laws import _DIMLESS
from .finite_science_units import match
from .quantum_linear import _single

_N=r'[A-Za-z][A-Za-z0-9_]{0,16}'


def _rules(raw):
    rules={}
    for row in raw.split(';'):
        m=re.fullmatch(rf'\s*({_N})\s*=\s*(.*?)\s*',row)
        if not m or m[1] in rules:return None
        v=m[2]
        if re.fullmatch(_N,v) and v not in ('AND','OR','XOR','NOT'):op='ID';inputs=(v,)
        else:
            a=re.fullmatch(r'(AND|OR|XOR|NOT)\s*\(([^()]+)\)',v)
            if not a:return None
            op=a[1];inputs=tuple(x.strip() for x in a[2].split(','))
            if not inputs or len(inputs)>12 or not all(re.fullmatch(_N,x) for x in inputs) or len(inputs)!=len(set(inputs)):return None
            if (op=='NOT' and len(inputs)!=1) or (op!='NOT' and len(inputs)<2):return None
        rules[m[1]]=(op,inputs)
    return rules if 1<=len(rules)<=24 else None


def _evaluate(inputs,rules,override):
    state=dict(inputs)
    unresolved=dict(rules)
    # Validate topology against original dependencies before any override.
    schedule=[];known=set(state)
    while unresolved:
        ready=[k for k,(_,deps) in unresolved.items() if set(deps)<=known]
        if not ready:return None
        for k in ready:known.add(k);schedule.append((k,unresolved.pop(k)))
    for k,v in override.items():
        if k in state:state[k]=v
    for k,(op,deps) in schedule:
        vals=tuple(state[d] for d in deps)
        v={'ID':lambda:vals[0],'NOT':lambda:1-vals[0],'AND':lambda:int(all(vals)),
           'OR':lambda:int(any(vals)),'XOR':lambda:sum(vals)%2}[op]()
        state[k]=override.get(k,v)
    return state


def _assign(raw,partial=False):
    out={}
    for row in raw.split(','):
        m=re.fullmatch(rf'\s*({_N})\s*=\s*([01{"?" if partial else ""}])\s*',row)
        if not m or m[1] in out:return None
        out[m[1]]=None if m[2]=='?' else int(m[2])
    return out if 1<=len(out)<=20 else None


def find_biological_state_logic_models(question,choices):
    if not isinstance(question,str) or len(question)>5000 or not 2<=len(choices)<=26:return ()
    p=sections(question,('abstract binary cellular state model','binary cell-state logic model','abstract phenotype logic model'),
               ('input states','node rules'),('fixed node states',))
    if not p:return ()
    f,ask=p;inp=_assign(f['input states'],True);rules=_rules(f['node rules'])
    fixed=_assign(f['fixed node states']) if 'fixed node states' in f else {}
    if not inp or not rules or fixed is None or inp.keys()&rules.keys() or not fixed.keys()<=(inp.keys()|rules.keys()):return ()
    free=[k for k,v in inp.items() if v is None and k not in fixed]
    if len(free)>12:return ()
    label,u=request_unit(ask)
    m=re.fullmatch(r'(state|fraction of all input combinations with state 1|is state 1 necessary|is state 1 possible) (?:of|for) ('+_N+r')',label,re.I)
    if not m or m[2] not in (inp.keys()|rules.keys()):return ()
    states=[]
    for v in product((0,1),repeat=len(free)):
        x=dict(inp);x.update(zip(free,v));x.update({k:i for k,i in fixed.items() if k in inp})
        s=_evaluate(x,rules,fixed)
        if s is None:return ()
        states.append(s[m[2]])
    kind=m[1].casefold()
    trace=(f'inputs={inp}; explicit rules={rules}; fixed model nodes={fixed}; unconstrained inputs={free}',
           f'all {len(states)} input assignments evaluated in acyclic dependency order; output 1 count={sum(states)}')
    if kind=='state':
        if len(set(states))!=1:return ()
        val=states[0]
        aliases={'1','on','active'} if val else {'0','off','inactive'}
        return _single([i for i,c in enumerate(choices) if c.strip().rstrip('.').casefold() in aliases],
                       'acyclic_binary_state_unique_value',str(val),trace)
    if kind.startswith('is state'):
        if u is not None:return ()
        val=all(states) if 'necessary' in kind else any(states)
        aliases={'yes','true'} if val else {'no','false'}
        return _single([i for i,c in enumerate(choices) if c.strip().rstrip('.').casefold() in aliases],
                       'acyclic_binary_state_quantified_value',str(val),trace)
    val=result('acyclic_binary_state_uniform_assignment_fraction',sum(states)/len(states),_DIMLESS,'1',trace,u)
    return match(val,choices) if val else ()
