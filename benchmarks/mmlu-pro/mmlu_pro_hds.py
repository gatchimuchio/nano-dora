"""HDS admission and verification for the dedicated MMLU-Pro module."""

from __future__ import annotations

from dataclasses import asdict
from string import ascii_uppercase

from minidora.HDS実行主体 import HDS作用結果, HDS作用状態, HDS関数作用
from minidora.HDS選択継承循環 import 入力残差影成果名, 回答成果名, 選択閉包状態
from minidora.HDS駆動コア import HDS駆動コア
from minidora.HDS中間表現 import 値状態

from mmlu_pro_proof import MMLUProof, find_proof, verify_proof


MODULE_NAME = "MMLU-Pro structured mathematics, logic and graph theory"
PROOF_STATE = "nanoDora:mmluPro:proof"
PROPOSED_STATE = "nanoDora:mmluPro:proposed"
TRANSITION_STATE = "nanoDora:mmluPro:marketTransition"
_BLOCKED = {値状態.未確定, 値状態.未観測, 値状態.矛盾, 値状態.留保}


def _choice_coordinate_order(item) -> int:
    identifier = str(item.座標ID)
    suffix = identifier.removeprefix("選択肢:")
    if suffix.isdecimal():
        return int(suffix)
    if len(suffix) == 1 and "A" <= suffix <= "Z":
        return ord(suffix) - ord("A")
    return 10**9


def _market_binding(kernel, question, choices, proof):
    """Ground a split directional phrase only against its original source.

    The English transition parser can retain just the article in 'to the
    left/right'. Never resolve an arbitrary transition by its reason string:
    the HDS reason representation may collapse distinct pending edges.
    """
    if proof.rule != "markets_shocks":
        return None
    from mmlu_markets import equilibrium_transition

    pending = [x for x in kernel.コア入力.残差 if x.種別 == "未閉包状態遷移"]
    if len(pending) != 1 or pending[0].影響参照:
        return None
    ir = kernel.意味IR
    raw = [x for x in ir.残差 if x.種別 == "未閉包状態遷移"]
    if (len(raw) != 1 or raw[0].影響座標 or raw[0].残差ID != pending[0].ID
            or raw[0].原文 != pending[0].原文 or raw[0].理由 != pending[0].理由):
        return None
    if kernel.コア入力.原文 != question:
        return None
    sources = [x for x in ir.座標 if x.座標ID == "src"]
    nodes = [x for x in ir.座標 if x.種別 == "動態.状態"]
    premises = [x for x in ir.座標 if x.種別 == "条件.前提"]
    conditions = [x for x in kernel.コア入力.条件 if x.種別 == "前提"]
    if (any(len(group) != 1 for group in (sources, nodes, premises, conditions))
            or any(x.値状態 in _BLOCKED for x in (*sources, *nodes, *premises))
            or sources[0].内容 != question or conditions[0].状態 != "確定"
            or conditions[0].ID != premises[0].座標ID or conditions[0].内容 != premises[0].内容):
        return None
    # Only the incomplete article-shaped endpoint can be resolved here.
    article = str(nodes[0].内容)
    if article.casefold() != "the" or pending[0].原文 != f"? -> {article}":
        return None
    endpoints = equilibrium_transition(sources[0].内容, choices, proof)
    if not endpoints or endpoints[0] != " ".join(str(premises[0].内容).casefold().split()):
        return None
    item = pending[0]
    return f"HDS残差:{item.種別}:{item.理由}", (item.ID, item.原文, *endpoints)


class MMLUProCore(HDS駆動コア):
    """Use MMLU-Pro proofs before the unchanged HDS core fallback."""

    def module_action(self, kernel, question: str, choices: tuple[str, ...]) -> MMLUProof | None:
        ir = kernel.意味IR
        rows = sorted(
            (item for item in ir.座標 if str(item.座標ID).startswith("選択肢:")),
            key=_choice_coordinate_order,
        )
        if len(rows) != len(choices):
            return None
        if tuple(str(item.内容) for item in rows) != choices:
            return None
        if any(item.値状態 in _BLOCKED for item in rows):
            return None
        return find_proof(question, choices)

    def module_only(self, question: str, choices, *, カーネル正本=None, 初期参照=()):
        """Evaluate only this module for paired scoring; None means exact core fallback."""
        choices = tuple(choices)
        kernel = カーネル正本 or self.HDSコンパイラ.問題コンパイル束(question, choices)
        proof = self.module_action(kernel, question, choices)
        if proof is None:
            return None
        return self._execute_with_mmlu_proof(question, choices, proof, kernel, 初期参照)

    def 選択実行(self, 問合せ, 選択肢, *, _同入力基準=None, **kwargs):
        choices = tuple(選択肢)
        kernel = kwargs.get("カーネル正本")
        if kernel is None:
            kernel = self.HDSコンパイラ.問題コンパイル束(問合せ, choices)
            kwargs["カーネル正本"] = kernel
        proof = self.module_action(kernel, 問合せ, choices)
        if proof is not None:
            result = self._execute_with_mmlu_proof(
                問合せ, choices, proof, kernel, kwargs.get("初期参照", ())
            )
            if result.終端.value == "COMMIT":
                return result
        if _同入力基準 is not None:
            return _同入力基準
        return super().選択実行(問合せ, choices, **kwargs)

    def _execute_with_mmlu_proof(self, question, choices, proof, kernel, initial_refs=()):
        unresolved = frozenset(
            f"HDS残差:{item.種別}:{item.理由}"
            for item in kernel.コア入力.残差
            if item.種別 == "未解共参照" and not item.影響参照
        )

        binding = _market_binding(kernel, question, choices, proof)
        resolvable = unresolved | ({binding[0]} if binding else set())
        extra_keys = (TRANSITION_STATE,) if binding else ()

        def propose(_state):
            return HDS作用結果(
                HDS作用状態.成立,
                追加状態=frozenset({PROPOSED_STATE}),
                成果=((PROOF_STATE, asdict(proof)),),
                理由=(f"MMLU_PROOF:{proof.rule}",),
            )

        def verify(state):
            recorded = state.成果辞書().get(PROOF_STATE)
            if recorded != asdict(proof) or not verify_proof(question, choices, proof):
                return HDS作用結果(HDS作用状態.保留, 理由=("MMLU_PROOF_MISMATCH",))
            shadow = frozenset(state.残差) & unresolved
            resolved = shadow
            extra = ()
            if binding:
                token, witness = binding
                if token not in state.残差 or _market_binding(kernel, question, choices, proof) != binding:
                    return HDS作用結果(HDS作用状態.保留, 理由=("MMLU_TRANSITION_MISMATCH",))
                resolved = shadow | {token}
                extra = ((TRANSITION_STATE, witness),)
            return HDS作用結果(
                HDS作用状態.成立,
                追加状態=frozenset({選択閉包状態}),
                解消残差=resolved,
                成果=(
                    (回答成果名, ascii_uppercase[proof.index]),
                    (入力残差影成果名, tuple(sorted(shadow))),
                    *extra,
                ),
                理由=("MMLU_PROOF_UNIQUE_CHOICE_VERIFIED",),
            )

        from minidora.HDS選択継承循環 import 参照成果名

        result = self.実行(
            question,
            目的=("MMLU-Proの構造計算証明を照合する",),
            要求状態=(選択閉包状態,),
            カーネル正本=kernel,
            初期成果={参照成果名: tuple(initial_refs)},
            追加作用=(
                HDS関数作用(
                    "nanoDora/mmlu-pro/propose",
                    propose,
                    出力状態=(PROPOSED_STATE,),
                    生成成果=(PROOF_STATE,),
                    根拠=(proof.rule, proof.expression),
                ),
                HDS関数作用(
                    "nanoDora/mmlu-pro/verify",
                    verify,
                    入力状態=(PROPOSED_STATE,),
                    出力状態=(選択閉包状態,),
                    読取成果=(PROOF_STATE,),
                    解消対象=tuple(sorted(resolvable)),
                    生成成果=(回答成果名, 入力残差影成果名, *extra_keys),
                ),
            ),
        )
        if result.終端.value == "COMMIT" and result.状態.成果辞書().get(回答成果名) is not None:
            return result
        return result


__all__ = ["MODULE_NAME", "MMLUProCore"]
