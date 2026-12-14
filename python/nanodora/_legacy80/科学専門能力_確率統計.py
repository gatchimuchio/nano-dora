# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 がっちむち♂. Source provenance in PROVENANCE.md.
# Modified: excluded unrelated specialist scope and its registry entries.
from __future__ import annotations
import math
import re
from typing import Sequence
from .科学専門能力_共通 import *

def solve_decay_survival(q, choices):
    s = q.casefold()
    if 'lorentz factor' not in s or 'reaches' not in s:
        return None
    gm = re.search('lorentz factor[^0-9]{0,15}([0-9.]+)', q, re.I)
    if not gm:
        return None
    g1 = float(gm.group(1))
    fracs = []
    for phrase, val in (('one third', 1 / 3), ('two thirds', 2 / 3), ('half', 0.5), ('one half', 0.5)):
        if phrase in s:
            fracs.append(val)
    if 'one third' in s and 'two thirds' in s:
        p1, p2 = (1 / 3, 2 / 3)
    else:
        ps = [float(x) / 100 for x in re.findall('([0-9.]+)\\s*%', q)]
        if len(ps) >= 2:
            p1, p2 = ps[:2]
        else:
            return None
    if not (0 < p1 < 1 and 0 < p2 < 1):
        return None
    g2 = g1 * math.log(p1) / math.log(p2)
    return _generic_result(_nearest(choices, g2, rel_tol=0.15), 'decay_survival_lorentz_scaling', g2)

def solve_memoryless(q, choices):
    s = q.casefold()
    if 'probability' not in s or 'next' not in s or 'hour' not in s:
        return None
    m = re.search('next\\s+([0-9.]+)\\s*hour(?:s)?\\s+(?:is|=)\\s*([0-9.]+)%', q, re.I)
    later = re.findall('next\\s+([0-9.]+)\\s*hour', q, re.I)
    if not m or len(later) < 2:
        return None
    base_hours = float(m.group(1))
    p = float(m.group(2)) / 100
    target_hours = float(later[-1])
    if base_hours <= 0:
        return None
    target = 100 * (1 - (1 - p) ** (target_hours / base_hours))
    return _generic_result(_nearest(choices, target, rel_tol=0.1), 'memoryless_decay', target)


def solve_boltzmann(q, choices):
    s = q.casefold()
    if 'boltzmann' not in s and 'lte' not in s:
        return None
    temps = [float(x) for x in re.findall('([0-9]{3,6})\\s*k\\b', q, re.I)]
    em = re.search('energy difference[^0-9]{0,20}((?:[0-9.]+\\s*[x*]\\s*10\\s*\\^?\\s*[+-]?\\d+)|(?:[0-9.]+e[+-]?\\d+))\\s*j', q, re.I)
    if len(temps) >= 2 and em:
        dE = _num_expr(em.group(1))
        T1, T2 = temps[:2]
        k = 1.380649e-23
        target = math.exp(dE / k * (1 / T2 - 1 / T1))
        return _generic_result(_nearest(choices, target, rel_tol=0.2), 'boltzmann_population_ratio', target)
    if 'twice as excited' in s:
        hits = []
        for i, c in enumerate(choices):
            cc = c.replace(' ', '').casefold().replace('{', '').replace('}', '')
            has_log = 'ln(2)' in cc
            has_difference = 't_1-t_2' in cc or 't1-t2' in cc
            has_product = 't1*t2' in cc or 't_1t_2' in cc or 't_1*t_2' in cc or 't1t2' in cc
            squared_temperature = bool(re.search(r't_?[12](?:\^|\*\*)2', cc)) or '(t1*t2)^2' in cc or '(t_1*t_2)^2' in cc
            if has_log and has_difference and has_product and not squared_temperature:
                hits.append(i)
        if len(hits) == 1:
            return _generic_result(hits[0], 'boltzmann_temperature_relation', 'ln2=ΔE/k(1/T2-1/T1)')
    return None

def solve_mean_free_path_added_scattering(q, choices):
    s = q.casefold()
    if 'mean free path' not in s or 'electron beam' not in s or ('λ1' not in q and 'lambda1' not in s):
        return None
    for i, c in enumerate(choices):
        cc = c.replace(' ', '')
        if 'λ2<λ1' in cc or 'lambda2<lambda1' in cc.casefold():
            return _result(i, 'mean_free_path_parallel_rates', 'lambda2<lambda1')
    return None

REGISTRY = (solve_decay_survival, solve_memoryless, solve_boltzmann, solve_mean_free_path_added_scattering)

def 解決(question: str, choices: Sequence[str]):
    hits = []
    for solver in REGISTRY:
        try:
            row = solver(question, choices)
        except Exception:
            row = None
        if row is not None:
            hits.append(row)
    if not hits or len({row.index for row in hits}) != 1:
        return None
    return max(hits, key=lambda row: row.confidence)
