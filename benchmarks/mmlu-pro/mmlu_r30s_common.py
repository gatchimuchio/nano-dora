# SPDX-License-Identifier: Apache-2.0
"""Typed declarations for independently authored science domains.

A row defines name, alias set, parent type, conjunction of distinguishable
observations and typed relations. The existing ScienceGraph validates the
record and performs the constrained evidence match; no answer ordering,
dataset metadata, or approximate vote is used.
"""
from mmlu_sci_concept import C, ScienceGraph


def make_graph(domain, rows):
    concepts = []
    for row in rows.strip().splitlines():
        if row.strip():
            name, aliases, parent, features, relations = row.strip().split("^")
            concepts.append(C(name, aliases, parent, features, relations))
    return ScienceGraph(domain, tuple(concepts))
