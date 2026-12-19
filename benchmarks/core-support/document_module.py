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
