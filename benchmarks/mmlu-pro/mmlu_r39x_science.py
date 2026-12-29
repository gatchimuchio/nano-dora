# SPDX-License-Identifier: Apache-2.0
"""Use independent science system witnesses through the MMLU proof contract."""
from nanodora.dimensional_system_r29 import find_dimensional_system_r29
from nanodora.comparative_physical_r29 import find_comparative_physical_r29

def infer(question,choices):
    results=(*find_dimensional_system_r29(question,choices),
             *find_comparative_physical_r29(question,choices))
    if not results or len({p[0] for p in results})!=1:return None
    idx,law,value,unit,trace=results[0]
    return idx,law,"; ".join(trace),str(value)
