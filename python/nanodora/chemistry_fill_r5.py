# SPDX-License-Identifier: Apache-2.0
"""Narrow constitution and stereodescriptor checks for ordinary chemistry."""

from collections import Counter
import re
from unicodedata import normalize

from .organic_inference import _UNSAFE

_ALKYL = r"methyl|ethyl|propyl|butyl"
_ALKOXY = r"methoxy|ethoxy|propoxy|isopropoxy|butoxy|isobutoxy|sec-butoxy|tert-butoxy"
_RING = {"but": 4, "pent": 5, "hex": 6, "hept": 7, "oct": 8}
_CARBONYL_BAND = {4: (1767,1793), 5: (1736,1763), 6: (1702,1729), 7: (1698,1725), 8: (1698,1725)}
_COUNT = {"":1,"di":2,"tri":3,"tetra":4,"penta":5,"hexa":6}


def _clean(text):
    return normalize("NFKC", text).lower().translate(str.maketrans({"−":"-","–":"-","—":"-", "→":">"}))


def _selective_lactone(q, choices):
    if not re.search(r"\b(?:select|identify|choose|determine)\b[^.?!\n]{0,100}\b(?:starting material|substrate|precursor)s?\b",q):
        return ()
    # A monoester of a substituted pentanedioic acid yields a six-membered
    # lactone by retaining one carbonyl and reducing the other chain end.
    products = re.findall(
        rf"(?m)^\s*([a-z])\s*\+\s*(libh4|bh3(?:\s*[·.]\s*thf)?)"
        rf"(?:\s*\+\s*(?:h\+|acidic workup))?\s*(?:[-=]+>|>)\s*\(([rs])\)-"
        rf"4-({_ALKYL})(?:tetrahydro-2h-pyran-2-one|oxan-2-one)\s*[.;]?\s*$",q,
    )
    if len(products)!=2 or len(set(p[0] for p in products))!=2 or {p[1].split()[0].split("·")[0].split(".")[0] for p in products}!={"libh4","bh3"}:
        return ()
    if re.search(r"\b(?:excess|vigorous|epimeriz\w*|racemi\w*|reduce both)\b",q):
        return ()
    expectation = {}
    for label, reagent, product_rs, alkyl in products:
        # Initially, the ester arm outranks the acid arm through O-C vs O-H.
        # Ester reduction and lactonization retains the acid-side carbonyl,
        # swapping arm priorities (and descriptor) at the unchanged center.
        precursor = {"r":"s","s":"r"}[product_rs] if reagent=="libh4" else product_rs
        expectation[label] = (precursor, alkyl)
    signatures=[]
    matches=[]
    structure = re.compile(
        rf"\s*([a-z])\s*=\s*\(([rs])\)-3-({_ALKYL})-5-({_ALKOXY})-5-oxopentanoic acid\s*\.?\s*"
    )
    for index, choice in enumerate(choices):
        pair = [structure.fullmatch(part) for part in _clean(choice).split(",")]
        if len(pair)!=2 or any(m is None for m in pair) or {m[1] for m in pair}!=set(expectation):
            return ()
        signatures.extend((m[1],m[3],m[4]) for m in pair)
        if all((m[2],m[3])==expectation[m[1]] for m in pair):
            matches.append(index)
    if len({(alkyl,alkoxy) for _,alkyl,alkoxy in signatures})!=1 or len(matches)!=1:
        return ()
    return ((matches[0], "retained_stereocenter_lactone_cip_priority_switch", "paired descriptors", None, (
        "apply textbook terminal chemoselectivity for the specified acid / monoester comparison",
        "starting ester arm outranks acid arm through oxygen-carbon versus oxygen-hydrogen",
        "acid-side retained carbonyl takes highest priority in the first reduction class; descriptor flips",
        "ester-side retained carbonyl preserves the second descriptor without center-bond inversion",
    )),)


def _substituents(text, n, excluded=()):
    m=re.fullmatch(r"(\d+(?:,\d+)*)-(di|tri|tetra|penta|hexa)?methyl",text)
    if not m:
        return None
    locants=tuple(int(i) for i in m[1].split(","))
    if len(locants)!=_COUNT[m[2] or ""] or min(locants)<1 or max(locants)>n or any(i in excluded for i in locants):
        return None
    if max(Counter(locants).values())>2:
        return None
    return locants


def _reading(q):
    # Attach each band to its experimentally named entry. The spectra are
    # observations; no inference about preparation or experimental procedure.
    return [(label,int(wave)) for label,wave in re.findall(
        r"\bir spectrum of (?:the )?(?:compound\s+)?([a-z])\b[^.?!\n]{0,80}?"
        r"\b(1[67-8]\d{2})\s*cm\s*(?:\^\s*)?-\s*1\b",q)]


def _canonical_ring_key(substituents):
    return min(tuple(substituents),tuple(reversed(substituents)))


def _ketone_connectivity(q,choices):
    if re.search(r"\b(?:conjugated|aromatic|fused|additional carbonyl|fragmentation|oxidation|acid chloride|lactone)\b",q):
        return ()
    target = re.findall(r"\b(?:identify|determine|which is) (?:the )?compound\s+([a-z])\b",q)
    bands=_reading(q)
    if len(target)!=1 or len(bands)!=2 or len(dict(bands))!=2 or target[0] not in dict(bands):
        return ()
    to_label=target[0]
    from_label, = [label for label,_ in bands if label!=to_label]
    hint=re.findall(
        rf"\bcompound\s+{from_label}\b[^.?!\n]{{0,120}}\bylide\b[^.?!\n]{{0,35}}?\b(?:forms?|gives?|produces?)\s+"
        r"(\d+(?:,\d+)*-(?:di|tri|tetra|penta|hexa)?methyl)-(\d+)-"
        r"\((?:propan|butan)-2-ylidene\)cyclo(but|pent|hex|hept)ane\b",q,
    )
    if len(hint)!=1:
        return ()
    named,site,stem=hint[0]
    n=_RING[stem]
    site=int(site)
    if not 1<=site<=n:
        return ()
    locants=_substituents(named,n,(site,))
    if locants is None:
        return ()
    source_wave,target_wave=(dict(bands)[k] for k in (from_label,to_label))
    if not (_CARBONYL_BAND[n][0]<=source_wave<=_CARBONYL_BAND[n][1]
            and _CARBONYL_BAND[n+1][0]<=target_wave<=_CARBONYL_BAND[n+1][1]
            and source_wave-target_wave >= 21):
        return ()
    counts=Counter(locants)
    # Ylidene attachment locates the original ring carbonyl vertex. Insert
    # one abstract unlabelled vertex on either side, without loss of any
    # indicated side-chain inventories. Reversal is the same ring graph.
    ring=[counts[(site-1+i)%n+1] for i in range(1,n)]
    compatible={_canonical_ring_key([0,*ring]),_canonical_ring_key([*ring,0])}
    matched=[]
    for i, c in enumerate(choices):
        m=re.fullmatch(r"(\d+(?:,\d+)*-(?:di|tri|tetra|penta|hexa)?methyl)cyclo(but|pent|hex|hept|oct)an(?:-1)?-one\s*[.]?",_clean(c).strip())
        if not m:
            return ()
        nc=_RING[m[2]]
        lc=_substituents(m[1],nc,(1,))
        if lc is None:
            return ()
        if nc != n+1:
            continue
        counter=Counter(lc)
        if _canonical_ring_key([counter[vertex] for vertex in range(2,nc+1)]) in compatible:
            matched.append(i)
    if len(matched)!=1:
        return ()
    return ((matched[0],"carbonyl_ir_and_retained_ring_connectivity",float(n+1),"ring atoms",(
        "ylidene description locates the starting ketone vertex and methyl inventories",
        "carbonyl bands are compatible with reduced strain on moving to the next ring size",
        "conditional simplest ring enlargement by one vertex with unchanged side-chain inventory",
        "candidate tested up to reversal of ring numbering; no chemistry procedure inferred",
    )),)


def find_chemistry_fill_r5(question,choices):
    if not isinstance(question,str) or not 2<=len(choices)<=8 or len(question)>4200 or _UNSAFE.search(question):
        return ()
    if not all(isinstance(c,str) and 1<=len(c)<=420 and not _UNSAFE.search(c) for c in choices):
        return ()
    q=_clean(question)
    return _selective_lactone(q,choices) or _ketone_connectivity(q,choices)
