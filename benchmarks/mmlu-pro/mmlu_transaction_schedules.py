# SPDX-License-Identifier: Apache-2.0
"""Finite database transaction schedule graph and recovery semantics."""
import re
from collections import defaultdict
from mmlu_model_support import clean,result

_OP=re.compile(r"([rw])\s*(\d+)\s*\(\s*([a-z][a-z0-9_]*)\s*\)|([ca])\s*(\d+)")
def schedule(raw):
    parts=re.split(r"\s*[,;]\s*|\s+",raw.strip())
    if not 1<=len(parts)<=120:raise ValueError("bounded schedule")
    ops=[]
    for term in parts:
        m=_OP.fullmatch(term)
        if not m:raise ValueError("unknown operation")
        ops.append((m[1] or m[4],int(m[2] or m[5]),m[3]))
    tx={i for k,i,x in ops}
    if len(tx)>12 or max(tx)>10000:raise ValueError("bounded transactions")
    seen=set();end={};edges=set();prior=defaultdict(list);writers={};readfrom=set();dirty=False;strict=True;aborted_read=False
    for pos,(kind,i,x) in enumerate(ops):
        if i in end:raise ValueError("operation after end")
        seen.add(i)
        if kind in ("c","a"):
            end[i]=(kind,pos)
            # An aborted writer is removed from current version; explicit abort
            # recovery would need older versions and is intentionally rejected.
            if kind=="a":raise ValueError("abort schedules require version history")
            continue
        for pk,j in prior[x]:
            if i!=j and (kind=="w" or pk=="w"):edges.add((j,i))
        prior[x].append((kind,i))
        source=writers.get(x)
        if source is not None and source!=i and source not in end:
            strict=False
            if kind=="r":dirty=True
        if kind=="r" and source is not None and i!=source:
            readfrom.add((source,i))
        if kind=="w":writers[x]=i
    # For recovery properties require explicit commit for every transaction.
    # Conflict serializability itself applies to incomplete read/write prefixes.
    complete=set(end)==tx
    recoverable=(all(end[u][1]<end[v][1] for u,v in readfrom) if complete else None)
    order=[];remaining=set(tx);orders=1
    while remaining:
        ready=sorted(i for i in remaining if not any(v==i and u in remaining for u,v in edges))
        if not ready:break
        if len(ready)>1:orders=2
        i=ready[0];order.append(i);remaining.remove(i)
    return tx,edges,order if not remaining else None,orders,recoverable,not dirty if complete else None,strict if complete else None

def infer(question,choices):
    q=clean(question)
    m=re.fullmatch(r"(?:database |transaction )?schedule\s*:\s*(.*?)\s*[.?;]\s*(.+)",q)
    if not m:return None
    try:
        tx,edges,order,norder,rec,cas,strict=schedule(m[1]);t=m[2]
        target=re.fullmatch(r"(?:is (?:this |the )?schedule |(?:determine|find) whether (?:the |this )?schedule is )(conflict[- ]serializable|recoverable|cascadeless|strict)",t)
        if target:
            k=target[1].replace("-"," ");v={"conflict serializable":order is not None,"recoverable":rec,"cascadeless":cas,"strict":strict}[k]
            if v is None:return None
            hits=[i for i,c in enumerate(choices) if clean(c) in (("yes","true") if v else ("no","false"))]
        elif re.fullmatch(r"(?:how many|find (?:the )?number of|what is (?:the )?number of) (?:distinct )?(?:directed )?(?:conflict |precedence )?(?:graph )?edges(?: in the precedence graph)?",t):
            return result("db_precedence_edge_count","one earlier→later edge for each pair of distinct transactions with read/write or write/write conflict on same item",len(edges),choices)
        elif re.fullmatch(r"(?:which|what) (?:is (?:a|the) )?(?:conflict[- ]equivalent )?serial order(?: is conflict[- ]equivalent to (?:this|the) schedule)?",t):
            if order is None:return None
            hits=[]
            for i,c in enumerate(choices):
                tokens=re.split(r"\s*(?:,|->|<|then)\s*|\s+",clean(c))
                ids=[]
                for token in tokens:
                    m=re.fullmatch(r"t?(\d+)",token)
                    if not m:break
                    ids.append(int(m[1]))
                if len(ids)!=len(tokens) or len(ids)!=len(tx) or set(ids)!=tx:continue
                index={x:i for i,x in enumerate(ids)}
                if all(index[u]<index[v] for u,v in edges):hits.append(i)
            if len(hits)!=1:return None
            return hits[0],"db_serial_order","test each proposed serial order against all conflict edges",str(sorted(edges))
        elif re.fullmatch(r"(?:which|what) (?:is (?:the )?strongest )?recovery (?:classification|property)(?: does (?:the|this) schedule satisfy)?",t):
            if rec is None:return None
            answer="strict" if strict else "cascadeless" if cas else "recoverable" if rec else "nonrecoverable"
            hits=[i for i,c in enumerate(choices) if clean(c).replace("non-recoverable","nonrecoverable")==answer]
        else:return None
        return (hits[0],"db_transaction_schedule","exact conflict graph and read-from/commit-order checks",str((sorted(edges),rec,cas,strict))) if len(hits)==1 else None
    except (ValueError,KeyError,OverflowError):return None
