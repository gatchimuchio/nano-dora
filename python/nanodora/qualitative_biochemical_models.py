# SPDX-License-Identifier: Apache-2.0
"""Scope-bound qualitative enzyme, binding, and membrane mechanisms.

These are parameter-level textbook relations. Each request is read as a
whole; unsupplied side conditions or ambiguous direction cause abstention.
"""
import re
from .quantum_linear import _single


def _text(s):
    return ' '.join(s.strip().rstrip('?.').lower().replace('−','-').replace('–','-').split())


def _select(choices,aliases,law,value,trace):
    hits=[i for i,c in enumerate(choices) if _text(c) in aliases]
    return _single(hits,law,value,trace)


_TYPES={
 'competitive':{'competitive','competitive inhibition','a competitive inhibitor'},
 'uncompetitive':{'uncompetitive','uncompetitive inhibition','an uncompetitive inhibitor'},
 'noncompetitive':{'noncompetitive','non-competitive','pure noncompetitive inhibition','pure non-competitive inhibition','noncompetitive inhibition','non-competitive inhibition'},
 'mixed':{'mixed','mixed inhibition','mixed-type inhibition','a mixed inhibitor'},
}
# Apparent Michaelis-Menten parameters, relative to uninhibited control.
_PARAMS={'competitive':('increases','unchanged'), 'uncompetitive':('decreases','decreases'), 'noncompetitive':('unchanged','decreases')}
_DIR={
 'increases':{'increases','increased','higher','rises','goes up'},
 'decreases':{'decreases','decreased','lower','falls','goes down'},
 'unchanged':{'unchanged','remains unchanged','does not change','stays the same','no change','is unchanged'},
}
_K=r'(?:apparent )?(?:k_?m|michaelis constant)'
_V=r'(?:apparent )?(?:v_?max|maximum (?:rate|velocity))'
_D=r'(increases|decreases|is unchanged|remains unchanged|does not change|stays the same)'


def _direction(s):
    return 'unchanged' if 'unchanged' in s or s in ('does not change','stays the same') else s


def _enzyme(q,choices):
    # Forward effect of a named ideal model. "Mixed" does not identify Km.
    m=re.fullmatch(rf'(?:in (?:ideal |classical )?michaelis[- ]menten kinetics, )?what happens to (?:the )?({_K}|{_V}) (?:in|with|under) (?:pure )?(competitive|uncompetitive|non[- ]?competitive|mixed(?:-type)?) inhibition(?: relative to the uninhibited enzyme)?',q)
    if m:
        param,typ=m.groups();typ=typ.replace('-','').replace(' ','')
        if typ=='mixedtype':typ='mixed'
        is_k=bool(re.fullmatch(_K,param))
        if typ=='mixed':
            if is_k:return _select(choices,{'may increase or decrease','can increase or decrease','depends on relative affinities','cannot be uniquely predicted'},'mixed_inhibition_km_direction','depends on alpha/alpha prime',('apparent Km=alpha/alpha_prime * Km; either sign possible',))
            d='decreases'
        else:d=_PARAMS[typ][0 if is_k else 1]
        return _select(choices,_DIR[d],f'ideal_{typ}_inhibition_parameter_direction',d,('v=Vmax*S/(alpha*Km+alpha_prime*S)','apparent Km=alpha/alpha_prime*Km; apparent Vmax=Vmax/alpha_prime',f'type={typ}, parameter={param}'))
    # Reverse inference. Equal *fractional* reductions are necessary for
    # uncompetitive, and unequal reductions support mixed rather than
    # uncompetitive. Without equality, both decrease is underdetermined.
    p=re.fullmatch(rf'(?:an? |the )?(?:enzyme|michaelis[- ]menten enzyme)(?: is studied| is measured)? (?:with|in the presence of) an? (?:reversible )?inhibitor\. (?:the )?{_K} {_D} (?:and|while) (?:the )?{_V} {_D}(?: (by the same factor|by equal factors|by different factors|by unequal factors))?\. (?:what type of inhibition is this|which (?:type of )?inhibition (?:is consistent with this|is indicated|best explains this))',q)
    if not p:return ()
    k,v,eq=p.groups();k=_direction(k);v=_direction(v)
    if v=='unchanged' and k=='increases' and eq is None:typ='competitive'
    elif v=='decreases' and k=='unchanged' and eq is None:typ='noncompetitive'
    elif v=='decreases' and k=='increases' and eq is None:typ='mixed'
    elif v=='decreases' and k=='decreases' and eq in ('by the same factor','by equal factors'):typ='uncompetitive'
    elif v=='decreases' and k=='decreases' and eq in ('by different factors','by unequal factors'):typ='mixed'
    else:return ()
    return _select(choices,_TYPES[typ],'ideal_inhibition_classification',typ,(f'apparent Km {k}; apparent Vmax {v}; ratio observation={eq}','classification under ideal reversible single-inhibitor Michaelis-Menten model'))


def _binding(q,choices):
    p=re.fullmatch(r'(?:for|in) (?:an? )?(?:simple|single-site|one-site|1:1) (?:noncooperative )?(?:ligand[- ](?:receptor|protein) |receptor[- ]ligand )?binding equilibrium, (?:if|when) (?:the )?(free ligand concentration|dissociation constant|association constant) (increases|decreases)(?: while (?:all )?other (?:parameters|variables) remain constant| at constant (?:free ligand concentration|dissociation constant|association constant)),? what happens to (?:the )?(?:fractional occupancy|fraction of occupied sites|fraction of bound receptors)',q)
    if not p:return ()
    role,d=p.groups();out=d
    if role=='dissociation constant':out='decreases' if d=='increases' else 'increases'
    # If explicit constant is given, check it is not the perturbed quantity.
    if f'at constant {role}' in q:return ()
    if role in ('dissociation constant','association constant') and ('at constant dissociation constant' in q or 'at constant association constant' in q):return ()
    return _select(choices,_DIR[out],'one_site_binding_occupancy_monotonicity',out,('theta=L/(Kd+L)=Ka*L/(1+Ka*L)',f'perturbation={role} {d}; other quantity fixed; monotonic result={out}'))


def _membrane(q,choices):
    p=re.fullmatch(r'(?:two |a pair of )?compartments? (?:a and b )?(?:are|is) separated by a membrane (?:that is|which is) permeable only to water\. (?:the )?(?:concentration of nonpermeating solute|nonpermeating solute concentration|effective osmolarity) is (higher|lower|the same) in (?:compartment )?([ab]) (?:than|as) in (?:compartment )?([ab])\. (?:at equal hydrostatic pressures, )?(?:what is the (?:initial )?(?:net )?direction of water (?:movement|flow)|where does water (?:initially )?flow)',q)
    if not p:return ()
    d,a,b=p.groups()
    if a==b or 'at equal hydrostatic pressures' not in q:return ()
    if d=='the same':aliases={'no net water movement','no net movement','no net flow','neither direction'};ans='no net flow'
    else:
        source,target=(b,a) if d=='higher' else (a,b);ans=f'{source} to {target}'
        aliases={f'from {source} to {target}',f'{source} to {target}',f'from compartment {source} to compartment {target}',f'compartment {source} to compartment {target}'}
    return _select(choices,aliases,'osmotic_initial_water_flux',ans,('only water permeates; equal initial hydrostatic pressures','water moves toward higher nonpermeating osmolarity; equal osmolarity yields no net flow'))


def find_qualitative_biochemical_models(question,choices):
    if not isinstance(question,str) or len(question)>1500 or not 2<=len(choices)<=26:return ()
    q=_text(question)
    if re.search(r'\b(?:except|unless|not (?:true|correct)|least likely|irreversible|allosteric|cooperative(?:ly)?)\b',q) and 'noncooperative' not in q:return ()
    out=[]
    for f in (_enzyme,_binding,_membrane):out.extend(f(q,choices))
    return tuple(out) if len(out)==1 else ()
