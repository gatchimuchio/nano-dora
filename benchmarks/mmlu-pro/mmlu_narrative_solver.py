# SPDX-License-Identifier: Apache-2.0
"""Natural-language adapter to exact specialist models, without changing them."""
from mmlu_narrative_records import project
import mmlu_statement_models as statements
import mmlu_macro_equilibrium as macro
import mmlu_epidemiology_models as epidemiology
import mmlu_decision_models as decisions
import mmlu_managerial_costs as costing
import mmlu_financial_risk_metrics as finance
import mmlu_industrial_organization as industry
import mmlu_sampling_precision as sampling
import mmlu_inventory_planning as inventory
import mmlu_derivatives_exchange as derivatives

_MODELS=tuple(m for m in (statements,macro,epidemiology,decisions,costing,finance,industry,sampling,inventory,derivatives) if hasattr(m,"FIELDS"))

def infer(question,choices):
    matches=[]
    for model in _MODELS:
        r=project(question,model.FIELDS)
        if r is None:continue
        q=r.canonical()
        # The projected representation is only a witness to the original
        # input. All numeric values, directions, and target stay intact.
        p=model.infer(q,choices)
        if p is not None:
            matches.append((p[0],"narrative_"+p[1],"typed observation record: "+q+"; "+p[2],p[3]))
    if not matches or len({m[0] for m in matches})!=1:return None
    return matches[0]
