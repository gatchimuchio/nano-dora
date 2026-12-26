# SPDX-License-Identifier: Apache-2.0
"""Qualitative equilibrium changes from stoichiometry and reaction quotient.

All state, thermal and volume conditions are read before deriving a sign.
No assumed chemical identity, reaction yield or practical synthesis advice.
"""
import re
from .quantum_linear import _single


def _clean(s):return ' '.join(s.strip().rstrip('?.').replace('⇌','<=>').replace('↔','<=>').replace('⇄','<=>').split())


def _pick(cs,kind,law,trace):
    aliases={
      'products':{'toward products','towards products','toward the products','towards the products','to the right','right','shifts right','shifts to the right','forward','forward reaction','the forward reaction is favored','toward product formation','more products'},
      'reactants':{'toward reactants','towards reactants','toward the reactants','towards the reactants','to the left','left','shifts left','shifts to the left','reverse','reverse reaction','the reverse reaction is favored','toward reactant formation','more reactants'},
      'none':{'no shift','no change','unchanged','does not shift','equilibrium does not shift','no net shift','neither direction','remains unchanged'},
      'increase':{'increases','increase','higher','gets larger','rises'},
      'decrease':{'decreases','decrease','lower','gets smaller','falls'},
    }[kind]
    hits=[i for i,c in enumerate(cs) if _clean(c).lower() in aliases]
    return _single(hits,law,kind,trace)


def _parse_side(s):
    out={}
    for raw in re.split(r'\s*\+\s*',s):
        m=re.fullmatch(r'\s*(\d+)?\s*([A-Z][A-Za-z0-9()\[\]]{0,48})\s*\((g|s|l|aq)\)\s*',raw)
        if not m:return None
        n=int(m[1] or 1);key=(m[2],m[3]);
        if not 1<=n<=100 or key in out:return None
        out[key]=n
    return out if 1<=len(out)<=12 else None


def _equilibrium(q,choices):
    # Natural sentence structure, but equation and perturbation are strict.
    p=re.fullmatch(r'(?:consider |for )?(?:the |an? )?(?:ideal |ideal-gas )?(?:chemical |gas-phase |gaseous |heterogeneous )?equilibrium\s*:?\s*(.+?)\s*<=>\s*(.+?)\s*[.;]\s*(.+)',q,re.I)
    if not p:return ()
    left,right,ask=p.groups();l=_parse_side(left);r=_parse_side(right)
    if not l or not r or l.keys()&r.keys():return ()
    # For compression/expansion, all non-gaseous species must be pure
    # condensed phases; aqueous concentration also depends on liquid volume.
    delta=sum(n for (x,state),n in r.items() if state=='g')-sum(n for (x,state),n in l.items() if state=='g')
    trace=(f'reactants={tuple(l.items())}; products={tuple(r.items())}; delta gaseous stoichiometric count={delta}',)
    a=ask.lower()
    # Construct a literal perturbation phrase and a direction target; no
    # stray phrases or additional interventions are accepted.
    m=re.fullmatch(r'(?:at constant temperature, )?(?:(?:in which direction (?:will|does) the equilibrium shift|which direction (?:will|does) the equilibrium shift|what happens to the equilibrium) (?:if|when) (.+)|(?:if|when) (.+?), (?:in which direction (?:will|does) the equilibrium shift|which direction (?:will|does) the equilibrium shift|what happens to the equilibrium))',a)
    if not m:return ()
    op=(m[1] or m[2]).strip();constant='at constant temperature' in a or 'at constant temperature' in op
    op=re.sub(r'\s+at constant temperature$','',op)
    if op in ('a catalyst is added','a catalyst is introduced'):
        if not constant:return ()
        return _pick(choices,'none','equilibrium_catalyst_invariance',trace+('catalyst changes forward and reverse kinetics, not equilibrium constant',))
    if not constant:return ()
    compress={'the volume is decreased','the volume decreases','the volume is reduced','the volume is compressed','the container is compressed','the pressure is increased by compression','the pressure is increased by reducing volume'}
    expand={'the volume is increased','the volume increases','the volume is expanded','the container is expanded','the pressure is decreased by expansion','the pressure is decreased by increasing volume'}
    if op in compress|expand:
        if not any(state=='g' for _,state in l.keys()|r.keys()) or any(state=='aq' for _,state in l.keys()|r.keys()):return ()
        # Q' / Q = (V/V')^delta. Q'>K shifts left; Q'<K shifts right.
        direction=delta*(1 if op in compress else -1)
        k='reactants' if direction>0 else ('products' if direction<0 else 'none')
        return _pick(choices,k,'equilibrium_gas_volume_quotient_sign',trace+(f'perturbation={op}; fixed T; sign(log(Qnew/K))={direction}',))
    if op in ('an inert gas is added at constant volume','an inert gas is introduced at constant volume','an inert gas is added at constant pressure','an inert gas is introduced at constant pressure'):
        if any(state=='aq' for _,state in l.keys()|r.keys()) or not any(state=='g' for _,state in l.keys()|r.keys()):return ()
        if op.endswith('constant volume'):k='none'
        else:k='products' if delta>0 else ('reactants' if delta<0 else 'none')
        return _pick(choices,k,'equilibrium_inert_gas_constraint',trace+(f'fixed T: {op}; reactive partial pressures unchanged at fixed volume, reduced at fixed pressure',))
    # Partial pressure/concentration perturbations are explicit and local:
    # at constant T and volume, increasing one activity changes Q sign from
    # its stoichiometric coefficient. No assumptions on coupled manipulations.
    m=re.fullmatch(r'(?:the )?(partial pressure|concentration) of ([a-z0-9()\[\]]+) (?:is )?(increased|decreased|raised|lowered) (?:at constant volume|while all other activities remain fixed)',op)
    if m:
        prop,species,change=m.groups()
        # Formula case is semantically significant (CO is not Co).
        exact=re.findall(r'(?i:partial pressure|concentration) (?i:of) ([A-Za-z0-9()\[\]]+)',ask)
        if len(exact)!=1:return ()
        candidates=[key for key in l.keys()|r.keys() if key[0]==exact[0] and key[1]==('g' if prop=='partial pressure' else 'aq')]
        if len(candidates)!=1:return ()
        key=candidates[0];nu=r.get(key,0)-l.get(key,0);direction=nu*(1 if change in ('increased','raised') else -1)
        k='products' if direction<0 else ('reactants' if direction>0 else 'none')
        return _pick(choices,k,'equilibrium_activity_quotient_sign',trace+(f'activity={key}; signed coefficient={nu}; perturbation={change}; proportional Q change',))
    return ()


def _thermal(q,choices):
    p=re.fullmatch(r'(?:for|in|consider) (?:an? |the )?(endothermic|exothermic) (?:reversible )?(?:reaction|equilibrium)(?: at equilibrium)?(?: in the forward direction)?[,.;] (?:what happens to (?:the )?equilibrium constant (?:if|when) (?:the )?temperature (increases|decreases|is increased|is decreased)|(?:in which direction|which direction) (?:will|does) the equilibrium shift (?:if|when) (?:the )?temperature (increases|decreases|is increased|is decreased) (?:at fixed volume|while the reaction quotient initially remains unchanged))',q,re.I)
    if not p:return ()
    h,t1,t2=p.groups();sign=(1 if h.lower()=='endothermic' else -1)*(1 if 'increas' in (t1 or t2).lower() else -1)
    # At fixed volume Q for gases varies with T, so a shift does not follow
    # sign(delta H) alone. Require explicitly unchanged initial quotient.
    if t2 and not q.lower().endswith('while the reaction quotient initially remains unchanged'):return ()
    k=('increase' if sign>0 else 'decrease') if t1 else ('products' if sign>0 else 'reactants')
    return _pick(choices,k,'vanthoff_equilibrium_temperature_sign',(f'forward reaction is {h}; temperature perturbation={t1 or t2}','d ln K/dT = delta H/(R*T^2); local sign, assuming stated enthalpy sign in temperature interval'))


def find_qualitative_equilibrium_models(question,choices):
    if not isinstance(question,str) or len(question)>2000 or not 2<=len(choices)<=26:return ()
    q=_clean(question)
    out=[]
    for f in (_equilibrium,_thermal):out.extend(f(q,choices))
    return tuple(out) if len(out)==1 else ()
