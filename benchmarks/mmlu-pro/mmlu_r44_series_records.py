# SPDX-License-Identifier: Apache-2.0
"""R44 independent closed series, paired observations, grouped record engine.

A result is defined only over a complete explicitly supplied finite sequence or
record inventory.  All positions, row fields and filters precede the answer
choices.  No sequence extrapolation, missing-value imputation, implicit
population, guessed measurement unit, or candidate-driven data extraction.
"""
from __future__ import annotations

from collections import Counter,defaultdict
from fractions import Fraction
from itertools import pairwise
import re


def norm(text):
    if not isinstance(text,str):raise ValueError("text required")
    return " ".join(text.strip().casefold().split())


def key(text):
    s=norm(text).removeprefix("the ")
    if not re.fullmatch(r"[a-z][a-z0-9 _'-]{0,63}",s) or re.search(r"\b(?:and|or|not|except|unknown|missing|estimated|approximate)\b",s):
        raise ValueError("invalid key")
    return s


_NUM=r"[+-]?(?:\d{1,12}(?:\.\d{1,10})?|\.\d{1,10})"

def num(text,*,percent=False):
    s=norm(text)
    if re.fullmatch(_NUM,s):return Fraction(s)
    if m:=re.fullmatch(r"([+-]?\d{1,12})\s*/\s*([1-9]\d{0,11})",s):
        return Fraction(int(m[1]),int(m[2]))
    if percent and (m:=re.fullmatch(r"("+_NUM+r")\s*(?:%|percent)",s)):
        return Fraction(m[1])/100
    raise ValueError("exact dimensionless number required")


def integer(text):
    n=num(text)
    if n.denominator!=1:raise ValueError("integer required")
    return int(n)


def boolval(text):
    k=norm(text)
    if k in {"true","yes"}:return True
    if k in {"false","no"}:return False
    raise ValueError("explicit Boolean answer required")


def split_input(question):
    if not isinstance(question,str) or not 10<=len(question)<=8000 or not question.strip().endswith("?"):
        raise ValueError("complete question required")
    parts=tuple(s.strip(" .;?") for s in re.split(r"(?<=[.;])\s+|\n+",question.strip()) if s.strip())
    if not 2<=len(parts)<=65 or any(not s or len(s)>2000 for s in parts):
        raise ValueError("invalid finite observation inventory")
    return parts[:-1],norm(parts[-1])


def names(text):
    s=re.sub(r",?\s+and\s+",",",norm(text))
    items=tuple(key(a) for a in s.split(","))
    if not 1<=len(items)<=64 or len(set(items))!=len(items):
        raise ValueError("distinct explicit names required")
    return items


def scalar_list(text):
    s=re.sub(r",?\s+and\s+",",",norm(text))
    values=tuple(num(a) for a in s.split(","))
    if not 1<=len(values)<=128:raise ValueError("finite sequence bound")
    return values


def median(seq):
    if not seq:raise ValueError("empty median")
    a=sorted(seq); n=len(a)
    return (a[(n-1)//2]+a[n//2])/2


def mean(seq):
    if not seq:raise ValueError("empty mean")
    return sum(seq,Fraction(0))/len(seq)


def longest_run(seq,relation):
    if not seq:return 0
    longest=run=1
    for a,b in pairwise(seq):
        run=run+1 if relation(a,b) else 1
        longest=max(longest,run)
    return longest


def longest_true(bits):
    run=longest=0
    for b in bits:
        run=run+1 if b else 0
        longest=max(longest,run)
    return longest


def singleton(values):
    if len(values)!=1:raise ValueError("not a unique result")
    return next(iter(values))


def aggregate(op,seq):
    seq=tuple(seq)
    if op in {"count","number of values"}:return Fraction(len(seq))
    if op=="distinct count":return Fraction(len(set(seq)))
    if op in {"sum","total"}:return sum(seq,Fraction(0))
    if not seq:raise ValueError("empty nonadditive aggregate")
    if op in {"mean","average"}:return mean(seq)
    if op=="median":return median(seq)
    if op in {"minimum","min"}:return min(seq)
    if op in {"maximum","max"}:return max(seq)
    if op=="range":return max(seq)-min(seq)
    if op=="mode":
        counts=Counter(seq); high=max(counts.values())
        return singleton({x for x,c in counts.items() if c==high})
    if op=="population variance":
        m=mean(seq); return mean(tuple((x-m)**2 for x in seq))
    if op=="sample variance":
        if len(seq)<2:raise ValueError("sample requires n>=2")
        m=mean(seq); return sum((x-m)**2 for x in seq)/(len(seq)-1)
    if op in {"mean absolute deviation","mean absolute deviation from the mean"}:
        m=mean(seq); return mean(tuple(abs(x-m) for x in seq))
    if op=="sum of squares":return sum(x*x for x in seq)
    if op=="sum of absolute values":return sum(abs(x) for x in seq)
    if op=="interquartile range using median of halves":
        if len(seq)<4:raise ValueError("insufficient halves")
        a=sorted(seq); n=len(a)
        return median(a[(n+1)//2:])-median(a[:n//2])
    raise ValueError("unrecognized aggregate")


_AGG=r"population variance|sample variance|mean absolute deviation from the mean|mean absolute deviation|interquartile range using median of halves|sum of squares|sum of absolute values|distinct count|number of values|minimum|maximum|average|median|count|total|mean|range|mode|sum"


def derive_sequence(a,q):
    """Returns (operation, value, candidate type) or no proof."""
    n=len(a)
    if m:=re.fullmatch(r"(?:what is the |calculate the |find the )("+_AGG+r") of (?:the )?(sequence|first (\d{1,3}) values|last (\d{1,3}) values)",q):
        window=a
        if m[3] or m[4]:
            k=int(m[3] or m[4])
            if not 1<=k<=n:raise ValueError("window outside sequence")
            window=a[:k] if m[3] else a[-k:]
        return "aggregate_"+m[1].replace(" ","_"),aggregate(m[1],window),"number"
    if m:=re.fullmatch(r"(?:what is the |calculate the )value (?:at|in) position (\d{1,3}) (?:in|of) the sequence",q):
        i=int(m[1])
        if not 1<=i<=n:raise ValueError("position outside sequence")
        return "position",a[i-1],"number"
    if m:=re.fullmatch(r"what is the (?:position|index) of the (first|last) occurrence of (.+?) in the sequence",q):
        value=num(m[2]); positions=[i+1 for i,x in enumerate(a) if x==value]
        if not positions:raise ValueError("value absent")
        return "occurrence_"+m[1],(min if m[1]=="first" else max)(positions),"number"
    if m:=re.fullmatch(r"what is the (\d{1,3})(?:st|nd|rd|th) (smallest|largest) (distinct )?value in the sequence",q):
        k=int(m[1]); suffix="th" if 11<=k%100<=13 else {1:"st",2:"nd",3:"rd"}.get(k%10,"th")
        if not re.search(rf"\b{k}{suffix}\b",q):raise ValueError("invalid ordinal")
        vals=sorted(set(a) if m[3] else a,reverse=m[2]=="largest")
        if not 1<=k<=len(vals):raise ValueError("rank outside sequence")
        return "distinct_rank" if m[3] else "rank",vals[k-1],"number"
    if m:=re.fullmatch(r"how many (?:values|entries|terms) in the sequence (?:are|are equal to|equal) (.+)",q):
        expr=m[1]
        m2=re.fullmatch(r"(above|below|greater than|less than|at least|at most|not equal to|equal to) (.+)",expr)
        if m2:
            op,value=m2[1],num(m2[2])
            compare={"above":lambda x:x>value,"greater than":lambda x:x>value,"below":lambda x:x<value,"less than":lambda x:x<value,
                     "at least":lambda x:x>=value,"at most":lambda x:x<=value,"not equal to":lambda x:x!=value,"equal to":lambda x:x==value}[op]
        elif m2:=re.fullmatch(r"between (.+?) and (.+?) (inclusive|exclusive)",expr):
            lo,hi=num(m2[1]),num(m2[2]); op="interval_"+m2[3]
            if lo>hi:raise ValueError("reversed interval")
            compare=(lambda x:lo<=x<=hi) if m2[3]=="inclusive" else (lambda x:lo<x<hi)
        else:
            value=num(expr); op="equal"; compare=lambda x:x==value
        return "threshold_count_"+op.replace(" ","_"),sum(compare(x) for x in a),"number"
    d=tuple(b-x for x,b in pairwise(a))
    if m:=re.fullmatch(r"(?:what is the |calculate the )?(?:number of|count of) (increases|decreases|unchanged steps|nondecreasing steps|nonincreasing steps|strict direction changes|strict adjacent sign crossings|inversions|strict local peaks|strict local valleys) (?:in|of) the sequence",q):
        op=m[1]
        if op=="inversions":value=sum(x>y for i,x in enumerate(a) for y in a[i+1:])
        elif op=="strict adjacent sign crossings":value=sum(x*y<0 for x,y in pairwise(a))
        elif op=="strict direction changes":value=sum(x*y<0 for x,y in pairwise(d))
        elif op=="strict local peaks":value=sum(x<y>z for x,y,z in zip(a,a[1:],a[2:]))
        elif op=="strict local valleys":value=sum(x>y<z for x,y,z in zip(a,a[1:],a[2:]))
        else:
            value=sum({"increases":x>0,"decreases":x<0,"unchanged steps":x==0,"nondecreasing steps":x>=0,"nonincreasing steps":x<=0}[op] for x in d)
        return "step_count_"+op.replace(" ","_"),value,"number"
    if m:=re.fullmatch(r"(?:what is the |calculate the )length of the longest (strictly increasing|strictly decreasing|nondecreasing|nonincreasing|constant|alternating) (?:contiguous )?run in the sequence",q):
        op=m[1]
        if op=="alternating":
            # Both strict signs must alternate; a zero step breaks a run.
            longest=run=1; previous=0
            for x in d:
                if x==0:run=1;previous=0
                else:
                    run=run+1 if previous*x<0 else 2
                    previous=x
                longest=max(longest,run)
            value=longest
        else:
            rel={"strictly increasing":lambda x,y:x<y,"strictly decreasing":lambda x,y:x>y,
                 "nondecreasing":lambda x,y:x<=y,"nonincreasing":lambda x,y:x>=y,"constant":lambda x,y:x==y}[op]
            value=longest_run(a,rel)
        return "longest_run_"+op.replace(" ","_"),value,"number"
    if m:=re.fullmatch(r"what is the length of the longest contiguous run of values (above|below|at least|at most) (.+?) in the sequence",q):
        op,k=m[1],num(m[2])
        c=lambda x:{"above":x>k,"below":x<k,"at least":x>=k,"at most":x<=k}[op]
        return "longest_threshold_run",longest_true(c(x) for x in a),"number"
    if m:=re.fullmatch(r"(?:what is the |calculate the )?(net change|total absolute change|sum of positive changes|sum of magnitudes of negative changes|mean signed step|mean absolute step|largest one-step increase|largest one-step decrease|largest absolute one-step change|largest absolute decrease from an earlier to a later value|largest absolute increase from an earlier to a later value) (?:in|of) the sequence",q):
        op=m[1]
        if op=="net change":v=a[-1]-a[0]
        elif op=="total absolute change":v=sum(abs(x) for x in d)
        elif op=="sum of positive changes":v=sum(x for x in d if x>0)
        elif op=="sum of magnitudes of negative changes":v=sum(-x for x in d if x<0)
        elif op=="mean signed step":v=mean(d)
        elif op=="mean absolute step":v=mean(tuple(abs(x) for x in d))
        elif op=="largest one-step increase":v=max(x for x in d if x>0)
        elif op=="largest one-step decrease":v=max(-x for x in d if x<0)
        elif op=="largest absolute one-step change":
            if not d:raise ValueError("no step")
            v=max(abs(x) for x in d)
        elif op=="largest absolute decrease from an earlier to a later value":
            if n<2:raise ValueError("no earlier/later pair")
            v=max(x-y for i,x in enumerate(a) for y in a[i+1:] if x>y)
        else:
            if n<2:raise ValueError("no earlier/later pair")
            v=max(y-x for i,x in enumerate(a) for y in a[i+1:] if x<y)
        return "change_"+op.replace(" ","_"),v,"number"
    if m:=re.fullmatch(r"(?:what is the |calculate the )(maximum|minimum) (sum|mean|average) of any (\d{1,3}) consecutive values in the sequence",q):
        k=int(m[3])
        if not 1<=k<=n:raise ValueError("window outside sequence")
        values=[aggregate(m[2],a[i:i+k]) for i in range(n-k+1)]
        return "rolling_"+m[1]+"_"+m[2],(max if m[1]=="maximum" else min)(values),"number"
    if m:=re.fullmatch(r"what is the sum of all lag-(\d{1,3}) (?:products|paired products) in the sequence",q):
        k=int(m[1])
        if not 1<=k<n:raise ValueError("lag outside sequence")
        return "lag_product_sum",sum(a[i]*a[i+k] for i in range(n-k)),"number"
    if m:=re.fullmatch(r"what is the sum of absolute lag-(\d{1,3}) differences in the sequence",q):
        k=int(m[1])
        if not 1<=k<n:raise ValueError("lag outside sequence")
        return "lag_absolute_difference_sum",sum(abs(a[i+k]-a[i]) for i in range(n-k)),"number"
    if m:=re.fullmatch(r"is the sequence (strictly increasing|strictly decreasing|nondecreasing|nonincreasing|constant|palindromic|arithmetic|geometric)",q):
        op=m[1]
        if op=="palindromic":v=a==tuple(reversed(a))
        elif op=="arithmetic":
            if n<3:raise ValueError("insufficient arithmetic pattern")
            v=len(set(d))==1
        elif op=="geometric":
            if n<3 or any(x==0 for x in a[:-1]):raise ValueError("undefined or insufficient ratios")
            v=len({y/x for x,y in pairwise(a)})==1
        else:
            if n<2:raise ValueError("insufficient steps")
            v=all({"strictly increasing":x>0,"strictly decreasing":x<0,"nondecreasing":x>=0,"nonincreasing":x<=0,"constant":x==0}[op] for x in d)
        return "sequence_property_"+op.replace(" ","_"),v,"bool"
    return None


def sequence_reader(parts,q):
    if len(parts)!=1:return None
    m=re.fullmatch(r"(?:the )?(?:complete |recorded |observed |finite )?sequence (?:is|consists of|contains)\s*:?\s*(.+)",norm(parts[0]))
    if not m:return None
    a=scalar_list(m[1])
    p=derive_sequence(a,q)
    if p is None:return None
    return (*p,f"{len(a)} ordered exact scalar observations: {a!r}")


# Paired data retains alignment and allows general, non-candidate-driven
# regression, covariance, distance, agreement and pairwise comparisons.

def paired_reader(parts,q):
    if len(parts)!=1:return None
    m=re.fullmatch(r"(?:the )?(?:complete |recorded |observed )?paired observations (?:are|consist of)\s*:?\s*(.+)",norm(parts[0]))
    if not m:return None
    s=re.sub(r",?\s+and\s+",",",m[1])
    pair_pattern=r"\(\s*("+_NUM+r")\s*,\s*("+_NUM+r")\s*\)"
    if not re.fullmatch(pair_pattern+r"(?:\s*,\s*"+pair_pattern+r"){1,127}",s):
        return None
    pairs=tuple((num(x),num(y)) for x,y in re.findall(pair_pattern,s))
    n=len(pairs); x,y=zip(*pairs); mx,my=mean(x),mean(y)
    dx=tuple(v-mx for v in x); dy=tuple(v-my for v in y)
    xy=sum(a*b for a,b in zip(dx,dy)); xx=sum(v*v for v in dx); yy=sum(v*v for v in dy)
    m=re.fullmatch(r"(?:what is the |calculate the )(population covariance|sample covariance|squared pearson correlation|least squares slope of y on x|least squares intercept of y on x|dot product|sum of squared differences|mean squared difference|mean absolute difference|mean signed difference y minus x|maximum absolute difference|manhattan distance|squared euclidean distance|number of equal pairs|number of pairs with y greater than x|number of pairs with y less than x|sum of row products|sum of row ratios y to x) (?:of|for|between) (?:the )?(?:paired observations|paired values|x and y)",q)
    trace=f"{n} aligned complete pairs; x mean={mx}; y mean={my}"
    if m:
        op=m[1]; diff=tuple(b-a for a,b in pairs)
        if op=="population covariance":v=xy/n
        elif op=="sample covariance":v=xy/(n-1)
        elif op=="squared pearson correlation":
            if xx==0 or yy==0:raise ValueError("undefined correlation")
            v=xy*xy/(xx*yy)
        elif op=="least squares slope of y on x":
            if xx==0:raise ValueError("singular regression")
            v=xy/xx
        elif op=="least squares intercept of y on x":
            if xx==0:raise ValueError("singular regression")
            v=my-(xy/xx)*mx
        elif op in {"dot product","sum of row products"}:v=sum(a*b for a,b in pairs)
        elif op in {"sum of squared differences","squared euclidean distance"}:v=sum(z*z for z in diff)
        elif op=="mean squared difference":v=mean(tuple(z*z for z in diff))
        elif op=="mean absolute difference":v=mean(tuple(abs(z) for z in diff))
        elif op=="mean signed difference y minus x":v=mean(diff)
        elif op=="maximum absolute difference":v=max(abs(z) for z in diff)
        elif op=="manhattan distance":v=sum(abs(z) for z in diff)
        elif op=="number of equal pairs":v=sum(z==0 for z in diff)
        elif op=="number of pairs with y greater than x":v=sum(z>0 for z in diff)
        elif op=="number of pairs with y less than x":v=sum(z<0 for z in diff)
        else:
            if any(a==0 for a,b in pairs):raise ValueError("undefined row ratio")
            v=sum(b/a for a,b in pairs)
        return "paired_"+op.replace(" ","_"),v,"number",trace
    if m:=re.fullmatch(r"what is the least squares predicted y at x (?:equal to|=) (.+)",q):
        if xx==0:raise ValueError("singular regression")
        target=num(m[1]); v=my+(xy/xx)*(target-mx)
        return "paired_linear_prediction",v,"number",trace
    if re.fullmatch(r"what is the sign of the covariance (?:of|between) x and y",q):
        value="positive" if xy>0 else "negative" if xy<0 else "zero"
        return "paired_covariance_sign",value,"text",trace
    return None


# Multi-attribute observations: complete named rows, typed field values,
# multi-condition matching, row arithmetic and grouped aggregation.

def val(text):
    v=norm(text)
    if v in {"unknown","missing","none","null","n/a","na","-","?"}:raise ValueError("unobserved value")
    try:return ("number",num(v))
    except ValueError:pass
    if v in {"true","false","yes","no"}:return ("bool",boolval(v))
    return ("text",key(v))


def record_rows(parts):
    m=re.fullmatch(r"(?:the )?complete (?:records|record inventory) (?:are|is|consists of)\s*:?\s*(.+)",norm(parts[0]))
    if not m:return None
    domain=names(m[1])
    if not 1<=len(domain)<=48 or len(parts)!=len(domain)+1:return None
    rows={}
    for s in parts[1:]:
        m=re.fullmatch(r"(.+?) (?:has|records) (.+)",norm(s))
        if not m:raise ValueError("unparsed record")
        row=key(m[1])
        if row not in domain or row in rows:raise ValueError("invalid/duplicate record identity")
        fields={}
        for clause in re.split(r",?\s+and\s+|,\s*",m[2]):
            a=re.fullmatch(r"(.+?)\s*[:=]\s*(.+)",clause)
            if a is None:a=re.fullmatch(r"(?:an? |the )?(.+?) (?:of|equal to) (.+)",clause)
            if a is None:raise ValueError("invalid field observation")
            k=key(a[1])
            if k in fields:raise ValueError("duplicate field")
            fields[k]=val(a[2])
        if not 1<=len(fields)<=16:raise ValueError("invalid row width")
        rows[row]=fields
    if set(rows)!=set(domain):raise ValueError("unobserved record identity")
    return rows


_CMP=r"is not equal to|is equal to|is greater than|is less than|is at least|is at most|greater than|less than|at least|at most|equals|is not|is|>=|<=|!=|=|>|<"

def filter_rows(rows,expr):
    if expr is None:return tuple(rows)
    # All fields of all predicates are observed independently for every row:
    # evaluating a disjunction cannot hide missing observations.
    s=norm(expr)
    if " and " in s and " or " in s:raise ValueError("ambiguous mixed predicate")
    is_or=" or " in s
    pieces=re.split(r"\s+(?:and|or)\s+",s)
    if not 1<=len(pieces)<=8:raise ValueError("condition bound")
    clauses=[]
    for piece in pieces:
        m=re.fullmatch(r"(.+?)\s+("+_CMP+r")\s+(.+)",piece)
        if not m:
            m=re.fullmatch(r"(.+?)\s*(>=|<=|!=|=|>|<)\s*(.+)",piece)
        if not m:raise ValueError("unparsed relation")
        left,op,rhs=key(m[1]),m[2],m[3]
        field_rhs=re.fullmatch(r"(?:the )?value of (.+)",rhs)
        right=("field",key(field_rhs[1])) if field_rhs else ("literal",val(rhs))
        clauses.append((left,op,right))
    hits=[]
    for row,fields in rows.items():
        outcomes=[]
        for left,op,right in clauses:
            a=fields[left]; b=fields[right[1]] if right[0]=="field" else right[1]
            if a[0]!=b[0]:raise ValueError("incompatible predicates")
            x,y=a[1],b[1]
            if op in {"is equal to","equals","is","="}:result=x==y
            elif op in {"is not equal to","is not","!="}:result=x!=y
            else:
                if a[0]!="number":raise ValueError("non-numeric ordered predicate")
                if op in {"is greater than","greater than",">"}:result=x>y
                elif op in {"is less than","less than","<"}:result=x<y
                elif op in {"is at least","at least",">="}:result=x>=y
                elif op in {"is at most","at most","<="}:result=x<=y
                else:raise ValueError("unrecognized relation")
            outcomes.append(result)
        if (any if is_or else all)(outcomes):hits.append(row)
    return tuple(hits)


def fieldvals(rows,ids,field):
    k=key(field)
    if any(k not in row for row in rows.values()):raise ValueError("unobserved field")
    return tuple(rows[r][k] for r in ids)


def nums(rows,ids,field):
    v=fieldvals(rows,ids,field)
    if any(a[0]!="number" for a in v):raise ValueError("non-numeric column")
    return tuple(a[1] for a in v)


def groups(rows,ids,field):
    result=defaultdict(list)
    vals=fieldvals(rows,ids,field)
    if len({x[0] for x in vals})>1:raise ValueError("mixed group types")
    for i,v in zip(ids,vals):result[v].append(i)
    return result


def record_reader(parts,q):
    rows=record_rows(parts)
    if rows is None:return None
    # The closed records can optionally be limited by one complete condition.
    m=re.fullmatch(r"(.+?)(?:\s+(?:across|among|in|of|for) (?:the )?records)?\s+where (.+)",q)
    condition_mode=bool(m)
    if m:
        query=m[1]; ids=filter_rows(rows,m[2])
    else:
        query=re.sub(r"\s+(?:across|among|in|of|for) (?:the )?records$","",q)
        ids=tuple(rows)
        if m:=re.fullmatch(r"what (fraction|proportion|percentage) of (?:all )?records (?:have|satisfy) (.+)",query):
            ids=filter_rows(rows,m[2]);query="what "+m[1]+" of records satisfy the conditions";condition_mode=True
        elif m:=re.fullmatch(r"how many records (?:have|satisfy) (.+)",query):
            ids=filter_rows(rows,m[1]);query="how many records";condition_mode=True
        elif m:=re.fullmatch(r"do (all|any|no) records (?:have|satisfy) (.+)",query):
            ids=filter_rows(rows,m[2]);query="do "+m[1]+" records satisfy the conditions";condition_mode=True
    trace=f"{len(rows)} closed records; selected identities={tuple(sorted(ids))!r}"
    if re.fullmatch(r"(?:how many records|what is the number of records|what is the record count)(?: satisfy the conditions)?",query):
        return "records_conditional_count",len(ids),"number",trace
    if m:=re.fullmatch(r"what (fraction|proportion|percentage) of (?:all )?records (?:satisfy the conditions|are selected)",query):
        if not condition_mode:return None
        ratio=Fraction(len(ids),len(rows))
        if m[1]=="percentage":
            # The question explicitly requests percentage points: bare 50
            # and 50% denote 50%, whereas bare 0.5 denotes 0.5%.
            return "records_conditional_percentage",100*ratio,"percentage_points",trace
        return "records_conditional_fraction",ratio,"number",trace
    if m:=re.fullmatch(r"how many distinct combinations of (.+?) occur",query):
        fields=names(m[1])
        if len(fields)<2:return None
        combinations=set(zip(*(fieldvals(rows,ids,f) for f in fields)))
        return "records_distinct_combinations",len(combinations),"number",trace
    if m:=re.fullmatch(r"how many distinct (.+?) values occur",query):
        return "records_distinct_count",len(set(fieldvals(rows,ids,m[1]))),"number",trace
    if m:=re.fullmatch(r"(?:what is the |calculate the )weighted (?:average|mean) of (.+?) (?:using|weighted by) (.+)",query):
        values=nums(rows,ids,m[1]); weights=nums(rows,ids,m[2])
        if any(w<0 for w in weights) or sum(weights)<=0:return None
        return "records_weighted_mean",sum(v*w for v,w in zip(values,weights))/sum(weights),"number",trace
    if m:=re.fullmatch(r"(?:what is the |calculate the )(sum|total|mean|average|minimum|maximum|range|median) of (?:the )?row (products|ratios|differences|absolute differences|sums) of (.+?) and (.+)",query):
        a,b=nums(rows,ids,m[3]),nums(rows,ids,m[4]); op=m[2]
        if op=="ratios" and any(x==0 for x in b):return None
        functions={"products":lambda x,y:x*y,"ratios":lambda x,y:x/y,"differences":lambda x,y:x-y,
                   "absolute differences":lambda x,y:abs(x-y),"sums":lambda x,y:x+y}
        derived=tuple(functions[op](x,y) for x,y in zip(a,b))
        return "records_row_"+op.replace(" ","_")+"_"+m[1],aggregate(m[1],derived),"number",trace
    if m:=re.fullmatch(r"what is the ratio of (?:the )?total (.+?) to (?:the )?total (.+)",query):
        a,b=sum(nums(rows,ids,m[1])),sum(nums(rows,ids,m[2]))
        if b==0:return None
        return "records_ratio_of_totals",a/b,"number",trace
    if m:=re.fullmatch(r"which (.+?) (?:has|has the) (highest|lowest) (total|sum|average|mean|median|minimum|maximum|range|population variance) (.+)",query):
        grouped=groups(rows,ids,m[1])
        vals={g:aggregate(m[3],nums(rows,members,m[4])) for g,members in grouped.items()}
        if not vals:return None
        extreme=(max if m[2]=="highest" else min)(vals.values())
        value=singleton({g for g,v in vals.items() if v==extreme})
        return "records_group_"+m[3].replace(" ","_")+"_arg"+m[2],value,"typed",trace+"; groups="+str(len(vals))
    if m:=re.fullmatch(r"which (.+?) has the (most|fewest) records",query):
        counts={g:len(members) for g,members in groups(rows,ids,m[1]).items()}
        if not counts:return None
        extreme=(max if m[2]=="most" else min)(counts.values())
        return "records_group_frequency_"+m[2],singleton({g for g,v in counts.items() if v==extreme}),"typed",trace
    if m:=re.fullmatch(r"how many distinct (.+?) values occur in (at least|at most|exactly) (\d{1,3}) records",query):
        k=int(m[3]); counts=[len(members) for members in groups(rows,ids,m[1]).values()]
        return "records_group_frequency_threshold",sum({"at least":x>=k,"at most":x<=k,"exactly":x==k}[m[2]] for x in counts),"number",trace
    if m:=re.fullmatch(r"what is the (largest|smallest) group (?:size|count) by (.+)",query):
        counts=[len(members) for members in groups(rows,ids,m[2]).values()]
        if not counts:return None
        return "records_group_size_"+m[1],(max if m[1]=="largest" else min)(counts),"number",trace
    if m:=re.fullmatch(r"which record has the (largest|smallest) (?:row )?(product|ratio|difference|absolute difference|sum) of (.+?) and (.+)",query):
        a,b=nums(rows,ids,m[3]),nums(rows,ids,m[4]); op=m[2]
        if op=="ratio" and any(x==0 for x in b):return None
        functions={"product":lambda x,y:x*y,"ratio":lambda x,y:x/y,"difference":lambda x,y:x-y,
                   "absolute difference":lambda x,y:abs(x-y),"sum":lambda x,y:x+y}
        values={r:functions[op](x,y) for r,x,y in zip(ids,a,b)}
        if not values:return None
        extreme=(max if m[1]=="largest" else min)(values.values())
        return "records_arg"+m[1]+"_row_"+op.replace(" ","_"),singleton({r for r,v in values.items() if v==extreme}),"text",trace
    if m:=re.fullmatch(r"do (all|any|no) records satisfy the conditions",query):
        yes={"all":len(ids)==len(rows),"any":bool(ids),"no":not ids}[m[1]]
        if not condition_mode:return None
        return "records_quantifier_"+m[1],yes,"bool",trace
    if m:=re.fullmatch(r"(?:what is the |calculate the )("+_AGG+r") of (.+)",query):
        op,field=m[1],key(m[2])
        if op=="distinct count":v=len(set(fieldvals(rows,ids,field)))
        elif op in {"count","number of values"}:v=len(fieldvals(rows,ids,field))
        else:v=aggregate(op,nums(rows,ids,field))
        return "records_conditional_"+op.replace(" ","_"),v,"number",trace
    return None


_READERS=(sequence_reader,paired_reader,record_reader)
def percentage_points(x):
    s=norm(x)
    if re.search(r"(?:%|percent)$",s):return 100*num(s,percent=True)
    return num(s)

_DECODER={"number":num,"percentage_points":percentage_points,"bool":boolval,"text":key,"typed":val}

def infer(question,choices,*,numeric_only=False):
    if not isinstance(choices,(tuple,list)) or not 2<=len(choices)<=26 or any(not isinstance(c,str) or not 1<=len(c)<=400 for c in choices):
        return None
    if len(set(map(norm,choices)))!=len(choices):return None
    try:parts,q=split_input(question)
    except (ValueError,TypeError):return None
    results=[]
    for reader in _READERS:
        try:
            proof=reader(parts,q)
            if proof is None:continue
            op,value,kind,trace=proof
            if numeric_only and kind not in {"number","percentage_points"}:continue
            parsed=tuple(_DECODER[kind](c) for c in choices)
            hits=[i for i,v in enumerate(parsed) if v==value]
            if len(hits)!=1:return None
            results.append((hits[0],"r44_series_"+op,trace+"; operation="+op,str(value)))
        except (ValueError,TypeError,ArithmeticError,KeyError,IndexError,re.error,RecursionError):continue
    if not results or len({r[0] for r in results})!=1:return None
    return results[0]
