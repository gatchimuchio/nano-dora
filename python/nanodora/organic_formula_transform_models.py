# SPDX-License-Identifier: Apache-2.0
"""Molecular formula and functional-group conservation for ideal transforms.

The input explicitly identifies functional sites and the stipulated net
transformation. No reagent, reaction conditions, yield, selectivity or
preparative procedure is invented or optimized.
"""
from fractions import Fraction
import re
from .quantum_linear import _single
from .finite_science_units import Value,match
from .quantity_laws import _DIMLESS

_EL=('C','H','N','O','F','Cl','Br','I')
_SUB=str.maketrans('₀₁₂₃₄₅₆₇₈₉','0123456789')
_FORM=r'([A-Z][A-Za-z0-9₀₁₂₃₄₅₆₇₈₉]{1,80})'


def _formula(s):
    s=s.translate(_SUB).strip();pos=0;out={}
    for m in re.finditer(r'(Cl|Br|[CHNOFI])(\d*)',s):
        if m.start()!=pos or m[1] in out:return None
        n=int(m[2] or 1);pos=m.end()
        if not 1<=n<=600:return None
        out[m[1]]=n
    if pos!=len(s) or not out.get('C'):return None
    return {k:out.get(k,0) for k in _EL}


def _dbe(a):
    return Fraction(2+2*a['C']+a['N']-a['H']-sum(a[x] for x in ('F','Cl','Br','I')),2)


def _valid(a):
    return min(a.values())>=0 and a['C']>0 and _dbe(a)>=0 and _dbe(a).denominator==1


def _string(a):return ''.join(k+(str(v) if v!=1 else '') for k,v in a.items() if v)


def _number(cs,value,law,trace):
    return match(Value(law,float(value),_DIMLESS,'1',tuple(trace)),cs)


def _formula_choice(cs,value,law,trace):
    hits=[i for i,c in enumerate(cs) if _formula(c)==value]
    return _single(hits,law,_string(value),trace)


def _unsaturation(q,cs):
    p=re.fullmatch(rf'(?:(?:a|an|the) (?:neutral )?(?:closed.shell )?(?:organic )?(?:compound|molecule) (?:has|with) (?:the )?molecular formula|for (?:a|an|the) (?:neutral )?(?:closed.shell )?(?:organic )?(?:compound|molecule) (?:of|with) (?:the )?(?:molecular )?formula)\s+{_FORM}[.;,]\s*(?:calculate|determine|find|what is) (?:its|the) (?:degree of unsaturation|index of hydrogen deficiency|double bond equivalents|DBE)',q,re.I)
    if not p:return ()
    a=_formula(p[1]);
    if not a or not _valid(a):return ()
    d=_dbe(a)
    return _number(cs,d,'closed_shell_formula_unsaturation',(f'element counts={a}','DBE=(2C+2+N-H-X)/2 for neutral conventional-valence CHNO/halogen molecules; O does not enter',f'DBE={d}'))


# Each explicitly stipulated independent net conversion contributes an atom
# difference. Preconditions count required oxygens and unsaturation changes.
_TRANSFORMS={
 'secondary alcohol to ketone':({'H':-2},1,0,1),
 'primary alcohol to aldehyde':({'H':-2},1,0,1),
 'primary alcohol to carboxylic acid':({'H':-2,'O':1},1,0,1),
 'aldehyde to primary alcohol':({'H':2},1,1,-1),
 'ketone to secondary alcohol':({'H':2},1,1,-1),
 'aldehyde to carboxylic acid':({'O':1},1,1,0),
 'alcohol to alkene by dehydration':({'H':-2,'O':-1},1,0,1),
 'alkene to alcohol by hydration':({'H':2,'O':1},0,1,-1),
 'carbon-carbon double bond to single bond':({'H':2},0,1,-1),
 'carbon-carbon triple bond to single bond':({'H':4},0,2,-2),
 'carbon-carbon triple bond to double bond':({'H':2},0,2,-1),
 'intramolecular esterification':({'H':-2,'O':-1},3,1,1),
 'intramolecular ester hydrolysis':({'H':2,'O':1},2,2,-1),
}

def _transforms(q,cs):
    p=re.fullmatch(rf'(?:a|an|the) (?:neutral )?(?:closed.shell )?(?:organic )?(?:compound|molecule) (?:has|with) (?:the )?molecular formula\s+{_FORM}[.;]\s*(?:it undergoes|assume|assume it undergoes) (?:the following )?(?:ideal )?(?:independent )?(?:net )?conversions?\s*:?\s*(.+?)\s*[.;]\s*no other (?:changes|transformations|reactions) (?:occur|occurs)[.;]\s*(?:calculate|determine|find|what is) (?:its|the) (?:final |product )?(molecular formula|degree of unsaturation|index of hydrogen deficiency|double bond equivalents|DBE)',q,re.I)
    if not p:return ()
    a=_formula(p[1]);
    if not a or not _valid(a):return ()
    initial=dict(a);o_min=0;d_min=0;d_change=0;steps=[]
    for field in re.split(r'\s*;\s*|\s*,\s*',p[2]):
        m=re.fullmatch(r'(\d+)\s*(?:x|×|times)?\s*(.+)',field,re.I)
        if not m:return ()
        n=int(m[1]);kind=m[2].casefold().strip()
        if not 1<=n<=100 or kind not in _TRANSFORMS:return ()
        delta,o,d,dd=_TRANSFORMS[kind];o_min+=n*o;d_min+=n*d;d_change+=n*dd
        for e,v in delta.items():a[e]+=n*v
        steps.append((n,kind,delta))
        if len(steps)>16:return ()
    if initial['O']<o_min or _dbe(initial)<d_min or not _valid(a) or _dbe(a)!=_dbe(initial)+d_change:return ()
    t=(f'initial element counts={initial}; stipulated independent conversions={steps}',f'final counts={a}; DBE {_dbe(initial)} -> {_dbe(a)}','per-site net composition changes summed; nonnegative counts and DBE verified')
    if p[3].casefold()=='molecular formula':return _formula_choice(cs,a,'explicit_organic_formula_transform',t)
    return _number(cs,_dbe(a),'explicit_organic_transform_unsaturation',t)


def _carbon_oxidation(q,cs):
    p=re.fullmatch(r'(?:a|an|the) (?:neutral )?carbon atom (?:in (?:a|an|the) organic molecule )?(?:has|forms) (?:the following )?(?:bonds|bond orders)\s*:\s*(.+?)[.;]\s*(?:calculate|determine|find|what is) (?:the|its) (?:formal )?oxidation (?:number|state)',q,re.I)
    if not p:return ()
    # All common bonding partners in the explicit registry have known
    # electronegativity relation to carbon. C-C contributes zero.
    sign={'H':-1,'B':-1,'Si':-1,'C':0,'N':1,'O':1,'F':1,'Cl':1,'Br':1,'I':1}
    total=0;order=0;terms=[]
    for field in re.split(r'\s*,\s*|\s*;\s*',p[1]):
        m=re.fullmatch(r'(\d+)\s+(single|double|triple) bonds? to (H|B|Si|C|N|O|F|Cl|Br|I)',field,re.I)
        if not m:return ()
        n=int(m[1]);partner=next((x for x in sign if x.casefold()==m[3].casefold()),None);b={'single':1,'double':2,'triple':3}[m[2].lower()]
        if not 1<=n<=4:return ()
        order+=n*b;total+=n*b*sign[partner];terms.append((n,b,partner))
    if order!=4:return ()
    return _number(cs,total,'neutral_carbon_local_oxidation_number',(f'complete carbon bond order sum=4; partner bond terms={terms}','bonds assigned to more electronegative atom; C-C shared equally',f'carbon oxidation number={total}'))


def _alcohol_class(q,cs):
    p=re.fullmatch(r'(?:a|an|the) (primary|secondary|tertiary) (?:aliphatic )?alcohol (?:undergoes|is subjected to) (?:an? )?(mild|complete) oxidation (?:without carbon-carbon bond cleavage|without cleavage of carbon-carbon bonds)[.;]\s*(?:which functional (?:group|class) (?:is produced|forms|is expected)|what (?:functional (?:group|class)|product class) (?:is produced|forms|is expected)|what is the expected product class)',q,re.I)
    if not p:return ()
    typ,mode=map(str.casefold,p.groups())
    if typ=='secondary':ans='ketone';aliases={'ketone','a ketone','ketone group'}
    elif typ=='primary' and mode=='mild':ans='aldehyde';aliases={'aldehyde','an aldehyde','aldehyde group'}
    elif typ=='primary' and mode=='complete':ans='carboxylic acid';aliases={'carboxylic acid','a carboxylic acid','carboxyl group'}
    else:ans='no ordinary carbonyl-forming oxidation';aliases={'no reaction','no oxidation','no ordinary carbonyl-forming oxidation','no carbonyl product'}
    return _single([i for i,c in enumerate(cs) if c.strip().rstrip('.').casefold() in aliases],'ideal_alcohol_oxidation_class',ans,(f'explicit initial class={typ}; stipulated {mode} oxidation; carbon skeleton retained','primary can give aldehyde/acid; secondary gives ketone; tertiary lacks H on hydroxyl-bearing carbon for ordinary oxidation'))


def find_organic_formula_transform_models(question,choices):
    if not isinstance(question,str) or not 2<=len(choices)<=26 or len(question)>2500:return ()
    q=' '.join(question.strip().rstrip('?.').split());out=[]
    for f in (_unsaturation,_transforms,_carbon_oxidation,_alcohol_class):
        try:out.extend(f(q,choices))
        except (ArithmeticError,ValueError,TypeError):pass
    return tuple(out) if len(out)==1 else ()
