# SPDX-License-Identifier: Apache-2.0
"""Fixed, non-content input shape categories for aggregate diagnostics.

Called after judgment. No strings from the request, field names, row
identities or choices are emitted. Categories do not participate in
inference or determine any evaluation score.
"""
import re

_NUMERIC=re.compile(r"^\s*[-+]?(?:\d+(?:\.\d+)?|\.\d+)(?:\s*(?:%|[a-zA-Z][\w /²³^-]{0,20}))?\s*$")
_CLAUSE=re.compile(r"\b(?:is|are|was|were|has|have|had|does|do|did|can|cannot|will|would|should|must)\b",re.I)
_BOOLEAN=re.compile(r"^(?:yes|no|true|false)(?:\s*[:.]|\s*$)",re.I)
_FORM={"choice":"format_choice","score":"format_score","noul":"format_noul","yes_no":"format_yes_no"}

def shapes(question,choices,kind):
    flags=[]
    flags.append("length_short" if len(question)<=100 else "length_medium" if len(question)<=400 else "length_long")
    pieces=tuple(p.strip() for p in re.split(r"(?<=[.!?])\s+|[\r\n]+",question.strip()) if p.strip())
    flags.append("multi_sentence" if len(pieces)>1 else "single_sentence")
    tail=pieces[-1] if pieces else ""
    match=re.match(r"^\s*(?:what|which|how|why|when|where|who|whom|is|are|was|were|does|do|did|can|could|will|would|should|has|have|had)\b",tail,re.I)
    head=match[0].strip().casefold() if match else ""
    if head in {"what","which","how","why"}:
        flags.append("question_"+head)
    elif head in {"when","where","who","whom"}:
        flags.append("question_when_where")
    elif head:
        flags.append("question_boolean")
    else:
        flags.append("question_other")
    options=tuple(c.strip() for c in choices)
    if options and all(_NUMERIC.fullmatch(c) for c in options):
        flags.append("choices_numeric")
    elif options and all(_BOOLEAN.match(c) for c in options):
        flags.append("choices_boolean")
    elif options and all(c.startswith(("{","[")) for c in options):
        flags.append("choices_structured")
    elif options and all(_CLAUSE.search(c) for c in options):
        flags.append("choices_clauses")
    elif options and all(len(c.split())<=8 and len(c)<=120 for c in options):
        flags.append("choices_short_phrases")
    else:
        flags.append("choices_mixed")
    if kind in _FORM:
        flags.append(_FORM[kind])
    return tuple(flags)
