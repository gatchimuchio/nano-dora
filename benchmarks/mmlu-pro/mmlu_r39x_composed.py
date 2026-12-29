# SPDX-License-Identifier: Apache-2.0
"""Compose new R39 graph edges with the established typed knowledge base."""
from functools import lru_cache
import importlib
from mmlu_r37n_indexed_view import IndexedView
from mmlu_ontology_registry import GRAPHS,NEW_GRAPHS
from mmlu_r38k_graphs import GRAPHS_R38K
from mmlu_r38x_composed import infer as compose

@lru_cache(maxsize=1)
def kb():
    from mmlu_r39k_graphs import GRAPHS_R39K
    old=tuple(g for r in range(30,38) for g in getattr(importlib.import_module(f"mmlu_r{r}_graphs"),f"GRAPHS_R{r}"))
    return IndexedView((*GRAPHS,*NEW_GRAPHS,*old,*GRAPHS_R38K,*GRAPHS_R39K))

def infer(q,choices):
    return compose(q,choices,kb_get=kb,rule_prefix="r39_")
