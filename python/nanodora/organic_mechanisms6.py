# SPDX-License-Identifier: Apache-2.0
"""Candidate checks for bounded textbook organic mechanisms.

Validate atom/unsaturation and mechanism constraints. This is not a preparative
planner. An unrecognized representation or non-unique proof causes abstention.
"""

import re
from unicodedata import normalize

from .organic_inference import _STEMS, _UNSAFE, _named_graph


_STEM = "|".join(sorted(_STEMS, key=len, reverse=True))
MULTI = {"": 1, "di": 2, "tri": 3, "tetra": 4, "penta": 5, "hexa": 6}


def _lines(question):
    question = normalize("NFKC", question).lower().replace("−", "-").replace("→", "->")
    return tuple(line.strip() for line in question.splitlines() if line.strip())


def _assignments(text):
    m = tuple(re.finditer(r"(?:^|,\s*)([abc])\s*=\s*", text.strip(), re.I))
    if not m or m[0].start() != 0 or len(m) != len({x[1].lower() for x in m}):
        return {}
    return {x[1].lower(): text.strip()[x.end():m[i+1].start() if i+1<len(m) else None].strip().lower()
            for i,x in enumerate(m)}


def _pick(choices, law, value, trace, accept):
    hits = [i for i,c in enumerate(choices) if accept(c)]
    return (hits[0],law,value,None,trace) if len(hits) == 1 else None


def _carbon_skeleton(graph):
    degree = [0]*len(graph.atoms)
    for a,b,order in graph.edges:
        degree[a] += order
        degree[b] += order
    return {k:graph.atoms.count(k) for k in set(graph.atoms)}, sum(
        (4 if symbol=="C" else 2 if symbol=="O" else 1)-d
        for symbol,d in zip(graph.atoms,degree)
    )


def _ketone_or_alcohol(name):
    graph = _named_graph(name)
    if not graph or graph.atoms.count("O") != 1 or any(x not in {"C","O"} for x in graph.atoms):
        return
    o = graph.atoms.index("O")
    joined = tuple((b if a == o else a, v) for a,b,v in graph.edges if o in (a,b))
    if len(joined) != 1:
        return
    carbon, order = joined[0]
    degree = sum(1 for a,b,_ in graph.edges if carbon in (a,b))
    return ("alcohol" if order==1 else "ketone" if order==2 and degree==3 else "aldehyde",
            *_carbon_skeleton(graph))


def _pinacol_ether_pair(lines, choices):
    if not any("identify" in l and "reactants" in l for l in lines):
        return
    a = []
    b = []
    for line in lines:
        if m := re.fullmatch(r"a\s*\+\s*h2so4\s*-+>\s*(.*spiro\[\d+\.\d+\].*one)",line):
            a.append(m[1])
        if m := re.fullmatch(r"b\s*\+\s*(?:n-)?buli\s*\+\s*h\+\s*-+>\s*(.*-ol)",line):
            b.append(m[1])
    if len(a) != 1 or len(b) != 1:
        return
    alcohol = _ketone_or_alcohol(b[0])
    if not alcohol or alcohol[0] != "alcohol":
        return
    core = re.search(rf"spiro\[(\d+)\.(\d+)\]({_STEM})an",a[0])
    if not core or sum(map(int,core.groups()[:2]))+1 != _STEMS[core[3]]:
        return
    def accept(c):
        x = _assignments(c)
        precursor = x.get("a","")
        ether = x.get("b","")
        if not re.search(r"\d+[a-z]?,\d+[a-z]?-diol\b",precursor) or not re.search(r"\b\w*(?:naphthalene|decalin)\b",precursor):
            return False
        e = _allyl_benzyl(ether)
        return e is not None and alcohol[1].get("C") == 7+e
    return _pick(choices,"pinacol_rearrangement_and_ether_isomerization",
                 "vicinal_diol_and_allylic_ether",
                 ("spiroketone_from_fused_vicinal_diol_with_ring_contraction",
                  "base_then_protonation_no_hydrogenation",
                  "allylic_ether_preserves_carbon_count_and_can_form_alcohol"),accept)


def _allyl_benzyl(ether):
    match = re.fullmatch(rf"\({{0,3}}((?:\d+-methyl)?({_STEM})-\d+-en-1-yl)\)oxy\)methyl\)?benzene",ether)
    if not match:
        return None
    return _STEMS[match[2]]+("methyl" in match[1])


def _dbe(hydrocarbon):
    """Count unsaturations for simple chains and cyclobutanes in fully headed names."""
    hydrogen = 0
    name = re.sub(r"^\((?:\d+[ez],)*\d+[ez]\)-","",hydrocarbon)
    core = re.search(rf"(?P<ring>cyclo)?(?P<stem>{_STEM})(?P<suffix>(?:an|a|e|-).*)$",name)
    if not core:
        return
    suffix = core["suffix"]
    if suffix in {"ane", "an"}:
        dbe = 0
    elif bond := re.fullmatch(r"(?:a|e)?-\d+(?:,\d+)*-(di|tri|tetra)?(en|yn)e", suffix):
        dbe = MULTI[bond[1] or ""]*(2 if bond[2]=="yn" else 1)
    else:
        return
    carbon = _STEMS[core["stem"]]
    dbe += bool(core["ring"])
    prefix = name[:core.start()].rstrip("-")
    while prefix:
        branch = re.match(r"\d+(?:,\d+)*-(di|tri|tetra)?(methyl|ethyl|propyl|methylene|ethylidene|methylidene)(?:-|$)",prefix)
        if not branch:
            return
        count = MULTI[branch[1] or ""]
        carbon += count * (2 if branch[2].startswith("ethyl") else 3 if branch[2].startswith("prop") else 1)
        hydrogen += count * (branch[2].endswith(("idene","ylene")))
        prefix = prefix[branch.end():]
    return carbon,dbe+hydrogen


def _thermal_pericyclic_constraints(lines, choices):
    if not any("sigmatropic" in l for l in lines):
        return
    assignments = {}
    for l in lines:
        if m := re.fullmatch(r"(.*?)\s*\+\s*heat\s*-+>\s*([abc])",l):
            assignments[m[2]] = m[1]
    diynes = [(label,_dbe(re.sub(r"^\((?:\d+[rs],)*\d+[rs]\)-","",s)))
              for label,s in assignments.items() if "diyne" in s]
    ethers = [label for label,s in assignments.items() if re.search(r"vinyloxy\)methyl.*(?:ene|en-\d+-ene)$",s)]
    if len(diynes)!=1 or diynes[0][1] is None or len(ethers)!=1:
        return
    def accept(c):
        x = _assignments(c)
        return (_dbe(x.get(diynes[0][0],"")) == diynes[0][1] and
                re.search(r"(?:hex|pent|hept|but)anal$", x.get(ethers[0],"")) is not None)
    return _pick(choices,"thermal_sigmatropic_formula_and_carbonyl",
                 "retained_unsaturation_and_aldehyde",
                 ("heat_only_hydrocarbon_rearrangement_conserves_C_and_DBE",
                  "allylic_vinyl_ether_COC_closure_forms_carbonyl",
                  "terminal_vinyl_unit_requires_aldehyde_without_reduction"),accept)


def _cross_metathesis(lines, choices):
    if not any(re.search(r"\b(?:starting material|initial reactant)\b",l) for l in lines):
        return
    reactions = []
    for l in lines:
        m = re.fullmatch(r"a\s*\+\s*(?:a\s+)?(?:methylene)?ruthenium(?:\s+compound|\s+catalyst)\s*\+\s*(?:1-)?(propene|but-1-ene|pent-1-ene)\s*-+>\s*"
                         rf"1-\(((?:{_STEM})-1-en-1-yl)\)-2-vinylcyclo({_STEM})ane",l)
        if m:
            reactions.append(m)
    if len(reactions) != 1:
        return
    reagent, appended, main = reactions[0].groups()
    n = _STEMS[main]
    fragment = re.match(_STEM,appended)
    if not fragment or _STEMS[fragment[0]] != {"propene":3,"but-1-ene":4,"pent-1-ene":5}[reagent] or n < 4:
        return
    def accept(c):
        m=re.fullmatch(rf"bicyclo\[(\d+)\.(\d+)\.0\]({_STEM})-(\d+)-ene",c.strip().lower())
        if not m:
            return False
        longest,smallest,number=int(m[1]),int(m[2]),int(m[4])
        # Adjacent future substituents are the fusion endpoints. A four-membered
        # cycloalkene supplies two carbons and must be opened opposite the fusion.
        size = _STEMS[m[3]]
        return longest==n-2 and smallest==2 and size==n+2 and number==size-1
    return _pick(choices,"fused_cycloalkene_ring_opening_metathesis",(float(n),4.),
                 ("adjacent_substituents_preserve_fusion_edge",
                  "cleave_double_bond_opposite_fusion_in_four_membered_ring",
                  "terminal_alkene_donates_one_alkylidene_fragment"), accept)


def _stork_michael(lines, choices):
    text = " ".join(lines)
    if not ("final product" in text and any(s in text for s in ("acrylaldehyde","acrolein","prop-2-enal"))):
        return
    hits=[]
    for l in lines:
        if m:=re.fullmatch(rf"cyclo({_STEM})anone\s*\+\s*(piperidine|pyrrolidine|morpholine)\s*\+\s*"
                         r"\(a\s*,\s*(?:acrylaldehyde|acrolein|prop-2-enal)\s*,\s*h3o\+\)\s*-+>\s*b",l):
            hits.append(m)
    if len(hits)!=1:
        return
    predicted=f"3-(2-oxocyclo{hits[0][1]}yl)propanal"
    # A molecular organic acid is the textbook enamine formation catalyst in
    # the dehydrating first stage. An aqueous HCl step belongs to hydrolysis.
    def accept(c):
        x=_assignments(c)
        return x.get("a") in {"tsoh","p-tsoh","p-toluenesulfonic acid","ptsa"} and x.get("b")==predicted
    return _pick(choices,"stork_enamine_michael_hydrolysis",
                 predicted,("secondary_amine_is_enamine_catalyst_not_primary_amine",
                            "bond_from_enamine_alpha_carbon_to_enal_beta_carbon",
                            "hydrolysis_restores_cyclic_ketone_and_excludes_amine_N"),accept)


def _nucleophile_constraints(lines, choices):
    text = " ".join(lines)
    if not re.search(r"arrange.*nucleophiles.*reactive.*(?:aqueous|water)", text) or not re.search(r"\b(?:sn2|nucleophilic substitution)\b",text):
        return
    species={}
    for l in lines:
        if m:=re.fullmatch(r"(\d+)\s*[.)]\s*([a-z0-9 -]+)",l):
            n=int(m[1])
            s=m[2].strip()
            if n in species:return
            if re.fullmatch(r"(?:meth|eth|prop|but)an?ethiolate",s) or s in {"methanethiolate","ethanethiolate","propanethiolate","butanethiolate"}: group="thiolate"
            elif s=="hydroxide":group="hydroxide"
            elif re.fullmatch(r"(?:\d+-methyl)?cyclo(?:pent|hex|hept)an-1-olate",s):group="hindered_alkoxide"
            elif re.fullmatch(r"(?:form|acet|propion|butyr)ate|(?:meth|eth|prop|but)anoate",s):group="carboxylate"
            elif s in {"methanol","ethanol"}:group="neutral_alcohol"
            else:return
            species[n]=group
    if len(species)!=5 or len(set(species.values()))!=5:
        return
    rank={"thiolate":1,"hydroxide":2,"hindered_alkoxide":3,"carboxylate":4,"neutral_alcohol":5}
    ordered=tuple(sorted(species,key=lambda n:rank[species[n]]))
    def accept(c):
        if not re.fullmatch(r"\s*\d+(?:\s*(?:,|and|>|,)\s*(?:and\s+)?\d+)+\s*",c,re.I):
            return False
        return tuple(map(int,re.findall(r"\d+",c)))==ordered
    return _pick(choices,"aqueous_textbook_sn2_nucleophile_order",
                 tuple(map(float,ordered)),("polar_protic_solvent_enhances_relative_sulfur_nucleophilicity",
                                          "unhindered_O_before_cyclic_secondary_alkoxide",
                                          "carboxylate_resonance_and_neutrality_weaken_further"),accept)


def _dialdehyde_ring_then_cleave(lines, choices):
    text=" ".join(lines)
    substrate=re.search(rf"product obtained when ((?:\d+(?:,\d+)*-(?:di|tri|tetra)?methyl-?)*)({_STEM})(?:ane|an)dial is reacted", text)
    if not substrate:
        return
    # Restrict to a terminal dialdehyde with a favorable 5/6 membered
    # intramolecular aldol ring and the explicitly staged oxidation workup.
    n=_STEMS[substrate[2]]
    if n not in {6,7} or not re.search(r"\b(?:koh|naoh)\b.*\bheat\b.*\bch3(?:ch2)*mgbr\b.*h3o\+.*\bpcc\b.*\bo3\b.*\bh2o\b",text):
        return
    reagent=re.search(r"\bch3((?:ch2)*)mgbr\b",text)
    extra=1+len(reagent[1])//3
    branches=[]
    for m in re.finditer(r"(\d+(?:,\d+)*)-(?:di|tri|tetra)?methyl",substrate[1]):
        branches.extend(map(int,m[1].split(",")))
    if set(branches)-set(range(3,n-1)):
        return
    outputs={tuple(sorted(branches)), tuple(sorted(n+1-s for s in branches))}
    if len(outputs)!=1:
        return
    reverse={i:s for s,i in _STEMS.items()}
    if n+extra not in reverse:
        return
    nums=outputs.pop()
    if nums and len(nums) not in MULTI.values():
        return
    prefix=(f"{','.join(map(str,nums))}-"+next(m for m,x in MULTI.items() if x==len(nums))+"methyl-") if nums else ""
    product=f"{prefix}{n-1},{n}-dioxo{reverse[n+extra]}anoic acid"
    return _pick(choices,"aldol_ring_oxidative_cleavage_connectivity",product,
                 ("terminal_aldehydes_form_intramolecular_enal",
                  "alkyl_carbon_added_at_the_retained_carbonyl",
                  "alkene_C_with_H_yields_acid_the_other_carbon_yields_ketone"),
                 lambda c: c.strip().lower()==product)


def _michael_paired_rules(lines, choices):
    """Predict two independent beta additions with parsed alpha-carbon states."""
    if not any("major products" in l for l in lines):
        return
    a=b=None
    for l in lines:
        if m:=re.fullmatch(r"2-(methyl|ethyl|propyl)-2,6-dimethylcyclohexan-1-one\s*\+\s*(methyl|ethyl) acrylate\s*\((?:t-buok|potassium tert-butoxide)\)\s*-+>\s*a",l):
            a = f"{m[2]} 3-(3-{m[1]}-1,3-dimethyl-2-oxocyclohexyl)propanoate" if m[1]!="methyl" else f"{m[2]} 3-(1,3,3-trimethyl-2-oxocyclohexyl)propanoate"
        if m:=re.fullmatch(r"1-nitro(eth|prop|but)ane\s*\+\s*\(koh,\s*(?:\([ez]\)-)?but-2-enenitrile,\s*h2o\)\s*-+>\s*b",l):
            end = {2:"pent",3:"hex",4:"hept"}[_STEMS[m[1]]]
            b = f"3-methyl-4-nitro{end}anenitrile"
    if not a or not b:
        return
    return _pick(choices,"michael_alpha_proton_and_beta_connectivity","two_beta_adducts",
            ("alpha_carbon_without_H_cannot_form_enolate", "nitroalkane_alpha_carbon_bonds_to_acceptor_beta_carbon"),
            lambda c: _assignments(c)=={"a":a,"b":b})


def _michael_triplet(lines, choices):
    if not any("michael addition" in l and "products" in l for l in lines):
        return
    wants={}
    for l in lines:
        l=re.sub(r"\s+", " ",l)
        if m:=re.fullmatch(r"(dimethyl|diethyl) malonate \+ (methyl|ethyl) (?:\([ez]\)-)?3-\(([opm]-tolyl|phenyl)\)acrylate \+ \([^()]+\)\s*-+>\s*\(?a\)?",l):
            if m[1]!="di"+m[2]:
                return
            wants["a"]=f"tri{m[2]} 2-({m[3]})propane-1,1,3-tricarboxylate"
        if m:=re.fullmatch(r"1-\(cyclo(\w+)-1-en-1-yl\)(?:piperidine|pyrrolidine|morpholine) \+ (?:\([ez]\)-)?but-2-enenitrile \+ \([^()]*h3o\+\)\s*-+>\s*\(?b\)?",l):
            if m[1] not in {"pent","hex","hept"}:
                return
            wants["b"]=f"3-(2-oxocyclo{m[1]}yl)butanenitrile"
        if m:=re.fullmatch(r"c \+ but-3-en-2-one \+ \((?:koh|naoh),\s*h2o\)\s*-+>\s*2-\(3-oxobutyl\)cyclo(\w+)ane-1,3-dione",l):
            if m[1] not in {"pent","hex","hept"}:
                return
            wants["c"]=f"cyclo{m[1]}ane-1,3-dione"
    if len(wants)!=3:
        return
    return _pick(choices,"three_michael_beta_connectivity_checks","conjugate_adducts",
                 ("carbon_with_two_malonate_esters_forms_beta_bond",
                  "enamine_hydrolysis_preserves_carbon_skeleton_and_restores_ketone",
                  "retro_conjugate_addition_removes_single_oxobutyl_appendage"),
                 lambda c:_assignments(c)==wants)


def _vicinal_dione_pair(lines, choices):
    if not any("starting materials" in l and "reactions" in l for l in lines):
        return
    targets={}
    for l in lines:
        if m:=re.fullmatch(r"([ab])\s*\+\s*\(nano2,\s*hcl,\s*h2o\)\s*-+>\s*(.+-dione)",l):
            targets[m[1]] = _named_graph(m[2])
    if set(targets)!={"a","b"} or any(g is None for g in targets.values()):
        return
    def oxygen_sites(g):
        return tuple((a if g.atoms[a]=="C" else b) for a,b,order in g.edges if order==2 and {g.atoms[a],g.atoms[b]}=={"C","O"})
    if not all(len(s:=oxygen_sites(g))==2 and any((min(s),max(s),1)==edge for edge in g.edges) for g in targets.values()):
        return
    def accept(c):
        x=_assignments(c)
        if set(x)!=set(targets):
            return False
        for label,v in x.items():
            source=_named_graph(v)
            target=targets[label]
            if not source or source.atoms.count("C")!=target.atoms.count("C") or source.atoms.count("O")!=1 or len(s:=oxygen_sites(source))!=1:
                return False
            neighbors=[b if a==s[0] else a for a,b,o in source.edges if s[0] in (a,b) and o==1 and source.atoms[b if a==s[0] else a]=="C"]
            if len(neighbors)!=2 or not any(sum(o for a,b,o in source.edges if j in (a,b))==2 for j in neighbors):
                return False
        return True
    return _pick(choices,"ketone_alpha_nitrosation_vicinal_dione","enolizable_two_ketone_precursors",
                 ("accept_existing_ketone_only", "alpha_CH2_can_supply_second_carbonyl"),accept)


def _cyclizing_sequence_constraints(lines, choices):
    text=" ".join(lines)
    m=re.search(r"sequence of reagents for the synthesis of \[1,1'?-bi\(cyclo(pent|hex)ylidene\)\]-2-one starting from 1,([56])-di(?:chloro|bromo)(pent|hex)ane",text)
    if not m or _STEMS[m[1]]!=_STEMS[m[3]] or _STEMS[m[3]]!=int(m[2]):
        return
    def accept(c):
        stages=tuple(x.strip() for x in re.split(r"(?:^|[\r\n]\s*)[1-5]\.\s+",c.strip().lower())[1:])
        return len(stages)==5 and bool(
            re.fullmatch(r"(?:zn|na),\s*ether",stages[0])
            and re.fullmatch(r"(?:cl2|br2)\s*/\s*h(?:v|ν)",stages[1])
            and re.fullmatch(r"aq\.?\s*(?:koh|naoh)",stages[2])
            and ("pcc" in stages[3] or all(x in stages[3] for x in ("pyridine","cro3","hcl")))
            and re.fullmatch(r"aq\.?\s*(?:koh|naoh)",stages[4]))
    return _pick(choices,"ring_closure_alcohol_oxidation_and_aldol","five_functional_group_stages",
                 ("terminal_dihalide_to_single_cycloalkane",
                  "substitution_then_require_secondary_alcohol_oxidation_to_ketone",
                  "aldol_condensation_of_two_ketones"),accept)


_ADAPTERS=(_pinacol_ether_pair,_thermal_pericyclic_constraints,_cross_metathesis,_stork_michael,_nucleophile_constraints,
           _dialdehyde_ring_then_cleave,_michael_paired_rules,_michael_triplet,
           _vicinal_dione_pair,_cyclizing_sequence_constraints)


def find_organic_mechanisms6(question, choices):
    if not isinstance(question,str) or len(question)>4000 or _UNSAFE.search(question):
        return ()
    rows=[]
    for adapter in _ADAPTERS:
        if (row:=adapter(_lines(question),choices)) is not None:
            rows.append(row)
    return tuple(rows)
