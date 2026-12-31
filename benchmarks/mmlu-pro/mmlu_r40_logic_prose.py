# SPDX-License-Identifier: Apache-2.0
"""Propositional proof over complete ordinary English statements.

This is logical consequence from user-supplied premises, never a source of
facts about the world. Atomic predicates preserve their subject and polarity;
no pronoun resolution, unstated biconditional, causal inversion, or default
negation is manufactured. All admissible truth assignments are evaluated.
"""
import re
from mmlu_r40_logic_natural import F,Claim,Types,neg,conj,disj,imp,complement,norm,_premises_question

_SCOPE=re.compile(r"\b(?:all|every|each|some|no|any|probably|perhaps|might|may|could|would|should|must|usually|often|sometimes|always|never|unless|if|then|only|either|neither|both|nor|and|or|but|not|because|except|therefore|it|its|they|their|he|she|his|her|this|that|those|these|who|which|whenever|wherever|before|after|while|during|according|assuming|suppose)\b")
# A finite positive verb with an explicit subject. "Has/does" forms are supported
# only as simple affirmative atoms; negative do-support is not normalized to an
# unmatched inflected verb.
_COP=re.compile(r"(.+?) (is|are|was|were|has|have|had|does|do|did|will) (.+)")
_OTHER=re.compile(r"(.+?) (opens|closes|works|fails|runs|stops|starts|moves|reaches|increases|decreases|occurs|exists|passes|falls|rises|appears|disappears|succeeds|arrives|leaves|wins|loses|holds|continues|ends)(?: (.+))?")
_WORDS=re.compile(r"[a-z0-9][a-z0-9 -]{0,150}")

def _positive_atom(text):
    if _SCOPE.search(text) or not _WORDS.fullmatch(text):raise ValueError("unsupported atom")
    m=_COP.fullmatch(text) or _OTHER.fullmatch(text)
    if not m:raise ValueError("no explicit finite predicate")
    # A subject must be present and retain its own spelling.
    subject=m[1]
    if re.search(r"\b(?:there|someone|something|everyone|everything|nobody|nothing|we|you|i)\b",subject):raise ValueError("unbound subject")
    return F("atom",(text,))

def atom(text):
    text=norm(text)
    if text.startswith("not "):return neg(_positive_atom(text[4:]))
    if m:=re.fullmatch(r"(.+?) (is|are|was|were|has|have|had|will) not (.+)",text):
        return neg(_positive_atom(f"{m[1]} {m[2]} {m[3]}"))
    return _positive_atom(text)

def formula(text,level=0):
    if level>5:raise ValueError("logical nesting budget")
    s=norm(text)
    if not s or len(s)>420:raise ValueError("invalid statement")
    sub=lambda x:formula(x,level+1)
    if m:=re.fullmatch(r"if (.+?),?\s+then (.+)",s):return imp(sub(m[1].rstrip(",")),sub(m[2]))
    # Common NL conditional form: a comma provides the complete boundary.
    if m:=re.fullmatch(r"if (.+?),\s*(.+)",s):return imp(sub(m[1]),sub(m[2]))
    if m:=re.fullmatch(r"(.+?) if and only if (.+)",s):
        a,b=map(sub,m.groups());return conj(imp(a,b),imp(b,a))
    if m:=re.fullmatch(r"(.+?) only if (.+)",s):return imp(sub(m[1]),sub(m[2]))
    if m:=re.fullmatch(r"(.+?) if (.+)",s):return imp(sub(m[2]),sub(m[1]))
    if m:=re.fullmatch(r"(.+?) unless (.+)",s):return imp(neg(sub(m[2])),sub(m[1]))
    if m:=re.fullmatch(r"either (.+?) or (.+?),? but not both",s):
        a,b=sub(m[1]),sub(m[2].rstrip(","));return conj(disj(a,b),neg(conj(a,b)))
    if m:=re.fullmatch(r"neither (.+?) nor (.+)",s):return conj(neg(sub(m[1])),neg(sub(m[2])))
    if m:=re.fullmatch(r"not both (.+?) and (.+)",s):return neg(conj(sub(m[1]),sub(m[2])))
    if m:=re.fullmatch(r"(?:both )?(.+?) and (.+)",s):
        if " or " in s:raise ValueError("ambiguous Boolean precedence")
        return conj(sub(m[1]),sub(m[2]))
    if m:=re.fullmatch(r"(?:either )?(.+?) or (.+)",s):return disj(sub(m[1]),sub(m[2]))
    if m:=re.fullmatch(r"(.+?),? but (.+)",s):return conj(sub(m[1].rstrip(",")),sub(m[2]))
    return atom(s)

def infer(question,choices):
    if not isinstance(question,str) or len(question)>3000 or not 2<=len(choices)<=26 or any(not isinstance(c,str) or len(c)>420 for c in choices):return None
    try:
        parsed=_premises_question(question)
        if not parsed:return None
        rows,mode=parsed
        # Without an explicit logical connective, this module cannot establish
        # the intended task's relation rather than merely echo a premise.
        if not any(re.search(r"\b(?:if|unless|either|neither|not both)\b",x) for x in rows):return None
        ps=tuple(Claim(False,formula(x)) for x in rows)
        cs=tuple(Claim(False,formula(x)) for x in choices)
        tab=Types((*ps,*cs))
        if not tab.possible(ps):return None
        hits=[]
        for i,c in enumerate(cs):
            if mode in ("could be true","may be true"):ok=tab.possible((*ps,c))
            elif mode=="could be false":ok=tab.possible((*ps,complement(c)))
            elif mode in ("must be false","cannot be true"):ok=not tab.possible((*ps,c))
            else:ok=not tab.possible((*ps,complement(c)))
            if ok:hits.append(i)
        if len(hits)!=1:return None
        return hits[0],"r40_natural_propositional_countermodels",f"{len(ps)} fully parsed premises; all {tab.n} truth assignments; {mode}",repr(cs[hits[0]])
    except (ValueError,TypeError,ArithmeticError,IndexError):return None
