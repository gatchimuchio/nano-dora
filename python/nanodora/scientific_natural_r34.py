# SPDX-License-Identifier: Apache-2.0
"""R44: 独立科学領域の観測→型検査→計算→唯一候補支持。

This reader is deliberately independent of the decision core and historical
scientific dispatchers. A subject/domain, every named observation and requested
output must be consumed. No candidate-based selection of observations/laws,
item identifiers, external data, or gold labels. Unit scales are explicit.
"""
from dataclasses import dataclass
from math import (acos, asin, atan2, ceil, cos, erfc, exp, expm1, hypot, isfinite,
                  log, log1p, log10, pi, sin, sqrt, tan)
from math import comb
from decimal import Decimal, InvalidOperation
from functools import lru_cache
import re

G=6.67430e-11
C=299792458.0
K_B=1.380649e-23
R_G=8.31446261815324
H=6.62607015e-34
EPS_0=8.8541878188e-12
MU_0=1.25663706212e-6
SIGMA=5.670374419e-8
W_B=2.897771955e-3
AU=149597870700.0
PARSEC=648000/pi*AU
FARADAY=96485.33212331001

@dataclass(frozen=True)
class Dimension:
    si:str
    units:dict
    affine:dict

D={}
def dim(name,si,units=(),affine=()):
    d=dict(units);d[si]=1.0
    D[name]=Dimension(si,d,dict(affine))

dim('scalar','1',[('',1.0),('%',0.01),('percent',0.01)])
dim('mass','kg',[('g',1e-3),('mg',1e-6),('t',1000)])
dim('length','m',[('km',1e3),('cm',1e-2),('mm',1e-3),('um',1e-6),('μm',1e-6),('nm',1e-9),('pm',1e-12),('AU',AU),('au',AU),('pc',PARSEC),('kpc',1000*PARSEC)])
dim('area','m^2',[('m2',1),('cm^2',1e-4),('cm2',1e-4),('mm^2',1e-6),('mm2',1e-6),('km^2',1e6),('km2',1e6)])
dim('volume','m^3',[('m3',1),('L',1e-3),('l',1e-3),('mL',1e-6),('ml',1e-6),('cm^3',1e-6),('cm3',1e-6)])
dim('time','s',[('sec',1),('ms',1e-3),('us',1e-6),('μs',1e-6),('ns',1e-9),('min',60),('h',3600),('hr',3600),('day',86400),('d',86400),('yr',31557600)])
dim('speed','m/s',[('km/s',1e3),('km/h',1e3/3600),('cm/s',1e-2)])
dim('accel','m/s^2',[('m/s2',1),('cm/s^2',1e-2)])
dim('angle','rad',[('deg',pi/180),('°',pi/180),('degrees',pi/180),('degree',pi/180),('arcsec',pi/648000),('mas',pi/648000000)])
dim('freq','Hz',[('kHz',1e3),('MHz',1e6),('GHz',1e9),('THz',1e12),('s^-1',1),('1/s',1)])
dim('angularspeed','rad/s',[('rpm',2*pi/60),('rev/min',2*pi/60)])
dim('angularaccel','rad/s^2',[('rad/s2',1)])
dim('force','N',[('kN',1e3),('mN',1e-3),('uN',1e-6)])
dim('momentum','kg m/s',[('N s',1)])
dim('inertia','kg m^2',[('kg m2',1),('g cm^2',1e-7)])
dim('torque','N m',[('N*m',1),('N·m',1),('kN m',1e3)])
dim('torsion','N m/rad',[('N m',1),('N*m/rad',1),('N·m/rad',1)])
dim('spring','N/m',[('kN/m',1e3)])
dim('energy','J',[('mJ',1e-3),('uJ',1e-6),('kJ',1e3),('MJ',1e6),('eV',1.602176634e-19),('keV',1.602176634e-16),('MeV',1.602176634e-13),('Wh',3600),('kWh',3.6e6)])
dim('power','W',[('mW',1e-3),('kW',1e3),('MW',1e6)])
dim('pressure','Pa',[('kPa',1e3),('MPa',1e6),('GPa',1e9),('bar',1e5),('atm',101325),('Torr',101325/760),('N/m^2',1)])
dim('density','kg/m^3',[('kg/m3',1),('g/cm^3',1000),('g/cm3',1000),('g/L',1)])
dim('viscosity','Pa s',[('Pa*s',1),('Pa·s',1),('mPa s',1e-3),('mPa*s',1e-3),('cP',1e-3)])
dim('kinvisc','m^2/s',[('m2/s',1),('cm^2/s',1e-4),('mm^2/s',1e-6),('cSt',1e-6)])
dim('flow','m^3/s',[('m3/s',1),('L/s',1e-3),('L/min',1e-3/60),('mL/s',1e-6)])
dim('massflow','kg/s',[('g/s',1e-3),('kg/h',1/3600)])
dim('temp','K',[],[('degC',273.15),('°C',273.15)])
dim('tempdiff','K',[('degC',1),('°C',1)])
dim('thermcond','W/(m K)',[('W/m/K',1),('W/(m*K)',1),('W m^-1 K^-1',1)])
dim('thermres','K/W',[])
dim('thermalh','W/(m^2 K)',[('W/m^2/K',1),('W/(m2 K)',1)])
dim('heatcap','J/K',[('kJ/K',1e3)])
dim('specheat','J/(kg K)',[('J/kg/K',1),('kJ/kg/K',1000),('kJ/(kg K)',1000)])
dim('heatmass','J/kg',[('kJ/kg',1e3),('MJ/kg',1e6)])
dim('intensity','W/m^2',[('W/m2',1),('mW/cm^2',10),('W/cm^2',1e4)])
dim('voltage','V',[('mV',1e-3),('kV',1e3),('uV',1e-6)])
dim('current','A',[('mA',1e-3),('uA',1e-6),('μA',1e-6),('kA',1e3)])
dim('resistance','ohm',[('Ω',1),('kohm',1e3),('kΩ',1e3),('Mohm',1e6),('MΩ',1e6),('mΩ',1e-3),('mohm',1e-3)])
dim('conductance','S',[('mS',1e-3),('uS',1e-6)])
dim('resistivity','ohm m',[('Ω m',1),('ohm*m',1),('Ω·m',1)])
dim('conductivity','S/m',[('S/cm',100),('mS/cm',0.1)])
dim('capacitance','F',[('mF',1e-3),('uF',1e-6),('μF',1e-6),('nF',1e-9),('pF',1e-12)])
dim('inductance','H',[('mH',1e-3),('uH',1e-6),('μH',1e-6)])
dim('charge','C',[('mC',1e-3),('uC',1e-6),('μC',1e-6),('nC',1e-9),('pC',1e-12)])
dim('efield','V/m',[('N/C',1),('kV/m',1000)])
dim('bfield','T',[('mT',1e-3),('uT',1e-6),('μT',1e-6),('G',1e-4)])
dim('flux','Wb',[('mWb',1e-3)])
dim('amount','mol',[('mmol',1e-3),('umol',1e-6),('μmol',1e-6)])
dim('molar','mol/m^3',[('mol/m3',1),('mol/L',1000),('M',1000),('mM',1),('mmol/L',1),('uM',1e-3),('μM',1e-3)])
dim('molarmass','kg/mol',[('g/mol',1e-3)])
dim('molarenergy','J/mol',[('kJ/mol',1e3)])
dim('surfacetension','N/m',[('mN/m',1e-3)])
dim('areaDensity','kg/m^2',[('kg/m2',1),('g/m^2',1e-3)])
dim('linearDensity','kg/m',[('g/m',1e-3)])
dim('numberDensity','m^-3',[('1/m^3',1),('cm^-3',1e6)])
dim('numberArea','m^-2',[('1/m^2',1),('km^-2',1e-6)])
dim('perLength','m^-1',[('1/m',1),('cm^-1',100)])
dim('rate','s^-1',[('1/s',1),('min^-1',1/60),('h^-1',1/3600),('day^-1',1/86400),('Hz',1)])
dim('molflow','mol/s',[('mmol/s',1e-3)])

@dataclass(frozen=True)
class Role:
    dimension:str
    constraint:str
    names:tuple

def R(d, names, constraint='positive'):
    return Role(d,constraint,tuple(names.split('|')))

@dataclass(frozen=True)
class Output:
    role:Role
    formula:str
    evaluate:object

@dataclass(frozen=True)
class Model:
    name:str
    domains:tuple
    fields:dict
    outputs:dict

def output(d,names,formula,fn,constraint='any'):
    return Output(R(d,names,constraint),formula,fn)

MODELS=[]
def register(name,domains,fields,**outputs):
    MODELS.append(Model(name,tuple(domains.split('|')),fields,outputs))

def ck(cond,value):
    if not cond:raise ValueError('physical boundary')
    return value

def pos_int(d):
    return 1<=d<=1_000_000 and d==int(d)

def nonrel(d):
    return abs(d)<=.01*C

def positive(x):return x>0

def unit_fraction(x):return 0<=x<=1

def safe_pow(x,y):return exp(y*log(x))
def sin_angle(x):return 0.0 if x in (0.0,pi) else sin(x)
def cos_angle(x):return 0.0 if x==pi/2 else cos(x)
def circular_orbit_radius(m,t):
    rr=(G*m*t*t/(4*pi*pi))**(1/3)
    return ck(G*m/(rr*C*C)<1e-4,rr)

# Mechanics, gravitation, oscillation and materials. Distinct fully observed
# subjects guard assumptions, including elastic and nonrelativistic regimes.
register('torsional_oscillator','ideal undamped torsional oscillator|undamped torsion pendulum',
 {'i':R('inertia','moment of inertia'),'k':R('torsion','torsional spring constant|torsion constant')},
 period=output('time','period|oscillation period','2π√(I/κ)',lambda d:2*pi*sqrt(d['i']/d['k'])),
 frequency=output('freq','frequency|oscillation frequency','√(κ/I)/(2π)',lambda d:sqrt(d['k']/d['i'])/(2*pi)))
register('fixed_axis_angular_motion','rigid body with constant angular acceleration about a fixed axis',
 {'w':R('angularspeed','initial angular velocity','any'),'a':R('angularaccel','angular acceleration','any'),'t':R('time','elapsed time','nonnegative')},
 omega=output('angularspeed','final angular velocity','ω=ω0+αt',lambda d:d['w']+d['a']*d['t']),
 theta=output('angle','signed angular displacement|angular displacement','θ=ω0t+αt²/2',lambda d:d['w']*d['t']+.5*d['a']*d['t']**2))
register('rotational_second_law','rigid body with constant net torque about a fixed axis',
 {'i':R('inertia','moment of inertia'),'tau':R('torque','net torque','any')},
 alpha=output('angularaccel','angular acceleration','α=τ/I',lambda d:d['tau']/d['i']))
register('rolling_solid_sphere','uniform solid sphere rolling without slipping',
 {'m':R('mass','mass'),'v':R('speed','center of mass speed|centre of mass speed','nonnegative')},
 energy=output('energy','total kinetic energy','K=(1+2/5)mv²/2',lambda d:ck(nonrel(d['v']),.7*d['m']*d['v']**2)),
 rotational=output('energy','rotational kinetic energy','Krot=(mv²)/5',lambda d:ck(nonrel(d['v']),.2*d['m']*d['v']**2)))
register('rolling_uniform_disk','uniform solid disk rolling without slipping|uniform solid disc rolling without slipping',
 {'m':R('mass','mass'),'v':R('speed','center of mass speed|centre of mass speed','nonnegative')},
 energy=output('energy','total kinetic energy','K=3mv²/4',lambda d:ck(nonrel(d['v']),.75*d['m']*d['v']**2)),
 rotational=output('energy','rotational kinetic energy','Krot=mv²/4',lambda d:ck(nonrel(d['v']),.25*d['m']*d['v']**2)))
register('parallel_axis','rigid body with parallel rotation axes',
 {'i':R('inertia','center of mass moment of inertia|centre of mass moment of inertia'),'m':R('mass','mass'),'d':R('length','axis separation|distance between axes','nonnegative')},
 inertia=output('inertia','moment of inertia about the displaced axis|displaced axis moment of inertia','I=Icm+Md²',lambda d:d['i']+d['m']*d['d']**2))
register('series_ideal_springs','two ideal massless linear springs connected in series',
 {'a':R('spring','first spring constant'),'b':R('spring','second spring constant')},
 k=output('spring','equivalent spring constant|effective stiffness','k=k1k2/(k1+k2)',lambda d:d['a']*d['b']/(d['a']+d['b'])))
register('parallel_ideal_springs','two ideal massless linear springs connected in parallel',
 {'a':R('spring','first spring constant'),'b':R('spring','second spring constant')},
 k=output('spring','equivalent spring constant|effective stiffness','k=k1+k2',lambda d:d['a']+d['b']))
register('static_friction_limit','level surface with coulomb static friction',
 {'n':R('force','normal force','nonnegative'),'u':R('scalar','coefficient of static friction','nonnegative')},
 f=output('force','maximum static friction|static friction limit','Fmax=μsN',lambda d:d['u']*d['n']))
register('sliding_flat_friction','body sliding on a horizontal surface with constant kinetic friction',
 {'n':R('force','normal force','nonnegative'),'u':R('scalar','coefficient of kinetic friction','nonnegative'),'x':R('length','sliding distance','nonnegative')},
 w=output('energy','work done by friction','W=-μkNx',lambda d:-d['u']*d['n']*d['x']),
 f=output('force','kinetic friction magnitude','F=μkN',lambda d:d['u']*d['n']))
register('projectile_flat_range','ideal projectile launched and landing at the same elevation without air resistance',
 {'v':R('speed','launch speed'),'a':R('angle','launch angle','nonnegative'),'g':R('accel','gravitational acceleration')},
 x=output('length','horizontal range|range','R=v²sin(2θ)/g',lambda d:ck(nonrel(d['v']) and d['a']<=pi/2,d['v']**2*sin_angle(2*d['a'])/d['g'])),
 t=output('time','flight time|time of flight','t=2v sin(θ)/g',lambda d:ck(nonrel(d['v']) and d['a']<=pi/2,2*d['v']*sin_angle(d['a'])/d['g'])),
 h=output('length','maximum height above launch point|maximum height','h=v²sin²θ/(2g)',lambda d:ck(nonrel(d['v']) and d['a']<=pi/2,d['v']**2*sin_angle(d['a'])**2/(2*d['g']))))
register('spherical_body_mean_density','uniform spherical body',
 {'m':R('mass','mass'),'r':R('length','radius')},
 density=output('density','mean density|mass density','ρ=3M/(4πR³)',lambda d:3*d['m']/(4*pi*d['r']**3)))
register('gravity_two_masses','two point masses under newtonian gravity',
 {'m1':R('mass','first mass'),'m2':R('mass','second mass'),'r':R('length','separation|distance between masses')},
 force=output('force','gravitational force magnitude|attractive force magnitude','F=Gm1m2/r²',lambda d:ck(G*(d['m1']+d['m2'])/(d['r']*C*C)<1e-4,G*d['m1']*d['m2']/d['r']**2)),
 potential=output('energy','gravitational potential energy with zero at infinity|gravitational potential energy','U=-Gm1m2/r',lambda d:ck(G*(d['m1']+d['m2'])/(d['r']*C*C)<1e-4,-G*d['m1']*d['m2']/d['r'])))
register('orbital_energy','negligible mass satellite in a newtonian circular orbit',
 {'m':R('mass','central mass'),'r':R('length','orbital radius'),'s':R('mass','satellite mass')},
 e=output('energy','total orbital mechanical energy|orbital energy','E=-GMm/(2r)',lambda d:ck(d['s']/d['m']<=.001 and G*d['m']/(d['r']*C*C)<1e-4,-G*d['m']*d['s']/(2*d['r']))),
 k=output('energy','orbital kinetic energy','K=GMm/(2r)',lambda d:ck(d['s']/d['m']<=.001 and G*d['m']/(d['r']*C*C)<1e-4,G*d['m']*d['s']/(2*d['r']))))
register('geostationary_radius','newtonian equatorial circular synchronous orbit around a spherical primary',
 {'m':R('mass','central mass|primary mass'),'t':R('time','rotational period|orbital period')},
 r=output('length','orbital radius','r=(GM T²/(4π²))^(1/3)',lambda d:circular_orbit_radius(d['m'],d['t'])))
register('small_strain_poisson','isotropic linear elastic solid under uniaxial tension',
 {'e':R('scalar','longitudinal strain|axial strain','nonnegative'),'nu':R('scalar','poisson ratio','any')},
 transverse=output('scalar','transverse strain|lateral strain','εt=-νεl',lambda d:ck(-1<d['nu']<.5 and d['e']<=.01,-d['nu']*d['e'])))
register('linear_elastic_shear','isotropic linear elastic solid in small pure shear',
 {'g':R('pressure','shear modulus'),'e':R('scalar','engineering shear strain','any')},
 t=output('pressure','shear stress','τ=Gγ',lambda d:ck(abs(d['e'])<=.01,d['g']*d['e'])))
register('linear_elastic_moduli','isotropic linear elastic material',
 {'y':R('pressure','young modulus|young\'s modulus'),'nu':R('scalar','poisson ratio|poisson\'s ratio','any')},
 shear=output('pressure','shear modulus','G=E/[2(1+ν)]',lambda d:ck(-1<d['nu']<.5,d['y']/(2*(1+d['nu'])))),
 bulk=output('pressure','bulk modulus','K=E/[3(1-2ν)]',lambda d:ck(-1<d['nu']<.5,d['y']/(3*(1-2*d['nu'])))))
register('elastic_energy_volume','uniform linearly elastic bar in axial tension',
 {'y':R('pressure','young modulus|young\'s modulus'),'s':R('pressure','tensile stress'),'v':R('volume','volume')},
 e=output('energy','stored strain energy|elastic strain energy','U=σ²V/(2E)',lambda d:ck(d['s']/d['y']<=.01,d['s']**2*d['v']/(2*d['y']))))

# Transport and thermal engineering.
register('pipe_poiseuille','steady fully developed laminar newtonian flow in a circular pipe',
 {'mu':R('viscosity','dynamic viscosity'),'r':R('length','internal radius|pipe radius'),'l':R('length','pipe length'),'dp':R('pressure','pressure drop','nonnegative'),'rho':R('density','mass density|fluid density')},
 q=output('flow','volumetric flow rate|volume flow rate','Q=πΔPr⁴/(8μL); Re<2300',lambda d:ck(d['rho']*d['dp']*d['r']**3/(4*d['mu']**2*d['l'])<2300,pi*d['dp']*d['r']**4/(8*d['mu']*d['l']))),
 v=output('speed','mean flow speed','v=ΔPr²/(8μL); Re<2300',lambda d:ck(d['rho']*d['dp']*d['r']**3/(4*d['mu']**2*d['l'])<2300,d['dp']*d['r']**2/(8*d['mu']*d['l']))))
register('darcy_pressure_drop','steady incompressible constant-density pipe flow with given darcy friction factor',
 {'f':R('scalar','darcy friction factor','nonnegative'),'l':R('length','pipe length'),'d':R('length','internal diameter|pipe diameter'),'rho':R('density','fluid density|mass density'),'v':R('speed','mean flow speed','nonnegative')},
 p=output('pressure','frictional pressure drop|pressure loss','ΔP=f(L/D)ρv²/2',lambda d:d['f']*d['l']/d['d']*d['rho']*d['v']**2/2))
register('steady_mass_flow','steady uniform fluid flow through a cross section',
 {'rho':R('density','fluid density|mass density'),'a':R('area','cross sectional area|cross-sectional area'),'v':R('speed','mean flow speed','nonnegative')},
 q=output('massflow','mass flow rate','ṁ=ρAv',lambda d:d['rho']*d['a']*d['v']),
 qv=output('flow','volumetric flow rate|volume flow rate','Q=Av',lambda d:d['a']*d['v']))
register('dynamic_to_kinematic_viscosity','newtonian fluid',
 {'m':R('viscosity','dynamic viscosity'),'r':R('density','mass density|density')},
 nu=output('kinvisc','kinematic viscosity','ν=μ/ρ',lambda d:d['m']/d['r']))
register('ideal_hydraulic_power','incompressible hydraulic system with no energy losses',
 {'p':R('pressure','pressure rise','nonnegative'),'q':R('flow','volume flow rate|volumetric flow rate','nonnegative')},
 w=output('power','hydraulic power','P=Δp Q',lambda d:d['p']*d['q']))
register('laminar_couette','steady simple couette flow between parallel plates with no pressure gradient',
 {'mu':R('viscosity','dynamic viscosity'),'u':R('speed','relative wall speed','nonnegative'),'h':R('length','plate separation')},
 tau=output('pressure','wall shear stress magnitude|shear stress magnitude','τ=μU/h',lambda d:d['mu']*d['u']/d['h']))
register('capillary_rise','static liquid in a narrow cylindrical capillary with vertical axis',
 {'s':R('surfacetension','surface tension'),'theta':R('angle','contact angle','nonnegative'),'rho':R('density','liquid density'),'r':R('length','capillary radius'),'g':R('accel','gravitational acceleration')},
 h=output('length','signed capillary height|capillary height relative to surrounding free surface','h=2γcosθ/(ρgr)',lambda d:ck(d['theta']<=pi,2*d['s']*cos_angle(d['theta'])/(d['rho']*d['g']*d['r']))))
register('young_laplace_drop','spherical liquid drop with a single interface',
 {'s':R('surfacetension','surface tension'),'r':R('length','drop radius|radius')},
 p=output('pressure','excess internal pressure|laplace pressure','ΔP=2γ/r',lambda d:2*d['s']/d['r']))
register('young_laplace_bubble','spherical thin soap bubble with two identical interfaces',
 {'s':R('surfacetension','surface tension'),'r':R('length','bubble radius|radius')},
 p=output('pressure','excess internal pressure|laplace pressure','ΔP=4γ/r',lambda d:4*d['s']/d['r']))
register('plane_wall_conduction','steady one dimensional conduction through a homogeneous plane wall',
 {'k':R('thermcond','thermal conductivity'),'a':R('area','wall area|surface area'),'l':R('length','wall thickness|thickness'),'dt':R('tempdiff','temperature difference','nonnegative')},
 w=output('power','heat transfer rate|heat flow rate','P=kAΔT/L',lambda d:d['k']*d['a']*d['dt']/d['l']),
 resistance=output('thermres','thermal resistance','Rth=L/(kA)',lambda d:d['l']/(d['k']*d['a'])))
register('cylindrical_wall_conduction','steady radial conduction through a homogeneous hollow cylinder',
 {'k':R('thermcond','thermal conductivity'),'l':R('length','cylinder length'),'ri':R('length','inner radius'),'ro':R('length','outer radius'),'dt':R('tempdiff','temperature difference','nonnegative')},
 w=output('power','heat transfer rate|heat flow rate','P=2πkLΔT/ln(ro/ri)',lambda d:ck(d['ro']>d['ri'],2*pi*d['k']*d['l']*d['dt']/log(d['ro']/d['ri']))),
 resistance=output('thermres','thermal resistance','Rth=ln(ro/ri)/(2πkL)',lambda d:ck(d['ro']>d['ri'],log(d['ro']/d['ri'])/(2*pi*d['k']*d['l']))))
register('newton_steady_convection','steady convection with specified uniform heat transfer coefficient',
 {'h':R('thermalh','heat transfer coefficient'),'a':R('area','surface area'),'dt':R('tempdiff','surface to fluid temperature difference','any')},
 w=output('power','signed heat transfer rate from surface|heat transfer rate from surface','P=hAΔT',lambda d:d['h']*d['a']*d['dt']))
register('lumped_cooling','lumped thermal mass with constant ambient temperature and thermal conductance',
 {'c':R('heatcap','thermal capacitance|heat capacity'),'g':R('thermalh','areal heat transfer coefficient'),'a':R('area','surface area'),'t0':R('temp','initial temperature'),'ta':R('temp','ambient temperature'),'t':R('time','elapsed time','nonnegative')},
 temp=output('temp','body temperature|final temperature','T=Ta+(T0-Ta)exp(-hAt/C)',lambda d:d['ta']+(d['t0']-d['ta'])*exp(-d['g']*d['a']*d['t']/d['c'])),
 tau=output('time','thermal time constant','τ=C/(hA)',lambda d:d['c']/(d['g']*d['a'])))
register('gray_surface_net_radiation','diffuse gray surface exchanging radiation with a large isothermal black enclosure',
 {'e':R('scalar','emissivity','probability'),'a':R('area','surface area'),'ts':R('temp','surface temperature'),'te':R('temp','enclosure temperature')},
 w=output('power','net outward radiative power|net radiative heat transfer rate','P=εσA(Ts⁴-Te⁴)',lambda d:d['e']*SIGMA*d['a']*(d['ts']**4-d['te']**4)))
register('latent_energy','isothermal complete phase transition with constant specific latent heat',
 {'m':R('mass','transformed mass|mass'),'l':R('heatmass','specific latent heat')},
 q=output('energy','heat magnitude|energy magnitude','Q=mL',lambda d:d['m']*d['l']))
register('ideal_gas_molecular_speed','ideal gas in thermal equilibrium',
 {'t':R('temp','absolute temperature|temperature'),'m':R('molarmass','molar mass')},
 vrms=output('speed','root mean square molecular speed|rms molecular speed','vrms=√(3RT/M)',lambda d:ck(nonrel(sqrt(3*R_G*d['t']/d['m'])),sqrt(3*R_G*d['t']/d['m']))),
 mean=output('speed','mean molecular speed','v̄=√(8RT/(πM))',lambda d:ck(nonrel(sqrt(8*R_G*d['t']/(pi*d['m']))),sqrt(8*R_G*d['t']/(pi*d['m'])))),
 mode=output('speed','most probable molecular speed','vp=√(2RT/M)',lambda d:ck(nonrel(sqrt(2*R_G*d['t']/d['m'])),sqrt(2*R_G*d['t']/d['m']))))
register('thermal_diffusivity','homogeneous material with constant thermal properties',
 {'k':R('thermcond','thermal conductivity'),'rho':R('density','mass density|density'),'cp':R('specheat','specific heat capacity')},
 diff=output('kinvisc','thermal diffusivity','α=k/(ρcp)',lambda d:d['k']/(d['rho']*d['cp'])))

# Electrical / magnetic / wave / optics relations with full stated geometry.
register('uniform_wire_resistance','uniform ohmic wire at fixed temperature',
 {'rho':R('resistivity','electrical resistivity|resistivity'),'l':R('length','wire length|length'),'a':R('area','cross sectional area|cross-sectional area')},
 r=output('resistance','wire resistance|resistance','R=ρL/A',lambda d:d['rho']*d['l']/d['a']))
register('voltage_divider','unloaded voltage divider made of two series ideal resistors',
 {'u':R('voltage','input voltage|supply voltage','any'),'r1':R('resistance','upper resistance|first resistance'),'r2':R('resistance','lower resistance|second resistance')},
 out=output('voltage','voltage across lower resistor|output voltage','Vout=Vin R2/(R1+R2)',lambda d:d['u']*d['r2']/(d['r1']+d['r2'])),
 current=output('current','divider current','I=Vin/(R1+R2)',lambda d:d['u']/(d['r1']+d['r2'])))
register('thevenin_load','linear thevenin equivalent source connected to a resistive load',
 {'u':R('voltage','open circuit voltage|thevenin voltage','any'),'r':R('resistance','internal resistance|thevenin resistance'),'l':R('resistance','load resistance')},
 i=output('current','load current','I=Vth/(Rth+RL)',lambda d:d['u']/(d['r']+d['l'])),
 v=output('voltage','load voltage','VL=Vth RL/(Rth+RL)',lambda d:d['u']*d['l']/(d['r']+d['l'])),
 p=output('power','power delivered to load|load power','PL=Vth²RL/(Rth+RL)²',lambda d:d['u']**2*d['l']/(d['r']+d['l'])**2))
register('maximum_power_transfer','linear thevenin equivalent source feeding a matched resistive load',
 {'u':R('voltage','open circuit voltage|thevenin voltage','any'),'r':R('resistance','internal resistance|thevenin resistance')},
 p=output('power','maximum power transferred|maximum load power','Pmax=Vth²/(4Rth)',lambda d:d['u']**2/(4*d['r'])))
register('ideal_transformer_voltage','ideal transformer with sinusoidal steady state excitation',
 {'n1':R('scalar','primary turns|primary turn count','count'),'n2':R('scalar','secondary turns|secondary turn count','count'),'u1':R('voltage','primary rms voltage','nonnegative')},
 u=output('voltage','secondary rms voltage','Vs=Vp Ns/Np',lambda d:ck(pos_int(d['n1']) and pos_int(d['n2']),d['u1']*d['n2']/d['n1'])))
register('ideal_transformer_current','ideal loaded transformer with sinusoidal steady state excitation',
 {'n1':R('scalar','primary turns|primary turn count','count'),'n2':R('scalar','secondary turns|secondary turn count','count'),'i1':R('current','primary rms current','nonnegative')},
 i=output('current','secondary rms current','Is=Ip Np/Ns',lambda d:ck(pos_int(d['n1']) and pos_int(d['n2']),d['i1']*d['n1']/d['n2'])))
register('ideal_rl_step','initially unenergized series ideal rl circuit driven by a constant dc voltage',
 {'u':R('voltage','supply voltage','any'),'r':R('resistance','resistance'),'l':R('inductance','inductance'),'t':R('time','elapsed time','nonnegative')},
 i=output('current','inductor current|current','i=V/R[1-exp(-Rt/L)]',lambda d:d['u']/d['r']*(-expm1(-d['r']*d['t']/d['l']))),
 tau=output('time','time constant|rl time constant','τ=L/R',lambda d:d['l']/d['r']))
register('ideal_rl_decay','source-free series ideal rl circuit',
 {'i':R('current','initial current','any'),'r':R('resistance','resistance'),'l':R('inductance','inductance'),'t':R('time','elapsed time','nonnegative')},
 current=output('current','inductor current|current','i=I0 exp(-Rt/L)',lambda d:d['i']*exp(-d['r']*d['t']/d['l'])),
 e=output('energy','stored magnetic energy','U=L i²/2',lambda d:.5*d['l']*(d['i']*exp(-d['r']*d['t']/d['l']))**2))
register('capacitor_current','ideal parallel plate vacuum capacitor ignoring fringing',
 {'a':R('area','plate area'),'d':R('length','plate separation')},
 c=output('capacitance','capacitance','C=ε0 A/d',lambda d:EPS_0*d['a']/d['d']))
register('capacitor_dielectric','ideal parallel plate capacitor completely filled by a uniform linear dielectric ignoring fringing',
 {'e':R('scalar','relative permittivity'),'a':R('area','plate area'),'d':R('length','plate separation')},
 c=output('capacitance','capacitance','C=εr ε0 A/d',lambda d:ck(d['e']>=1,EPS_0*d['e']*d['a']/d['d'])))
register('solenoid_inductance','long ideal air core solenoid ignoring fringing',
 {'n':R('scalar','number of turns|turn count','count'),'a':R('area','cross sectional area|cross-sectional area'),'l':R('length','solenoid length')},
 l=output('inductance','self inductance|inductance','L=μ0 N² A/l',lambda d:ck(pos_int(d['n']),MU_0*d['n']**2*d['a']/d['l'])))
register('uniform_field_flux','planar loop in a spatially uniform magnetic field',
 {'b':R('bfield','magnetic flux density','nonnegative'),'a':R('area','loop area'),'t':R('angle','angle between field and area normal','nonnegative')},
 f=output('flux','signed magnetic flux|magnetic flux','Φ=BA cosθ',lambda d:ck(d['t']<=pi,d['b']*d['a']*cos_angle(d['t']))))
register('faraday_uniform_rate','ideal coil experiencing a constant per-turn magnetic flux change rate',
 {'n':R('scalar','number of turns|turn count','count'),'f1':R('flux','initial flux per turn','any'),'f2':R('flux','final flux per turn','any'),'t':R('time','elapsed time')},
 v=output('voltage','induced signed emf|signed induced emf','ε=-N(Φ2-Φ1)/Δt',lambda d:ck(pos_int(d['n']),-d['n']*(d['f2']-d['f1'])/d['t'])),
 magnitude=output('voltage','induced emf magnitude|emf magnitude','|ε|=N|Φ2-Φ1|/Δt',lambda d:ck(pos_int(d['n']),d['n']*abs(d['f2']-d['f1'])/d['t'])))
register('coulomb_point_pair','two static point charges in vacuum',
 {'a':R('charge','first charge','any'),'b':R('charge','second charge','any'),'r':R('length','separation|distance between charges')},
 f=output('force','electrostatic force magnitude|force magnitude','|F|=|q1q2|/(4πε0r²)',lambda d:abs(d['a']*d['b'])/(4*pi*EPS_0*d['r']**2)),
 u=output('energy','electrostatic potential energy|potential energy with zero at infinity','U=q1q2/(4πε0r)',lambda d:d['a']*d['b']/(4*pi*EPS_0*d['r'])))
register('point_charge_field','isolated point charge in vacuum',
 {'q':R('charge','charge','any'),'r':R('length','distance from charge|radial distance')},
 v=output('voltage','electric potential with zero at infinity|electric potential','V=q/(4πε0r)',lambda d:d['q']/(4*pi*EPS_0*d['r'])),
 e=output('efield','radial electric field|signed radial electric field','Er=q/(4πε0r²)',lambda d:d['q']/(4*pi*EPS_0*d['r']**2)))
register('magnetic_dipole_loop','planar current loop in a spatially uniform magnetic field',
 {'i':R('current','current magnitude','nonnegative'),'a':R('area','loop area'),'b':R('bfield','magnetic flux density','nonnegative'),'t':R('angle','angle between magnetic moment and field','nonnegative')},
 torque=output('torque','magnetic torque magnitude|torque magnitude','τ=IAB sinθ',lambda d:ck(d['t']<=pi,d['i']*d['a']*d['b']*sin_angle(d['t']))),
 energy=output('energy','magnetic potential energy','U=-IAB cosθ',lambda d:ck(d['t']<=pi,-d['i']*d['a']*d['b']*cos_angle(d['t']))))
register('stretched_string_wave','ideal flexible stretched string with small transverse motion',
 {'f':R('force','string tension|tension'),'mu':R('linearDensity','linear mass density|mass per unit length')},
 v=output('speed','transverse wave speed|wave speed','v=√(T/μ)',lambda d:sqrt(d['f']/d['mu'])))
register('closed_pipe_harmonic','ideal pipe open at one end and closed at the other',
 {'l':R('length','pipe length|length'),'v':R('speed','speed of sound|sound speed'),'n':R('scalar','harmonic number','count')},
 f=output('freq','harmonic frequency|resonant frequency','f=nv/(4L); n odd',lambda d:ck(pos_int(d['n']) and int(d['n'])%2==1,d['n']*d['v']/(4*d['l']))))
register('open_pipe_harmonic','ideal pipe open at both ends',
 {'l':R('length','pipe length|length'),'v':R('speed','speed of sound|sound speed'),'n':R('scalar','harmonic number','count')},
 f=output('freq','harmonic frequency|resonant frequency','f=nv/(2L)',lambda d:ck(pos_int(d['n']),d['n']*d['v']/(2*d['l']))))
register('beat_frequency','two coherent sinusoidal waves at nearby frequencies',
 {'a':R('freq','first frequency'),'b':R('freq','second frequency')},
 f=output('freq','beat frequency','fbeat=|f1-f2|',lambda d:ck(abs(d['a']-d['b'])<=.1*min(d['a'],d['b']),abs(d['a']-d['b']))))
register('snell_refraction','planar interface between two homogeneous lossless optical media',
 {'a':R('scalar','incident refractive index'),'b':R('scalar','transmitted refractive index'),'theta':R('angle','incidence angle|angle of incidence','nonnegative')},
 theta=output('angle','refraction angle|angle of refraction','sinθt=n1sinθi/n2',lambda d:ck(d['theta']<=pi/2 and d['a']*sin(d['theta'])<=d['b'],asin(min(1,d['a']*sin(d['theta'])/d['b'])))))
register('normal_fresnel','normal incidence of light at an interface between nonabsorbing nonmagnetic dielectrics',
 {'a':R('scalar','incident refractive index'),'b':R('scalar','transmitted refractive index')},
 reflection=output('scalar','power reflectance|reflectance','R=((n1-n2)/(n1+n2))²',lambda d:((d['a']-d['b'])/(d['a']+d['b']))**2),
 transmission=output('scalar','power transmittance|transmittance','T=4n1n2/(n1+n2)²',lambda d:4*d['a']*d['b']/(d['a']+d['b'])**2))
register('brewster_angle','interface between transparent nonmagnetic optical media',
 {'a':R('scalar','incident refractive index'),'b':R('scalar','transmitted refractive index')},
 theta=output('angle','brewster angle','θB=atan(n2/n1), n1≠n2',lambda d:ck(d['a']!=d['b'],atan2(d['b'],d['a']))))
register('polarizer_malus','linearly polarized light passing through an ideal linear analyzer',
 {'i':R('intensity','incident intensity','nonnegative'),'t':R('angle','angle between polarization and transmission axis','nonnegative')},
 i=output('intensity','transmitted intensity','I=I0 cos²θ',lambda d:ck(d['t']<=pi,d['i']*cos_angle(d['t'])**2)))
register('diffraction_grating_order','normally illuminated ideal diffraction grating',
 {'d':R('length','grating spacing|slit spacing'),'l':R('length','wavelength'),'m':R('scalar','diffraction order','count')},
 a=output('angle','diffraction angle magnitude|angle of diffraction','sinθ=mλ/d',lambda d:ck(d['m']*d['l']<=d['d'],asin(d['m']*d['l']/d['d']))))
register('double_slit_small_angle','young double slit experiment in the paraxial far field',
 {'l':R('length','wavelength'),'d':R('length','slit separation'),'L':R('length','screen distance')},
 s=output('length','fringe spacing|adjacent bright fringe spacing','Δy=Lλ/d, λ/d≤0.05 and d/L≤0.05',lambda d:ck(d['l']/d['d']<=.05 and d['d']/d['L']<=.05,d['L']*d['l']/d['d'])))
register('rayleigh_limit','ideal diffraction limited circular aperture',
 {'l':R('length','wavelength'),'d':R('length','aperture diameter')},
 a=output('angle','rayleigh angular resolution|minimum resolvable angle','θ≈1.22λ/D, λ/D≤0.05',lambda d:ck(d['l']/d['d']<=.05,1.22*d['l']/d['d'])))
register('optical_wavelength_medium','monochromatic electromagnetic wave in a homogeneous nondispersive dielectric',
 {'f':R('freq','frequency'),'n':R('scalar','refractive index')},
 w=output('length','wavelength in the medium|medium wavelength','λ=c/(nf)',lambda d:C/(d['n']*d['f'])),
 v=output('speed','phase speed|speed in the medium','v=c/n',lambda d:C/d['n']))

# Astronomical and statistical physics relations, plus abstract math/chemistry.
register('wien_peak','ideal blackbody with wavelength spectral radiance maximum',
 {'t':R('temp','absolute temperature|temperature')},
 l=output('length','peak wavelength|wavelength of maximum spectral radiance','λmax=b/T',lambda d:W_B/d['t']))
register('stellar_bolometric_flux','unobscured isotropic stellar radiation observed in euclidean space',
 {'l':R('power','bolometric luminosity|luminosity'),'r':R('length','distance to observer|distance')},
 f=output('intensity','observed bolometric flux|bolometric flux','F=L/(4πd²)',lambda d:d['l']/(4*pi*d['r']**2)))
register('stellar_radius_blackbody','spherical star with ideal blackbody surface emission',
 {'l':R('power','bolometric luminosity|luminosity'),'t':R('temp','effective temperature')},
 r=output('length','stellar radius|radius','R=√[L/(4πσT⁴)]',lambda d:sqrt(d['l']/(4*pi*SIGMA*d['t']**4))))
register('annual_parallax','nearby star with annual parallax in the small angle limit',
 {'a':R('angle','annual parallax angle|parallax angle')},
 d=output('length','distance|stellar distance','d=AU/p; small angle',lambda d:ck(d['a']<=.001,AU/d['a'])))
register('astronomical_magnitude','two astronomical sources measured in the same photometric band',
 {'f1':R('intensity','first source flux'),'f2':R('intensity','second source flux')},
 dm=output('scalar','first minus second magnitude difference|magnitude difference','m1-m2=-2.5log10(F1/F2)',lambda d:-2.5*log10(d['f1']/d['f2'])))
register('special_relativity_time','inertial clock moving relative to an inertial observer in flat spacetime',
 {'v':R('speed','relative speed','nonnegative'),'t':R('time','proper time interval','nonnegative')},
 t=output('time','observer time interval|dilated time interval','Δt=Δτ/√(1-v²/c²)',lambda d:ck(d['v']<C,d['t']/sqrt(1-(d['v']/C)**2))))
register('special_relativity_energy','positive-rest-mass free particle in flat spacetime',
 {'m':R('mass','rest mass'),'v':R('speed','speed','nonnegative')},
 energy=output('energy','total relativistic energy','E=γmc²',lambda d:ck(d['v']<C,d['m']*C*C/sqrt(1-(d['v']/C)**2))),
 kinetic=output('energy','relativistic kinetic energy','K=(γ-1)mc²',lambda d:ck(d['v']<C,d['m']*C*C*(d['v']/C)**2/(sqrt(1-(d['v']/C)**2)*(1+sqrt(1-(d['v']/C)**2))))))
register('photoelectric_maximum_energy','ideal single photon photoelectric effect',
 {'f':R('freq','incident frequency'),'phi':R('energy','work function')},
 k=output('energy','maximum photoelectron kinetic energy','Kmax=hf-φ (hf≥φ)',lambda d:ck(H*d['f']>=d['phi'],H*d['f']-d['phi'])))
register('ideal_particle_box','nonrelativistic particle in a one dimensional infinite square well',
 {'m':R('mass','particle mass|mass'),'l':R('length','well width|well length'),'n':R('scalar','quantum number','count')},
 e=output('energy','energy eigenvalue|energy level','En=n²h²/(8mL²)',lambda d:ck(pos_int(d['n']) and d['n']*H/(2*d['m']*d['l'])<=.01*C,d['n']**2*H**2/(8*d['m']*d['l']**2))))
register('boltzmann_two_levels','two nondegenerate energy levels in canonical thermal equilibrium',
 {'d':R('energy','upper minus lower energy gap|energy gap','nonnegative'),'t':R('temp','absolute temperature|temperature')},
 ratio=output('scalar','upper to lower population ratio','Nupper/Nlower=exp(-ΔE/kT)',lambda d:exp(-d['d']/(K_B*d['t']))),
 probability=output('scalar','upper level occupation probability','Pupper=exp(-ΔE/kT)/(1+exp(-ΔE/kT))',lambda d:exp(-d['d']/(K_B*d['t']))/(1+exp(-d['d']/(K_B*d['t'])))))
register('ideal_electrolytic_charge_balance','abstract ideal charge transfer with specified electron stoichiometry and unity faradaic efficiency',
 {'q':R('charge','transferred charge magnitude','nonnegative'),'z':R('scalar','electrons per formula unit','count')},
 n=output('amount','amount transformed|amount of material transformed','n=Q/(zF)',lambda d:ck(pos_int(d['z']),d['q']/(d['z']*FARADAY))))
register('two_solutes_concentration','ideal solution with two nonreacting solutes and fixed total volume',
 {'a':R('amount','first solute amount','nonnegative'),'b':R('amount','second solute amount','nonnegative'),'v':R('volume','solution volume')},
 c=output('molar','total solute molar concentration','c=(n1+n2)/V',lambda d:(d['a']+d['b'])/d['v']))
register('molar_mass_from_density','ideal gas with known mass density',
 {'rho':R('density','mass density|gas density'),'t':R('temp','absolute temperature|temperature'),'p':R('pressure','absolute pressure|pressure')},
 m=output('molarmass','molar mass','M=ρRT/P',lambda d:d['rho']*R_G*d['t']/d['p']))
register('gas_molar_heat_cv','ideal monatomic gas with only translational degrees of freedom',
 {'n':R('amount','amount of gas'),'dt':R('tempdiff','temperature change','any')},
 u=output('energy','internal energy change|change in internal energy','ΔU=3nRΔT/2',lambda d:1.5*d['n']*R_G*d['dt']))
register('adiabatic_gas_ideal','fixed amount ideal gas undergoing a reversible adiabatic process with constant heat capacity ratio',
 {'p':R('pressure','initial pressure'),'t':R('temp','initial absolute temperature|initial temperature'),'v1':R('volume','initial volume'),'v2':R('volume','final volume'),'gamma':R('scalar','heat capacity ratio|adiabatic index')},
 p=output('pressure','final pressure','P2=P1(V1/V2)^γ',lambda d:ck(1<d['gamma']<=5/3,d['p']*safe_pow(d['v1']/d['v2'],d['gamma']))),
 temp=output('temp','final absolute temperature|final temperature','T2=T1(V1/V2)^(γ-1)',lambda d:ck(1<d['gamma']<=5/3,d['t']*safe_pow(d['v1']/d['v2'],d['gamma']-1))))
register('standard_error','independent identically distributed observations with known population standard deviation',
 {'s':R('scalar','population standard deviation','nonnegative'),'n':R('scalar','sample size','count')},
 se=output('scalar','standard error of sample mean|standard error','SE=σ/√n',lambda d:ck(pos_int(d['n']),d['s']/sqrt(d['n']))))
register('normal_probability','normal distribution with specified mean and standard deviation',
 {'mu':R('scalar','mean','any'),'s':R('scalar','standard deviation'),'x':R('scalar','threshold','any')},
 upper=output('scalar','probability above threshold|upper tail probability','P(X>x)=erfc((x-μ)/(σ√2))/2',lambda d:erfc((d['x']-d['mu'])/(d['s']*sqrt(2)))/2),
 lower=output('scalar','probability below threshold|lower tail probability','P(X<x)=erfc((μ-x)/(σ√2))/2',lambda d:erfc((d['mu']-d['x'])/(d['s']*sqrt(2)))/2))
register('binomial_point_probability','binomial distribution with independent identical bernoulli trials',
 {'n':R('scalar','number of trials','count'),'p':R('scalar','success probability','probability'),'k':R('scalar','specified number of successes','count')},
 p=output('scalar','probability of exactly the specified number of successes|point probability','P=choose(n,k)p^k(1-p)^(n-k)',lambda d:ck(0<=d['k']<=d['n']<=1000,comb(int(d['n']),int(d['k']))*d['p']**int(d['k'])*(1-d['p'])**int(d['n']-d['k']))))
register('independent_or_probability','finite set of independent repeated bernoulli events',
 {'n':R('scalar','number of events','count'),'p':R('scalar','single event probability','probability')},
 p=output('scalar','probability of at least one success','P=1-(1-p)^n',lambda d:ck(pos_int(d['n']),1 if d['p']==1 else -expm1(d['n']*log1p(-d['p'])))))
register('bayes_binary_abstract','abstract binary observation problem with known prior and conditional probabilities',
 {'a':R('scalar','prior probability of first state','probability'),'b':R('scalar','observation probability given first state','probability'),'c':R('scalar','observation probability given second state','probability')},
 post=output('scalar','posterior probability of first state|first state posterior probability','P(A|E)=ab/[ab+(1-a)c]',lambda d:d['a']*d['b']/(d['a']*d['b']+(1-d['a'])*d['c'])))
register('expected_binary_payoff','two-outcome probability model with specified scalar values',
 {'p':R('scalar','first outcome probability','probability'),'a':R('scalar','first outcome value','any'),'b':R('scalar','second outcome value','any')},
 mean=output('scalar','expected value|mean','E=p a+(1-p)b',lambda d:d['p']*d['a']+(1-d['p'])*d['b']),
 var=output('scalar','variance','Var=p(1-p)(a-b)²',lambda d:d['p']*(1-d['p'])*(d['a']-d['b'])**2))
register('mixture_mean_variance','two population mixture of scalar measurements with known means and variances',
 {'p':R('scalar','first population fraction','probability'),'m1':R('scalar','first mean','any'),'m2':R('scalar','second mean','any'),'v1':R('scalar','first variance','nonnegative'),'v2':R('scalar','second variance','nonnegative')},
 mean=output('scalar','mixture mean|mean','μ=pμ1+(1-p)μ2',lambda d:d['p']*d['m1']+(1-d['p'])*d['m2']),
 var=output('scalar','mixture variance|variance','Var=pv1+(1-p)v2+p(1-p)(μ1-μ2)²',lambda d:d['p']*d['v1']+(1-d['p'])*d['v2']+d['p']*(1-d['p'])*(d['m1']-d['m2'])**2))
register('binary_markov_stationary','two state time homogeneous markov chain with asymmetric transition probabilities',
 {'a':R('scalar','first to second transition probability','probability'),'b':R('scalar','second to first transition probability','probability')},
 first=output('scalar','stationary first state probability','π1=b/(a+b)',lambda d:ck(d['a']>0 and d['b']>0,d['b']/(d['a']+d['b']))),
 second=output('scalar','stationary second state probability','π2=a/(a+b)',lambda d:ck(d['a']>0 and d['b']>0,d['a']/(d['a']+d['b']))))
register('finite_population_one_step','abstract closed population split into two fixed categories',
 {'a':R('scalar','initial first category count','count'),'b':R('scalar','initial second category count','count'),'x':R('scalar','first to second transfer count','count'),'y':R('scalar','second to first transfer count','count')},
 first=output('scalar','final first category count','A1=A0-x+y',lambda d:ck(d['x']<=d['a'] and d['y']<=d['b'],d['a']-d['x']+d['y'])),
 second=output('scalar','final second category count','B1=B0+x-y',lambda d:ck(d['x']<=d['a'] and d['y']<=d['b'],d['b']+d['x']-d['y'])))

# Input and candidate recognizers. A value is never extracted by discarding
# remainder of a clause: every role-value pair must match in full. The user
# must state the model's applicable domain and all required conditions.
NUM=r'[+\-]?(?:\d{1,15}(?:\.\d{1,18})?|\.\d{1,18})(?:[eE][+\-]?\d{1,3})?'
_QTY=re.compile(r'^('+NUM+r')\s*(.{0,45})$')
_ASK=re.compile(r'\b(?:what (?:is|are|was|will be|would be)|calculate|determine|find|compute|evaluate)\s+',re.I)
_PREFIX=re.compile(r'^(?:consider(?: that)?|suppose(?: that)?|assume(?: that)?|given(?: that)?|imagine(?: that)?)\s+',re.I)
_JOIN=re.compile(r'\s+(?:for|if|when|given that|in the case that)\s+',re.I)
@lru_cache(maxsize=256)
def separators(names):
    # 'and' within an attribute (e.g. angle between field and normal) is
    # not a field delimiter. Recognize only an explicitly named next role,
    # Unknown clauses are retained and subsequently rejected.
    aliases='|'.join(re.escape(n) for n in sorted(names,key=len,reverse=True))
    return re.compile(r'\s*(?:;|,\s*(?:and\s+)?|\band\s+(?=(?:(?:the|a|an)\s+)?(?:'+aliases+r')(?=\s|=|:))|\.(?=\s+[A-Za-z]))\s*',re.I)
_ART=re.compile(r'^(?:(?:a|an|the)\s+)',re.I)

def norm(s):
    return ' '.join(s.replace('−','-').replace('²','^2').replace('³','^3').replace('µ','μ').split())

def unit(s):
    return norm(s).replace(' / ','/').replace(' /','/').replace('/ ','/').strip()

def valid(v,r):
    if not isfinite(v) or abs(v)>1e90:return False
    c=r.constraint
    return (c=='any' or c=='positive' and v>0 or c=='nonnegative' and v>=0 or
            c=='probability' and 0<=v<=1 or c=='count' and 0<=v<=2**53-1 and v==int(v))

def convert(raw,role,*,target_unit=None):
    if not isinstance(raw,str):return None
    m=_QTY.fullmatch(norm(raw).strip())
    if not m:return None
    n,u=m.groups();u=unit(u)
    d=D[role.dimension]
    if not u and target_unit is not None:u=target_unit
    try:
        number=Decimal(n)
        v=float(number)
        rounding=float(Decimal(1).scaleb(number.as_tuple().exponent))/2
        if u in d.units:return v*d.units[u],abs(rounding*d.units[u]),u
        if u in d.affine:return v+d.affine[u],abs(rounding),u
    except (InvalidOperation,ArithmeticError,ValueError,OverflowError):pass
    return None

@lru_cache(maxsize=512)
def prefix_for(domain):
    return re.compile(r'^(?:(?:a|an|the)\s+)?'+re.escape(domain)+r'(?:\s+(?:has|with|is characterized by|having|is observed with)\s+|\s*[:;,]\s*|\.\s+)(.+)$',re.I)

@lru_cache(maxsize=2048)
def field_pattern(alias):
    return re.compile(r'^(?:the\s+|a\s+|an\s+)?'+re.escape(alias)+r'\s*(?:=|:|\bis\b|\bof\b|\bwas\b|\s)\s*(.+)$',re.I)

@lru_cache(maxsize=2048)
def reverse_pattern(alias):
    return re.compile(r'^(.+?)\s+(?:as|for)\s+(?:the\s+)?'+re.escape(alias)+r'$',re.I)

def observed(body,model):
    for domain in model.domains:
        m=prefix_for(domain).fullmatch(body)
        if not m:continue
        values={};trace=[];pieces=separators(tuple(n for r in model.fields.values() for n in r.names)).split(m[1]);good=True
        if len(pieces)!=len(model.fields):continue
        for piece in pieces:
            hits={}
            for key,role in model.fields.items():
                for alias in role.names:
                    match=field_pattern(alias).fullmatch(piece) or reverse_pattern(alias).fullmatch(piece)
                    if not match:continue
                    raw=match[1];r=convert(raw,role)
                    if r is None or not valid(r[0],role):continue
                    hits[key]=(r[0],raw,role.dimension)
            if len(hits)!=1:good=False;break
            key,(v,raw,d)=next(iter(hits.items()))
            if key in values:good=False;break
            values[key]=v; trace.append((key,v,raw,d))
        if good and set(values)==set(model.fields):
            return values,tuple(sorted(trace)),domain
    return None

def target(goal,model):
    goal=re.sub(r'^(?:(?:the|its|a|an|value of)\s+)+','',goal.strip(' .?!'),flags=re.I)
    goal=re.sub(r'\s*,?\s+(?:expressed|measured|reported|given) in\s+',' in ',goal,flags=re.I)
    goal=re.sub(r'\s*\(in ([^)]+)\)$',r' in \1',goal,flags=re.I)
    hits=[]
    for k,out in model.outputs.items():
        for a in out.role.names:
            m=re.fullmatch(re.escape(a)+r'(?:\s+in\s+(.+))?',goal,re.I)
            if not m:continue
            units=D[out.role.dimension].units
            u=unit(m[1]) if m[1] else None
            if u is not None and u.casefold()=='si units':u=D[out.role.dimension].si
            # Affine display conversion is safe only as the matching operation,
            # never as multiplication of a temperature difference.
            if u is not None and u not in units and u not in D[out.role.dimension].affine:continue
            hits.append((k,u))
    unique=set(hits)
    return next(iter(unique)) if len(unique)==1 else None

def relation_target(goal,model):
    goal=re.sub(r'^(?:(?:the|its)\s+)+','',goal.strip(' .?!'),flags=re.I)
    if not goal.casefold().startswith(('sign of ','relation of ','comparison of ','whether ')):return None
    hits=[]
    for key,out in model.outputs.items():
        for alias in out.role.names:
            a=r'(?:the |its )?'+re.escape(alias)
            m=re.fullmatch(r'(?:the )?sign of '+a,goal,re.I)
            if m:hits.append((key,'sign',0.0));continue
            m=re.fullmatch(r'(?:the )?(?:relation of|comparison of) '+a+r' (?:to|with) (.+)',goal,re.I)
            if m:
                ref=convert(m[1],out.role)
                if ref is not None and isfinite(ref[0]):hits.append((key,'compare',ref[0]))
                continue
            m=re.fullmatch(r'whether '+a+r' (?:is|would be) (greater than|less than|at least|at most|equal to|not equal to) (.+)',goal,re.I)
            if m:
                ref=convert(m[2],out.role)
                if ref is not None and isfinite(ref[0]):hits.append((key,m[1].casefold(),ref[0]))
    unique=set(hits)
    return next(iter(unique)) if len(unique)==1 else None

_RELATION_CHOICES={
 'greater':{'greater than','greater','higher','higher than','larger','larger than','above'},
 'less':{'less than','less','lower','lower than','smaller','smaller than','below'},
 'equal':{'equal to','equal','the same','same','unchanged'},
 'positive':{'positive','strictly positive'},'negative':{'negative','strictly negative'},'zero':{'zero','0'},
 'true':{'yes','true'},'false':{'no','false'},
}

def relation_decision(value, operation, reference):
    # Exact equal floats are permitted. Near equality without exact equality
    # remains uncertain, not evidence for either strict inequality or equality.
    if value==reference:cmp='equal'
    elif abs(value-reference)<=max(abs(value),abs(reference))*1e-12:return None
    else:cmp='greater' if value>reference else 'less'
    if operation=='compare':return cmp
    if operation=='sign':return {'greater':'positive','less':'negative','equal':'zero'}[cmp]
    predicates={
       'greater than':cmp=='greater','less than':cmp=='less','at least':cmp!='less',
       'at most':cmp!='greater','equal to':cmp=='equal','not equal to':cmp!='equal',
    }
    return 'true' if predicates[operation] else 'false'

def selected_relation(choices,decision):
    if not 2<=len(choices)<=26 or any(not isinstance(c,str) or len(c)>120 for c in choices):return None
    family=({'greater','less','equal'} if decision in {'greater','less','equal'} else
            {'positive','negative','zero'} if decision in {'positive','negative','zero'} else {'true','false'})
    values=[]
    for c in choices:
        cand=norm(c).casefold().strip(' .?!')
        match=[v for v in family if cand in _RELATION_CHOICES[v]]
        if len(match)!=1:return None
        values.append(match[0])
    if len(set(values))!=len(values):return None
    return values.index(decision) if decision in values else None

def views(q):
    asks=list(_ASK.finditer(q))
    if len(asks)!=1:return ()
    m=asks[0]
    def body(x):return _PREFIX.sub('',x.strip(' .?!,;:'))
    if m.start()>0:
        return ((body(q[:m.start()]),q[m.end():].strip()),) if q[m.start()-1] in ' .;:?!,' else ()
    rest=q[m.end():]
    return tuple((body(rest[j.end():]),rest[:j.start()].strip()) for j in _JOIN.finditer(rest))

def selected(choices,value,role,display):
    if not 2<=len(choices)<=26 or any(not isinstance(c,str) or len(c)>120 for c in choices):return None
    hits=[]
    for i,c in enumerate(choices):
        result=convert(c,role,target_unit=display)
        if result is None:return None
        n,precision,_=result
        if not isfinite(n):return None
        tolerance=max(abs(value)*1e-8, min(abs(value)*.015,precision),1e-12 if value==0 else 0)
        if abs(n-value)<=tolerance:hits.append(i)
    return hits[0] if len(hits)==1 else None

def find_scientific_natural_r34(question,choices):
    """Return the historical science reader tuple contract or no proposal."""
    if not isinstance(question,str) or not 12<=len(question)<=3200:return ()
    if not isinstance(choices,(tuple,list)):return ()
    q=norm(question).strip(' .?!')
    interpretations={}
    for body,goal in views(q):
        for model in MODELS:
            if not any(prefix_for(domain).fullmatch(body) for domain in model.domains):continue
            t=target(goal,model)
            rel=relation_target(goal,model)
            if t is None and rel is None:continue
            if t is not None and rel is not None:return ()
            read=observed(body,model)
            if read is None:continue
            values,witness,domain=read
            key,display=t if t is not None else (rel[0],None)
            interpretations[(model.name,key,display,rel,tuple(sorted(values.items())))]=(model,key,display,rel,values,witness,domain)
    if len(interpretations)!=1:return ()
    model,key,display,rel,values,witness,domain=next(iter(interpretations.values()))
    out=model.outputs[key]
    try:
        value=float(out.evaluate(values))
        if not valid(value,out.role):return ()
        if rel is None:
            i=selected(choices,value,out.role,display)
        else:
            decision=relation_decision(value,rel[1],rel[2])
            if decision is None:return ()
            i=selected_relation(choices,decision)
    except (ArithmeticError,ValueError,TypeError,OverflowError):return ()
    if i is None:return ()
    trace=('complete typed R44 scientific domain='+domain,
           *(f'observed {k}={raw} = {v:.17g} {D[d].si}' for k,v,raw,d in witness),
           'law='+out.formula,f'derived {key}={value:.17g} {D[out.role.dimension].si}')
    if rel is not None:
        return ((i,'natural_r34:'+model.name+':'+key+':relation',decision,'relation',trace+(f'relation {rel[1]} {rel[2]:.17g} {D[out.role.dimension].si}: {decision}',)),)
    return ((i,'natural_r34:'+model.name+':'+key,value,D[out.role.dimension].si,trace),)
