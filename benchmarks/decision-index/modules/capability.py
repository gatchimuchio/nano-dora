"""Optional benchmark actions. A rejected action inherits the exact OFF result.

The dispatcher alone knows the benchmark. No IDs, source labels, target data,
other benchmark modules or stored predictions reach the proposal functions.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from hashlib import sha256
from importlib import import_module
import json
from string import ascii_uppercase

from .evidence import Evidence

SCOPES = {
    "evalsafe": "evs-public-",
    "when2call": "w2c-",
    "hle": "hle-",
    "paperclip": "paperclip-",
    "omniscience": "omniscience-",
    "symmetry": "symmetry-",
}
_PROPOSAL = "nanoDora:decision:proposed"
_PROOF = "nanoDora:decision:proof"


@dataclass(frozen=True)
class Proposal:
    scope: str
    digest: str
    evidence: Evidence


def _args(item):
    return (item["question"], tuple(item["candidates"]),
            tuple(dict(m) for m in item["materials"]), item["kind"])


def _digest(scope, item):
    raw = json.dumps([scope, *_args(item)], sort_keys=True, ensure_ascii=False,
                     separators=(",", ":")).encode("utf-8")
    return sha256(raw).hexdigest()


def _plugin(scope):
    if scope == "combined":
        from . import combined
        return combined
    if scope not in SCOPES:
        raise ValueError("Unknown benchmark")
    return import_module(f"modules.{scope}.proof")


def propose(scope, item):
    if set(item) != {"request_id", "question", "kind", "candidates", "materials"}:
        raise ValueError("Expected inference input only")
    if (not isinstance(item["request_id"], str) or not item["request_id"]
            or (scope != "combined" and not item["request_id"].startswith(SCOPES[scope]))):
        raise ValueError("Benchmark mismatch")
    question, choices, materials, kind = _args(item)
    if not isinstance(question, str) or not question.strip() or not isinstance(kind, str):
        raise ValueError("Invalid question or kind")
    if not isinstance(item["candidates"], list) or not all(isinstance(x, str) and x.strip() for x in choices):
        raise ValueError("Invalid choices")
    if not isinstance(item["materials"], list) or len(materials) > 64:
        raise ValueError("Invalid materials")
    if any(set(m) - {"識別子", "本文", "題名", "出典"} or not {"識別子", "本文"} <= set(m)
           or any(not isinstance(v, str) or not v.strip() for v in m.values()) for m in materials):
        raise ValueError("Only declared input material fields are accepted")
    if len({m["識別子"] for m in materials}) != len(materials):
        raise ValueError("Duplicate material identifier")
    if (len(choices) < 2 or (len(choices) > 26 and scope not in {"evalsafe", "combined"})
            or len(set(choices)) != len(choices)):
        return None
    proof = _plugin(scope).propose(question, choices, materials, kind)
    if proof is None:
        return None
    if (not isinstance(proof, Evidence) or type(proof.index) is not int
            or not 0 <= proof.index < len(choices) or not isinstance(proof.rule, str)
            or not proof.rule or not isinstance(proof.facts, tuple) or not proof.facts
            or not all(isinstance(x, str) and x for x in proof.facts)):
        raise ValueError("Malformed evidence")
    return Proposal(scope, _digest(scope, item), proof)


def verify(scope, item, proposal):
    if (not isinstance(proposal, Proposal) or proposal.scope != scope
            or proposal.digest != _digest(scope, item)
            or not isinstance(proposal.evidence, Evidence)
            or type(proposal.evidence.index) is not int):
        return False
    if propose(scope, item) != proposal:
        return False
    question, choices, materials, kind = _args(item)
    mod = _plugin(scope)
    proof = proposal.evidence
    if not mod.verify(question, choices, materials, kind, proof):
        return False
    reverse = mod.propose(question, choices[::-1], materials, kind)
    return (reverse is not None and reverse.index == len(choices) - 1 - proof.index
            and reverse.rule == proof.rule and mod.verify(question, choices[::-1], materials, kind, reverse))


def _kernel_matches(kernel, choices):
    from minidora.HDS中間表現 import 値状態

    blocked = {値状態.未確定, 値状態.未観測, 値状態.矛盾, 値状態.留保}
    rows = [x for x in kernel.意味IR.座標 if str(x.座標ID).startswith("選択肢:")]

    def order(x):
        suffix = str(x.座標ID).removeprefix("選択肢:")
        if suffix.isdecimal():
            return int(suffix)
        return ascii_uppercase.index(suffix) if len(suffix) == 1 and suffix in ascii_uppercase else -1

    rows.sort(key=order)
    return (tuple(str(x.内容) for x in rows) == choices
            and len({order(x) for x in rows}) == len(rows)
            and all(order(x) >= 0 and x.値状態 not in blocked for x in rows))


def admit(scope, item, proposal):
    """Run the candidate through the actual HDS loop. None means inherit OFF."""
    if len(item["candidates"]) > 26:
        raise ValueError("Use admit_wide for an oversized EvalSafe comparison")
    return _admit_window(scope, item, proposal, tuple(range(len(item["candidates"]))))


def admit_wide(item, proposal):
    """Verify the full evidence and require HDS acceptance against every rival.

    Every window includes the proposed text. No local winner may stand in
    for a missing global proof. Window letters never leave this adapter.
    """
    n = len(item["candidates"])
    if (n <= 26 or not isinstance(proposal, Proposal)
            or proposal.scope not in {"evalsafe", "combined"}
            or not proposal.evidence.rule.startswith("evalsafe.")
            or not verify(proposal.scope, item, proposal)):
        return None
    winner = proposal.evidence.index
    others = [i for i in range(n) if i != winner]
    checked = set()
    retained = set()
    windows = []
    for start in range(0, len(others), 25):
        positions = tuple(sorted([winner, *others[start:start+25]]))
        reply = _admit_window(proposal.scope, item, proposal, positions)
        if reply is None or reply["状態"] != "COMMIT":
            return None
        choice = reply["採用"]
        if (choice["本文"] != item["candidates"][winner]
                or choice["ラベル"] != ascii_uppercase[positions.index(winner)]):
            return None
        checked.update(positions)
        retained.update(reply.get("未解のまま保持した入力残差", []))
        windows.append(positions)
    if checked != set(range(n)):
        return None
    return {"state": "COMMIT", "selected_index": winner,
            "reasons": ["EVALSAFE_GLOBAL_PROOF", "HDS_ALL_WINDOWS"],
            "residuals": [], "retained": sorted(retained), "windows": windows,
            "probability_returned": False, "selected_probability": None}


def _admit_window(scope, item, proposal, positions):
    import nanodora
    from minidora.HDS実行主体 import HDS作用結果, HDS作用状態, HDS関数作用
    from minidora.HDS選択継承循環 import 参照成果名, 回答成果名, 選択閉包状態, 入力残差影成果名
    from minidora.HDS駆動コア import HDS駆動コア

    if not verify(scope, item, proposal):
        return None
    proof = proposal.evidence
    local_index = positions.index(proof.index)
    active = tuple(item["candidates"][k] for k in positions)
    request = {"問い": item["question"], "候補": list(active),
               "資料": list(item["materials"])}

    class NotAdmitted(Exception):
        pass

    verified = "nanoDora:decision:verified"
    retained = []

    def execute(compiler, question, choices, refs):
        kernel = compiler.問題コンパイル束(question, choices)
        if tuple(choices) != active or not _kernel_matches(kernel, choices):
            raise NotAdmitted

        # GPQA policy: only unbound coreferences with no affected coordinate
        # can be retained separately. A coordinate-linked residual stays blocking.
        unresolved = frozenset(
            f"HDS残差:{x.種別}:{x.理由}" for x in kernel.コア入力.残差
            if x.種別 == "未解共参照" and not x.影響参照
        )

        def submit(_state):
            return HDS作用結果(
                HDS作用状態.成立, 追加状態=frozenset({_PROPOSAL}),
                成果=((_PROOF, asdict(proposal)),), 理由=(f"DECISION_RULE:{scope}:{proof.rule}",),
            )

        def check(state):
            if state.成果辞書().get(_PROOF) != asdict(proposal) or not verify(scope, item, proposal):
                return HDS作用結果(HDS作用状態.保留, 理由=("DECISION_PROOF_MISMATCH",))
            shadow = frozenset(state.残差) & unresolved
            return HDS作用結果(
                HDS作用状態.成立, 追加状態=frozenset({選択閉包状態}), 解消残差=shadow,
                成果=((回答成果名, ascii_uppercase[local_index]), (verified, proposal.digest),
                    (入力残差影成果名, tuple(sorted(shadow)))),
                理由=("DECISION_EVIDENCE_VERIFIED",),
            )

        result = HDS駆動コア(HDSコンパイラ=compiler).実行(
            question, 目的=("選択問題の根拠を照合する",), 要求状態=(選択閉包状態,),
            カーネル正本=kernel, 初期成果={参照成果名: tuple(refs)},
            追加作用=(
                HDS関数作用(f"nanoDora/{scope}/propose", submit, 出力状態=(_PROPOSAL,),
                          生成成果=(_PROOF,), 根拠=(proof.rule, proposal.digest)),
                HDS関数作用(f"nanoDora/{scope}/verify", check, 入力状態=(_PROPOSAL,),
                          出力状態=(選択閉包状態,), 読取成果=(_PROOF,), 解消対象=tuple(sorted(unresolved)),
                          生成成果=(回答成果名, verified, 入力残差影成果名)),
            ),
        )

        output = result.状態.成果辞書()
        if result.終端.value != "COMMIT" or output.get(verified) != proposal.digest:
            raise NotAdmitted
        retained.extend(output.get(入力残差影成果名, ()))
        return result

    try:
        answer = nanodora.判断(request, _実行構成=execute)
    except NotAdmitted:
        return None
    if retained:
        answer["未解のまま保持した入力残差"] = retained
    if answer["採用"]["ラベル"] != ascii_uppercase[local_index]:
        raise RuntimeError("HDS choice differs from verified proposal")
    return answer


def judge(scope, item):
    """Run a paired comparison on the same request, retaining the complete OFF reply."""
    import nanodora

    proposal = propose(scope, item)
    off = nanodora.判断({"問い": item["question"], "候補": item["candidates"], "資料": item["materials"]})
    adopted = admit(scope, item, proposal) if proposal is not None else None
    return {"off": off, "on": off if adopted is None else adopted, "adopted": adopted is not None,
            "proposal": asdict(proposal) if proposal is not None else None}
