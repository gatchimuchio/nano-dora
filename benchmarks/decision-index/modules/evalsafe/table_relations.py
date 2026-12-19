"""Closed tabular comparison with explicit row/column binding.

A table is treated as a typed relation, not as a bag of tokens.
Only complete rectangular pipe-separated tables with unique row and column
identifiers qualify. Exact decimal arithmetic and known units are required.
"""
from __future__ import annotations

from decimal import Decimal
import re

from .proof import _plain, _seal

_NUM=r"[+-]?(?:\d{1,3}(?:,\d{3})+|\d{1,12})(?:\.\d{1,8})?"
_UNIT=r"(?:%|h|hrs?|hours?|kg|g|lb|lbs|m|cm|mm|km|l|ml|days?|minutes?|seconds?|units?)"


def _quantity(s):
    m=re.fullmatch(rf"(\$?)\s*({_NUM})(?:\s*({_UNIT}))?",s)
    if not m or m[1] and m[3]:return
    u=m[1] or m[3] or ""
    u={"hr":"h","hrs":"h","hour":"h","hours":"h","lbs":"lb","unit":"units",
       "day":"days","minute":"minutes","second":"seconds"}.get(u,u)
    return Decimal(m[2].replace(",","")),u


def _table(body):
    parts=[]
    current=[]
    for line in body.splitlines():
        if "|" in line and len(line)<4096:
            current.append(tuple(_plain(x) for x in line.strip().strip("|").split("|")))
        elif current:
            parts.append(current);current=[]
    if current:parts.append(current)
    if len(parts)!=1:return
    block=parts[0]
    if len(block)<3:return
    header=block[0]
    if len(header)<2 or not all(header) or len(set(header))!=len(header):return
    rows=block[1:]
    if all(re.fullmatch(r":?-{2,}:?",x) for x in rows[0]):rows=rows[1:]
    if not 2<=len(rows)<=256 or any(len(row)!=len(header) or not all(row) for row in rows):return
    if len({r[0] for r in rows})!=len(rows):return
    if any(re.search(r"\b(?:total|subtotal|average|mean|summary|estimate|projected)\b",r[0]) for r in rows):return
    return header,rows


def resolve(question,choices,body,kind):
    if kind not in ("choice","noul"):return
    q=_plain(question).rstrip("?.")
    parsed=_table(body)
    if not parsed:return
    header,rows=parsed
    fields=sorted(header[1:],key=len,reverse=True)
    label=r"(?:"+ "|".join(map(re.escape,fields))+r")"
    if kind=="choice":
        # "Which <row type> has the highest <column>?" Derive the
        # extremum from every table entry, not from the choice descriptions.
        m=re.fullmatch(rf"which {re.escape(header[0].removesuffix('s'))} (?:has|had|recorded|shows) (?:the )?(highest|lowest|largest|smallest|greatest|least) ({label})",q)
        if not m:return
        col=header.index(m[2])
        values=[_quantity(row[col]) for row in rows]
        if any(v is None for v in values) or len({v[1] for v in values})!=1:return
        end=(max if m[1] in ("highest","largest","greatest") else min)(v[0] for v in values)
        names=[row[0] for row,v in zip(rows,values) if v[0]==end]
        if len(names)!=1:return
        hits=[]
        for i,c in enumerate(choices):
            head,sep,tail=c.partition(":")
            if not sep:return
            if _plain(head)==names[0] and _plain(tail) in (names[0],names[0]+".",head.lower()):
                hits.append(i)
        if len(hits)==1:return _seal(question,choices,body,kind,(hits[0],"table.extremum",(f"column={m[2]}",f"extremum={end}",f"rows={len(rows)}")))
    else:
        m=re.fullmatch(rf"(?:the )?({label}) (?:for|of) (.+?) (?:is|was) (at least|at most|greater than|less than|exactly) (.+)",q)
        if not m:return
        found=[row for row in rows if row[0]==m[2]]
        if len(found)!=1:return
        actual=_quantity(found[0][header.index(m[1])]);limit=_quantity(m[4])
        if not actual or not limit or actual[1]!=limit[1]:return
        a,b=actual[0],limit[0]
        truth={"at least":a>=b,"at most":a<=b,"greater than":a>b,"less than":a<b,"exactly":a==b}[m[3]]
        hits=[i for i,c in enumerate(choices) if _plain(c.partition(":")[0])==str(truth).lower()]
        if len(hits)==1:return _seal(question,choices,body,kind,(hits[0],"table.threshold",(f"column={m[1]}",f"row={m[2]}",f"value={a}",f"bound={b}",f"relation={m[3]}")))
