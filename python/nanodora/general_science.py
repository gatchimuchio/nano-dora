# SPDX-License-Identifier: Apache-2.0
"""General scientific decision pipeline, independent of evaluation cohorts.

Only reusable quantity relations, explicit source equations and typed source
propositions participate. Historical science dispatchers are never imported.
All observations are regenerated from the current request at admission.
"""
from dataclasses import asdict, dataclass
from hashlib import sha256
import json
from string import ascii_uppercase

from minidora.HDS駆動コア import HDS駆動コア
from minidora.HDS実行主体 import HDS作用結果, HDS作用状態, HDS関数作用
from minidora.HDS中間表現 import 値状態
from minidora.HDS選択継承循環 import 回答成果名, 参照成果名, 選択閉包状態, 入力残差影成果名
from .quantity_laws import quantity_observations, _candidates
from .formula_support import read_equations, read_request
from .equation_memory import compute_network
from .reference_reasoning import prove_reference_relations, independent_records
from .reasoning_memory import unscoped
from .general_chemistry import match as balance_equation

VERSION = "science-general-2"
PROOF = "nanoDora:科学計算根拠"
PROPOSED = "nanoDora:汎用科学候補形成"
_BLOCKED = {値状態.未確定, 値状態.未観測, 値状態.矛盾, 値状態.留保}


def digest(value):
    return sha256(json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()


@dataclass(frozen=True)
class Proof:
    index: int
    law: str
    value: str
    unit: str | None
    question_sha256: str
    candidates_sha256: str
    value_kind: str
    trace: tuple[str, ...]
    module_version: str = VERSION


def _coherent_unit(dimensions):
    terms = [f"{name}^{power}" if power != 1 else name
             for name, power in zip(("kg","m","s","K","mol","A"), dimensions) if power]
    return " ".join(terms) or "1"


def _derive(kernel, question, choices, references):
    """Derive a value/relationship before matching candidates. No row metadata."""
    results = []
    if (balance := balance_equation(question, choices)) is not None:
        results.append(balance)
    for observation in quantity_observations(kernel, question):
        matches = _candidates(choices, observation.value, observation.display_unit, observation.target)
        if len(matches) != 1:
            return None
        results.append((matches[0], observation.law, str(observation.value), observation.target.si,
                        "exact-si", observation.trace))
    records = independent_records(question, references)
    if records and (request := read_request(question)) is not None:
        eqs = tuple(e for r in records if unscoped(r) for e in read_equations(r.識別子, r.内容))
        observation = compute_network(eqs, request)
        if observation is not None:
            matches = _candidates(choices, observation.value, observation.display, observation.role)
            if len(matches) != 1:
                return None
            results.append((matches[0], "source_equation_network", str(observation.value), _coherent_unit(observation.role.dimensions),
                            "exact-si", observation.trace))
    if (fact := prove_reference_relations(question, choices, records)) is not None:
        results.append((fact.index, fact.law, fact.conclusion, None, "reference", fact.trace))
    # Disagreeing supported consequences cannot be turned into a chosen answer.
    if not results or len({r[0] for r in results}) != 1:
        return None
    return results[0]


def proposal(kernel, question, choices, references=()):
    choices = tuple(choices)
    rows = sorted((x for x in kernel.意味IR.座標 if str(x.座標ID).startswith("選択肢:")), key=lambda x:x.座標ID)
    if tuple(str(x.内容) for x in rows) != choices or any(x.値状態 in _BLOCKED for x in rows):
        return None
    a = _derive(kernel, question, choices, references)
    b = _derive(kernel, question, choices[::-1], references)
    if a is None or b is None or a != (len(choices)-1-b[0], *b[1:]):
        return None
    index, law, value, unit, kind, trace = a
    return Proof(index, law, value, unit, digest(question), digest(choices), kind, tuple(trace))


class GeneralScientificCore(HDS駆動コア):
    """Default public science path. HDS retains final admission and stopping."""
    def 選択実行(self, 問合せ, 選択肢, *, _同入力基準=None, **kwargs):
        choices = tuple(選択肢)
        kernel = kwargs.get("カーネル正本")
        if kernel is None:
            kernel = self.HDSコンパイラ.問題コンパイル束(問合せ, choices)
        kwargs["カーネル正本"] = kernel
        refs = independent_records(問合せ, tuple(kwargs.get("初期参照", ())))
        kwargs["初期参照"] = refs
        # Retain the frozen ordinary HDS/K3 relation/observation abilities.
        # Historical *scientific* dispatchers remain excluded and the worker
        # verifies that none of them were imported.
        kwargs["既存能力継承"] = True
        proof = proposal(kernel, 問合せ, choices, refs)
        if proof is not None:
            # Exclude residuals tied to real candidate/quantity coordinates.
            shadowable = frozenset(
                f"HDS残差:{item.種別}:{item.理由}" for item in kernel.コア入力.残差
                if item.種別 == "未解共参照" and not item.影響参照
            )
            def form(_state):
                return HDS作用結果(HDS作用状態.成立, 追加状態=frozenset({PROPOSED}),
                                  成果=((PROOF, asdict(proof)),), 理由=(f"GENERAL_SCIENCE:{proof.law}",))
            def verify(state):
                if (state.成果辞書().get(PROOF) != asdict(proof)
                        or proposal(kernel, 問合せ, choices, refs) != proof):
                    return HDS作用結果(HDS作用状態.保留, 理由=("GENERAL_SCIENCE_PROOF_MISMATCH",))
                shadows = frozenset(state.残差) & shadowable
                return HDS作用結果(HDS作用状態.成立, 追加状態=frozenset({選択閉包状態}),
                                  解消残差=shadows,
                                  成果=((回答成果名, ascii_uppercase[proof.index]),
                                      (入力残差影成果名, tuple(sorted(shadows)))),
                                  理由=("GENERAL_SCIENCE_PROOF_VERIFIED",))
            decision = self.実行(
                問合せ, 目的=("選択問題を閉包する",), 要求状態=(選択閉包状態,),
                カーネル正本=kernel, 初期成果={参照成果名:refs},
                追加作用=(
                    HDS関数作用("nanoDora/general-science/form", form, 出力状態=(PROPOSED,),
                              生成成果=(PROOF,), 根拠=(proof.law,)),
                    HDS関数作用("nanoDora/general-science/verify", verify, 入力状態=(PROPOSED,),
                              出力状態=(選択閉包状態,), 読取成果=(PROOF,), 解消対象=tuple(sorted(shadowable)),
                              生成成果=(回答成果名, 入力残差影成果名)),
                ),
            )
            if decision.終端.value == "COMMIT" and decision.状態.成果辞書().get(回答成果名) is not None:
                return decision
        if _同入力基準 is not None:
            return _同入力基準
        return super().選択実行(問合せ, choices, **kwargs)
