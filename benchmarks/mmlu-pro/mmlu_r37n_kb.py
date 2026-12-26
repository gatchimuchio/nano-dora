# SPDX-License-Identifier: Apache-2.0
"""Composed typed knowledge, retaining all canonical and ambiguous identities."""
from functools import lru_cache
from mmlu_r37n_indexed_view import IndexedView
from mmlu_r32n_kb import term,R,V,ROLES,VERBS,WH,KIND
from mmlu_ontology_registry import GRAPHS,NEW_GRAPHS
from mmlu_r30_graphs import GRAPHS_R30
from mmlu_r31_graphs import GRAPHS_R31
from mmlu_r32_graphs import GRAPHS_R32
@lru_cache(maxsize=1)
def kb():
    from mmlu_r33_graphs import GRAPHS_R33
    from mmlu_r34_graphs import GRAPHS_R34
    from mmlu_r35_graphs import GRAPHS_R35
    from mmlu_r36_graphs import GRAPHS_R36
    from mmlu_r37_graphs import GRAPHS_R37
    return IndexedView((*GRAPHS,*NEW_GRAPHS,*GRAPHS_R30,*GRAPHS_R31,*GRAPHS_R32,*GRAPHS_R33,*GRAPHS_R34,*GRAPHS_R35,*GRAPHS_R36,*GRAPHS_R37))
