# SPDX-License-Identifier: Apache-2.0
"""A document-reading capability: labelled fields are observed, not guessed.

The parser is candidate independent. A field value carries its original
source and line. Only a complete field name and an explicit value can
establish a relation; missing fields in an open document stay unobserved.
"""
from dataclasses import dataclass
import re
import unicodedata
from minidora.模型 import 関係寄与
from .table_support import tables

_FIELD=re.compile(r"^\s*(?:[-*]\s+)?(?P<name>[\w][\w /()&.-]{1,80})\s*:\s*(?P<value>[^\n]{1,300})\s*$")
_QUERY=re.compile(r"^(?:what (?:is|was)|which (?:is|was))\s+(?:the\s+)?(?P<field>[^?]{2,80})\??$",re.I)
_IDENTIFY=re.compile(r"^(?:is|was)\s+(?:the\s+)?(?P<field>[^?]{2,80}?)\s+(?P<connector>equal to|listed as|specified as|recorded as|stated as)\s+(?P<value>[^?]{1,300})\??$",re.I)
_EXISTS=re.compile(r"^(?:does (?:the )?(?:document|record|form|report|specification|notice|label)\s+(?:specify|state|list|include|identify)|is there)\s+(?:the |a |an )?(?P<field>[^?]{2,80})\??$",re.I)
_NULL=frozenset({"n/a","not applicable","not specified","not provided","not recorded","unknown","none","not available","—","-"})
_TABLE_SELECTOR=re.compile(r"^(?P<column>[^?\n]{2,80})\s+(?:for|where)\s+(?P<selector>[^?\n]{1,160})$", re.I)
_SCOPE=re.compile(r"\b(?:if|unless|when|proposed|draft|estimated|target|example|optional|previous|former|possible|hypothetical)\b",re.I)


def _normal(text):
    return " ".join(unicodedata.normalize("NFKC",text).strip().rstrip(".").casefold().split())


def _name(text):
    n=_normal(text)
    n=re.sub(r"\s+(?:in|on) the (?:document|record|form|report|notice|label)$","",n)
    return re.sub(r"^(?:the|a|an)\s+","",n)


@dataclass(frozen=True)
class FieldObservation:
    field:str
    value:str
    source:str
    line:int
    raw:str
    key:tuple[str,str]|None=None


def _valid_field(field):
    return bool(field and not _SCOPE.search(field) and _FIELD.fullmatch(field+': x'))


def inspect_document(source,text):
    table_rows=tables(text)
    row_lines={row.line for table in table_rows for row in table.rows}
    for i,line in enumerate(text.splitlines(),1):
        if i in row_lines:
            continue
        match=_FIELD.fullmatch(line)
        if not match:
            continue
        field,value=_name(match["name"]),_normal(match["value"])
        if not field or not value or _SCOPE.search(field) or _SCOPE.search(value):
            continue
        yield FieldObservation(field,value,source,i,line.strip())
    for table in table_rows:
        headers=tuple(_name(header) for header in table.headers)
        keys=tuple(_normal(row.cells[0]) for row in table.rows)
        # A first-column key establishes the row's subject only when it is
        # explicit and unique throughout this source table.
        if (_SCOPE.search(table.context) or not all(map(_valid_field,headers))
                or len(set(headers))!=len(headers) or len(set(keys))!=len(keys)
                or any(not key or key in _NULL or _SCOPE.search(key) for key in keys)):
            continue
        for key,row in zip(keys,table.rows):
            # Never detach a cell from a qualifier in another cell of the
            # same row, e.g. a draft or hypothetical state.
            if any(_SCOPE.search(cell) for cell in row.cells):
                continue
            for field,cell in zip(headers[1:],row.cells[1:]):
                value=_normal(cell)
                if value:
                    yield FieldObservation(field,value,source,row.line,
                                           table.raw_header+"\n"+row.raw,(headers[0],key))


@dataclass(frozen=True)
class FieldRequest:
    kind:str
    field:str
    value:str|None=None
    table_field:str|None=None
    selector:str|None=None


def _bind_field(raw):
    flat=_name(raw)
    flat=flat if _valid_field(flat) else ""
    if match:=_TABLE_SELECTOR.fullmatch(raw.strip()):
        column=_name(match["column"])
        selector=_normal(match["selector"])
        if _valid_field(column) and selector and not _SCOPE.search(selector):
            return flat,column,selector
    return flat,None,None


def parse_request(question):
    q=question.strip().rstrip("?")
    for regex,kind in ((_IDENTIFY,"equals"),(_EXISTS,"exists"),(_QUERY,"value")):
        if match:=regex.fullmatch(q):
            field,column,selector=_bind_field(match["field"])
            if not field and not column:
                return None
            return FieldRequest(kind,field,_normal(match["value"]) if kind=="equals" else None,
                                column,selector)
    return None


def _boolean(candidate):
    m=re.fullmatch(r"(yes|no|true|false)(?::.*)?",candidate.strip(),re.I|re.S)
    return None if m is None else m[1].lower() in {"true","yes"}


class 文書項目作用:
    名称="参照関係寄与:文書項目"

    def __init__(self,question,choices,records):
        self.question=question
        self.query=parse_request(question)
        self.choices=tuple(choices)
        self.records=tuple(records)
        self.fields=tuple(f for r in self.records for f in inspect_document(r.識別子,r.内容))

    def _matching_fields(self):
        if not self.query:
            return ()
        plain=tuple(f for f in self.fields if f.key is None and f.field==self.query.field)
        if not self.query.table_field:
            return plain
        selected=[]
        for f in self.fields:
            if f.key is None or f.field!=self.query.table_field:
                continue
            name,key=f.key
            # Match the whole row subject, optionally qualified by the exact
            # first-column header. No token overlap or substring inference.
            literals=(key, f"'{key}'", f'"{key}"')
            labels={v for literal in literals for v in (
                literal,f"{name} {literal}",f"{name} = {literal}",f"{name} is {literal}",
            )}
            if self.query.selector in labels:
                selected.append(f)
        if len({f.key for f in selected})>1:
            return ()
        return (*plain,*selected)

    @property
    def applicable(self):
        if not self.query:
            return False
        relevant=self._matching_fields() or (
            self.query.table_field and any(
                f.key is not None and f.field==self.query.table_field for f in self.fields))
        if not relevant:
            return False
        if self.query.kind in {"equals","exists"}:
            return all(_boolean(c) is not None for c in self.choices)
        return True

    def 評価群(self,context,candidates):
        if not self.applicable or context.現在.表層!=self.question:
            return {}
        field=self._matching_fields()
        values={f.value for f in field}
        if len(values)!=1:
            return {}
        actual=next(iter(values))
        def matches(candidate):
            if self.query.kind=="value":
                return actual not in _NULL and _normal(candidate)==actual
            if self.query.kind=="equals":
                # An unobserved value never refutes an asserted value.
                if actual in _NULL:
                    return False
                return _boolean(candidate)==(actual==self.query.value)
            return _boolean(candidate)==(actual not in _NULL)
        if sum(matches(c) for c in self.choices)!=1:
            return {}
        active={r.識別子 for r in context.参照状態 if r.証拠利用可}
        # A repeated value from another source cannot be invented into the
        # active evaluation context.
        evidence=tuple(f"{f.source}:line {f.line}: {f.raw}" for f in field if f.source in active)
        if not evidence:
            return {}
        return {cid:関係寄与(self.名称,1,evidence) for cid,c in candidates
                if c.証拠利用可 and matches(c.表層)}
