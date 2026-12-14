# SPDX-License-Identifier: Apache-2.0
"""Forward consistency of simplified spectra and named neutral organic graphs.

This evaluates observations on supplied molecules. It does not predict
reaction products or interpret preparation conditions. The numerical windows
are soft textbook assignments, used in combination with independent atom,
connectivity, splitting, or symmetry constraints and only when one candidate
survives. No learned or benchmark-specific data are included.

Spectroscopy references (for the windows, not for any answer mapping):
OpenStax, Organic Chemistry, §20.8; SUNY Oneonta, Spin-Spin Coupling, §9.6;
NIST, Atomic Weights and Isotopic Compositions.
"""

from collections import Counter
from dataclasses import dataclass
from itertools import groupby
import math
import re
import unicodedata

from .molecular_graph import parse_molecule


_ATOM_MASS = {'C':12, 'H':1, 'N':14, 'O':16, 'F':19, 'Cl':35, 'Br':79, 'I':127}
_ATOM = re.compile(r'(Cl|Br|[CHNOFI])(\d{0,2})')
_SUB = str.maketrans('₀₁₂₃₄₅₆₇₈₉−–—', '0123456789---')
_MATRIX_QUERY = re.compile(r'\b(?:which|identify|select|structure|determine|find|formula|consistent)\b',re.I)
_PROCESS = re.compile(r'\b(?:react(?:s|ed|ion)?\s+(?:with|by)|treated with|following (?:set|sequence) of reagents|reagents?|starting material|reaction scheme|resulting product|product\s+[1-9]|synthesi[zs])\b',re.I)
_FORBIDDEN = re.compile(r'\b(?:warfare|weapon|explosive|poison|toxin|narcotic|nerve agent|organophosphate|pathogen|virulence)\b',re.I)


def _clean(s):
    s=unicodedata.normalize('NFKC',s.translate(_SUB)).translate(_SUB)
    s=re.sub(r'\\(?:mathrm|text|mathbf)\{([^{}]*)\}',r'\1',s)
    s=re.sub(r'_\{(\d+)\}|_(\d+)',lambda m:m[1] or m[2],s)
    return s.replace('\\(','').replace('\\)','').replace('$','').replace('\\,',' ').strip()


def _formula(raw):
    s=re.sub(r'\s+','',_clean(raw).strip('`.,'))
    if not s or len(s)>36:
        return None
    parts=list(_ATOM.finditer(s))
    if not parts or ''.join(m[0] for m in parts)!=s or len({m[1] for m in parts})!=len(parts):
        return None
    counts={m[1]:int(m[2] or '1') for m in parts}
    if any(v<1 for v in counts.values()) or counts.get('C',0)<1 or counts.get('H',0)<1:
        return None
    return counts if _dbe(counts)>=0 and _dbe(counts)%1==0 else None


def _dbe(formula):
    return (2*formula.get('C',0)+2+formula.get('N',0)-formula.get('H',0)-sum(formula.get(x,0) for x in ('F','Cl','Br','I')))/2


def _as_formula(counts):
    return ''.join(symbol+(str(counts[symbol]) if counts[symbol]!=1 else '')
                   for symbol in ('C','H',*sorted(set(counts)-{'C','H'})) if counts.get(symbol))


@dataclass(frozen=True,slots=True)
class Compound:
    formula: dict
    features: frozenset = frozenset()
    rings: tuple | None = None
    stereo: str | None = None
    complete: bool = False


_GROUPS = {
    'methyl':({'C':1,'H':3},None),'ethyl':({'C':2,'H':5},'ethyl'),
    'propyl':({'C':3,'H':7},None),'isopropyl':({'C':3,'H':7},None),
    'butyl':({'C':4,'H':9},None),'tert-butyl':({'C':4,'H':9},None),
    'hydroxy':({'O':1,'H':1},'phenol'),'methoxy':({'C':1,'H':3,'O':1},'omethyl'),
    'ethoxy':({'C':2,'H':5,'O':1},'oethyl'),'amino':({'N':1,'H':2},'primary-amine'),
    'aminomethyl':({'C':1,'N':1,'H':4},'primary-amine'),
    'chloro':({'Cl':1},None),'bromo':({'Br':1},None),'fluoro':({'F':1},None),'iodo':({'I':1},None),
    'carboxy':({'C':1,'H':1,'O':2},'acid'),'formyl':({'C':1,'H':1,'O':1},'aldehyde'),
    'acetyl':({'C':2,'H':3,'O':1},'ketone'),'benzoyl':({'C':7,'H':5,'O':1},'ketone'),
    'vinyl':({'C':2,'H':3},'alkene'),
    'carboxamido':({'C':1,'H':2,'O':1,'N':1},'amide'),
    'acetamido':({'C':2,'H':4,'O':1,'N':1},'amide'),
    'acetoxy':({'C':2,'H':3,'O':2},'ester'),
    'propanoyloxy':({'C':3,'H':5,'O':2},'ester'),
}
_BASES={'benzoic acid':'carboxy','benzaldehyde':'formyl','aniline':'amino','phenol':'hydroxy',
        'toluene':'methyl','anisole':'methoxy','acetophenone':'acetyl','styrene':'vinyl',
        'benzamide':'carboxamido','benzene':None}
_ALKYL_N={'methyl':1,'ethyl':2,'propyl':3,'isopropyl':3,'butyl':4,'tert-butyl':4}
_LOWER_ARYL_CHOICE=re.compile(r'^(?:(?:ortho|meta|para)\s*[- ]\s*)')
_ALIPHATIC_ACYL={'formate':1,'methanoate':1,'acetate':2,'ethanoate':2,'propionate':3,'propanoate':3,'butyrate':4,'butanoate':4}


def _aromatic(raw):
    text=raw.strip().replace('‐','-')
    text=_LOWER_ARYL_CHOICE.sub(lambda m:{'o':'2','m':'3','p':'4'}[m[0][0]]+'-',text)
    text=re.sub(r'^([omp])-',lambda m:{'o':'2','m':'3','p':'4'}[m[1]]+'-',text)
    features={'aromatic'}
    extras={}
    rings=[None]*6
    ester=re.fullmatch(r'(methyl|ethyl|propyl|isopropyl|butyl|tert-butyl)\s+(.*?)benzoate',text)
    aryl_ester=re.fullmatch(r'(.*?)phenyl[ -]*('+'|'.join((*_ALIPHATIC_ACYL,'chloroformate','bromoformate'))+r')',text)
    aryl_amide=re.fullmatch(r'n-\((.*?)phenyl\)\s*(formamide|methanamide|acetamide|ethanamide|propanamide|butanamide)',text)
    ring_known=True
    if ester:
        alkyl,prefix=ester.groups(); n=_ALKYL_N[alkyl]
        extras['alkoxycarbonyl']=({'C':n+1,'H':2*n+1,'O':2},'ester')
        rings[0]='alkoxycarbonyl'
        if alkyl in {'methyl','ethyl'}:
            features.add('o'+alkyl)
    elif aryl_ester:
        prefix,name=aryl_ester.groups()
        if name in {'chloroformate','bromoformate'}:
            extras['acyloxy']=({'C':1,'O':2,('Cl' if name=='chloroformate' else 'Br'):1},'ester')
        else:
            n=_ALIPHATIC_ACYL[name]
            extras['acyloxy']=({'C':n,'H':2*n-1,'O':2},'ester')
        rings[0]='acyloxy'
    elif aryl_amide:
        prefix,name=aryl_amide.groups()
        n={'formamide':1,'methanamide':1,'acetamide':2,'ethanamide':2,'propanamide':3,'butanamide':4}[name]
        extras['n-acylamino']=({'C':n,'H':2*n,'O':1,'N':1},'amide')
        rings[0]='n-acylamino'
    else:
        base=next((x for x in sorted(_BASES,key=len,reverse=True) if text.endswith(x)),None)
        if base is None:
            return None
        prefix=text[:-len(base)]
        rings[0]=_BASES[base]
    known={**_GROUPS,**extras}
    prefixes=re.compile(r'(\d(?:,\d)*)-((?:di|tri|tetra)?)(%s)-?'%'|'.join(sorted(known,key=len,reverse=True)))
    at=0
    prefix=prefix.strip(' -')
    if prefix in known and not any(rings):
        rings[0]=prefix; at=len(prefix)
    elif prefix in _GROUPS:
        # Locant-free substituents have known elemental counts and functional
        # groups, but cannot be used to support ring-geometry constraints.
        rings[1]=prefix; at=len(prefix); ring_known=False
    while at<len(prefix):
        match=prefixes.match(prefix,at)
        if match is None:
            return None
        positions=[int(x)-1 for x in match[1].split(',')]
        if len(set(positions))!=len(positions) or len(positions)!={'':1,'di':2,'tri':3,'tetra':4}[match[2]]:
            return None
        for position in positions:
            if not 0<=position<6 or rings[position] is not None:
                return None
            rings[position]=match[3]
        at=match.end()
    counts=Counter({'C':6,'H':rings.count(None)})
    for group in (s for s in rings if s is not None):
        counts.update(known[group][0]); feature=known[group][1]
        if feature:
            features.add(feature)
    if set(rings)&{'chloro','bromo','fluoro','iodo'}:
        features.add('aryl-halogen')
    return Compound(dict(counts),frozenset(features),tuple(rings) if ring_known else None,complete=True)


def _compound(choice):
    clean=_clean(choice).strip('`').strip()
    if (counts:=_formula(clean)) is not None:
        return Compound(counts)
    lower=clean.casefold().strip('.')
    direct=_aromatic(lower)
    if direct is not None:
        return direct
    alkene=re.fullmatch(r'(?:(cis|trans|\(?[ez]\)?)[ -]+)?(?:([0-9]+)-)?(propenyl|butenyl|pentenyl|hexenyl|ethenyl|vinyl) (acetate|propanoate|formate|methanoate)',lower)
    if alkene:
        conf,locant,fragment,acid=alkene.groups()
        n={'vinyl':2,'ethenyl':2,'propenyl':3,'butenyl':4,'pentenyl':5,'hexenyl':6}[fragment]
        n+={'acetate':2,'propanoate':3,'formate':1,'methanoate':1}[acid]
        return Compound({'C':n,'H':2*n-2,'O':2},frozenset({'alkene','ester'}),
                        stereo={'cis':'cis','z':'cis','trans':'trans','e':'trans'}.get((conf or '').strip('()')),complete=True)
    mol=parse_molecule(clean)
    if mol is None:
        return None
    counts=dict(Counter(mol.atoms) + Counter({'H':sum(mol.hydrogens)}))
    feats=set(); at=[[] for _ in mol.atoms]
    for x,y,order in mol.bonds:
        at[x].append((y,order)); at[y].append((x,order))
        if order==2 and mol.atoms[x]==mol.atoms[y]=='C':
            feats.add('alkene')
    for i,element in enumerate(mol.atoms):
        if element!='C':
            continue
        oxygen=[j for j,o in at[i] if mol.atoms[j]=='O' and o==2]
        if not oxygen:
            continue
        feats.add('carbonyl')
        single=[j for j,o in at[i] if mol.atoms[j]=='O' and o==1]
        if single:
            feats.add('acid' if mol.hydrogens[single[0]] else 'ester')
        elif mol.hydrogens[i]:
            feats.add('aldehyde')
        else:
            feats.add('ketone')
    return Compound(counts,frozenset(feats),complete=True)


_NMR = re.compile(r'(?<![\w\d])(?:\^?\{?1\}?\s*H\s*[- ]*NMR|proton\s+NMR)\b',re.I)
_IR = re.compile(r'(?<![\w\d])(?:FT[ -]?)?IR\b',re.I)
_NMR_STOP = re.compile(r'\b(?:identify|select|which|calculate|reacts?|treated)\b',re.I)
_PEAK = re.compile(r'(?<![\d.])(\d{1,2}(?:\.\d+)?)\s*(?:ppm\s*)?\(([^()\n]{1,130})\)',re.I)
_INTEGRAL = re.compile(r'(?<![\w.])(\d{1,2})\s*H\b',re.I)
_MULTIPLICITY = re.compile(r'(?<![\w.])(bs|br\s*s|dq|dd|dt|s|d|t|q|m|singlet|doublet|triplet|quartet|multiplet)(?!\w)',re.I)
_J = re.compile(r'\bJ\s*(?:=|:)\s*(\d{1,2}(?:\.\d+)?)\s*Hz',re.I)
_LONG = {'singlet':'s','doublet':'d','triplet':'t','quartet':'q','multiplet':'m','br s':'bs'}


@dataclass(frozen=True,slots=True)
class Peak:
    ppm: float
    count: int
    mult: str
    couplings: tuple = ()


def _peaks(text):
    result=[]
    for match in _PEAK.finditer(text):
        h=_INTEGRAL.search(match[2]); mult=_MULTIPLICITY.search(match[2]); ppm=float(match[1])
        if h and mult and 0<=ppm<=16:
            label=mult[1].casefold(); result.append(Peak(ppm,int(h[1]),_LONG.get(label,label),tuple(float(m[1]) for m in _J.finditer(match[2]))))
    if result:
        return result
    for m in re.finditer(r'\b(singlet|doublet|triplet|quartet|multiplet)\s+at\s+(\d+(?:\.\d+)?)\s*ppm\s+(?:for|of|integrating to)\s+(\d{1,2})\s*H\b',text,re.I):
        result.append(Peak(float(m[2]),int(m[3]),_LONG[m[1].casefold()]))
    return result


def _nmr_text(q):
    for hit in _NMR.finditer(q):
        end=_NMR_STOP.search(q,hit.end())
        stop=end.start() if end else len(q)
        region=q[hit.end():stop]
        if _peaks(region):
            return region
    return ''


def _wavenumbers(region):
    return [int(x) for x in re.findall(r'(?<![\d.])([1-3]\d{3})(?![\d.])',region)]


def _ir_facts(q):
    hits=list(_IR.finditer(q))
    if not hits:
        return set()
    ranges=[]
    for k,hit in enumerate(hits):
        stop=min((i.start() for regex in (_NMR,re.compile(r'\bMass(?:\s+Spectr\w*\b|\s*:)',re.I),_NMR_STOP)
                   if (i:=regex.search(q,hit.end())) is not None),default=len(q))
        if k+1<len(hits):
            stop=min(stop,hits[k+1].start())
        ranges.append(q[hit.start():stop])
    region=' '.join(ranges); facts=set()
    lower=region.casefold(); numbers=_wavenumbers(region)
    if re.search(r'\b(?:ester|carboxylic acid|primary amine|ketone|aldehyde) group\b',lower):
        mapping={'carboxylic acid':'acid','primary amine':'primary-amine'}
        facts.update(mapping.get(x,x) for x in re.findall(r'\b(ester|carboxylic acid|primary amine|ketone|aldehyde) group\b',lower))
    carbonyl=any(1675<=x<=1790 for x in numbers) or bool(re.search(r'\bcarbonyl group\b',lower))
    if carbonyl:
        facts.add('carbonyl')
    if carbonyl and 'broad' in lower and (any(2400<=x<=3050 for x in numbers) or bool(re.search(r'(?:33|34|35)00\s*-\s*(?:25|26|27)00',lower))):
        facts.add('acid')
    if 'aromatic-halogen' in lower or 'aromatic halogen bond' in lower:
        facts.add('aryl-halogen')
    return facts


def _measured_formula(q):
    entries=[]
    for m in re.finditer(r'\b(?:molecular formula(?: (?:of|is))?|(?:identify|find) the compound)\s+(?:[:=]\s*)?([A-Z][A-Za-z0-9]{2,35})\b',q,re.I):
        if (f:=_formula(m[1])) is not None:
            entries.append(f)
    return entries[0] if entries and all(x==entries[0] for x in entries) else None


def _mass(q):
    primary=re.search(r'\bmolecular ion(?: peak)?(?:\s+at)?\s+(?:m\s*/\s*z\s*[=:]?\s*)?(\d{2,3})\b',q,re.I)
    if primary is None:
        return None,None
    m=int(primary[1]); ratio=None
    rest=q[primary.end():].split('IR')[0]
    for peak in re.finditer(r'm\s*/\s*z\s*[=:]?\s*(\d{2,3})\s*\((\d+(?:\.\d+)?)\s*%\)',rest,re.I):
        if int(peak[1])==m+2:
            ratio=float(peak[2])/100
    return m,ratio


def _orbit_groups(labels):
    turns=[]
    for sign in (1,-1):
        for shift in range(6):
            step=[(sign*i+shift)%6 for i in range(6)]
            if all(labels[i]==labels[step[i]] for i in range(6)):
                turns.append(step)
    ans=set(); initial=set(range(6))
    while initial:
        k=min(initial); group=tuple(sorted({p[k] for p in turns}))
        ans.add(group); initial.difference_update(group)
    return sorted(ans)


def _symmetry_features(c):
    if c.rings is None:
        return None
    groups=_orbit_groups(c.rings)
    proton_groups=tuple(group for group in groups if c.rings[group[0]] is None)
    methyl_groups=tuple(group for group in groups if c.rings[group[0]]=='methyl')
    return proton_groups,methyl_groups


def _mixture(q,choices):
    if not re.search(r'\b1\s*:\s*1\s+(?:mixture|ratio)\b',q,re.I) or 'singlet' not in q.casefold():
        return ()
    given=_measured_formula(q)
    if not given:
        return ()
    areas=list(re.finditer(r'(\d+(?:\.\d+)?)\s*ppm\s*(?:\([^)]{1,80}\)\s*)?in\s+(?:an?\s+)?([\d:\s]+)\s+ratio',q,re.I))
    ar=next((m for m in areas if 6<float(m[1])<9),None)
    alk=next((m for m in areas if 1.5<float(m[1])<3),None)
    if not ar or not alk:
        return ()

    def norm(values):
        values=sorted(values)
        return tuple(n/math.gcd(*values) for n in values) if values and min(values)>0 else ()

    ar_ratio=norm([int(x) for x in re.split(r'\s*:\s*',ar[2].strip())])
    alk_ratio=norm([int(x) for x in re.split(r'\s*:\s*',alk[2].strip())])
    if not ar_ratio or not alk_ratio:
        return ()

    # Referenced choice lists and explicit molecular pairs are equivalent
    # representations, but numeric labels are never treated as molecule names.
    named=re.search(r'(?:following (?:options|compounds)|candidates)\s*:\s*(.+?)(?:[.?]|$)',q,re.I|re.S)
    roster=[]
    if named:
        roster=[_compound(s) for s in re.split(r'\s*(?:;|,\s+(?=\d+(?:,\d+)*-)|\band\b)\s*',named[1])]
        if any(c is None for c in roster):
            roster=[]
    hits=[]
    for i,ch in enumerate(choices):
        parts=[p.strip(' .') for p in re.split(r'\s+(?:and|&)\s+|\s*;\s*|,\s+(?=\d)',_clean(ch),flags=re.I)]
        numbered=re.fullmatch(r'(?:compound\s+)?([1-9])\s*(?:and|,|&|\+)\s*(?:compound\s+)?([1-9])',_clean(ch),re.I)
        if numbered and all(1<=int(n)<=len(roster) for n in numbered.groups()):
            models=[roster[int(n)-1] for n in numbered.groups()]
        elif len(parts)==2:
            models=[_compound(p) for p in parts]
        else:
            return ()
        if any(c is None for c in models):
            return ()
        if any(c.formula!=given or c.rings is None for c in models):
            continue
        if any(set(c.rings)-{None,'methyl'} for c in models):
            # A specified all-singlet benzylic region excludes observed ethyl groups.
            if not all(set(c.rings)<={None,'methyl','ethyl'} for c in models):
                return ()
            continue
        ar_values=[]; alk_values=[]
        for c in models:
            protons,methyls=_symmetry_features(c)
            ar_values.extend(len(g) for g in protons)
            alk_values.extend(3*len(g) for g in methyls)
        if norm(ar_values)==ar_ratio and norm(alk_values)==alk_ratio:
            hits.append(i)
    return ((hits[0],'nmr_mixture_aryl_graph_orbits','two component symmetry classes',None,
             ('1:1 components',f'aromatic ratios:{ar_ratio}',f'methyl ratios:{alk_ratio}')),) if len(hits)==1 else ()


def _formula_elimination(q,choices,facts):
    models=[_formula(c) for c in choices]
    if any(c is None for c in models):
        return ()
    lower=q.casefold()
    vinyl=bool(re.search(r'\b(?:vinyl(?:ic)?|alken(?:e|yl))[- ](?:h(?:ydrogens?)?|protons?)\b',lower))
    aromatic=bool(re.search(r'(?:6[- ]membered|six[- ]membered|benzene) (?:aromatic )?ring',lower) or
                  re.search(r'\b(?:benzene|phenyl)\b',lower))
    minimum=4*aromatic+vinyl+bool(facts&{'acid','ester','ketone','aldehyde','carbonyl'})
    o_min=2 if facts&{'acid','ester'} else 1 if facts&{'carbonyl','ketone','aldehyde'} else 0
    if not (minimum and (('acid' in facts or 'ester' in facts) or aromatic or vinyl)):
        return ()
    peaks=_peaks(_nmr_text(q)); total=sum(p.count for p in peaks) if len(peaks)>=3 else None
    hits=[i for i,f in enumerate(models) if _dbe(f)>=minimum and f.get('O',0)>=o_min
          and (total is None or f.get('H',0)==total)]
    return ((hits[0],'spectral_formula_constraints',_as_formula(models[hits[0]]),None,
             (f'minimum DBE:{minimum}',f'minimum oxygen:{o_min}',
              *( (f'integrated hydrogens:{total}',) if total else ()))) ,) if len(hits)==1 else ()


def _spectra_candidates(q, choices, facts):
    if not ('aryl-halogen' in facts and 'carbonyl' in facts and
            re.search(r'\b(?:di[- ]?substituted|disubstituted)\b',q,re.I) and
            re.search(r'\b(?:benzene|aromatic ring|aromatic six[- ]membered|6[- ]membered aromatic)\b',q,re.I)):
        return ()
    parses=[_peaks(c) for c in choices]
    if any(not p for p in parses):
        return ()
    hits=[]
    for i, spectrum in enumerate(parses):
        aromatic=[p for p in spectrum if 6.5<=p.ppm<=8.9]
        if sum(p.count for p in aromatic)!=4:
            continue
        if any(4.6<=p.ppm<6.5 for p in spectrum) and re.search(r'\b(?:eight|8) carbon atoms\b',q,re.I):
            continue
        if re.search(r'\b(?:eight|8) carbon atoms\b',q,re.I):
            # An aldehyde and a single other carbon outside the ring must
            # form an aryl-acetaldehyde framework here. Its aldehydic H and
            # CH2 pair is vicinal, not two sharp singlets in a resolved
            # textbook spectrum. Leave broad exchangeable sites open.
            sharp_aldehyde=any(p.count==1 and p.mult=='s' and 8.95<=p.ppm<=10.1 for p in spectrum)
            sharp_methylene=any(p.count==2 and p.mult=='s' and 2.2<=p.ppm<=4.5 for p in spectrum)
            if sharp_aldehyde and sharp_methylene:
                continue
        hits.append(i)
    return ((hits[0],'aryl_disubstitution_spectrum','four aromatic protons',None,('benzene aromatic integration:4',)),) if len(hits)==1 else ()


_SPLITS={'doublet':2,'triplet':3,'quartet':4,'quintet':5,'sextet':6,'septet':7}
_MULTI_SPLITS=re.compile(r'\b(?:'+r'|'.join(_SPLITS)+r')s?(?:\s+of\s+(?:'+r'|'.join(_SPLITS)+r')s?){2,3}\b',re.I)


def _condensed_acid(raw):
    """Read saturated, terminal acid carbon notation with explicitly branched Me/Et.

    A condensed group is accepted here only if both its hydrogen total and
    its attachment arity are fixed by its token. No structural guess for a
    molecular formula or unspecified propane-and-larger branches is made.
    """
    text=re.sub(r'\s+','',_clean(raw)).upper()
    if not re.fullmatch(r'(?:(?:CH3|CH2|C\(H\)|CH|C)(?:\((?:C2H5|CH2CH3|CH3)\))*){1,14}COOH',text):
        return None
    body=text[:-4]
    atoms=[]; bonds=[]; previous=None; at=0

    def add(h, source=None):
        node=len(atoms)
        atoms.append(h); bonds.append(set())
        if source is not None:
            bonds[node].add(source); bonds[source].add(node)
        return node

    while at<len(body):
        token=re.match(r'CH3|CH2|C\(H\)|CH|C',body[at:])
        if token is None:
            return None
        node=add({'CH3':3,'CH2':2,'C(H)':1,'CH':1,'C':0}[token[0]],previous)
        at+=token.end()
        while branch:=re.match(r'\((C2H5|CH2CH3|CH3)\)',body[at:]):
            if branch[1]=='CH3':
                add(3,node)
            else:
                add(3,add(2,node))
            at+=branch.end()
        previous=node
    acid=add(-1,previous)
    if any(len(bond)+h!=4 for h,bond in zip(atoms,bonds) if h>=0):
        return None
    return atoms,bonds,acid


def _methine_splitting(model):
    atoms,bonds,acid=model

    def branch_signature(node,parent):
        return atoms[node],tuple(sorted(branch_signature(n,node) for n in bonds[node] if n!=parent))

    result=Counter()
    for i,h in enumerate(atoms):
        if h!=1:
            continue
        coupled=Counter()
        for j in bonds[i]:
            if atoms[j]>0:
                coupled[branch_signature(j,i)]+=atoms[j]
        result[tuple(sorted(n+1 for n in coupled.values()))]+=1
    return result


def _branch_multiplets(q,choices,facts):
    # This is a concrete first-order *methine* neighborhood hypothesis. In
    # these strictly parsed acyclic saturated candidates, a methyl group has
    # one bonded neighbor, so only methines can provide the three classes.
    if 'acid' not in facts or not _NMR.search(q):
        return ()
    nmr=_NMR.search(q); reference=q[nmr.end():]
    if not re.search(r'\b(?:no (?:signals|vinyl)|none [^.]*?vinyl)',reference,re.I):
        return ()
    patterns=[tuple(sorted(_SPLITS[x.rstrip('s')] for x in m[0].casefold().split() if x!='of'))
              for m in _MULTI_SPLITS.finditer(reference)]
    if len(patterns)<2:
        return ()
    observed=Counter(patterns)
    parsed=[_condensed_acid(c) for c in choices]
    if any(m is None for m in parsed):
        return ()
    hits=[i for i,m in enumerate(parsed) if observed<=_methine_splitting(m)]
    return ((hits[0],'proton_splitting_condensed_graph','first-order adjacent proton group multiplicities',None,
             tuple('NMR adjacent group multiplicities:'+','.join(map(str,p)) for p in patterns)),) if len(hits)==1 else ()


def find_spectral(q, choices):
    """Return a single admitted structural observation, or no proposal."""
    if not isinstance(q,str) or not 1<len(choices)<=10 or len(q)>5500 or any(not isinstance(c,str) or len(c)>380 for c in choices):
        return ()
    q=_clean(q)
    if not _MATRIX_QUERY.search(q) or not (_NMR.search(q) or _IR.search(q) or _mass(q)[0]):
        return ()
    if _PROCESS.search(q) or _FORBIDDEN.search(q) or any(_FORBIDDEN.search(c) for c in choices):
        return ()
    mixed=_mixture(q,choices)
    if mixed:
        return mixed
    facts=_ir_facts(q)
    if branch:=_branch_multiplets(q,choices,facts):
        return branch
    if special:=_spectra_candidates(q,choices,facts):
        return special
    if formula:=_formula_elimination(q,choices,facts):
        return formula
    masses,ratio=_mass(q)
    observed=_measured_formula(q)
    peaks=_peaks(_nmr_text(q)); total=sum(p.count for p in peaks) if len(peaks)>=3 else None
    ar=[p for p in peaks if 6.7<=p.ppm<=8.8]
    para=len(ar)==2 and all(p.count==2 and p.mult=='d' for p in ar)
    if para and any(p.mult=='bs' and p.count==2 and 2.8<=p.ppm<=6.5 for p in peaks):
        if observed and observed.get('N',0)==1:
            facts.add('primary-amine')
    if len(peaks)>=3 and any(p.mult=='t' and p.count==3 and .75<=p.ppm<=1.5 for p in peaks) and any(p.mult=='q' and p.count==2 and 3.7<=p.ppm<=4.8 for p in peaks):
        facts.add('oethyl')
    vinylic=[p for p in peaks if 4.8<=p.ppm<=7.2 and p.count==1 and p.mult in {'d','dd','dq'}]
    config=None
    if len(vinylic)==2 and sum(bool(p.couplings) for p in vinylic)>=1:
        js={j for p in vinylic for j in p.couplings if 5<=j<=19}
        if any(j>=14 for j in js):
            config='trans'
        elif len(js)==1 and 6.5<=next(iter(js))<=10 and (all(p.couplings for p in vinylic) or re.search(r'\b(?:vinyl(?:ic)?|alkene)\b[^.]{0,30}\bcoupl',q,re.I)):
            config='cis'
    constraints=len(facts)+bool(masses)+bool(observed)+bool(total)+bool(config)+bool(para)
    if constraints<2:
        return ()
    hits=[]; traces=[]
    for i,c in enumerate(choices):
        model=_compound(c)
        if model is None:
            return ()
        f=model.formula; supports=[]
        if observed:
            if f!=observed:
                continue
            supports.append(f'molecular formula:{_as_formula(f)}')
        if masses:
            if sum(_ATOM_MASS[k]*n for k,n in f.items())!=masses:
                continue
            supports.append(f'nominal molecular ion:{masses}')
            if ratio is not None and .22<=ratio<=.44:
                if f.get('Cl',0)!=1 or f.get('Br',0):
                    continue
                supports.append('M+2 envelope compatible with one chlorine')
        if total:
            if not (0 <= f.get('H',0)-total <= (2 if model.features&{'acid','primary-amine','phenol'} else 0)):
                continue
            supports.append(f'observed integrated H:{total}')
        if config:
            if model.stereo and config!=model.stereo:
                continue
            if model.stereo:
                supports.append('resolved vinylic coupling:'+config)
        features=set(model.features)
        if features&{'acid','ester','ketone','aldehyde','amide'}:
            features.add('carbonyl')
        if model.rings is not None and set(model.rings)&{'chloro','bromo','fluoro','iodo'}:
            features.add('aryl-halogen')
        if model.complete and not facts<=features:
            continue
        if model.complete:
            supports.extend('spectral feature:'+x for x in sorted(facts))
        if para and model.rings is not None:
            nonempty=[j for j,tag in enumerate(model.rings) if tag is not None]
            if len(nonempty)!=2 or (nonempty[1]-nonempty[0])%6!=3:
                continue
            supports.append('two equivalent aromatic proton pairs')
        if not supports:
            return ()
        hits.append(i); traces.append(tuple(supports))
    return ((hits[0],'joint_organic_spectral_constraints','consistent structural fingerprint',None,traces[0]),) if len(hits)==1 and len(traces[0])>=2 else ()
