# SPDX-License-Identifier: Apache-2.0
"""有限表の関係演算。全行、型、列、選択条件を候補非依存に確定する。
Reference: OpenStax Introduction to Computer Science §8.3, relational databases.
No implicit joins, missing-value imputation, fuzzy matching or negative facts
from silence. The requested table is the sole closed domain.
"""
from fractions import Fraction
from datetime import date
import re
from .table_support import tables

_ATOM=r"[^;\n?]{1,100}"
_NUM=re.compile(r"([+-]?(?:\d{1,15}(?:\.\d{1,12})?|\.\d{1,12}))\s*([A-Za-z%°µ][A-Za-z0-9%°µ/ .^-]{0,30})?")
_CMP={"=":lambda a,b:a==b,"!=":lambda a,b:a!=b,">":lambda a,b:a>b,
      "<":lambda a,b:a<b,">=":lambda a,b:a>=b,"<=":lambda a,b:a<=b}
_MISSING={"","n/a","na","null","unknown","missing","-","—","?"}

def _key(s):
    return " ".join(s.casefold().split())

def _value(s):
    s=s.strip()
    if _key(s) in _MISSING:
        raise ValueError("unobserved cell")
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}",s):
        return ("date","",date.fromisoformat(s))
    m=_NUM.fullmatch(s)
    if m:
        return ("number",m[2] or "",Fraction(m[1]))
    return ("text","",_key(s))

def _condition(a,b,op):
    if a[:2]!=b[:2] or (a[0]=="text" and op not in ("=","!=")):
        raise ValueError("incompatible types")
    return _CMP[op](a[2],b[2])

def _numeric(values):
    if not values or any(x[0]!="number" or x[:2]!=values[0][:2] for x in values):
        raise ValueError("incompatible or empty numeric column")
    return [x[2] for x in values],values[0][1]

def _rowset(table):
    headers=tuple(_key(x) for x in table.headers)
    if len(set(headers))!=len(headers):
        raise ValueError("ambiguous columns")
    return headers,[tuple(_value(c) for c in row.cells) for row in table.rows]

def _filters(expr,headers,rows):
    if not expr:
        return list(range(len(rows)))
    conditions=[]
    for clause in re.split(r"\s+and\s+",expr,flags=re.I):
        m=re.fullmatch(r"(.+?)\s*(>=|<=|!=|=|>|<)\s*(.+)",clause)
        if not m or _key(m[1]) not in headers:
            raise ValueError("unsupported predicate")
        conditions.append((headers.index(_key(m[1])),m[2],_value(m[3])))
    if not 1<=len(conditions)<=8:
        raise ValueError("predicate bound")
    return [i for i,row in enumerate(rows)
            if all(_condition(row[col],v,op) for col,op,v in conditions)]

def _derive(question,table):
    q=question.strip().rstrip("?").strip()
    headers,rows=_rowset(table)
    m=re.fullmatch(r"(?:what is the |calculate the |find the )?(sum|total|mean|average|minimum|maximum|range|median|count|distinct count) of (.+?) in the table(?: where (.+))?",q,re.I)
    if m:
        op,col,flt=_key(m[1]),_key(m[2]),m[3]
        if col not in headers:
            return None
        selected=_filters(flt,headers,rows)
        vals=[rows[i][headers.index(col)] for i in selected]
        if op=="count":
            result=("number","",Fraction(len(vals)))
        elif op=="distinct count":
            result=("number","",Fraction(len(set(vals))))
        else:
            nums,unit=_numeric(vals)
            nums.sort()
            n=len(nums)
            value={"sum":lambda:sum(nums),"total":lambda:sum(nums),
                   "mean":lambda:sum(nums)/n,"average":lambda:sum(nums)/n,
                   "minimum":lambda:nums[0],"maximum":lambda:nums[-1],
                   "range":lambda:nums[-1]-nums[0],
                   "median":lambda:(nums[(n-1)//2]+nums[n//2])/2}[op]()
            result=("number",unit,value)
        return result,op,selected
    m=re.fullmatch(r"(?:how many rows|what is the number of rows) in the table(?: where (.+))?",q,re.I)
    if m:
        selected=_filters(m[1],headers,rows)
        return ("number","",Fraction(len(selected))),"row-count",selected
    m=re.fullmatch(r"(?:what is the |find the )?(.+?) in the table where (.+)",q,re.I)
    if m and _key(m[1]) in headers:
        selected=_filters(m[2],headers,rows)
        if len(selected)!=1:
            return None
        return rows[selected[0]][headers.index(_key(m[1]))],"projection",selected
    m=re.fullmatch(r"which (.+?) has the (highest|lowest) (.+?) in the table(?: where (.+))?",q,re.I)
    if m and _key(m[1]) in headers and _key(m[3]) in headers:
        selected=_filters(m[4],headers,rows)
        vals=[rows[i][headers.index(_key(m[3]))] for i in selected]
        nums,_=_numeric(vals)
        extreme=(max if _key(m[2])=="highest" else min)(nums)
        hits=[i for i,v in zip(selected,nums) if v==extreme]
        if len(hits)!=1:
            return None
        return rows[hits[0]][headers.index(_key(m[1]))],"arg-extremum",selected
    m=re.fullmatch(r"(?:what is the )?(difference|ratio) of (.+?) between (.+?) and (.+?) in the table by (.+)",q,re.I)
    if m and _key(m[2]) in headers and _key(m[5]) in headers:
        identity=headers.index(_key(m[5]))
        pairs=[[i for i,row in enumerate(rows) if row[identity]==_value(s)] for s in (m[3],m[4])]
        if any(len(p)!=1 for p in pairs):
            return None
        ix=[p[0] for p in pairs]
        nums,unit=_numeric([rows[i][headers.index(_key(m[2]))] for i in ix])
        if _key(m[1])=="ratio":
            return ("number","",nums[0]/nums[1]),"ratio",ix
        return ("number",unit,nums[0]-nums[1]),"difference",ix
    m=re.fullmatch(r"(?:is it true that )?all rows in the table satisfy (.+)",q,re.I)
    if m:
        selected=_filters(m[1],headers,rows)
        return ("text","","yes" if len(selected)==len(rows) else "no"),"universal",list(range(len(rows)))
    return None

def prove(question,choices,materials,kind="choice"):
    if kind!="choice" or not isinstance(question,str) or not 1<=len(materials)<=16 or not 2<=len(choices)<=32:
        return None
    if len(set(choices))!=len(choices) or any(not isinstance(k,str) or not isinstance(v,str) for k,v in materials):
        return None
    # An explicit table request must name exactly one table in the supplied state.
    observed=[(identifier,t) for identifier,raw in materials for t in tables(raw)]
    if len(observed)!=1:
        return None
    identifier,table=observed[0]
    if re.search(r"\b(?:sample|example|partial|excerpt|draft|hypothetical)\b",table.context,re.I):
        return None
    try:
        derived=_derive(question,table)
        if derived is None:
            return None
        value,op,ix=derived
        hits=[i for i,c in enumerate(choices) if _value(c)==value]
    except (ValueError,TypeError,ArithmeticError,OverflowError):
        return None
    if len(hits)!=1:
        return None
    trace=(identifier,"table-operation="+op,"header="+table.raw_header,
           "rows="+",".join(str(table.rows[i].line) for i in ix),
           "result="+str(value))
    return hits[0],trace

def inline_proof(question,choices):
    if not isinstance(question,str) or "\n" not in question:
        return None
    lines=question.strip().splitlines()
    return prove(lines[-1],choices,(("inline-table","\n".join(lines[:-1])),))
