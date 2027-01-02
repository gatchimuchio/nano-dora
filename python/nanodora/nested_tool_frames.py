# SPDX-License-Identifier: Apache-2.0
"""明示された入れ子の引数束を閉じたスキーマで検証する。
JSON Schema object properties and required constraints; no tool execution.
No fabricated defaults, implicit role assignment, or permission inference.
"""
import json
import re
from .schema_contract import valid_value
from .tool_support import same_arguments

_PATH=r"[A-Za-z_][A-Za-z0-9_-]*(?:\.[A-Za-z_][A-Za-z0-9_-]*){0,7}"
def _pairs(pairs):
    d={}
    for k,v in pairs:
        if k in d:
            raise ValueError("duplicate key")
        d[k]=v
    return d

def _bad(_):
    raise ValueError("nonfinite JSON")

_DEC=json.JSONDecoder(object_pairs_hook=_pairs,parse_constant=_bad)

def compile_nested(question,tools):
    if not isinstance(question,str) or len(question)>4000:
        return None
    m=re.fullmatch(r"(?:please\s+)?(?:call|invoke|use)\s+(?:tool\s+)?([A-Za-z_][A-Za-z0-9_-]*)\s+with\s+(.+)",question.strip(),re.I|re.S)
    if not m or m[1] not in tools:
        return None
    tool=tools[m[1]]
    rest=m[2].strip()
    root={}
    paths=[]
    while rest and len(paths)<64:
        slot=re.match(r"("+_PATH+r")\s*=\s*",rest)
        if not slot:
            return None
        path=slot[1].split(".")
        try:
            value,end=_DEC.raw_decode(rest,slot.end())
        except (ValueError,RecursionError):
            return None
        obj=root
        schema=tool.schema
        for k in path[:-1]:
            props=schema.get("properties",{})
            schema=props.get(k)
            if not isinstance(schema,dict) or schema.get("type") not in ("object","dict"):
                return None
            if k not in obj:
                obj[k]={}
            if not isinstance(obj[k],dict):
                return None
            obj=obj[k]
        key=path[-1]
        if key not in schema.get("properties",{}) or key in obj:
            return None
        if any(path[:len(old)]==old or old[:len(path)]==path for old in paths):
            return None
        obj[key]=value
        paths.append(path)
        rest=rest[end:].strip()
        if not rest:
            break
        sep=re.match(r"(?:[,;]\s*(?:and\s+)?|\band\s+)",rest,re.I)
        if not sep:
            return None
        rest=rest[sep.end():].strip()
        if not rest:
            return None
    if rest or not any(len(p)>1 for p in paths) or not valid_value(root,tool.schema):
        return None
    return tool,root,tuple(sorted(".".join(p) for p in paths))

def assess(question,choices,tools):
    # Older complete requests and ambiguous existing ledgers retain precedence.
    from .schema_request_ledger import _parse
    from .schema_role_compiler import compile_request as old_compile
    from .structured_request_frames import compile_request as structured_compile
    if not isinstance(tools,dict) or not tools:
        return None
    if any(fn(question,t) is not None for t in tools.values()
           for fn in (_parse,old_compile,structured_compile)):
        return None
    compiled=compile_nested(question,tools)
    if compiled is None:
        return None
    tool,args,paths=compiled
    selected=[]
    for i,c in enumerate(choices):
        try:
            obj=json.loads(c,object_pairs_hook=_pairs,parse_constant=_bad)
        except (ValueError,TypeError,RecursionError):
            continue
        if (isinstance(obj,dict) and set(obj)=={"name","arguments"} and obj["name"]==tool.name
                and valid_value(obj["arguments"],tool.schema) and same_arguments(args,obj["arguments"])):
            selected.append(i)
    if len(selected)!=1:
        return None
    return selected[0],(tool.source,"declared="+tool.name,"nested-paths="+",".join(paths))
