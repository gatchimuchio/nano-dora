# SPDX-License-Identifier: Apache-2.0
"""Exact typed access to independent reference frames.

A lexical postings intersection locates potential source passages. An
independent parser then checks the complete frame key. The cache contains
only immutable source parses, not questions, candidates or decisions.
"""
from collections import OrderedDict
from dataclasses import dataclass
from threading import RLock
from . import chronology_memory,taxonomy_memory,quantity_comparison_memory,conditional_classification,relation_path_memory,relation_constraint_memory,reference_order_memory,source_quantity_aggregation,source_feature_memory,source_causal_path,source_affine_memory,source_feature_contrast,source_rule_chain,source_quantified_taxonomy,source_class_property,source_role_memory,source_role_join
from .reasoning_memory import unscoped

_MODULES={"chronology":chronology_memory,"taxonomy":taxonomy_memory,
          "quantity":quantity_comparison_memory,"condition":conditional_classification,
          "relation-path":relation_path_memory,"relation-path-inverse":relation_path_memory,
          "order":reference_order_memory,"order-inverse":reference_order_memory,
          "feature":source_feature_memory,"feature-inverse":source_feature_memory,
          "causal":source_causal_path,"causal-inverse":source_causal_path,
          "affine":source_affine_memory,"affine-inverse":source_affine_memory,
          "quantified-class":source_quantified_taxonomy,"quantified-class-inverse":source_quantified_taxonomy,
          "class-property":source_class_property,"class-property-inverse":source_class_property,
          "role-value":source_role_memory,"role-value-inverse":source_role_memory}


@dataclass(frozen=True)
class Projection:
    route:str
    subject:str
    relation:str


def projections(module,request):
    if module is chronology_memory:
        return tuple(Projection("chronology",s,request.relation) for s in sorted(request.targets))
    if module is taxonomy_memory:
        return (Projection("taxonomy",request.subject,request.role),)
    if module is quantity_comparison_memory:
        return tuple(Projection("quantity",s,request.attribute) for s in sorted(request.subjects))
    if module in (conditional_classification,source_rule_chain):
        return (Projection("condition",request.category,"classification"),)
    if module is source_causal_path:
        a,b=request.anchors
        if request.mode=="causal-intermediate":
            return (Projection("causal",a,request.relation),Projection("causal-inverse",b,request.relation))
        route="causal-inverse" if request.mode=="common-cause" else "causal"
        return tuple(Projection(route,s,request.relation) for s in request.anchors)
    if module is source_affine_memory:
        return tuple(Projection(route,s,request.attribute) for s in request.subjects for route in ("affine","affine-inverse"))
    if module is source_quantified_taxonomy:
        return tuple(Projection(r,s,"quantified-class") for s in request.subjects
                     for r in ("quantified-class","quantified-class-inverse"))
    if module is source_class_property:
        return tuple(dict.fromkeys((
            *(Projection("class-property",s,"class-property") for s,_ in request.alternatives),
            *(Projection("class-property-inverse",f.object,"class-property") for _,fs in request.alternatives for f in fs))))
    if module is source_role_memory:
        if request.mode=="role-statement":
            return tuple(dict.fromkeys(Projection("role-value",request.topic,r) for r,b,p in request.constraints))
        route="role-value-inverse" if request.mode=="role-inverse" else "role-value"
        return (Projection(route,request.topic,request.relation),)
    if module is source_role_join:
        return tuple(Projection("role-value-inverse",b,r) for r,b,p in request.constraints)
    if module is source_feature_contrast:
        return tuple(Projection("feature",s,r) for s in request.subjects
                     for r in sorted({f.relation for fs in request.choices for f in fs}))
    if module is source_feature_memory:
        return tuple(Projection("feature-inverse",f.object,f.relation) for f in request.features)
    if module is source_quantity_aggregation:
        return tuple(Projection("quantity",s,a) for s,a in request.slots)
    if module is reference_order_memory:
        inverse=request.inverse if request.mode=="relative-order" else not request.inverse
        return tuple(Projection("order-inverse" if inverse else "order",s,request.relation)
                     for s in request.subjects)
    if module is relation_constraint_memory:
        return tuple(Projection("relation-path-inverse" if c.step.inverse else "relation-path",c.anchor,c.step.relation)
                     for c in request.constraints)
    if module is relation_path_memory:
        step=request.steps[0]
        return (Projection("relation-path-inverse" if step.inverse else "relation-path",request.anchor,step.relation),)
    return ()


def key(route,row):
    if route=="chronology":
        return row.subject,row.relation
    if route=="taxonomy":
        return row.subject,row.role
    if route=="quantity":
        return row.subject,row.attribute
    if route=="condition":
        return row.category,"classification"
    if route in {"feature","feature-inverse"}:
        return (row.subject if route=="feature" else row.object,
                "class" if row.relation=="subclass" else row.relation)
    if route in {"quantified-class","quantified-class-inverse"}:
        return (row.subject if route=="quantified-class" else row.object),"quantified-class"
    if route in {"class-property","class-property-inverse"}:
        return (row.subject if route=="class-property" else row.object),"class-property"
    if route in {"role-value","role-value-inverse"}:
        return (row.subject if route=="role-value" else row.object),row.relation
    if route in {"affine","affine-inverse"}:
        if isinstance(row,quantity_comparison_memory.Observation):
            return row.subject,row.attribute
        return (row.subject if route=="affine" else row.object),row.relation
    if route in {"relation-path","order","causal"}:
        return row.subject,row.relation
    if route in {"relation-path-inverse","order-inverse","causal-inverse"}:
        return row.object,row.relation
    raise ValueError("unknown frame route")


class SourceFrameIndex:
    def __init__(self,provider,tokens):
        self.provider=provider
        self.tokens=tokens
        self.cache=OrderedDict()
        self.lock=RLock()

    def rows(self,route,i):
        k=(route,i)
        with self.lock:
            if k in self.cache:
                self.cache.move_to_end(k)
                return self.cache[k]
        rec=self.provider.records[i]
        value=tuple(_MODULES[route].parse(rec.識別子,rec.内容)) if unscoped(rec) else ()
        with self.lock:
            self.cache[k]=value
            if len(self.cache)>4096:
                self.cache.popitem(last=False)
        return value

    def lookup(self,projection,limit):
        if projection.route not in _MODULES or not 1<=limit<=16:
            return ()
        terms=set(self.tokens(projection.subject))
        posts=[self.provider.postings.get(word,()) for word in terms]
        if not posts or any(not p for p in posts):
            return ()
        posts.sort(key=len)
        # Bound one local lookup; the ordinary BM25 fallback remains.
        if len(posts[0])>12000:
            return ()
        ids={i for i,_ in posts[0]}
        for posting in posts[1:]:
            ids.intersection_update(i for i,_ in posting)
        if len(ids)>2048:
            return ()
        matches=[]
        for i in sorted(ids):
            if any(key(projection.route,r)==(projection.subject,projection.relation)
                   for r in self.rows(projection.route,i)):
                matches.append(i)
                if len(matches)>limit:
                    # Never truncate conflicting exact subject frames.
                    return ()
        return tuple(self.provider.records[i] for i in matches)


class FrameProvider:
    名称="nanoDora独立資料フレーム索引"
    def __init__(self,provider,projection):
        self.provider,self.projection=provider,projection
    def 検索(self,query,limit):
        return self.provider.資料フレーム検索(self.projection,limit)
