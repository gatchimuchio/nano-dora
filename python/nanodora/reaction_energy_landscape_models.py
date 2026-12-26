# SPDX-License-Identifier: Apache-2.0
"""Interpret abstract reaction-coordinate energy levels and activation barriers."""
import re
from .bulk_observation_support import sections,result,request_unit,reader
from .finite_science_units import quantity
from .chemical_model_input import MOL_ENERGY
from .quantity_laws import _DIMLESS
from .quantum_linear import _single


def _landscape(q):
    p=sections(q,('abstract multistep reaction energy diagram','multistep reaction coordinate model','reaction energy landscape'),
               ('state free energies','transition state free energies'))
    if not p:return None
    f,ask=p
    def values(raw):
        vals=[quantity(x,MOL_ENERGY) for x in raw.strip('[]').split(',')]
        return tuple(v[0] for v in vals) if vals and all(v is not None for v in vals) else None
    states,ts=values(f['state free energies']),values(f['transition state free energies'])
    if not states or not ts or not 1<=len(ts)<20 or len(states)!=len(ts)+1:return None
    if any(t<max(a,b) for a,t,b in zip(states,ts,states[1:])):return None
    forward=tuple(t-a for a,t in zip(states,ts));reverse=tuple(t-b for t,b in zip(ts,states[1:]));delta=tuple(b-a for a,b in zip(states,states[1:]))
    lab,u=request_unit(ask);lab=lab.casefold();dim=MOL_ENERGY;si='J/mol'
    tr=(f'free energies of states={states}; intervening transition states={ts} (J/mol)',
        f'local forward barriers={forward}; local reverse barriers={reverse}; state-to-state ΔG={delta}')
    if lab in ('net free energy change','overall free energy change'):v=states[-1]-states[0]
    elif lab in ('highest local forward activation barrier','largest forward activation free energy'):v=max(forward)
    elif lab in ('highest local reverse activation barrier','largest reverse activation free energy'):v=max(reverse)
    elif lab in ('number of steps','number of transition states','number of intermediates'):
        v=len(ts)-(lab=='number of intermediates');dim=_DIMLESS;si='1'
    else:
        m=re.fullmatch(r'(forward activation free energy|reverse activation free energy|free energy change) of step (\d+)',lab)
        if not m or not 1<=int(m[2])<=len(ts):return None
        v={'forward activation free energy':forward,'reverse activation free energy':reverse,'free energy change':delta}[m[1]][int(m[2])-1]
    return result('reaction_coordinate_'+lab.replace(' ','_'),v,dim,si,tr,u)


def _sign(q,cs):
    q=' '.join(q.strip().rstrip('?.').lower().split())
    p=re.fullmatch(r'(?:two|the) (?:pathways|reaction pathways) (?:a and b )?connect the same (?:reactants and products|initial and final states) at the same temperature\. (?:pathway )?([ab]) has (?:a )?(higher|lower) (?:activation free energy|activation barrier) than (?:pathway )?([ab])\. (?:which pathway has the larger equilibrium constant|how do their equilibrium constants compare|what is the relation between their equilibrium constants)',q)
    if not p or p[1]==p[3]:return ()
    aliases={'equal','the same','identical','both are equal','neither; they are equal','neither, they are equal'}
    return _single([i for i,c in enumerate(cs) if c.strip().rstrip('.').casefold() in aliases],
                   'reaction_path_independence_of_equilibrium','equal',('same initial/final states and temperature; equilibrium constant depends only on standard reaction free energy, not barrier height',))


def find_reaction_energy_landscape_models(question,choices):
    if not isinstance(question,str) or len(question)>3500:return ()
    a=reader(question,choices,(_landscape,));b=_sign(question,choices)
    return a or b if not a or not b else ()
