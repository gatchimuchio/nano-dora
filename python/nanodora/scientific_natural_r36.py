# SPDX-License-Identifier: Apache-2.0
"""R46 science relational reader: typed candidate-blind analytic derivations.

Each schema represents one physical law, not a surname alias or a single answer.
Unknown roles can be recovered algebraically from sufficient observed roles.
All observed roles (including overdetermined data) must be consumed and agree.
Explicit applicability constraints remain mandatory. No evaluation data.
"""
from dataclasses import dataclass
from math import (acos,asin,atan,atan2,ceil,comb,cos,cosh,erf,exp,expm1,
                  factorial,hypot,isfinite,log,log1p,log10,pi,sin,sinh,sqrt,tan,tanh)
from decimal import Decimal, InvalidOperation
from functools import lru_cache
import re
from . import scientific_natural_r35 as prior
base=prior.base
D=dict(prior.D)
G=prior.G; C=prior.C; K=prior.K; RG=prior.RG; H=prior.H
EPS=prior.EPS; MU=prior.MU; SIGMA=prior.SIGMA; AU=prior.AU; PC=prior.PC
E=prior.E; NA=prior.NA; F=prior.F; G0=prior.G0; HB=prior.HB

def dim(name,si,units=(),affine=()):
    D[name]=base.Dimension(si,{si:1.,**dict(units)},dict(affine))
dim('arealRate','m^2/s')
dim('sheetResistance','ohm/sq',[('Ω/sq',1)])
dim('linearConductance','S/m')
dim('magneticSusceptibility','1',[('',1)])
dim('massMagMoment','A m^2/kg')
dim('magneticFieldGradient','T/m')
dim('molarHeat','J/(mol K)',[('J/mol/K',1),('kJ/(mol K)',1e3)])
dim('thermalEffusivity','J/(m^2 K s^0.5)')
dim('diffusionResistance','s/m')
dim('convectiveMassCoefficient','m/s')
dim('lightExposure','lx s')
dim('luminance','cd/m^2')
dim('luminousIntensity','cd')
dim('radiance','W/(m^2 sr)')
dim('solidAngle','sr')
dim('luminousEfficacy','lm/W')
dim('carrierMobility','m^2/(V s)',[('cm^2/(V s)',1e-4)])
dim('carrierDose','m^-2',[('cm^-2',1e4)])
dim('magnetization','A/m')
dim('fieldEnergy','J/m^3')
dim('concentrationGradient','mol/m^4')
dim('partitionRatio','1',[('',1)])
dim('molarEnergy','J/mol',[('kJ/mol',1000)])
dim('firstOrder','s^-1',[('1/s',1),('h^-1',1/3600),('day^-1',1/86400)])
dim('secondOrder','m^3/(mol s)',[('L/(mol s)',.001)])
dim('permittance','F/m^2')
dim('chargeDensity','C/m^3')
dim('electricPotentialGradient','V/m')
dim('dielectricLoss','1',[('',1),('%',.01)])
dim('pressureGradient','Pa/m',[('kPa/m',1000)])
dim('geopotential','m^2/s^2')
dim('geopotentialGradient','m/s^2')
dim('geothermalGradient','K/m',[('K/km',.001)])
dim('salinity','kg/kg',[('g/kg',.001),('ppt',.001),('%',.01)])
dim('isotopeDelta','permil',[('‰',1)])
dim('activityDecay','Bq',[('kBq',1000),('MBq',1e6)])
dim('surfaceRate','mol/(m^2 s)')
dim('relativeHumidity','1',[('',1),('%',.01)])
dim('permeabilityArea','m^2',[('darcy',9.869233e-13),('mD',9.869233e-16)])
dim('dischargePerWidth','m^2/s')
dim('radiativeForcing','W/m^2')
dim('biomassDensity','kg/m^2',[('g/m^2',.001)])
dim('biomassRate','kg/(m^2 s)',[('g/(m^2 yr)',.001/31557600)])
dim('leafAreaIndex','1',[('',1)])
dim('osmolar','mol/m^3',[('Osm/L',1000),('mOsm/L',1)])
dim('populationDensity','m^-2',[('1/m^2',1),('km^-2',1e-6)])
dim('populationGrowth','s^-1',[('yr^-1',1/31557600),('day^-1',1/86400)])
dim('tradeoffUtility','1',[('',1)])
dim('acousticImpedance','kg/(m^2 s)')
dim('hallPetch','Pa m^0.5')
dim('spectralRadianceFreq','W/(m^2 sr Hz)')
dim('currentRate','A/s')
dim('voltageRate','V/s')
dim('linearCharge','C/m')
dim('forcePerLength','N/m')
dim('countRate','s^-1')
dim('volumetricPower','W/m^3')
dim('entropyFlux','W/(m^2 K)')


def role(spec):
    tag,names=spec.split(':',1); c='positive'
    if tag[-1:] in {'?','~','#','%'}:
        tag,c=tag[:-1],{'?':'any','~':'nonnegative','#':'count','%':'probability'}[tag[-1]]
    if tag not in D:raise ValueError(tag)
    return base.Role(tag,c,tuple(names.split('|')))

def valid(v,r):return base.valid(v,r)
def check(cond,v):
    if not cond:raise ValueError('outside physical domain')
    return v

@dataclass(frozen=True)
class Route:
    target:int
    given:tuple
    formula:str
    evaluate:object
@dataclass(frozen=True)
class Law:
    name:str
    domains:tuple
    roles:tuple
    routes:tuple
    guard:object
LAWS=[]

def law(name,domain,roles,formula,fn,guard=None,*,inverse=()):
    rr=tuple(role(x) for x in roles.split(';'))
    keys=tuple(range(len(rr)))
    routes=[Route(0,keys[1:],formula,fn)]
    for target,eq,inv in inverse:
        routes.append(Route(target,tuple(x for x in keys if x!=target),eq,inv))
    if len({n.target for n in routes})!=len(routes) or any(l.name==name for l in LAWS):raise ValueError(name)
    LAWS.append(Law(name,tuple(domain.split('|')),rr,tuple(routes),guard))

def powerlaw(name,domain,roles,formula,coeff,powers,guard=None):
    # One relation Y=k*product(X_i**p_i), with all role values strictly
    # positive. Each nonzero exponent has a unique positive inverse.
    rr=tuple(role(x) for x in roles.split(';'))
    if any(r.constraint not in {'positive','count'} for r in rr) or len(rr)!=len(powers)+1 or any(x==0 for x in powers) or coeff<=0:
        raise ValueError(name)
    def forward(*args):
        if any(v<=0 for v in args):raise ValueError('nonpositive factor')
        return exp(log(coeff)+sum(n*log(v) for n,v in zip(powers,args)))
    def inverse(j):
        def fn(*args):
            # args enumerate all roles except unknown j (Y first).
            yy,*others=args
            result=exp((log(yy)-log(coeff)-sum(powers[k]*log(v) for k,v in zip((k for k in range(len(powers)) if k!=j-1),others)))/powers[j-1])
            # Counts are discrete. Only accept arithmetic noise near exactly
            # representable integral solutions; no approximation of a
            # genuinely fractional count.
            if rr[j].constraint=='count':
                n=round(result)
                if n<=0 or abs(result-n)>min(1e-7,abs(result)*1e-10):raise ValueError('nonintegral recovered count')
                return n
            return result
        return fn
    law(name,domain,roles,formula,forward,guard,inverse=tuple((j,'positive analytic inverse of '+formula,inverse(j)) for j in range(1,len(rr))))

def convert(raw,r,*,target_unit=None):
    if not isinstance(raw,str):return None
    mo=base._QTY.fullmatch(base.norm(raw).strip())
    if not mo:return None
    q,u=mo.groups();u=base.unit(u);d=D[r.dimension]
    if not u and target_unit is not None:u=target_unit
    try:
        n=Decimal(q); v=float(n); p=float(Decimal(1).scaleb(n.as_tuple().exponent))/2
        if u in d.units:return v*d.units[u],abs(p*d.units[u]),u
        if u in d.affine:return v+d.affine[u],abs(p),u
    except (InvalidOperation,ArithmeticError,ValueError,OverflowError):pass
    return None

@lru_cache(maxsize=2048)
def domain_prefix(domain):
    # Alternative natural forms are finite and anchored; no free-text erasure.
    return re.compile(r'^(?:(?:a|an|the)\s+)?'+re.escape(domain)+r'(?:\s+(?:has|with|is characterized by|having|is observed with|where|is described by|given|whose measured quantities are)\s+|\s*[:;,]\s*|\.\s+)(.+)$',re.I)

def observe(body,l):
    for dom in l.domains:
        hit=domain_prefix(dom).fullmatch(body)
        if not hit:continue
        aliases=tuple(n for r in l.roles for n in r.names)
        clauses=base.separators(aliases).split(hit[1])
        if not 1<=len(clauses)<=len(l.roles):continue
        values={};witness=[]
        for p in clauses:
            matches={}
            for i,r in enumerate(l.roles):
                for a in r.names:
                    m=base.field_pattern(a).fullmatch(p) or base.reverse_pattern(a).fullmatch(p)
                    if m:
                        cv=convert(m[1],r)
                        if cv is not None and valid(cv[0],r):matches[i]=(cv[0],m[1])
            if len(matches)!=1:break
            i,(v,raw)=next(iter(matches.items()))
            if i in values:break
            values[i]=v;witness.append((i,v,raw))
        if len(values)==len(clauses):return values,tuple(sorted(witness)),dom
    return None

def goal_match(goal,l):
    g=re.sub(r'^(?:(?:the|its|a|an|value of)\s+)+','',goal.strip(' .?!'),flags=re.I)
    g=re.sub(r'\s*,?\s+(?:expressed|measured|reported|given) in\s+',' in ',g,flags=re.I)
    g=re.sub(r'\s*\(in ([^)]+)\)$',r' in \1',g,flags=re.I)
    hits=set()
    for i,r in enumerate(l.roles):
        for alias in r.names:
            a=re.escape(alias);d=D[r.dimension]
            m=re.fullmatch(a+r'(?:\s+in\s+(.+))?',g,re.I)
            if m:
                u=base.unit(m[1]) if m[1] else None
                if u and u.casefold()=='si units':u=d.si
                if u is None or u in d.units or u in d.affine:hits.add((i,u,None))
            if re.fullmatch(r'sign of (?:the )?'+a,g,re.I):hits.add((i,None,('sign',0.)))
            m=re.fullmatch(r'(?:relation of|comparison of) (?:the )?'+a+r' (?:to|with) (.+)',g,re.I)
            if m:
                v=convert(m[1],r)
                if v is not None and isfinite(v[0]):hits.add((i,None,('compare',v[0])))
            m=re.fullmatch(r'whether (?:the )?'+a+r' (?:is|would be) (greater than|less than|at least|at most|equal to|not equal to) (.+)',g,re.I)
            if m:
                v=convert(m[2],r)
                if v is not None and isfinite(v[0]):hits.add((i,None,(m[1].casefold(),v[0])))
    return next(iter(hits)) if len(hits)==1 else None

def select(choices,v,r,display):
    if not 2<=len(choices)<=26:return None
    hits=[]
    for i,c in enumerate(choices):
        if not isinstance(c,str) or len(c)>120:return None
        a=convert(c,r,target_unit=display)
        if a is None or not isfinite(a[0]):return None
        n,precision,_=a
        tolerance=max(abs(v)*1e-8,min(abs(v)*.015,precision),1e-12 if v==0 else 0)
        if abs(n-v)<=tolerance:hits.append(i)
    return hits[0] if len(hits)==1 else None

def complete(l,values,key):
    # Do not return a value merely by copying an observed target. If target
    # was also observed it must be consistent with a separately derived value.
    possible=[]
    for rt in l.routes:
        if rt.target!=key or not set(rt.given).issubset(values):continue
        try:
            v=float(rt.evaluate(*(values[k] for k in rt.given)))
            if not valid(v,l.roles[key]):continue
            if key in values and abs(values[key]-v)>1e-10*max(abs(values[key]),abs(v),1e-100):continue
            state=dict(values);state[key]=v
            if set(state)!=set(range(len(l.roles))):continue
            if l.guard and not l.guard(*(state[i] for i in range(len(l.roles)))):continue
            # All declared routes must predict the same recovered state
            # when numerically well defined; reject contradictions.
            for other in l.routes:
                if other.target==key:continue
                expected=float(other.evaluate(*(state[i] for i in other.given)))
                actual=state[other.target]
                if not isfinite(expected) or abs(expected-actual)>1e-7*max(abs(expected),abs(actual),1e-100):
                    break
            else:possible.append((v,rt))
        except (ArithmeticError,ValueError,TypeError,OverflowError):continue
    return possible[0] if len(possible)==1 else None

def find_scientific_natural_r36(question,choices):
    if not isinstance(question,str) or not 12<=len(question)<=3600 or not isinstance(choices,(list,tuple)):return ()
    interpretations={}
    for body,goal in base.views(base.norm(question).strip(' .?!')):
        for l in LAWS:
            if not any(domain_prefix(d).fullmatch(body) for d in l.domains):continue
            t=goal_match(goal,l);obs=observe(body,l)
            if t is None or obs is None:continue
            vals,trace,domain=obs;key,display,rel=t
            computed=complete(l,vals,key)
            if computed is None:continue
            value,rt=computed
            interpretations[(l.name,key,display,rel,tuple(sorted(vals.items())))]=(l,key,display,rel,value,rt,trace,domain)
    if len(interpretations)!=1:return ()
    l,k,u,rel,v,rt,obs,dom=next(iter(interpretations.values()));r=l.roles[k]
    if rel is None:i=select(choices,v,r,u)
    else:
        decision=base.relation_decision(v,rel[0],rel[1])
        if decision is None:return ()
        i=base.selected_relation(choices,decision)
    if i is None:return ()
    tr=('complete typed R46 law domain='+dom,*(f'observed {l.roles[x].names[0]}={raw} = {a:.17g} {D[l.roles[x].dimension].si}' for x,a,raw in obs),
        'law='+rt.formula,f'derived {r.names[0]}={v:.17g} {D[r.dimension].si}')
    if rel is not None:return ((i,'natural_r36:'+l.name+':'+str(k)+':relation',decision,'relation',tr+(f'relation {rel[0]} {rel[1]:.17g} {D[r.dimension].si}: {decision}',)),)
    return ((i,'natural_r36:'+l.name+':'+str(k),v,D[r.dimension].si,tr),)

# R46 specific laws follow.
powerlaw('specific_impulse_momentum','mechanical impulse applied to body per unit mass','speed:change in speed magnitude;linearImpulse:net impulse magnitude;mass:body mass','Δv=J/m',1,[1, -1])
powerlaw('work_constant_aligned','constant force parallel to displacement','energy:mechanical work;force:parallel force;length:displacement magnitude','W=Fx',1,[1, 1])
law('work_constant_angle','constant force at fixed angle to displacement','energy?:signed mechanical work;force:force magnitude;length:displacement magnitude;angle~:angle between force and displacement','W=Fd cos θ',lambda f,d,t:f*d*cos(t),lambda w,f,d,t:t<=pi)
law('parallel_force_component','force vector at known angle to positive reference axis','force?:signed parallel component;force:force magnitude;angle~:angle to axis','Fx=F cos θ',lambda f,a:f*cos(a),lambda x,f,a:a<=pi)
law('transverse_force_component','force vector in upper half plane with known angle to horizontal','force~:transverse component;force:force magnitude;angle~:angle from positive horizontal','Fy=F sin θ',lambda f,a:f*sin(a),lambda y,f,a:a<=pi)
law('two_force_resultant','two coplanar force vectors at specified included angle','force~:resultant force magnitude;force:first force magnitude;force:second force magnitude;angle~:included angle','R=√(F1²+F2²+2F1F2 cos θ)',lambda a,b,t:sqrt(a*a+b*b+2*a*b*cos(t)),lambda r,a,b,t:t<=pi)
powerlaw('specific_momentum_flow','steady uniform momentum flow through cross section','force:axial momentum flux;massflow:mass flow rate;speed:axial speed','Jdot=ṁv',1,[1, 1])
law('two_body_elastic_collision_first','one dimensional perfectly elastic collision of two point masses','speed?:first final signed velocity;mass:first mass;mass:second mass;speed?:first initial signed velocity;speed?:second initial signed velocity','v1=((m1-m2)u1+2m2u2)/(m1+m2)',lambda a,b,u,v:((a-b)*u+2*b*v)/(a+b))
law('two_body_inelastic_energy_loss','one dimensional perfectly inelastic collision of two point masses','energy~:kinetic energy loss;mass:first mass;mass:second mass;speed?:first initial signed velocity;speed?:second initial signed velocity','ΔK=μ(u1-u2)^2/2',lambda a,b,u,v:a*b*(u-v)**2/(2*(a+b)))
law('restitution_from_speeds','one dimensional collision with approach and separation measured','scalar%:coefficient of restitution;speed~:relative separation speed;speed:relative approach speed','e=vs/va',lambda s,a:s/a,lambda e,s,a:s<=a)
law('two_particle_cm_kinetic','two point particles with signed collinear velocities','energy~:kinetic energy of center of mass;mass:first mass;mass:second mass;speed?:first signed velocity;speed?:second signed velocity','Kcm=(m1v1+m2v2)^2/[2(m1+m2)]',lambda a,b,u,v:(a*u+b*v)**2/(2*(a+b)))
powerlaw('uniform_rod_end_inertia','thin uniform rigid rod about perpendicular axis through an end','inertia:moment of inertia;mass:rod mass;length:rod length','I=mL²/3',0.3333333333333333,[1, 2])
powerlaw('solid_sphere_diameter_inertia','solid uniform sphere about diameter','inertia:moment of inertia;mass:sphere mass;length:sphere radius','I=2mR²/5',0.4,[1, 2])
powerlaw('thin_ring_central_inertia','thin circular hoop about perpendicular symmetry axis','inertia:moment of inertia;mass:hoop mass;length:hoop radius','I=mR²',1,[1, 2])
powerlaw('rotation_transverse_disk','thin uniform circular disk about a diameter','inertia:moment of inertia;mass:disk mass;length:disk radius','I=mR²/4',0.25,[1, 2])
powerlaw('flat_plate_centroid_inertia_axis','thin uniform rectangular plate about centroidal axis parallel to long side','inertia:mass moment of inertia;mass:plate mass;length:perpendicular width','I=mb²/12',0.08333333333333333,[1, 2])
law('solid_cylinder_transverse_inertia','uniform solid cylinder about centered transverse axis','inertia:mass moment of inertia;mass:cylinder mass;length:cylinder radius;length:cylinder length','I=m(3R²+L²)/12',lambda m,r,l:m*(3*r*r+l*l)/12)
powerlaw('rolling_ring_kinetic','thin hoop rolling without slipping','energy:total kinetic energy;mass:hoop mass;speed:center speed','K=mv²',1,[1, 2])
powerlaw('rolling_cylinder_kinetic','solid uniform cylinder rolling without slipping','energy:total kinetic energy;mass:cylinder mass;speed:center speed','K=3mv²/4',0.75,[1, 2])
law('rotation_kinetic_difference','rigid object changing angular speed about inertia-fixed axis','energy?:change in rotational kinetic energy;inertia:moment of inertia;angularspeed?:initial angular velocity;angularspeed?:final angular velocity','ΔK=I(ωf²-ωi²)/2',lambda i,a,b:.5*i*(b*b-a*a))
powerlaw('simple_pendulum_small_amplitude','ideal simple pendulum under uniform gravity and infinitesimal amplitude','time:oscillation period;length:pendulum length;accel:gravity magnitude','T=2π√(l/g)',6.283185307179586,[0.5, -0.5])
powerlaw('conical_pendulum_fixed_angle','conical pendulum in uniform gravity at fixed nonzero angle with known vertical projection','time:rotation period;length:vertical projection of string;accel:gravity magnitude','T=2π√(h/g)',6.283185307179586,[0.5, -0.5])
powerlaw('spring_oscillator_energy_amplitude','ideal one dimensional spring oscillator','energy:total oscillator energy;spring:spring constant;length:oscillation amplitude','E=kA²/2',0.5,[1, 2])
law('spring_oscillator_velocity_at_position','ideal one dimensional spring oscillator with specified position','speed~:speed magnitude;spring:spring constant;mass:oscillating mass;length:amplitude;length?:signed displacement','v=√[k(A²-x²)/m]',lambda k,m,a,x:sqrt(k*(a*a-x*x)/m),lambda v,k,m,a,x:abs(x)<=a)
powerlaw('physical_pendulum_period','rigid physical pendulum in small angle limit','time:oscillation period;inertia:pivot inertia;mass:mass;accel:gravity magnitude;length:center of mass distance','T=2π√(I/(mgd))',6.283185307179586,[0.5, -0.5, -0.5, -0.5])
law('two_spring_parallel_osc_period','mass on two massless parallel ideal springs','time:small oscillation period;mass:oscillating mass;spring:first stiffness;spring:second stiffness','T=2π√(m/(k1+k2))',lambda m,a,b:2*pi*sqrt(m/(a+b)))
powerlaw('axial_bar_elongation','uniform linear elastic bar with small tensile extension','length:axial extension;force:tensile force;length:original length;pressure:young modulus;area:cross section area','δ=FL/(EA)',1,[1, 1, -1, -1],lambda y,f,l,e,a:y/l<.01)
powerlaw('axial_rod_linear_stiffness','uniform linear elastic axial rod','spring:axial stiffness;pressure:young modulus;area:cross section area;length:original length','k=EA/L',1,[1, 1, -1])
powerlaw('cantilever_tip_stiffness','small deflection linear elastic cantilever with tip force','spring:transverse tip stiffness;pressure:young modulus;areaMoment:section second moment;length:cantilever span','k=3EI/L³',3,[1, 1, -3])
powerlaw('shear_strain_from_displacement','small simple shear deformation of rectangular specimen','scalar:shear strain;length:shear displacement;length:specimen height','γ=δ/h',1,[1, -1],lambda y,d,h:y<.02)
law('plane_stress_von_mises','isotropic ductile continuum under known plane stress state','pressure~:von mises equivalent stress;pressure?:first normal stress;pressure?:second normal stress;pressure?:in plane shear stress','σv=√(σx²-σxσy+σy²+3τ²)',lambda a,b,t:sqrt(a*a-a*b+b*b+3*t*t))
law('isotropic_3d_volume_strain','isotropic elastic body under small principal normal stresses','scalar?:volumetric strain;pressure:young modulus;scalar?:poisson ratio;pressure?:first normal stress;pressure?:second normal stress;pressure?:third normal stress','εv=(1-2ν)(σ1+σ2+σ3)/E',lambda e,n,a,b,c:(1-2*n)*(a+b+c)/e,lambda v,e,n,a,b,c:-1<n<.5 and max(abs(a),abs(b),abs(c))/e<.01)
powerlaw('rectangular_section_first_moment','rectangular area evaluated about edge','sectionMod:first moment of area;length:rectangle width;length:rectangle height','Q=bh²/2',0.5,[1, 2])
law('composite_symmetric_area_inertia','symmetric composite section formed by two equal subareas','areaMoment:total second moment of area;areaMoment:each centroidal second moment;area:each subarea;length:each centroid offset','I=2(Ic+Ad²)',lambda j,a,d:2*(j+a*d*d))
powerlaw('rect_beam_max_shear','rectangular cross section beam in elementary shear theory','pressure:maximum transverse shear stress;force:transverse shear force;area:section area','τmax=3V/(2A)',1.5,[1, -1])
powerlaw('circular_beam_max_shear','solid circular section beam in elementary shear theory','pressure:maximum transverse shear stress;force:transverse shear force;area:section area','τmax=4V/(3A)',1.3333333333333333,[1, -1])
powerlaw('torsion_solid_shaft_stress_radius','solid circular elastic shaft under torque','pressure:maximum shear stress;torque:torque magnitude;length:shaft radius','τ=2T/(πr³)',0.6366197723675814,[1, -3])
law('grain_size_hall_petch','isotropic aggregate modeled by hall petch relation','pressure:yield stress;pressure:friction stress;hallPetch:hall petch coefficient;length:mean grain diameter','σy=σ0+k/√d',lambda s,k,d:s+k/sqrt(d))
law('engineering_true_strain','homogeneous tensile strain beyond infinitesimal extension with measured engineering strain','scalar?:true logarithmic axial strain;scalar?:engineering axial strain','εtrue=ln(1+εeng)',lambda e:log1p(e),lambda y,e:e>-1,inverse=((1,'εeng=exp(εtrue)-1',lambda y:expm1(y)),))
law('engineering_true_stress_before_necking','uniform volume conserving tensile deformation before necking','pressure:true axial stress;pressure:engineering axial stress;scalar~:engineering extension','σtrue=σeng(1+εeng)',lambda s,e:s*(1+e))
powerlaw('indentation_hardness_force_area','indentation hardness by projected contact area definition','pressure:indentation hardness;force:indentation force;area:projected contact area','H=F/A',1,[1, -1])
law('mixture_iso_strain_modulus','two phase composite under ideal longitudinal isostrain assumption','pressure:effective axial modulus;pressure:first phase modulus;pressure:second phase modulus;scalar%:first phase volume fraction','E=f E1+(1-f)E2',lambda a,b,x:x*a+(1-x)*b)
law('mixture_iso_stress_modulus','two phase composite under ideal transverse isostress assumption','pressure:effective axial modulus;pressure:first phase modulus;pressure:second phase modulus;scalar%:first phase volume fraction','1/E=f/E1+(1-f)/E2',lambda a,b,x:1/(x/a+(1-x)/b))
law('solid_void_fraction_density','porous solid with negligible void mass','scalar%:void volume fraction;density:bulk density;density:solid skeleton density','φ=1-ρb/ρs',lambda b,s:1-b/s,lambda y,b,s:b<=s,inverse=((1,'ρb=(1-φ)ρs',lambda y,s:(1-y)*s),(2,'ρs=ρb/(1-φ)',lambda y,b:b/(1-y)),))
powerlaw('solid_specific_modulus','homogeneous solid material with known elastic modulus and density','specificEnergy:specific elastic modulus;pressure:young modulus;density:material density','E/ρ',1,[1, -1])
powerlaw('solid_longitudinal_rod_wave','thin elastic rod under long wavelength extensional wave','speed:longitudinal wave speed;pressure:young modulus;density:mass density','v=√(E/ρ)',1,[0.5, -0.5])
powerlaw('solid_shear_wave_speed','isotropic elastic solid with uniform density','speed:shear wave speed;pressure:shear modulus;density:solid density','vs=√(G/ρ)',1,[0.5, -0.5])
law('solid_p_wave_isotropic','isotropic elastic solid under small longitudinal elastic waves','speed:longitudinal wave speed;pressure:bulk modulus;pressure:shear modulus;density:mass density','vp=√((K+4G/3)/ρ)',lambda k,g,r:sqrt((k+4*g/3)/r))
powerlaw('grain_boundary_area_specific','ideal cubical equal grains ignoring shared boundary double count','perLength:grain boundary area per volume;length:grain edge length','S/V=3/d',3,[-1])
powerlaw('surface_specific_sphere_powder','monodisperse spherical solid particles with negligible overlap','areaPerMass:specific external area;density:particle mass density;length:particle diameter','a=6/(ρd)',6,[-1, -1])
powerlaw('surface_energy_creation','reversible isothermal creation of one new interface of fixed surface tension','energy:surface work;surfacetension:surface free energy per area;area:new surface area','W=γA',1,[1, 1])
powerlaw('crystal_cubic_planar_spacing','simple cubic crystal plane family indexed by axial integer only','length:plane spacing;length:cubic lattice constant;scalar#:nonzero index magnitude','d=a/|h|',1,[1, -1],lambda y,a,h:h==int(h))
law('crystal_cubic_miller_spacing','cubic crystal plane family specified by miller indices','length:interplanar spacing;length:lattice constant;scalar?:first miller index;scalar?:second miller index;scalar?:third miller index','d=a/√(h²+k²+l²)',lambda a,h,k,l:a/sqrt(h*h+k*k+l*l),lambda y,a,h,k,l:all(i==int(i) for i in (h,k,l)) and h*h+k*k+l*l>0)
powerlaw('crystal_fcc_radius_lattice','face centered cubic hard sphere packing model','length:nearest atomic radius;length:lattice constant','r=a√2/4',0.3535533905932738,[1])
powerlaw('crystal_bcc_radius_lattice','body centered cubic hard sphere packing model','length:atomic radius;length:lattice constant','r=a√3/4',0.4330127018922193,[1])
powerlaw('crystal_sc_density','simple cubic monatomic crystal with one atom per unit cell','density:crystal mass density;molarmass:atomic molar mass;length:lattice constant','ρ=M/(NA a³)',1.6605390671738466e-24,[1, -3])
powerlaw('crystal_bcc_density','body centered cubic monatomic crystal with two atoms per cell','density:crystal mass density;molarmass:atomic molar mass;length:lattice constant','ρ=2M/(NA a³)',3.321078134347693e-24,[1, -3])
powerlaw('crystal_fcc_density','face centered cubic monatomic crystal with four atoms per cell','density:crystal mass density;molarmass:atomic molar mass;length:lattice constant','ρ=4M/(NA a³)',6.642156268695386e-24,[1, -3])
law('binary_solid_rule_lever','two phase coexistence with composition along straight tie line','scalar%:fraction of beta phase;scalar%:overall composition;scalar%:alpha composition;scalar%:beta composition','fβ=(x-xα)/(xβ-xα)',lambda x,a,b:(x-a)/(b-a),lambda f,x,a,b:a<=x<=b and a<b,inverse=((1,'x=xα+fβ(xβ-xα)',lambda f,a,b:a+f*(b-a)),))
powerlaw('buoyancy_archimedes','submerged body in static uniform fluid','force:buoyancy magnitude;density:fluid density;accel:gravity magnitude;volume:displaced fluid volume','F=ρgV',1,[1, 1, 1])
law('floating_fraction','freely floating uniform object in static denser fluid','scalar%:submerged volume fraction;density:object density;density:fluid density','f=ρobject/ρfluid',lambda a,b:a/b,lambda f,a,b:a<=b)
powerlaw('steady_incompressible_continuity','steady incompressible uniform cross sectional flow','flow:volume flow rate;area:flow area;speed:mean normal speed','Q=Av',1,[1, 1])
law('coastline_mass_balance','steady catchment with rainfall and losses over uniform surface','flow~:net runoff rate;speed~:mean rainfall rate;speed~:mean loss rate;area:catchment area','Q=(p-l)A',lambda p,l,a:(p-l)*a,lambda q,p,l,a:p>=l)
powerlaw('stationary_water_column_loading','uniform water column mass per horizontal area','areaDensity:mass per area;density:water density;length:column height','m/A=ρh',1,[1, 1])
powerlaw('river_discharge_width_depth','uniform rectangular river cross section with measured mean speed','flow:discharge;length:channel width;length:mean depth;speed:mean speed','Q=bdv',1,[1, 1, 1])
powerlaw('darcy_groundwater_discharge','fully saturated porous medium under linear hydraulic gradient','flow:volumetric discharge;speed:hydraulic conductivity;area:cross sectional area;scalar:hydraulic gradient magnitude','Q=K A i',1,[1, 1, 1])
powerlaw('darcy_intrinsic_conductivity','saturated porous medium with intrinsic permeability and fluid properties','speed:hydraulic conductivity;permeabilityArea:intrinsic permeability;density:fluid density;accel:gravity magnitude;viscosity:dynamic viscosity','K=kρg/μ',1,[1, 1, 1, -1])
powerlaw('groundwater_seepage_speed','fully saturated porous medium with known darcy velocity and effective porosity','speed:interstitial seepage speed;speed:darcy flux magnitude;scalar:effective porosity','vs=q/n',1,[1, -1],lambda y,q,n:n<=1)
powerlaw('water_table_transmissivity','homogeneous saturated aquifer of uniform thickness','arealRate:transmissivity;speed:hydraulic conductivity;length:saturated thickness','T=Kb',1,[1, 1])
powerlaw('hydrologic_residence_time','steady well mixed reservoir with constant outflow','time:mean hydraulic residence time;volume:reservoir volume;flow:outflow rate','τ=V/Q',1,[1, -1])
powerlaw('rainfall_volume','uniform accumulated precipitation over horizontal catchment footprint','volume:precipitation volume;length:accumulated rainfall depth;area:horizontal area','V=hA',1,[1, 1])
law('soil_water_volumetric_content','soil specimen with wet and dry masses and sample bulk volume','scalar%:volumetric water content;mass:wet mass;mass:dry mass;density:water density;volume:bulk sample volume','θ=(Mw-Md)/(ρwV)',lambda w,d,r,v:(w-d)/(r*v),lambda y,w,d,r,v:w>=d)
law('soil_gravimetric_water_content','soil specimen with wet and dry masses','scalar~:gravimetric water content;mass:wet mass;mass:dry mass','w=(Mw-Md)/Md',lambda w,d:w/d-1,lambda y,w,d:w>=d)
law('soil_degree_saturation','porous soil with water content and porosity','scalar%:degree of saturation;scalar%:volumetric water content;scalar%:porosity','S=θ/n',lambda t,n:t/n,lambda y,t,n:0<n and t<=n)
powerlaw('soil_bulk_mass_density','soil sample with dry mass and total bulk volume','density:dry bulk density;mass:dry mass;volume:bulk volume','ρd=Md/V',1,[1, -1])
law('soil_void_ratio','porous solid with measured porosity','scalar~:void ratio;scalar%:porosity','e=n/(1-n)',lambda n:n/(1-n),lambda e,n:n<1,inverse=((1,'n=e/(1+e)',lambda e:e/(1+e)),))
powerlaw('rock_strain_rate_observed','homogeneous specimen with steady deformation','rate:axial strain rate magnitude;speed:extension rate magnitude;length:initial gauge length','εdot=v/L',1,[1, -1])
powerlaw('geologic_stratum_pressure','horizontal homogeneous rock overburden under constant gravity','pressure:lithostatic pressure increment;density:rock bulk density;accel:gravity magnitude;length:layer thickness','P=ρgz',1,[1, 1, 1])
law('isothermal_atmosphere_density_ratio','hydrostatic isothermal ideal atmosphere with constant gravitation','scalar:upper to lower density ratio;accel:gravity magnitude;length~:elevation gain;specheat:specific gas constant;temp:absolute temperature','ρ2/ρ1=exp(-gΔz/(RT))',lambda g,z,r,t:exp(-g*z/(r*t)))
powerlaw('atmosphere_scale_height','hydrostatic isothermal ideal atmosphere under constant gravity','length:pressure scale height;specheat:specific gas constant;temp:absolute temperature;accel:gravity magnitude','H=RT/g',1,[1, 1, -1])
powerlaw('geostrophic_wind_magnitude','large scale steady horizontal geostrophic balance at specified nonzero coriolis parameter','speed:geostrophic wind speed;pressureGradient:horizontal pressure gradient magnitude;density:air density;rate:coriolis parameter magnitude','v=|∇p|/(ρ|f|)',1,[1, -1, -1])
law('coriolis_parameter_latitude','planet rotating uniformly with latitude specified','rate?:signed coriolis parameter;angularspeed:rotation angular speed;angle?:latitude','f=2Ωsin φ',lambda w,l:2*w*sin(l),lambda x,w,l:abs(l)<=pi/2)
powerlaw('rossby_number','large scale rotating flow with known speed and coriolis parameter','scalar:rossby number;speed:flow speed;rate:coriolis parameter magnitude;length:horizontal length scale','Ro=U/(fL)',1,[1, -1, -1])
powerlaw('shallow_water_wave_speed','linear long gravity wave in uniform shallow water','speed:wave speed;accel:gravity magnitude;length:mean water depth','c=√(gh)',1,[0.5, 0.5])
powerlaw('storm_water_area_runoff','rational hydrology model with fixed runoff coefficient','flow:peak runoff estimate;scalar:runoff coefficient;speed:uniform rainfall intensity;area:catchment area','Q=CiA',1,[1, 1, 1],lambda q,c,i,a:c<=1)
powerlaw('seismic_time_distance','uniform medium with known constant seismic wave speed','length:path length;speed:wave speed;time:travel time','d=vt',1,[1, 1])
law('seismic_vp_vs_ratio_poisson','isotropic linear elastic medium with longitudinal and shear speeds','scalar?:poisson ratio estimate;speed:longitudinal wave speed;speed:shear wave speed','ν=(vp²-2vs²)/(2(vp²-vs²))',lambda p,s:(p*p-2*s*s)/(2*(p*p-s*s)),lambda n,p,s:p>s and -1<n<.5)
powerlaw('seismic_impedance','longitudinal plane elastic wave in homogeneous medium','acousticImpedance:acoustic impedance;density:medium density;speed:wave speed','Z=ρc',1,[1, 1])
powerlaw('geodetic_area_spherical_patch','small patch on spherical planet at equator with negligible curvature variation','area:surface patch area;length:planet radius;angle:latitude angular extent;angle:longitude angular extent','A≈R²ΔφΔλ',1,[2, 1, 1],lambda a,r,x,y:max(x,y)<=.01)
powerlaw('ocean_hydrostatic_mass','water column with measured pressure difference and uniform gravity','areaDensity:mass per unit horizontal area;pressure:pressure difference;accel:gravity magnitude','M/A=Δp/g',1,[1, -1])
law('ocean_salinity_mass_mix','two nonreacting water samples mixed with no mass change','salinity~:mixed salinity;mass:first water mass;salinity~:first salinity;mass:second water mass;salinity~:second salinity','s=(m1s1+m2s2)/(m1+m2)',lambda a,x,b,y:(a*x+b*y)/(a+b))
powerlaw('ocean_surface_fetch_time','water wave packet of constant group speed along given distance','time:wave group travel time;length:propagation distance;speed:group speed','t=x/cg',1,[1, -1])
law('ideal_gas_mixture_partial_pressure','ideal gas mixture at uniform pressure with species amounts','pressure~:species partial pressure;pressure:total pressure;amount~:species amount;amount:total amount','pi=P ni/nt',lambda p,n,t:p*n/t,lambda y,p,n,t:n<=t)
powerlaw('ideal_gas_average_translational_energy','classical ideal gas in thermal equilibrium','energy:average translational energy per particle;temp:absolute temperature','〈K〉=3kBT/2',2.0709735e-23,[1])
powerlaw('ideal_gas_monomolecular_energy_density','classical monatomic ideal gas in thermal equilibrium','energyDensity:translational energy density;pressure:gas pressure','u=3p/2',1.5,[1])
law('ideal_gas_internal_energy_polyatomic','ideal gas with fixed active quadratic degrees of freedom','energy:internal thermal energy;scalar:active quadratic degrees of freedom;amount:gas amount;temp:absolute temperature','U=f nRT/2',lambda f,n,t:f*n*RG*t/2,lambda y,f,n,t:f==int(f))
powerlaw('intensive_extensive_heat_capacity','homogeneous equilibrium sample of fixed specific heat','heatcap:sample heat capacity;mass:sample mass;specheat:specific heat capacity','C=m c',1,[1, 1])
law('isobaric_energy_and_work','closed ideal gas undergoing constant pressure expansion','energy?:heat transfer into gas;energy?:internal energy change;pressure:constant pressure;volume?:signed volume change','Q=ΔU+pΔV',lambda u,p,v:u+p*v,inverse=((1,'ΔU=Q-pΔV',lambda y,p,v:y-p*v),(3,'ΔV=(Q-ΔU)/p',lambda y,u,p:(y-u)/p),))
law('ideal_gas_isothermal_work','reversible isothermal closed ideal gas with measured initial and final volumes','energy?:work by gas;amount:gas amount;temp:absolute temperature;volume:initial volume;volume:final volume','W=nRT ln(V2/V1)',lambda n,t,a,b:n*RG*t*log(b/a))
law('entropy_isothermal_reversible','reversible heat exchange at fixed absolute temperature','entropy?:entropy change;energy?:reversible heat input;temp:absolute temperature','ΔS=Qrev/T',lambda q,t:q/t,inverse=((1,'Qrev=TΔS',lambda y,t:y*t),))
law('entropy_gas_isothermal','reversible isothermal ideal gas with changing volume','entropy?:gas entropy change;amount:gas amount;volume:initial volume;volume:final volume','ΔS=nR ln(V2/V1)',lambda n,a,b:n*RG*log(b/a))
law('entropy_mixing_heat_capacities','insulated equilibration of two bodies with constant heat capacities','temp:common equilibrium temperature;heatcap:first heat capacity;temp:first initial temperature;heatcap:second heat capacity;temp:second initial temperature','Tf=(C1T1+C2T2)/(C1+C2)',lambda c,a,d,b:(c*a+d*b)/(c+d))
law('free_energy_enthalpy_entropy','closed homogeneous system with known enthalpy and entropy at fixed temperature','energy?:gibbs free energy;energy?:enthalpy;temp:absolute temperature;entropy?:entropy','G=H-TS',lambda h,t,s:h-t*s,inverse=((1,'H=G+TS',lambda g,t,s:g+t*s),(3,'S=(H-G)/T',lambda g,h,t:(h-g)/t),))
law('helmholtz_energy','closed homogeneous system with internal energy and entropy at fixed temperature','energy?:helmholtz free energy;energy?:internal energy;temp:absolute temperature;entropy?:entropy','A=U-TS',lambda u,t,s:u-t*s,inverse=((1,'U=A+TS',lambda a,t,s:a+t*s),(3,'S=(U-A)/T',lambda a,u,t:(u-a)/t),))
law('enthalpy_state_definition','closed simple compressible equilibrium system with state quantities','energy?:enthalpy;energy?:internal energy;pressure:pressure;volume:volume','H=U+pV',lambda u,p,v:u+p*v,inverse=((1,'U=H-pV',lambda h,p,v:h-p*v),))
law('closed_system_first_law','closed system with heat into and work by system sign convention','energy?:internal energy change;energy?:heat into system;energy?:work by system','ΔU=Q-W',lambda q,w:q-w,inverse=((1,'Q=ΔU+W',lambda u,w:u+w),(2,'W=Q-ΔU',lambda u,q:q-u),))
law('carnot_heat_engine_efficiency','reversible heat engine between two fixed thermal reservoirs','scalar%:thermal efficiency;temp:hot reservoir temperature;temp:cold reservoir temperature','η=1-Tc/Th',lambda h,c:1-c/h,lambda e,h,c:h>c,inverse=((1,'Th=Tc/(1-η)',lambda e,c:c/(1-e)),(2,'Tc=Th(1-η)',lambda e,h:h*(1-e)),))
law('carnot_refrigeration_cop','reversible refrigerator between thermal reservoirs','scalar:coefficient of performance;temp:hot reservoir temperature;temp:cold reservoir temperature','COP=Tc/(Th-Tc)',lambda h,c:c/(h-c),lambda e,h,c:h>c)
law('carnot_heat_pump_cop','reversible heat pump between thermal reservoirs','scalar:heating coefficient of performance;temp:hot reservoir temperature;temp:cold reservoir temperature','COP=Th/(Th-Tc)',lambda h,c:h/(h-c),lambda e,h,c:h>c)
law('heat_engine_rejected_heat','cyclic heat engine with known positive heat input and thermal efficiency','energy~:rejected heat magnitude;energy:heat input magnitude;scalar%:thermal efficiency','Qc=Qh(1-η)',lambda q,e:q*(1-e))
powerlaw('steady_radiant_power_emitter','gray surface uniform temperature radiating into negligibly cold surroundings','power:emitted thermal radiation power;scalar:emissivity;area:surface area;temp:absolute temperature','P=εσAT^4',5.670374419e-08,[1, 1, 4],lambda y,e,a,t:e<=1)
powerlaw('thermal_effusivity','homogeneous material characterized by conductivity density and specific heat','thermalEffusivity:thermal effusivity;thermcond:thermal conductivity;density:mass density;specheat:specific heat capacity','e=√(kρc)',1,[0.5, 0.5, 0.5])
powerlaw('thermal_penetration_scale','transient conduction scaling in homogeneous medium','length:diffusion length scale;kinvisc:thermal diffusivity;time:elapsed time','l=√(αt)',1,[0.5, 0.5])
powerlaw('convective_time_constant','lumped uniform thermal mass under constant convective coefficient','time:lumped cooling time constant;mass:body mass;specheat:specific heat capacity;thermalh:convective heat transfer coefficient;area:surface area','τ=mc/(hA)',1,[1, 1, -1, -1])
powerlaw('planck_radiance_rj_low_freq','blackbody in rayleigh jeans long wavelength regime','spectralRadianceFreq:spectral radiance per unit frequency;temp:absolute temperature;freq:spectral frequency','Bν≈2kTν²/c²',3.0723583744807446e-40,[1, 2],lambda y,t,n:H*n/(K*t)<.01)
law('thermal_radiative_flux_balance','two large parallel diffuse black surfaces at known temperatures','heatFlux?:net radiative heat flux from first to second;temp:first absolute temperature;temp:second absolute temperature','q=σ(T1^4-T2^4)',lambda a,b:SIGMA*(a**4-b**4))
law('heat_exchange_series_layers','two plane parallel insulating layers with common area under steady conduction','thermres:total through thickness thermal resistance;length:first layer thickness;thermcond:first thermal conductivity;length:second layer thickness;thermcond:second thermal conductivity;area:common area','R=(L1/k1+L2/k2)/A',lambda a,k,b,j,s:(a/k+b/j)/s)
powerlaw('mass_diffusion_length_scale','isotropic molecular diffusion with constant diffusivity per coordinate','length:one coordinate root mean square displacement;kinvisc:diffusivity;time:elapsed time','σ=√(2Dt)',1.4142135623730951,[0.5, 0.5])
powerlaw('mass_diffusion_rms_3d','isotropic molecular diffusion in three dimensional unbounded medium','length:root mean square radial displacement;kinvisc:diffusivity;time:elapsed time','rms=√(6Dt)',2.449489742783178,[0.5, 0.5])
powerlaw('membrane_diffusive_resistance','steady membrane diffusion in homogeneous slab','diffusionResistance:diffusive resistance;length:membrane thickness;kinvisc:diffusivity','R=L/D',1,[1, -1])
powerlaw('membrane_permeability_velocity','ideal homogeneous nonreacting membrane with partition coefficient','speed:effective permeability velocity;kinvisc:solute diffusivity;scalar:partition coefficient;length:membrane thickness','P=DK/L',1,[1, 1, -1])
powerlaw('steady_molar_flux_gradient','constant diffusivity in single coordinate with gradient magnitude','molarFlux:diffusive flux magnitude;kinvisc:diffusivity;concentrationGradient:concentration gradient magnitude','J=D|∇c|',1,[1, 1])
powerlaw('chemical_beer_lambert_absorbance','ideal dilute absorbing species in homogeneous optical path','scalar:decadic absorbance;molarAbsorbance:molar absorptivity;length:path length;molar:absorbing species concentration','A=εlc',1,[1, 1, 1])
law('chemical_solution_mixing','two nonreacting solute solutions of additive volumes','molar~:mixed concentration;molar~:first concentration;volume:first volume;molar~:second concentration;volume:second volume','c=(c1V1+c2V2)/(V1+V2)',lambda a,v,b,w:(a*v+b*w)/(v+w))
powerlaw('amount_from_mass_molarmass','pure homogeneous molecular substance of known molar mass','amount:amount of substance;mass:sample mass;molarmass:molar mass','n=m/M',1,[1, -1])
powerlaw('solute_particle_count','specified amount of identical molecules in abstract system','scalar:number of molecules;amount:substance amount','N=NA n',6.02214076e+23,[1])
law('mole_fraction_binary','ideal binary mixture of two distinct species','scalar%:first mole fraction;amount:first amount;amount:second amount','x=n1/(n1+n2)',lambda a,b:a/(a+b),lambda x,a,b:0<x<1,inverse=((1,'n1=x n2/(1-x)',lambda x,b:x*b/(1-x)),(2,'n2=n1(1-x)/x',lambda x,a:a*(1-x)/x),))
law('binary_mixture_average_molar_mass','binary ideal gas mixture with mole fractions and species molecular weights','molarmass:mixture mean molar mass;molarmass:first molar mass;molarmass:second molar mass;scalar%:first mole fraction','Mbar=xM1+(1-x)M2',lambda a,b,x:x*a+(1-x)*b)
law('ideal_solution_total_vapor_pressure','binary ideal solution of two volatile components following raoult law','pressure:total vapor pressure;pressure:first pure saturation pressure;pressure:second pure saturation pressure;scalar%:first liquid mole fraction','P=xP1*+(1-x)P2*',lambda a,b,x:x*a+(1-x)*b)
law('ideal_solution_vapor_composition','binary ideal solution at liquid vapor equilibrium','scalar%:first vapor mole fraction;pressure:first pure saturation pressure;pressure:second pure saturation pressure;scalar%:first liquid mole fraction','y1=xP1*/(xP1*+(1-x)P2*)',lambda a,b,x:x*a/(x*a+(1-x)*b))
powerlaw('ideal_dilute_osmotic_pressure','ideal dilute solution of noninteracting particles separated by ideal semipermeable membrane','pressure:osmotic pressure;osmolar:osmotic particle concentration;temp:absolute temperature','Π=cRT',8.31446261815324,[1, 1])
law('ideal_dilute_relative_vapor_lowering','ideal solution with nonvolatile solute and volatile solvent','scalar%:relative vapor pressure lowering;pressure:pure solvent vapor pressure;pressure:solution vapor pressure','ΔP/P*=1-P/P*',lambda p,s:1-s/p,lambda y,p,s:s<=p)
law('equilibrium_constants_product','two elementary equilibrium reactions whose sum is net reaction','scalar:net dimensionless equilibrium constant;scalar:first equilibrium constant;scalar:second equilibrium constant','Knet=K1 K2',lambda a,b:a*b,inverse=((1,'K1=Knet/K2',lambda y,b:y/b),(2,'K2=Knet/K1',lambda y,a:y/a),))
powerlaw('equilibrium_reversal','thermodynamic reaction equilibrium reversed with same standard states','scalar:reverse equilibrium constant;scalar:forward equilibrium constant','Krev=1/Kf',1,[-1])
law('equilibrium_gibbs_standard','abstract thermodynamic equilibrium with dimensionless equilibrium constant','molarenergy?:standard reaction gibbs energy;temp:absolute temperature;scalar:equilibrium constant','ΔG°=-RT ln K',lambda t,k:-RG*t*log(k),inverse=((2,'K=exp(-ΔG°/(RT))',lambda g,t:exp(-g/(RG*t))),))
law('reaction_gibbs_nonstandard','abstract reaction with dimensionless quotient and specified standard reaction energy','molarenergy?:reaction gibbs energy;molarenergy?:standard reaction gibbs energy;temp:absolute temperature;scalar:dimensionless reaction quotient','ΔG=ΔG°+RT ln Q',lambda g,t,q:g+RG*t*log(q))
law('standard_reaction_enthalpy_entropy','abstract standard reaction with specified enthalpy entropy and temperature','molarenergy?:standard reaction gibbs energy;molarenergy?:standard reaction enthalpy;molarEntropy?:standard reaction entropy;temp:absolute temperature','ΔG°=ΔH°-TΔS°',lambda h,s,t:h-t*s,inverse=((1,'ΔH°=ΔG°+TΔS°',lambda g,s,t:g+s*t),(2,'ΔS°=(ΔH°-ΔG°)/T',lambda g,h,t:(h-g)/t),))
law('reaction_equilibrium_at_equal_stoichiometry','abstract ideal isomerization at equilibrium between two states','scalar%:fraction of product;scalar:dimensionless equilibrium constant','f=K/(1+K)',lambda k:k/(1+k),lambda f,k:f<1,inverse=((1,'K=f/(1-f)',lambda f:f/(1-f)),))
law('two_state_boltzmann_degeneracy','two energy levels in thermal equilibrium with specified degeneracy ratio','scalar:upper to lower population ratio;scalar:upper to lower degeneracy ratio;energy~:positive energy gap;temp:absolute temperature','N2/N1=(g2/g1)exp(-ΔE/kT)',lambda r,e,t:r*exp(-e/(K*t)))
law('canonical_two_level_population','nondegenerate two energy levels in canonical equilibrium','scalar%:upper state probability;energy~:energy gap;temp:absolute temperature','p=1/(1+exp(ΔE/kT))',lambda e,t:1/(1+exp(e/(K*t))))
powerlaw('ideal_equilibrium_number_density','ideal gas and homogeneous composition with measured mole fraction','numberDensity:species number density;scalar:species mole fraction;pressure:pressure;temp:absolute temperature','ni=xp/(kBT)',7.24297051603992e+22,[1, 1, -1],lambda y,x,p,t:x<=1)
law('partition_function_two_state','canonical two level system with ground energy zero and excited energy gap','scalar:partition function;energy~:excited energy gap;temp:absolute temperature','Z=1+exp(-ΔE/kT)',lambda e,t:1+exp(-e/(K*t)))
law('canonical_f_energy','system with known canonical dimensionless partition function and absolute temperature','energy?:helmholtz free energy;temp:absolute temperature;scalar:partition function','A=-kBT ln Z',lambda t,z:-K*t*log(z))
law('entropy_two_state_shannon','two state equilibrium with specified probability and microstates equiprobable within state','boltzmannEntropy~:statistical entropy;scalar%:first state probability','S=-kB[p ln p+(1-p)ln(1-p)]',lambda p:-K*((p*log(p) if p else 0)+((1-p)*log1p(-p) if p<1 else 0)))
law('ideal_gas_mean_free_path','dilute hard sphere gas with collision diameter and number density','length:mean free path;length:collision diameter;numberDensity:particle number density','λ=1/(√2 πd²n)',lambda d,n:1/(sqrt(2)*pi*d*d*n))
powerlaw('mean_free_path_knudsen','gas transport with specified molecular mean free path and system length','scalar:knudsen number;length:mean free path;length:system characteristic length','Kn=λ/L',1,[1, -1])
powerlaw('electric_series_wire_sheet_resistance','uniform isotropic conducting thin film','sheetResistance:sheet resistance;resistivity:bulk electrical resistivity;length:film thickness','Rs=ρ/t',1,[1, -1])
powerlaw('electric_wire_slab_resistance','uniform rectangular resistive sheet carrying current along length','resistance:end to end resistance;sheetResistance:sheet resistance;length:sheet length;length:sheet width','R=Rs L/W',1,[1, 1, -1])
powerlaw('power_resistive_heating','ideal resistor at steady current','power:electrical dissipation;current:current magnitude;resistance:resistance','P=I²R',1,[2, 1])
powerlaw('resistor_total_energy','ideal resistor carrying constant current over stated duration','energy:dissipated energy;current:current magnitude;resistance:resistance;time:duration','E=I²Rt',1,[2, 1, 1])
powerlaw('electric_charge_current_integral','constant current through cross section over interval','charge:transported charge magnitude;current:current magnitude;time:interval duration','Q=It',1,[1, 1])
powerlaw('electric_elementary_charge_count','collection of elementary charge carriers of same sign','charge:total charge magnitude;scalar#:carrier count','Q=eN',1.602176634e-19,[1],lambda q,n:n==int(n))
powerlaw('capacitor_charge_voltage','ideal linear isolated capacitor','charge:stored charge magnitude;capacitance:capacitance;voltage:voltage magnitude','Q=CV',1,[1, 1])
powerlaw('capacitor_energy_charge','ideal charged linear capacitor with known charge','energy:stored electric energy;charge:stored charge magnitude;capacitance:capacitance','U=Q²/(2C)',0.5,[2, -1])
powerlaw('inductor_energy_current','ideal linear inductor at steady current','energy:stored magnetic energy;inductance:inductance;current:current magnitude','U=LI²/2',0.5,[1, 2])
powerlaw('inductor_voltage_derivative','ideal linear inductor with constant magnitude current slope expressed as ampere per second','voltage:induced voltage magnitude;inductance:inductance;currentRate:current slope magnitude','V=L|di/dt|',1,[1, 1])
powerlaw('capacitor_current_derivative','ideal linear capacitor with supplied voltage slope','current:current magnitude;capacitance:capacitance;voltageRate:voltage slope magnitude','I=C|dV/dt|',1,[1, 1])
powerlaw('capacitor_areal_charge','parallel plate capacitor with known areal capacitance','electricDisplacement:surface charge density magnitude;permittance:capacitance per area;voltage:voltage magnitude','σ=Ca V',1,[1, 1])
law('capacitor_series_two','two ideal linear capacitors joined in series','capacitance:equivalent capacitance;capacitance:first capacitance;capacitance:second capacitance','C=C1C2/(C1+C2)',lambda a,b:a*b/(a+b),inverse=((1,'C1=C C2/(C2-C)',lambda y,b:y*b/(b-y)),(2,'C2=C C1/(C1-C)',lambda y,a:y*a/(a-y)),))
law('resistor_parallel_two','parallel pair of ideal positive resistors','resistance:equivalent resistance;resistance:first resistance;resistance:second resistance','R=R1R2/(R1+R2)',lambda a,b:a*b/(a+b),inverse=((1,'R1=R R2/(R2-R)',lambda y,b:y*b/(b-y)),(2,'R2=R R1/(R1-R)',lambda y,a:y*a/(a-y)),))
law('resistor_series_two','series pair of ideal positive resistors','resistance:equivalent resistance;resistance:first resistance;resistance:second resistance','R=R1+R2',lambda a,b:a+b,inverse=((1,'R1=R-R2',lambda y,b:y-b),(2,'R2=R-R1',lambda y,a:y-a),))
law('inductor_parallel_uncoupled_pair','parallel independent ideal inductors with no magnetic coupling','inductance:equivalent inductance;inductance:first inductance;inductance:second inductance','L=L1L2/(L1+L2)',lambda a,b:a*b/(a+b),inverse=((1,'L1=L L2/(L2-L)',lambda y,b:y*b/(b-y)),(2,'L2=L L1/(L1-L)',lambda y,a:y*a/(a-y)),))
powerlaw('rc_time_constant_linear','single pole ideal resistor capacitor circuit','time:rc time constant;resistance:resistance;capacitance:capacitance','τ=RC',1,[1, 1])
law('rc_discharge_voltage','source free ideal resistor capacitor circuit with initial voltage','voltage?:capacitor voltage;voltage?:initial capacitor voltage;resistance:resistance;capacitance:capacitance;time~:elapsed time','V=V0 exp(-t/(RC))',lambda v,r,c,t:v*exp(-t/(r*c)))
law('rc_charge_voltage','initially uncharged ideal resistor capacitor circuit under constant source voltage','voltage?:capacitor voltage;voltage?:source voltage;resistance:resistance;capacitance:capacitance;time~:elapsed time','V=Vs(1-exp(-t/(RC)))',lambda v,r,c,t:v*(-expm1(-t/(r*c))))
powerlaw('lc_resonant_frequency','ideal undamped series lc circuit','freq:resonance frequency;inductance:inductance;capacitance:capacitance','f=1/(2π√(LC))',0.15915494309189535,[-0.5, -0.5])
powerlaw('rcl_critical_damping','series ideal resistor inductor capacitor natural transient at critical damping','resistance:critical resistance;inductance:inductance;capacitance:capacitance','Rc=2√(L/C)',2,[0.5, -0.5])
law('rlc_damped_frequency','underdamped source free ideal series resistor inductor capacitor circuit','freq:damped frequency;resistance:resistance;inductance:inductance;capacitance:capacitance','fd=√(1/(LC)-(R/2L)^2)/(2π)',lambda r,l,c:sqrt(1/(l*c)-(r/(2*l))**2)/(2*pi),lambda f,r,l,c:r*r<4*l/c)
powerlaw('passive_lossless_resonant_impedance_ratio','series ideal resistor inductor capacitor driven exactly at resonance','voltage:reactive element rms voltage;voltage:source rms voltage;scalar:quality factor','VL=Q Vs',1,[1, 1])
powerlaw('sine_rms_from_peak','single pure sinusoidal voltage signal','voltage:root mean square voltage;voltage:peak voltage magnitude','Vrms=Vp/√2',0.7071067811865475,[1])
powerlaw('rms_current_from_peak','single pure sinusoidal current signal','current:root mean square current;current:peak current magnitude','Irms=Ip/√2',0.7071067811865475,[1])
law('impedance_series_resistance_reactance','linear sinusoidal series impedance with resistance and signed reactance','resistance:impedance magnitude;resistance:resistive part;resistance?:signed reactive part','|Z|=√(R²+X²)',lambda r,x:hypot(r,x))
law('impedance_phase_signed','linear sinusoidal impedance with positive resistance and signed reactance','angle?:impedance phase angle;resistance:resistive part;resistance?:signed reactive part','φ=atan(X/R)',lambda r,x:atan2(x,r))
powerlaw('electric_flux_gauss_enclosed','closed surface in vacuum with net enclosed positive charge','electricFlux:total outward electric flux;charge:enclosed charge','Φ=Q/ε0',112940906737.30191,[1])
powerlaw('electric_field_single_sheet','infinite uniformly charged nonconducting sheet surrounded by vacuum','efield:electric field magnitude;electricDisplacement:surface charge density magnitude','E=σ/(2ε0)',56470453368.650955,[1])
powerlaw('electric_field_line_charge','infinite uniformly charged straight line in vacuum','efield:electric field magnitude;linearCharge:linear charge density magnitude;length:radial distance','E=λ/(2πε0r)',17975103584.522343,[1, -1])
powerlaw('potential_point_charge','single positive point charge in vacuum with potential zero at infinity','voltage:electric potential;charge:charge magnitude;length:radial distance','V=Q/(4πε0r)',8987551792.261171,[1, -1])
powerlaw('electric_potential_energy_two_charges','two positive static point charges in vacuum with potential zero at infinity','energy:electric potential energy;charge:first charge;charge:second charge;length:separation','U=q1q2/(4πε0r)',8987551792.261171,[1, 1, -1])
law('electric_potential_work','positive test charge undergoing a specified signed electrostatic potential change','energy?:electric potential energy change;charge:test charge;voltage?:potential change','ΔU=qΔV',lambda q,v:q*v,inverse=((2,'ΔV=ΔU/q',lambda u,q:u/q),))
powerlaw('electric_particle_acceleration','nonrelativistic positive point particle in uniform electric field','accel:electric acceleration magnitude;charge:particle charge;efield:electric field magnitude;mass:particle mass','a=qE/m',1,[1, 1, -1])
powerlaw('magnetic_lorentz_perpendicular','charged particle velocity perpendicular to uniform magnetic field','force:magnetic force magnitude;charge:charge magnitude;speed:particle speed;bfield:magnetic flux density','F=qvB',1,[1, 1, 1],lambda y,q,v,b:v<.01*C)
powerlaw('magnetic_circular_orbit_radius','nonrelativistic positive particle moving perpendicular to uniform magnetic field','length:circular orbit radius;mass:particle mass;speed:particle speed;charge:charge magnitude;bfield:magnetic flux density','r=mv/(qB)',1,[1, 1, -1, -1],lambda y,m,v,q,b:v<.01*C)
powerlaw('cyclotron_frequency','nonrelativistic charged particle perpendicular to uniform magnetic flux density','freq:cyclotron frequency;charge:charge magnitude;bfield:magnetic flux density;mass:particle mass','f=qB/(2πm)',0.15915494309189535,[1, 1, -1])
powerlaw('magnetic_wire_field','infinitely long straight conductor with constant current in vacuum','bfield:magnetic flux density;current:current magnitude;length:radial distance','B=μ0I/(2πr)',2.0000000010887514e-07,[1, -1])
powerlaw('magnetic_loop_center_field','thin circular current loop in vacuum','bfield:central magnetic flux density;current:loop current;length:loop radius','B=μ0I/(2r)',6.2831853106e-07,[1, -1])
powerlaw('magnetic_field_long_solenoid','ideal long solenoid in vacuum with supplied turn count','bfield:interior magnetic field magnitude;scalar#:turn count;current:current magnitude;length:coil length','B=μ0NI/L',1.25663706212e-06,[1, 1, -1],lambda b,n,i,l:n==int(n))
powerlaw('magnetic_toroidal_field','thin ideal closed toroidal winding in vacuum','bfield:interior magnetic flux density;scalar#:turn count;current:current magnitude;length:mean toroid radius','B=μ0NI/(2πr)',2.0000000010887514e-07,[1, 1, -1],lambda b,n,i,r:n==int(n))
powerlaw('magnetic_parallel_wires_force','two infinite parallel thin currents in vacuum','forcePerLength:force per unit length;current:first current magnitude;current:second current magnitude;length:separation','F/L=μ0 I1 I2/(2πd)',2.0000000010887514e-07,[1, 1, -1])
powerlaw('magnetic_field_magnetization_susceptibility','isotropic linear magnetic domain with positive susceptibility and applied field','magnetization:magnetization magnitude;magneticSusceptibility:magnetic susceptibility;magneticFieldStrength:magnetic field strength','M=χH',1,[1, 1])
law('magnetic_flux_density_linear_material','isotropic linear magnetic medium with permeability and magnetic field strength','bfield:flux density magnitude;permeability:permeability;magneticFieldStrength:field strength','B=μH',lambda m,h:m*h)
powerlaw('plane_em_wave_field_ratio','electromagnetic plane wave propagating in vacuum','efield:electric field amplitude;bfield:magnetic field amplitude','E=cB',299792458,[1])
powerlaw('plane_em_wave_intensity','sinusoidal plane electromagnetic wave in vacuum with peak electric field amplitude','intensity:time averaged intensity;efield:peak electric field amplitude','I=c ε0 E0²/2',0.0013272093639964781,[2])
powerlaw('radiation_pressure_absorbing','normally incident radiation on perfectly absorbing stationary surface','pressure:radiation pressure;intensity:time averaged radiation intensity','p=I/c',3.3356409519815204e-09,[1])
powerlaw('radiation_pressure_reflecting','normally incident radiation on perfectly reflecting stationary surface','pressure:radiation pressure;intensity:time averaged radiation intensity','p=2I/c',6.671281903963041e-09,[1])
powerlaw('photonic_momentum','single photon in vacuum with given wavelength','momentum:photon momentum;length:vacuum wavelength','p=h/λ',6.62607015e-34,[-1])
powerlaw('de_broglie_wavelength','free massive particle with given momentum','length:matter wave wavelength;momentum:particle momentum magnitude','λ=h/p',6.62607015e-34,[-1])
powerlaw('electron_volt_kinetic_change','nonrelativistic particle with charge magnitude traversing accelerating potential energy difference','speed:final speed from rest;charge:charge magnitude;voltage:accelerating potential magnitude;mass:particle mass','v=√(2qV/m)',1.4142135623730951,[0.5, 0.5, -0.5],lambda v,q,u,m:v<.01*C)
law('mirror_spherical_image','paraxial spherical concave mirror with real object beyond focus','length:real image distance;length:mirror focal length;length:object distance','di=fd/(d-f)',lambda f,d:f*d/(d-f),lambda i,f,d:d>f,inverse=((1,'f=did/(di+d)',lambda i,d:i*d/(i+d)),(2,'d=di f/(di-f)',lambda i,f:i*f/(i-f)),))
powerlaw('lens_real_image_magnification','paraxial converging thin lens with real image','scalar:transverse magnification magnitude;length:image distance;length:object distance','|m|=di/do',1,[1, -1])
powerlaw('image_height_magnification','ideal linear imaging system with specified magnification magnitude','length:image height magnitude;scalar:transverse magnification magnitude;length:object height magnitude','hi=|m|ho',1,[1, 1])
powerlaw('optic_microscope_total_magnification','compound optical microscope with independent objective and eyepiece magnifications','scalar:total nominal magnification;scalar:objective magnification;scalar:eyepiece magnification','M=Mobj Meye',1,[1, 1])
powerlaw('telescope_exit_pupil','ideal afocal visual telescope with nominal magnification','length:exit pupil diameter;length:entrance aperture diameter;scalar:angular magnification magnitude','Dexit=Dentrance/M',1,[1, -1])
powerlaw('telescope_light_gathering_ratio','two ideal telescopes with circular unobstructed apertures','scalar:first to second light gathering area ratio;length:first aperture diameter;length:second aperture diameter','A1/A2=(D1/D2)^2',1,[2, -2])
law('critical_angle_total_internal_reflection','optical interface from denser ideal medium to rarer medium','angle:total internal reflection critical angle;scalar:incident medium refractive index;scalar:transmitted medium refractive index','θc=asin(n2/n1)',lambda a,b:asin(b/a),lambda t,a,b:a>b)
powerlaw('wavelength_frequency_vacuum','monochromatic electromagnetic wave in vacuum','length:wavelength;freq:frequency','λ=c/f',299792458,[-1])
powerlaw('phase_velocity_period','monochromatic plane traveling wave with known spatial period','speed:phase velocity;length:wavelength;time:temporal period','v=λ/T',1,[1, -1])
powerlaw('optical_wavenumber_vacuum','monochromatic light analyzed in spectroscopic inverse wavelength units','perLength:spectroscopic wavenumber;length:vacuum wavelength','ṽ=1/λ',1,[-1])
powerlaw('frequency_shift_moving_reflector_slow','normal reflection at slowly moving mirror in vacuum with first order doppler approximation','freq:frequency shift magnitude;freq:incident frequency;speed:mirror speed','|Δf|≈2fv/c',6.671281903963041e-09,[1, 1],lambda y,f,v:v/C<1e-4)
law('bragg_angle_first_order','first order monochromatic bragg reflection from periodic planes','angle:bragg glancing angle;length:x ray wavelength;length:plane spacing','θ=asin(λ/(2d))',lambda l,d:asin(l/(2*d)),lambda a,l,d:l<=2*d)
law('film_constructive_reflection_one_phase_flip','thin film reflection at normal incidence with exactly one phase reversal','length:constructive film thickness;length:vacuum wavelength;scalar:film refractive index;scalar#:interference order counting from zero','t=(m+1/2)λ/(2n)',lambda l,n,m:(m+.5)*l/(2*n))
powerlaw('double_slit_angular_fringe_scale','small angle two slit far field with narrow coherent slits','angle:angular fringe spacing;length:wavelength;length:slit separation','Δθ≈λ/d',1,[1, -1],lambda y,l,d:y<.01)
law('interference_intensity_two_equal','two coherent equal intensity waves with phase difference','intensity~:combined intensity;intensity:each wave intensity;angle?:phase difference','It=2I(1+cos δ)',lambda i,t:2*i*(1+cos(t)))
law('interference_visibility','stationary two beam interference with measured extrema','scalar%:fringe visibility;intensity:maximum intensity;intensity~:minimum intensity','V=(Imax-Imin)/(Imax+Imin)',lambda a,b:(a-b)/(a+b),lambda y,a,b:a>=b)
powerlaw('light_radiance_power_geometry','uniform radiance source emitting through projected area into small solid angle','power:radiant power;radiance:radiance;area:projected area;solidAngle:accepted solid angle','P=L A Ω',1,[1, 1, 1],lambda p,r,a,o:o<.1)
powerlaw('luminous_flux_uniform_cone','uniform luminous intensity within known solid angle','luminousFlux:luminous flux;luminousIntensity:luminous intensity;solidAngle:solid angle','Φv=Iv Ω',1,[1, 1],lambda y,i,o:o<=4*pi)
powerlaw('luminous_efficacy_definition','steady light source with observed electrical power and luminous flux','luminousEfficacy:luminous efficacy;luminousFlux:luminous flux;power:electrical input power','ηv=Φv/P',1,[1, -1])
powerlaw('photometric_exposure','constant uniform illuminance at fixed surface over duration','lightExposure:luminous exposure;illuminance:illuminance;time:duration','Hv=Et',1,[1, 1])
law('small_angular_diameter_star','distant circular stellar photosphere under small angle approximation','angle:angular diameter;length:stellar radius;length:distance to star','θ≈2R/d',lambda r,d:2*r/d,lambda y,r,d:y<.01)
law('solar_equilibrium_temperature','spherical airless isothermal body in radiative balance with absorbed flux and unit emissivity','temp:equilibrium temperature;intensity:incoming stellar irradiance;scalar%:bond albedo','T=[(1-A)F/(4σ)]^1/4',lambda f,a:((1-a)*f/(4*SIGMA))**.25,lambda t,f,a:a<1)
powerlaw('stellar_surface_gravity','nonrotating spherical body with weak field gravity','accel:surface gravity magnitude;mass:body mass;length:body radius','g=GM/R²',6.6743e-11,[1, -2],lambda g,m,r:G*m/(r*C*C)<1e-4)
powerlaw('circular_orbit_speed_newtonian','negligible satellite mass in weak field circular orbit','speed:orbital speed;mass:central mass;length:orbital radius','v=√(GM/r)',8.169638914909275e-06,[0.5, -0.5],lambda v,m,r:G*m/(r*C*C)<1e-4)
powerlaw('synchronous_spin_speed','rigid rotating equatorial material point at given spin period','speed:equatorial tangential speed;length:equatorial radius;time:rotation period','v=2πR/T',6.283185307179586,[1, -1])
law('orbital_elliptic_eccentricity_apsides','bound keplerian ellipse from radial apsides','scalar%:orbital eccentricity;length:apoapsis radius;length:periapsis radius','e=(ra-rp)/(ra+rp)',lambda a,b:(a-b)/(a+b),lambda e,a,b:a>=b)
law('longitude_local_solar_time_difference','ideal uniformly rotating earth with specified longitude difference','time?:local solar time difference;angle?:signed longitude difference;time:rotation period','Δt=TΔλ/(2π)',lambda a,t:a*t/(2*pi),lambda y,a,t:abs(a)<=2*pi)
law('spherical_horizon_distance','spherical body with observer altitude and ideal tangent line geometry','length:horizon line of sight distance;length:body radius;length:observer altitude','d=√(2Rh+h²)',lambda r,h:sqrt(2*r*h+h*h))
law('isotope_delta_definition','isotope ratio expressed against specified standard','isotopeDelta?:delta notation;scalar:sample isotope ratio;scalar:standard isotope ratio','δ=1000(R/Rstd-1)',lambda r,s:1000*(r/s-1))
law('isotope_mixture_fraction','two endmember isotope mixture with mass weighted ratios in dilute isotope approximation','scalar%:first endmember fraction;scalar:observed isotope ratio;scalar:first endmember isotope ratio;scalar:second endmember isotope ratio','f=(R-R2)/(R1-R2)',lambda r,a,b:(r-b)/(a-b),lambda f,r,a,b:a!=b and min(a,b)<=r<=max(a,b))
law('hardy_weinberg_heterozygote','diploid random mating population at hardy weinberg equilibrium with two alleles','scalar%:heterozygote fraction;scalar%:first allele fraction','H=2p(1-p)',lambda p:2*p*(1-p))
law('hardy_weinberg_homozygote','diploid random mating population at hardy weinberg equilibrium with two alleles','scalar%:first allele homozygote fraction;scalar%:first allele fraction','H1=p²',lambda p:p*p,inverse=((1,'p=√H1',lambda h:sqrt(h)),))
law('allele_frequency_diploid_counts','sampled diploid population of two allele locus with genotype counts','scalar%:first allele frequency;scalar#:first homozygote count;scalar#:heterozygote count;scalar#:second homozygote count','p=(2Naa+Nab)/(2N)',lambda a,b,c:(2*a+b)/(2*(a+b+c)),lambda p,a,b,c:a+b+c>0)
law('heterozygote_observed_frequency','sampled diploid population with total count and heterozygote count','scalar%:observed heterozygote fraction;scalar#:heterozygote count;scalar#:total individual count','Ho=Nhet/N',lambda h,n:h/n,lambda p,h,n:n>0 and h<=n)
law('inbreeding_from_heterozygosity','descriptive diploid population with observed and expected heterozygosity','scalar?:inbreeding coefficient;scalar%:observed heterozygosity;scalar%:expected heterozygosity','F=1-Ho/He',lambda o,e:1-o/e,lambda f,o,e:e>0)
law('genetic_variance_additive_heritability','quantitative trait population with additive and phenotypic variances in identical units','scalar%:narrow sense heritability;scalar~:additive genetic variance;scalar:total phenotypic variance','h²=VA/VP',lambda a,p:a/p,lambda y,a,p:a<=p)
law('ecological_shannon_binary','two species community with observed relative abundance','scalar~:shannon diversity using natural logarithm;scalar%:first species relative abundance','H=-p ln p-(1-p)ln(1-p)',lambda p:-((p*log(p) if p else 0)+((1-p)*log1p(-p) if p<1 else 0)))
law('ecological_simpson_dominance_binary','two species community with recorded relative abundance','scalar%:simpson dominance;scalar%:first relative abundance','D=p²+(1-p)²',lambda p:p*p+(1-p)**2)
powerlaw('ecological_population_density','field observation of individuals within survey footprint','populationDensity:observed population density;scalar#:observed individual count;area:surveyed area','D=N/A',1,[1, -1],lambda y,n,a:n==int(n))
law('population_balance_demography','closed census interval with births deaths immigration and emigration observed','scalar#:ending count;scalar#:starting count;scalar#:birth count;scalar#:death count;scalar#:immigrant count;scalar#:emigrant count','N1=N0+B-D+I-E',lambda n,b,d,i,e:n+b-d+i-e,lambda y,n,b,d,i,e:d+e<=n+b+i)
law('population_relative_change','population census observed at two instants','scalar?:relative count change;scalar#:initial population count;scalar#:final population count','g=(N2-N1)/N1',lambda a,b:b/a-1,lambda g,a,b:a>0)
law('population_intrinsic_rate_log_observed','abstract exponential population model fitted to two positive counts at known interval','populationGrowth?:per capita growth rate;scalar:initial count;scalar:final count;time:time interval','r=ln(N2/N1)/t',lambda a,b,t:log(b/a)/t)
law('population_continuous_exponential','abstract exponential population model at constant signed rate','scalar:expected population size;scalar:initial population size;populationGrowth?:per capita growth rate;time~:elapsed time','N=N0 exp(rt)',lambda n,r,t:n*exp(r*t),lambda y,n,r,t:abs(r*t)<100)
law('population_logistic_state','abstract population with fixed carrying capacity and intrinsic rate under continuous logistic law','scalar:expected population size;scalar:initial population size;scalar:carrying capacity;populationGrowth:intrinsic growth rate;time~:elapsed time','N=K/[1+(K/N0-1)e^(-rt)]',lambda n,k,r,t:k/(1+(k/n-1)*exp(-r*t)),lambda y,n,k,r,t:n<=k)
law('population_logistic_derivative','abstract ecological logistic model at currently observed population size','countRate~:net population increase rate;scalar:observed population size;scalar:carrying capacity;populationGrowth:intrinsic growth rate','dN/dt=rN(1-N/K)',lambda n,k,r:r*n*(1-n/k),lambda y,n,k,r:n<=k)
powerlaw('population_exponential_doubling_interval','ideal continuous population model with positive intrinsic growth rate','time:doubling interval;populationGrowth:positive per capita growth rate','td=ln(2)/r',0.6931471805599453,[-1])
law('basic_mark_recapture_lincoln_index','idealized closed wildlife survey with homogeneous capture probabilities','scalar:population estimate;scalar#:first marked count;scalar#:second sampled count;scalar#:marked recapture count','N≈MC/R',lambda m,c,r:m*c/r,lambda n,m,c,r:0<r<=min(m,c))
law('mark_recapture_chapman','idealized closed wildlife survey using chapman estimator','scalar~:population estimate;scalar#:first marked count;scalar#:second sampled count;scalar#:marked recapture count','Nhat=(M+1)(C+1)/(R+1)-1',lambda m,c,r:(m+1)*(c+1)/(r+1)-1,lambda y,m,c,r:r<=min(m,c))
powerlaw('sample_species_richness_density','ecological field inventory at given surveyed area','populationDensity:observed species count per area;scalar#:observed species count;area:survey area','S/A',1,[1, -1],lambda y,s,a:s==int(s))
powerlaw('biomass_density_observed','harvest independent ecological biomass census of given area','biomassDensity:biomass per unit area;mass:total observed dry biomass;area:survey area','B=M/A',1,[1, -1])
law('biomass_balance_net_primary_production','ecosystem carbon accounting with gross production and autotrophic respiratory losses','biomassRate?:net primary production;biomassRate~:gross primary production;biomassRate~:autotrophic respiration','NPP=GPP-Ra',lambda g,r:g-r,inverse=((1,'GPP=NPP+Ra',lambda n,r:n+r),(2,'Ra=GPP-NPP',lambda n,g:g-n),))
law('ecosystem_net_production','ecosystem aggregate carbon accounting with respiration','biomassRate?:net ecosystem production;biomassRate~:gross primary production;biomassRate~:total ecosystem respiration','NEP=GPP-Re',lambda g,r:g-r)
powerlaw('trophic_transfer_efficiency','observed ecosystem production at adjacent trophic levels','scalar:trophic production efficiency;biomassRate:higher level production;biomassRate:lower level production','η=P2/P1',1,[1, -1],lambda y,a,b:y<=1)
powerlaw('leaf_area_index_definition','canopy field observation with one sided leaf area','leafAreaIndex:leaf area index;area:total one sided foliage area;area:ground area','LAI=AL/AG',1,[1, -1])
law('canopy_light_attenuation','ideal homogeneous canopy under beer law with measured extinction coefficient','scalar%:light transmission fraction;leafAreaIndex:leaf area index;scalar:dimensionless extinction coefficient','T=exp(-k LAI)',lambda a,k:exp(-k*a))
powerlaw('respiration_quotient_observed','aggregate aerobic respiratory gas exchange measured at equilibrium','scalar:respiratory quotient;molflow:carbon dioxide molar release rate;molflow:oxygen molar uptake rate','RQ=JCO2/JO2',1,[1, -1])
powerlaw('molecular_mass_from_reference_count','one molecular species of specified mass per molecule','molarmass:molar mass;mass:one molecule mass','M=NA m',6.02214076e+23,[1])
powerlaw('microscopic_field_of_view_scale','ideal microscope with known angular magnification and calibrated apparent scale','length:specimen scale;length:apparent calibrated image scale;scalar:linear magnification','l=limage/M',1,[1, -1])
law('ecological_water_mass_fraction','biological sample with measured fresh and dry mass','scalar%:fresh mass water fraction;mass:fresh mass;mass:dry mass','w=(Mf-Md)/Mf',lambda f,d:1-d/f,lambda y,f,d:f>=d)
law('mean_speed_two_unequal_segments','motion over two segments of given lengths and constant positive speeds','speed:overall mean speed;length:first distance;speed:first speed;length:second distance;speed:second speed','vavg=(d1+d2)/(d1/v1+d2/v2)',lambda a,u,b,v:(a+b)/(a/u+b/v))
law('constant_accel_speed_displacement','one dimensional motion under constant acceleration with known signed displacement','speed~:final speed magnitude;speed?:initial signed velocity;accel?:signed acceleration;length?:signed displacement','vf²=vi²+2aΔx',lambda v,a,x:sqrt(v*v+2*a*x))
law('one_dimensional_displacement_from_velocity','one dimensional constant acceleration motion with endpoint velocities and elapsed time','length?:signed displacement;speed?:initial signed velocity;speed?:final signed velocity;time~:elapsed duration','Δx=(vi+vf)t/2',lambda a,b,t:(a+b)*t/2)
law('constant_velocity_relative_position','two bodies in one dimensional motion with constant velocities','length?:final signed first minus second separation;length?:initial signed first minus second separation;speed?:first signed velocity;speed?:second signed velocity;time~:elapsed time','Δx=Δx0+(v1-v2)t',lambda x,u,v,t:x+(u-v)*t)
law('circular_motion_accel_components','planar circular motion with orthogonal centripetal and tangential accelerations','accel~:total acceleration magnitude;accel~:centripetal acceleration;accel~:tangential acceleration','a=√(ac²+at²)',lambda a,b:hypot(a,b))
powerlaw('centripetal_rotation_frequency','uniform circular motion with specified revolution frequency','accel:centripetal acceleration;length:circle radius;freq:revolution frequency','a=4π²rf²',39.47841760435743,[1, 2])
powerlaw('centripetal_force_angular_speed','uniform circular motion with given angular speed','force:centripetal force magnitude;mass:mass;length:circle radius;angularspeed:angular speed','F=mrω²',1,[1, 1, 2])
law('torsion_strain_energy','linearly elastic torsional deformation under torque and twist','energy~:stored torsional energy;torque?:signed applied torque;angle?:signed twist','U=Tθ/2',lambda t,a:t*a/2,lambda u,t,a:t*a>=0)
law('spring_two_mass_frequency_reduced','two freely moving masses connected only by ideal spring with small displacement','freq:relative oscillation frequency;spring:spring stiffness;mass:first mass;mass:second mass','f=√(k(1/m1+1/m2))/(2π)',lambda k,a,b:sqrt(k*(1/a+1/b))/(2*pi))
law('stress_strain_axial_sign','linearly elastic isotropic solid under small uniaxial signed strain','pressure?:axial stress;pressure:young modulus;scalar?:signed axial strain','σ=Eε',lambda e,s:e*s,lambda y,e,s:abs(s)<.01,inverse=((2,'ε=σ/E',lambda y,e:y/e),))
powerlaw('plate_bending_flexural_rigidity_simple','homogeneous isotropic thin plate evaluated with fixed specified flexural factor','energy:flexural rigidity;pressure:young modulus;length:plate thickness;scalar:dimensionless correction factor','D=Et³/[12(1-ν²)]; factor=1-ν²',0.08333333333333333,[1, 3, -1],lambda d,e,t,f:0<f<=1)
law('beam_deflection_superposition','two collinear linearly elastic deflection contributions at same point','length?:net deflection;length?:first signed deflection;length?:second signed deflection','δ=δ1+δ2',lambda a,b:a+b,inverse=((1,'δ1=δ-δ2',lambda y,b:y-b),(2,'δ2=δ-δ1',lambda y,a:y-a),))
powerlaw('orifice_flow_ideal_composite','small outlet of large static reservoir with known free surface elevation and outlet cross section','flow:ideal volume flow rate;area:outlet cross section;accel:gravity magnitude;length:water level above outlet','Q=A√(2gh)',1.4142135623730951,[1, 0.5, 0.5])
law('series_porosity_mass_balance','porous sample with known total volume and observed void fraction','volume:solid material volume;volume:bulk volume;scalar%:void fraction','Vs=V(1-φ)',lambda v,p:v*(1-p),lambda y,v,p:p<1)
law('incompressible_kinetic_head_pressure','constant density flow at known speed and pressure under same elevation datum','specificEnergy:specific flow mechanical energy;pressure:static pressure;density:fluid density;speed~:flow speed','e=p/ρ+v²/2',lambda p,r,v:p/r+v*v/2)
powerlaw('pressure_force_flat_area','uniform gauge pressure on flat surface normal to pressure resultant','force:resultant pressure force magnitude;pressure:gauge pressure magnitude;area:surface area','F=pA',1,[1, 1])
law('viscous_shear_plane_motion','newtonian continuum in uniform simple shear with velocity gradient','pressure?:signed shear stress;viscosity:dynamic viscosity;rate?:signed shear rate','τ=μγdot',lambda m,g:m*g,inverse=((2,'γdot=τ/μ',lambda y,m:y/m),))
powerlaw('hydraulic_diameter_definition','fully wetted noncircular passage of uniform cross section','length:hydraulic diameter;area:cross sectional area;length:wetted perimeter','Dh=4A/Pw',4,[1, -1])
powerlaw('flow_kinetic_energy_rate','uniform single stream flowing through section at constant speed','power:kinetic energy transport rate;massflow:mass flow rate;speed:flow speed','Kdot=ṁv²/2',0.5,[1, 2])
powerlaw('viscous_power_density','simple newtonian shear flow in incompressible liquid','volumetricPower:viscous dissipation per volume;viscosity:dynamic viscosity;rate:shear rate magnitude','Φ=μγdot²',1,[1, 2])
law('bulk_modulus_small_density_change','uniform small compression of fluid of nearly constant bulk modulus','pressure?:pressure change;pressure:bulk modulus;scalar?:fractional density change','Δp≈KΔρ/ρ',lambda k,e:k*e,lambda y,k,e:abs(e)<.01)
law('thermal_heat_capacity_mix_components','nonreacting composite with two components and fixed temperature change','specheat:mass averaged specific heat capacity;mass:first component mass;specheat:first component specific heat;mass:second component mass;specheat:second component specific heat','c=(m1c1+m2c2)/(m1+m2)',lambda a,x,b,y:(a*x+b*y)/(a+b))
law('enthalpy_sensible_latent_combined','single pure sample with fixed specific heat and complete phase transition','energy:heat supplied magnitude;mass:sample mass;specheat:specific heat before transition;tempdiff:temperature increase;heatmass:specific latent heat','Q=m(cΔT+L)',lambda m,c,t,l:m*(c*t+l))
law('polytropic_pressure_state','closed gas following polytropic relation with given measured volume change','pressure:final pressure;pressure:initial pressure;volume:initial volume;volume:final volume;scalar?:polytropic exponent','p2=p1(V1/V2)^n',lambda p,a,b,n:p*(a/b)**n,lambda y,p,a,b,n:abs(n)<=10)
powerlaw('thermal_radiation_entropy_flux','blackbody surface emitting into cold surroundings','entropyFlux:emitted entropy flux;temp:absolute temperature','Sdot/A=4σT³/3',7.560499225333333e-08,[3])
law('aqueous_electrolyte_ionic_strength_one_one','abstract ideal solution of monovalent cation and anion with explicit neutrality','molar:ionic strength;molar:cation molar concentration;molar:anion molar concentration','I=(c++c-)/2',lambda a,b:(a+b)/2,lambda y,a,b:abs(a-b)<=1e-10*max(a,b))
law('abstract_ionic_strength_three','abstract solution of three ionic species with known concentrations and valences','molar:ionic strength;molar:first species concentration;scalar?:first ionic charge number;molar:second species concentration;scalar?:second ionic charge number;molar:third species concentration;scalar?:third ionic charge number','I=Σ ci zi²/2',lambda a,z,b,w,c,v:(a*z*z+b*w*w+c*v*v)/2,lambda y,a,z,b,w,c,v:all(q==int(q) and q!=0 for q in (z,w,v)) and abs(a*z+b*w+c*v)<=1e-10*max(a,b,c))
law('ideal_gas_binary_mixture_density','binary ideal gas mixture with specified mole fraction and state','density:mixture mass density;molarmass:first molar mass;molarmass:second molar mass;scalar%:first mole fraction;pressure:total pressure;temp:absolute temperature','ρ=P[xM1+(1-x)M2]/(RT)',lambda a,b,x,p,t:p*(x*a+(1-x)*b)/(RG*t))
law('equilibrium_extent_isomerization','abstract ideal pure reactant isomerization at equilibrium with known total amount','amount:product amount;amount:initial total amount;scalar:dimensionless equilibrium constant','nB=n0 K/(1+K)',lambda n,k:n*k/(1+k))
law('spectral_absorbance_mixture','independent dilute chromophores in common optical path at fixed wavelength','scalar~:total decadic absorbance;scalar~:first species absorbance;scalar~:second species absorbance','A=A1+A2',lambda a,b:a+b)
powerlaw('electric_field_gradient_voltage_drop','uniform electric field along a positive evaluation direction','voltage:potential drop magnitude;efield:field magnitude;length:separation along field','ΔV=Ed',1,[1, 1])
powerlaw('inductance_energy_density_volume','uniform linear magnetic medium with measured energy density and occupied volume','energy:total field energy;energyDensity:magnetic energy density;volume:field volume','U=uV',1,[1, 1])
powerlaw('charge_per_area_from_particle_density','abstract uniformly distributed one sign elementary charges on planar surface','electricDisplacement:charge per area magnitude;numberArea:elementary charge carriers per area','σ=e Ns',1.602176634e-19,[1])
powerlaw('drude_conductivity_single_carrier','homogeneous conductor in ideal classical drude model with supplied carrier mobility','conductivity:electrical conductivity;numberDensity:carrier number density;charge:carrier charge magnitude;carrierMobility:mobility magnitude','σ=nqμ',1,[1, 1, 1])
powerlaw('dielectric_relative_permittivity','linear isotropic dielectric with observed electric permittivity','scalar:relative permittivity;permittivity:absolute permittivity','εr=ε/ε0',112940906737.30191,[1])
powerlaw('magnetic_relative_permeability','linear isotropic magnetic medium with observed permeability','scalar:relative permeability;permeability:absolute permeability','μr=μ/μ0',795774.7150262763,[1])
law('dielectric_effective_series_layers','two linear planar dielectric layers of same area in series','permittivity:effective through thickness permittivity;length:first thickness;permittivity:first permittivity;length:second thickness;permittivity:second permittivity','εeff=(d1+d2)/(d1/ε1+d2/ε2)',lambda a,x,b,y:(a+b)/(a/x+b/y))
law('dielectric_effective_parallel_layers','two linear dielectric regions arranged side by side under same electric field','permittivity:effective parallel permittivity;permittivity:first permittivity;permittivity:second permittivity;scalar%:first area fraction','εeff=fε1+(1-f)ε2',lambda a,b,f:f*a+(1-f)*b)
law('magnetic_coenergy_linear_circuit','ideal linear magnetic circuit with flux linkage and current','energy:magnetic coenergy;flux:flux linkage;current:current magnitude','Wco=λ I/2',lambda l,i:l*i/2)
powerlaw('dielectric_loss_power','linear dielectric capacitor under sinusoidal rms voltage with small loss tangent','power:dielectric dissipation;freq:frequency;capacitance:capacitance;voltage:rms voltage;dielectricLoss:loss tangent','P=2πfCV² tan δ',6.283185307179586,[1, 1, 2, 1])
law('light_transit_time_medium','light pulse traveling through transparent nondispersive medium of fixed index','time:transit time;length:path length;scalar:refractive index','t=nL/c',lambda l,n:n*l/C,lambda t,l,n:n>=1)
law('optical_depth_transmission','homogeneous nonemitting absorber under ideal broadband attenuation model','scalar%:transmission fraction;scalar~:dimensionless optical depth','T=e^-τ',lambda t:exp(-t),inverse=((1,'τ=-ln T',lambda t:-log(t)),))
law('effective_optical_depth_series','two attenuating layers in pure absorption at same frequency','scalar~:total optical depth;scalar~:first optical depth;scalar~:second optical depth','τ=τ1+τ2',lambda a,b:a+b)
law('wave_group_delay','narrowband wave packet with measured path lengths and group speeds in two successive regions','time:group propagation delay;length:first segment length;speed:first group speed;length:second segment length;speed:second group speed','τ=L1/v1+L2/v2',lambda a,u,b,v:a/u+b/v)
law('quantum_energy_difference_photon','two abstract quantum stationary states with energy ordering','freq:transition photon frequency;energy?:upper level energy;energy?:lower level energy','ν=(Eu-El)/h',lambda a,b:(a-b)/H,lambda y,a,b:a>b)
powerlaw('quantum_free_nonrel_momentum_energy','free nonrelativistic particle with kinetic energy','momentum:momentum magnitude;mass:particle mass;energy:kinetic energy','p=√(2mK)',1.4142135623730951,[0.5, 0.5],lambda p,m,k:p/m<.01*C)
law('mean_lifetime_exponential_observed','abstract exponential disappearance law with measured half life','time:mean lifetime;time:half life','τ=t1/2 /ln 2',lambda t:t/log(2),inverse=((1,'t1/2=τ ln2',lambda t:t*log(2)),))
law('doubly_observed_geologic_average_rate','two geologic elevation epochs and measured time interval','speed?:signed average elevation change rate;length?:first elevation;length?:second elevation;time:elapsed interval','r=(z2-z1)/t',lambda a,b,t:(b-a)/t)
law('surface_albedo_from_measurements','surface energy observations with incident and reflected radiant fluxes','scalar%:surface albedo;intensity:incident irradiance;intensity~:reflected irradiance','α=Fr/Fi',lambda a,b:b/a,lambda y,a,b:b<=a)
law('net_radiation_four_components','surface radiation budget with measured shortwave and longwave components','radiativeForcing?:net surface radiation;intensity~:shortwave incoming;intensity~:shortwave outgoing;intensity~:longwave incoming;intensity~:longwave outgoing','Rn=S↓-S↑+L↓-L↑',lambda a,b,c,d:a-b+c-d)
powerlaw('surface_latent_energy_flux','aggregate evaporative energy balance at observed areal water loss rate','heatFlux:latent heat flux magnitude;heatmass:specific latent heat;massFlux:evaporative mass flux','LE=L E',1,[1, 1])
law('landscape_area_weighted_albedo','two land cover fractions with observed individual albedos','scalar%:aggregate albedo;scalar%:first area fraction;scalar%:first albedo;scalar%:second albedo','α=fα1+(1-f)α2',lambda f,a,b:f*a+(1-f)*b)
law('atmospheric_virtual_temperature','dilute moist air ideal virtual temperature approximation with known specific humidity','temp:virtual temperature;temp:absolute temperature;scalar%:water vapor specific humidity','Tv≈T(1+0.61q)',lambda t,q:t*(1+.61*q),lambda y,t,q:q<.05)
law('thermodynamic_lapse_rate_observed','observed atmospheric layer with measured temperatures and elevations','geothermalGradient?:temperature lapse rate;temp:lower temperature;temp:upper temperature;length:height interval','Γ=(Tlower-Tupper)/Δz',lambda a,b,z:(a-b)/z)
powerlaw('dry_adiabatic_lapse_rate','hydrostatic dry ideal atmosphere under reversible adiabatic parcel displacement','geothermalGradient:dry adiabatic lapse rate;accel:gravity magnitude;specheat:constant pressure specific heat','Γd=g/cp',1,[1, -1])
law('fractional_cloud_cover_weighted_flux','two field of view sky regions with known areal cover and irradiance','intensity~:area averaged irradiance;scalar%:cloud covered fraction;intensity~:cloud covered irradiance;intensity~:clear sky irradiance','F=fFc+(1-f)Fs',lambda f,a,b:f*a+(1-f)*b)
law('hydrology_simple_storage_change','catchment water balance over same interval measured as volumes','volume?:change in water storage;volume~:precipitation volume;volume~:incoming flow volume;volume~:outgoing flow volume;volume~:evapotranspiration volume','ΔS=P+I-Q-ET',lambda p,i,q,e:p+i-q-e)
law('hydrograph_two_flow_mean','linear variation of observed stream discharge between two adjacent times','volume:passed water volume;flow:first observed discharge;flow:second observed discharge;time:time interval','V=(Q1+Q2)Δt/2',lambda a,b,t:(a+b)*t/2)
law('ocean_freshwater_equivalent','water column salinity relative to fixed reference','length?:freshwater equivalent thickness;length:water layer thickness;salinity:observed salinity;salinity:reference salinity','hfw=h(1-S/Sref)',lambda h,s,r:h*(1-s/r))

LAWS=tuple(LAWS)
