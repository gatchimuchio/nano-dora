# SPDX-License-Identifier: Apache-2.0
"""Public, input-independent composition of scientific calculation and live reference acquisition."""
import re
from collections import Counter, OrderedDict
from threading import Lock
from minidora.HDS参照 import HDS参照検索, HDS参照予算選択
from minidora.HDS選択継承循環 import 参照成果名, 回答成果名
from minidora.HDS駆動コア import HDS駆動コア
from minidora.参照 import 参照取得診断
from minidora.標準参照 import 一般知識参照供給器
from minidora.計算実行器 import 計算実行器
from .general_science import GeneralScientificCore, proposal
from .reference_reasoning import independent_records
from dataclasses import replace
from .live_transport_backoff import wrap

def normalized(text):
    return " ".join(re.findall(r"\w+", text.casefold()))


class LiveScientificReferences:
    並列安全 = False
    診断内再試行 = True
    名称 = "nanoDora公開科学参照"

    def __init__(self, question):
        self.base = 一般知識参照供給器(
            OpenAlex_API_key=None, EuropePMC有効=True, EuropePMC同義語展開=False,
            Crossref有効=True, Wikipedia言語=("en",), timeout=8.0,
            最大本文文字数=6000, 並列=True, 最大並列=4,
        )
        self.transport_stats = Counter()
        self._transport_lock = Lock()
        # Counters are diagnostic only, not an input to any decision.
        for leaf in self.base._供給器群:
            # Use this public project's repository as contact URL; do not
            # invent a mailto address or transmit a private user identity.
            leaf.user_agent = "nano-dora/0.2 (https://github.com/gatchimuchio/nano-dora; scientific reference client)"
            leaf._get_json = wrap(leaf._get_json, leaf.名称,
                                  lambda event, name=leaf.名称: self._count_transport(name,event))
        self.raw_question = question
        self.question = normalized(question)
        self.status = Counter()
        self.children = Counter()
        self.blocked = 0
        self.filtered = 0
        self.query_cache = OrderedDict()
        self.query_cache_hits = 0
        self.query_limit = None
        self.query_attempts = 0
        self.budget_skips = 0

    def _count_transport(self, provider, event):
        with self._transport_lock:
            self.transport_stats[f"{provider}:{event}"] += 1

    def 検索診断(self, query, limit=8):
        query = " ".join(str(query).split())
        if self.question and (query_norm := normalized(query)) and (
            f" {self.question} " in f" {query_norm} "
        ):
            self.blocked += 1
            return (), 参照取得診断("[省略]", self.名称, "失敗", 0, 1, "原問題全文は外部送信しない")
        # Exact successful observations are reusable only inside this one
        # decision. A budget refusal is not counted as a provider failure.
        key = (query, limit)
        if key in self.query_cache:
            self.query_cache_hits += 1
            self.query_cache.move_to_end(key)
            return self.query_cache[key]
        if self.query_limit is not None and self.query_attempts >= self.query_limit:
            self.budget_skips += 1
            return (), 参照取得診断("[予算上限]", self.名称, "失敗", 0, 1, "当該判断の外部検索予算終了")
        self.query_attempts += 1
        values, diagnostic = self.base.検索診断(query, limit)
        self.status[diagnostic.状態] += 1
        for child in diagnostic.子診断:
            self.children[f"{child.供給器}:{child.状態}"] += 1
        clean = independent_records(self.raw_question, tuple(values))
        self.filtered += len(values) - len(clean)
        if len(clean) != len(values):
            diagnostic = replace(diagnostic, 取得件数=len(clean), 状態="空" if not clean else diagnostic.状態)
        if diagnostic.状態 in ("取得", "空"):
            self.query_cache[key] = (clean, diagnostic)
            while len(self.query_cache) > 64:
                self.query_cache.popitem(last=False)
        return clean, diagnostic

    def 検索(self, query, limit=8):
        return self.検索診断(query, limit)[0]



def execute_live_science(compiler, text, options, *, profile="general"):
    """Execute one ordinary scientific request with explicitly enabled retrieval."""
    provider = LiveScientificReferences(text)
    metrics = {}
    core = HDS駆動コア(HDSコンパイラ=compiler, 最大作用回数=40)
    kernel = compiler.問題コンパイル束(text, options)
    closed = proposal(kernel, text, options) if profile == "general" else None
    # Bound real external calls by the existing effort level: normal/high/max
    # have 6/12/16 observations. This is product policy, not a dataset setting.
    if profile == "general" and hasattr(provider, "query_limit"):
        provider.query_limit = HDS参照予算選択(kernel.意味IR).取得上限
    diagnostics = []
    initial = tuple(HDS参照検索(
        provider, kernel.意味IR, 観測要求=tuple(kernel.参照観測要求), 診断収集=diagnostics,
    ))
    metrics["initial_refs"] = len(initial)
    final = core.選択実行(
        text, options, 初期参照=initial, 初期参照診断=tuple(diagnostics),
        参照供給器=provider, 計算実行器_=計算実行器(), 既存能力継承=(profile == "development"),
        最大回復回数=0 if closed is not None else 6, カーネル正本=kernel,
    )
    baseline = final.状態.成果辞書()
    references = baseline.get(参照成果名, initial)
    metrics["final_refs"] = len(references)
    metrics["off_choice"] = baseline.get(回答成果名) if final.終端.value == "COMMIT" else None
    metrics["off_status"] = final.終端.value
    if profile == "development":
        from .scientific import ScientificCore
        specialist = ScientificCore(HDSコンパイラ=compiler, 最大作用回数=40)
    else:
        specialist = GeneralScientificCore(HDSコンパイラ=compiler, 最大作用回数=40)
    result = specialist.選択実行(text, options, _同入力基準=final, 初期参照=references, カーネル正本=kernel)
    transport = dict(getattr(provider, "transport_stats", {}))
    providers = dict(provider.children)
    providers.update({f"transport:{key}": value for key,value in transport.items()})
    metrics.update(live_queries=dict(provider.status), provider_status=providers,
                   full_question_queries_blocked=provider.blocked,
                   transport_activity=transport, science_profile=profile,
                   filtered_reference_count=getattr(provider, "filtered", 0),
                   reference_query_budget=getattr(provider, "query_limit", None),
                   reference_budget_skips=getattr(provider, "budget_skips", 0),
                   query_cache_hits=getattr(provider, "query_cache_hits", 0),
                   closed_input_proof=closed is not None)
    return result, metrics
