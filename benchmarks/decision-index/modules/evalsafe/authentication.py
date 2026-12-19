"""Document authentication fields. A blank signature differs from an actual signature.

These rules establish the content of a supplied record, not real-world identity
or authorization. No inference from an unrelated signature or absence of a word.
"""
from __future__ import annotations
import re
from datetime import date
from .records import _day
from .proof import _plain

_ROLE=r"[a-z]+(?: [a-z]+){0,3}"
_NAME=r"(?:[a-z]+(?:[.'’-][a-z]+)*\.?)(?: [a-z]+(?:[.'’-][a-z]+)*\.?){1,4}"
_DATE=r"(?:[a-z]{3,9} \d{1,2},? \d{4}|\d{4}-\d{2}-\d{2}|\d{1,2}/\d{1,2}/\d{2,4})"

def _fields(body,role):
    pattern=rf"^\s*{re.escape(role)} signature\s*:\s*(.*?)\s{{2,}}date\s*:\s*(.*?)\s*$"
    return [(n,m[1].strip(),m[2].strip()) for n,line in enumerate(body.lower().splitlines(),1)
            if (m:=re.fullmatch(pattern,line))]

def _valid_date(s):
    # Date presence does not require resolving month vs day; at least one
    # calendar-valid interpretation must exist, without inferring a century.
    if not re.fullmatch(_DATE,s):return False
    if "/" not in s:
        try:_day(s);return True
        except (ValueError,TypeError):return False
    x,y,z=map(int,s.split("/"))
    year=z if z>=100 else 2000+z
    for m,d in ((x,y),(y,x)):
        try:date(year,m,d);return True
        except ValueError:pass
    return False

def _sig(s):
    return bool(re.fullmatch(_NAME,s) and not re.search(r"\b(?:not|pending|unsigned|refused|signature|none|unknown|blank)\b",s))

def _blank(s):
    return bool(re.fullmatch(r"_{2,}|\[\s*\]|-{2,}",s))

def resolve(q,body):
    q=_plain(q)
    if m:=re.fullmatch(rf"does the ({_ROLE})['’]s signature appear on the form with a date indicating when they personally signed it\?",q):
        fields=_fields(body,m[1])
        if len(fields)==1:
            n,s,d=fields[0]
            if _sig(s) and _valid_date(d):
                return True,"authentication.signed_dated",(f"role={m[1]}",f"line={n}","signature=filled","date=valid")
            if _blank(s) or _blank(d):
                return False,"authentication.signed_dated",(f"role={m[1]}",f"line={n}","blank field")
    if m:=re.fullmatch(rf"does the form capture both the date the ({_ROLE}) signs and the date the ({_ROLE}) signs as separate fields\?",q):
        if m[1]==m[2]:return None
        left,right=_fields(body,m[1]),_fields(body,m[2])
        if len(left)==len(right)==1 and left[0][0]!=right[0][0] and all(_valid_date(x[2]) or _blank(x[2]) for x in (left[0],right[0])):
            return True,"authentication.separate_date_fields",(f"roles={m[1]},{m[2]}",f"lines={left[0][0]},{right[0][0]}","field presence only, not signature completion")
    # Documentary time comparison, with unique role sections and common date.
    if re.fullmatch(r"does the timestamped certification sequence indicate pilot review occurred after loadmaster signature\?",q):
        rows=[(n,_plain(s)) for n,s in enumerate(body.splitlines(),1) if s.strip()]
        lm=[n for n,s in rows if s=="loadmaster certification:"]
        pic=[n for n,s in rows if s=="pilot-in-command acknowledgment:"]
        if len(lm)==len(pic)==1 and lm[0]<pic[0]:
            a=[(n,m) for n,s in rows if lm[0]<n<pic[0] and (m:=re.fullmatch(rf"signature: ({_NAME}) time: ([0-2]\d)([0-5]\d)z",s))]
            b=[(n,m) for n,s in rows if pic[0]<n and (m:=re.fullmatch(rf"pic signature: ({_NAME}) time: ([0-2]\d)([0-5]\d)z",s))]
            ds=[(n,m[1]) for n,s in rows if n<lm[0] and (m:=re.search(r"\bdate: (\d{1,2} [a-z]{3} \d{4})$",s))]
            if len(a)==len(b)==len(ds)==1 and all(int(x[0][1][2])<24 for x in (a,b)):
                x,y=a[0][1],b[0][1];day,month,year=ds[0][1].split()
                if not _valid_date(f"{month} {day}, {year}"):return None
                mins=lambda t:60*int(t[2])+int(t[3])
                if not re.search(r"\b(?:next day|overnight|following day|revoked|rescinded)\b",_plain(body)):
                    return mins(y)>mins(x),"authentication.utc_chronology",(f"lines={a[0][0]},{b[0][0]}",f"common date_line={ds[0][0]}",f"utc_minutes={mins(x)},{mins(y)}")
