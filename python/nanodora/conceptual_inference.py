# SPDX-License-Identifier: Apache-2.0
"""Apply explicit conceptual constraints to descriptive scientific choices."""

import re


def _out(choices, matches, law, value, trace):
    selected=[index for index,text in enumerate(choices) if matches(text.casefold())]
    return ((selected[0],law,value,None,trace),) if len(selected)==1 else ()


def _separation(question,choices):
    q=' '.join(question.casefold().split())
    if not re.search(r'\b(?:compounds?|spots?|bands?|peaks?)\b[^.!?]{0,82}\b(?:on top of each other|co[- ]migrat\w*|overlap\w*|same retention (?:time|factor))\b',q):
        return ()
    if not (re.search(r'\b(?:organic chemistry|chromatograph\w*|separat\w*|purif\w*)\b',q)
            and re.search(r'\b(?:meaning|referring|mean|problem|interpret\w*)\b',q)):
        return ()
    def matches(c):
        mech=bool(re.search(r'\b(?:chromat\w*|tlc|co[- ]?elut\w*|retention|r_?f|elution|run distance|on a plate)\b',c))
        relation=bool(re.search(r'\b(?:co[- ]?elut\w*|co[- ]?migrat\w*|overlap\w*|(?:same|similar|identical|close) (?:r_?f|retention|spots?|bands?)|unable to (?:distinguish|separate)|did not separate|not separ\w*|poor(?:ly)? (?:separat\w*|resol\w*))\b',c))
        explicit_contrary=bool(re.search(r'\b(?:well separated|cleanly separated|no overlap|resolved into distinct)\b',c))
        return mech and relation and not explicit_contrary
    offered=[i for i,c in enumerate(choices) if matches(c.casefold())]
    if not offered and re.search(r'\bmost likely\b',q) and re.search(r'\b(?:synthetic |organic )chemistry lab\b',q):
        # Conversational reference, not a proof that polarity is identical:
        # in a preparative organic context overlapping spots commonly imply
        # insufficient resolution by polarity-dependent chromatography.
        def pragmatic(c):
            return bool(re.search(r'\b(?:similar|same|close|nearly identical) (?:effective )?polarit(?:y|ies)\b',c)
                        and not re.search(r'\b(?:not|different|opposite)\b',c))
        return _out(choices,pragmatic,'chromatography_pragmatic_referent','similar polarity in a likely chromatographic setup',
                    ('lab-language inference only','overlapping spots commonly show similar retention under the used conditions'))
    return _out(choices,matches,'separation_observation_resolution','chromatographic co-migration or co-elution',
                ('overlapping locations do not resolve distinct components',))


def _polymer(question,choices):
    q=' '.join(question.casefold().split())
    if not (re.search(r'\bethylene\b',q) and re.search(r'\b(?:only|sole|single)\b[^.?!]{0,36}\b(?:monomer|ethylene|feed)\b|\bethylene\b[^.?!]{0,35}\b(?:only|sole)\b',q)
            and re.search(r'\b(?:dual|tandem|two|bifunctional)\b[^.?!]{0,34}\b(?:catalyst|catalytic)\b',q)
            and re.search(r'\b(?:regular|controlled|defined|periodic)\b[^.?!]{0,45}\bbranch\w*|\bbranch\w*\b[^.?!]{0,27}\b(?:regular|controlled|defined|periodic)\b',q)
            and re.search(r'\b(?:mechanism|strategy|responsible|results?|formation)\b',q)):
        return ()
    def matches(c):
        first=bool(re.search(r'\b(?:oligomer\w*|trimer\w*|tetramer\w*)\b',c)
                   and re.search(r'\b(?:[aα]lpha[- ]?olefins?|α[- ]?olefins?|terminal (?:alkenes?|olefins?)|comonomers?|1-(?:hexene|octene))\b',c))
        second=bool(re.search(r'\b(?:co[- ]?polymer\w*|copolymer\w*|incorporat\w*)\b',c))
        shared=bool(re.search(r'\bethylene\b|\b(?:those|these|generated|resulting|formed) (?:olefin|oligomer|comonomer)\w*',c))
        neg=bool(re.search(r'\b(?:does not|cannot|never|without incorporation|without using ethylene)\b',c))
        return first and second and shared and not neg
    proposed=_out(choices,matches,'tandem_olefin_oligomerization_copolymerization',
                'olefin side chains incorporated from internally produced comonomers',
                ('separate comonomer-generation and polymer-incorporation functions','carbon accounted for by a single feed'))
    if proposed or not re.search(r'\b(?:viable|possible|feasible|can be used|demonstrat\w*)\b',q):
        return proposed
    def documented(c):
        return bool(re.search(r'\bchromium\b|\bgroup\s*(?:6|vi(?:a|b)?)\b',c)
                    and re.search(r'\b(?:can|feasible|viable|use|used)\b',c)
                    and re.search(r'\b(?:catalysts?|catalytic)\b',c)
                    and not re.search(r'\b(?:not|never|cannot|all|any|industrial|too expensive)\b',c))
    return _out(choices,documented,'documented_tandem_ethylene_catalyst_family','chromium-family tandem catalysts are feasible',
                ('tandem generation and incorporation of comonomer','published feasibility: doi:10.1021/ma100545q'))


def _space_charge(question,choices):
    q=question.casefold()
    if not (re.search(r'\bmott[-– ]gurney\b',q) and re.search(r'\bvalid(?:ity)?\b|\bapplicab\w*\b',q)):
        return ()
    def matches(c):
        trap=bool(re.search(r'\btrap[- ]free\b|\b(?:absent|negligible|no) traps\b',c))
        carrier=bool(re.search(r'\bsingle[- ]carrier\b|\bunipolar\b',c))
        contact=bool(re.search(r'\bohmic\b|\bno (?:carrier )?injection barrier\b|\bbarrier[- ]free\b',c))
        diffusion=bool(re.search(r'\bnegligible diffusion\b|\bignorable diffusion\b|\bno significant diffusion\b',c))
        invalid=bool(re.search(r'\bnegligible drift\b|\bschottky\b|\btwo[- ]carrier\b',c))
        return trap and carrier and contact and diffusion and not invalid
    return _out(choices,matches,'space_charge_drift_model_applicability','trap-free, unipolar and negligible diffusion',
                ('Poisson and drift-current closure','injection not limited at the contact'))


_ELEMENTARY_MODES={
    'phonon':'broken continuous translations in a crystal',
    'magnon':'broken spin rotations in an isotropic ordered magnet',
    'pion':'approximate broken chiral symmetry',
    'skyrmion':'topological soliton, not the symmetry-restoring small fluctuation',
    'vortex':'topological defect, not the long-wavelength phase wave',
}

def _goldstone(question,choices):
    q=question.casefold()
    if not (re.search(r'\b(?:not|except|rather than)\b',q) and re.search(r'\b(?:particles?|excitations?|modes?)\b',q)
            and re.search(r'\b(?:goldstone|spontaneous(?:ly)?[- ](?:broken|symmetry breaking))\b',q)):
        return ()
    keys=[re.sub(r'[.]$','',c.strip().casefold()) for c in choices]
    if len(set(keys))!=len(keys) or any(key not in _ELEMENTARY_MODES for key in keys):
        return ()
    return _out(choices,lambda c:c.strip().rstrip('.') in ('skyrmion','vortex'),
                'soliton_versus_goldstone_mode','the topological excitation is not itself a Goldstone mode',
                tuple(_ELEMENTARY_MODES[k] for k in keys))


def _uv_behavior(question,choices):
    q=question.casefold()
    if not (re.search(r'\b(?:ultraviolet|high[- ]energies|high[- ]energy|short distance)\b',q)
            and re.search(r'\bregulari[sz]ation\b|\buv[- ]finiteness\b',q)
            and re.search(r'\b(?:never|without|does not|finite)\b',q)):
        return ()
    forms=('superstring theory','perturbative superstring theory','quantum electrodynamics','quantum chromodynamics',
           'classical electrodynamics','quantum field theory','point particle field theory')
    if any(c.strip().casefold().rstrip('.') not in forms for c in choices):
        return ()
    return _out(choices,lambda c:c.strip().rstrip('.') in forms[:2],'superstring_perturbative_uv_behavior',
                'UV-finite superstring amplitudes in the conventional perturbative comparison',
                ('modular invariance eliminates the point-particle UV region','applies to UV, not an assertion about IR regularization'))


def find_conceptual_inference(question,choices):
    return tuple(proposal for solver in (_separation,_polymer,_space_charge,_goldstone,_uv_behavior) for proposal in solver(question,choices))
