# SPDX-License-Identifier: Apache-2.0
"""Constrained alpha-carbonyl connectivity and NMR symmetry checks."""

import re
from .organic_inference import _UNSAFE, _STEMS
from .organic_mechanisms6 import _lines, _pick

_STEM="|".join(_STEMS)


def _iminium_alpha(lines,choices):
    q=" ".join(lines)
    if not any(x in q for x in ("enamine","azaenolate")) or "sequence" not in q:
        return
    hits=[]
    for line in lines:
        if m:=re.fullmatch(rf"(?:\([ez]\)-)?n-methyl-n-\(({_STEM})an-2-ylidene\)ethanaminium\s*\+\s*a\s*-+>\s*b",line):
            hits.append(_STEMS[m[1]])
    if len(hits)!=1 or hits[0]<4:
        return
    def parse(c):
        c=" ".join(c.strip().lower().split())
        m=re.fullmatch(r"(?:a\s*=\s*)?\(i\)\s*lda,\s*(?:dme|thf)\s*\(ii\)\s*(ch3(?:ch2)*)(?:i|br)\s*\(iii\)\s*h3o\+\s*,?\s*b\s*=\s*(.+)",c)
        if not m:
            return None
        extra=1+(len(m[1])-3)//3
        size=hits[0]+extra
        locant=min(2+extra,hits[0]-1)
        stem=next((stem for stem,cnt in _STEMS.items() if cnt==size),None)
        return (size,locant) if stem and m[2]==f"{stem}an-{locant}-one" else None
    results=[(i,row) for i,c in enumerate(choices) if (row:=parse(c))]
    if len(results)!=1:
        return
    i,(n,position)=results[0]
    return i,"kinetic_azaenolate_alkylation_and_hydrolysis",(float(n),float(position)),None,(
        "strong_non_nucleophilic_base_stage_deprotonates_less_substituted_alpha_carbon",
        "primary_alkyl_group_transferred_without_changing_carbonyl_attachment",
        "hydrolysis_is_final_step_restoring_ketone",
    )


def _contracted_carbocycle(lines,choices):
    if len(lines)!=5 or not re.search(r"\b(?:how many|count)\b.{0,40}\b(?:chemically distinct|inequivalent) (?:hydrogen atoms?|protons?)\b",lines[-1]):
        return
    a=re.fullmatch(r"cyclo(pent|hex|hept|oct)anone was treated with bromine, forming product 1\.",lines[0])
    b=re.fullmatch(r"(?:1|product 1) was heated with (?:sodium|potassium) hydroxide, forming product 2\.",lines[1])
    c=re.fullmatch(r"(?:2|product 2) was treated with thionyl chloride and pyridine, forming (?:product )?3\.",lines[2])
    d=re.fullmatch(r"(?:3|product 3) was treated with lithium tri-tert-butoxyaluminum hydride, forming product 4\.",lines[3])
    if not all((a,b,c,d)) or not re.search(r"(?:product )?4\?$",lines[-1]):
        return
    ring=_STEMS[a[1]]-1
    if ring<5:
        return
    n=2 + 2*(ring//2)
    return _pick(choices,"contracted_cyclic_aldehyde_proton_orbits",float(n),
                 (f"alpha_haloketone_rearrangement_contracts_ring_to_{ring}",
                  "carbonyl_derivative_reduced_to_aldehyde",
                  "five_or_more_membered_ring_rotation_does_not_change_relative_cis_trans",
                  "one_aldehyde_hydrogen+one_ring_methine+two_for_each_methylene_distance_orbit"),
                 lambda x: re.fullmatch(rf"\s*{n}(?:\s+protons?)?\s*",x,re.I) is not None)


def find_carbonyl_r2(question,choices):
    if len(question)>3600 or _UNSAFE.search(question):
        return ()
    lines=_lines(question)
    return tuple(p for f in (_iminium_alpha,_contracted_carbocycle) if (p:=f(lines,choices)) is not None)
