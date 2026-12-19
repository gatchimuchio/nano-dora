# SPDX-License-Identifier: Apache-2.0
"""Derive membership from an explicit typed list and its indentation.

No generic heading or unordered list establishes a fact. Only an explicit
classification header licenses the interpretation. Retain source span and
list item; nested items are not promoted without their own typed header.
"""
import re
from .fact_graph import Fact, _class, _norm, _atom

_HEADER = re.compile(r"^(?:the )?(?:(?:one|two|three|four|five|six|seven|eight|nine|ten|\d{1,2}) )?(?:major |main |principal |different |common )?(?:types|kinds|categories|examples) of (.+?) (?:are|include)\s*:\s*$",re.I)
_BULLET = re.compile(r"^([ \t]*)(?:[-*•]|\d+[.)])\s+(.{1,100})$")
_SCOPE = re.compile(r"\b(?:not|except|excluding|only|other than|hypothetical|possible|may|might|if|unless|alleged|fictional)\b",re.I)

def parse_enumeration(source,text):
    if len(text)>120000 or any(x in text for x in ('"','“','”')) or re.search(r'\b(?:hypothetical|fictional|suppose|imagine)\b',text,re.I):return ()
    lines=text.splitlines(); results=[]
    for i,line in enumerate(lines):
        header=line.strip()
        m=_HEADER.fullmatch(header)
        if not m or _SCOPE.search(header):continue
        cls=_class(m[1])
        if not _atom(cls):continue
        items=[]; seen=set(); bad=False; first_indent=None
        for raw in lines[i+1:]:
            if not raw.strip():
                # Blank lines between bullets are layout only.
                continue
            item=_BULLET.fullmatch(raw)
            if not item:break
            indent=len(item[1].expandtabs(4)); label=_norm(item[2].rstrip("."))
            if first_indent is None:first_indent=indent
            if indent<first_indent:bad=True;break
            # A nested list could describe examples, components, attributes,
            # or exclusions of its parent. Without a local typed header it
            # cannot automatically inherit the root class.
            if indent>first_indent:continue
            if _SCOPE.search(label) or not _atom(label) or len(items)>=64 or label in seen:
                bad=True;break
            seen.add(label)
            items.append((label,raw.strip()))
        if bad or not items:continue
        for label,raw in items:
            results.append(Fact(label,"member",cls,True,source,header+" | "+raw))
    return tuple(results)
