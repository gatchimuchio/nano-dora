# SPDX-License-Identifier: Apache-2.0
"""Adapt the MINIDORA80 module result without re-running a different dispatcher."""

import math

from ._legacy80.科学専門能力 import 科学専門能力解決


LEGACY80 = "55463b40df987fc77b36bd4ce69cc6858dcf43bc"


def legacy_result(question, choices):
    # The pinned implementation owns normalization, family consensus and
    # candidate support itself. Do not apply BETA's numerical guard to it.
    finding = 科学専門能力解決(question, choices)
    if finding is None:
        return None
    value = finding.value
    if type(value) in (int, float) and math.isfinite(value):
        value, kind = float(value), "legacy-numeric"
    elif isinstance(value, (tuple, list)) and value and all(
        type(x) in (int, float) and math.isfinite(x) for x in value
    ):
        value, kind = tuple(map(float, value)), "legacy-vector"
    elif isinstance(value, str) and value.strip():
        kind = "legacy-expression"
    else:
        return None
    trace = (f"MINIDORA80:{LEGACY80}", "historical-family-and-candidate-approval")
    if finding.reason:
        trace += (str(finding.reason),)
    return finding.index, finding.solver, value, kind, trace
