# SPDX-License-Identifier: Apache-2.0
"""Exact Gregorian calendar arithmetic with explicit date formats."""
from datetime import date,timedelta
import calendar,re
from mmlu_model_support import clean,result
DS=r"(?:[1-9]\d{3}-\d{2}-\d{2}|(?:january|february|march|april|may|june|july|august|september|october|november|december) [1-9]\d?,? [1-9]\d{3})"
MONTHS={m.lower():i for i,m in enumerate(calendar.month_name) if m}
DAYS=tuple(x.lower() for x in calendar.day_name)
def parse(s):
    if "-" in s:return date.fromisoformat(s)
    a,b,c=s.replace(",","").split();return date(int(c),MONTHS[a],int(b))
def infer(q,choices):
    q=clean(q)
    try:
        m=re.fullmatch(rf"(?:what|which) day of the week (?:is|was|will be|falls on) ({DS})",q)
        if not m:m=re.fullmatch(rf"(?:what|which) day of the week (?:is|was|will be) (\d{{1,6}}) days (after|before) ({DS})",q)
        if m:
            if len(m.groups())==1:d=parse(m[1])
            else:d=parse(m[3])+timedelta(days=int(m[1])*(1 if m[2]=="after" else -1))
            day=DAYS[d.weekday()];hits=[i for i,c in enumerate(choices) if clean(c)==day]
            if len(hits)==1:return hits[0],"r30_gregorian_weekday",d.isoformat(),day
        m=re.fullmatch(rf"how many days (?:elapsed|passed|are there|were there) between ({DS}) and ({DS})",q)
        if m:
            a,b=map(parse,m.groups());return result("r30_gregorian_elapsed",f"exclusive date difference {a}, {b}",abs((a-b).days),choices,units=("days",))
        m=re.fullmatch(r"which(?: of the following)?(?: year)? is (?:a |not a )(?:gregorian )?leap year",q)
        if m:
            years=[clean(c) for c in choices]
            if any(not re.fullmatch(r"[1-9]\d{3}",y) for y in years):return None
            want="not a" not in q;hits=[i for i,y in enumerate(years) if calendar.isleap(int(y))==want]
            if len(hits)==1:return hits[0],"r30_gregorian_leap","divisible by 4, except centuries unless divisible by 400",years[hits[0]]
    except (ValueError,OverflowError,KeyError):return None
    return None
