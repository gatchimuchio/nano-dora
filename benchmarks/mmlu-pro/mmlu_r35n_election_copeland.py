# SPDX-License-Identifier: Apache-2.0
"""Compute copeland from a complete preference profile."""
from mmlu_r34n_constraints import guarded
from mmlu_r35n_election_support import choose
def score(ns,ps):
    return {a:sum((ps[a,b]>ps[b,a])-(ps[a,b]<ps[b,a]) for b in ns if b!=a) for a in ns}
@guarded
def infer(q,choices):return choose(q,choices,"copeland",score,"r35_election_copeland","copeland wins minus losses")
