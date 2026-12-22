# SPDX-License-Identifier: Apache-2.0
"""Typed argument observation for a fully explicit, single tool request.

No tool is called here. The parser consumes the request independently of
the proposed operation and the schema. An explicit assignment is not a
license to infer an omitted value, bind it to a different field, or treat
strings inside an argument as instructions.
"""
from dataclasses import dataclass
import json
import math
import re

_PREFIX = re.compile(
    r"^\s*(?:(?:can|could|would) you\s+)?(?:please\s+)?"
    r"(?:call|use|invoke|run|execute)\s+(?:the\s+)?(?:tool\s+)?"
    r"(?P<name>[A-Za-z_][A-Za-z0-9_.-]{0,127})\s+with\s+"
    r"(?:the\s+)?(?:following\s+)?(?:arguments|parameters|options)\s*:\s*",
    re.I,
)
_KEY = re.compile(r"[A-Za-z_][A-Za-z0-9_.-]{0,127}\s*=\s*")


def _pairs(items):
    out = {}
    for key, value in items:
        if key in out:
            raise ValueError("duplicate argument key")
        out[key] = value
    return out


def _reject_constant(value):
    raise ValueError("nonfinite JSON constant")


_DECODER = json.JSONDecoder(object_pairs_hook=_pairs, parse_constant=_reject_constant)


@dataclass(frozen=True)
class ExplicitCall:
    name: str
    # None marks malformed/ambiguous explicit syntax, not an absent request.
    arguments: dict | None


def _bounded_json(value, depth=0):
    if depth > 8:
        return False
    if isinstance(value, dict):
        return len(value) <= 256 and all(
            type(k) is str and _bounded_json(v, depth+1) for k,v in value.items()
        )
    if isinstance(value, list):
        return len(value) <= 256 and all(_bounded_json(v, depth+1) for v in value)
    if type(value) is float:
        return math.isfinite(value)
    return type(value) in (str,int,bool,type(None))


def _end(text):
    # One punctuation mark may terminate the request; no second clause.
    return text.strip() in ("",".","?","!")


def _assignments(text):
    result = {}
    while text:
        m = _KEY.match(text)
        if m is None:
            raise ValueError("expected explicit field assignment")
        key = m[0].split("=",1)[0].strip()
        if key in result or len(result) >= 256:
            raise ValueError("duplicate/excess argument")
        value,end = _DECODER.raw_decode(text,m.end())
        result[key]=value
        tail=text[end:].strip()
        if _end(tail):
            return result
        if not tail.startswith(",") or not tail[1:].strip():
            raise ValueError("expected assignment separator")
        text=tail[1:].lstrip()
    raise ValueError("empty assignment expression")


def observe_explicit_call(question):
    if not isinstance(question,str):
        return None
    match = _PREFIX.match(question)
    if not match:
        return None
    name=match["name"]
    payload=question[match.end():].strip()
    if not payload or len(payload)>100000:
        return ExplicitCall(name,None)
    try:
        if payload.startswith("{"):
            value,end=_DECODER.raw_decode(payload)
            if not isinstance(value,dict) or not _end(payload[end:]):
                raise ValueError("ambiguous object boundary")
        else:
            value=_assignments(payload)
        if not _bounded_json(value):
            raise ValueError("invalid argument structure")
        return ExplicitCall(name,value)
    except (ValueError,TypeError,RecursionError,OverflowError):
        return ExplicitCall(name,None)


def same_arguments(observed,proposed):
    """Exact typed JSON equality: bool is never a numeric argument."""
    if type(observed) is dict and type(proposed) is dict:
        return observed.keys()==proposed.keys() and all(
            same_arguments(observed[k],proposed[k]) for k in observed
        )
    if type(observed) is list and type(proposed) is list:
        return len(observed)==len(proposed) and all(
            same_arguments(a,b) for a,b in zip(observed,proposed)
        )
    if type(observed) in (int,float) and type(proposed) in (int,float):
        return observed==proposed
    return type(observed) is type(proposed) and observed==proposed
