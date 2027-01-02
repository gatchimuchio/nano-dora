# SPDX-License-Identifier: Apache-2.0
"""R45 independent science capability registry; candidate-blind inference.

Uses the reviewed R34 natural observation grammar and unit normalization as a
pure shared substrate. R35 has its own immutable model registry and dimension
extensions. No earlier model, fixed core, external evaluator or cohort access.
Full role consumption and explicit domain requirements precede any candidate use.
"""
from math import (acos,asin,atan,atan2,ceil,comb,cos,cosh,erf,exp,expm1,
                  factorial,hypot,isfinite,log,log1p,log10,pi,sin,sinh,sqrt,tan,tanh)
from decimal import Decimal, InvalidOperation
import re
from . import scientific_natural_r34 as base

# Extended dimensional vocabulary; never mutate the earlier module.
D=dict(base.D)
def dim(name,si,units=(),affine=()):
    D[name]=base.Dimension(si,{si:1.0,**dict(units)},dict(affine))
dim('areaMoment','m^4',[('mm^4',1e-12),('cm^4',1e-8)])
dim('sectionMod','m^3',[('mm^3',1e-9),('cm^3',1e-6)])
dim('polarMoment','m^4',[('mm^4',1e-12),('cm^4',1e-8)])
dim('angularMomentum','kg m^2/s',[('J s',1)])
dim('jerk','m/s^3')
dim('velocityPotential','m^2/s')
dim('specificEnergy','J/kg',[('kJ/kg',1e3),('m^2/s^2',1)])
dim('specificVolume','m^3/kg',[('L/kg',1e-3)])
dim('entropy','J/K',[('kJ/K',1e3)])
dim('molarEntropy','J/(mol K)',[('J/mol/K',1),('kJ/(mol K)',1e3)])
dim('molarVolume','m^3/mol',[('L/mol',1e-3),('cm^3/mol',1e-6)])
dim('specificEntropy','J/(kg K)',[('kJ/(kg K)',1e3)])
dim('expansion','K^-1',[('1/K',1)])
dim('compressibility','Pa^-1',[('1/Pa',1),('MPa^-1',1e-6)])
dim('heatFlux','W/m^2',[('kW/m^2',1e3)])
dim('thermalResistanceArea','m^2 K/W')
dim('electricDisplacement','C/m^2',[('uC/m^2',1e-6)])
dim('currentDensity','A/m^2',[('mA/cm^2',10)])
dim('electricDipole','C m',[('D',3.33564e-30)])
dim('magneticMoment','A m^2',[('J/T',1)])
dim('magneticFieldStrength','A/m')
dim('magneticReluctance','A/Wb')
dim('permittivity','F/m')
dim('permeability','H/m')
dim('mobility','m^2/(V s)',[('cm^2/(V s)',1e-4)])
dim('powerApparent','VA',[('kVA',1e3)])
dim('powerReactive','var',[('kvar',1e3)])
dim('energyDensity','J/m^3',[('kJ/m^3',1e3)])
dim('irradianceDose','J/m^2')
dim('soundLevel','dB',[('',1)])
dim('spatialFrequency','m^-1',[('cycles/mm',1e3)])
dim('spectralShift','m',[('nm',1e-9),('um',1e-6),('μm',1e-6)])
dim('massPerAmount','kg/mol',[('g/mol',1e-3)])
dim('molality','mol/kg')
dim('massConcentration','kg/m^3',[('g/L',1),('mg/L',1e-3)])
dim('surfaceConcentration','mol/m^2')
dim('molarFlux','mol/(m^2 s)')
dim('permeance','mol/(m^2 s Pa)')
dim('molarRate','mol/(m^3 s)',[('mol/(L s)',1e3)])
dim('molarAbsorbance','m^2/mol',[('L/(mol cm)',.1)])
dim('boltzmannEntropy','J/K')
dim('luminousFlux','lm')
dim('illuminance','lx')
dim('thermalConductance','W/K',[('kW/K',1e3)])
dim('powerSpectralDensity','W/Hz')
dim('frequencyRate','Hz/s')
dim('linearImpulse','N s',[('kg m/s',1)])
dim('surfaceGravityParameter','m^3/s^2')
dim('hubbleRate','s^-1',[('km/s/Mpc',1000/(1e6*base.PARSEC))])
dim('astronomicalLuminosity','W',[('Lsun',3.828e26)])
dim('thermalMolarPressure','Pa/K')
dim('areaPerMass','m^2/kg',[('cm^2/g',.1)])
dim('torsionalStiffness','N m/rad',[('N m',1)])
dim('angularImpulse','N m s',[('kg m^2/s',1)])
dim('kinematicRate','m^2/s',[('cm^2/s',1e-4)])
dim('massFlux','kg/(m^2 s)')
dim('electricFlux','V m',[('N m^2/C',1)])
dim('magneticFluxDensityGradient','T/m')
dim('electricConductance','S',[('mS',1e-3)])
dim('specificForce','N/kg',[('m/s^2',1)])
dim('linearMassDensity','kg/m',[('g/m',1e-3)])

G=base.G; C=base.C; K=base.K_B; RG=base.R_G; H=base.H
EPS=base.EPS_0; MU=base.MU_0; SIGMA=base.SIGMA
AU=base.AU; PC=base.PARSEC; E=1.602176634e-19; NA=6.02214076e23; F=base.FARADAY
G0=9.80665
HB=H/(2*pi)
def check(cond,value):
    if not cond:raise ValueError('outside explicitly stated physical domain')
    return value
def integer(x): return 0<=x<=1000000 and x==int(x)
def smallv(x): return abs(x)<.01*C
def bound(x,lo,hi): return lo<=x<=hi
def valid(v,r): return base.valid(v,r)
def role(spec):
    # "dimension: aliases" with optional suffix constraint in dimension.
    tag,names=spec.split(':',1)
    c='positive'
    if tag[-1:] in {'?','~','#','%'}:
        tag,c=tag[:-1],{'?':'any','~':'nonnegative','#':'count','%':'probability'}[tag[-1]]
    if tag not in D: raise ValueError(tag)
    return base.Role(tag,c,tuple(names.split('|')))
MODELS=[]
def register(name,domains,fields,target,formula,calculate,guard=None):
    inroles={str(i):role(x) for i,x in enumerate(fields.split(';'))}
    def compute(vs):
        args=tuple(vs[str(i)] for i in range(len(inroles)))
        if guard is not None and not guard(*args):raise ValueError('cross-role consistency')
        return calculate(*args)
    out=base.Output(role(target),formula,compute)
    if any(m.name==name for m in MODELS):raise ValueError(name)
    MODELS.append(base.Model(name,tuple(domains.split('|')),inroles,{'result':out}))

def convert(raw,r,*,target_unit=None):
    if not isinstance(raw,str):return None
    mo=base._QTY.fullmatch(base.norm(raw).strip())
    if not mo:return None
    q,u=mo.groups(); u=base.unit(u)
    d=D[r.dimension]
    if not u and target_unit is not None:u=target_unit
    try:
        number=Decimal(q); v=float(number)
        delta=float(Decimal(1).scaleb(number.as_tuple().exponent))/2
        if u in d.units:return v*d.units[u],abs(delta*d.units[u]),u
        if u in d.affine:return v+d.affine[u],abs(delta),u
    except (InvalidOperation,ArithmeticError,ValueError,OverflowError):pass
    return None
def observed(body,model):
    for domain in model.domains:
        match=base.prefix_for(domain).fullmatch(body)
        if not match:continue
        aliases=tuple(n for r in model.fields.values() for n in r.names)
        pieces=base.separators(aliases).split(match[1])
        if len(pieces)!=len(model.fields): continue
        values={}; trace=[]
        for piece in pieces:
            hits={}
            for key,r in model.fields.items():
                for a in r.names:
                    m=base.field_pattern(a).fullmatch(piece) or base.reverse_pattern(a).fullmatch(piece)
                    if m:
                        raw=m[1]; converted=convert(raw,r)
                        if converted is not None and valid(converted[0],r):
                            hits[key]=(converted[0],raw,r.dimension)
            if len(hits)!=1:break
            key,(value,raw,dimension)=next(iter(hits.items()))
            if key in values:break
            values[key]=value;trace.append((key,value,raw,dimension))
        if set(values)==set(model.fields):return values,tuple(sorted(trace)),domain
    return None
def target(goal,m):
    goal=re.sub(r'^(?:(?:the|its|a|an|value of)\s+)+','',goal.strip(' .?!'),flags=re.I)
    goal=re.sub(r'\s*,?\s+(?:expressed|measured|reported|given) in\s+',' in ',goal,flags=re.I)
    goal=re.sub(r'\s*\(in ([^)]+)\)$',r' in \1',goal,flags=re.I)
    hit=set()
    for key,o in m.outputs.items():
        for a in o.role.names:
            match=re.fullmatch(re.escape(a)+r'(?:\s+in\s+(.+))?',goal,re.I)
            if match:
                r=D[o.role.dimension]; u=base.unit(match[1]) if match[1] else None
                if u is not None and u.casefold()=='si units':u=r.si
                if u is None or u in r.units or u in r.affine:hit.add((key,u))
    return next(iter(hit)) if len(hit)==1 else None
def relation_target(goal,m):
    goal=re.sub(r'^(?:(?:the|its)\s+)+','',goal.strip(' .?!'),flags=re.I)
    hit=set()
    for key,o in m.outputs.items():
        for alias in o.role.names:
            a=r'(?:the |its )?'+re.escape(alias)
            if re.fullmatch(r'(?:the )?sign of '+a,goal,re.I):
                hit.add((key,'sign',0.0));continue
            match=re.fullmatch(r'(?:the )?(?:relation of|comparison of) '+a+r' (?:to|with) (.+)',goal,re.I)
            if match:
                v=convert(match[1],o.role)
                if v is not None and isfinite(v[0]):hit.add((key,'compare',v[0]))
                continue
            match=re.fullmatch(r'whether '+a+r' (?:is|would be) (greater than|less than|at least|at most|equal to|not equal to) (.+)',goal,re.I)
            if match:
                v=convert(match[2],o.role)
                if v is not None and isfinite(v[0]):hit.add((key,match[1].casefold(),v[0]))
    return next(iter(hit)) if len(hit)==1 else None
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

def find_scientific_natural_r35(question,choices):
    if not isinstance(question,str) or not 12<=len(question)<=3200 or not isinstance(choices,(tuple,list)):return ()
    q=base.norm(question).strip(' .?!')
    models={}
    for body,goal in base.views(q):
        for m in MODELS:
            if not any(base.prefix_for(d).fullmatch(body) for d in m.domains):continue
            t=target(goal,m); rel=relation_target(goal,m)
            if t is None and rel is None:continue
            if t is not None and rel is not None:return ()
            obs=observed(body,m)
            if obs is None:continue
            values,witness,domain=obs
            key,display=t if t is not None else (rel[0],None)
            models[(m.name,key,display,rel,tuple(sorted(values.items())))]=(m,key,display,rel,values,witness,domain)
    if len(models)!=1:return ()
    m,key,display,rel,values,witness,domain=next(iter(models.values()))
    o=m.outputs[key]
    try:
        value=float(o.evaluate(values))
        if not valid(value,o.role):return ()
        if rel is None:index=select(choices,value,o.role,display)
        else:
            decision=base.relation_decision(value,rel[1],rel[2])
            if decision is None:return ()
            index=base.selected_relation(choices,decision)
    except (ArithmeticError,ValueError,TypeError,OverflowError):return ()
    if index is None:return ()
    trace=('complete typed R45 scientific domain='+domain,
           *(f'observed {m.fields[k].names[0]}={raw} = {v:.17g} {D[d].si}' for k,v,raw,d in witness),
           'law='+o.formula,f'derived {o.role.names[0]}={value:.17g} {D[o.role.dimension].si}')
    if rel is not None:
        return ((index,'natural_r35:'+m.name+':'+key+':relation',decision,'relation',trace+(f'relation {rel[1]} {rel[2]:.17g} {D[o.role.dimension].si}: {decision}',)),)
    return ((index,'natural_r35:'+m.name+':'+key,value,D[o.role.dimension].si,trace),)

# Independently authored model declarations follow.
register('angular_impulse','rigid body with constant axial torque during a specified interval','torque?:net torque;time~:duration','angularImpulse?:angular impulse|change in angular momentum','J=τΔt',lambda t,s:t*s)
register('linear_impulse_uniform','object subjected to constant one dimensional net force','force?:net force;time~:duration','linearImpulse?:linear impulse|change in momentum','J=FΔt',lambda f,t:f*t)
register('angular_momentum_rigid','rigid body rotating about its principal axis','inertia:moment of inertia;angularspeed?:angular velocity','angularMomentum?:angular momentum','L=Iω',lambda i,w:i*w)
register('angular_momentum_conserved','isolated rigid rotor with two moments of inertia and no external torque','inertia:initial moment of inertia;inertia:final moment of inertia;angularspeed?:initial angular velocity','angularspeed?:final angular velocity','I1ω1=I2ω2',lambda a,b,w:a*w/b)
register('uniform_rod_center_inertia','uniform slender rod about a perpendicular axis through its midpoint','mass:mass;length:length','inertia:moment of inertia','I=ML²/12',lambda m,l:m*l*l/12)
register('uniform_rectangular_plate_inertia','uniform thin rectangular plate about its normal central axis','mass:mass;length:width;length:height','inertia:moment of inertia','I=M(a²+b²)/12',lambda m,a,b:m*(a*a+b*b)/12)
register('solid_cylinder_axial_inertia','uniform solid cylinder about its longitudinal symmetry axis','mass:mass;length:radius','inertia:moment of inertia','I=MR²/2',lambda m,r:m*r*r/2)
register('hollow_sphere_inertia','uniform thin spherical shell about a diameter','mass:mass;length:radius','inertia:moment of inertia','I=2MR²/3',lambda m,r:2*m*r*r/3)
register('center_mass_two_point_axis','two point masses on a signed coordinate axis','mass:first mass;length?:first coordinate;mass:second mass;length?:second coordinate','length?:center of mass coordinate|centre of mass coordinate','xcm=(m1x1+m2x2)/(m1+m2)',lambda a,x,b,y:(a*x+b*y)/(a+b))
register('reduced_mass_two','newtonian isolated pair of bodies with specified masses','mass:first mass;mass:second mass','mass:reduced mass','μ=m1m2/(m1+m2)',lambda a,b:a*b/(a+b))
register('instantaneous_rotary_power','rotating shaft with specified torque and angular speed','torque?:shaft torque;angularspeed?:angular velocity','power?:mechanical power','P=τω',lambda t,w:t*w)
register('balanced_lever_load','ideal static lever with force lines perpendicular to its arms','force:effort force;length:effort arm;length:load arm','force:balanced load force','F1 l1=F2 l2',lambda f,a,b:f*a/b)
register('moment_couple','pair of equal opposite parallel forces','force:force magnitude;length:perpendicular separation','torque:couple moment magnitude','M=Fd',lambda f,d:f*d)
register('mechanical_efficiency_work','machine with measured mechanical input and useful work','energy:input work;energy~:useful output work','scalar%:mechanical efficiency','η=Wout/Win',lambda a,b:b/a,lambda a,b:b<=a)
register('body_accel_plane','frictionless inclined plane with a nonrelativistic body','accel:gravitational acceleration;angle~:inclination angle','accel~:downhill acceleration','a=g sin θ',lambda g,t:g*sin(t),lambda g,t:t<=pi/2)
register('body_accel_slide','body sliding downhill on a straight incline with constant kinetic friction','accel:gravitational acceleration;angle~:inclination angle;scalar~:kinetic friction coefficient','accel?:signed downhill acceleration','a=g(sin θ-μk cos θ)',lambda g,t,u:g*(sin(t)-u*cos(t)),lambda g,t,u:t<pi/2)
register('banked_turn_speed','frictionless banked circular track at constant speed','length:track radius;accel:gravitational acceleration;angle~:bank angle','speed~:ideal speed','v=√(rg tan θ)',lambda r,g,t:sqrt(r*g*tan(t)),lambda r,g,t:t<pi/2)
register('friction_horizontal_turn','flat circular path with coulomb static friction','length:path radius;accel:gravitational acceleration;scalar~:static friction coefficient','speed~:maximum non-skidding speed','vmax=√(μsrg)',lambda r,g,u:sqrt(u*r*g))
register('accelerated_elevator_apparent_weight','body supported by a scale in a vertically accelerating elevator','mass:mass;accel:gravitational acceleration;accel?:upward acceleration','force~:apparent weight|scale force','N=m(g+a)',lambda m,g,a:m*(g+a),lambda m,g,a:a>=-g)
register('atwood_ideal','ideal atwood machine with two suspended point masses and frictionless pulley','mass:first mass;mass:second mass;accel:gravitational acceleration','accel?:first mass downward acceleration','a=(m1-m2)g/(m1+m2)',lambda a,b,g:(a-b)*g/(a+b))
register('symmetric_two_support_beam_reaction','weightless simply supported beam with one point load between supports','length:support span;force:point load;length~:load distance from left support','force~:left support reaction','RL=F(L-x)/L',lambda l,f,x:f*(l-x)/l,lambda l,f,x:x<=l)
register('spring_series_mass_period','mass attached to two ideal springs in series in an undamped oscillator','mass:oscillating mass;spring:first spring constant;spring:second spring constant','time:oscillation period','T=2π√(m(k1+k2)/(k1k2))',lambda m,a,b:2*pi*sqrt(m*(a+b)/(a*b)))
register('damped_oscillation_critical','linear viscously damped oscillator with inertial mass and elastic stiffness','mass:mass;spring:spring constant','massflow:critical damping coefficient','ccrit=2√(mk)',lambda m,k:2*sqrt(m*k))
register('viscous_oscillator_ratio','linear viscously damped mass spring oscillator','mass:mass;spring:spring constant;massflow~:linear damping coefficient','scalar~:damping ratio','ζ=c/(2√(mk))',lambda m,k,c:c/(2*sqrt(m*k)))
register('underdamped_frequency','underdamped linear oscillator with natural angular frequency and damping ratio','angularspeed:undamped natural angular frequency;scalar~:damping ratio','angularspeed:underdamped angular frequency','ωd=ωn√(1-ζ²)',lambda w,z:w*sqrt(1-z*z),lambda w,z:z<1)
register('underdamped_amplitude_ratio','free underdamped oscillator with exponential envelope','rate~:damping rate;time~:elapsed time','scalar%:remaining amplitude fraction','A/A0=e^(-βt)',lambda b,t:exp(-b*t))
register('quality_factor_damped','lightly damped harmonic resonator with specified energy loss per cycle','energy:stored energy;energy:energy lost per cycle','scalar:quality factor','Q=2πE/ΔE',lambda e,d:2*pi*e/d,lambda e,d:d<e/5)
register('resonance_bandwidth','single isolated resonance with measured half power bandwidth','freq:center frequency;freq:half power bandwidth','scalar:quality factor','Q=f0/Δf',lambda f,d:f/d,lambda f,d:d<f)
register('rect_section_second_moment','rectangular beam section about its centroidal bending axis parallel to width','length:section width;length:section height','areaMoment:second moment of area','I=bh³/12',lambda b,h:b*h**3/12)
register('circle_section_second_moment','solid circular cross section about its centroidal diameter','length:diameter','areaMoment:second moment of area','I=πd⁴/64',lambda d:pi*d**4/64)
register('annular_section_second_moment','annular circular cross section about its centroidal diameter','length:outer diameter;length~:inner diameter','areaMoment:second moment of area','I=π(Do⁴-Di⁴)/64',lambda a,b:pi*(a**4-b**4)/64,lambda a,b:b<a)
register('rect_section_modulus','rectangular section with bending about its centroidal horizontal axis','length:width;length:height','sectionMod:elastic section modulus','Z=bh²/6',lambda b,h:b*h*h/6)
register('beam_pure_bending_stress','linear elastic beam in pure bending','torque?:bending moment;length?:signed distance from neutral axis;areaMoment:second moment of area','pressure?:longitudinal bending stress','σ=My/I',lambda m,y,i:m*y/i)
register('bending_radius','linear elastic euler bernoulli beam in uniform nonzero bending','pressure:young modulus;areaMoment:second moment of area;torque:bending moment magnitude','length:bending radius','R=EI/M',lambda e,i,m:e*i/m)
register('cantilever_end_deflection','linear elastic euler bernoulli cantilever with transverse point force at free end','force:tip force;length:span;pressure:young modulus;areaMoment:second moment of area','length:tip deflection magnitude','δ=FL³/(3EI)',lambda f,l,e,i:f*l**3/(3*e*i))
register('cantilever_uniform_deflection','linear elastic euler bernoulli cantilever with uniformly distributed transverse load','force:total distributed load;length:span;pressure:young modulus;areaMoment:second moment of area','length:tip deflection magnitude','δ=FL³/(8EI)',lambda f,l,e,i:f*l**3/(8*e*i))
register('simply_supported_center_deflection','linear elastic euler bernoulli simply supported beam with midpoint point force','force:center point force;length:span;pressure:young modulus;areaMoment:second moment of area','length:midpoint deflection magnitude','δ=FL³/(48EI)',lambda f,l,e,i:f*l**3/(48*e*i))
register('simply_supported_uniform_deflection','linear elastic euler bernoulli simply supported beam with uniform load','force:total distributed load;length:span;pressure:young modulus;areaMoment:second moment of area','length:midpoint deflection magnitude','δ=5FL³/(384EI)',lambda f,l,e,i:5*f*l**3/(384*e*i))
register('beam_center_moment','ideal simply supported beam with midpoint transverse point force','force:point force;length:span','torque:maximum bending moment magnitude','Mmax=FL/4',lambda f,l:f*l/4)
register('beam_uniform_moment','ideal simply supported beam with uniformly distributed transverse load','force:total distributed load;length:span','torque:maximum bending moment magnitude','Mmax=FL/8',lambda f,l:f*l/8)
register('circular_shaft_torsion_angle','linearly elastic uniform circular shaft under pure torque','torque?:applied torque;length:shaft length;pressure:shear modulus;polarMoment:polar moment of area','angle?:twist angle','θ=TL/(GJ)',lambda t,l,g,j:t*l/(g*j))
register('circular_shaft_torsion_stress','linearly elastic circular shaft under pure torque','torque:torque magnitude;length:outer radius;polarMoment:polar moment of area','pressure:maximum torsional shear stress','τmax=Tr/J',lambda t,r,j:t*r/j)
register('shaft_polar_moment','solid circular shaft cross section','length:diameter','polarMoment:polar moment of area','J=πd⁴/32',lambda d:pi*d**4/32)
register('elastic_euler_buckling','ideal slender elastic column with pinned ends','pressure:young modulus;areaMoment:minimum second moment of area;length:column length','force:elastic critical buckling load','Pcr=π²EI/L²',lambda e,i,l:pi*pi*e*i/(l*l))
register('radius_gyration_section','cross section with known area and centroidal second moment','area:cross sectional area;areaMoment:second moment of area','length:radius of gyration','r=√(I/A)',lambda a,i:sqrt(i/a))
register('volumetric_bulk_strain','isotropic solid under uniform hydrostatic compression with small strain','pressure:bulk modulus;pressure~:pressure increase','scalar~:volume reduction fraction','εv=ΔP/K',lambda k,p:p/k,lambda k,p:p/k<.02)
register('uniaxial_strain_energy_density','linearly elastic solid under small uniaxial strain','pressure:young modulus;scalar?:axial strain','energyDensity~:elastic energy density','u=Eε²/2',lambda e,s:e*s*s/2,lambda e,s:abs(s)<.02)
register('safety_factor_static','engineering component under nominal static stress with specified allowable capacity','pressure:specified limiting stress;pressure:nominal equivalent stress','scalar:stress safety factor','n=σlim/σ',lambda a,b:a/b)
register('thin_hoop_stress_abstract','thin cylindrical membrane under small specified pressure difference with no longitudinal load calculation','pressure~:pressure difference;length:mean radius;length:membrane thickness','pressure~:circumferential membrane stress','σθ=ΔPr/t',lambda p,r,t:p*r/t,lambda p,r,t:t/r<.05)
register('rotor_angular_work','rigid rotor rotating through a known signed angular displacement under constant torque','torque?:net torque;angle?:angular displacement','energy?:rotational work','W=τθ',lambda t,a:t*a)
register('bernoulli_elevation_change','steady inviscid incompressible flow along one streamline at constant density','pressure:initial pressure;density:density;speed~:initial flow speed;speed~:final flow speed;accel:gravitational acceleration;length?:final elevation minus initial elevation','pressure:final pressure','p2=p1+ρ(v1²-v2²)/2-ρgΔz',lambda p,r,v,w,g,z:p+r*(v*v-w*w)/2-r*g*z,lambda p,r,v,w,g,z:p+r*(v*v-w*w)/2-r*g*z>0)
register('pitot_speed','steady low speed incompressible flow with stagnation and static pressure measured at the same elevation','pressure:stagnation pressure;pressure:static pressure;density:fluid density','speed~:flow speed','v=√[2(p0-p)/ρ]',lambda a,b,r:sqrt(2*(a-b)/r),lambda a,b,r:a>=b)
register('dynamic_pressure','steady incompressible flow with specified uniform speed','density:fluid density;speed~:flow speed','pressure~:dynamic pressure','q=ρv²/2',lambda r,v:r*v*v/2)
register('kinetic_energy_fluid_head','steady incompressible flow with known speed and gravity','speed~:flow speed;accel:gravitational acceleration','length~:velocity head','h=v²/(2g)',lambda v,g:v*v/(2*g))
register('pressure_fluid_head','incompressible static fluid of constant density with specified gauge pressure difference','pressure?:gauge pressure difference;density:fluid density;accel:gravitational acceleration','length?:pressure head','h=p/(ρg)',lambda p,r,g:p/(r*g))
register('torricelli_efflux','large open reservoir with ideal small outlet to same ambient pressure','length~:water surface height above outlet;accel:gravitational acceleration','speed~:ideal outlet speed','v=√(2gh)',lambda h,g:sqrt(2*g*h))
register('minor_loss_head','steady incompressible pipe flow through local fitting with known loss coefficient','scalar~:minor loss coefficient;speed~:flow speed;accel:gravitational acceleration','length~:minor head loss','h=Kv²/(2g)',lambda k,v,g:k*v*v/(2*g))
register('pump_shaft_power','steady incompressible pump with specified total head rise and efficiency','density:fluid density;flow:volumetric flow rate;accel:gravitational acceleration;length:total head rise;scalar%:pump efficiency','power:shaft input power','P=ρgQH/η',lambda r,q,g,h,e:r*q*g*h/e,lambda r,q,g,h,e:e>0)
register('hydraulic_turbine_power','steady incompressible hydraulic turbine with specified available head and efficiency','density:fluid density;flow:volumetric flow rate;accel:gravitational acceleration;length:available head;scalar%:turbine efficiency','power~:shaft output power','P=ηρgQH',lambda r,q,g,h,e:e*r*q*g*h)
register('laminar_fanning_factor','fully developed laminar circular pipe flow with specified reynolds number','scalar:reynolds number','scalar:darcy friction factor','fD=64/Re',lambda r:64/r,lambda r:r<2300)
register('fluid_froude','gravity dominated free surface flow with characteristic hydraulic depth','speed~:flow speed;accel:gravitational acceleration;length:hydraulic depth','scalar~:froude number','Fr=v/√(gD)',lambda v,g,d:v/sqrt(g*d))
register('fluid_mach','continuum flow in a medium with known local sound speed','speed~:fluid speed;speed:local sound speed','scalar~:mach number','Ma=v/cs',lambda v,c:v/c)
register('fluid_weber','inertial and surface tension competition in a two phase continuum','density:fluid density;speed~:flow speed;length:characteristic diameter;surfacetension:surface tension','scalar~:weber number','We=ρv²D/σ',lambda r,v,d,s:r*v*v*d/s)
register('prandtl_number','single phase fluid with known momentum and thermal diffusivity','kinvisc:momentum diffusivity;kinvisc:thermal diffusivity','scalar:prandtl number','Pr=ν/α',lambda n,a:n/a)
register('peclet_thermal','continuum heat transport with specified thermal diffusivity and bulk speed','speed~:bulk speed;length:characteristic length;kinvisc:thermal diffusivity','scalar~:thermal peclet number','Pe=vL/α',lambda v,l,a:v*l/a)
register('schmidt_number','single phase dilute species transport with specified fluid kinematic viscosity','kinvisc:kinematic viscosity;kinvisc:mass diffusivity','scalar:schmidt number','Sc=ν/D',lambda n,d:n/d)
register('nusselt_number','convective heat transfer at a specified characteristic length','thermalh:convection coefficient;length:characteristic length;thermcond:fluid thermal conductivity','scalar:nusselt number','Nu=hL/k',lambda h,l,k:h*l/k)
register('biot_number','solid exchanging heat with a surrounding fluid','thermalh:surface heat transfer coefficient;length:characteristic length;thermcond:solid thermal conductivity','scalar:biot number','Bi=hLc/ks',lambda h,l,k:h*l/k)
register('fourier_number','transient conduction through a solid with known thermal diffusivity','kinvisc:thermal diffusivity;time~:elapsed time;length:characteristic length','scalar~:fourier number','Fo=αt/L²',lambda a,t,l:a*t/(l*l))
register('grashof_number_thermal','natural convection with boussinesq density approximation','accel:gravitational acceleration;expansion:thermal expansion coefficient;tempdiff:temperature difference magnitude;length:characteristic length;kinvisc:kinematic viscosity','scalar:grashof number','Gr=gβΔTL³/ν²',lambda g,b,t,l,n:g*b*t*l**3/(n*n))
register('rayleigh_number','natural convection with known grashof and prandtl numbers','scalar:grashof number;scalar:prandtl number','scalar:rayleigh number','Ra=GrPr',lambda g,p:g*p)
register('stefan_number','phase change thermal transport with specified sensible and latent heat scales','specheat:specific heat capacity;tempdiff:temperature difference magnitude;heatmass:specific latent heat','scalar:stefan number','Ste=cpΔT/Lh',lambda c,t,l:c*t/l)
register('thermal_resistance_series','two thermal resistances in series under steady conduction','thermres:first thermal resistance;thermres:second thermal resistance','thermres:equivalent thermal resistance','R=R1+R2',lambda a,b:a+b)
register('thermal_resistance_parallel','two thermal resistances in parallel between identical boundary temperatures','thermres:first thermal resistance;thermres:second thermal resistance','thermres:equivalent thermal resistance','R=R1R2/(R1+R2)',lambda a,b:a*b/(a+b))
register('thermal_flux_wall','uniform plane wall in steady one dimensional conduction at constant conductivity','thermcond:thermal conductivity;tempdiff?:signed temperature difference;length:wall thickness','heatFlux?:signed heat flux','q=kΔT/L',lambda k,t,l:k*t/l)
register('spherical_thermal_resistance','homogeneous hollow spherical shell in steady radial conduction','thermcond:thermal conductivity;length:inner radius;length:outer radius','thermres:thermal resistance','R=(1/r1-1/r2)/(4πk)',lambda k,a,b:(1/a-1/b)/(4*pi*k),lambda k,a,b:b>a)
register('thermal_contact_layer','uniform thermal contact interface with specified areal contact resistance','thermalResistanceArea:contact resistance per area;area:contact area','thermres:total contact thermal resistance','R=Rpp/A',lambda r,a:r/a)
register('convective_film_resistance','uniform convection boundary of known area','thermalh:heat transfer coefficient;area:surface area','thermres:convective thermal resistance','R=1/(hA)',lambda h,a:1/(h*a))
register('heat_exchanger_lmtd','counterflow heat exchanger in steady operation with positive end temperature differences','tempdiff:hot end temperature difference;tempdiff:cold end temperature difference','tempdiff:log mean temperature difference','LMTD=(ΔT1-ΔT2)/ln(ΔT1/ΔT2)',lambda a,b:a if a==b else (a-b)/log(a/b))
register('heat_exchange_capacity_rate','single phase fluid stream with constant specific heat','massflow:mass flow rate;specheat:specific heat capacity','thermalConductance:heat capacity rate','Cdot=ṁcp',lambda m,c:m*c)
register('heat_exchanger_effectiveness','steady two stream heat exchanger with measured transfer rate and limiting capacity rate','power~:heat transfer rate;thermalConductance:minimum heat capacity rate;tempdiff:inlet temperature difference','scalar%:heat exchanger effectiveness','ε=Q/(CminΔTin)',lambda q,c,t:q/(c*t),lambda q,c,t:q<=c*t)
register('mass_specific_gas_constant','ideal gas with known molar mass','molarmass:molar mass','specheat:specific gas constant','Rs=R/M',lambda m:RG/m)
register('gas_mayer_cv','calorically perfect ideal gas with specified specific heat at constant pressure','specheat:specific heat at constant pressure;specheat:specific gas constant','specheat:specific heat at constant volume','cv=cp-Rs',lambda p,r:p-r,lambda p,r:p>r)
register('gas_ratio_specific_heats','calorically perfect ideal gas with measured specific heats','specheat:specific heat at constant pressure;specheat:specific heat at constant volume','scalar:ratio of specific heats|adiabatic index','γ=cp/cv',lambda p,v:p/v,lambda p,v:p>v)
register('ideal_gas_speed_of_sound','calorically perfect ideal gas under small isentropic acoustic disturbance','scalar:ratio of specific heats;specheat:specific gas constant;temp:absolute temperature','speed:speed of sound','a=√(γRsT)',lambda g,r,t:sqrt(g*r*t),lambda g,r,t:g>1)
register('isentropic_stagnation_temp','calorically perfect ideal gas at known speed with negligible potential energy','temp:static temperature;speed~:flow speed;specheat:specific heat at constant pressure','temp:stagnation temperature','T0=T+v²/(2cp)',lambda t,v,c:t+v*v/(2*c))
register('isentropic_stagnation_pressure','calorically perfect ideal gas undergoing isentropic stagnation','pressure:static pressure;scalar~:mach number;scalar:ratio of specific heats','pressure:stagnation pressure','p0=p[1+(γ-1)Ma²/2]^(γ/(γ-1))',lambda p,m,g:p*(1+(g-1)*m*m/2)**(g/(g-1)),lambda p,m,g:1<g<=2 and m<=1)
register('gas_specific_internal_energy_change','calorically perfect ideal gas with fixed specific heat at constant volume','mass:gas mass;specheat:specific heat at constant volume;tempdiff?:temperature change','energy?:internal energy change','ΔU=m cv ΔT',lambda m,c,t:m*c*t)
register('gas_enthalpy_change','calorically perfect ideal gas with fixed specific heat at constant pressure','mass:gas mass;specheat:specific heat at constant pressure;tempdiff?:temperature change','energy?:enthalpy change','ΔH=m cp ΔT',lambda m,c,t:m*c*t)
register('polytropic_boundary_work','closed ideal gas under quasistatic polytropic process with constant nonunity exponent','pressure:initial pressure;volume:initial volume;pressure:final pressure;volume:final volume;scalar?:polytropic exponent','energy?:work done by gas','W=(p2V2-p1V1)/(1-n)',lambda p,a,q,b,n:(q*b-p*a)/(1-n),lambda p,a,q,b,n:abs(n-1)>1e-8 and abs(log(q/p)+n*log(b/a))<1e-7)
register('ideal_gas_entropy_state','closed calorically perfect ideal gas with known heat capacity and two temperature-volume states','mass:gas mass;specheat:specific heat at constant volume;specheat:specific gas constant;temp:initial temperature;temp:final temperature;volume:initial volume;volume:final volume','entropy?:gas entropy change','ΔS=m[cv ln(T2/T1)+Rs ln(V2/V1)]',lambda m,c,r,t,u,v,w:m*(c*log(u/t)+r*log(w/v)))
register('incompressible_entropy_change','incompressible substance with constant specific heat capacity and no phase change','mass:mass;specheat:specific heat capacity;temp:initial temperature;temp:final temperature','entropy?:entropy change','ΔS=mc ln(T2/T1)',lambda m,c,t,u:m*c*log(u/t))
register('entropy_generation_reservoirs','heat transfer of specified magnitude from a hot constant temperature reservoir directly into a cold reservoir','energy~:transferred heat magnitude;temp:hot temperature;temp:cold temperature','entropy~:total entropy generation','Sgen=Q(1/Tc-1/Th)',lambda q,h,c:q*(1/c-1/h),lambda q,h,c:h>=c)
register('entropy_isolated_mixing_two','isolated system consisting of two incompressible bodies with constant specific heats','heatcap:first thermal capacitance;temp:first initial temperature;heatcap:second thermal capacitance;temp:second initial temperature','entropy~:total entropy generation','Tf=(C1T1+C2T2)/(C1+C2); S=C1 ln(Tf/T1)+C2 ln(Tf/T2)',lambda a,t,b,u:a*log((a*t+b*u)/(a+b)/t)+b*log((a*t+b*u)/(a+b)/u))
register('isothermal_compressibility','fluid with positive isothermal bulk modulus','pressure:isothermal bulk modulus','compressibility:isothermal compressibility','κT=1/KT',lambda k:1/k)
register('thermal_expansion_volume','isotropic material with small constant volumetric thermal expansion coefficient','volume:initial volume;expansion:volumetric expansion coefficient;tempdiff?:temperature change','volume?:volume change','ΔV=βV0ΔT',lambda v,b,t:b*v*t,lambda v,b,t:abs(b*t)<.02)
register('thermally_restrained_axial_stress','small strain linear elastic rod fully restrained axially under uniform temperature change','pressure:young modulus;expansion:linear expansion coefficient;tempdiff?:temperature change','pressure?:axial thermal stress with tension positive','σ=-EαΔT',lambda e,a,t:-e*a*t,lambda e,a,t:abs(a*t)<.02)
register('compression_ratio_otto','air standard ideal otto cycle with constant specific heats','scalar:compression ratio;scalar:ratio of specific heats','scalar%:ideal thermal efficiency','η=1-r^(1-γ)',lambda r,g:1-r**(1-g),lambda r,g:r>1 and 1<g<=2)
register('brayton_ideal_efficiency','air standard ideal brayton cycle with constant specific heats and isentropic compressor and turbine','scalar:compressor pressure ratio;scalar:ratio of specific heats','scalar%:ideal thermal efficiency','η=1-rp^(-(γ-1)/γ)',lambda p,g:1-p**(-(g-1)/g),lambda p,g:p>1 and 1<g<=2)
register('diesel_ideal_efficiency','air standard ideal diesel cycle with constant specific heats','scalar:compression ratio;scalar:cutoff ratio;scalar:ratio of specific heats','scalar%:ideal thermal efficiency','η=1-(rc^γ-1)/(γ(rc-1)r^(γ-1))',lambda r,c,g:1-(c**g-1)/(g*(c-1)*r**(g-1)),lambda r,c,g:1<c<r and 1<g<=2)
register('inductive_reactance','ideal inductor under sinusoidal steady state excitation','inductance:inductance;freq:frequency','resistance:inductive reactance','XL=2πfL',lambda l,f:2*pi*f*l)
register('capacitive_reactance','ideal capacitor under sinusoidal steady state excitation','capacitance:capacitance;freq:frequency','resistance:capacitive reactance magnitude','XC=1/(2πfC)',lambda c,f:1/(2*pi*f*c))
register('series_rl_phase','series ideal resistor and inductor circuit under sinusoidal steady state','resistance:resistance;resistance:inductive reactance','angle:impedance phase angle','φ=atan(XL/R)',lambda r,x:atan(x/r))
register('series_rc_phase','series ideal resistor and capacitor circuit under sinusoidal steady state','resistance:resistance;resistance:capacitive reactance magnitude','angle?:impedance phase angle','φ=-atan(XC/R)',lambda r,x:-atan(x/r))
register('series_rlc_power_factor','series ideal rlc circuit at one sinusoidal frequency','resistance:resistance;resistance~:inductive reactance;resistance~:capacitive reactance magnitude','scalar%:power factor','cosφ=R/√(R²+(XL-XC)²)',lambda r,l,c:r/hypot(r,l-c))
register('series_rlc_current_rms','series ideal rlc circuit under specified rms voltage','voltage:source rms voltage;resistance:resistance;resistance~:inductive reactance;resistance~:capacitive reactance magnitude','current:rms circuit current','Irms=V/√(R²+(XL-XC)²)',lambda v,r,l,c:v/hypot(r,l-c))
register('series_rlc_resonance_q','series series-resonant ideal rlc network with nonzero resistance','resistance:series resistance;inductance:inductance;capacitance:capacitance','scalar:resonance quality factor','Q=√(L/C)/R',lambda r,l,c:sqrt(l/c)/r)
register('series_rlc_bandwidth','series ideal rlc network with known resistance and inductance','resistance:resistance;inductance:inductance','freq:half power bandwidth','Δf=R/(2πL)',lambda r,l:r/(2*pi*l))
register('ac_real_power','single phase sinusoidal circuit with specified rms voltage current and displacement power factor','voltage:voltage rms;current:current rms;scalar%:displacement power factor','power~:average real power','P=Vrms Irms pf',lambda v,i,p:v*i*p)
register('ac_apparent_power','single phase alternating current circuit with specified rms values','voltage:voltage rms;current:current rms','powerApparent:apparent power','S=Vrms Irms',lambda v,i:v*i)
register('ac_reactive_power','single phase sinusoidal circuit with signed current lag angle','voltage:voltage rms;current:current rms;angle?:current lag angle','powerReactive?:signed reactive power','Q=Vrms Irms sinφ',lambda v,i,a:v*i*sin(a),lambda v,i,a:abs(a)<=pi/2)
register('three_phase_balanced_power','balanced three phase sinusoidal load with specified line rms quantities','voltage:line voltage rms;current:line current rms;scalar%:power factor','power~:total real power','P=√3 Vline Iline pf',lambda v,i,p:sqrt(3)*v*i*p)
register('three_phase_star_voltage','balanced three phase star connected sinusoidal load','voltage:line to line voltage rms','voltage:phase voltage rms','Vph=Vline/√3',lambda v:v/sqrt(3))
register('three_phase_delta_current','balanced three phase delta connected sinusoidal load','current:branch current rms','current:line current rms','Iline=√3 Iph',lambda i:sqrt(3)*i)
register('power_factor_from_power','single phase sinusoidal load with positive active and apparent powers','power~:real power;powerApparent:apparent power','scalar%:power factor','pf=P/S',lambda p,s:p/s,lambda p,s:p<=s)
register('parallel_rl_impedance','ideal parallel resistor and inductor under sinusoidal steady state','resistance:resistance;resistance:inductive reactance','resistance:impedance magnitude','Z=R XL/√(R²+XL²)',lambda r,x:r*x/hypot(r,x))
register('parallel_rc_impedance','ideal parallel resistor and capacitor under sinusoidal steady state','resistance:resistance;resistance:capacitive reactance magnitude','resistance:impedance magnitude','Z=R XC/√(R²+XC²)',lambda r,x:r*x/hypot(r,x))
register('parallel_rlc_admittance','ideal parallel rlc network at a specified sinusoidal frequency','conductance:resistive conductance;conductance~:capacitive susceptance;conductance~:inductive susceptance magnitude','conductance:admittance magnitude','Y=√(G²+(BC-BL)²)',lambda g,c,l:hypot(g,c-l))
register('dc_current_divider','two ideal parallel resistive branches with specified total dc current','current?:total current;resistance:first branch resistance;resistance:second branch resistance','current?:first branch current','I1=I Rt2/(R1+R2)',lambda i,a,b:i*b/(a+b))
register('dc_internal_terminal_voltage','real dc voltage source with known internal resistance and discharging current','voltage:open circuit voltage;resistance:internal resistance;current~:delivered current','voltage~:terminal voltage','V=E-Ir',lambda e,r,i:e-i*r,lambda e,r,i:e>=i*r)
register('internal_loss_power','linear source with internal resistance and specified current magnitude','resistance:internal resistance;current~:current magnitude','power~:internal resistive loss','P=I²r',lambda r,i:r*i*i)
register('wheatstone_bridge_ratio','ideal balanced wheatstone bridge with three known positive arms','resistance:upper left resistance;resistance:lower left resistance;resistance:upper right resistance','resistance:lower right resistance','Rul/Rll=Rur/Rlr',lambda a,b,c:b*c/a)
register('capacitor_parallel_energy','two linear capacitors connected in parallel at specified voltage','capacitance:first capacitance;capacitance:second capacitance;voltage~:common voltage magnitude','energy~:total stored energy','E=(C1+C2)V²/2',lambda a,b,v:(a+b)*v*v/2)
register('capacitor_series_total_voltage','two ideal series capacitors carrying equal magnitude charge','capacitance:first capacitance;capacitance:second capacitance;charge~:charge magnitude','voltage~:total voltage magnitude','V=Q(1/C1+1/C2)',lambda a,b,q:q*(1/a+1/b))
register('equalization_capacitors','two linear capacitors initially at signed voltages then connected with like terminal orientation and no external charge exchange','capacitance:first capacitance;voltage?:first initial voltage;capacitance:second capacitance;voltage?:second initial voltage','voltage?:common final voltage','Vf=(C1V1+C2V2)/(C1+C2)',lambda a,v,b,w:(a*v+b*w)/(a+b))
register('equalization_energy_loss','two initially charged capacitors connected in same orientation with no external energy input','capacitance:first capacitance;voltage?:first initial voltage;capacitance:second capacitance;voltage?:second initial voltage','energy~:energy dissipated during equilibration','ΔE=1/2(C1C2/(C1+C2))(V1-V2)²',lambda a,v,b,w:.5*a*b/(a+b)*(v-w)**2)
register('rc_step_current','initially uncharged series ideal rc circuit under constant dc voltage','voltage?:source voltage;resistance:resistance;capacitance:capacitance;time~:elapsed time','current?:transient current','I=(V/R)e^(-t/RC)',lambda v,r,c,t:v/r*exp(-t/(r*c)))
register('rc_energy_remaining','source free ideal rc circuit with initial capacitor voltage magnitude','voltage~:initial capacitor voltage;resistance:resistance;capacitance:capacitance;time~:elapsed time','energy~:remaining electrostatic energy','E=CV0²e^(-2t/RC)/2',lambda v,r,c,t:c*v*v*exp(-2*t/(r*c))/2)
register('rl_step_voltage','initially unenergized series ideal rl circuit driven by constant dc source','voltage?:source voltage;resistance:resistance;inductance:inductance;time~:elapsed time','voltage?:inductor voltage','VL=V exp(-tR/L)',lambda v,r,l,t:v*exp(-t*r/l))
register('mutual_inductance_coupled','two linear magnetically coupled inductors with given coupling coefficient','inductance:first inductance;inductance:second inductance;scalar%:coupling coefficient','inductance~:mutual inductance magnitude','M=k√(L1L2)',lambda a,b,k:k*sqrt(a*b))
register('coupled_series_aiding','two linear mutually coupled inductors connected series aiding','inductance:first inductance;inductance:second inductance;inductance~:mutual inductance magnitude','inductance:equivalent inductance','L=L1+L2+2M',lambda a,b,m:a+b+2*m,lambda a,b,m:m*m<=a*b)
register('coupled_series_opposing','two linear mutually coupled inductors connected series opposing','inductance:first inductance;inductance:second inductance;inductance~:mutual inductance magnitude','inductance~:equivalent inductance','L=L1+L2-2M',lambda a,b,m:a+b-2*m,lambda a,b,m:m*m<=a*b)
register('magnetic_reluctance_linear','uniform linear magnetic circuit with negligible leakage','length:path length;permeability:material permeability;area:cross sectional area','magneticReluctance:magnetic reluctance','Rmag=l/(μA)',lambda l,m,a:l/(m*a))
register('magnetic_flux_circuit','ideal linear magnetic circuit with known reluctance and ampere turn winding','scalar#:coil turns;current?:coil current;magneticReluctance:magnetic reluctance','flux?:magnetic flux','Φ=NI/Rmag',lambda n,i,r:n*i/r)
register('magnetic_energy_density','linear isotropic magnetic medium at specified magnetic flux density','bfield~:flux density magnitude;permeability:permeability','energyDensity~:magnetic energy density','u=B²/(2μ)',lambda b,m:b*b/(2*m))
register('electric_energy_density','linear isotropic dielectric in specified uniform electrostatic field','permittivity:permittivity;efield~:electric field magnitude','energyDensity~:electric energy density','u=εE²/2',lambda e,f:.5*e*f*f)
register('dielectric_displacement','linear isotropic dielectric with known permittivity and electric field magnitude','permittivity:permittivity;efield~:electric field magnitude','electricDisplacement~:electric displacement magnitude','D=εE',lambda e,f:e*f)
register('parallel_plate_field_uniform','ideal parallel plates with known voltage drop and negligible edge effects','voltage~:voltage difference magnitude;length:plate separation','efield~:electric field magnitude','E=V/d',lambda v,d:v/d)
register('current_density_wire','uniform conducting cross section with specified current magnitude','current~:current magnitude;area:cross sectional area','currentDensity~:uniform current density','J=I/A',lambda i,a:i/a)
register('ohmic_current_density','homogeneous linear ohmic conductor in uniform electric field','conductivity:electrical conductivity;efield?:signed electric field','currentDensity?:signed current density','J=σE',lambda s,e:s*e)
register('electric_drift_speed','single mobile carrier type with known charge number density and uniform current density','currentDensity~:current density magnitude;numberDensity:carrier number density;charge:charge magnitude per carrier','speed~:drift speed','v=J/(nq)',lambda j,n,q:j/(n*q))
register('mobility_drift','charge carrier with linear low field mobility','mobility:mobility;efield~:electric field magnitude','speed~:drift speed magnitude','vd=μE',lambda m,e:m*e)
register('hall_voltage_single_carrier','simple rectangular conductor in perpendicular magnetic field with one charge carrier species','current?:longitudinal current;bfield?:perpendicular magnetic flux density;numberDensity:carrier number density;charge?:signed carrier charge;length:conductor thickness','voltage?:signed hall voltage','VH=IB/(nqt)',lambda i,b,n,q,t:i*b/(n*q*t),lambda i,b,n,q,t:q!=0)
register('electric_dipole_torque','ideal fixed electric dipole in spatially uniform static electric field','electricDipole:dipole moment magnitude;efield~:electric field magnitude;angle~:angle between moment and field','torque~:torque magnitude','τ=pE sinθ',lambda p,e,a:p*e*sin(a),lambda p,e,a:a<=pi)
register('electric_dipole_energy','ideal fixed electric dipole with zero potential energy at perpendicular orientation','electricDipole:dipole moment magnitude;efield~:electric field magnitude;angle~:angle between moment and field','energy?:potential energy','U=-pE cosθ',lambda p,e,a:-p*e*cos(a),lambda p,e,a:a<=pi)
register('magnetic_dipole_energy','ideal fixed magnetic dipole with zero potential energy at perpendicular orientation','magneticMoment:magnetic moment magnitude;bfield~:magnetic flux density;angle~:angle between moment and field','energy?:potential energy','U=-mB cosθ',lambda m,b,a:-m*b*cos(a),lambda m,b,a:a<=pi)
register('standing_string_mode','ideal string fixed at both ends with specified wave speed and integer harmonic order','speed:transverse wave speed;length:string length;scalar#:harmonic order','freq:mode frequency','f=n v/(2L)',lambda v,l,n:n*v/(2*l),lambda v,l,n:n>=1)
register('string_linear_mass_density','uniform ideal string with known tension and transverse wave speed','force:tension;speed:transverse wave speed','linearMassDensity:linear mass density','μ=T/v²',lambda t,v:t/(v*v))
register('wave_angular_frequency','sinusoidal oscillation with specified ordinary frequency','freq:frequency','angularspeed:angular frequency','ω=2πf',lambda f:2*pi*f)
register('wave_wavenumber','single monochromatic sinusoidal wave in a homogeneous medium','length:wavelength','perLength:angular wavenumber','k=2π/λ',lambda l:2*pi/l)
register('group_velocity_linear_dispersion','wave packet on a locally linear dispersion branch with measured angular frequency and wavenumber differences','angularspeed?:angular frequency difference;perLength?:angular wavenumber difference','speed?:group velocity','vg=Δω/Δk',lambda w,k:w/k,lambda w,k:k!=0)
register('phase_difference_path','two coherent waves of equal wavelength with initially equal phase','length?:path length difference;length:wavelength','angle?:unwrapped phase difference','Δφ=2πΔx/λ',lambda x,l:2*pi*x/l)
register('power_wave_string','small sinusoidal travelling transverse wave on ideal taut string','linearDensity:linear mass density;angularspeed:angular frequency;length~:displacement amplitude;speed:wave speed','power~:average transmitted power','P=μω²A²v/2',lambda m,w,a,v:m*w*w*a*a*v/2)
register('acoustic_intensity_plane','small amplitude progressive plane sound wave in uniform nondissipative fluid','pressure~:rms acoustic pressure;density:fluid density;speed:sound speed','intensity~:average sound intensity','I=p_rms²/(ρc)',lambda p,r,s:p*p/(r*s))
register('acoustic_pressure_level','sound pressure level referenced to the stated rms pressure','pressure:rms acoustic pressure;pressure:reference acoustic pressure','soundLevel?:sound pressure level','Lp=20 log10(p/pref)',lambda p,q:20*log10(p/q))
register('acoustic_intensity_level','sound intensity level referenced to stated intensity standard','intensity:acoustic intensity;intensity:reference intensity','soundLevel?:sound intensity level','LI=10 log10(I/Iref)',lambda i,r:10*log10(i/r))
register('sound_level_incoherent_sum','two independent incoherent sounds expressed using the same intensity reference','soundLevel?:first sound level;soundLevel?:second sound level','soundLevel?:combined sound intensity level','L=10 log10(10^(L1/10)+10^(L2/10))',lambda a,b:10*log10(10**(a/10)+10**(b/10)),lambda a,b:abs(a)<300 and abs(b)<300)
register('normal_acoustic_reflection','normal acoustic incidence between two lossless fluids with known positive characteristic impedances','scalar:first medium acoustic impedance in common units;scalar:second medium acoustic impedance in common units','scalar%:intensity reflection coefficient','R=((Z2-Z1)/(Z1+Z2))²',lambda a,b:((b-a)/(a+b))**2)
register('sound_echo_distance','sound pulse reflected by a stationary surface with specified round trip travel time','speed:sound speed;time~:round trip time','length~:distance to reflecting surface','d=ct/2',lambda c,t:c*t/2)
register('doppler_approaching_both','sound wave in stationary medium with source and receiver moving toward one another subsonically','freq:emitted frequency;speed:sound speed;speed~:source approach speed;speed~:receiver approach speed','freq:received frequency',"f'=f(c+vo)/(c-vs)",lambda f,c,s,o:f*(c+o)/(c-s),lambda f,c,s,o:s<c and o<c)
register('doppler_separating_both','sound wave in stationary medium with source and receiver moving away from each other subsonically','freq:emitted frequency;speed:sound speed;speed~:source recession speed;speed~:receiver recession speed','freq:received frequency',"f'=f(c-vo)/(c+vs)",lambda f,c,s,o:f*(c-o)/(c+s),lambda f,c,s,o:s<c and o<c)
register('transmission_line_wave_velocity','lossless transmission line with specified per length inductance and capacitance in SI','scalar:inductance per meter in henries;scalar:capacitance per meter in farads','speed:wave propagation speed',"v=1/√(L'C')",lambda l,c:1/sqrt(l*c),lambda l,c:1/sqrt(l*c)<=C)
register('transmission_line_characteristic_impedance','lossless transmission line with specified per length inductance and capacitance in SI','scalar:inductance per meter in henries;scalar:capacitance per meter in farads','resistance:characteristic impedance',"Z0=√(L'/C')",lambda l,c:sqrt(l/c))
register('transmission_line_load_reflect','lossless line terminated by real positive resistance','resistance:characteristic impedance;resistance:load resistance','scalar?:voltage reflection coefficient','Γ=(RL-Z0)/(RL+Z0)',lambda z,r:(r-z)/(r+z))
register('waveguide_standing_ratio','lossless transmission line with reflected wave magnitude smaller than incident wave','scalar%:voltage reflection coefficient magnitude','scalar:voltage standing wave ratio','VSWR=(1+|Γ|)/(1-|Γ|)',lambda g:(1+g)/(1-g),lambda g:g<1)
register('paraxial_mirror_focal_length','spherical mirror in paraxial ray approximation','length?:signed radius of curvature','length?:signed focal length','f=R/2',lambda r:r/2)
register('thin_lens_optical_power','ideal thin lens in air with signed focal length','length?:signed focal length','perLength?:optical power in diopters','P=1/f',lambda f:1/f,lambda f:f!=0)
register('thin_lensmaker_symmetric','thin spherical symmetric biconvex lens in air in paraxial approximation','scalar:refractive index;length:surface curvature radius magnitude','length:effective focal length','f=R/[2(n-1)]',lambda n,r:r/(2*(n-1)),lambda n,r:n>1)
register('thin_lenses_contact','two thin lenses in contact in air under paraxial approximation','perLength?:first signed optical power;perLength?:second signed optical power','perLength?:combined signed optical power','P=P1+P2',lambda a,b:a+b)
register('separated_thin_lenses_power','two thin lenses separated in air at paraxial ray angles','perLength?:first signed optical power;perLength?:second signed optical power;length~:lens separation','perLength?:equivalent signed optical power','P=P1+P2-dP1P2',lambda a,b,d:a+b-d*a*b)
register('telescope_angular_magnification','ideal afocal keplerian telescope under normal adjustment','length:objective focal length;length:eyepiece focal length','scalar:angular magnification magnitude','M=fo/fe',lambda a,b:a/b)
register('microscope_objective_magnification','paraxial optical objective forming a real inverted intermediate image','length:object distance magnitude;length:image distance magnitude','scalar?:signed lateral magnification','m=-di/do',lambda a,b:-b/a)
register('prism_thin_deflection','thin optical prism in air under small angle approximation','scalar:glass refractive index;angle~:prism apex angle','angle~:approximate deviation angle','δ=(n-1)A',lambda n,a:(n-1)*a,lambda n,a:n>=1 and a<=.1)
register('prism_minimum_deviation','transparent prism in air observed at symmetric minimum deviation','scalar:refractive index;angle:prism apex angle','angle~:minimum deviation angle','δm=2asin[n sin(A/2)]-A',lambda n,a:2*asin(n*sin(a/2))-a,lambda n,a:n>=1 and a<pi and n*sin(a/2)<=1)
register('fiber_numerical_aperture','ideal step index fiber in air with distinct core and cladding indices','scalar:core refractive index;scalar:cladding refractive index','scalar:intrinsic numerical aperture','NA=√(ncore²-nclad²)',lambda a,b:sqrt(a*a-b*b),lambda a,b:a>b>=1)
register('fiber_v_number','ideal step index fiber with known core radius and numerical aperture','length:core radius;scalar:numerical aperture;length:vacuum wavelength','scalar:normalized frequency|v number','V=2πa NA/λ0',lambda a,n,l:2*pi*a*n/l)
register('converging_focal_ratio','ideal diffraction limited lens with known entrance aperture diameter','length:focal length;length:aperture diameter','scalar:f number','N=f/D',lambda f,d:f/d)
register('airy_disk_detector_radius','diffraction limited circular aperture forming a paraxial image in air','length:vacuum wavelength;scalar:f number','length:airy disk first dark ring radius','r=1.22λN',lambda l,n:1.22*l*n)
register('optical_resolution_grating','ideal uniformly illuminated diffraction grating with specified diffraction order','scalar#:diffraction order;scalar#:illuminated line count','scalar:resolving power','R=mN',lambda m,n:m*n,lambda m,n:m>=1 and n>=1)
register('fabry_perot_fsr','lossless plane parallel optical cavity with nondispersive intracavity medium','length:mirror separation;scalar:intracavity refractive index','freq:free spectral range','FSR=c/(2nL)',lambda l,n:C/(2*n*l))
register('optical_path_length','homogeneous nondispersive optical segment','scalar:refractive index;length:geometric path length','length:optical path length','OPL=nL',lambda n,l:n*l)
register('photometry_point_illuminance','point light source with specified luminous intensity normal to receiving plane','scalar:luminous intensity in candela;length:source distance;angle~:angle between ray and receiving normal','illuminance~:illuminance','Ev=Iv cosθ/r²',lambda i,r,a:i*cos(a)/(r*r),lambda i,r,a:a<=pi/2)
register('escape_speed_newtonian','spherical body in weak newtonian gravitational field','mass:body mass;length:distance from center','speed:escape speed','v=√(2GM/r)',lambda m,r:sqrt(2*G*m/r),lambda m,r:G*m/(r*C*C)<1e-4)
register('kepler_period_elliptical','negligible satellite mass in bound newtonian elliptical orbit','mass:central mass;length:semimajor axis','time:orbital period','T=2π√(a³/GM)',lambda m,a:2*pi*sqrt(a**3/(G*m)),lambda m,a:G*m/(a*C*C)<1e-4)
register('elliptical_orbit_vis_viva','negligible satellite mass in bound newtonian elliptical orbit at specified radius','mass:central mass;length:semimajor axis;length:instantaneous radius','speed:orbital speed','v=√[GM(2/r-1/a)]',lambda m,a,r:sqrt(G*m*(2/r-1/a)),lambda m,a,r:r<2*a and G*m/(r*C*C)<1e-4)
register('elliptical_orbit_apsides','bound ellipse with known semimajor axis and eccentricity','length:semimajor axis;scalar%:eccentricity','length:periapsis distance','rp=a(1-e)',lambda a,e:a*(1-e),lambda a,e:e<1)
register('orbital_specific_angular_momentum','bound newtonian ellipse with known gravitational parameter semimajor axis and eccentricity','surfaceGravityParameter:gravitational parameter;length:semimajor axis;scalar%:eccentricity','velocityPotential:specific angular momentum magnitude','h=√[μa(1-e²)]',lambda m,a,e:sqrt(m*a*(1-e*e)),lambda m,a,e:e<1)
register('weak_field_grav_redshift','stationary receiver at infinity and emitter on spherical nonrotating weak field surface','mass:central mass;length:emission radius','scalar~:gravitational redshift','z=(1-2GM/(rc²))^(-1/2)-1',lambda m,r:expm1(-.5*log1p(-2*G*m/(r*C*C))),lambda m,r:2*G*m/(r*C*C)<.01)
register('astronomical_hubble_local','nearby comoving object in the linear low redshift hubble approximation','hubbleRate:hubble parameter;length:proper distance','speed:recession speed','v=H0d',lambda h,d:h*d,lambda h,d:h*d/C<.03)
register('cosmological_redshift_wavelength','light received after cosmological expansion with nonnegative redshift','length:rest wavelength;scalar~:redshift','length:observed wavelength','λobs=(1+z)λrest',lambda l,z:l*(1+z))
register('astronomical_redshift_ratio','spectral feature measured at observed and rest wavelengths','length:observed wavelength;length:rest wavelength','scalar?:redshift','z=λobs/λrest-1',lambda a,b:a/b-1)
register('luminosity_ratio_from_magnitude','two astronomical sources with bolometric absolute magnitude difference','scalar?:first minus second absolute magnitude','scalar:luminosity ratio first to second','L1/L2=10^(-0.4ΔM)',lambda d:10**(-.4*d),lambda d:abs(d)<100)
register('stellar_brightness_total_flux','two unresolved astronomical sources with bolometric apparent magnitudes measured in the same band','scalar?:first apparent magnitude;scalar?:second apparent magnitude','scalar?:combined apparent magnitude','m=-2.5 log10(10^(-0.4m1)+10^(-0.4m2))',lambda a,b:-2.5*log10(10**(-.4*a)+10**(-.4*b)),lambda a,b:abs(a)<100 and abs(b)<100)
register('blackbody_planck_frequency_peak','blackbody thermal spectrum using spectral radiance per frequency interval','temp:absolute temperature','freq:peak spectral frequency','νmax=2.82143937 kBT/h',lambda t:2.8214393721220787*K*t/H)
register('blackbody_radiation_energy_density','equilibrium electromagnetic blackbody radiation inside a cavity','temp:absolute temperature','energyDensity:radiation energy density','u=4σT⁴/c',lambda t:4*SIGMA*t**4/C)
register('photon_number_from_beam','monochromatic light beam with uniform power and photon frequency','power~:radiated power;freq:photon frequency','rate~:photon arrival rate','Ndot=P/(hν)',lambda p,f:p/(H*f))
register('compton_scattered_wavelength','single photon compton scattering from a free electron initially at rest','length:incident wavelength;angle~:photon scattering angle','length:scattered wavelength',"λ'=λ+h/(mec)(1-cosθ)",lambda l,a:l+H/(9.1093837139e-31*C)*(1-cos(a)),lambda l,a:a<=pi)
register('hydrogen_bohr_level','ideal nonrelativistic hydrogen atom in bohr energy model neglecting reduced mass correction','scalar#:principal quantum number','energy?:bound state energy','En=-13.605693 eV/n²',lambda n:-13.605693122994*E/(n*n),lambda n:n>=1)
register('hydrogen_bohr_transition','ideal nonrelativistic hydrogen atom in bohr energy model undergoing downward bound transition','scalar#:initial principal quantum number;scalar#:final principal quantum number','energy:emitted photon energy','Eg=13.605693eV(1/nf²-1/ni²)',lambda a,b:13.605693122994*E*(1/(b*b)-1/(a*a)),lambda a,b:a>b>=1)
register('quantum_harmonic_energy','one dimensional quantum harmonic oscillator at specified nonnegative quantum number','angularspeed:angular frequency;scalar#:quantum number','energy:energy eigenvalue','En=ℏω(n+1/2)',lambda w,n:HB*w*(n+.5))
register('quantum_harmonic_level_spacing','one dimensional quantum harmonic oscillator with fixed angular frequency','angularspeed:angular frequency','energy:adjacent level separation','ΔE=ℏω',lambda w:HB*w)
register('heisenberg_minimum_momentum_uncertainty','one dimensional quantum state with specified rms position uncertainty','length:position standard deviation','momentum:lower bound on momentum standard deviation','Δp≥ℏ/(2Δx)',lambda x:HB/(2*x))
register('relativistic_momentum','free special relativistic massive particle in inertial frame','mass:rest mass;speed~:speed','momentum~:relativistic momentum magnitude','p=mv/√(1-v²/c²)',lambda m,v:m*v/sqrt(1-(v/C)**2),lambda m,v:v<C)
register('relativistic_rest_energy','single massive particle with specified invariant mass','mass:rest mass','energy:rest energy','E0=mc²',lambda m:m*C*C)
register('relativistic_length_contraction','inertial body moving parallel to its proper length','length:proper length;speed~:relative speed','length:observed length','L=L0√(1-v²/c²)',lambda l,v:l*sqrt(1-(v/C)**2),lambda l,v:v<C)
register('relativistic_velocity_collinear','two successive collinear signed inertial velocity transformations','speed?:first signed velocity;speed?:second signed velocity','speed?:resulting signed velocity','u=(u1+u2)/(1+u1u2/c²)',lambda a,b:(a+b)/(1+a*b/(C*C)),lambda a,b:abs(a)<C and abs(b)<C)
register('relativistic_doppler_longitudinal','light source moving away radially from inertial observer in vacuum','freq:source rest frequency;speed~:radial recession speed','freq:observed frequency','f=f0√[(1-β)/(1+β)]',lambda f,v:f*sqrt((1-v/C)/(1+v/C)),lambda f,v:v<C)
register('composition_mass_fraction','binary homogeneous mixture with known component masses','mass~:first component mass;mass~:second component mass','scalar%:first component mass fraction','w1=m1/(m1+m2)',lambda a,b:a/(a+b),lambda a,b:a+b>0)
register('composition_molality','solution with specified solute amount and solvent mass','amount~:solute amount;mass:solvent mass','molality~:solute molality','b=nsolute/msolvent',lambda n,m:n/m)
register('composition_mass_concentration','homogeneous solution with known dissolved solute mass and total solution volume','mass~:solute mass;volume:solution volume','massConcentration~:mass concentration','Cmass=m/V',lambda m,v:m/v)
register('molarity_from_mass_fraction','homogeneous solution with known solute mass fraction and solution density','scalar%:solute mass fraction;density:solution density;molarmass:solute molar mass','molar~:solute molar concentration','c=wρ/M',lambda w,r,m:w*r/m)
register('molality_from_mass_fraction','binary solution with specified solute mass fraction and solute molar mass','scalar%:solute mass fraction;molarmass:solute molar mass','molality~:solute molality','b=w/[M(1-w)]',lambda w,m:w/(m*(1-w)),lambda w,m:w<1)
register('ideal_gas_number_density','dilute equilibrated ideal gas with specified pressure and absolute temperature','pressure:pressure;temp:absolute temperature','numberDensity:particle number density','N/V=p/(kBT)',lambda p,t:p/(K*t))
register('van_der_waals_compressibility','single phase compressibility relation with measured molar volume temperature and pressure','pressure:pressure;molarVolume:molar volume;temp:absolute temperature','scalar:compressibility factor','Z=pVm/(RT)',lambda p,v,t:p*v/(RG*t))
register('two_state_equilibrium_vanthoff','reaction with temperature independent standard molar enthalpy in an ideal equilibrium model','scalar:initial equilibrium constant;temp:initial temperature;temp:final temperature;molarenergy?:standard reaction enthalpy','scalar:final equilibrium constant','K2=K1 exp(-ΔH/R(1/T2-1/T1))',lambda k,a,b,h:k*exp(-h/RG*(1/b-1/a)))
register('reaction_delta_cp_enthalpy','reaction with constant molar heat capacity change and reference enthalpy','molarenergy?:reference standard molar enthalpy;molarEntropy?:molar heat capacity change;temp:reference temperature;temp:final temperature','molarenergy?:standard molar enthalpy at final temperature','ΔH2=ΔH1+ΔCp(T2-T1)',lambda h,c,t,u:h+c*(u-t))
register('chemical_activity_idealized','dilute solution modeled with specified concentration activity coefficient and standard concentration','molar~:species concentration;scalar:activity coefficient;molar:standard concentration','scalar~:dimensionless activity','a=γc/c°',lambda c,g,s:g*c/s)
register('chemical_potential_activity','single component at fixed absolute temperature with specified positive dimensionless activity','molarenergy?:standard chemical potential;temp:absolute temperature;scalar:activity','molarenergy?:chemical potential','μ=μ°+RT ln a',lambda a,t,b:a+RG*t*log(b))
register('nernst_abstract_cell','reversible ideal electrochemical cell with dimensionless reaction quotient','voltage?:standard cell potential;temp:absolute temperature;scalar#:electron count;scalar:reaction quotient','voltage?:reversible cell potential','E=E°-(RT/nF)ln Q',lambda e,t,n,q:e-RG*t*log(q)/(n*F),lambda e,t,n,q:n>0)
register('standard_cell_k','reversible ideal electrochemical cell at fixed temperature with standard cell potential','voltage?:standard cell potential;temp:absolute temperature;scalar#:electron count','scalar:dimensionless equilibrium constant','K=exp(nFE°/RT)',lambda e,t,n:exp(n*F*e/(RG*t)),lambda e,t,n:n>0 and abs(n*F*e/(RG*t))<200)
register('binding_two_state_kd','single reversible association at equilibrium with observed free partner concentration and occupied fraction','molar:free partner concentration;scalar%:occupancy fraction','molar:dissociation constant','Kd=L(1-θ)/θ',lambda l,p:l*(1-p)/p,lambda l,p:0<p<1)
register('abstract_partition_mass_balance','nonreacting solute partitions between two immiscible phases with fixed positive distribution ratio','amount~:total solute amount;volume:first phase volume;volume:second phase volume;scalar:second to first concentration ratio','amount~:amount in second phase','n2=nt KD V2/(V1+KD V2)',lambda n,a,b,k:n*k*b/(a+k*b))
register('gibbs_phase_rule','nonreacting pure thermodynamic system in phase equilibrium with specified independent components and phases','scalar#:component count;scalar#:phase count','scalar#:degrees of freedom','F=C-P+2',lambda c,p:c-p+2,lambda c,p:c>=1 and p>=1 and p<=c+2)
register('thermo_mixture_ideal_entropy','binary ideal mixture of distinct components with specified mole amounts','amount:first component amount;amount:second component amount','entropy:entropy of ideal mixing','ΔS=-R[n1 ln x1+n2 ln x2]',lambda a,b:-RG*(a*log(a/(a+b))+b*log(b/(a+b))))
register('spectroscopy_transmittance_absorbance','optical absorption measurement with transmitted and incident radiant powers in same band','power:transmitted radiant power;power:incident radiant power','scalar~:absorbance','A=-log10(Pt/P0)',lambda t,i:-log10(t/i),lambda t,i:t<=i)
register('spectroscopy_absorbance_transmittance','optical absorption measurement with known decadic absorbance','scalar~:absorbance','scalar%:transmittance','T=10^(-A)',lambda a:10**(-a))
register('radiometry_integrating_dose','constant uniform irradiance during a specified exposure interval','intensity~:irradiance;time~:duration','irradianceDose~:radiant exposure','H=Et',lambda e,t:e*t)
register('fick_steady_flux','one dimensional steady dilute species diffusion in constant diffusivity medium','kinematicRate:diffusivity;molar?:signed concentration difference;length:layer thickness','molarFlux?:signed molar flux opposite increasing concentration','J=-DΔc/L',lambda d,c,l:-d*c/l)
register('mass_transfer_steady_flux','single phase dilute mass transfer film with coefficient expressed in meters per second','speed:mass transfer coefficient;molar?:driving concentration difference','molarFlux?:signed molar flux','J=kΔc',lambda k,d:k*d)
register('first_order_efolding_time','abstract homogeneous first order exponential relaxation law','rate:positive relaxation rate constant','time:e folding time constant','τ=1/k',lambda k:1/k)
register('first_order_fraction_elapsed_time','abstract exponential first order relaxation with remaining fraction measurement','rate:decay rate constant;scalar%:remaining fraction','time~:elapsed time','t=-ln(f)/k',lambda k,f:-log(f)/k,lambda k,f:0<f<=1)
register('catalyst_turnover_number_observed','abstract catalytic capacity measurement from completed events and site amount','amount~:total product amount;amount:active site amount','scalar~:turnover number','TON=nproduct/nsite',lambda p,s:p/s)
register('catalyst_turnover_frequency_observed','abstract catalytic rate measurement at known active site amount','molflow~:product formation rate;amount:active site amount','rate~:turnover frequency','TOF=dnproduct/dt / nsite',lambda v,n:v/n)
register('calibration_affine_readout','linear measurement calibration with known signed intercept and scale factor','scalar?:raw observation;scalar?:scale factor;scalar?:signed intercept','scalar?:calibrated value','y=ax+b',lambda x,a,b:a*x+b)
register('uncorrelated_sum_uncertainty','two independent measurements with equal output units and known standard uncertainties','scalar~:first standard uncertainty;scalar~:second standard uncertainty','scalar~:standard uncertainty of sum','u=√(u1²+u2²)',lambda a,b:hypot(a,b))
register('correlated_difference_uncertainty','difference of measurements with known standard uncertainties and correlation coefficient','scalar~:first standard uncertainty;scalar~:second standard uncertainty;scalar?:correlation coefficient','scalar~:standard uncertainty of difference','u=√(u1²+u2²-2ρu1u2)',lambda a,b,r:sqrt(a*a+b*b-2*r*a*b),lambda a,b,r:abs(r)<=1)
register('uncertainty_product_relative','first order relative uncertainty of product of independent nonzero observations','scalar~:first relative standard uncertainty;scalar~:second relative standard uncertainty','scalar~:relative standard uncertainty of product','ur=√(u1r²+u2r²)',lambda a,b:hypot(a,b),lambda a,b:max(a,b)<.2)
register('quantization_uniform_uncertainty','ideal uniform quantizer with known step width and uniformly distributed rounding error','scalar:quantization step','scalar:standard rounding uncertainty','u=Δ/√12',lambda d:d/sqrt(12))
register('expanded_uncertainty','measurement with standard uncertainty and specified positive coverage factor','scalar~:standard uncertainty;scalar:coverage factor','scalar~:expanded uncertainty','U=k u',lambda u,k:k*u)
register('inverse_variance_estimator','two independent unbiased observations with unequal positive known standard deviations','scalar?:first observed value;scalar:first standard deviation;scalar?:second observed value;scalar:second standard deviation','scalar?:inverse variance weighted mean','x=(x1/σ1²+x2/σ2²)/(1/σ1²+1/σ2²)',lambda x,a,y,b:(x/(a*a)+y/(b*b))/(1/(a*a)+1/(b*b)))
register('inverse_variance_standard_error','two independent unbiased observations combined by inverse variance weighting','scalar:first standard deviation;scalar:second standard deviation','scalar:standard deviation of combined estimate','σ=1/√(1/σ1²+1/σ2²)',lambda a,b:1/sqrt(1/(a*a)+1/(b*b)))

MODELS=tuple(MODELS)
