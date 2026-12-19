# SPDX-License-Identifier: Apache-2.0
"""Composable observation-only module boundary for the frozen HDS core.

A trusted, explicitly installed calculation adapter exposes observations.
It has no terminal-state, candidate-label or core-mutation API. Per-judgment
observations are memoized in independent working memory. The host must
install stateless adapters; the contract is not a Python sandbox.
"""
from dataclasses import dataclass
from typing import Protocol
from minidora.模型 import 関係寄与

@dataclass(frozen=True)
class 命題観測:
    本文: str
    根拠: tuple[str,...]

    def __post_init__(self):
        if not isinstance(self.本文,str) or not self.本文.strip():
            raise ValueError("observation requires a proposition")
        if not isinstance(self.根拠,tuple) or not self.根拠 or any(
            not isinstance(x,str) or not x.strip() for x in self.根拠):
            raise ValueError("observation requires a nonempty evidence trace")


class 判断能力(Protocol):
    名前: str
    版: str
    def 観測(self, 問い: str, 候補: tuple[str,...]) -> tuple[命題観測,...]: ...


class 能力観測作用:
    名称="参照関係寄与:登録能力観測"

    def __init__(self,question,choices,modules,memory):
        self.question=question
        self.choices=tuple(choices)
        self.modules=tuple(modules)
        self.memory=memory
        self.observed=None
        self.conflict=False

    def observations(self):
        if self.observed is not None:
            return self.observed
        observations={}
        for module in self.modules:
            key=(module.名前,module.版)
            values=self.memory.module_observations(key,lambda: module.観測(self.question,self.choices))
            for v in values:
                if v.本文 not in self.choices:
                    raise ValueError("module observation outside candidate domain")
                observations.setdefault(v.本文,[]).extend(
                    f"{key[0]}@{key[1]}: {x}" for x in v.根拠)
        self.conflict=len(observations)>1
        self.observed=observations
        return observations

    def 評価群(self,context,candidates):
        if context.現在.表層!=self.question:
            return {}
        observations=self.observations()
        if len(observations)!=1 or len(set(self.choices))!=len(self.choices):
            return {}
        return {cid:関係寄与(self.名称,1,tuple(observations[c.表層]))
                for cid,c in candidates if c.証拠利用可 and c.表層 in observations}


class 能力整合作用:
    """Keep competing module observations visible as an abstention.

    Non-evidential standard relations are left in the HDS model. This
    wrapper is applied only when an explicitly registered capability is
    installed; it does not alter the legacy or core-only paths.
    """
    名称="参照関係寄与:登録能力整合"
    def __init__(self,actions,module):
        self.actions=tuple(actions)
        self.module=module

    def 評価群(self,context,candidates):
        results={}
        negative=set()
        for action in self.actions:
            if hasattr(action,"評価群"):
                values=action.評価群(context,candidates)
            else:
                values={cid:item for cid,c in candidates if (item:=action.評価(context,c)) is not None}
            for cid,v in values.items():
                if v.関係名.startswith(("参照関係寄与","候補共同参照","候補共同再照合")):
                    if v.差>0:
                        results.setdefault(cid,[]).append(v)
                    elif v.差<0:
                        negative.add(cid)
        # An explicit contrary result from any installed evidence action
        # may not be voted away by duplicate positive support.
        if self.module.conflict or len(results)!=1 or any(cid in negative for cid in results):
            return {}
        cid,items=next(iter(results.items()))
        trace=tuple(dict.fromkeys(f"{v.関係名}: {s}" for v in items for s in v.根拠))
        return {cid:関係寄与(self.名称,1,trace)} if trace else {}
