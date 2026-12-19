# SPDX-License-Identifier: Apache-2.0
"""Bridge independently verified supplied-state readers to the common model.

The input is a supplied state, not a named benchmark or row identifier.
All readers are attempted; conflicting claims and lexical proxies abstain.
No reference is acquired by these readers.
"""
import hashlib
import json
from nanodora import 命題観測


class SuppliedStateReasoning:
    名前="supplied-state-reasoning"
    版="1"

    def 資料観測(self,question,choices,records,kind,memory):
        from modules import combined
        from modules.evidence import Evidence
        materials=tuple({"識別子":r.識別子,"本文":r.内容,"題名":r.対象,"出典":r.由来} for r in records)
        inputs=(question,kind,*choices,*(json.dumps(m,ensure_ascii=False,sort_keys=True) for m in materials))
        signature=hashlib.sha256(json.dumps(inputs,ensure_ascii=False).encode()).hexdigest()
        def derive():
            p=combined.propose(question,choices,materials,kind)
            if p is None or not 0<=p.index<len(choices):
                return ()
            # Historical lexical proxy is a diagnostic, not a proof.
            if "named_choice_context" in p.rule or any("proxy=corroborated_label" in f for f in p.facts):
                return ()
            return str(p.index),p.rule,*p.facts
        value=memory.導出("derive",(signature,),derive)
        if not value:
            return ()
        def verify():
            v=memory.参照("derive")
            p=Evidence(int(v[0]),v[1],v[2:])
            if not combined.verify(question,choices,materials,kind,p):
                return ()
            reverse=combined.propose(question,choices[::-1],materials,kind)
            if reverse is None or reverse.index!=len(choices)-1-p.index or reverse.rule!=p.rule:
                return ()
            return ("verified",) if combined.verify(question,choices[::-1],materials,kind,reverse) else ()
        if not memory.導出("verify",(signature,),verify,依存=("derive",)):
            return ()
        v=memory.参照("derive")
        return (命題観測(choices[int(v[0])],(*v[1:],signature,"derive -> verify")),)


def judge_wide(payload,config):
    """Globally verify a supplied-state proposition, then ask HDS to
    compare it against EVERY alternative in label-bounded windows.
    A local winner never establishes a global proof. No benchmark IDs
    participate, and no window is allowed to substitute its own winner.
    """
    from dataclasses import replace
    from nanodora import 判断, _参照群, _対象, _文字列
    from nanodora.reasoning_memory import 推論作業記憶
    _対象(payload,{"問い","候補"},{"資料","形式"},"wide request")
    if not isinstance(payload["候補"],list):
        raise ValueError("wide candidates must be a list")
    choices=tuple(_文字列(c,"候補") for c in payload["候補"])
    q=_文字列(payload["問い"],"問い")
    kind=payload.get("形式","choice")
    def suspend(reason, windows=0):
        return {"status":"SUSPEND","choice":None,"residuals":[reason],
                "observations":{"wide_windows_verified":windows}}
    if (not 26<len(choices)<=256 or len(set(choices))!=len(choices)
            or kind not in ("choice","score","noul","yes_no")
            or "資料" not in payload or config.外部通信 or config.参照供給器 is not None
            or not config.登録資料能力):
        return suspend("WIDE_INPUT_UNRESOLVED")
    refs=_参照群(payload["資料"])
    memory=推論作業記憶()
    observations={}
    for module in config.登録資料能力:
        key=(module.名前,module.版)
        for item in memory.module_observations(key,lambda:module.資料観測(q,choices,refs,kind,memory.module_memory(key))):
            if item.本文 not in choices:
                raise ValueError("wide observation outside full candidates")
            observations.setdefault(item.本文,[]).extend(f"{key[0]}@{key[1]}: {x}" for x in item.根拠)
    if len(observations)!=1:
        return suspend("WIDE_GLOBAL_PROOF_UNRESOLVED")
    winner,trace=next(iter(observations.items()))
    index=choices.index(winner)
    rivals=[i for i in range(len(choices)) if i!=index]
    checked=set()
    windows=[]
    total_compiled=total_reused=0
    for first in range(0,len(rivals),25):
        positions=tuple(sorted([index,*rivals[first:first+25]]))
        local=tuple(choices[i] for i in positions)
        class BoundWindow:
            名前="global-proof-window"
            版="1"
            def 資料観測(self,question,candidates,records,format,memory):
                if (question,candidates,records,format)!=(q,local,refs,kind):
                    return ()
                return (命題観測(winner,tuple(trace)),)
        window_config=replace(config,登録資料能力=(BoundWindow(),),登録能力=())
        result=判断({**payload,"候補":list(local)},支援=window_config)
        state=result["支援観測"]
        total_compiled+=state["資料構文化記憶"]["compiled"]
        total_reused+=state["資料構文化記憶"]["reused"]
        if (result["状態"]!="COMMIT" or result["採用"]["本文"]!=winner
                or result["採用"]["ラベル"]!=chr(65+positions.index(index))
                or not any("登録資料能力観測: global-proof-window@1:" in t
                           for item in state["能力根拠"] for t in item["根拠"])):
            return suspend("WIDE_CORE_WINDOW_UNRESOLVED",len(windows))
        checked.update(positions)
        windows.append(positions)
    if checked!=set(range(len(choices))):
        return suspend("WIDE_CANDIDATE_COVERAGE_INCOMPLETE",len(windows))
    return {"status":"COMMIT","choice":index,"residuals":[],
            "observations":{"wide_windows_verified":len(windows),"wide_candidates_verified":len(checked),
                            "wide_windows":windows,"global_evidence":trace,"推論作業記憶":memory.snapshot(),
                            "資料構文化記憶":{"compiled":total_compiled,"reused":total_reused}}}
