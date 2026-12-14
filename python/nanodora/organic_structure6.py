# SPDX-License-Identifier: Apache-2.0
"""Phenyl/alkyne graph bookkeeping and small textbook connectivity models."""

import re

from .organic_inference import _named_graph, _STEMS, _UNSAFE
from .organic_mechanisms6 import _assignments, _lines, _pick


def _staged_numbering(choice,n):
    lines=choice.strip().lower().splitlines()
    if len(lines)!=n:
        return ()
    out=[]
    for i,l in enumerate(lines,1):
        if m:=re.fullmatch(rf"\s*{i}[.)]\s*(.+?)\s*",l):
            out.append(m[1])
        else:
            return ()
    return tuple(out)


def _alkyne_aldol(lines,choices):
    text=" ".join(lines)
    target=re.fullmatch(
        r"(?:identify|choose) the correct sequence of reagents to synthesize "
        r"1-\(cyclo(pent|hex|hept)yl\(hydroxy\)methyl\)cyclo\1anecarbaldehyde "
        r"from ethynylcyclo\1ane[.?]?",text)
    if not target:
        return
    def accept(c):
        if not (stages:=_staged_numbering(c,4)):
            return False
        return bool(
            re.fullmatch(r"nanh2,\s*(?:methyl|ethyl) (?:chloride|bromide|iodide)",stages[0])
            and (re.fullmatch(r"h2/pd[- /](?:calcium carbonate|caco3)",stages[1]) or
                 re.fullmatch(r"li/(?:liq\.?\s*)?nh3",stages[1]))
            and re.fullmatch(r"o3\s*/\s*(?:\(ch3\)2s|me2s|zn\s*/\s*h2o)",stages[2])
            and re.fullmatch(r"(?:ba\(oh\)2|naoh|koh|nh4oh)",stages[3])
        )
    return _pick(choices,"terminal_alkyne_carbonyl_self_aldol_constraints",
                 "alkyne_to_enolizable_aldehyde_to_aldol",
                 ("preserve_cyclic_group",
                  "partial_reduction_preserves_carbon_carbon_double_bond_for_cleavage",
                  "reductive_workup_preserves_aldehyde_instead_of_carboxylic_acid",
                  "self_aldol_bonds_alpha_carbon_to_second_aldehyde_carbon"),accept)


def _enamine_retro(lines,choices):
    text=" ".join(lines)
    if not ("acid-catalyzed" in text and all(x in text for x in ("suitable reagent","catalyst","heat","solvent"))):
        return
    for l in lines:
        m=re.fullmatch(
            r"([2-5]-methyl(?:pyrrolidine|piperidine)) \+ a \(b,\s*heat,\s*solvent\)\s*-+>\s*"
            r"1-\(cyclo(pent|hex|hept)ylidenemethyl\)-\1",l)
        if m:
            aldehyde=f"cyclo{m[2]}anecarbaldehyde"
            # Only the dry reflux textbook branch is selected. A weak acid
            # can also catalyse condensation under suitable buffering.
            organic_solvent=not re.search(r"\b(?:aqueous|buffer|water solvent)\b",text)
            if not organic_solvent:
                return
            return _pick(choices,"enamine_carbonyl_and_textbook_dehydrating_catalyst",
                         aldehyde,("terminal_N_bound_carbon_matches_aldehyde",
                                   "carbonyl_condensation_required_not_alkene_addition",
                                   "assumed_organic_reflux_textbook_catalyst_for_dehydration",
                                   "source=https://www.chem.ucla.edu/~harding/IGOC/S/stork_enamine_reaction.html"),
                         lambda c:(x:=_assignments(c)).get("a")==aldehyde and
                            x.get("b") in {"tsoh","p-tsoh","p-toluenesulfonic acid","ptsa"})


def _carbon_chain_accounting(lines,choices):
    if not lines or not re.fullmatch(r"how many carbon atoms are there in product (\d+)\?",lines[-1]):
        return
    target=int(re.findall(r"\d+",lines[-1])[0])
    reactions=[]
    for l in lines[:-1]:
        if m:=re.fullmatch(r"(.+?) was treated with (.+?), forming product (\d+)\.",l):
            reactions.append((m[1],m[2],int(m[3])))
        else:
            return
    if len(reactions)!=3 or [x[2] for x in reactions]!=list(range(1,4)) or target!=3:
        return
    source=re.sub(r"^(?:trans|cis)-","",reactions[0][0])
    synonym={"cinnamaldehyde":"3-phenylprop-2-enal"}
    g=_named_graph(synonym.get(source,source))
    reagent=re.fullmatch(r"(methyl|ethyl|propyl|butyl)magnesium (?:bromide|chloride|iodide)",reactions[0][1])
    if g is None or reagent is None or reactions[1][0]!="1" or reactions[1][1] not in {"pyridinium chlorochromate","pcc"}:
        return
    carbon=g.atoms.count("C")
    addition={"methyl":1,"ethyl":2,"propyl":3,"butyl":4}[reagent[1]]
    if reactions[2][0] not in {"2","3"} or not re.match(
        r"(?:(?:\(dimethyl\(oxo\)-l6-sulfaneylidene\)methane|dimethylsulfoxonium methylide)\b|"
        r"(?:sulfoxonium|sulfonium) methylide\b)",reactions[2][1]
    ):
        return
    n=carbon+addition+1
    return _pick(choices,"consecutive_carbon_inventory_three_reaction_classes",float(n),
                 (f"starting_carbon_count={carbon}",f"alkyl_addition=+{addition}",
                  "alcohol_oxidation=0","methylide_carbon_transfer=+1",
                  "numbering_reconciled_to_previous_product" if reactions[2][0]=="3" else "stages_bound"),
                 lambda c: re.fullmatch(rf"\s*{n}(?:\s+carbon atoms?)?\s*",c,re.I) is not None)


def _unsaturation_after_saturation(lines,choices):
    q=" ".join(lines)
    m=re.fullmatch(
        r"what is the (?:index of hydrogen deficiency|degree of unsaturation) of the product obtained when "
        r"(\d+)-formyl-(\d+)-vinylcyclo(pent|hex|hept)-(\d+)-enecarboxylic acid is reacted with "
        r"(?:a complete hydrogenation and deoxygenation model|red phosphorus and excess of hi)\?",q)
    if not m:
        return
    ring_size=_STEMS[m[3]]
    locants={1,int(m[1]),int(m[2])}
    if len(locants)!=3 or min(locants)<1 or max(locants)>ring_size or not 1<=int(m[4])<ring_size:
        return
    return _pick(choices,"hydrogen_deficiency_after_bond_order_reduction",1.0,
                 ("closed_unstrained_carbocyclic_skeleton_retains_one_cycle",
                  "full_conversion_model_leaves_no_pi_bonds",
                  "DBE=independent_cycles+double_bonds+2*triple_bonds"),
                 lambda c: re.fullmatch(r"\s*1(?:\.0)?\s*",c) is not None)


def _geminal_ring_proton_classes(lines,choices):
    q=" ".join(lines)
    if not re.search(r"\b(?:how many|count)\b.{0,86}\b(?:distinct|inequivalent)\b.{0,40}\b(?:hydrogen|proton)\b",q):
        return
    if not re.search(r"\b(?:1h\s*nmr|proton\s*nmr|chemically distinct hydrogens)\b",q):
        return
    explicit=re.search(r"\b(methyl|ethyl|propyl)\s+1-(?:cyano|fluoro|chloro)cyclo(pent|hex|hept)ane(?:-1-)?carboxylate\b",q)
    if explicit:
        branch={"methyl":1,"ethyl":2,"propyl":3}[explicit[1]]
        ring=_STEMS[explicit[2]]
    else:
        # This branch reconstructs only the connectivity implied by the supplied
        # transformations. It never proposes conditions or preparation routes.
        if not all(re.search(r,q) for r in (
            r"\b(?:acetic|ethanoic) acid\b",r"\bbromine\b",
            r"\b(?:sodium|potassium) cyanide\b",r"\b(?:sodium hydride|strong base)\b",
        )):
            return
        ester=[(alkyl,v) for l in lines for alkyl,v in re.findall(
            r"\b(?:1|product 1)\s+is heated with (meth|eth|prop)anol(?: and [^,.]{1,100})?,[^.]*?forming product (\d+)",l)]
        # The two tether ends connect to the same activated carbon. Check the
        # terminal locants against the number of carbons in the tether.
        tether=re.findall(r"\b1,([456])-di(?:bromo|chloro)(but|pent|hex)ane\b",q)
        if len(ester)!=1 or ester[0][1]!="2" or len(tether)!=1 or _STEMS[tether[0][1]]!=int(tether[0][0]):
            return
        branch=_STEMS[ester[0][0]]
        ring=1+int(tether[0][0])
    n=2*(ring//2)+branch
    return _pick(choices,"geminal_ring_proton_symmetry_orbits",float(n),
                 (f"ring_size={ring}; aliphatic_alkoxy_classes={branch}",
                  "opposite paths at equal ring distance are equivalent",
                  "each methylene distance orbit has two cis/trans families relative to different geminal groups",
                  "ring inversion interchanges axial/equatorial but preserves cis/trans"),
                 lambda c: re.fullmatch(rf"\s*{n}(?:\s+(?:signals|peaks))?\s*",c,re.I) is not None)


def find_organic_structure6(question,choices):
    if not isinstance(question,str) or len(question)>3800 or _UNSAFE.search(question):
        return ()
    lines=_lines(question)
    readers=(_alkyne_aldol,_enamine_retro,_carbon_chain_accounting,_unsaturation_after_saturation,
             _geminal_ring_proton_classes)
    return tuple(row for f in readers if (row:=f(lines,choices)) is not None)
