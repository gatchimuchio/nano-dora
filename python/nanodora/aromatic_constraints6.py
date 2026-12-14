# SPDX-License-Identifier: Apache-2.0
"""Finite ring-position constraints for introductory EAS multiple-choice items."""

import re
from unicodedata import normalize

from .organic_inference import _UNSAFE

_ELECTROPHILES={
    "br2/febr3":"bromo",
    "hno3/h2so4":"nitro",
    "ch3cocl/alcl3":"acetyl",
    "tert-butyl chloride/alcl3":"tert-butyl",
    "t-bucl/alcl3":"tert-butyl",
    "so3/h2so4":"sulfonic",
}
_REPLACEMENTS={
    "fe/hcl":("nitro","amino"),
    "nano2/hcl":("amino","diazonium"),
    "h3o+,h2o/heat":("diazonium","hydroxy"),
    "h3po2":("diazonium",None),
    "dilute h2so4":("sulfonic",None),
    "naoh/etbr":("hydroxy","ethoxy"),
}
_ORTHO_PARA={"bromo","hydroxy","ethoxy","amino","tert-butyl"}
_META={"nitro","acetyl","sulfonic","diazonium"}
_BULKY={"tert-butyl","sulfonic"}
_ALL_EMPTY=(None,)*6


def _ring_distance(a,b):
    return min((a-b)%6,(b-a)%6)


def _candidate_sites(ring, next_group, *, weighted=False):
    sites=[i for i,g in enumerate(ring) if g is None]
    if not sites or next_group in ring:
        return ()
    if next_group in {"acetyl","tert-butyl"} and {"nitro","amino","diazonium","sulfonic"}.intersection(ring):
        # Lewis acid acylation/alkylation incompatible with a strongly
        # deactivated ring or an unprotected strongly Lewis-basic amine.
        return ()
    if not any(ring):
        return ((0,0),) if weighted else (0,)
    def preferred(g, delta):
        if g in _ORTHO_PARA:
            return delta in (1,3)
        return delta==2
    rules=[(j,g) for j,g in enumerate(ring) if g in _ORTHO_PARA|_META]
    # A universally supported site is stronger evidence than an opposed
    # direction. In the latter case retain the union and do not claim yield.
    accepted=[[i for i in sites if preferred(g,_ring_distance(i,j))] for j,g in rules]
    shared=set(sites).intersection(*map(set,accepted))
    supported=shared or set().union(*accepted)
    if next_group in _BULKY and len(rules)==1 and rules[0][1] in _ORTHO_PARA:
        para=(rules[0][0]+3)%6
        if para in supported:
            return ((para,0),) if weighted else (para,)
    return tuple((i, int(not shared)) if weighted else i for i in sorted(supported))


def _modified(ring, source, target):
    if ring.count(source)!=1 or (target is not None and target in ring):
        return ()
    return (tuple(target if g==source else g for g in ring),)


def _transitions(ring, operation):
    if operation in _REPLACEMENTS:
        return tuple((new,0) for new in _modified(ring, *_REPLACEMENTS[operation]))
    if operation in _ELECTROPHILES:
        group=_ELECTROPHILES[operation]
        return tuple((ring[:i]+(group,)+ring[i+1:],penalty)
                     for i,penalty in _candidate_sites(ring,group,weighted=True))
    return ()


def _rings_match(a,b):
    return any(a==seq[i:]+seq[:i] for seq in (b,b[::-1]) for i in range(6))


def _target(name):
    ring=list(_ALL_EMPTY)
    if m:=re.fullmatch(r"1-\(\s*([1-6])-bromo-([1-6])-nitrophenyl\s*\)ethan-1-one",name):
        ring[0]="acetyl"
        positions=((int(m[1])-1,"bromo"),(int(m[2])-1,"nitro"))
    else:
        m=re.fullmatch(r"([1-6])-\(tert-butyl\)-([1-6])-ethoxy-([1-6])-nitrobenzene",name)
        if not m:
            return
        positions=tuple((int(m[i])-1,g) for i,g in enumerate(("tert-butyl","ethoxy","nitro"),1))
    for i,g in positions:
        if ring[i] is not None:
            return
        ring[i]=g
    return tuple(ring)


def _stages(choice):
    text=normalize("NFKC",choice).strip().lower()
    hits=tuple(re.finditer(r"(?<![a-z])([ivx]{1,4})\)\s*",text))
    if not 4<=len(hits)<=9 or hits[0].start()!=0:
        return ()
    roman="i,ii,iii,iv,v,vi,vii,viii,ix".split(",")
    if [h[1] for h in hits]!=roman[:len(hits)]:
        return ()
    out=[]
    for i,h in enumerate(hits):
        operation=text[h.end():hits[i+1].start() if i+1<len(hits) else None].strip(" ;.")
        operation=re.sub(r"\s*([/,])\s*",r"\1",operation)
        if operation not in _ELECTROPHILES|_REPLACEMENTS:
            return ()
        out.append(operation)
    return tuple(out)


def find_aromatic_constraints6(question, choices):
    text=" ".join(normalize("NFKC",question).lower().split())
    if _UNSAFE.search(text) or len(text)>450:
        return ()
    m=re.fullmatch(r"(?:which sequence of reactions from the following options would lead to|identify the sequence of reactions for) the (?:high-yield )?synthesis of (.+?),? beginning with benzene\?",text)
    if not m or (target:=_target(m[1])) is None:
        return ()
    hits=[]
    for i,c in enumerate(choices):
        ops=_stages(c)
        if not ops:
            continue
        possible={_ALL_EMPTY:0}
        for operation in ops:
            after={}
            for old,cost in possible.items():
                for out,penalty in _transitions(old,operation):
                    total=cost+penalty
                    after[out]=min(after.get(out,total),total)
            possible=after
        costs=[cost for ring,cost in possible.items() if _rings_match(target,ring)]
        if costs:
            hits.append((i, len(ops), min(costs)))
    if hits:
        best=min(p for _,_,p in hits)
        hits=[row for row in hits if row[2]==best]
    if len(hits)!=1:
        return ()
    i,n,conflicts=hits[0]
    if conflicts>1:
        # Multiple mutually opposed directors admit at most a connectivity
        # hypothesis, not enough evidence of unique high-yield substitution.
        return ()
    return ((i,"aromatic_substitution_ring_position_constraints",float(n),None,
             ("simulate_given_reaction_classes_as_graph_transitions",
              "directing_group_relative_positions_modulo_ring_symmetry",
              "reject_unavailable_transformations_and_incompatible_functional_groups",
              f"contested_directing_stages={conflicts}",
              "qualitative_connectivity_not_experimental_yield")),)
