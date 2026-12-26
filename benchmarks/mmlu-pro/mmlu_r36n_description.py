# SPDX-License-Identifier: Apache-2.0
"""Bind natural definitional and vignette requests to full feature witnesses."""
import re
from mmlu_model_support import clean
from mmlu_r36n_kb import kb,term
from mmlu_r30n_relation import WH,KIND,BLOCK
from mmlu_r31n_vignette_frames import span

def infer(q,choices):
    q=clean(q).strip(" :")
    if len(q)>1800 or re.search(BLOCK,q):return None
    g=kb()
    # Definition queries with filler explicitly consumed.
    for f in (rf"{WH}(?: (?:statement|description|definition|explanation))? (?:accurately|correctly|most precisely|best) (?:characterizes|defines|explains|describes|represents) (?:the concept of |the term )?(.+)",
              r"what (?:is|would be) meant by (?:the concept of |the term )?(.+)",
              r"how (?:would|should) (.+?) (?:best )?be (?:defined|described|characterized)",
              r"in (?:[a-z-]+ ){0,4}(?:theory|science|studies|practice|economics|psychology|biology|physics|chemistry|law|linguistics), what (?:is|are) (.+)"):
        m=re.fullmatch(f,q)
        if m and (n:=g.known(m[1])):
            hits=[(i,p) for i,c in enumerate(choices) if (p:=g.describe(c,n))]
            if len(hits)==1:
                i,p=hits[0];return i,"r36_definition_witness",f"{n}: {p}",n
    # Vignette requests must refer to the described scenario; the full
    # criterion set is tested, not a nearest or most frequent keyword.
    for f in (
        rf"(.+?)[.;:]\s*(?:based on (?:this|the) (?:description|case|scenario|example|information),? )?{WH}(?: {KIND})? (?:best|most accurately|most directly) (?:accounts for|explains|characterizes|identifies|represents|describes) (?:what is happening|the described (?:process|phenomenon|situation)|this(?: (?:situation|case|example|phenomenon|process|scenario))?)",
        rf"(.+?)[.;:]\s*{WH}(?: {KIND})? (?:would|could) (?:best )?(?:be used to )?(?:describe|explain|characterize|identify|classify) (?:this|the above)(?: (?:situation|phenomenon|case|process|example|scenario))?",
        rf"(.+?)[.;:]\s*(?:this(?: (?:scenario|situation|example|case|description|process))?|the (?:above|described) (?:process|behavior|practice|phenomenon|mechanism|case|scenario)) (?:most clearly|most directly|best) (?:illustrates|exemplifies|demonstrates|represents) {WH}(?: {KIND})?",
        rf"{WH}(?: {KIND})? (?:can be described as|is exemplified by|is most accurately defined as|is associated with the following characteristics:) (.+)",
    ):
        m=re.fullmatch(f,q)
        if m:
            text=span(m[1])
            if text is None:return None
            rows=g.diagnostic(text,choices);ns={n for n,_,_ in rows}
            if len(ns)!=1:return None
            n=next(iter(ns));i=g.select(choices,[n])
            if i is not None:return i,"r36_vignette_features",repr(rows),n
    return None
