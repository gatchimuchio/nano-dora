"""Finite table and repeated-record observations for supplied documents.

All records are compiled before an aggregate is evaluated. The table format
must establish a closed row inventory, named groups, numeric values and an
independent reconciliation total. Unrelated prose never supplies cell values.
"""
from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal as D
import re
from .records import _Q,_N,_CMP,_amount,_relation
from .typed_field_memory import norm

@dataclass(frozen=True)
class Cell:
    line:int
    group:str
    label:str
    count:int

@dataclass(frozen=True)
class CountLedger:
    cells:tuple[Cell,...]
    total:int
    total_line:int
    encodings:tuple[str,...]
    def aggregate(self,axis):
        if axis not in ("group","label"):raise ValueError("unknown axis")
        values=defaultdict(int)
        for c in self.cells:values[getattr(c,axis)]+=c.count
        return dict(values)
    def witness(self):
        return (f"total line={self.total_line};total={self.total};tally encodings={self.encodings}",
                *(f"line={c.line};group={c.group};label={c.label};count={c.count}" for c in self.cells))

def _key(s):
    return " ".join(norm(s).replace("-"," ").split())

def count_ledger(body):
    lines=body.splitlines()
    total=[(i,int(m[1].replace(",",""))) for i,s in enumerate(lines,1)
           if (m:=re.fullmatch(r"\s*total (?:pieces|items|units)(?: (?:sorted|counted|received))?\s*:\s*([0-9,]+)\s*",s,re.I))]
    if len(total)!=1:return
    limit,declared=total[0]
    cells=[];group=None;seen=set();start=None;encodings={"literal","groups-of-four-as-five"}
    # Explicitly delimited grouped count region.
    for i,s in enumerate(lines[:limit-1],1):
        text=s.strip()
        if start is None:
            if re.fullmatch(r"-{2,}[^-]*(?:groups|categories|classifications)[^-]*-{2,}",text,re.I):start=i
            continue
        if not text:continue
        h=re.fullmatch(r"([A-Z][A-Z0-9 /&-]*)(?:\s*\([^()]+\))?:",text)
        if h:
            group=_key(h[1])
            if group in seen:return
            seen.add(group);continue
        m=re.fullmatch(r"([a-z][a-z0-9 -]+?)\s*\.{2,}\s*([I|/ ]*)\s*\(\s*([0-9,]+)\s+(?:pcs|pieces|items|units)\s*\)",text,re.I)
        if not m or group is None:return
        label=_key(m[1]);tally=m[2].replace(" ","");count=int(m[3].replace(",",""))
        # All rows must agree with one encoding. Some transcribed tally
        # sheets omit the crossing fifth stroke in each completed group.
        # Numeric parentheses plus the independent total constrain the
        # interpretation; no per-row choice of encoding is permitted.
        if any(c not in "I|/" for c in tally):return
        groups=m[2].split()
        possible=set()
        if len(tally)==count:possible.add("literal")
        if groups and all(g=="IIII" for g in groups[:-1]) and re.fullmatch(r"I{1,4}",groups[-1]):
            low=5*(len(groups)-1)+len(groups[-1])
            # A final four-stroke group may be unfinished or the fifth
            # crossing stroke may be omitted. The declared count resolves
            # that ambiguity, subject to total reconciliation.
            if low<=count<=low+(groups[-1]=="IIII"):
                possible.add("groups-of-four-as-five")
        encodings &= possible
        if not encodings:return
        if any(c.group==group and c.label==label for c in cells):return
        cells.append(Cell(i,group,label,count))
    if not cells or len(seen)<2 or {c.group for c in cells}!=seen or sum(c.count for c in cells)!=declared:return
    return CountLedger(tuple(cells),declared,limit,tuple(sorted(encodings)))

def _lookup(label,values):
    k=_key(label)
    # "below-standard grade" and "below standard" are the same label
    # only because the otherwise explicit category suffix carries no value.
    keys={k,k.removesuffix(" grade"),k+" grade"}
    hits=[v for x,v in values.items() if x in keys]
    if len(hits)!=1:raise ValueError("ambiguous label")
    return hits[0]

def _count_query(q,ledger):
    values=ledger.aggregate("label")
    if re.fullmatch(r"(?:the )?total (?:piece|item|unit) count across all categories and grades is documented on the tally sheet",q):
        return True,"group_total_reconciled",ledger.witness()
    if m:=re.fullmatch(rf"(?:the )?([a-z -]+) count is recorded as (exactly|at least|at most|more than|less than) ({_Q}) (?:pieces|items|units)",q):
        a=_lookup(m[1],values);b=_amount(m[3])
        return _relation(m[2],a,b),"group_label_count",ledger.witness()+(f"aggregate={a};{m[2]}={b}",)
    if m:=re.fullmatch(r"(?:the (?:sheet|record|document) records that )?([a-z -]+?) (?:pieces|items|units) (?:are recorded as )?(outnumber|more numerous than|are more numerous than) ([a-z -]+?) (?:pieces|items|units)",q):
        a,b=_lookup(m[1],values),_lookup(m[3],values)
        return a>b,"group_label_order",ledger.witness()+(f"aggregate counts={a},{b}",)
    if m:=re.fullmatch(rf"(?:the )?total count of ([a-z -]+?) (?:pieces|items|units) across all (?:[a-z -]+?) groups represents ({_CMP}) ({_Q})% of the entire incoming lot",q):
        a=_lookup(m[1],values);b=_amount(m[3])
        if ledger.total<=0:return
        return _relation(m[2],a*100,b*ledger.total),"group_label_fraction",ledger.witness()+(f"numerator={a};percentage bound={b}",)
    if m:=re.fullmatch(r"the largest single category by (?:piece|item|unit) count contains (at least|more than|exactly) (twice|three times|four times) as many (?:pieces|items|units) as the smallest non-zero category",q):
        factor={"twice":2,"three times":3,"four times":4}[m[2]]
        # "category" can mean group, label or individual cell. The truth
        # must be invariant under all of these readings.
        possible=[list(ledger.aggregate(axis).values()) for axis in ("group","label")]+[[c.count for c in ledger.cells]]
        if not all(any(v>0 for v in vals) for vals in possible):return
        findings=[(max(vals),min(v for v in vals if v>0)) for vals in possible]
        verdicts={_relation(m[1],hi,factor*lo) for hi,lo in findings}
        if len(verdicts)==1:return verdicts.pop(),"group_extrema_ratio",ledger.witness()+(f"extrema across interpretations={findings};factor={factor}",)
    if m:=re.fullmatch(rf"({_CMP}|fewer than) ({_Q}) quality grades were used to classify (?:pieces|items|units) within at least one [a-z -]+ group",q):
        # Only rows explicitly identified as grades count; special handling
        # rows cannot be silently put into the grade hierarchy.
        groups=defaultdict(set)
        for c in ledger.cells:
            if c.label.endswith(" grade") or c.label.startswith("below standard"):
                groups[c.group].add(c.label)
        if not groups:return
        exists=any(_relation(m[1].replace("fewer than","less than"),len(v),_amount(m[2])) for v in groups.values())
        if exists:return True,"group_distinct_grades",ledger.witness()+(f"grade counts={sorted(map(len,groups.values()))}",)

@dataclass(frozen=True)
class Allocation:
    line:int
    option:str
    total:D
    amounts:tuple
    percentage:tuple[str,D]|None

def allocations(body):
    """An option inventory plus a complete role-allocation section.

    Totals must reconcile, and every declared option occurs once. Percent
    observations are attached to the explicitly named role in the same row.
    """
    lines=body.splitlines()
    heading=r"(?:monthly |annual )?(?:premium|cost|payment|contribution)(?: \([^\n]+\))?"
    starts=[i for i,s in enumerate(lines) if re.fullmatch(heading,norm(s))]
    if len(starts)!=1:return
    start=starts[0]
    sep=lambda s:bool(re.fullmatch(r"[-=]{3,}",s.strip()))
    declarations=set()
    for line in lines[:start]:
        if m:=re.fullmatch(r"option ([a-z0-9]+):\s*.+",norm(line)):
            declarations.add(m[1])
    if len(declarations)<2:return
    rows=[];seen=set()
    for i,line in enumerate(lines[start+1:],start+2):
        s=norm(line)
        if not s or sep(s):
            if rows:break
            continue
        m=re.fullmatch(rf"option ([a-z0-9]+):\s*\$({_N})(?:/(?:month|year))?\s*\(([^()]+)\)(?:\s*[-–—]\s*({_N})%\s+([a-z -]+))?",s)
        if not m or m[1] in seen:return
        parts=[]
        for piece in m[3].split("|"):
            a=re.fullmatch(rf"\s*([a-z -]+):\s*\$({_N})\s*",piece)
            if not a:return
            parts.append((_key(a[1]),_amount(a[2])))
        if len(parts)<2 or len(dict(parts))!=len(parts) or sum(x[1] for x in parts)!=_amount(m[2]):return
        share=None
        if m[4]:
            k=_key(m[5]).removesuffix(" contribution").removesuffix(" subsidy").removesuffix(" share")
            if k not in dict(parts) or _amount(m[2])<=0:return
            share=_amount(m[4])
            # Numerical precision of the stated percentage, including
            # integer rounding; presence does not demand exact decimals.
            precision=D(10)**(-len(m[4].partition(".")[2]))
            if abs(dict(parts)[k]*100/_amount(m[2])-share)>precision/2:return
            share=(k,share)
        rows.append(Allocation(i,m[1],_amount(m[2]),tuple(parts),share));seen.add(m[1])
    if seen!=declarations:return
    return tuple(rows)

def _allocation_query(q,rows):
    p=r"([a-z -]+?) (?:subsidy|contribution|share)"
    m=re.fullmatch(rf"for each option, the {p} is expressed as a percentage in addition to dollar amounts",q)
    if not m:m=re.fullmatch(rf"does the (?:premium|cost|payment|contribution) section state the {p} as a percentage for every option",q)
    if not m:return
    key=_key(m[1])
    if any(key not in dict(r.amounts) for r in rows):return
    if not all(r.percentage and r.percentage[0]==key for r in rows):return
    return True,"option_allocation_percentages",tuple(f"line={r.line};option={r.option};{key}={dict(r.amounts)[key]};total={r.total};percent={r.percentage[1]}" for r in rows)

def resolve(q,body):
    q=norm(q).rstrip(".?")
    try:
        if len(q)>300 or len(body)>150000:return
        if re.search(r"\b(?:count|counts|outnumber|numerous|grades|pieces|items|units)\b",q):
            ledger=count_ledger(body)
            if ledger:
                result=_count_query(q,ledger)
                if result:return result
        if re.search(r"\b(?:option|options)\b",q) and "percentage" in q:
            ledger=allocations(body)
            if ledger:return _allocation_query(q,ledger)
    except (ValueError,ArithmeticError,TypeError):return
