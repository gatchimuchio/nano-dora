# SPDX-License-Identifier: Apache-2.0
"""Conditional stellar, radiative and atomic relations from measured parameters.

No question identity or answer position participates in a calculation. Relations
require stated quantities and a unique compatible candidate.
"""
import ast
import math
import re
from unicodedata import normalize

N = r'[+-]?(?:\d+(?:\.\d+)?|\.\d+)(?:e[+-]?\d+)?'
KB_EV = 8.617333262145e-5  # exact SI-defined e and k_B, in eV/K
RY_EV = 13.598434599702  # isolated hydrogen ionization energy (NIST)


def text(s):
    return normalize('NFKC', s).replace('−','-').replace('–','-').replace('×','*').replace('\\times','*').replace('\\cdot','*').replace('$','')


def value(s):
    """Bounded numeric AST; no names or general code execution."""
    s=text(s).strip()
    s=re.sub(r'\^\s*\{\s*([+-]?\d+)\s*\}',r'^\1',s).replace('^','**')
    s=re.sub(r'^(?:~|≈|about\s+|approximately\s+|roughly\s+|around\s+)+\s*','',s,flags=re.I).strip()
    if len(s)>100:
        raise ValueError('expression too long')
    node=ast.parse(s,mode='eval').body
    def calc(n,depth=0):
        if depth>9: raise ValueError('expression depth')
        if isinstance(n,ast.Constant) and type(n.value) in (int,float): r=float(n.value)
        elif isinstance(n,ast.UnaryOp) and isinstance(n.op,(ast.UAdd,ast.USub)):
            r=calc(n.operand,depth+1)*(-1 if isinstance(n.op,ast.USub) else 1)
        elif isinstance(n,ast.BinOp) and isinstance(n.op,(ast.Add,ast.Sub,ast.Mult,ast.Div,ast.Pow)):
            a,b=calc(n.left,depth+1),calc(n.right,depth+1)
            if isinstance(n.op,ast.Add): r=a+b
            elif isinstance(n.op,ast.Sub): r=a-b
            elif isinstance(n.op,ast.Mult): r=a*b
            elif isinstance(n.op,ast.Div): r=a/b
            else:
                if abs(b)>100 or (a<0 and b%1): raise ValueError('exponent')
                r=a**b
        elif isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id in ('sqrt','ln','log') and len(n.args)==1 and not n.keywords:
            r=(math.sqrt if n.func.id=='sqrt' else math.log)(calc(n.args[0],depth+1))
        else: raise ValueError('not a numeric expression')
        if not math.isfinite(r) or abs(r)>1e100: raise ValueError('nonfinite or unbounded')
        return r
    return calc(node)


def one(pattern,s):
    hits=re.findall(pattern,s,re.I)
    return hits[0] if len(hits)==1 else None


def n(pattern,s):
    h=one(pattern,s)
    return float(h) if h is not None else None


def match_numeric(choices,target,law,trace,unit=None,rtol=.025):
    if not math.isfinite(target): return ()
    hit=[]
    for i,c in enumerate(choices):
        raw=text(c).strip().rstrip('.')
        if unit=='mas':
            raw=re.sub(r'\s*(?:mas|milliarcseconds?)\s*$','',raw,flags=re.I)
        elif unit=='deg':
            raw=re.sub(r'\s*(?:°|degrees?|deg)\s*$','',raw,flags=re.I)
        elif unit=='nm':
            if not re.search(r'\bnm\s*$',raw,re.I): continue
            raw=re.sub(r'\s*nm\s*$','',raw,flags=re.I)
        else:
            raw=re.sub(r'\s*(?:times|fold|x)\s*$','',raw,flags=re.I)
        try: candidate=value(raw)
        except (ValueError,SyntaxError,ArithmeticError,TypeError): continue
        # No fixed absolute epsilon that would accept many orders of small values.
        if math.isclose(candidate,target,rel_tol=rtol,abs_tol=1e-13*abs(target)):
            hit.append(i)
    return ((hit[0],law,target,unit,tuple(trace)),) if len(hit)==1 else ()


def inclination(s,choices):
    if not re.search(r'\bisotropic\b',s,re.I) or not re.search(r'\binclinations?\b',s,re.I) or not re.search(r'\bratio\b',s,re.I): return ()
    spans=re.findall(rf'\b({N})\s*(?:to|-)\s*({N})\s*(?:degrees?|deg|°)',s,re.I)
    if len(spans)!=2: return ()
    (lo,hi),(lo2,hi2)=((float(x),float(y)) for x,y in spans)
    if not (0<=lo<hi<=180 and 0<=lo2<hi2<=180): return ()
    prob=lambda a,b: math.cos(math.radians(a))-math.cos(math.radians(b))
    target=prob(lo,hi)/prob(lo2,hi2)
    return match_numeric(choices,target,'isotropic_orientation_solid_angle',('uniform solid angle: density sin(i)','ordered interval integrals'))


def distance_modulus(s,choices):
    if not re.search(r'\b(?:what|find|calculate|determine)[^?]{0,50}\bparallax\b',s,re.I) or not re.search(r'\b(?:milliarcseconds?|mas)\b',s,re.I): return ()
    app=n(rf'\bapparent\s+(?:[a-z]\s+)?magnitude(?:\s+is|\s+of|\s*=|\s*:)\s*({N})',s)
    absolute=n(rf'\babsolute\s+(?:[a-z]\s+)?magnitude(?:\s+in\s+[^.;?]{{1,40}}?)?(?:\s+is|\s+of|\s*=|\s*:)\s*({N})',s)
    if app is None or absolute is None: return ()
    ext=n(rf'\b(?:extinction|absorption)(?:\s+in\s+[^.;?]{{1,25}})?(?:\s+is|\s+of|\s*=)\s*({N})\s*mag\b',s)
    if ext is None:
        measured=n(rf'\b(?:measured|observed)\s+colou?r(?:\s+B\s*-\s*V)?\s*=\s*({N})\s*mag',s)
        intrinsic=n(rf'\bintrinsic\s+colou?r(?:\s+B\s*-\s*V)?(?:\s+of|\s*=|\s+is)\s*({N})\s*mag',s)
        coef=n(rf'\bcoefficient(?:\s+equal\s+to|\s+of|\s*=|\s+is)\s*({N})',s)
        if None not in (measured,intrinsic,coef) and re.search(r'\bcolou?r excess\b',s,re.I) and re.search(r'\b(?:absorption|extinction)\b',s,re.I) and measured>=intrinsic and coef>=0:
            ext=coef*(measured-intrinsic)
        elif re.search(r'\b(?:negligible|no|zero)\s+(?:interstellar\s+)?extinction\b',s,re.I): ext=0.
        else: return ()
    if ext<0: return ()
    d=10**((app-absolute-ext+5)/5)
    return match_numeric(choices,1000/d,'extinction_corrected_distance_modulus',('m-M=5 log10(d/10 pc)+A','parallax(mas)=1000/d(pc)'),unit='mas')


def parallax_flux(s,choices):
    if not re.search(r'\bparallax\b',s,re.I) or not re.search(r'\b(?:brightness|flux)\b',s,re.I) or not re.search(r'\b(?:factor|times)\b',s,re.I): return ()
    old=one(rf'\bparallax(?:\s+of\s+[^.!?]{{1,60}}?)?\s+(?:is\s+measured\s+to\s+be|is|of|=)\s*({N})\s*(milliarcseconds?|mas|arcseconds?|arcsec)\b',s)
    new=n(rf'\bdistance\s+(?:of|=|is)\s*({N})\s*(?:parsecs?|pc)\b',s)
    if old is None or new is None or new<=0: return ()
    par=float(old[0])*(.001 if old[1].lower() in ('mas','milliarcsecond','milliarcseconds') else 1.)
    if par<=0: return ()
    return match_numeric(choices,(1/par/new)**2,'parallax_inverse_square_flux',('d(pc)=1/parallax(arcsec)','constant luminosity: F_new/F_old=(d_old/d_new)^2'))


def stellar_radius(s,choices):
    if not re.search(r'\bstar\b',s,re.I) or not re.search(r'\bsun\b',s,re.I) or not re.search(r'\bradius\b',s,re.I) or not re.search(r'\b(?:peak|peaks|peaked)\b',s,re.I): return ()
    energies=re.findall(rf'\bpeaks?\s+at(?:\s+(?:a\s+)?photon\s+energy\s+of)?\s*({N})\s*eV\b',s,re.I)
    lum=n(rf'\b({N})\s+times\s+(?:as\s+luminous\s+as|the\s+luminosity\s+of)\s+(?:the\s+)?sun\b',s)
    if len(energies)!=2 or lum is None or lum<=0: return ()
    e1,e2=map(float,energies)
    if not (e1>0 and e2>0 and re.search(r'\bstar\b[^.]{0,120}\bpeak',s,re.I) and re.search(r'\bsun\b[^.]{0,100}\bpeak',s,re.I)): return ()
    return match_numeric(choices,math.sqrt(lum)*(e2/e1)**2,'blackbody_relative_stellar_radius',('same spectral coordinate: T/T_sun=E_peak/E_peak_sun','L proportional to R^2 T^4'))


def hydrogen_population(s,choices):
    if re.search(r'\b(?:molecular hydrogen|hydrogen molecule|ionized hydrogen|nonthermal|non-lte)\b',s,re.I): return ()
    if not re.search(r'\bhydrogen atoms?\b',s,re.I) or not re.search(r'\b(?:ratio|relative population)\b',s,re.I) or not re.search(r'\bground state\b',s,re.I): return ()
    level=one(r'\b(first|second|third|fourth)\s+excited\s+state\b',s)
    t=n(rf'\btemperature(?:\s+of\s+[^.!?]{{1,45}}?)?\s+(?:is\s+around|is|of|=)\s*({N})\s*K\b',s)
    if level is None or t is None or not 0<t<1e8: return ()
    # A named excited state may refer to one substate or the entire shell.
    # Require an explicit thermal and degeneracy convention before using shell weights.
    if not re.search(r'\b(?:thermal equilibrium|lte|boltzmann equilibrium)\b',s,re.I) or not re.search(r'\b(?:all degenerate states|statistical weights|degeneracy|whole energy level)\b',s,re.I): return ()
    k={'first':2,'second':3,'third':4,'fourth':5}[level.lower()]
    ans=k*k*math.exp(-RY_EV*(1-1/k**2)/(KB_EV*t))
    return match_numeric(choices,ans,'hydrogen_lte_level_population_ratio',('Boltzmann weights g_n exp(-E_n/kT)','hydrogen g_n/g_1=n^2; E_n-E_1=Ry(1-1/n^2)','conditional on thermal equilibrium'))


def optical_critical(s,choices):
    if not re.search(r'\bcritical angle\b',s,re.I) or not re.search(r'\b(?:find|calculate|what is|determine)\b[^?]{0,60}\bcritical angle\b',s,re.I): return ()
    if re.search(r'\b(?:displacement|shift)\b',s,re.I): return ()
    a=n(rf'\bn\s*_?1\s*=\s*({N})',s); b=n(rf'\bn\s*_?2\s*=\s*({N})',s)
    if a is None or b is None or not a>b>0: return ()
    return match_numeric(choices,math.degrees(math.asin(b/a)),'snell_total_internal_reflection',('incident medium index n1 exceeds n2','sin(theta_c)=n2/n1'),unit='deg')


def find_stellar_relations(question,choices):
    s=' '.join(text(question).split())
    proposals=[]
    for func in (inclination,distance_modulus,parallax_flux,stellar_radius,hydrogen_population,optical_critical,eddington_mass_ratio,brightness_comparison,planetary_irradiation):
        try: proposals.extend(func(s,choices))
        except (ArithmeticError,ValueError,TypeError,IndexError): pass
    return tuple(proposals)


def eddington_mass_ratio(s,choices):
    if not re.search(r'\bEddington limited\b',s,re.I) or not re.search(r'\bratio\b[^?]{0,90}\bmass\b',s,re.I) or not re.search(r'\bblack hole\b',s,re.I):return ()
    # Low-redshift luminosity distance is proportional to z at leading order.
    pairs=re.findall(r'\bquasar\s+([A-Z])\b[^.!?]{0,100}?\bbolometric flux of\s+((?:10\s*\^\s*[+-]?\d+)|(?:[+-]?\d+(?:\.\d+)?(?:e[+-]?\d+)?))\s*W/m\^?2\s+is observed at (?:a )?redshift of\s*z\s*=\s*([0-9]+(?:\.[0-9]+)?)',s,re.I)
    if len(pairs)!=2 or not re.search(r'\bM\s*'+pairs[0][0]+r'\s*/\s*M\s*'+pairs[1][0]+r'\b',s,re.I):return ()
    (a,fa,za),(b,fb,zb)=pairs;za,zb=map(float,(za,zb));fa,fb=value(fa),value(fb)
    if not 0<za<.1 or not 0<zb<.1 or min(fa,fb)<=0:return ()
    return match_numeric(choices,fa/fb*(za/zb)**2,'low_redshift_eddington_mass_ratio',('Eddington luminosity proportional to central mass','L=4 pi d_L^2 F; low-z d_L proportional to z','leading-order Hubble approximation'),rtol=.05)


def brightness_comparison(s,choices):
    if not re.search(r'\b(?:brightest|dimmest|faintest)\b',s,re.I) or not re.search(r'\b(?:no|negligible) extinction\b',s,re.I) or not re.search(r'\bmagnitude\b',s,re.I):return ()
    flux=[]
    for a in choices:
        c=' '.join(text(a).split());app=bool(re.search(r'\bapparent\b',c,re.I));absolute=bool(re.search(r'\babsolute\b',c,re.I))
        if app==absolute:return ()
        vals=re.findall(rf'\b(?:Vmag(?:_\d+)?\s*=|magnitude(?:\s+of|\s*=))\s*({N})',c,re.I)
        if not vals:return ()
        if absolute:
            d=n(rf'\bdistances?\s+of\s+({N})\s*(?:parsecs?|pc)\b',c)
            if d is None or d<=0:return ()
        else:d=10.
        apparent=[float(v)+5*math.log10(d/10) for v in vals]
        flux.append(sum(10**(-.4*m) for m in apparent))
    best=(min if re.search(r'\b(?:dimmest|faintest)\b',s,re.I) else max)(flux)
    hits=[i for i,f in enumerate(flux) if math.isclose(f,best,rel_tol=1e-9)]
    return ((hits[0],'stellar_magnitude_flux_addition',best,None,('absolute magnitudes converted by distance modulus','add component fluxes, not magnitudes','compare all candidate systems under no extinction')),) if len(hits)==1 else ()


def planetary_irradiation(s,choices):
    if not (re.search(r'\bphotosphere temperature\b',s,re.I) and re.search(r'\b(?:same size|equal radii|same radius)\b',s,re.I) and re.search(r'\b(?:receive|receives)\b[^?]{0,60}\b(?:heat|energy|power)\b',s,re.I) and re.search(r'\b(?:times|factor)\b',s,re.I)):return ()
    if re.search(r'\b(?:albedo|emissivity|absorptivity)\b',s,re.I):return ()
    # Bind the same numerator/denominator identities in all ratio clauses.
    p=one(rf'\bphotosphere temperature of the\s+([A-Z])\s+star\s+is\s+({N})\s+times\s+(?:higher|larger)\s+than\s+(?:that of\s+)?(?:the photosphere temperature of\s+)?(?:the\s+)?([A-Z])\s+star',s)
    if not p:return ()
    a,t,b=p
    dist=n(rf'\bplanet\s+{a}\s+is\s+({N})\s+times\s+closer\b[^.!?]{{0,80}}?\bplanet\s+{b}\b',s)
    radius=n(rf'\bplanet\s+{a}\s+has\s+a\s+(?:circumference|radius|diameter)\s+({N})\s+times\s+larger\b[^.!?]{{0,50}}?\bplanet\s+{b}\b',s)
    if dist is None or radius is None or min(float(t),dist,radius)<=0:return ()
    if not re.search(rf'\bplanet\s+{a}\s+receive\b',s,re.I):return ()
    return match_numeric(choices,float(t)**4*dist**2*radius**2,'intercepted_stellar_power_scaling',('equal stellar radii; luminosity scales as photosphere T^4','flux inverse square of orbital distance','intercepted power proportional to planet cross-sectional area','incident radiation, not atmospheric equilibrium or absorbed power'),rtol=.03)
