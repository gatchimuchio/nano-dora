# SPDX-License-Identifier: Apache-2.0
"""Reference-bound chronological, categorical and quantitative reasoning."""
from . import chronology_memory, taxonomy_memory, quantity_comparison_memory, conditional_classification, relation_path_memory, relation_constraint_memory, reference_order_memory, source_quantity_aggregation, source_feature_memory, source_causal_path, source_affine_memory, source_feature_contrast, source_rule_chain, source_quantified_taxonomy, source_class_property, source_role_memory, source_role_join
from .reasoning_memory import unscoped

MODULES=(chronology_memory,taxonomy_memory,quantity_comparison_memory,conditional_classification,relation_path_memory,relation_constraint_memory,source_quantity_aggregation)


class 資料比較作用:
    名称="参照関係寄与:資料比較証明"

    def __init__(self,question,choices,records,session):
        self.question=question
        self.choices=tuple(choices)
        self.records={r.識別子:r for r in records}
        self.session=session
        parsed=tuple((m,r) for m in MODULES if (r:=m.request(question,self.choices)) is not None)
        # A numeric year can be a numeric datum. Only typed unambiguous
        # request shapes participate. The exact date grammar has priority.
        if len(parsed)==1 or parsed and parsed[0][0] is chronology_memory:
            self.module,self.request=parsed[0]
        elif parsed and parsed[-1][0] in (relation_constraint_memory,source_quantity_aggregation):
            self.module,self.request=parsed[-1]
        elif parsed and parsed[-1][0] is relation_path_memory and len(parsed[-1][1].steps)>1:
            self.module,self.request=parsed[-1]
        elif len(parsed)==2 and parsed[-1][0] is relation_path_memory:
            self.module,self.request=parsed[0]
        else:
            self.module=self.request=None
        self.order_request=reference_order_memory.request(question,self.choices)
        if self.module is None and self.order_request is not None:
            self.module,self.request=reference_order_memory,self.order_request
        self.feature_request=source_feature_memory.request(question,self.choices)
        if self.module is None and self.feature_request is not None:
            self.module,self.request=source_feature_memory,self.feature_request
        self.causal_request=source_causal_path.request(question,self.choices)
        if self.module is None and self.causal_request is not None:
            self.module,self.request=source_causal_path,self.causal_request
        self.contrast_request=source_feature_contrast.request(question,self.choices)
        if self.module is None and self.contrast_request is not None:
            self.module,self.request=source_feature_contrast,self.contrast_request
        self.affine_request=source_affine_memory.request(question,self.choices)
        self.quantified_request=source_quantified_taxonomy.request(question,self.choices)
        self.class_property_request=source_class_property.request(question,self.choices)
        if self.module is None and self.quantified_request is not None:
            self.module,self.request=source_quantified_taxonomy,self.quantified_request
        if self.module is None and self.class_property_request is not None:
            self.module,self.request=source_class_property,self.class_property_request
        self.role_request=source_role_memory.request(question,self.choices)
        self.role_join_request=source_role_join.request(question,self.choices)
        if self.module is None and self.role_request is not None:
            self.module,self.request=source_role_memory,self.role_request
        if self.module is None and self.role_join_request is not None:
            self.module,self.request=source_role_join,self.role_join_request
        self.rows={}
        self.previous=()
        self.path_asked=set()

    @property
    def applicable(self):
        return self.request is not None

    @property
    def queries(self):
        if not self.applicable:
            return ()
        req=self.request
        if self.module is chronology_memory and req.mode in {"first","last"}:
            return tuple(s+" event date" for s in sorted(req.targets))
        if self.module is source_quantity_aggregation:
            return tuple(s+" "+a for s,a in req.slots)
        if self.module is reference_order_memory and len(req.subjects)>1:
            return tuple(s+" "+req.relation for s in sorted(req.subjects))
        if self.module is quantity_comparison_memory and len(req.subjects)>1:
            return tuple(s+" "+req.attribute for s in sorted(req.subjects))
        return (req.query,)

    def 評価群(self,context,candidates):
        from minidora.模型 import 関係寄与
        if not self.applicable or context.現在.表層!=self.question:
            return {}
        refs=dict(self.records)
        if self.session:
            refs.update(self.session.records_by_id)
        active={r.識別子 for r in context.参照状態 if r.証拠利用可}&set(refs)
        module,req=self.module,self.request
        full,local=self._route(module,req,refs,active)
        if full is None and self.order_request is not None and module is quantity_comparison_memory:
            # Explicit order chains complement incomplete numerical comparisons;
            # the order reader also checks every observed numeric value.
            module,req=reference_order_memory,self.order_request
            self._schedule(module,req,projections_only=True)
            full,local=self._route(module,req,refs,active)
        if full is None and self.feature_request is not None and module is not source_feature_memory:
            module,req=source_feature_memory,self.feature_request
            self._schedule(module,req,projections_only=True)
            full,local=self._route(module,req,refs,active)
        if full is None and self.affine_request is not None:
            module,req=source_affine_memory,self.affine_request
            self._schedule(module,req,projections_only=True)
            full,local=self._route(module,req,refs,active)
        if full is None and self.contrast_request is not None and module is not source_feature_contrast:
            module,req=source_feature_contrast,self.contrast_request
            self._schedule(module,req,projections_only=True)
            full,local=self._route(module,req,refs,active)
        if full is None and self.module is conditional_classification:
            module,req=source_rule_chain,self.request
            self._schedule(module,req,projections_only=True)
            full,local=self._route(module,req,refs,active)
        if full is None and self.quantified_request is not None and module is not source_quantified_taxonomy:
            module,req=source_quantified_taxonomy,self.quantified_request
            self._schedule(module,req,projections_only=True)
            full,local=self._route(module,req,refs,active)
        if full is None and self.class_property_request is not None and module is not source_class_property:
            module,req=source_class_property,self.class_property_request
            self._schedule(module,req,projections_only=True)
            full,local=self._route(module,req,refs,active)
        if full is None and self.role_request is not None and module is not source_role_memory:
            module,req=source_role_memory,self.role_request
            self._schedule(module,req,projections_only=True)
            full,local=self._route(module,req,refs,active)
        if full is None and self.role_join_request is not None and module is not source_role_join:
            module,req=source_role_join,self.role_join_request
            self._schedule(module,req,projections_only=True)
            full,local=self._route(module,req,refs,active)
        if not full or not local or local[0]!=full[0]:
            return {}
        # Retain established typed proof precedence. A newly added module
        # cannot replace a fact, relation or calculation already observed by
        # an earlier capability in the same context.
        if any(a.評価群(context,candidates) for a in self.previous):
            return {}
        i,witnesses=local
        trace=(f"module={module.__name__}; operation={req.mode}",
               *(f"{w.source}: {w.span}" for w in witnesses))
        return {cid:関係寄与(self.名称,1,trace) for cid,c in candidates
                if c.証拠利用可 and c.表層==self.choices[i]}


    def _schedule(self,module,req,observations=(),projections_only=False):
        if not self.session or self.session.config.外部通信:
            return
        if module not in (relation_path_memory,relation_constraint_memory,reference_order_memory,source_feature_memory,source_causal_path,source_affine_memory,source_feature_contrast,source_rule_chain,source_quantified_taxonomy,source_class_property,source_role_memory,source_role_join):
            return
        from .source_frame_index import Projection, projections
        pending=tuple(projections(module,req))
        if module is self.module:
            self.path_asked.update(pending)
            pending=()
        if not projections_only and hasattr(module,"missing"):
            base={reference_order_memory:"order",source_feature_memory:"feature",source_causal_path:"causal",source_affine_memory:"affine",source_rule_chain:"condition",source_quantified_taxonomy:"quantified-class",source_class_property:"class-property",source_role_join:"role-value",source_role_memory:"role-value"}.get(module,"relation-path")
            pending+=tuple(Projection(base+"-inverse" if inverse else base,node,rel)
                           for node,rel,inverse in module.missing(req,observations))
        for projection in pending:
            if projection not in self.path_asked:
                self.session.frame_projections.append(projection)
                self.path_asked.add(projection)

    def _route(self,module,req,refs,active):
        for k,r in refs.items():
            key=module,k
            if key not in self.rows:
                self.rows[key]=tuple(module.parse(k,r.内容)) if unscoped(r) else ()
        observations=tuple(o for k in refs for o in self.rows[module,k])
        full=module.select(req,observations)
        if full is None:
            self._schedule(module,req,observations)
            return None,None
        local=module.select(req,tuple(o for k in active for o in self.rows[module,k]))
        return full,local
