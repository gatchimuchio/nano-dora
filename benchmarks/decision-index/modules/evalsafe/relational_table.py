"""Source-bound, closed record and table operations.

Parse records and table cells independently of candidates. Only exact entity and
attribute bindings, typed comparisons, and complete table aggregates are
supported. Missing or ambiguously scoped facts never become a negative result.
No document state is retained between calls.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from fractions import Fraction
from hashlib import sha256
import json
import re

from modules.evidence import Evidence

_BLANK = re.compile(r"(?:_|-|\s){2,}|not (?:recorded|provided|available)|unknown|missing|blank", re.I)
_NUMBER = r"[+-]?(?:\d{1,3}(?:,\d{3}){1,7}|\d{1,24})(?:\.\d{1,16})?"
_UNITS = {
    "": ("number", Fraction(1)),
    "$": ("usd", Fraction(1)), "usd": ("usd", Fraction(1)), "dollar": ("usd", Fraction(1)), "dollars": ("usd", Fraction(1)),
    "%": ("ratio", Fraction(1, 100)), "percent": ("ratio", Fraction(1, 100)),
    "mm": ("length", Fraction(1, 1000)), "cm": ("length", Fraction(1, 100)), "m": ("length", Fraction(1)), "km": ("length", Fraction(1000)),
    "g": ("mass", Fraction(1, 1000)), "kg": ("mass", Fraction(1)),
    "s": ("duration", Fraction(1)), "sec": ("duration", Fraction(1)), "seconds": ("duration", Fraction(1)),
    "min": ("duration", Fraction(60)), "minutes": ("duration", Fraction(60)),
    "h": ("duration", Fraction(3600)), "hr": ("duration", Fraction(3600)), "hours": ("duration", Fraction(3600)),
    "day": ("duration", Fraction(86400)), "days": ("duration", Fraction(86400)),
}
_OP = r"greater than|more than|less than|equal to|the same as|at least|at most|higher than|lower than|before|after|exactly|over|under|above|below|equals?"
_BLOCK = re.compile(r"\b(?:if|unless|would|could|might|may|hypothetical|projected|estimated|approximately|about|except|assuming|either|or otherwise|not necessarily)\b")
_SUMMARY = re.compile(r"(?:grand |sub)?totals?|average|summary|subtotal|all (?:rows|items|entries)", re.I)


def _norm(s):
    return " ".join(s.casefold().replace("’", "'").split())


def _role(s):
    s = re.sub(r"^(?:the |a |an )", "", _norm(s).strip(" .?"))
    return s


def _missing(s):
    return not s.strip() or bool(_BLANK.fullmatch(_norm(s)))


def _quantity_parts(s):
    s = _norm(s)
    match = re.fullmatch(rf"(?P<currency>\$)?\s*(?P<n>{_NUMBER})\s*(?P<unit>[a-z]+|%)?", s)
    if not match or (match["currency"] and match["unit"]):
        return None
    unit = match["currency"] or match["unit"] or ""
    if unit not in _UNITS:
        return None
    dim, factor = _UNITS[unit]
    return dim, factor, Fraction(match["n"].replace(",", ""))


def _amount(s):
    v=_quantity_parts(s)
    return (v[0],v[1]*v[2]) if v is not None else None


def _date(s):
    # ISO dates alone have no day/month ambiguity.
    try:
        return date.fromisoformat(s) if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s) else None
    except ValueError:
        return None


@dataclass(frozen=True)
class Cell:
    line: int
    label: str
    value: str


@dataclass(frozen=True)
class Table:
    header: tuple[str, ...]
    rows: tuple[tuple[int, tuple[str, ...]], ...]
    line: int

    def column(self, key):
        return self.header.index(key) if key in self.header else None

    def cell(self, key, row):
        col = self.column(key)
        if col is None:
            return None
        matches = [(line, cells[col]) for line, cells in self.rows if _role(cells[0]) == row]
        return Cell(matches[0][0], key, matches[0][1]) if len(matches) == 1 else None

    def values(self, key):
        col = self.column(key)
        if col is None:
            return None
        return tuple(Cell(n, key, cells[col]) for n, cells in self.rows)


def _cells(line):
    if "|" in line:
        return tuple(x.strip() for x in line.strip().strip("|").split("|"))
    if "\t" in line:
        return tuple(x.strip() for x in line.strip("\r").split("\t"))
    return ()


def _tables(body):
    groups, rows = [], []
    for n, line in enumerate(body.splitlines(), 1):
        vals = _cells(line)
        if len(vals) >= 2:
            rows.append((n, vals))
        else:
            if rows:
                groups.append(rows)
            rows = []
    if rows:
        groups.append(rows)
    result = []
    for group in groups:
        if len(group) < 2:
            continue
        n, raw = group[0]
        header = tuple(_role(x) for x in raw)
        if len(set(header)) != len(header) or any(not x for x in header):
            return ()
        if any(len(vals) != len(header) for _, vals in group[1:]):
            return ()
        start = 2 if all(re.fullmatch(r":?-{3,}:?", x) for x in group[1][1]) else 1
        data = tuple(group[start:])
        ids = tuple(_role(row[0]) for _, row in data)
        # A summary row is not an independent record; do not double count it.
        if (not data or len(set(ids)) != len(ids) or
                any(not x or _SUMMARY.fullmatch(x) for x in ids)):
            return ()
        result.append(Table(header, data, n))
    return tuple(result)


def _fields(body):
    out = []
    for n, raw in enumerate(body.splitlines(), 1):
        if _cells(raw):
            continue
        m = re.fullmatch(r"\s*(?:[-*•]\s+)?([A-Za-z][A-Za-z0-9 &/().'_-]{0,80}):\s*(.*?)\s*", raw)
        if m and len(m[2]) <= 240:
            out.append(Cell(n, _role(m[1]), m[2]))
    return tuple(out)


def _lookup(fields, key):
    hits = [f for f in fields if f.label == key]
    return hits[0] if len(hits) == 1 else None


def _usable(cell):
    return (cell is not None and len(cell.value)<=1024 and not _missing(cell.value) and
            not re.fullmatch(r"n/a|not applicable|pending|not assigned|none",_norm(cell.value)) and
            not _BLOCK.search(_norm(cell.value)))


def _comparison(op, left, right):
    if op in {"before", "after"}:
        a, b = _date(left), _date(right)
        if a is None or b is None:
            return None
        return a < b if op == "before" else a > b
    a, b = _amount(left), _amount(right)
    if a is None or b is None or a[0] != b[0]:
        if op in {"equal to", "the same as", "equals", "equal"} and a is None and b is None:
            # Exact textual equality is used only as equality, not as inference
            # about synonyms, omissions, substrings, or different word orders.
            return _norm(left) == _norm(right)
        return None
    x, y = a[1], b[1]
    if op in {"greater than", "more than", "higher than", "over", "above"}:
        return x > y
    if op in {"less than", "lower than", "under", "below"}:
        return x < y
    if op == "at least":
        return x >= y
    if op == "at most":
        return x <= y
    if op in {"equal to", "the same as", "exactly", "equals", "equal"}:
        return x == y
    return None


def _trace(*cells):
    return tuple(f"line={c.line}; field={c.label}; observed={c.value}" for c in cells)


def _direct(q, fields, tables):
    m = re.fullmatch(r"(?:what|which) (?:is|was) (?:the )?(?:(?:listed|recorded|reported|stated) )?(.+?)"
                     r"(?: (?:in|on) (?:the|this) (?:record|document|table|form|report))?", q)
    if not m:
        return None
    key = _role(m[1])
    if _BLOCK.search(key):
        return None
    form = re.fullmatch(r"(.+?) (?:for|of) (.+)", key)
    if form:
        found = [c for t in tables if (c := t.cell(_role(form[1]), _role(form[2]))) is not None]
        if found:
            if len(found) != 1 or not _usable(found[0]) or any(f.label==key for f in fields):
                return None
            return found[0].value, "table_cell", _trace(found[0])
    cell = _lookup(fields,key)
    if _usable(cell):
        return cell.value, "exact_field", _trace(cell)


def _boolean(q, fields, tables):
    # Conditions are not events. This grammar admits only current recorded
    # state, not instructions or hypothetical requirements.
    if _BLOCK.search(q):
        return None
    presence = re.fullmatch(r"(?:does|did) (?:the|this) (?:document|record|form|report|sheet|log|table)"
                            r" (?:include|contain|specify|list|record|show|provide) (?:the |a |an )?(.+)", q)
    if presence:
        cell = _lookup(fields,_role(presence[1]))
        if cell is None:
            return None
        if _missing(cell.value):
            return False, "explicit_blank", _trace(cell)
        if _usable(cell):
            return True, "explicit_present", _trace(cell)
        return None
    # A cell selector occupies the entire subject; values are not fetched
    # from unrelated records. Every relation has a positively bound value.
    m = re.fullmatch(rf"(?:(?:is|was) (?:the )?|(?:the )?)(.+?)(?: is| was)? (?:(not) )?({_OP}) (.+)", q)
    if not m:
        return None
    key, negation, op, operand = _role(m[1]), m[2], m[3], _role(m[4])
    def resolve(name):
        c = _lookup(fields,name)
        if any(f.label==name for f in fields):
            return c
        f = re.fullmatch(r"(.+?) (?:for|of) (.+)",name)
        if f:
            found=[c for t in tables if (c:=t.cell(_role(f[1]),_role(f[2]))) is not None]
            return found[0] if len(found)==1 else None
        return None
    a, b = resolve(key), resolve(operand)
    if not _usable(a):
        return None
    explicit_literal = re.fullmatch(r'["“]([^"”]+)["”]', operand)
    if b is not None:
        if not _usable(b) or (a.line, a.label)==(b.line,b.label):
            return None
        raw = b.value
    elif explicit_literal:
        raw = explicit_literal[1]
    elif _amount(operand) is not None or _date(operand) is not None:
        raw = operand
        # The pre-existing single-literal contract does not silently change
        # units. Unit conversion here is only for explicit record-to-record
        # comparison and table aggregation; keep the old literal boundary.
        av,bv=_quantity_parts(a.value),_quantity_parts(raw)
        if av is not None and bv is not None and av[:2]!=bv[:2]:
            return None
    else:
        return None
    truth = _comparison(op,a.value,raw)
    if (b is not None and truth is False and
            op in {"equal to","the same as","equals","equal"} and
            _amount(a.value) is None and _amount(raw) is None):
        # Different strings can be co-referential; do not infer inequality
        # unless the question actually provides a literal or typed operand.
        return None
    if truth is None:
        return None
    return truth != bool(negation), "typed_record_comparison", _trace(a,*([b] if b else []))+(f"relation={op}; right={raw}; negated={bool(negation)}",)


def _aggregate(q,tables):
    extrema = re.fullmatch(r"which (.+?) has the (highest|largest|greatest|lowest|smallest|least) (.+)",q)
    aggregate = re.fullmatch(r"what is the (total|sum|average|mean|maximum|minimum) (?:of (?:the )?)?(.+?)(?: in the table)?",q)
    if not (extrema or aggregate):
        return None
    key = _role(extrema[3] if extrema else aggregate[2])
    candidates = [t for t in tables if t.column(key) is not None
                  and (not extrema or _role(extrema[1])==t.header[0])]
    if len(candidates)!=1:
        return None
    table=candidates[0]
    cells=table.values(key)
    if not cells or not all(_usable(c) for c in cells):
        return None
    amounts=tuple(_amount(c.value) for c in cells)
    if any(v is None for v in amounts) or len({v[0] for v in amounts})!=1:
        return None
    dim=amounts[0][0]; nums=tuple(v[1] for v in amounts)
    facts=(f"table_header_line={table.line}; rows={len(nums)}",*_trace(*cells))
    if extrema:
        n=(max if extrema[2] in {"highest","largest","greatest"} else min)(nums)
        if nums.count(n)!=1:
            return None
        return table.rows[nums.index(n)][1][0], "table_extremum_entity", facts+(f"extremum={n}",)
    op=aggregate[1]
    value=(sum(nums,Fraction()) if op in {"total","sum","mean","average"} else
           max(nums) if op=="maximum" else min(nums))
    if op in {"mean","average"}:
        value/=len(nums)
    return (dim,value),"table_aggregate",facts+(f"operation={op}; result={value}; dimension={dim}",)


def _count(q,tables):
    m=re.fullmatch(rf"how many (.+?) (?:have|with) (?:a |an |the )?(.+?)(?: (?:that is|is))? ({_OP}) (.+)",q)
    if not m:
        return None
    identity,key,op,target = _role(m[1]),_role(m[2]),m[3],_role(m[4])
    found=[t for t in tables if t.header[0] in {identity,identity.removesuffix("s")} and key in t.header]
    if len(found)!=1:
        return None
    explicit=re.fullmatch(r'["“]([^"”]+)["”]',target)
    if explicit:
        target=explicit[1]
    elif _amount(target) is None and _date(target) is None:
        return None
    cells=found[0].values(key)
    if not cells or not all(_usable(c) for c in cells):
        return None
    truth=tuple(_comparison(op,c.value,target) for c in cells)
    if any(x is None for x in truth):
        return None
    return ("number",Fraction(sum(truth))),"table_condition_count",(
        *_trace(*cells),f"table_rows={len(cells)}; relation={op}; target={target}; matching={sum(truth)}")


def _rubric(q,fields,choices,labels):
    # A closed rubric with mutually exclusive explicit typed inequalities.
    # Every alternative must be evaluable from the same observed field;
    # vague, compound, or overlapping alternatives remain unresolved.
    m = re.fullmatch(r"(?:what|which) (?:score|rating|grade) (?:should be assigned|applies) (?:to|for) (?:the )?(.+)",q)
    if not m or any(_amount(label) is None or _amount(label)[0]!="number" for label in labels):
        return None
    key=_role(m[1]); cell=_lookup(fields,key)
    if not _usable(cell) or _amount(cell.value) is None:
        return None
    findings=[]
    for c in choices:
        desc=_norm(c.partition(":")[2]).rstrip(".")
        # The field, if mentioned, must be the exact field from the question.
        if desc.startswith(key+" is "):
            desc=desc[len(key)+4:]
        elif desc.startswith("is "):
            desc=desc[3:]
        p=re.fullmatch(rf"({_OP}) (.+)",desc)
        if not p or (truth:=_comparison(p[1],cell.value,p[2])) is None or _amount(p[2]) is None:
            return None
        findings.append((desc,truth))
    hits=[i for i,(_,truth) in enumerate(findings) if truth]
    if len(hits)!=1:
        return None
    return labels[hits[0]],"closed_typed_rubric",(*_trace(cell),*(f"criterion={desc}; holds={truth}" for desc,truth in sorted(findings)))


def _match(value, label, *, is_bool=False):
    if is_bool:
        return label in ({"true","yes"} if value else {"false","no"})
    parsed = _amount(label)
    if isinstance(value, tuple):
        return parsed == value
    known = _amount(value)
    if known is not None:
        return known == parsed
    return _norm(value)==label


def propose(question,choices,materials,kind):
    if (not isinstance(question,str) or not 1<=len(question)<=4096 or kind not in {"choice","noul","score"} or
            not isinstance(materials,(tuple,list)) or len(materials)!=1 or
            not isinstance(materials[0],dict) or not isinstance(choices,(tuple,list)) or
            not 2 <= len(choices) <= 256 or not all(isinstance(c,str) and 1<=len(c)<=10000 for c in choices)):
        return None
    body=materials[0].get("本文")
    if not isinstance(body,str) or not body or len(body)>200000:
        return None
    parts=tuple(c.partition(":") for c in choices)
    if any(not sep or not desc.strip() for _,sep,desc in parts):
        return None
    labels=tuple(_norm(label) for label,_,_ in parts)
    if len(set(labels))!=len(labels) or any(not l for l in labels):
        return None
    if kind=="noul" and set(labels)!={"true","false"}:
        return None
    if kind=="score" and any(not re.fullmatch(r"-?\d{1,14}(?:\.\d{1,8})?",l) for l in labels):
        return None
    q = _norm(question).rstrip(" .?")
    fields, tables = _fields(body),_tables(body)
    if kind == "noul":
        result = _boolean(q,fields,tables)
    else:
        # A score is accepted only when explicitly recorded as a score, not
        # automatically extrapolated from the words in its rubric.
        if kind=="score" and not re.search(r"\b(?:score|rating|grade)\b",q):
            return None
        result = _direct(q,fields,tables)
        if result is None:
            if kind=="choice":
                result = _aggregate(q,tables) or _count(q,tables)
            else:
                result = _rubric(q,fields,choices,labels)
    if result is None:
        return None
    value, rule, facts = result
    hits = [i for i,l in enumerate(labels) if _match(value,l,is_bool=kind=="noul")]
    if len(hits)!=1:
        return None
    witness=json.dumps([kind,question,sorted(choices),body],ensure_ascii=False)
    return Evidence(hits[0],"evalsafe.relational_table."+rule,
                    facts+("input_sha256="+sha256(witness.encode()).hexdigest(),))
