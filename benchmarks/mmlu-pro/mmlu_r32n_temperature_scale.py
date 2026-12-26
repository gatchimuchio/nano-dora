# SPDX-License-Identifier: Apache-2.0
"""Exact absolute-temperature offsets; temperature differences are distinct."""
import re
from fractions import Fraction as F
from mmlu_model_support import NUM,number
from mmlu_r31n_number_words import value as words
UNIT={"k":"k","kelvin":"k","kelvins":"k","°c":"c","celsius":"c","degree celsius":"c","degrees celsius":"c","°f":"f","fahrenheit":"f","degree fahrenheit":"f","degrees fahrenheit":"f"}
U="|".join(map(re.escape,sorted(UNIT,key=len,reverse=True)))
def kelvin(x,unit,difference):
    if unit=="k":return x
    if unit=="c":return x if difference else x+F("273.15")
    return x*F(5,9) if difference else (x-32)*F(5,9)+F("273.15")
def from_kelvin(x,unit,difference):
    if unit=="k":return x
    if unit=="c":return x if difference else x-F("273.15")
    return x*F(9,5) if difference else (x-F("273.15"))*F(9,5)+32
def infer(q,choices):
    q=" ".join(q.lower().strip().rstrip("?.").split())
    m=re.fullmatch(rf"(?:convert|express|write) (?:a |the )?(?:(temperature difference|temperature change|temperature increment|absolute temperature|temperature) of )?(.+?)\s*({U}) (?:to|in|as) ({U})",q)
    if not m:return None
    diff=m[1] in ("temperature difference","temperature change","temperature increment")
    try:x=number(m[2]) if re.fullmatch(NUM,m[2]) else words(m[2])
    except ValueError:return None
    k=kelvin(x,UNIT[m[3]],diff)
    if not diff and k<0:return None
    target=UNIT[m[4]];ans=from_kelvin(k,target,diff);hits=[]
    for i,c in enumerate(choices):
        t=re.fullmatch(rf"({NUM})(?:\s*({U}))?",c.strip().lower())
        if t and (not t[2] or UNIT[t[2]]==target):
            try:
                if number(t[1])==ans:hits.append(i)
            except ValueError:continue
    if len(hits)==1:return hits[0],"r32_temperature_scale",f"{'difference' if diff else 'absolute'}; {k} in kelvin basis",str(ans)
    return None
