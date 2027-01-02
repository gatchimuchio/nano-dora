"""Apply independent evidence producers to one unlabelled task.

The caller can tag a dataset for reporting. That tag, row identifiers, other
items, tool execution and target files are not part of this interface.
"""
from __future__ import annotations

from .capability import SCOPES, _plugin
from .evidence import Evidence


def _native_propose(question,choices,materials,kind):
    """Bridge the installed generic contract module inside the sealed layout."""
    from nanodora.tool_evidence import proof
    if any(not isinstance(m,dict) or not {"識別子","本文"}<=set(m) for m in materials):
        return None
    result=proof(question,tuple(choices),tuple((m["識別子"],m["本文"]) for m in materials),kind)
    if result is not None:
        i,trace=result
        return Evidence(i,"native-declared-tool-contract",trace)
    from nanodora.finite_table_relations import prove
    from nanodora.tool_support import observe_tools
    refs=tuple((m["識別子"],m["本文"]) for m in materials)
    if observe_tools(question,refs) is not None:
        return None
    result=prove(question,tuple(choices),refs,kind)
    if result is not None:
        i,trace=result
        if prove(question,tuple(reversed(choices)),refs,kind)!=(len(choices)-1-i,trace):
            return None
        return Evidence(i,"native-finite-relations",trace)
    if prove(question,tuple(reversed(choices)),refs,kind) is not None:
        return None
    from nanodora.observed_record_relations import prove as observed
    result=observed(question,tuple(choices),refs,kind)
    if result is None:
        return None
    i,trace=result
    if observed(question,tuple(reversed(choices)),refs,kind)!=(len(choices)-1-i,trace):
        return None
    return Evidence(i,"native-observed-record-relations",trace)


def _native_verify(question,choices,materials,kind,claim):
    return isinstance(claim,Evidence) and claim==_native_propose(question,choices,materials,kind)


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
        claim=_native_propose(question,choices,materials,kind)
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
        (_native_verify(question, choices, materials, kind, claim)
         if domain=="native-tool-evidence" else
         _plugin(domain).verify(question, choices, materials, kind, claim))
        for domain, claim in claims
    ))
