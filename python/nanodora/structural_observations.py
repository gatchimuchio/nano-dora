# SPDX-License-Identifier: Apache-2.0
"""Forward structural observation checks; no reaction or synthesis predictions."""
import math
import re
from collections import Counter
from .molecular_graph import _finalize, _STEM, _ALKYL, parse_molecule
from .spectral_inference import (_aromatic,_orbit_groups,_peaks,_clean,_formula,
                                 _ATOM_MASS,_FORBIDDEN,_PROCESS)
from .quantum_linear import _single


def aromatic_model(name):
    name=_clean(name).strip('.').lower()
    # Explicitly locanted dimethylbenzene common nomenclature.
    m=re.fullmatch(r'(.*?)([1-6],[1-6])-xylene',name)
    if m:
        name=m[1]+m[2]+'-dimethylbenzene'
    return _aromatic(name)


def ring_spectrum(labels):
    """Textbook dominant ortho-coupling approximation, not a full spin Hamiltonian."""
    out=[]
    groups=_orbit_groups(labels)
    for group in groups:
        g=labels[group[0]]
        if g is None:
            k=group[0]
            neighbors=sum(labels[j] is None and j not in group for j in ((k-1)%6,(k+1)%6))
            out.append(('ar',len(group),'sdt'[neighbors]))
        elif g in ('methyl','methoxy'):
            out.append(('omethyl' if g=='methoxy' else 'methyl',3*len(group),'s'))
        elif g not in ('chloro','bromo','fluoro','iodo'):
            return None
        elif g=='fluoro':
            # Resolved heteronuclear coupling would change the H pattern.
            return None
    return Counter(out)


def observed_ring_spectrum(raw):
    out=[]
    for p in _peaks(raw):
        region=('ar' if 6.4<=p.ppm<=8.8 else 'omethyl' if 3.3<=p.ppm<=4.2
                else 'methyl' if 1.7<=p.ppm<=2.8 else None)
        if not region or p.mult not in ('s','d','t'):
            return None
        out.append((region,p.count,p.mult))
    return Counter(out) if out else None


def aromatic_identification(q,choices):
    if not re.search(r'\b(?:tri|di|three|two)[- ]substituted\b',q,re.I) or not re.search(r'\baromatic ring\b',q,re.I) or not re.search(r'\b(?:1H|proton)[- ]+NMR\b',q,re.I):
        return ()
    inverse=bool(re.search(r'\b(?:not possible|impossible|inconsistent)\b',q,re.I))
    if inverse:
        if not re.search(r'\b(?:both|two) substituents are methyl groups\b',q,re.I):
            return ()
        allowed=set()
        for site in (1,2,3):
            labels=[None]*6;labels[0]=labels[site]='methyl'
            allowed.add(tuple(sorted(ring_spectrum(labels).items())))
        parsed=[observed_ring_spectrum(c) for c in choices]
        if any(p is None for p in parsed):return ()
        hits=[i for i,p in enumerate(parsed) if tuple(sorted(p.items())) not in allowed]
        return _single(hits,'aromatic_proton_orbit_exclusion','incompatible orbit integrals and dominant splitting',
                       ('enumerate positional isomers','group symmetry-equivalent protons','compare resolved ortho-coupling and integration'))
    observed=observed_ring_spectrum(q)
    if not observed:return ()
    models=[aromatic_model(c) for c in choices]
    if any(m is None or m.rings is None for m in models):return ()
    # Other exchangeable or non-methyl groups cannot match a complete methyl-only spectrum.
    hits=[i for i,m in enumerate(models) if ring_spectrum(m.rings)==observed]
    return _single(hits,'aromatic_proton_orbit_constraints','unique compatible aromatic substitution',
                   ('ring automorphisms preserve substituent labels','compare proton group integrals and dominant ortho-coupling','complete observed resolved spectrum'))


def minimum_chiral_alkane():
    # Four different ligands on a tetrahedral carbon. H and three smallest
    # distinct alkyl trees have carbon counts 0,1,2,3.
    return 1+sum(range(4))


def chiral_hydrocarbon(q,choices):
    if not re.search(r'\boptically active saturated hydrocarbon\b',q,re.I):return ()
    hits=[]
    for i,c in enumerate(choices):
        comp=re.search(r'C\s*(\d+(?:\.\d+)?)\s*%\s*(?:and|,)\s*H\s*(\d+(?:\.\d+)?)\s*%',c,re.I)
        mass=re.search(r'm/z\s*=\s*(\d+(?:\s*,\s*\d+)+)',c,re.I)
        if not comp or not mass:return ()
        parent=max(map(int,re.findall(r'\d+',mass[1])))
        # Unique integer carbon and hydrogen counts consistent with stated
        # nominal masses and elemental fractions. No cyclic assumptions.
        formulas=[]
        for nc in range(1,parent//12+1):
            nh=parent-12*nc
            if nh>0 and abs(1200*nc/parent-float(comp[1]))<.08 and abs(100*nh/parent-float(comp[2]))<.08:
                formulas.append((nc,nh))
        if len(formulas)!=1:return ()
        nc,nh=formulas[0]
        if nh!=2*nc+2: return ()  # not an acyclic alkane candidate set
        if nc>=minimum_chiral_alkane():hits.append(i)
    return _single(hits,'minimum_asymmetric_acyclic_carbon_tree','four distinct tetrahedral substituents',
                   ('nominal mass and elemental fractions yield carbon and hydrogen counts','H=2C+2 establishes acyclic saturated connectivity','smallest three distinct alkyl substituents contain 1,2,3 carbons'))


def named_oxygen_graph(raw):
    """Unambiguous bond graph for small explicitly locanted oxygenated chains."""
    t=_clean(raw).strip('.').lower()
    old=parse_molecule(raw)
    if old is not None:return old
    # Esters are composed from an alkyl group and a carboxylic acid graph.
    ester=re.fullmatch(r'(methyl|ethyl|propyl|isopropyl|butyl|isobutyl|tert-butyl) (.+oate)',t)
    if ester:
        ac=parse_molecule(ester[2][:-4]+'oic acid')
        if ac is None:return None
        oxygen=[i for i,e in enumerate(ac.atoms) if e=='O' and ac.hydrogens[i]==1]
        if len(oxygen)!=1:return None
        a=list(ac.atoms);ed={(i,j):b for i,j,b in ac.bonds}
        fragment={'methyl':'C','ethyl':'CC','propyl':'CCC','isopropyl':'C(C)C','butyl':'CCCC','isobutyl':'CC(C)C','tert-butyl':'C(C)(C)C'}[ester[1]]
        alk=parse_molecule(fragment)
        if alk is None:return None
        k=len(a);a+=list(alk.atoms)
        ed.update({(i+k,j+k):b for i,j,b in alk.bonds});ed[(oxygen[0],k)]=1
        return _finalize(a,ed)
    m=re.fullmatch(r'(?P<branch>(?:\d+(?:,\d+)*-(?:di|tri|tetra)?(?:methyl|ethyl|propyl|butyl)-?)*)'
                   r'(?:(?P<old>\d+)-)?(?P<cycle>cyclo)?(?P<stem>'+ '|'.join(sorted(_STEM,key=len,reverse=True))+r')(?P<tail>.*)',t)
    if not m:return None
    count=_STEM[m['stem']]; cyc=bool(m['cycle']);old_loc=int(m['old']) if m['old'] else None
    if cyc and count<3:return None
    a=['C']*count;edges={(i,i+1):1 for i in range(count-1)}
    if cyc:edges[(0,count-1)]=1
    def add(i,atom,order=1):
        n=len(a);a.append(atom);edges[(i,n)]=order;return n
    for b in re.finditer(r'(\d+(?:,\d+)*)-(di|tri|tetra)?(methyl|ethyl|propyl|butyl)',m['branch']):
        sites=list(map(int,b[1].split(',')))
        if len(sites)!={'':1,'di':2,'tri':3,'tetra':4}[b[2] or ''] or any(not 1<=x<=count for x in sites):return None
        for s in sites:
            n=s-1
            for _ in range(_ALKYL[b[3]]):n=add(n,'C')
    suffix=m['tail']
    d=re.fullmatch(r'an(?:e)?-(\d+,\d+)-dione',suffix)
    if d and old_loc is None:
        for site in map(int,d[1].split(',')):
            if not 1<site<count:return None
            add(site-1,'O',2)
    else:
        # Conventional and modern positions for one double bond and one
        # hydroxyl, ketone or terminal aldehyde group.
        u=re.fullmatch(r'(?:-?(\d+)-)?en(?:e)?(?:(?:-?(\d+)-)?(al|ol|one))',suffix)
        if not u:return None
        site=int(u[1]) if u[1] else old_loc
        if site is None or not 1<=site<count:return None
        if u[1] and old_loc is not None:return None
        edges[(site-1,site)]=2
        loc=int(u[2]) if u[2] else (1 if u[3]=='al' else None)
        if loc is None or not 1<=loc<=count or (u[3]=='al' and (loc!=1 or cyc)):return None
        if u[3]=='one' and not cyc and loc in (1,count):return None
        add(loc-1,'O',1 if u[3]=='ol' else 2)
    return _finalize(a,edges)


def adjacency(g):
    out=[[] for _ in g.atoms]
    for i,j,b in g.bonds:
        out[i].append((j,b));out[j].append((i,b))
    return out


def rooted_signature(g,adj,i,parent):
    return (g.atoms[i],g.hydrogens[i],tuple(sorted((b,rooted_signature(g,adj,j,i)) for j,b in adj[i] if j!=parent)))


def oxygen_graph_identification(q,choices):
    if not re.search(r'\b(?:1H|H|proton)[- ]+NMR\b',q,re.I) or not re.search(r'\b(?:FTIR|IR)\b',q,re.I):return ()
    fmatch=re.search(r'\b(?:molecular|chemical) formula\s+([A-Z][A-Za-z0-9]+)\b',q)
    formula=_formula(fmatch[1]) if fmatch else None
    mass=re.search(r'\bmolecular ion peak\s+(?:to be\s+)?at\s*m/z\s*=\s*(\d+)\b',q,re.I)
    if formula is None and mass is None:return ()
    observed_mass=int(mass[1]) if mass else None
    ir=re.search(r'\b(?:absorption peak|absorption band)\s+(?:at|between)\s+(\d{4})(?:\s*-\s*(\d{4}))?',q,re.I)
    if not ir or not 1670<=int(ir[1])<=1770:return ()
    models=[named_oxygen_graph(c) for c in choices]
    if any(g is None for g in models):return ()
    count=re.search(r'\b(three|four|five|six|\d+)\s+signals\s+in\s+the\s+(?:1H|H|proton)[- ]*NMR',q,re.I)
    count_n=({'three':3,'four':4,'five':5,'six':6}.get(count[1].lower()) or int(count[1])) if count else None
    peaks=[]
    for m in re.finditer(r'\b(singlet|doublet|triplet|quartet)\s+at\s+(\d+(?:\.\d+)?)\s*ppm',q,re.I):
        peaks.append(({'singlet':0,'doublet':1,'triplet':2,'quartet':3}[m[1].lower()],float(m[2])))
    for m in re.finditer(r'\bcollection of (\d) peaks in a ([\d:]+) ratio at (\d+(?:\.\d+)?) ppm',q,re.I):
        n=int(m[1]); actual=list(map(int,m[2].split(':')))
        if n>=2 and actual==[math.comb(n-1,k) for k in range(n)]:peaks.append((n-1,float(m[3])))
    if not peaks and count_n is None:return ()
    hits=[]
    for i,g in enumerate(models):
        f=dict(Counter(g.atoms)+Counter({'H':sum(g.hydrogens)}))
        if formula and f!=formula:continue
        if observed_mass is not None and sum(_ATOM_MASS[t]*n for t,n in f.items())!=observed_mass:continue
        adj=adjacency(g)
        carbonyl={x for x,e in enumerate(g.atoms) if e=='C' and any(g.atoms[j]=='O' and b==2 for j,b in adj[x])}
        if not carbonyl:continue
        if count_n is not None:
            if len(g.bonds)!=len(g.atoms)-1:return ()
            # Constitutional equivalence provides a lower bound; unresolved
            # stereotopic splitting is not guessed.
            groups={rooted_signature(g,adj,j,-1) for j,h in enumerate(g.hydrogens) if h}
            if len(groups)>count_n:continue
            if len(groups)<count_n: return ()
        ok=True
        for neighbors,ppm in peaks:
            if 9<=ppm<=10.5:
                centers={x for x in carbonyl if g.hydrogens[x]==1}
            elif 4.5<=ppm<=6.7:
                centers={x for x,e in enumerate(g.atoms) if e=='C' and any(g.atoms[j]=='C' and b==2 for j,b in adj[x]) and g.hydrogens[x]==1}
            else:return ()
            def compatible(x):
                adjacent=[j for j,b in adj[x] if g.atoms[j]=='C' and g.hydrogens[j]]
                # A first-order binomial multiplet requires one equivalent
                # coupling group; adding unrelated vicinal H counts is invalid.
                if sum(g.hydrogens[j] for j in adjacent)!=neighbors:return False
                if len(adjacent)<=1:return True
                if len(g.bonds)!=len(g.atoms)-1:return False
                return len({rooted_signature(g,adj,j,x) for j in adjacent})==1
            if not any(compatible(x) for x in centers):
                ok=False;break
        if ok:hits.append(i)
    return _single(hits,'oxygenated_chain_spectral_graph_constraints','unique compatible connectivity',
                   ('explicit atom and valence graph','molecular formula or molecular ion','carbonyl IR band','constitutional proton environments and resolved adjacent-proton splitting'))


def find_structural_observations(question,choices):
    q=_clean(question)
    if _FORBIDDEN.search(q) or _PROCESS.search(q):return ()
    out=[]
    for f in (aromatic_identification,chiral_hydrocarbon,oxygen_graph_identification):
        try:out.extend(f(q,choices))
        except (ValueError,IndexError,TypeError,ArithmeticError,RecursionError):pass
    return tuple(out)
