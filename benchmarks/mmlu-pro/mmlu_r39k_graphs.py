# SPDX-License-Identifier: Apache-2.0
"""R39K standard concept graphs across the fourteen subject domains.

Independent authored concept definitions use existing ScienceGraph semantics.
Dispatch selects by known whole subject/candidate identity; it does not decide
an answer. Reader inference and the pinned public proof gate remain unchanged.
"""
from collections import defaultdict
import re

from mmlu_concept_graph import _normal, _term
from mmlu_r39k_biology import G as biology
from mmlu_r39k_business import G as business
from mmlu_r39k_chemistry import G as chemistry
from mmlu_r39k_computer_science import G as computer_science
from mmlu_r39k_economics import G as economics
from mmlu_r39k_engineering import G as engineering
from mmlu_r39k_health import G as health
from mmlu_r39k_history import G as history
from mmlu_r39k_law import G as law
from mmlu_r39k_mathematics import G as mathematics
from mmlu_r39k_other import G as other
from mmlu_r39k_philosophy import G as philosophy
from mmlu_r39k_physics import G as physics
from mmlu_r39k_psychology import G as psychology

GRAPHS_R39K = (
    biology, business, chemistry, computer_science, economics, engineering,
    health, history, law, mathematics, other, philosophy, physics, psychology,
)

GRAPH_READERS = tuple(g.infer for g in GRAPHS_R39K)
_BY_TERM = defaultdict(set)
for i,g in enumerate(GRAPHS_R39K):
    for c in g.items:
        for identity in (c.name,*c.aliases):
            _BY_TERM[identity].add(i)

# Match terms on token boundaries so that a name appearing as a substring of a
# longer identifier does not spuriously create evidence.
_SUBJECTS = tuple((re.compile(r"(?<![\w-])"+re.escape(term)+r"(?![\w-])"),tuple(ids))
                  for term,ids in _BY_TERM.items())

def selected_graph_readers(question,choices):
    ids=set()
    for choice in choices:
        ids.update(_BY_TERM.get(_term(choice),()))
    q=_normal(question)
    for pattern,ii in _SUBJECTS:
        if pattern.search(q):
            ids.update(ii)
    return tuple(GRAPH_READERS[i] for i in sorted(ids))

def infer(question,choices):
    """Return a unique consistent new graph witness, or abstain."""
    witnesses = tuple(p for reader in selected_graph_readers(question,choices)
                      if (p:=reader(question,choices)) is not None)
    return witnesses[0] if witnesses and len({p[0] for p in witnesses})==1 else None
