# SPDX-License-Identifier: Apache-2.0
"""Historical year intervals and explicit directed attribution, in source scope."""
from dataclasses import dataclass
from datetime import date
import re
from .evidence_frames import entity, entities, sentences, Witness, norm

_YEAR = r"(?:(?:AD|CE)\s*)?\d{1,4}(?:\s*(?:BCE|BC|CE|AD))?"
_MONTHS = "january february march april may june july august september october november december".split()
_MON = "(?:" + "|".join(_MONTHS) + ")"
_DATE = rf"(?:{_MON}\s+\d{{1,2}},?\s+{_YEAR}|\d{{1,2}}\s+{_MON}\s+{_YEAR}|{_MON}\s+{_YEAR}|{_YEAR})"
_EVENTS = {
    "occurred": "occur", "took place": "occur", "happened": "occur",
    "began": "begin", "started": "begin", "ended": "end", "concluded": "end",
    "was founded": "found", "was established": "found",
    "was published": "publish", "was released": "release",
    "was enacted": "enact", "was adopted": "adopt", "was signed": "sign",
    "was born": "birth", "died": "death", "was discovered": "discover",
    "was invented": "invent", "was created": "create", "was completed": "complete",
    "was ratified": "ratify", "was elected": "elect",
}
_ACTIVE = {
    "founded": "found", "established": "found", "published": "publish",
    "wrote": "write", "authored": "write", "composed": "compose",
    "invented": "invent", "discovered": "discover", "proposed": "propose",
    "designed": "design", "developed": "develop", "created": "create",
    "introduced": "introduce", "directed": "direct", "painted": "paint",
}
_PASSIVE = {**{v: r for v, r in _ACTIVE.items() if v != "wrote"}, "written": "write"}
_EVENT_ALT = "|".join(sorted(_EVENTS, key=len, reverse=True))
_ACTIVE_ALT = "|".join(sorted(_ACTIVE, key=len, reverse=True))
_PASSIVE_ALT = "|".join(sorted(_PASSIVE, key=len, reverse=True))


@dataclass(frozen=True, order=True)
class DateRange:
    first: tuple[int,int,int]
    last: tuple[int,int,int]
    precision: str


def date_range(raw):
    s = norm(raw)
    m = re.fullmatch(rf"(?:(?P<month>{_MON})(?:\s+(?P<day>\d{{1,2}}),?)?\s+|"
                     rf"(?P<day2>\d{{1,2}})\s+(?P<month2>{_MON})\s+)?"
                     r"(?:(?P<prefix>ad|ce)\s*)?(?P<year>\d{1,4})(?:\s*(?P<era>bce|bc|ce|ad))?",s)
    if not m:
        return None
    year = int(m["year"])
    if not year or (m["prefix"] and m["era"] in {"bc","bce"}):
        return None
    year = 1-year if m["era"] in {"bc","bce"} else year
    mo = m["month"] or m["month2"]
    da = m["day"] or m["day2"]
    if not mo:
        return DateRange((year,1,1),(year,12,31),"year")
    month = _MONTHS.index(mo)+1
    from calendar import monthrange
    maxday = monthrange(year,month)[1]
    if not da:
        return DateRange((year,month,1),(year,month,maxday),"month")
    day = int(da)
    if not 1 <= day <= maxday:
        return None
    return DateRange((year,month,day),(year,month,day),"day")


@dataclass(frozen=True)
class Event:
    subject: str
    relation: str
    when: DateRange | None
    agent: str | None
    witness: Witness
    positive: bool = True


@dataclass(frozen=True)
class Query:
    mode: str
    relation: str
    targets: tuple[str,...]
    choices: tuple
    query: str


def parse(source,text):
    for s,span in sentences(text):
        w = Witness(source,span)
        positive=True
        # Preserve explicit negative past-event and agent propositions.
        # Negation is projected only through the recognized event grammar.
        if re.search(r"\bwas not\b", s, re.I):
            s=re.sub(r"\bwas not\b","was",s,flags=re.I)
            positive=False
        elif m:=re.fullmatch(r"(.+?) did not (occur|take place|happen|begin|start|end|conclude|die) (.+)",s,re.I):
            past={"occur":"occurred","take place":"took place","happen":"happened","begin":"began",
                  "start":"started","end":"ended","conclude":"concluded","die":"died"}
            s=m[1]+" "+past[norm(m[2])]+" "+m[3]
            positive=False
        if m := re.fullmatch(rf"(.+?)\s+({_EVENT_ALT})\s+(?:in|on)\s+({_DATE})", s, re.I):
            name,when=entity(m[1]),date_range(m[3])
            if name and when:
                yield Event(name,_EVENTS[norm(m[2])],when,None,w,positive)
            continue
        # In the same statement, bind both the agent and temporal qualifier.
        m=re.fullmatch(rf"(.+?)\s+was\s+({_PASSIVE_ALT})\s+by\s+(.+?)(?:\s+(?:in|on)\s+({_DATE}))?",s,re.I)
        if m:
            target,agent=entity(m[1]),entity(m[3])
            relation=_PASSIVE[norm(m[2])]
        else:
            m=re.fullmatch(rf"(.+?)\s+({_ACTIVE_ALT})\s+(.+?)(?:\s+(?:in|on)\s+({_DATE}))?",s,re.I)
            if not m:
                continue
            agent,target=entity(m[1]),entity(m[3])
            relation=_ACTIVE[norm(m[2])]
        when=date_range(m[4]) if m[4] else None
        if target and agent and (when or not m[4]):
            yield Event(target,relation,when,agent,w,positive)


def request(question,choices):
    q=norm(question).rstrip("?").strip()
    ch=tuple(choices)
    if len(ch)<2:
        return None
    # Role-bound who questions; no inference from a bare entity association.
    if m:=re.fullmatch(r"who (?:is|was) (?:the )?(author|founder|inventor|discoverer|creator|designer|composer|director) of (.+)",q):
        t=entity(m[2]); es=entities(ch)
        if t and es:
            rel={"author":"write","founder":"found","inventor":"invent","discoverer":"discover",
                 "creator":"create","designer":"design","composer":"compose","director":"direct"}[m[1]]
            return Query("agent",rel,(t,),es,t+" "+m[1])
    if m:=re.fullmatch(rf"who\s+({_ACTIVE_ALT})\s+(.+)",q):
        t=entity(m[2]); es=entities(ch)
        if t and es:
            return Query("agent",_ACTIVE[m[1]],(t,),es,t+" "+m[1])
    if m:=re.fullmatch(rf"(?:when|in (?:what|which) year|on (?:what|which) date)\s+(.+?)\s+({_EVENT_ALT})",q):
        t=entity(m[1]); ds=tuple(date_range(c) for c in ch)
        if t and all(ds) and len(set(ds))==len(ds):
            return Query("date",_EVENTS[m[2]],(t,),ds,t+" "+m[2]+" date")
    # Natural auxiliary order of questions.
    if m:=re.fullmatch(rf"(?:when|in (?:what|which) year|on (?:what|which) date)\s+was\s+(.+?)\s+({_PASSIVE_ALT}|born|enacted|adopted|signed|completed|ratified|elected|released)",q):
        t=entity(m[1]); ds=tuple(date_range(c) for c in ch)
        rel=_EVENTS.get("was "+m[2]) or _PASSIVE.get(m[2])
        if t and rel and all(ds) and len(set(ds))==len(ds):
            return Query("date",rel,(t,),ds,t+" "+m[2]+" date")
    if m:=re.fullmatch(r"(?:when|in (?:what|which) year) did (.+?) (occur|take place|happen|begin|start|end|conclude|die)",q):
        t=entity(m[1]); ds=tuple(date_range(c) for c in ch)
        rel={"occur":"occur","take place":"occur","happen":"occur","begin":"begin","start":"begin",
             "end":"end","conclude":"end","die":"death"}[m[2]]
        if t and all(ds) and len(set(ds))==len(ds):
            return Query("date",rel,(t,),ds,t+" "+m[2]+" date")
    if m:=re.fullmatch(rf"which(?: of (?:the following|these))?(?: [\w-]+)? ({_EVENT_ALT}) (first|last|earliest|latest)",q):
        es=entities(ch)
        if es:
            return Query("first" if m[2] in {"first","earliest"} else "last",_EVENTS[m[1]],es,es,"event chronology date")
    return None


def compatible(a,b):
    return max(a.first,b.first)<=min(a.last,b.last)


def intersection(rows):
    if not rows:
        return None
    start=max(x.when.first for x in rows)
    end=min(x.when.last for x in rows)
    return (start,end) if start<=end else None


def select(req,observations):
    relevant=tuple(o for o in observations if o.relation==req.relation and o.subject in req.targets)
    rows=tuple(o for o in relevant if o.positive)
    negatives=tuple(o for o in relevant if not o.positive)
    if any(p.subject==n.subject and ((p.agent and p.agent==n.agent and not n.when) or
            (p.when and n.when and p.when==n.when and (not n.agent or p.agent==n.agent)))
           for p in rows for n in negatives):
        return None
    if req.mode=="agent":
        hits={i for i,c in enumerate(req.choices) if any(o.agent==c for o in rows)}
        if len(hits)!=1:
            return None
        i=next(iter(hits))
        # Attribution is not modeled as a unique relation: multiple possible
        # candidate agents are rejected, and all supporting spans retained.
        return i,tuple(sorted({o.witness for o in rows if o.agent==req.choices[i]}))
    values={s:tuple(o for o in rows if o.subject==s and o.when) for s in req.targets}
    dates={s:intersection(v) for s,v in values.items()}
    if not all(dates.values()):
        return None
    if req.mode=="date":
        start,end=dates[req.targets[0]]
        match=[i for i,c in enumerate(req.choices) if c.first<=start<=end<=c.last]
        if len(match)!=1:
            return None
        i=match[0]
        # If another finer-grained choice intersects the witnessed range,
        # the alternatives cannot be distinguished at that precision.
        if any(j!=i and max(c.first,start)<=min(c.last,end) for j,c in enumerate(req.choices)):
            return None
    else:
        match=[]
        for i,c in enumerate(req.choices):
            start,end=dates[c]
            if all(c==s or (end<d[0] if req.mode=="first" else start>d[1]) for s,d in dates.items()):
                match.append(i)
        if len(match)!=1:
            return None
        i=match[0]
    return i,tuple(sorted({o.witness for v in values.values() for o in v}))
