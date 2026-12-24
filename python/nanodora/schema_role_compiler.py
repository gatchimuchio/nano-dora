# SPDX-License-Identifier: Apache-2.0
"""Compose tool-role observations from declaration frames and complete requests.

Every value is traced to an explicit named statement or a grammatical role
licensed by the supplied tool description. The request is consumed before
candidate comparison. Unlabelled strings require a declared value domain or
a proper-name/literal form; multiple parses, uncertain scope and competing
tool signatures remain unresolved. No benchmark data or service inventory.
"""
import re
from collections import defaultdict

from .schema_contract import observation_kind
from .explicit_tool_bindings import same_arguments

_CUES=("for","in","at","on","by","from","to","with","using","under","of","near","within")
_CUE_ALT="|".join(_CUES)
_ARTICLE=r"(?:(?:the|a|an|given|specified|provided|selected)\s+)*"
_ROLE_STATEMENT=r"(?:(?:my|our|the)\s+)?"
_SCOPE=re.compile(r"\b(?:if|unless|not|never|don't|cannot|maybe|perhaps|"
    r"either|or|instead|rather than|approximately|around|example|suppose|"
    r"hypothetical|pretend|imagine|at least|at most|between|more than|less than)\b",re.I)


def signature(prefix, name, description):
    """Recognize read interrogatives as well as explicit verb requests."""
    from .schema_request_ledger import _signature, _PREFIX
    if _signature(prefix,name,description):
        return True
    raw=_PREFIX.sub("",prefix.strip()).strip()
    # These are request grammar rewrites, not guessed actions for arbitrary
    # descriptions. The rewritten head must still match the declaration.
    for pat in (r"(?:what (?:is|are)|what['’]s|tell me(?: about)?|"
                r"i(?: am|['’]m) looking for|i(?: would like|['’]d like) to know)\s+(.+)",):
        if m:=re.fullmatch(pat,raw,re.I):
            return _signature("retrieve "+m[1],name,description)
    return False


def labels_for(properties):
    from .schema_request_ledger import _roles,_plain
    out=defaultdict(set)
    for label,key in _roles(properties).items():
        out[label].add(key)
    # A bare entity name may identify a declared name-valued field, but
    # must not stand in for an ID/code or another representation of it.
    for key,spec in properties.items():
        words=_plain(key).split()
        if (len(words)>1 and words[-1]=="name" and observation_kind(spec)=="string"
                and "enum" not in spec):
            alias=" ".join(words[:-1])
            competing=[k for k in properties if k!=key and
                _plain(k).split()[:len(words)-1]==words[:-1]]
            if not competing:
                out[alias].add(key)
    return {k:next(iter(v)) for k,v in out.items() if len(v)==1}


def declared_cues(tool,labels):
    """Bind a preposition only when its destination role is declared."""
    from .schema_request_ledger import _pattern,_plain
    if not labels:
        return {}
    pat=_pattern(labels)
    # Match a complete role phrase following the grammatical preposition.
    # Do not treat unrelated descriptive words as a slot alias.
    found=defaultdict(set)
    for m in re.finditer(r"\b("+_CUE_ALT+r")\s+"+_ARTICLE+
                         r"("+pat+r")(?![\w-])(?=\s*(?:[,.;:)]|$|\b(?:and|or|"
                         +_CUE_ALT+r")\b))",tool.description,re.I):
        key=labels.get(_plain(m[2]))
        if key:
            found[m[1].casefold()].add(key)
    return {cue:next(iter(keys)) for cue,keys in found.items() if len(keys)==1}


def _safe_schema(schema):
    return (len(schema.get("properties",{}))<=64 and not any(k in schema for k in
        ("oneOf","anyOf","allOf","if","then","else","not","dependentRequired",
         "dependentSchemas","patternProperties")))


def _value(raw,spec,implicit):
    from .schema_request_ledger import _value as typed
    s=raw.strip()
    if not s:
        return None
    vals=typed(s,spec)
    if len(vals)!=1:
        return None
    v=vals[0]
    if (implicit and isinstance(v,str) and not
            ({"enum","const","oneOf","format","pattern"} & spec.keys()) and
            not s.startswith(("'",'"'))):
        # Name/identifier shape is structural, never a list of known
        # cities or entities. Lowercase prose and unparsed constraints are
        # not accepted as an implicit free-text parameter.
        if not re.fullmatch(r"[A-Z0-9][\w'’.-]*(?:\s+[A-Z0-9][\w'’.-]*){0,9}",s):
            return None
    return (v,)


def _ledger(tool,values,labels,prefix):
    from .schema_request_ledger import Ledger
    props=tool.schema["properties"]
    missing=tuple(sorted(set(tool.schema.get("required",[]))-set(values)))
    if any("default" in props[k] for k in missing):
        return None
    return Ledger(tool,dict(values),missing,labels,prefix)


def _frame(question,tool,labels):
    """Enumerate complete, bounded parses of role-preposition tails."""
    from .schema_request_ledger import _pattern,_plain,_LINK
    props=tool.schema["properties"]
    cues=declared_cues(tool,labels)
    if not cues or not labels or len(labels)>192:
        return None
    text=question.strip().rstrip("?.!").strip()
    # Explicit scope, alternatives and quotations cannot be dropped by the
    # frame grammar. Literal quotes are supported by the existing ledger.
    if _SCOPE.search(text) or re.search(r'["“”;\n]',text):
        return None
    # Mark every apparent slot boundary (including repeated roles). A
    # declaration determines which of these are actual implicit frames.
    marker=re.compile(r"(?:\s*,\s*(?:and\s+)?|\s+and\s+|\s+)(?P<cue>"+
                      _CUE_ALT+r")\s+",re.I)
    positions=list(marker.finditer(text))
    if not positions or len(positions)>24:
        return None
    named=re.compile(_ARTICLE+r"(?P<label>"+_pattern(labels)+r")(?![\w-])",re.I)
    parsers=[]
    for m in positions:
        cue=m["cue"].casefold()
        pos=m.end()
        matches=[]
        if n:=named.match(text,pos):
            role=labels.get(_plain(n["label"]))
            if role:
                start=n.end()
                rest=text[start:].lstrip()
                start=len(text)-len(rest)
                if link:=re.match(_LINK,rest,re.I):
                    start+=link.end()
                if start<len(text):
                    matches.append((role,start,False))
        if cue in cues:
            matches.append((cues[cue],pos,True))
        parsers.append(tuple(matches))
    found=[]
    budget=512

    def visit(i,values,prefix):
        nonlocal budget
        budget-=1
        if budget<0 or len(found)>32:
            return
        for key,start,implicit in parsers[i]:
            if key in values:
                continue
            # Include the suffix as one value or consume another complete
            # frame. A typed value must occupy the whole selected span.
            for j in range(i+1,len(positions)+1):
                end=positions[j].start() if j<len(positions) else len(text)
                if end<=start:
                    continue
                raw=text[start:end].strip()
                if not raw:
                    continue
                # An unconsumed role or constraint may not become part of a
                # string. Typed proper names are validated separately.
                if "," in raw or re.search(r"\b(?:and|then|please)\b",raw,re.I):
                    continue
                v=_value(raw,props[key],implicit)
                if v is None:
                    continue
                new={**values,key:v[0]}
                if j==len(positions):
                    if result:=_ledger(tool,new,labels,prefix):
                        found.append(result)
                else:
                    visit(j,new,prefix)

    for i,m in enumerate(positions):
        prefix=text[:m.start()].strip()
        if signature(prefix,tool.name,tool.description):
            visit(i,{},prefix)
    if budget<0 or len(found)>32:
        return None
    unique=[]
    for row in found:
        if not any(row.prefix==x.prefix and row.missing==x.missing and
                   same_arguments(row.values,x.values) for x in unique):
            unique.append(row)
    return unique[0] if len(unique)==1 else None


def _discourse(question,tool,labels):
    """Join a single operation with separately stated argument-role facts."""
    from .schema_request_ledger import _parse,_pattern,_plain,_UNKNOWN
    props=tool.schema["properties"]
    if re.search(r'["“”;\n]',question):
        return None
    parts=re.split(r"(?<=[.!?])\s+",question.strip())
    if not 2<=len(parts)<=12:
        return None
    named=_pattern(labels)
    reqs=[]
    values={}
    unknown=set()
    for part in parts:
        raw=part.strip().rstrip("?.!").strip()
        if not raw:
            return None
        # Explicit observation, not mere mentioning a field in prose.
        m=re.fullmatch(_ROLE_STATEMENT+r"("+named+r")\s*(?:is|are|=|:)\s*(.+)",raw,re.I)
        if m:
            key=labels.get(_plain(m[1]))
            if key in values or key in unknown:
                return None
            if _UNKNOWN.fullmatch(m[2]):
                unknown.add(key)
                continue
            v=_value(m[2],props[key],False)
            if v is None:
                return None
            values[key]=v[0]
            continue
        if _SCOPE.search(raw):
            return None
        if row:=(_parse(raw,tool) or _frame(raw,tool,labels)):
            reqs.append(row)
        elif signature(raw,tool.name,tool.description):
            reqs.append(_ledger(tool,{},labels,raw))
        else:
            return None
    if len(reqs)!=1 or reqs[0] is None or not (values or unknown):
        return None
    req=reqs[0]
    if any(k in unknown or (k in values and not same_arguments(values[k],v))
           for k,v in req.values.items()):
        return None
    values.update(req.values)
    out=_ledger(tool,values,labels,req.prefix)
    if out is None or unknown-set(out.missing):
        return None
    return out


def compile_request(question,tool):
    """A bounded candidate-neutral compiler for one declared operation."""
    if not isinstance(question,str) or len(question)>4000 or not _safe_schema(tool.schema):
        return None
    props=tool.schema["properties"]
    labels=labels_for(props)
    if not labels or len(labels)>192 or any(k not in labels.values() for k in tool.schema.get("required",[])):
        return None
    if row:=(_discourse(question,tool,labels) or _frame(question,tool,labels)):
        return row
    text=question.strip().rstrip("?.!").strip()
    if (tool.schema.get("required") and not _SCOPE.search(text) and
            signature(text,tool.name,tool.description)):
        return _ledger(tool,{},labels,text)
    return None


def role_question(reply,ledger):
    """Complete natural clarification of precisely the unbound roles."""
    from .schema_request_ledger import _plain, _pattern
    if len(ledger.missing)!=1:
        return False
    text=reply.strip().rstrip("?! .")
    m=re.fullmatch(r"(?:what|which)\s+(?:the\s+|your\s+)?("+_pattern(ledger.labels)+
        r")\s+(?:should (?:i|we) use|do you (?:want|need|prefer)|"
        r"would you like (?:me|us) to use|are you (?:looking for|interested in)|"
        r"should be used)",text,re.I)
    return bool(m and ledger.labels.get(_plain(m[1]))==ledger.missing[0])
