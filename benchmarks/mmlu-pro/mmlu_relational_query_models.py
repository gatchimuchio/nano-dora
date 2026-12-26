# SPDX-License-Identifier: Apache-2.0
"""Finite relational query evaluation with explicit set/bag semantics."""
from collections import Counter
import re
from mmlu_extended_model_support import *

def schema_and_rows(columns,raw):
    c=ids(columns)
    if not c or len(c)>20 or len(c)!=len(set(c)):raise ValueError("schema")
    if raw.strip()=="[]":return c,()
    r=matrix(raw)
    if len(r[0])!=len(c):raise ValueError("arity")
    return c,r

def infer(question,choices):
    q=clean(question)
    mat=rf"(?:{M}|\[\])"
    try:
        if m:=re.fullmatch(rf"(?:relational algebra|sql query) model with (set|bag) semantics:\s*r columns\s*=\s*({IDS})\s*;\s*r rows\s*=\s*({mat})\s*;\s*s columns\s*=\s*({IDS})\s*;\s*s rows\s*=\s*({mat})\s*[.;]\s*{ASK}(number of rows in (?:natural join|cross join|left outer natural join|union|intersection|difference r minus s))",q):
            mode=m[1];rc,r=schema_and_rows(m[2],m[3]);sc,s=schema_and_rows(m[4],m[5]);op=m[6].removeprefix("number of rows in ")
            R=Counter(r) if mode=="bag" else Counter(set(r));S=Counter(s) if mode=="bag" else Counter(set(s))
            if op in ("union","intersection","difference r minus s"):
                if set(rc)!=set(sc):return None
                S=Counter({tuple(row[sc.index(c)] for c in rc):n for row,n in S.items()})
                if op=="union" and mode=="set":v=len(R|S)
                elif op=="union":v=sum((R+S).values())
                elif op=="intersection":v=sum((R&S).values())
                else:v=sum((R-S).values())
            elif op=="cross join":v=sum(R.values())*sum(S.values())
            else:
                common=set(rc)&set(sc);v=0
                if op=="left outer natural join" and not common:return None
                for r,n in R.items():
                    matches=sum(k for s,k in S.items() if all(r[rc.index(c)]==s[sc.index(c)] for c in common))
                    v+=n*(max(1,matches) if op.startswith("left") else matches)
            return result("relational_query_count","evaluate complete typed relational operation preserving specified row multiplicities",v,choices)
        if m:=re.fullmatch(rf"(?:relational algebra|sql query) model with (set|bag) semantics:\s*r columns\s*=\s*({IDS})\s*;\s*r rows\s*=\s*({mat})\s*[.;]\s*{ASK}(number of rows after projection onto\s*({IDS})|number of rows after selection where ({ID})\s*(=|!=|<=|>=|<|>)\s*({NUM})|count distinct values of ({ID}))",q):
            mode=m[1];c,r=schema_and_rows(m[2],m[3]);rows=r if mode=="bag" else tuple(set(r))
            if m[5]:
                cols=ids(m[5])
                if not cols or len(cols)!=len(set(cols)) or not set(cols)<=set(c):return None
                p=tuple(tuple(row[c.index(x)] for x in cols) for row in rows)
                v=len(p) if mode=="bag" else len(set(p))
            elif m[6]:
                import operator
                cmp={"=":operator.eq,"!=":operator.ne,"<":operator.lt,">":operator.gt,"<=":operator.le,">=":operator.ge}[m[7]]
                v=sum(cmp(row[c.index(m[6])],number(m[8])) for row in rows)
            else:v=len({row[c.index(m[9])] for row in rows})
            return result("relational_query_unary","project, filter, or count explicit row data; set duplicate elimination only where specified",v,choices)
    except (ValueError,TypeError,KeyError,ZeroDivisionError,OverflowError,IndexError):return None
