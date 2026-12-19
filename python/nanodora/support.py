# SPDX-License-Identifier: Apache-2.0
"""Evidence capabilities for the HDS core; no capability returns a choice.

The caller explicitly selects a reference source. Each judgment gets a fresh
bounded observation session; the core owns the query, evaluation and terminal.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from hashlib import sha256
from math import log
import re
import unicodedata

from minidora.参照 import 参照記録, 参照取得診断, 参照検索を診断


def _terms(text):
    return re.findall(r"\w+", unicodedata.normalize("NFKC", str(text)).casefold())


def _index_terms(text):
    # Conservative inflection normalization for retrieval, not semantic proof.
    tokens = _terms(text)
    return [t[:-1] if len(t)>4 and t.endswith("s") and not t.endswith(("ss","us","is","ics")) else t
            for t in tokens]


class 文書参照供給器:
    """Read-only BM25 over caller-supplied, independently sourced records.

    Lexical ranking is a retrieval aid, not evidence of truth or entailment.
    Original records and provenance pass through without rewriting.
    """
    名称 = "nanoDora文書参照"
    並列安全 = True

    def __init__(self, records):
        self.records = tuple(records)
        if any(not isinstance(r, 参照記録) for r in self.records):
            raise TypeError("参照記録が必要")
        if len({r.識別子 for r in self.records}) != len(self.records):
            raise ValueError("参照識別子の重複")
        self.postings = defaultdict(list)
        self.lengths = []
        for i, record in enumerate(self.records):
            tokens = _index_terms(record.対象 + " " + record.内容)
            self.lengths.append(len(tokens))
            for token, count in Counter(tokens).items():
                self.postings[token].append((i, count))
        self.avg = sum(self.lengths) / max(1, len(self.records)) or 1

    def 検索(self, 問合せ, 上限=8):
        scores = defaultdict(float)
        for token in sorted(set(_index_terms(問合せ))):
            postings = self.postings.get(token, ())
            weight = log(1 + (len(self.records) - len(postings) + .5) / (len(postings) + .5))
            for i, tf in postings:
                norm = 1.2 * (.25 + .75 * self.lengths[i] / self.avg)
                scores[i] += weight * tf * 2.2 / (tf + norm)
        return tuple(self.records[i] for i in sorted(scores, key=lambda i: (-scores[i], i))[:上限])


def 公開参照供給器(*, timeout=8.0):
    """Explicitly enabled network retrieval from independent publications."""
    from minidora.標準参照 import 一般知識参照供給器
    provider = 一般知識参照供給器(
        OpenAlex_API_key=None, EuropePMC有効=True, EuropePMC同義語展開=False,
        Crossref有効=True, Wikipedia言語=("en", "ja"), timeout=timeout,
        最大本文文字数=6000, 並列=False, 最大並列=1,
    )
    provider.nanoDora外部通信 = True
    return provider


@dataclass(frozen=True)
class 支援設定:
    参照供給器: object = None
    外部通信: bool = False
    計算: bool = True
    最大検索回数: int = 24
    一検索上限: int = 4
    最大回復回数: int = 3
    演算器: object = None

    def __post_init__(self):
        if type(self.外部通信) is not bool or type(self.計算) is not bool:
            raise ValueError("通信・計算は真偽値")
        for value, max_value in ((self.最大検索回数, 256), (self.一検索上限, 16), (self.最大回復回数, 6)):
            if type(value) is not int or not 1 <= value <= max_value:
                raise ValueError("支援設定の範囲外")
        if self.参照供給器 is not None and not callable(getattr(self.参照供給器, "検索", None)):
            raise TypeError("参照供給器には検索作用が必要")
        if getattr(self.参照供給器, "nanoDora外部通信", False) and not self.外部通信:
            raise ValueError("公開参照には外部通信の明示許可が必要")
        if self.演算器 is not None and (not self.計算 or not callable(getattr(self.演算器, "計算実行", None))):
            raise TypeError("演算器は計算IR実行契約を満たす必要がある")


class 観測セッション:
    """Per-judgment bounded adapter; no cross-question memory or answer field."""
    名称 = "nanoDora支援観測"
    並列安全 = False
    診断内再試行 = True

    def __init__(self, config, question, reserved_ids=()):
        self.config = config
        self.question = " ".join(_terms(question))
        self.calls = 0
        self.cache = {}
        self.events = Counter()
        self.observed_ids = set()
        self.reserved_ids = frozenset(reserved_ids)
        self.records_by_id = {}

    def 検索診断(self, 問合せ, 上限=8):
        q = str(問合せ)
        limit = min(上限, self.config.一検索上限)
        key = (q, limit)
        def denied(reason):
            self.events[reason] += 1
            return (), 参照取得診断(q, self.名称, "失敗", 0, 1, reason)

        # In network mode no unmodified full question may leave the process.
        # Callers must still authorize sending derived relation queries.
        if self.config.外部通信 and self.question and (
            f" {self.question} " in f" {' '.join(_terms(q))} "
        ):
            return denied("FULL_QUESTION_BLOCKED")
        if key in self.cache:
            self.events["CACHE"] += 1
            return self.cache[key]
        if self.calls >= self.config.最大検索回数:
            return denied("SEARCH_BUDGET_EXHAUSTED")
        self.calls += 1
        try:
            records, diagnostic = 参照検索を診断(
                self.config.参照供給器, q, limit, 最大試行=1,
            )
            if any(not isinstance(record, 参照記録) for record in records):
                raise TypeError("供給器は参照記録のみ返却できる")
            records = tuple(records[:limit])
            if self.config.外部通信:
                records = tuple(replace(r, 識別子=r.識別子 + ":fragment:" +
                    sha256((r.内容+"\x1f"+str(r.時点)+"\x1f"+str(r.範囲)).encode()).hexdigest()[:24])
                    if r.供給器.startswith("Wikipedia:") else r for r in records)
            # A retrieved document cannot replace caller evidence, arithmetic
            # provenance, or a prior observation with different content.
            if any(r.識別子 in self.reserved_ids or r.識別子.startswith("compute:")
                   or (r.識別子 in self.records_by_id and self.records_by_id[r.識別子] != r)
                   for r in records) or len({r.識別子 for r in records}) != len(records):
                raise ValueError("reference identity conflict")
            self.records_by_id.update((r.識別子, r) for r in records)
            diagnostic = replace(diagnostic, 取得件数=len(records))
        except Exception as error:
            records = ()
            diagnostic = 参照取得診断(q, self.名称, "失敗", 0, 1, type(error).__name__)
        self.observed_ids.update(record.識別子 for record in records)
        self.events[diagnostic.状態] += 1
        if diagnostic.状態 in {"取得", "空"}:
            self.cache[key] = (records, diagnostic)
        return records, diagnostic

    def 検索(self, 問合せ, 上限=8):
        return self.検索診断(問合せ, 上限)[0]
