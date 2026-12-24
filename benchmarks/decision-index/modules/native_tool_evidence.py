# SPDX-License-Identifier: Apache-2.0
"""Bridge a generic supplied-tool contract proof to independent observations."""
from nanodora.tool_evidence import proof
from .evidence import Evidence


def propose(question,choices,materials,kind):
    if any(not isinstance(m,dict) or not {"識別子","本文"}<=set(m) for m in materials):
        return None
    result=proof(question,tuple(choices),tuple((m["識別子"],m["本文"]) for m in materials),kind)
    if result is None:
        return None
    i,trace=result
    return Evidence(i,"native-declared-tool-contract",trace)


def verify(question,choices,materials,kind,claim):
    return isinstance(claim,Evidence) and claim==propose(question,choices,materials,kind)
