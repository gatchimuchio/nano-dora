# SPDX-License-Identifier: Apache-2.0
"""Bounded declaration validation and explicit typed argument observation.

The caller's tool inventory is the sole schema source. This is a finite
validation subset, not an arbitrary JSON Schema resolver. No references,
network access, code execution, or candidate-based inference occur here.
See https://json-schema.org/understanding-json-schema/reference/ for the
constraint semantics. Existing tool contracts stay closed by default.
"""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import json
import math
import re

from .explicit_tool_bindings import same_arguments

_TYPES=frozenset({"string","integer","number","float","boolean","null","array","object","dict"})
_ANNOTATIONS=frozenset({"description","title","default","examples","example","format","deprecated",
                        "readOnly","writeOnly","$comment","$schema","$id"})
_COMBINE=("allOf","anyOf","oneOf")
_LIMITS=("minLength","maxLength","minItems","maxItems","minProperties","maxProperties",
         "minContains","maxContains")
_NUMERIC=("minimum","maximum","exclusiveMinimum","exclusiveMaximum","multipleOf")
_VALID=frozenset({"type","enum","const","nullable","not","if","then","else","properties",
                  "required","additionalProperties","propertyNames","dependentRequired",
                  "items","prefixItems","contains","uniqueItems","pattern",*_COMBINE,*_LIMITS,*_NUMERIC})


class _Invalid(ValueError):
    pass


def _budget(counter):
    counter[0]-=1
    if counter[0]<0:
        raise _Invalid("validation budget")


def _finite_number(v):
    return type(v) is int and v.bit_length()<=4096 or type(v) is float and math.isfinite(v)


def _json_value(v, depth=0):
    if depth>8:
        return False
    if type(v) is dict:
        return len(v)<=256 and all(type(k) is str and len(k)<=4096 and _json_value(x,depth+1)
                                  for k,x in v.items())
    if type(v) is list:
        return len(v)<=256 and all(_json_value(x,depth+1) for x in v)
    return (v is None or type(v) is bool or _finite_number(v)
            or type(v) is str and len(v)<=100000)


def _safe_pattern(raw):
    # A restricted regular language: atoms/character classes, fixed bounds,
    # at most one variable repetition. Reject groups, alternation, backrefs,
    # malformed classes and complex patterns rather than risking backtracking.
    if not isinstance(raw,str) or not 1<=len(raw)<=120:
        return None
    i=0
    variable=0
    while i<len(raw):
        ch=raw[i]
        if ch in "^$":
            if (ch=="^" and i!=0) or (ch=="$" and i!=len(raw)-1):
                return None
            i+=1
            continue
        if ch=="[":
            j=i+1
            if j<len(raw) and raw[j]=="^":
                j+=1
            while j<len(raw) and raw[j]!="]":
                if raw[j]=="[":
                    return None
                if raw[j]=="\\":
                    j+=1
                    if j>=len(raw) or raw[j] not in "dDsSwW-\\]":
                        return None
                j+=1
            if j>=len(raw) or j<=i+1:
                return None
            i=j+1
        elif ch=="\\":
            i+=1
            if i>=len(raw) or raw[i] not in "dDsSwW.\\-+?*[]{}()|^$":
                return None
            i+=1
        elif ch in "()|*+?{}]":
            return None
        else:
            i+=1
        if i<len(raw) and raw[i] in "*+?":
            variable+=1
            i+=1
        elif i<len(raw) and raw[i]=="{":
            m=re.match(r"\{(\d{1,3})(?:,(\d{0,3}))?\}",raw[i:])
            if not m or int(m[1])>256 or m[2] and (int(m[2])>256 or int(m[2])<int(m[1])):
                return None
            if m[2] is not None and m[2]!=m[1]:
                variable+=1
            i+=len(m[0])
        if variable>1:
            return None
    try:
        return re.compile(raw)
    except re.error:
        return None


def _schema_ok(s, depth, budget):
    _budget(budget)
    if depth>8:
        return False
    if type(s) is bool:
        return True
    if type(s) is not dict or len(s)>64 or any(
            not isinstance(k,str) or k not in _VALID|_ANNOTATIONS and not k.startswith("x-") for k in s):
        return False
    if "type" in s:
        kinds=s["type"] if type(s["type"]) is list else [s["type"]]
        if not kinds or len(kinds)>8 or not all(type(k) is str and k in _TYPES for k in kinds):
            return False
        if len(set(kinds))!=len(kinds):
            return False
    if "enum" in s and (type(s["enum"]) is not list or not 1<=len(s["enum"])<=256
                        or not all(_json_value(v) for v in s["enum"])):
        return False
    if "const" in s and not _json_value(s["const"]):
        return False
    for k in ("nullable","uniqueItems"):
        if k in s and type(s[k]) is not bool:
            return False
    for k in _LIMITS:
        if k in s and (type(s[k]) is not int or not 0<=s[k]<=100000):
            return False
    for lower,upper in (("minLength","maxLength"),("minItems","maxItems"),
                        ("minProperties","maxProperties"),("minContains","maxContains")):
        if lower in s and upper in s and s[lower]>s[upper]:
            return False
    for k in _NUMERIC:
        if k in s and not _finite_number(s[k]):
            return False
    if "multipleOf" in s and s["multipleOf"]<=0:
        return False
    if "pattern" in s and _safe_pattern(s["pattern"]) is None:
        return False
    if "properties" in s:
        props=s["properties"]
        if type(props) is not dict or len(props)>256 or not all(
                type(k) is str and _schema_ok(v,depth+1,budget) for k,v in props.items()):
            return False
    if "required" in s:
        req=s["required"]
        if type(req) is not list or len(req)>256 or not all(type(k) is str for k in req) or len(set(req))!=len(req):
            return False
    if "dependentRequired" in s:
        d=s["dependentRequired"]
        if type(d) is not dict or len(d)>256 or not all(type(k) is str and type(v) is list
                and len(v)<=256 and all(type(x) is str for x in v) for k,v in d.items()):
            return False
    for k in (*_COMBINE,"prefixItems"):
        if k in s:
            children=s[k]
            if type(children) is not list or not 1<=len(children)<=32 or not all(
                    _schema_ok(x,depth+1,budget) for x in children):
                return False
    for k in ("not","if","then","else","items","contains","additionalProperties","propertyNames"):
        if k in s and not _schema_ok(s[k],depth+1,budget):
            return False
    if ("then" in s or "else" in s) and "if" not in s:
        return False
    if ("minContains" in s or "maxContains" in s) and "contains" not in s:
        return False
    return True


def _kind(v,k):
    if k=="string": return type(v) is str
    if k=="integer": return type(v) is int
    if k in {"float","number"}: return _finite_number(v)
    if k=="boolean": return type(v) is bool
    if k=="null": return v is None
    if k=="array": return type(v) is list
    if k in {"dict","object"}: return type(v) is dict
    return False


def _enum_equal(a,b):
    # Preserve the existing declared-enum type identity (unlike a generic
    # numeric computation, a symbolic enumeration may distinguish forms).
    if type(a) is not type(b):
        return False
    if type(a) is list:
        return len(a)==len(b) and all(_enum_equal(x,y) for x,y in zip(a,b))
    if type(a) is dict:
        return a.keys()==b.keys() and all(_enum_equal(a[k],b[k]) for k in a)
    return a==b


def _check(v,s,depth,budget,closed=True):
    _budget(budget)
    if depth>8:
        raise _Invalid("validation depth")
    if type(s) is bool:
        return s
    raw=s.get("type")
    kinds=raw if type(raw) is list else [raw] if raw is not None else []
    if kinds and not (v is None and s.get("nullable") is True) and not any(_kind(v,k) for k in kinds):
        return False
    if "const" in s and not _enum_equal(v,s["const"]):
        return False
    if "enum" in s and not any(_enum_equal(v,x) for x in s["enum"]):
        return False
    for k in _COMBINE:
        if k in s:
            # A composition branch is an additional assertion, not a
            # standalone inventory. Only its own explicit extra-property
            # restriction closes the branch.
            values=[_check(v,x,depth+1,budget,False) for x in s[k]]
            if (k=="allOf" and not all(values) or k=="anyOf" and not any(values)
                    or k=="oneOf" and sum(values)!=1):
                return False
    if "not" in s and _check(v,s["not"],depth+1,budget,False):
        return False
    if "if" in s:
        branch="then" if _check(v,s["if"],depth+1,budget,False) else "else"
        if branch in s and not _check(v,s[branch],depth+1,budget,False):
            return False
    if type(v) is str:
        # Keep the established tool default (nonblank strings). A declared
        # literal or explicit zero minimum can authorize an empty string.
        if kinds and not v.strip() and not ("const" in s or "enum" in s or s.get("minLength")==0):
            return False
        if len(v)<s.get("minLength",0) or len(v)>s.get("maxLength",100000):
            return False
        if "pattern" in s:
            if len(v)>4096 or not _safe_pattern(s["pattern"]).search(v):
                return False
    if _finite_number(v):
        if (("minimum" in s and v<s["minimum"]) or ("maximum" in s and v>s["maximum"])
                or ("exclusiveMinimum" in s and v<=s["exclusiveMinimum"])
                or ("exclusiveMaximum" in s and v>=s["exclusiveMaximum"])):
            return False
        if "multipleOf" in s:
            try:
                if Decimal(str(v))%Decimal(str(s["multipleOf"]))!=0:
                    return False
            except (InvalidOperation,ValueError,OverflowError):
                return False
    if type(v) is list:
        if len(v)<s.get("minItems",0) or len(v)>s.get("maxItems",256):
            return False
        if s.get("uniqueItems") and any(same_arguments(v[i],v[j]) for i in range(len(v)) for j in range(i)):
            return False
        prefix=s.get("prefixItems",[])
        for i,item in enumerate(v):
            item_schema=prefix[i] if i<len(prefix) else s.get("items",False if closed and "array" in kinds else True)
            if not _check(item,item_schema,depth+1,budget,True):
                return False
        if "contains" in s:
            count=sum(_check(item,s["contains"],depth+1,budget,False) for item in v)
            if not s.get("minContains",1)<=count<=s.get("maxContains",256):
                return False
    if type(v) is dict:
        if len(v)<s.get("minProperties",0) or len(v)>s.get("maxProperties",256):
            return False
        props=s.get("properties",{})
        if any(k not in v for k in s.get("required",[])):
            return False
        if any(k in v and any(x not in v for x in req) for k,req in s.get("dependentRequired",{}).items()):
            return False
        if "propertyNames" in s and not all(_check(k,s["propertyNames"],depth+1,budget,False) for k in v):
            return False
        default_extra=False if closed and ("properties" in s or "object" in kinds or "dict" in kinds) else True
        extra=s.get("additionalProperties",default_extra)
        for k,item in v.items():
            if not _check(item,props.get(k,extra),depth+1,budget,True):
                return False
    return True


def valid_value(value,schema):
    """Return only proved conformance; unknown or malformed constraints fail."""
    try:
        if not _json_value(value) or not _schema_ok(schema,0,[1024]):
            return False
        return _check(value,schema,0,[16384])
    except (_Invalid,ValueError,TypeError,RecursionError,OverflowError):
        return False


def extended_schema(schema, depth=0):
    """Keep the previous exact simple-type contract on its original domain."""
    if depth>8 or not isinstance(schema,dict):
        return True
    legacy={"type","enum","properties","required","items"}|_ANNOTATIONS
    if (not isinstance(schema.get("type"),str) or schema["type"] not in _TYPES-{"null"}
            or any(k not in legacy for k in schema)):
        return True
    if "properties" in schema:
        if type(schema["properties"]) is not dict or any(extended_schema(x,depth+1)
                for x in schema["properties"].values()):
            return True
    if "items" in schema and extended_schema(schema["items"],depth+1):
        return True
    return False


def observation_kind(spec):
    """One unambiguous non-null atomic type may guide natural role binding."""
    if not isinstance(spec,dict):
        return None
    kinds=spec.get("type")
    if type(kinds) is str:
        return kinds
    if type(kinds) is list:
        nonnull=[k for k in kinds if type(k) is str and k!="null"]
        if len(nonnull)==1 and all(type(k) is str and k in _TYPES for k in kinds):
            return nonnull[0]
    return None


def _pairs(items):
    result={}
    for k,v in items:
        if k in result:
            raise _Invalid("duplicate key")
        result[k]=v
    return result


def _constant(raw):
    raise _Invalid("nonfinite JSON")


_DECODER=json.JSONDecoder(object_pairs_hook=_pairs,parse_constant=_constant)
_JSON_START=re.compile(r'(?:"|\[|\{|[-+]?\d|true\b|false\b|null\b)',re.I)
_TAIL=re.compile(r"^(?:\s*$|\s*[,;]|\s*[.!?]\s*$)",re.I)


@dataclass(frozen=True)
class ExplicitSlots:
    values: dict
    conflicts: tuple[str,...]
    outer: str


def observe_named_slots(question, properties):
    """Observe bounded JSON literals assigned to declared field names.

    The parser does not accept a candidate value or tool response. Data
    inside an observed JSON value remains data, not a request instruction.
    Unquoted free prose is left to the earlier linguistic role observers.
    """
    if not isinstance(question,str) or len(question)>12000 or not isinstance(properties,dict):
        return ExplicitSlots({},(),question)
    names={}
    for key in properties:
        if not isinstance(key,str) or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.-]{0,127}",key):
            continue
        label=re.sub(r"(?<=[a-z])(?=[A-Z])"," ",key).replace("_"," ").casefold()
        for spelling in {key.casefold(),label}:
            names.setdefault(spelling,set()).add(key)
    unique={label:next(iter(keys)) for label,keys in names.items() if len(keys)==1}
    if not unique:
        return ExplicitSlots({},(),question)
    alternatives="|".join(re.escape(k) for k in sorted(unique,key=lambda k:(-len(k),k)))
    pattern=re.compile(r"(?<![\w./?&#'\"-])(?P<name>"+alternatives+r")\s*(?P<sep>[:=])\s*",re.I)
    values={}
    conflicts=set()
    spans=[]
    pos=0
    while m:=pattern.search(question,pos):
        key=unique[m["name"].casefold()]
        pos=m.end()
        if not _JSON_START.match(question,pos):
            continue
        structured=question[pos] in '"[{'
        if not structured:
            # A plain date/time or string role remains ordinary language;
            # do not read the first digits of such a value as a JSON number.
            if isinstance(properties[key],dict) and properties[key].get("type")=="string" or re.match(
                    r"\d{1,4}(?:[-/]\d{1,2}|:\d{2})",question[pos:]):
                continue
        try:
            value,end=_DECODER.raw_decode(question,pos)
            tail=question[end:]
            following=re.match(r"\s+and\s+",tail,re.I)
            if not _TAIL.match(tail) and not (following and pattern.match(question,end+following.end())):
                if m["sep"]==":" and not structured:
                    continue
                raise _Invalid("unbounded literal")
            if not _json_value(value) or not valid_value(value,properties[key]):
                raise _Invalid("unproved literal")
            if key in values:
                conflicts.add(key)
            else:
                values[key]=value
            spans.append((pos,end))
            pos=end
        except (ValueError,RecursionError,TypeError,OverflowError):
            conflicts.add(key)
    outer=question
    for first,last in reversed(spans):
        outer=outer[:first]+"[assigned value]"+outer[last:]
    # Do not lift assignments mentioned in a quoted narrative or example
    # outside the already observed JSON values into a request.
    if values and (re.search(r'["“”]',outer) or re.search(r"(?<!\w)'[^'\n]{1,200}'(?!\w)",outer)):
        return ExplicitSlots({},tuple(sorted(set(values)|conflicts)),question)
    return ExplicitSlots(values,tuple(sorted(conflicts)),outer)
