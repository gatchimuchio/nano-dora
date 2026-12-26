# SPDX-License-Identifier: Apache-2.0
"""Evidence capabilities for the HDS core; no capability returns a choice.

The caller explicitly selects a reference source. Each judgment gets a fresh
bounded observation session; the core owns the query, evaluation and terminal.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from hashlib import sha256
from heapq import nsmallest
from math import log
from urllib.parse import urlsplit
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
        # These are immutable corpus statistics, not per-question observations.
        self._norms = tuple(1.2 * (.25 + .75 * length / self.avg) for length in self.lengths)
        self._definition_index = None
        self._frame_index = None
        self._weights = {token: log(1 + (len(self.records) - len(postings) + .5) / (len(postings) + .5))
                         for token, postings in self.postings.items()}

    def 資料フレーム検索(self, projection, 上限=8):
        if self._frame_index is None:
            from .source_frame_index import SourceFrameIndex
            self._frame_index=SourceFrameIndex(self,_index_terms)
        return self._frame_index.lookup(projection,上限)

    def 定義検索(self, request, 上限=8):
        if self._definition_index is None:
            from .definition_index import 定義資料索引
            self._definition_index=定義資料索引(self.records)
        return self._definition_index.lookup(request,上限)

    def 検索(self, 問合せ, 上限=8):
        scores = defaultdict(float)
        for token in sorted(set(_index_terms(問合せ))):
            postings = self.postings.get(token, ())
            if not postings:
                continue
            weight = self._weights[token]
            for i, tf in postings:
                # Preserve operation order and floating-point ties exactly.
                scores[i] += weight * tf * 2.2 / (tf + self._norms[i])
        # A bounded heap preserves the identical deterministic rank (including
        # document order for ties) without globally sorting a large corpus.
        rank = lambda i: (-scores[i], i)
        if 上限 < 0:  # Preserve the original Python slice behavior.
            ordered = sorted(scores, key=rank)[:上限]
        else:
            ordered = nsmallest(上限, scores, key=rank)
        return tuple(self.records[i] for i in ordered)


class Web検索供給器:
    """Host WebRUN-like callback: receives only core-generated search queries.

    The host returns published source passages, not an answer or generated
    reasoning. No authentication is implemented here; the host owns transport.
    """
    名称 = "nanoDoraWebSearch"
    nanoDora外部通信 = True
    並列安全 = False

    def __init__(self, search):
        if not callable(search):
            raise TypeError("Web検索には検索関数が必要")
        self.search = search

    def 検索(self, 問合せ, 上限=8):
        rows = self.search(str(問合せ), int(上限))
        records = {}
        for row in rows:
            if not isinstance(row, dict) or not {"url", "title", "text"} <= row.keys():
                raise ValueError("Web検索は出典URL・題名・原文を返す必要がある")
            if set(row) - {"url", "title", "text", "published", "scope"}:
                raise ValueError("Web検索の未定義項目")
            if any(not isinstance(row[k], str) or not row[k].strip() for k in ("url", "title", "text")):
                raise ValueError("Web参照が空または不正")
            url = urlsplit(row["url"])
            if url.scheme not in ("http", "https") or not url.hostname or url.username or url.password:
                raise ValueError("Web参照のURLが不正")
            if len(row["text"]) > 32000:
                raise ValueError("Web参照の本文上限")
            if any(k in row and not isinstance(row[k],str) for k in ("published","scope")):
                raise ValueError("Web参照の条件が不正")
            identity = "web:" + sha256((row["url"] + "\x1f" + row["text"] + "\x1f"
                + str(row.get("published")) + "\x1f" + str(row.get("scope"))).encode()).hexdigest()
            records[identity] = 参照記録(identity, row["title"], row["text"], row["url"], self.名称,
                                          範囲=row.get("scope"), 条件=(("publication_date",row["published"]),) if "published" in row else ())
            if len(records) >= 上限:
                break
        return tuple(records.values())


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
    登録能力: tuple = ()
    登録資料能力: tuple = ()
    資料構文化メモリ: object = None

    def __post_init__(self):
        if self.資料構文化メモリ is not None:
            from .source_memory import 資料構文化記憶
            if not isinstance(self.資料構文化メモリ,資料構文化記憶) or self.外部通信 or (self.参照供給器 is not None and type(self.参照供給器) is not 文書参照供給器):
                raise ValueError("資料構文化メモリは固定資料または固定文書供給器に限定")
        if not isinstance(self.登録能力,tuple) or not isinstance(self.登録資料能力,tuple):
            raise TypeError("登録能力は不変tuple")
        names=[]
        for module in self.登録能力:
            if not all(isinstance(getattr(module,k,None),str) and getattr(module,k).strip() for k in ("名前","版")) or not any(callable(getattr(module,n,None)) for n in ("観測","記憶観測")):
                raise TypeError("登録能力の観測契約が不正")
            names.append(module.名前)
        for module in self.登録資料能力:
            if not all(isinstance(getattr(module,k,None),str) and getattr(module,k).strip() for k in ("名前","版")) or not callable(getattr(module,"資料観測",None)):
                raise TypeError("登録資料能力の観測契約が不正")
            names.append(module.名前)
        if len(set(names))!=len(names):
            raise ValueError("登録能力名の重複")
        if (self.登録能力 or self.登録資料能力) and not self.計算:
            raise ValueError("登録演算能力には計算許可が必要")
        if type(self.外部通信) is not bool or type(self.計算) is not bool:
            raise ValueError("通信・計算は真偽値")
        for value, max_value in ((self.最大検索回数, 256), (self.一検索上限, 16), (self.最大回復回数, 6)):
            if type(value) is not int or not 1 <= value <= max_value:
                raise ValueError("支援設定の範囲外")
        if self.外部通信 and self.参照供給器 is None:
            object.__setattr__(self, "参照供給器", 公開参照供給器())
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

    def __init__(self, config, question, reserved_ids=(), *, formula_query=None, formula_request=None, hypotheses=(), compiler=None):
        self.config = config
        self.compiler = compiler
        self.question = " ".join(_terms(question))
        self.calls = 0
        self.cache = {}
        self.events = Counter()
        self.observed_ids = set()
        self.reserved_ids = frozenset(reserved_ids)
        self.records_by_id = {}
        self.formula_query = formula_query
        self.formula_request = formula_request
        self.formula_asked = set()
        self.formula_records = {}
        self.semantic_query = None
        self.semantic_asked = False
        self.record_queries = []
        self.frame_projections = []
        self.definition_request = None
        self.definition_asked = False
        from .reasoning_memory import 推論作業記憶
        self.memory = 推論作業記憶(hypotheses)

    def 検索診断(self, 問合せ, 上限=8):
        # Only on a core-scheduled observation. The original request remains
        # primary; a grounded missing premise may use one remaining search.
        # Symmetric participant lookups are restricted to a fixed local
        # corpus. They never transmit answer choices to a network provider.
        if (self.frame_projections and not self.config.外部通信
                and type(self.config.参照供給器) is 文書参照供給器
                and (not self.semantic_query or self.semantic_asked)):
            projection=self.frame_projections.pop(0)
            self.events["FRAME_INDEX_QUERY"]+=1
            records,diagnostic=self._検索診断(projection.subject+" "+projection.relation,上限,
                                              frame_projection=projection)
            if records:
                return records,diagnostic
        if self.record_queries and not self.config.外部通信:
            q=self.record_queries.pop(0)
            self.events["RECORD_QUERY"]+=1
            records,diagnostic=self._検索診断(q,上限)
            if records:
                return records,diagnostic
        if self.semantic_query and not self.semantic_asked:
            self.semantic_asked=True
            self.events["SEMANTIC_QUERY"]+=1
            records, diagnostic = self._検索診断(self.semantic_query, 上限)
            if records:
                return records,diagnostic
        if (self.definition_request is not None and not self.definition_asked and
                self.calls < self.config.最大検索回数 and not self.config.外部通信
                and type(self.config.参照供給器) is 文書参照供給器):
            self.definition_asked=True
            self.events["DEFINITION_INDEX_QUERY"]+=1
            records,diagnostic=self._検索診断(self.definition_request.query,上限,
                                              definition_request=self.definition_request)
            if records:
                return records,diagnostic
        if self.semantic_asked and self.calls < self.config.最大検索回数:
            query=self.memory.missing_predicate_query()
            if query is not None:
                self.events["MISSING_PREDICATE_QUERY"]+=1
                records,diagnostic=self._検索診断(query,上限)
                if records:
                    return records,diagnostic
        records, diagnostic = self._検索診断(問合せ, 上限)
        remaining = min(上限, self.config.一検索上限) - len(records)
        if remaining > 0 and self.calls < self.config.最大検索回数:
            if self.formula_query is not None and self.formula_request is not None:
                from .formula_support import read_equations
                from .equation_memory import missing_equation_queries
                from .reasoning_memory import unscoped
                for rid,record in self.records_by_id.items():
                    if rid not in self.formula_records:
                        self.formula_records[rid]=read_equations(rid,record.内容) if unscoped(record) else ()
                queries=missing_equation_queries(tuple(e for fs in self.formula_records.values() for e in fs),self.formula_request)
                query=next((q for q in queries if q not in self.formula_asked),None)
                if query:
                    self.formula_asked.add(query)
                    self.events["MISSING_EQUATION_QUERY"]+=1
            else:
                query = self.memory.missing_query()
            if query is not None:
                extra, extra_diag = self._検索診断(query, remaining, projected_law=bool(self.formula_query))
                if extra:
                    merged = tuple({r.識別子:r for r in (*records,*extra)}.values())
                    return merged, replace(diagnostic, 状態="取得", エラー=None,
                                           取得件数=len(merged), 子診断=(diagnostic,extra_diag))
                return records, replace(diagnostic, 子診断=(*diagnostic.子診断,extra_diag))
        return records, diagnostic

    def _検索診断(self, 問合せ, 上限=8, *, projected_law=False, definition_request=None, frame_projection=None):
        q = str(問合せ)
        limit = min(上限, self.config.一検索上限)
        def denied(reason):
            self.events[reason] += 1
            return (), 参照取得診断(q, self.名称, "失敗", 0, 1, reason)

        # In network mode no unmodified full question may leave the process.
        # Callers must still authorize sending derived relation queries.
        if self.config.外部通信 and self.formula_query is None and self.question and (
            f" {self.question} " in f" {' '.join(_terms(q))} "
        ):
            return denied("FULL_QUESTION_BLOCKED")
        # Compiler-projected law request: the core may issue additional
        # candidate-matching observations, but numeric choices and original
        # problem values are not legitimate search terms for a law lookup.
        if self.config.外部通信 and self.formula_query is not None and not projected_law:
            q = self.formula_query
        key = (q, limit)
        if definition_request is not None:
            key=(q,limit,"definition-index",definition_request)
        elif frame_projection is not None:
            key=(q,limit,"frame-index",frame_projection)
        if key in self.cache:
            self.events["CACHE"] += 1
            return self.cache[key]
        if self.calls >= self.config.最大検索回数:
            return denied("SEARCH_BUDGET_EXHAUSTED")
        self.calls += 1
        try:
            provider=self.config.参照供給器
            if definition_request is not None:
                if self.config.外部通信 or type(provider) is not 文書参照供給器:
                    return denied("DEFINITION_INDEX_LOCAL_ONLY")
                from .definition_index import 定義索引供給器
                provider=定義索引供給器(provider,definition_request)
            elif frame_projection is not None:
                if self.config.外部通信 or type(provider) is not 文書参照供給器:
                    return denied("FRAME_INDEX_LOCAL_ONLY")
                from .source_frame_index import FrameProvider
                provider=FrameProvider(provider,frame_projection)
            records, diagnostic = 参照検索を診断(
                provider, q, limit, 最大試行=1,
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
            self.memory.observe(records)
            if self.compiler is not None:
                self.compiler.資料記憶追加(records)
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
