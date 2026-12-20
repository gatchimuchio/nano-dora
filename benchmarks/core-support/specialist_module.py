# SPDX-License-Identifier: Apache-2.0
"""Host-installed adapter for the audited pre-existing specialist calculations.

The module receives only the original question and alternatives. No
benchmark identification, gold, prior prediction, or row ID is supplied.
It emits source-bound computation observations, not a core terminal.
"""
from nanodora import 命題観測

class SpecialistCalculations:
    名前="structured-specialist-calculations"
    版="3"

    def 観測(self,question,choices):
        from mmlu_pro_proof import find_proof,verify_proof
        p=find_proof(question,choices)
        if p is None or not verify_proof(question,choices,p):
            return ()
        return (命題観測(choices[p.index],(p.rule,p.expression,p.value,p.input_sha256,p.choices_sha256)),)


    def 記憶観測(self,question,choices,memory):
        from mmlu_pro_proof import MMLUProof,find_proof,verify_proof
        def calculate():
            p=find_proof(question,choices)
            return () if p is None else (str(p.index),p.rule,p.expression,p.value,
                                          p.input_sha256,p.choices_sha256,p.version)
        proof=memory.導出("calculation",(question,*choices),calculate)
        if not proof:
            return ()
        def check():
            # Verification consumes the previously computed intermediate,
            # rather than treating its conclusion as the answer.
            v=memory.参照("calculation")
            p=MMLUProof(int(v[0]),*v[1:])
            return ("verified",) if verify_proof(question,choices,p) else ()
        verification=memory.導出("verification",(question,*choices),check,依存=("calculation",))
        if not verification:
            return ()
        value=memory.参照("calculation")
        return (命題観測(choices[int(value[0])],(*value[1:6],"calculation -> verification")),)
