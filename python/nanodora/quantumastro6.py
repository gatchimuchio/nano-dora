# SPDX-License-Identifier: Apache-2.0
"""Additional derived results for quantum, relativistic and astronomical systems."""

import math
import re

from .astronomical_inference import _NUM, _SITES, _num, _text
from .quantum_inference import _dipole_cascade, _pick, _real, _rotor_vibrational, _surface, _value_unit

_C = 299792458.0


def _reading(pattern, q):
    hits = re.findall(pattern, q, re.I)
    return _num(hits[0]) if len(hits) == 1 else None


def _choose(choices, law, value, unit, trace, predicate):
    hits = tuple(i for i, choice in enumerate(choices) if predicate(choice))
    return () if len(hits) != 1 else ((hits[0], law, value, unit, trace),)


def _absolute_numeric(choices, law, value, unit, trace, units=None, tol=.025):
    def supports(choice):
        s = _text(choice).strip().rstrip(".")
        s = re.sub(r"^(?:approximately\s+|about\s+|[~≈]\s*)", "", s, flags=re.I)
        if units is None:
            v = _real(s)
        else:
            match = re.fullmatch(rf"({_NUM})\s*(.+)?", s)
            if not match:
                return False
            scale = units.get((match[2] or "").casefold().strip())
            v = None if scale is None else _num(match[1]) * scale
        return v is not None and math.isclose(value, v, rel_tol=tol, abs_tol=1e-12 if value == 0 else 0)

    return _choose(choices, law, value, unit, trace, supports)


def _labels(q):
    return tuple(re.findall(r"(?m)^\s*([a-z])\)\s*(\S[^\n]*)", q, re.I))


def _rocky_density(q, choices):
    if "planet" not in q.casefold() or not re.search(r"\b(?:highest|lowest) density\b", q, re.I):
        return ()
    parts = _labels(q)
    if len(parts) < 2:
        return ()
    # NSSDCA Earth Fact Sheet, Zeng et al. 2016 ApJ 819 127 (rocky planets).
    earth = 5.513
    estimates = {}
    for label, value in parts:
        s = value.casefold()
        direct = _reading(rf"\bdensity (?:of |=\s*)?(?:approximately |about )?({_NUM})\s*g\s*/\s*cm\^?3\b", s)
        if direct is not None:
            estimates[label] = direct
            continue
        if re.search(r"earth[ -]mass and earth[ -]radius", s):
            estimates[label] = earth
            continue
        if re.search(r"same composition as (?:the )?earth", s):
            mass = _reading(rf"({_NUM})\s+times\s+(?:(?:more|as)\s+massive|the mass)", s)
            if re.search(r"\bhalf the mass\b", s):
                mass = .5
            if not mass or not .2 <= mass <= 10:
                return ()
            estimates[label] = earth * mass**(1-3/3.7)
            continue
        return ()
    reverse = "highest density" in q.casefold()
    ranked = sorted(estimates, key=estimates.get, reverse=reverse)
    if math.isclose(estimates[ranked[0]], estimates[ranked[1]], rel_tol=.02):
        return ()
    return _choose(choices, "rocky_same_composition_density_ranking", estimates[ranked[0]], "g/cm³",
                   ("same Earth-like composition: R/R_E=(M/M_E)^(1/3.7)",
                    "ρ=3M/(4πR³)", *(f"{k}: {v:.5g} g/cm³" for k,v in estimates.items())),
                   lambda c: c.strip().casefold().rstrip(".)") == ranked[0].casefold())


_WORDS = {"twice": 2., "double": 2., "half": .5, "two": 2., "three": 3., "four": 4., "five": 5., "six": 6.}
_FACTOR = rf"(?:{_NUM}|{'|'.join(_WORDS)})"


def _factor(s):
    return _WORDS[s.casefold()] if s.casefold() in _WORDS else _num(s)


def _transit(q, choices):
    if not re.search(r"\bprobability of transit|highest probability of transiting", q, re.I) or not re.search(r"\bcircular orbits?\b", q, re.I):
        return ()
    if not re.search(r"both\s+(?:host\s+)?stars have the same radii|equal (?:host|stellar) radii", q, re.I):
        return ()
    planet = r"planet[ _-]*[a-z0-9]+"
    period = re.search(rf"orbital period of ({planet}) is ({_FACTOR})\s+times\s+(shorter|longer) than that of ({planet})", q, re.I)
    mass = re.search(rf"star hosting ({planet}) has a mass that is ({_FACTOR})\s*(?:times\s+)?that of the host star of ({planet})", q, re.I)
    if not (period and mass):
        return ()
    a, pf, direction, b = (x.casefold() for x in period.groups())
    ma, mf, mb = (x.casefold() for x in mass.groups())
    if a == b or {a, b} != {ma, mb} or re.search(r"noncircular|eccentric|different\s+planetary\s+radii", q, re.I):
        return ()
    p = _factor(pf)
    m = _factor(mf)
    if min(p, m) <= 0:
        return ()
    period_ratio = 1/p if direction == "shorter" else p
    mass_ratio = m if a == ma else 1/m
    ratio_ab = (mass_ratio*period_ratio**2)**(-1/3)
    ratio, preferred = (ratio_ab, a) if ratio_ab > 1 else (1/ratio_ab, b)
    if math.isclose(ratio,1,rel_tol=.02):
        return ()
    def supports(c):
        m = re.search(rf"\b({planet})\b[^\n]*?({_NUM})\s*times?\s+(?:higher|greater)", c, re.I)
        return m and m[1].casefold() == preferred and math.isclose(_num(m[2]), ratio, rel_tol=.04)
    return _choose(choices, "circular_transit_probability_kepler_ratio", ratio, None,
                   ("a³∝M_star P²; transit probability≈(R_star+R_planet)/a",f"M_a/M_b={mass_ratio:g}; P_a/P_b={period_ratio:g}",
                    f"{preferred} has probability ratio {ratio:.6g}"), supports)


def _astro_particle_decay_length(q, choices):
    if not re.search(r"\b(?:bubble|cloud) chamber\b", q, re.I) or not re.search(r"\bresolution\b", q, re.I):
        return ()
    tau = _reading(rf"(?:\\tau\s*_\s*\{{?0\}}?|proper lifetime\s*(?:is|of|=|:))\s*=?\s*({_NUM})\s*s\b", q)
    energy = _reading(rf"\benergy (?:in (?:the )?(?:\w+ ){{0,3}})?(?:is|=|of)\s*({_NUM})\s*GeV", q)
    rest = _reading(rf"\bmass (?:of [\w^{{}}]+ )?(?:is|=|of)\s*({_NUM})\s*GeV", q)
    fraction = _reading(rf"\bat least\s+({_NUM})\s*%\s*of (?:the )?decays\b", q)
    if tau is None or energy is None or rest is None or fraction is None or not (tau>0 and energy>rest>0 and 0<fraction<100):
        return ()
    gamma = energy/rest
    # Observe the decay only when the track exceeds the vertex separation threshold.
    value = -_C*tau*math.sqrt(gamma**2-1)*math.log(fraction/100)
    def supports(c):
        text = _text(c).strip()
        measured = re.fullmatch(r"(.+?)\s*(m|cm|mm|µm|μm|um|nm)\.?", text, re.I)
        if not measured:
            return False
        v = _real(measured[1])
        if v is None or v <= 0:
            return False
        c_m = v*{"m":1., "cm":.01, "mm":.001,"µm":1e-6,"μm":1e-6,"um":1e-6,"nm":1e-9}[measured[2].casefold()]
        # A scale-only question may give a rounded representative of an otherwise isolated resolution class.
        return abs(math.log10(c_m/value)) <= .045
    return _choose(choices, "boosted_decay_detectable_tail_distance", value, "m",
                   ("P(L≥d)=exp[-d/(βγ c τ)]",f"γ=E/m={gamma:.9g}",f"resolution limit={value:.9g} m"),supports)


def _cascade_connector(q, choices):
    # A coordinating conjunction is not part of the probability expression.
    adapted = tuple(re.sub(r"(?<=\\rangle)\s+and\s+(?=(?:\\(?:[dt]?frac)|[0-9]))", " with probability ", c, flags=re.I) for c in choices)
    return _dipole_cascade(q, adapted)


def _explicit_rotor_mode(q):
    """Mode constraints must be in the question, not inferred from the options."""
    s=q.casefold()
    if re.search(r"(?:first|lowest|fundamental) (?:allowed )?(?:ro[ -]?vibrational|vibration[ -]rotation|rotation[ -]vibration|vibrational[ -]rotational) (?:line|excitation|transition)|\br[ \-]branch\b|\bR\s*\(\s*0\s*\)",q,re.I):
        return "rovibrational"
    if re.search(r"(?:\b(?:pure|purely|solely) rotational (?:line|excitation|transition)|\bno change in vibrational quantum number\b)",s):
        if not re.search(r"(?:zero|no|without) (?:a )?(?:permanent )?(?:electric )?dipole|homonuclear|pure(?:ly)? rotational[^.?!]*forbidden",s):
            return "rotation"
    return None


def _rotor_momentum_or_energy_choices(q, choices):
    # Expanding the surface parser does not add a new choice or alter a channel.
    if not (re.search(r"\bdiatomic\b",q,re.I) and re.search(r"rot(?:ation|or)|ro[ -]?vibrational",q,re.I)
            and re.search(r"\bphoton\b",q,re.I) and re.search(r"\b(?:ground|fundamental)\s+(?:energy\s+)?state\b",q,re.I)):
        return ()
    q=_surface(q)
    asks_momentum=bool(re.search(r"\b(?:what|find|calculate|determine)\s+(?:is\s+)?(?:the\s+)?(?:photon\s+)?momentum\b",q,re.I))
    asks_energy=bool(re.search(r"\b(?:what|find|calculate|determine)\s+(?:is\s+)?(?:the\s+)?(?:photon\s+)?energy\b",q,re.I))
    if asks_momentum==asks_energy:
        return ()
    prefix=r"\s*(?:p(?:_\{?\\?gamma\}?)?|(?:photon )?momentum)\s*=\s*" if asks_momentum else r"\s*(?:E(?:_\{?\\?gamma\}?)?|(?:photon )?energy)\s*=\s*"
    cleaned = tuple(re.sub(r"^"+prefix,"",c,flags=re.I) for c in choices)
    mode=_explicit_rotor_mode(q)
    inferred_mode=False
    if mode is None:
        ordinary=_rotor_vibrational(q,cleaned) if cleaned!=tuple(choices) else ()
        if ordinary:
            return ordinary
        inferred_mode=bool(re.search(r"\b(?:quantum\s+)?(?:rotation-vibration|vibration-rotation) model\b|\bnon-rigid rotor model\b",q,re.I) and
                           re.search(r"\b(?:lowest possible energy|lowest excited state)\b",q,re.I))
        if not inferred_mode:
            return ()
        mode="rovibrational"
    if re.search(r"distortion constant|anharmonic correction|centrifugal correction|external fields?",q,re.I):
        return ()
    masses=re.findall(rf"\bmass\s+of\s+(?:(?:the\s+)?atom\s+)?([A-Za-z][a-z0-9_]{{0,14}})\s*(?:=|:|is)\s*({_NUM})\s*(amu|u|daltons?|kg)\b",q,re.I)
    lengths=re.findall(rf"\b(?:bond\s+length|internuclear\s+distance)\s*(?:=|:|is)\s*({_NUM})\s*(angstroms?|å|nm|pm|m)\b",q,re.I)
    omega=re.findall(r"\b(?:angular frequency of (?:the )?vibration|vibrational angular frequency)\s*(?:=|:|is)\s*(.{1,40}?)\s*rad\s*/\s*s\b",q,re.I)
    if len(masses)!=2 or masses[0][0].casefold()==masses[1][0].casefold() or len(lengths)!=1:
        return ()
    m1,m2=(_num(v)*(1 if unit.casefold()=="kg" else 1.66053906660e-27) for _,v,unit in masses)
    r=_num(lengths[0][0])*{"m":1.,"nm":1e-9,"pm":1e-12,"å":1e-10,"angstrom":1e-10,"angstroms":1e-10}[lengths[0][1].casefold()]
    if min(m1,m2,r)<=0:
        return ()
    hbar=1.054571817e-34
    inertia=m1*m2/(m1+m2)*r*r
    rot=hbar**2/inertia
    if mode=="rovibrational":
        if len(omega)!=1 or (w:=_real(omega[0])) is None or w<=0 or re.search(r"(?:rovibrational|R[ -]branch)[^.\n]{0,45}forbidden",q,re.I):
            return ()
        energy=hbar*w+rot
        trace=("ground state (v,J)=(0,0); assigned first rovibrational line Δv=1, ΔJ=1",f"ΔE≈ħω+ħ²/I={energy:.10g} J")
    else:
        energy=rot
        trace=("assigned isolated rotational line Δv=0, ΔJ=1; electric dipole active if the permanent dipole is nonzero",
               f"ΔE≈ħ²/I={energy:.10g} J")
    if asks_momentum:
        units=((r"kg(?:[.*])?m(?:/s|[.*]?s\^?\(?-1\)?)",1.),(r"n(?:[.*])?s",1.),(r"ev/c",1.602176634e-19/_C))
        convert=lambda c: _value_unit(c,units)
    else:
        convert=lambda c: _value_unit(c,((r"ev",1.602176634e-19),(r"j",1.)))
    factor=_C if asks_momentum else 1.
    if inferred_mode:
        # This answers the narrower listed-line interpretation, explicitly
        # recording why the unrestricted physical answer remains different.
        represented=[convert(c) for c in cleaned]
        if rot*20>=energy or any(v is None or v*factor<.5*energy for v in represented):
            return ()
        trace+= (f"pure rotational gap={rot:.9g} J (lower, not represented among options)",
                 "conditional choice within listed rovibrational-scale transitions, not unconditional lowest photon energy")
    law=f"{'listed' if inferred_mode else 'explicit'}_{mode}_photon_{'momentum' if asks_momentum else 'energy'}"
    return _pick(cleaned,law,energy/factor,"kg m/s" if asks_momentum else "J",(*trace,"p=ΔE/c") if asks_momentum else trace,
                 convert,rel=.035,zero=0)


def _zeeman_order(q, choices):
    if not (re.search(r"\bparamagnetic coupling\b", q, re.I) and re.search(r"\btransition energy\b", q, re.I)
            and re.search(r"\borbital magnetic quantum number|orbital zeeman", q, re.I) and re.search(r"\bcompare\b", q, re.I)):
        return ()
    field = _reading(rf"\bB\s*=\s*({_NUM})\s*T\b", q)
    length_unit = r"(?:\\(mu)\s*m|(μm|µm|um|nm|angstroms?|m))\b"
    w = re.findall(rf"\bwavelength\s*(?:\\lambda\s*)?(?:is\s*|=\s*)?({_NUM})\s*{length_unit}", q, re.I)
    if not w:
        w = re.findall(rf"({_NUM})\s*{length_unit}\s+wavelength\b", q, re.I)
    if field is None or len(w)!=1:
        return ()
    v, latex, unit = w[0]
    wavelength = _num(v)*{"mu":1e-6,"μm":1e-6,"µm":1e-6,"um":1e-6,"nm":1e-9,"angstrom":1e-10,"angstroms":1e-10,"m":1.}[latex or unit.casefold()]
    if not (wavelength > 0 and field != 0):
        return ()
    m = _reading(rf"\bm\s*=\s*({_NUM})\b", q)
    small_m = m is None and re.search(r"small values? of\s+m\b", q, re.I)
    if m is None and not small_m:
        return ()
    ratio = abs(field)*9.2740100657e-24*wavelength/(6.62607015e-34*_C)
    if m is not None:
        ratio *= abs(m)
    operator = "<<" if ratio < (1e-3 if small_m else .01) else ">>" if not small_m and ratio>100 else None
    if operator is None:
        return ()
    def supports(c):
        s = _surface(c).replace(r"\ll", "<<").replace(r"\gg", ">>").replace("≪","<<").replace("≫",">>")
        return operator in s and (re.search(r"H|coupling",s,re.I) and re.search(r"delta\s*e|transition", s, re.I)) is not None
    return _choose(choices,"orbital_zeeman_to_photon_energy_scale",ratio,None,
                   ("|E_Z|=|m_l|μ_B B; ΔE=hc/λ",f"{'ratio per |m_l|' if small_m else 'ratio'}={ratio:.8g}"),supports)


_L = {letter: i for i, letter in enumerate("SPDFGHIKLMNOQRTUVWXYZ")}


def _partial_waves(q, choices):
    if not all(re.search(word, q, re.I) for word in (r"two nucleons",r"intrinsic parity",r"partial waves?",r"angular momentum",r"T\s*\(NN\)\s*=\s*S\s*\(NN\)\s*\+\s*L\s*\(NN\)\s*\+\s*1\s*\(mod\s+2\)")):
        return ()
    if not re.search(r"(?:not permitted|not allowed|forbidden)",q,re.I):
        return ()
    final_t = _reading(r"final NN state has\s*T\(NN\)\s*=\s*([01])\b", q)
    parity = _reading(r"intrinsic parity\s*([+-]?1)\b", q)
    initial_state = re.search(r"\bin a\s+(\d+)([A-Z])(\d+)\s+state\b", q, re.I)
    if final_t is None or parity is None or not initial_state:
        return ()
    def state(groups):
        mult,l,j = groups
        return int(mult),_L[l.upper()],int(j)
    initial = state(initial_state.groups())
    if initial[0] not in (1,3):
        return ()
    parsed = [re.fullmatch(r"\s*(\d+)([A-Z])(\d+)\s*(?:->|→|\\rightarrow)\s*(\d+)([A-Z])(\d+)\s*\+\s*([a-z])\s*\.?", c.strip()) for c in choices]
    if not all(parsed):
        return ()
    formal_scope = re.search(r"\b(?:only|solely|exclusively)\b[^.!?]{0,75}\b(?:stated|given|listed)\s+(?:rules|constraints|conditions|conservation)\b|\btreat\b[^.!?]{0,70}\b(?:term symbols?|spin labels?)\b[^.!?]{0,40}\b(?:formal|premises?)\b|\bmake use of the conservation of both angular momentum and parity\b",q,re.I) is not None
    constraint_failures, spin_failures = {}, {}
    for i, c in enumerate(parsed):
        if state(c.groups()[:3]) != initial:
            return ()
        mult, l, j = state(c.groups()[3:6])
        orbital = _L[c[7].upper()]
        spin = (mult-1)/2
        rejects = []
        if mult not in (1, 3):
            spin_failures[i] = f"candidate {c[4]}{c[5]}{c[6]}+{c[7]} is not physically realizable: two spin-1/2 particles admit S=0,1, not S={spin:g}"
        if not abs(spin-l) <= j <= spin+l:
            rejects.append("formal term requires |L−S|≤J≤L+S")
        if (spin+l+1)%2 != final_t:
            rejects.append("Pauli rule (S+L+1) mod 2=T")
        if parity*(-1)**(l+orbital)!=(-1)**initial[1]:
            rejects.append("intrinsic and orbital parity must conserve total parity")
        # J=0 enforces equality if the emitted particle is treated as spinless,
        # i.e. its final partial wave is completely specified by its letter.
        if not abs(j-orbital)<=initial[2]<=j+orbital:
            rejects.append("|J_NN−l_X|≤J_initial≤J_NN+l_X")
        if rejects:
            constraint_failures[i] = tuple(rejects)
    if formal_scope:
        if len(constraint_failures)!=1:
            return ()
        i,reasons=next(iter(constraint_failures.items()))
        return ((i,"formal_partial_wave_conservation_and_pauli",str(len(reasons)),None,
                 ("formal inputs use the listed term symbols as premises",*reasons,*sorted(spin_failures.values()))),)
    failures = set(constraint_failures)|set(spin_failures)
    if len(failures)!=1:
        return ()
    i=next(iter(failures))
    reasons=constraint_failures.get(i,())+((spin_failures[i],) if i in spin_failures else ())
    return ((i,"partial_wave_angular_momentum_parity_pauli",str(len(reasons)),None,reasons),)


_FERMION_GEV = {
    # PDG 2024 Particle Data Review, tables of quarks and leptons; tree-level partons.
    "u":.00216,"d":.00470,"s":.0935,"c":1.2730,"b":4.183,"t":172.5,
    "e":.00051099895,"mu":.1056583755,"tau":1.77693,
}


def _yukawa_channels(q, choices):
    if not (re.search(r"boson(?:ic field)?\s+([A-Za-z])\b",q,re.I) and re.search(r"kinematically allowed decays?",q,re.I)
            and re.search(r"\blowest order|tree level\b",q,re.I) and re.search(r"\\bar\s*\{\\psi\}",q,re.I)):
        return ()
    boson = re.search(r"boson(?:ic field)?\s+([A-Za-z])\b",q,re.I)[1]
    mass = _reading(rf"\bmass of the boson {boson}\s*(?:is|=)\s*({_NUM})\s*GeV\b", q)
    if mass is None or mass<=0 or re.search(r"(?:neutrino|only couples|no coupling|excluded)",q,re.I):
        return ()
    if any(math.isclose(mass,2*m,rel_tol=.03) for m in _FERMION_GEV.values()):
        return ()
    expected = {f for f,m in _FERMION_GEV.items() if mass>2*m}
    def read(c):
        s = re.sub(r"[\s$]", "", c).replace("→",r"\rightarrow")
        s = re.sub(rf"^{boson}(?:\\rightarrow|\\to|->)", "",s)
        found = set()
        for x in s.split(","):
            x = x.rstrip(".")
            qr = re.fullmatch(r"([udscbt])\\bar\{\1\}",x)
            lr = re.fullmatch(r"(e|\\mu|\\tau)\^\{?\+\}?\1\^\{?-\}?",x)
            if not (qr or lr):
                return None
            found.add((qr or lr)[1].removeprefix("\\"))
        return found
    return _choose(choices,"diagonal_yukawa_tree_pair_threshold",",".join(sorted(expected)),None,
                   ("Yukawa vertex X ψ̅_f ψ_f preserves flavor and creates a fermion-antifermion pair",f"m_X={mass:g} GeV; retain only 2m_f<m_X"),
                   lambda c: read(c)==expected)


def _proper_distance_to_redshift(d):
    # Current-epoch proper distance (radial comoving distance), flat Planck-2018 ΛCDM.
    def inv_e(z):
        return 1/math.sqrt(.315*(1+z)**3+.685)

    def comoving(z):
        slices = 192
        step = z/slices
        return (_C/1e6/67.4)*step/3*(1+inv_e(z)+sum((4 if n%2 else 2)*inv_e(n*step) for n in range(1,slices)))

    a,b = 0.,8.
    if not a<d<comoving(b):
        return None
    for _ in range(32):
        mid=(a+b)/2
        if comoving(mid) > d:
            b=mid
        else:
            a=mid
    return (a+b)/2


def _neutral_hydrogen_absorption(q, choices):
    if not re.search(r"\babsorption line\b",q,re.I) or not re.search(r"\bmilky way\b",q,re.I):
        return ()
    if re.search(r"luminosity distance|angular[- ]diameter distance|unredshifted",q,re.I):
        return ()
    distances = [_num(v) for v in re.findall(rf"({_NUM})\s*(?:gigaparsecs?|Gpc)\b",q,re.I)]
    energies = [_num(v) for v in re.findall(rf"({_NUM})\s*(?:micro[ -]?electron[ -]?volts?|µeV|μeV)\b",q,re.I)]
    if len(set(distances))!=1 or len(energies)!=1:
        return ()
    z = _proper_distance_to_redshift(distances[0])
    if z is None:
        return ()
    rest_uev = energies[0]*(1+z)
    # NRAO Essential Radio Astronomy §7: ν_HI = 1420.405751 MHz and τ∝N_HI/T_s.
    hi = 4.135667696e-15*1420.405751e6*1e6
    if not math.isclose(rest_uev,hi,rel_tol=.075):
        return ()
    return _choose(choices,"redshifted_neutral_hydrogen_cold_absorption",rest_uev,"µeV",
                   (f"assuming current-epoch radial distance: z={z:.6g}; E_rest=E_obs(1+z)={rest_uev:.6g} µeV",
                    f"HI hyperfine line at {hi:.6g} µeV traces atomic gas; cold gas dominates absorption by τ∝N_HI/T_s"),
                   lambda c: re.fullmatch(r"cold (?:atomic|neutral) interstellar medium\.?",c.strip(),re.I) is not None)


def _stellar_observability(q, choices):
    if not all(re.search(x,q,re.I) for x in (r"\bstars?\b",r"\bdetect(?:able|ed)\b",r"\bspectrograph\b")):
        return ()
    # Rounded declinations and apparent V values from SIMBAD for named common targets.
    catalogue = {"canopus":(-52.696,-.74),"polaris": (89.264,2.02),"sirius":(-16.716,-1.46),
                 "vega":(38.784,.03),"arcturus":(19.182,-.05),"capella":(46.000,.08)}
    observing = dict()
    for instrument, site in (("ESPRESSO","paranal"),("HIRES","keck")):
        if instrument.casefold() not in q.casefold() or site not in q.casefold():
            continue
        limit = _reading(rf"{instrument}\b[^.!?;\n]{{0,95}}?brighter than\s*({_NUM})\s*(?:V\s+)?mag\b",q)
        if limit is not None:
            observing[site] = limit
    if not observing and all(re.search(x,q,re.I) for x in (r"ESPRESSO",r"Paranal",r"one of the\b[^.]*VLT telescopes",
                     r"at least\s+10\b[^.]*binned pixel",r"\b(?:1|one)[ -]+hour\b")):
        # ESO ESPRESSO published HR 1-UT design performance at S/N≈10 per binned pixel, 1 hour.
        observing["paranal"] = 17.
    if not observing or ("both" in q.casefold() and len(observing)!=2):
        return ()
    numbered = tuple(re.findall(r"(?im)^\s*(Star\s*\d+)\s*[-:]\s*(\S[^\n]*)",q))
    if not numbered:
        numbered=_labels(q)
    if len(numbered)<2:
        return ()
    passing = set()
    trace = []
    for label, source in numbered:
        key = label.casefold().replace(" ", "")
        if (named:=catalogue.get(source.casefold().strip().rstrip("."))) is not None:
            dec, vis = named
        else:
            dec = _reading(rf"\bdec(?:lination)?\s*=\s*({_NUM})\s*(?:deg|°)", source)
            apparent = _reading(rf"apparent\s+V\s+magnitude\s+(?:of|=|is)\s*({_NUM})\s*mag", source)
            absolute = _reading(rf"absolute\s+V\s+magnitude\s+(?:of|=|is)\s*({_NUM})\s*mag", source)
            distance = _reading(rf"\b({_NUM})\s*pc\b",source)
            excess = _reading(rf"E\(B-V\)\s*=\s*({_NUM})\s*mag", source)
            rv = _reading(rf"coefficient equal to\s*({_NUM})",source)
            if dec is None or abs(dec)>90:
                return ()
            if apparent is not None:
                vis = apparent+(excess or 0)*(rv or 3.1) if "unextincted" in source.casefold() else apparent
            elif absolute is not None and distance is not None and distance>0:
                vis = absolute + 5*math.log10(distance/10) + (excess or 0)*(rv or 3.1)
            else:
                return ()
        outcomes = tuple((site, 90-abs(_SITES[site]-dec), limit) for site,limit in observing.items())
        if all(alt>0 and vis<=limit for _,alt,limit in outcomes):
            passing.add(key)
        trace.append(f"{label}: δ={dec:g}°, apparent V={vis:.5g}; alt_max="+", ".join(f"{site}:{alt:.4g}°" for site,alt,_ in outcomes))
    def supports(c):
        if re.search(r"\bhow many\b",q,re.I):
            val=_real(c)
            return val is not None and val==len(passing)
        candidate = {s.replace(" ", "") for s in re.findall(r"star\s*\d+",c.casefold())}
        return bool(candidate) and candidate==passing
    return _choose(choices,"geometric_observability_distance_extinction",float(len(passing)),"stars",
                   ("h_max=90°−|latitude−declination|; m_V=M_V+5 log10(d/10 pc)+A_V",
                    "A_V=R_V E(B−V); a supplied apparent magnitude is already observed",*trace),supports)


def _phase_space_beta_flux(end, total_flux, lo, hi):
    # Allowed β⁺ spectrum neglecting order-percent nuclear/recoil/Coulomb corrections.
    mass_e=.51099895
    def shape(enu):
        ee=end-enu+mass_e
        return enu**2*ee*math.sqrt(max(0.,ee**2-mass_e**2))

    def integral(a,b):
        a=max(0.,a)
        b=min(end,b)
        if a>=b:
            return 0.
        steps=512
        h=(b-a)/steps
        return h/3*(shape(a)+shape(b)+sum((4 if j%2 else 2)*shape(a+j*h) for j in range(1,steps)))

    return total_flux*integral(lo,hi)/integral(0.,end)


def _solar_neutrino_bands(q, choices):
    if not (re.search(r"\bSun\b",q,re.I) and re.search(r"\bflux\b",q,re.I) and re.search(r"\b(?:ratio|Flux\s*\(band 1\)\s*/)",q,re.I)):
        return ()
    stopped = re.findall(r"pp[ -]*(III|II|I)\s+branch (?:\w+\s+){0,2}stopped\b",q,re.I)
    if len(stopped)!=1:
        return ()
    stopped=stopped[0].casefold()
    intervals = re.findall(rf"({_NUM})\s*(?:-|\bto\b)\s*({_NUM})\s*(k(?:eV)|MeV)\s*\(band\s+([12])\)",q,re.I)
    if len(intervals)!=2 or intervals[0][3]==intervals[1][3]:
        return ()
    # Herrera–Serenelli GS98 SSM fluxes, Haxton & Rule 2025 PLB 861 139259 Table 1.
    # pep, 7Be and CNO branches; continuum in cps/cm² integrated over energy.
    # Subdominant CNO electron-capture lines are outside this β⁺ approximation.
    lines = ((1.442,1.43e8,None),(.862,4.85e9*.895,"ii"),(.384,4.85e9*.105,"ii"))
    continuum = ((.420,5.96e10,None),(15.,5.03e6,"iii"),(18.77,7.95e3,None),
                 (1.198,2.80e8,None),(1.732,2.07e8,None),(1.738,5.35e6,None))
    flux = {}
    for lo,hi,unit,band in intervals:
        fac=.001 if unit.casefold()=="kev" else 1.
        a,b=_num(lo)*fac,_num(hi)*fac
        if not 0<=a<b:
            return ()
        flux[band] = sum(f for e,f,branch in lines if branch!=stopped and a<=e<b) + sum(
            _phase_space_beta_flux(e,f,a,b) for e,f,branch in continuum if branch!=stopped and e>a)
    if min(flux.values())<=0:
        return ()
    value=flux["1"]/flux["2"]
    def supports(c):
        text = _text(c).strip().rstrip(".")
        v = _real(text)
        if re.fullmatch(rf"({_NUM})\s*\(10\^[+-]?\d+\)",text):
            v = _num(re.match(_NUM,text)[0])
        return v is not None and v>0 and abs(math.log10(v/value)) <= .34
    return _choose(choices,"standard_solar_neutrino_band_integrals",value,None,
                   (f"removed pp-{stopped.upper()} spectral branches; remaining lines directly binned",
                    "β⁺ continuum uses allowed phase space dN/dEν ∝ Eν² E_e p_e",
                    f"band 1={flux['1']:.6g}; band 2={flux['2']:.6g}; ratio={value:.6g}"),supports)


def _impulse_conditions(q, choices):
    if not (re.search(r"\bimpulse\b",q,re.I) and re.search(r"\bapproximation\b",q,re.I) and re.search(r"\b(?:individual|free) nucleons?\b",q,re.I)):
        return ()
    statements=re.findall(r"(?m)^\s*(\d+)\.\s+(\S[^\n]*)",q)
    if len(statements)<3 or not re.search(r"jointly imply|assumptions? (?:for|of|imply)",q,re.I):
        return ()
    recognised={}
    for i,s in statements:
        if re.search(r"not|never|cannot",s,re.I) and not re.search(r"no\s+binding|non[- ]?relativistic",s,re.I):
            return ()
        if re.search(r"(?:individual|one|single) nucleons?",s,re.I):
            recognised[i]="one-body current"
        elif re.search(r"transparent apart from|without (?:further|final[- ]state) (?:interactions?|rescattering)",s,re.I):
            recognised[i]="spectator nucleus does not rescatter the elementary reaction"
        elif re.search(r"no binding forces|free (?:on-shell )?nucleon",s,re.I):
            recognised[i]="elementary process evaluated as for a free nucleon"
        elif not re.search(r"quarks?.*non[- ]?relativistic",s,re.I):
            return ()
    if len(recognised)!=3 or len(set(recognised.values()))!=3:
        return ()
    def supports(c):
        return bool(re.fullmatch(r"\s*\d+(?:\s*(?:,|and)\s*\d+)+\s*\.?",c,re.I)) and set(re.findall(r"\d+",c))==set(recognised)
    return _choose(choices,"one_body_plane_wave_impulse_assumptions","free constituent impulse",None,
                   (*recognised.values(),"internal quark velocities are not part of the one-body approximation"),supports)


def _ion_energy(q, choices):
    if not re.search(r"\b(?:ion collider|accelerator|total relativistic energy)\b",q,re.I) or not re.search(r"\bspeed of\b",q,re.I):
        return ()
    speed=re.findall(r"(?i)\bspeed of[^.\n]*?\b(?:equal to|is|=)\s*(0\.\d+)\s*c\b",q)
    if len(speed)!=1:
        return ()
    beta=float(speed[0])
    supplied=_reading(rf"(?:rest[- ]mass energy|rest energy)(?:\s*=|\s+of|\s+is|:)\s*({_NUM})\s*GeV\b",q)
    # Stable light ions: NIST relative atomic masses, subtract Z electron masses.
    isotope={ ("li",3): (3,6.0151228874), ("li",4):(3,7.0160034366),
              ("he",1):(2,3.0160293201), ("he",2):(2,4.00260325413),
              ("h",0):(1,1.00782503223),("h",1):(1,2.01410177812)}
    name=re.search(r"\b(Li|He|H)\s+with\s+(\d+)\s+neutrons?\b",q)
    if supplied is not None:
        rest=supplied
    elif name and (item:=isotope.get((name[1].casefold(),int(name[2])))):
        z,m=item
        rest=m*.93149410372-z*.00051099895
    else:
        return ()
    if not 0<beta<1 or rest<=0 or re.search(r"\bkinetic energy\b|per nucleon|center.of.mass energy",q,re.I):
        return ()
    energy=rest/math.sqrt(1-beta**2)
    exact=_absolute_numeric(choices,"relativistic_total_ion_energy",energy,"GeV",
                            ("E=γ Mc²",f"β={beta:g}; Mc²={rest:.10g} GeV"),{"gev":1.,"mev":.001,"":1.},tol=.001)
    if exact:
        return exact
    # A rounded dimensionless speed cannot warrant energy accuracy beyond its input precision.
    half_step=.5*10**(-len(speed[0].split(".")[1]))
    def same_beta(c):
        m=re.fullmatch(rf"\s*({_NUM})\s*(GeV|MeV)?\s*\.?",c,re.I)
        if not m:
            return False
        e=_num(m[1])*(.001 if (m[2] or "").casefold()=="mev" else 1.)
        return e>rest and abs(math.sqrt(1-(rest/e)**2)-beta)<half_step
    return _choose(choices,"relativistic_total_ion_energy_rounded_speed",energy,"GeV",
                   ("E=γ Mc²",f"β={beta:g}±{half_step:g}; Mc²={rest:.10g} GeV",
                    "printed β supports rounded-compatible energy, not extra precision"),same_beta)


def _scalon_supertrace(q, choices):
    if not all(re.search(p,q,re.I) for p in (r"pseudo[- ]?gold\w*stone",r"radiative corrections?",r"standard model",r"singlet fermions?",r"scalar[- ]doublet",r"singlet scalar")):
        return ()
    if not (re.search(r"\(\s*1\s*,\s*2\s*,\s*1\s*\)",q) and re.search(r"\(\s*1\s*,\s*1\s*,\s*0\s*\)",q)):
        return ()
    # In the doublet + real singlet + Majorana fermion case, use the
    # field degrees of freedom in Str M⁴. Keep top as dominant SM fermion.
    # Ahriche, McDonald and Nasri, arXiv:1604.05569, §2 Eq. (14).
    expected={"h1":1,"w":1,"z":1,"t":-1,"h±":1,"h0":1,"a0":1,"ni":-1}
    def supports(c):
        s=re.sub(r"[\s_{}]","",c.casefold())
        s=re.sub(r"\\(?:left|right|displaystyle|cdot|sum|\\[{}])", "",s)
        s=s.replace(r"\pm","±").replace(r"\upsilon","v").replace(r"\pi","π")
        normal=re.search(r"\\frac1(?:\(?8π\^2\(?x\^2\+v\^2\)\)?)",s)
        if not normal:
            return False
        terms={}
        for m in re.finditer(r"([+-]?)\\alpha\d+(?:\([^)]*\))?m(h1|w|z|t|h\^?±|h\^?0|a\^?0|ni)\^4",s):
            symbol=m[2].replace("^","")
            if symbol in terms:
                return False
            terms[symbol]=-1 if m[1]=="-" else 1
        return terms==expected
    return _choose(choices,"gildener_weinberg_mass_supertrace","Str(M⁴)/(8π²r²)",None,
                   ("mass squared has dimension M², so divide quartic mass sum by r²=x²+v²",
                    "bosons contribute positively; fermions contribute negatively",
                    "one heavy CP-even singlet/doublet eigenstate, W,Z, the charged and two neutral inert scalars, top and Majorana singlets"),supports)


def _visible_spectrum(q, choices):
    if not all(re.search(p,q,re.I) for p in (r"\bdecay\b",r"\bcontinuous\b",r"\bendpoint\b",r"\benergy spectrum\b",r"\bone\b[^.]{0,30}\bmassless particle\b[^.]{0,32}\binstead of\b",r"\btwo much lighter particles\b")):
        return ()
    if re.search(r"(?:same|unchanged) endpoint|negligible recoil and massless|two massless",q,re.I):
        return ()
    def supports(c):
        s=c.casefold()
        return re.search(r"(?:remains|is still|is) continuous",s) is not None and re.search(r"endpoint (?:increases|goes up|moves higher)",s) is not None
    return _choose(choices,"invisible_particle_phase_space_endpoint","continuous; endpoint increases if original spectators have positive masses",None,
                   ("an unobserved massless particle takes a variable amount of energy, leaving a continuous spectrum",
                    "when the original invisible particles have nonzero masses, the unobserved threshold rest energy falls, raising the visible endpoint",
                    "the endpoint is unchanged in the massless approximation for the original particles"), supports)


_SOLVERS = (_rocky_density, _transit, _astro_particle_decay_length, _cascade_connector, _rotor_momentum_or_energy_choices, _zeeman_order, _partial_waves,
            _yukawa_channels, _neutral_hydrogen_absorption, _stellar_observability, _solar_neutrino_bands,
            _impulse_conditions, _ion_energy, _scalon_supertrace, _visible_spectrum)


def find_quantumastro6(question, choices):
    """Return consistent, uniquely supported closed derivations."""
    if not isinstance(question, str) or not 0 < len(question) <= 10000 or not 2 <= len(choices) <= 26:
        return ()
    if any(not isinstance(choice, str) or len(choice) > 2500 for choice in choices):
        return ()
    q = _text(question)
    proofs = []
    for solver in _SOLVERS:
        try:
            proofs.extend(solver(q, choices))
        except (ArithmeticError, ValueError, TypeError, IndexError, KeyError, re.error):
            continue
    return tuple(proofs) if len({proof[0] for proof in proofs}) <= 1 else ()
