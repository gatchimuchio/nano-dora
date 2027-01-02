# SPDX-License-Identifier: Apache-2.0
"""Reversal/network laws, including mechanically adapted R44 formula records."""
from dataclasses import dataclass
from fractions import Fraction as F
from mmlu_r45_quantitative import MODELS as R45
from mmlu_r44_quantitative import MODELS as R44
from mmlu_r45_quantitative_core import catalog
from mmlu_r40q_natural import _equal
from mmlu_r46_legacy44_rows import ROWS

@dataclass(frozen=True)
class CrossChecked:
    model:object
    original:object
    def __getattr__(self,name):
        return getattr(self.model,name)
    def value(self,vals):
        # The old evaluator is called with the same premises, never choices.
        value=self.model.value(vals)
        check=self.original.evaluate(*(vals[k] for k in self.model.inputs))
        agrees=(F(value)==F(check) if isinstance(value,(F,int)) and isinstance(check,(F,int))
                else _equal(value,check))
        if type(check) is bool or not self.model.family.roles["out"].allowed(check) or not agrees:
            raise ValueError("legacy law cross-check failed")
        return value

_old={m.family.name:m for m in R44}
LEGACY=tuple(CrossChecked(m,_old[m.name.removeprefix("legacy44_")]) for m in catalog(ROWS))
MODELS=tuple(R45)+LEGACY
