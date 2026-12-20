# SPDX-License-Identifier: Apache-2.0
"""Composable observation-only module boundary for the frozen HDS core.

A trusted, explicitly installed calculation adapter exposes observations.
It has no terminal-state, candidate-label or core-mutation API. Per-judgment
observations are memoized in independent working memory. The host must
install stateless adapters; the contract is not a Python sandbox.
"""
from dataclasses import dataclass
from typing import Protocol
from string import ascii_uppercase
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


class 記憶判断能力(Protocol):
    名前: str
    版: str
    def 記憶観測(self, 問い: str, 候補: tuple[str,...], 記憶) -> tuple[命題観測,...]: ...


class 資料判断能力(Protocol):
    名前: str
    版: str
    def 資料観測(self, 問い: str, 候補: tuple[str,...], 資料: tuple, 形式: str, 記憶) -> tuple[命題観測,...]: ...


def _projection(bundle, question, choices):
    """Bind original inputs to the pinned kernel's formal candidate projection."""
    from minidora.HDS実行系射影 import HDSK質問射影, HDSK候補射影, HDS模型候補代入可能
    from minidora.HDS選択仮説 import HDS候補代入仮説群
    from minidora.HDS模型射影 import HDS内部言語状態
    from minidora.模型 import 言語対応
    full=bundle.候補意味IR辞書
    originals=dict(zip(ascii_uppercase,choices))
    if bundle.意味IR.原文!=question or bundle.コア入力.原文!=question or set(full)!=set(originals):
        return None
    if any(full[k].原文!=v for k,v in originals.items()):
        return None
    q=HDSK質問射影(bundle.意味IR)
    ks={k:HDSK候補射影(v) for k,v in full.items()}
    if any(r.種別=="意味_loss" for ir in (bundle.意味IR,q,*full.values(),*ks.values()) for r in ir.残差):
        return None
    sub=HDS候補代入仮説群(q,{k:ks[k] for k,v in full.items() if HDS模型候補代入可能(q,v)})
    convert=言語対応().内部化
    expected_q=convert(HDS内部言語状態(q,識別子="question"))
    expected={k:convert(HDS内部言語状態(sub.get(k,v),識別子="候補:"+k,言語体系=expected_q.言語体系))
              for k,v in ks.items()}
    if len({v.表層 for v in expected.values()})!=len(expected):
        return None
    return expected_q,expected,originals


class 能力観測作用:
    名称="参照関係寄与:登録能力観測"

    def __init__(self,question,choices,modules,memory,bundle):
        self.question=question
        self.choices=tuple(choices)
        self.modules=tuple(modules)
        self.memory=memory
        self.observed=None
        self.conflict=False
        self.projection=_projection(bundle,question,self.choices)

    def observations(self):
        if self.observed is not None:
            return self.observed
        observations={}
        for module in self.modules:
            key=(module.名前,module.版)
            if callable(getattr(module,"記憶観測",None)):
                values=self.memory.module_observations(key,lambda: module.記憶観測(
                    self.question,self.choices,self.memory.module_memory(key)))
            else:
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
        if self.projection is None:
            return {}
        q,expected,originals=self.projection
        if context.現在!=q or dict(candidates)!=expected:
            return {}
        observations=self.observations()
        if len(observations)!=1 or len(set(self.choices))!=len(self.choices):
            return {}
        return {cid:関係寄与(self.名称,1,tuple(observations[originals[cid]]))
                for cid,c in candidates if c.証拠利用可 and originals[cid] in observations}


class 資料能力観測作用(能力観測作用):
    """Only the exact supplied state may justify document/tool observations."""
    名称="参照関係寄与:登録資料能力観測"

    def __init__(self,question,choices,modules,memory,bundle,records,kind,compiler):
        super().__init__(question,choices,modules,memory,bundle)
        self.records=tuple(records)
        self.kind=kind
        self.compiler=compiler
        self.expected_references=None

    def observations(self):
        if self.observed is not None:
            return self.observed
        observations={}
        for module in self.modules:
            key=(module.名前,module.版)
            values=self.memory.module_observations(key,lambda:module.資料観測(
                self.question,self.choices,self.records,self.kind,self.memory.module_memory(key)))
            for v in values:
                if v.本文 not in self.choices:
                    raise ValueError("document observation outside candidate domain")
                observations.setdefault(v.本文,[]).extend(f"{key[0]}@{key[1]}: {x}" for x in v.根拠)
        self.conflict=len(observations)>1
        self.observed=observations
        if observations and self.projection is not None:
            from minidora.HDS適合器 import HDS独立コンパイル
            from minidora.HDS実行系射影 import HDSK資料射影
            from minidora.HDS模型射影 import HDS内部言語状態
            from minidora.hds入力参照境界 import HDS入力資料本文,HDS入力出典ID
            from minidora.模型 import 言語対応
            try:
                q=self.projection[0]
                self.expected_references=tuple(
                    言語対応().内部化(HDS内部言語状態(HDSK資料射影(
                        HDS独立コンパイル(self.compiler,HDS入力資料本文(r))),
                        識別子=HDS入力出典ID(r),言語体系=q.言語体系,証拠境界=True))
                    for r in self.records)
            except (ValueError,TypeError,RecursionError):
                self.expected_references=None
        return observations

    def 評価群(self,context,candidates):
        # The model deduplicates identical semantic reference states. Do not
        # allow a missing/blocked/replaced record, or an added external source.
        if self.expected_references is None:
            return {}
        if any(not r.証拠利用可 for r in self.expected_references):
            return {}
        expected={}
        for r in self.expected_references:
            expected.setdefault(r.構造署名,r)
        if tuple(expected.values())!=context.参照状態:
            return {}
        return super().評価群(context,candidates)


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
                    # Coarse missing-slot / capability-denial hypotheses
                    # never constitute positive evidence under the supplied
                    # state contract, including when they oppose a separately
                    # verified observation. Exact calls and refutations retain
                    # their original strength.
                    if (isinstance(self.module,資料能力観測作用)
                            and v.差>0 and v.関係名=="参照関係寄与:宣言ツール適合"
                            and any(f.startswith(("required-unobserved=","requested-action=")) for f in v.根拠)):
                        continue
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
