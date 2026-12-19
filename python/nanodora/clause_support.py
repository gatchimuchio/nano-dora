# SPDX-License-Identifier: Apache-2.0
"""Exact open-slot observation from independent sentences.

No answer list, facts or domain knowledge is distributed with this module.
An explicit blank is a variable, and a potential substitution must produce a
complete proposition observed in a source. Entire clause identity (not word
membership) is required.
"""
import re
import unicodedata
from dataclasses import dataclass
from minidora.模型 import 関係寄与

_BLANK=re.compile(r"_{3,}|\[blank\]",re.I)
_WORD=re.compile(r"[\w]+(?:[-'][\w]+)*",re.UNICODE)
_SCOPE=re.compile(r"\b(?:if|unless|when|while|suppose|may|might|could|would|should|usually|sometimes|"
                  r"historically|formerly|possibly|according to|hypothetical|example|"
                  r"not|never|except|incorrect|false|least)\b",re.I)


def tokens(text):
    return tuple(re.findall(r"[\w]+(?:[-'][\w]+)*|[^\w\s]",unicodedata.normalize("NFKC",text).casefold().replace("’","'").strip().rstrip(".")))


def bindings(question, candidate):
    # Restrict to a single declarative proposition with a finite blank count.
    # Questions with examples, instructions, quoted data and negation require
    # an explicit scope model, which is not part of this grammar.
    q=question.strip().rstrip(".").strip()
    if not 1<=len(_BLANK.findall(q))<=4 or "?" in q or _SCOPE.search(q):
        return None
    if any(x in q for x in ('"',";","\n",":","(",")")) or len(q)>500:
        return None
    slots=_BLANK.split(q)
    fields=[s.strip() for s in re.split(r"\s*[,;]\s*",candidate.strip().rstrip("."))] if len(slots)>2 else [candidate.strip().rstrip(".")]
    if len(fields)!=len(slots)-1 or any(not tokens(v) or len(tokens(v))>10 or _SCOPE.search(v) for v in fields):
        return None
    if any(len(tokens(v))==0 for v in slots[1:-1]):
        return None
    fixed=sum(len(tokens(v)) for v in slots)
    if fixed<5:
        return None
    full="".join(part + (fields[i] if i<len(fields) else "") for i,part in enumerate(slots))
    return tokens(full)


def source_sentences(text):
    # Abbreviations with punctuation are conservatively not reassembled; no
    # sentence split inside a quoted block.
    if any(c in text for c in ('"', '“','”')):
        return ()
    return tuple(tokens(s) for s in re.split(r"(?<=[.!?])\s+|[\r\n]+",text)
                 if not _SCOPE.search(s) and "?" not in s and 5<=len(tokens(s))<=90)


class 空所関係作用:
    名称="参照関係寄与:空所実証"

    def __init__(self, question, choices, supplied, session):
        self.question=question
        self.hypotheses=tuple(bindings(question,c) for c in choices)
        self.supplied={r.識別子:r for r in supplied}
        self.session=session
        self.cache={}

    @property
    def applicable(self):
        return bool(self.hypotheses and all(self.hypotheses))

    def 評価群(self,context,candidates):
        if not self.applicable or context.現在.表層!=self.question:
            return {}
        refs=dict(self.supplied)
        if self.session:
            refs.update(self.session.records_by_id)
        active={r.識別子 for r in context.参照状態 if r.証拠利用可}
        results={}
        for rid,r in refs.items():
            if r.時点 or r.範囲 or any(not k.startswith("hds_") and k!="wikipedia_detail" for k,_ in r.条件):
                continue
            key=(rid,r.内容)
            if key not in self.cache:
                self.cache[key]=set(source_sentences(r.内容))
            for p in self.hypotheses:
                if p in self.cache[key]:
                    results.setdefault(p,[]).append(rid)
        if sum(p in results for p in self.hypotheses)!=1:
            return {}
        found={}
        for cid,c in candidates:
            p=bindings(self.question,c.表層)
            evidence=tuple(rid for rid in results.get(p,()) if rid in active)
            if evidence and c.証拠利用可:
                found[cid]=関係寄与(self.名称,1,evidence)
        return found
