# SPDX-License-Identifier: Apache-2.0
"""Host-installed adapter for the audited pre-existing specialist calculations.

The module receives only the original question and alternatives. No
benchmark identification, gold, prior prediction, or row ID is supplied.
It emits source-bound computation observations, not a core terminal.
"""
from nanodora import 命題観測

class SpecialistCalculations:
    名前="structured-specialist-calculations"
    版="1"

    def 観測(self,question,choices):
        from mmlu_pro_proof import find_proof,verify_proof
        p=find_proof(question,choices)
        if p is None or not verify_proof(question,choices,p):
            return ()
        return (命題観測(choices[p.index],(p.rule,p.expression,p.value,p.input_sha256,p.choices_sha256)),)
