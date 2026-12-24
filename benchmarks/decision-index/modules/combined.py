"""Apply independent evidence producers to one unlabelled task.

The caller can tag a dataset for reporting. That tag, row identifiers, other
items, tool execution and target files are not part of this interface.
"""
from __future__ import annotations

from .capability import SCOPES, _plugin
from .evidence import Evidence
from . import native_tool_evidence


def _claims(question, choices, materials, kind):
    # Every plugin owns its own applicability check. A single contradictory
    # proposal is enough to preserve the original core answer.
    observed=False
    for domain in sorted(SCOPES):
        claim = _plugin(domain).propose(question, choices, materials, kind)
        if claim is not None:
            observed=True
            yield domain, claim
    # Preserve every existing verified observation and contradiction.
    # A native supplied-contract proof is an additional capability only
    # when none of the previously installed evidence producers applied.
    if not observed:
        claim=native_tool_evidence.propose(question,choices,materials,kind)
        if claim is not None:
            yield "native-tool-evidence",claim


def _merge(claims):
    if not claims or len({p.index for _, p in claims}) != 1:
        return None
    if len(claims) == 1:
        return claims[0][1]
    facts = tuple(f"{domain}.{p.rule}: {fact}" for domain, p in claims for fact in p.facts)
    return Evidence(claims[0][1].index, "combined.agreement", facts)


def propose(question, choices, materials, kind):
    return _merge(tuple(_claims(question, choices, materials, kind)))


def verify(question, choices, materials, kind, proof):
    if not isinstance(proof, Evidence) or type(proof.index) is not int:
        return False
    claims = tuple(_claims(question, choices, materials, kind))
    return (proof == _merge(claims) and all(
        (native_tool_evidence if domain=="native-tool-evidence" else _plugin(domain)).verify(
            question, choices, materials, kind, claim)
        for domain, claim in claims
    ))
