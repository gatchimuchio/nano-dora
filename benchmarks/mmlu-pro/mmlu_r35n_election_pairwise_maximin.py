# SPDX-License-Identifier: Apache-2.0
"""Compute pairwise maximin from a complete preference profile."""
from mmlu_r34n_constraints import guarded
from mmlu_r35n_election_support import choose
def score(ns,ps):
    return {a:min(ps[a,b] for b in ns if b!=a) for a in ns}
@guarded
def infer(q,choices):return choose(q,choices,"pairwise maximin",score,"r35_election_pairwise_maximin","pairwise maximin winning votes")
