# SPDX-License-Identifier: Apache-2.0
"""Independent dimension-checked textbook science models.
Inputs and scoped assumptions come from questions, not candidates.  Mathematical
models are idealized educational models, not experimentally actionable protocols.
"""
import math
from .physics_model_support import Model, R, ANGLE, TIME, POWER, ANGULAR_RATE
from .extended_physical_support import solve_extended_models
from .quantity_laws import (_DIMLESS, _LENGTH, _MASS, _VOLUME, _DENSITY, _SPEED,
    _FREQUENCY, _ENERGY, _PRESSURE, _TEMPERATURE, _AMOUNT, _VOLTAGE, _CURRENT)
N=lambda *a:R(_DIMLESS,"1",*a)
P=lambda *a:R(_DIMLESS,"1",*a,domain="positive")
NN=lambda *a:R(_DIMLESS,"1",*a,domain="nonnegative")
Q=lambda *a:R(_DIMLESS,"1",*a,domain="probability")
COUNT=lambda *a:R(_DIMLESS,"1",*a,domain="count")
L=lambda *a:R(_LENGTH,"m",*a,domain="positive")
L0=lambda *a:R(_LENGTH,"m",*a,domain="nonnegative")
M=lambda *a:R(_MASS,"kg",*a,domain="positive")
VOL=lambda *a:R(_VOLUME,"m^3",*a,domain="positive")
AREA=lambda *a:R((0,2,0,0,0,0),"m^2",*a,domain="positive")
SPEED=lambda *a:R(_SPEED,"m/s",*a,domain="positive")
DENS=lambda *a:R(_DENSITY,"kg/m^3",*a,domain="positive")
T=lambda *a:R(TIME,"s",*a,domain="positive")
T0=lambda *a:R(TIME,"s",*a,domain="nonnegative")
FREQ=lambda *a:R(_FREQUENCY,"Hz",*a,domain="positive")
FREQ0=lambda *a:R(_FREQUENCY,"Hz",*a,domain="nonnegative")
ENERGY=lambda *a:R(_ENERGY,"J",*a)
PRESS=lambda *a:R(_PRESSURE,"Pa",*a,domain="positive")
TEMP=lambda *a:R(_TEMPERATURE,"K",*a,domain="positive")
MOL=lambda *a:R(_AMOUNT,"mol",*a,domain="nonnegative")
TH=lambda *a:R(ANGLE,"rad",*a)
CONC=lambda *a:R((0,-3,0,0,1,0),"mol/m^3",*a,domain="nonnegative")
MOLAL=lambda *a:R((-1,0,0,0,1,0),"mol/kg",*a,domain="nonnegative")
MOLENERGY=lambda *a:R((1,2,-2,0,-1,0),"J/mol",*a)
INTENSITY=lambda *a:R((1,0,-3,0,0,0),"W/m^2",*a,domain="nonnegative")
DIFF=lambda *a:R((0,2,-1,0,0,0),"m^2/s",*a,domain="positive")
CAP=lambda *a:R((-1,-2,4,0,0,2),"F",*a,domain="positive")
I=lambda *a:R(_CURRENT,"A",*a,domain="nonnegative")
V=lambda *a:R(_VOLTAGE,"V",*a)
PI=math.pi; C=299792458.; H=6.62607015e-34; E=1.602176634e-19; K=1.380649e-23
RG=8.31446261815324; F=96485.33212; G=6.67430e-11; EPS=8.8541878188e-12; MU=1.25663706212e-6

def ck(value,condition):
    if not condition:raise ValueError("model validity condition")
    return value

def model(name,scope,inputs,*outputs):
    return Model(name,(scope,) if isinstance(scope,str) else scope,inputs,
                 {key:(role,formula,op) for key,role,formula,op in outputs})

def ac(d):return (d['z2']-d['z1'])/(d['z2']+d['z1'])
def fresnel(d,pol):
    a,b,t=d['n1'],d['n2'],d['theta']
    if not 0<=t<PI/2:raise ValueError('incidence')
    st=a/b*math.sin(t)
    if st>=1:return 1.
    x,y=math.cos(t),math.sqrt(1-st*st)
    return ((a*x-b*y)/(a*x+b*y))**2 if pol=='s' else ((b*x-a*y)/(b*x+a*y))**2

def lens(d):
    if not 0<d['Dl']<d['Ds'] or not 0<d['Dls']<=d['Ds']:raise ValueError('distance order')
    return math.sqrt(4*G*d['M']*d['Dls']/(C*C*d['Dl']*d['Ds']))
def cap(d):return ck(4*PI*EPS*d['er']*d['a']*d['b']/(d['b']-d['a']),d['b']>d['a'])
def finesse(d):
    if not 0<d['R']<1:raise ValueError('finite linewidth')
    return PI/(2*math.asin((1-d['R'])/(2*math.sqrt(d['R']))))
def beta(d):return ck(d['beta'],abs(d['beta'])<1)
def isco(d):return 6*G*d['M']/C**2
Z=lambda *a:R((1,-2,-1,0,0,0),'kg/m^2/s',*a,domain='positive')
PHYSICS=(
 model('acoustic_normal_interface_coefficients','normal incidence acoustic impedance interface between lossless media',{'z1':Z('incident acoustic impedance','Z1'),'z2':Z('transmitted acoustic impedance','Z2')},
 ('r',N('pressure reflection coefficient'),'r=(Z2-Z1)/(Z2+Z1)',ac),('R',Q('intensity reflection coefficient'),'R=r^2',lambda d:ac(d)**2),('T',Q('intensity transmission coefficient'),'T=1-R',lambda d:1-ac(d)**2)),
 model('plane_acoustic_rms_intensity','lossless progressive plane sound wave using rms pressure',{'p':PRESS('rms acoustic pressure','prms'),'rho':DENS('medium density','rho'),'c':SPEED('sound speed','c')},('I',INTENSITY('sound intensity'),'I=p_rms^2/(rho*c)',lambda d:d['p']**2/(d['rho']*d['c']))),
 model('diffuse_room_reverberation','diffuse sound field reverberation by Sabine model',{'V':VOL('room volume','V'),'A':AREA('equivalent absorption area','A'),'c':SPEED('sound speed','c')},('T',T('reverberation time','T60'),'T60=24 ln(10) V/(c A)',lambda d:24*math.log(10)*d['V']/(d['c']*d['A']))),
 model('damped_oscillator_log_decrement','underdamped linear oscillator successive peaks one cycle apart',{'ratio':P('previous to next peak amplitude ratio','amplitude ratio')},('delta',N('logarithmic decrement'),'delta=ln(A1/A2)',lambda d:ck(math.log(d['ratio']),d['ratio']>1)),('zeta',Q('damping ratio'),'zeta=delta/sqrt(4 pi^2+delta^2)',lambda d:ck(math.log(d['ratio'])/math.hypot(2*PI,math.log(d['ratio'])),d['ratio']>1))),
 model('fraunhofer_single_slit_minimum','Fraunhofer single slit diffraction minimum',{'a':L('slit width','a'),'lam':L('wavelength','lambda'),'m':COUNT('minimum order','m')},('theta',TH('minimum angle'),'sin(theta)=m lambda/a',lambda d:math.asin(d['m']*d['lam']/d['a']))),
 model('diffraction_grating_resolving_power','ideal uniformly illuminated diffraction grating resolving power',{'m':COUNT('diffraction order','m'),'n':COUNT('illuminated groove count','N'),'lam':L('central wavelength','lambda')},('R',P('resolving power'),'R=mN',lambda d:d['m']*d['n']),('delta',L('minimum resolvable wavelength separation'),'delta=lambda/(mN)',lambda d:d['lam']/(d['m']*d['n']))),
 model('lossless_oblique_fresnel','oblique incidence at planar nonmagnetic dielectric interface',{'n1':P('incident refractive index','n1'),'n2':P('transmitted refractive index','n2'),'theta':TH('incident angle','theta')},('Rs',Q('s polarized power reflectance'),'Fresnel Rs',lambda d:fresnel(d,'s')),('Rp',Q('p polarized power reflectance'),'Fresnel Rp',lambda d:fresnel(d,'p')),('R',Q('unpolarized power reflectance'),'R=(Rs+Rp)/2',lambda d:(fresnel(d,'s')+fresnel(d,'p'))/2)),
 model('michelson_optics_mirror_displacement','ideal Michelson interferometer single mirror motion in vacuum',{'x':L0('mirror displacement','x'),'lam':L('vacuum wavelength','lambda')},('N',NN('fringe count change'),'N=2x/lambda',lambda d:2*d['x']/d['lam']),('phase',TH('optical phase change'),'phase=4 pi x/lambda',lambda d:4*PI*d['x']/d['lam'])),
 model('airy_fabry_perot_finesse','lossless symmetric Fabry Perot Airy resonance with identical mirrors',{'R':Q('mirror intensity reflectance','R')},('F',P('finesse'),'finesse=pi/[2 asin((1-R)/(2 sqrt R))]',finesse)),
 model('relativistic_aberration_cosine','special relativistic aberration for boost along positive axis',{'beta':N('signed dimensionless boost speed','beta'),'cos':N('source frame direction cosine','cos_theta')},('cos',N('boosted frame direction cosine'),"cos(theta')=(cos(theta)-beta)/(1-beta cos(theta))",lambda d:ck((d['cos']-beta(d))/(1-d['beta']*d['cos']),abs(d['cos'])<=1))),
 model('transverse_emitter_doppler','transverse relativistic Doppler observed perpendicular motion in observer frame',{'beta':Q('dimensionless emitter speed','beta'),'f':FREQ('rest frequency','f0')},('f',FREQ('observed frequency'),'f=f0 sqrt(1-beta^2)',lambda d:d['f']*math.sqrt(1-beta(d)**2))),
 model('thin_point_gravitational_lens_einstein_angle','small angle thin gravitational point lens aligned source',{'M':M('lens mass','M'),'Dl':L('observer lens angular diameter distance','Dl'),'Ds':L('observer source angular diameter distance','Ds'),'Dls':L('lens source angular diameter distance','Dls')},('theta',TH('Einstein angular radius'),'theta_E=sqrt(4GM Dls/(c^2 Dl Ds))',lens)),
 model('schwarzschild_innermost_stable_circular_orbit','Schwarzschild test particle innermost stable circular orbit',{'M':M('central mass','M')},('r',L('innermost stable circular orbit radius','ISCO radius'),'r_ISCO=6GM/c^2',isco),('f',FREQ('orbital frequency at infinity'),'f=(GM/r_ISCO^3)^0.5/(2 pi)',lambda d:math.sqrt(G*d['M']/isco(d)**3)/(2*PI))),
 model('uniform_isothermal_jeans_model','Newtonian uniform isothermal self gravitating medium Jeans model',{'rho':DENS('mass density','rho'),'cs':SPEED('isothermal sound speed','cs')},('lambda',L('Jeans wavelength'),'lambda_J=cs sqrt(pi/(G rho))',lambda d:d['cs']*math.sqrt(PI/(G*d['rho']))),('M',M('Jeans mass for sphere of radius half Jeans wavelength'),'M_J=(pi/6) rho lambda_J^3',lambda d:PI/6*d['rho']*(d['cs']*math.sqrt(PI/(G*d['rho'])))**3)),
 model('steady_supersonic_mach_cone','uniform supersonic motion through fluid Mach cone',{'v':SPEED('object speed','v'),'c':SPEED('sound speed','c')},('theta',TH('Mach cone half angle'),'sin(mu)=c/v',lambda d:ck(math.asin(d['c']/d['v']),d['v']>d['c']))),
 model('concentric_dielectric_spherical_capacitor','ideal concentric spherical capacitor with uniform dielectric',{'a':L('inner sphere radius','a'),'b':L('outer shell inner radius','b'),'er':P('relative permittivity','er')},('C',CAP('capacitance'),'C=4 pi eps0 er ab/(b-a)',cap)),
 model('ideal_thin_toroid_field','ideal thin toroidal solenoid approximation at specified radius',{'N':COUNT('turn count','N'),'I':I('current','I'),'r':L('radial distance','r'),'mur':P('relative permeability','mur')},('B',R((1,0,-2,0,0,-1),'T','magnetic flux density'),'B=mu0 mur N I/(2 pi r)',lambda d:MU*d['mur']*d['N']*d['I']/(2*PI*d['r']))),
 model('ideal_parallel_plate_casimir_pressure','zero temperature ideal conducting parallel plate Casimir model',{'a':L('plate separation','a')},('P',PRESS('attractive pressure magnitude'),'P=pi^2 hbar c/(240 a^4)',lambda d:PI*H*C/(480*d['a']**4))),
 model('poisson_charge_shot_noise','independent elementary charge Poisson shot noise one sided spectrum',{'I':I('mean current','I'),'B':FREQ('noise bandwidth','B')},('i',I('rms current fluctuation'),'i_rms=sqrt(2 e I B)',lambda d:math.sqrt(2*E*d['I']*d['B']))),
 model('thermal_diffusion_dimensionless_time','constant thermal diffusivity characteristic diffusion time scaling',{'a':DIFF('thermal diffusivity','alpha'),'L':L('characteristic length','L'),'t':T('elapsed time','t')},('Fo',NN('Fourier number'),'Fo=alpha t/L^2',lambda d:d['a']*d['t']/d['L']**2),('tau',T('characteristic thermal diffusion time'),'tau=L^2/alpha',lambda d:d['L']**2/d['a'])),
)

def vle(d):return d['x']*d['p1']+(1-d['x'])*d['p2']
def partition(d):return d['V2']*d['D']/(d['V1']+d['V2']*d['D'])
def mix(d):
    ns=(d['n1'],d['n2']);n=sum(ns)
    if n<=0:raise ValueError('empty system')
    return RG*d['T']*sum(x*math.log(x/n) for x in ns if x)
CHEMISTRY=(
 model('dilute_solution_freezing_point','ideal dilute solution freezing point depression',{'k':R((1,0,0,1,-1,0),'K kg/mol','cryoscopic constant','Kf',domain='positive'),'m':MOLAL('solute molality','m'),'i':P("van't Hoff factor",'i')},('dT',R(_TEMPERATURE,'K','freezing point depression','temperature decrease'),'delta Tf=i Kf m',lambda d:d['i']*d['k']*d['m'])),
 model('dilute_solution_boiling_point','ideal dilute solution boiling point elevation',{'k':R((1,0,0,1,-1,0),'K kg/mol','ebullioscopic constant','Kb',domain='positive'),'m':MOLAL('solute molality','m'),'i':P("van't Hoff factor",'i')},('dT',R(_TEMPERATURE,'K','boiling point elevation','temperature increase'),'delta Tb=i Kb m',lambda d:d['i']*d['k']*d['m'])),
 model('ideal_dilute_osmotic_solution',"ideal dilute noninteracting solute van't Hoff osmotic pressure",{'c':CONC('solute molar concentration','c'),'T':TEMP('absolute temperature','T'),'i':P("van't Hoff factor",'i')},('Pi',PRESS('osmotic pressure'),'Pi=i c R T',lambda d:d['i']*d['c']*RG*d['T'])),
 model('binary_raoult_vapor_equilibrium','ideal binary liquid vapor equilibrium Raoult model',{'x':Q('liquid mole fraction of component one','x1'),'p1':PRESS('pure component one vapor pressure','p1'),'p2':PRESS('pure component two vapor pressure','p2')},('p',PRESS('total vapor pressure'),'p=x1 p1+(1-x1)p2',vle),('y',Q('vapor mole fraction of component one','y1'),'y1=x1 p1/p',lambda d:d['x']*d['p1']/vle(d))),
 model('henry_pressure_mole_fraction','ideal dilute Henry law with pressure per mole fraction convention',{'H':PRESS('Henry pressure constant','H'),'x':Q('dissolved mole fraction','x')},('p',PRESS('equilibrium gas partial pressure'),'p=H x',lambda d:d['H']*d['x'])),
 model('abstract_two_phase_partition_mass_fraction','equilibrium two phase partition with concentration ratio phase two to phase one',{'D':NN('partition ratio','D'),'V1':VOL('phase one volume','V1'),'V2':VOL('phase two volume','V2')},('f2',Q('phase two solute fraction'),'f2=D V2/(V1+D V2)',partition),('f1',Q('phase one solute fraction'),'f1=1-f2',lambda d:1-partition(d))),
 model('constant_enthalpy_van_t_hoff',"equilibrium van't Hoff relation with temperature independent reaction enthalpy",{'K1':P('initial equilibrium constant','K1'),'H':MOLENERGY('reaction enthalpy','deltaH'),'T1':TEMP('initial absolute temperature','T1'),'T2':TEMP('final absolute temperature','T2')},('K2',P('final equilibrium constant'),'ln(K2/K1)=-deltaH/R (1/T2-1/T1)',lambda d:d['K1']*math.exp(-d['H']/RG*(1/d['T2']-1/d['T1'])))),
 model('activity_chemical_potential_difference','chemical potential difference at fixed temperature and standard state',{'T':TEMP('absolute temperature','T'),'a1':P('first dimensionless activity','a1'),'a2':P('second dimensionless activity','a2')},('mu',MOLENERGY('second minus first chemical potential'),'delta mu=RT ln(a2/a1)',lambda d:RG*d['T']*math.log(d['a2']/d['a1']))),
 model('ideal_concentration_cell_cation','reversible ideal cation concentration cell with side two potential minus side one',{'T':TEMP('absolute temperature','T'),'z':COUNT('cation charge number','z'),'a1':P('side one activity','a1'),'a2':P('side two activity','a2')},('E',V('side two minus side one potential'),'E=RT/(zF) ln(a2/a1)',lambda d:RG*d['T']/(d['z']*F)*math.log(d['a2']/d['a1']))),
 model('debye_huckel_limiting_activity','Debye Huckel limiting law with dimensionless normalized ionic strength',{'A':P('Debye Huckel coefficient','A'),'z':N('signed ionic charge number','z'),'I':NN('normalized ionic strength','I')},('g',P('activity coefficient'),'log10 gamma=-A z^2 sqrt(I)',lambda d:10**(-d['A']*d['z']**2*math.sqrt(d['I'])))),
 model('davies_normalized_activity','Davies equation with dimensionless normalized ionic strength',{'A':P('Debye Huckel coefficient','A'),'z':N('signed ionic charge number','z'),'I':NN('normalized ionic strength','I')},('g',P('activity coefficient'),'log10 gamma=-A z^2 (sqrt(I)/(1+sqrt(I))-0.3I)',lambda d:ck(10**(-d['A']*d['z']**2*(math.sqrt(d['I'])/(1+math.sqrt(d['I']))-.3*d['I'])),d['I']<=.5))),
 model('nonreacting_gibbs_phase_rule','nonreacting unrestricted equilibrium Gibbs phase rule',{'C':COUNT('independent component count','C'),'P':COUNT('phase count','P')},('F',NN('degrees of freedom'),'F=C-P+2',lambda d:ck(d['C']-d['P']+2,d['P']<=d['C']+2))),
 model('langmuir_equilibrium_surface_coverage','ideal independent identical adsorption sites Langmuir model',{'x':NN('dimensionless equilibrium pressure binding product','Kp')},('theta',Q('fractional site occupancy','surface coverage'),'theta=Kp/(1+Kp)',lambda d:d['x']/(1+d['x']))),
 model('freundlich_normalized_isotherm','empirical Freundlich isotherm in normalized dimensionless units',{'K':P('normalized scale coefficient','K'),'c':NN('normalized concentration','c'),'n':P('Freundlich exponent denominator','n')},('q',NN('normalized uptake'),'q=K c^(1/n)',lambda d:d['K']*d['c']**(1/d['n']))),
 model('eyring_unit_transmission_rate_constant','ideal transition state theory Eyring rate with unit transmission coefficient',{'G':MOLENERGY('Gibbs activation energy','deltaG'),'T':TEMP('absolute temperature','T')},('k',FREQ('unimolecular rate constant'),'k=(k_B T/h) exp(-deltaG/(RT))',lambda d:ck(K*d['T']/H*math.exp(-d['G']/(RG*d['T'])),d['G']>=0))),
 model('normalized_graham_effusion_rate_ratio','ideal molecular effusion Graham law at equal temperatures',{'M1':R((1,0,0,0,-1,0),'kg/mol','first molar mass','M1',domain='positive'),'M2':R((1,0,0,0,-1,0),'kg/mol','second molar mass','M2',domain='positive')},('ratio',P('first to second effusion rate ratio'),'r1/r2=sqrt(M2/M1)',lambda d:math.sqrt(d['M2']/d['M1']))),
 model('diffusive_mobility_einstein','Einstein diffusion mobility relation for charged Brownian carrier',{'D':DIFF('diffusion coefficient','D'),'T':TEMP('absolute temperature','T'),'z':COUNT('absolute charge number','z')},('mu',R((-1,0,2,0,0,1),'m^2/V/s','electrical mobility magnitude'),'mu=z e D/(k_B T)',lambda d:d['z']*E*d['D']/(K*d['T']))),
 model('stern_volmer_dynamic_quenching','pure dynamic Stern Volmer fluorescence with dimensionless quenching product',{'x':NN('dimensionless Stern Volmer quenching product','KSVQ')},('ratio',P('unquenched to quenched intensity ratio'),'I0/I=1+KSV[Q]',lambda d:1+d['x']),('relative',Q('quenched to unquenched relative intensity'),'I/I0=1/(1+KSV[Q])',lambda d:1/(1+d['x']))),
 model('fluorescence_competing_decay_rates','single excited state fluorescence with radiative and nonradiative rates only',{'kr':FREQ0('radiative decay rate','kr'),'kn':FREQ0('nonradiative decay rate','knr')},('phi',Q('fluorescence quantum yield'),'phi=kr/(kr+knr)',lambda d:d['kr']/(d['kr']+d['kn'])),('tau',T('excited state lifetime'),'tau=1/(kr+knr)',lambda d:1/(d['kr']+d['kn']))),
 model('forster_distance_transfer_probability','ideal single donor acceptor Forster resonance energy transfer',{'r':L('donor acceptor distance','r'),'R0':L('Forster radius','R0')},('E',Q('energy transfer efficiency'),'E=1/[1+(r/R0)^6]',lambda d:1/(1+(d['r']/d['R0'])**6))),
 model('born_dielectric_solvation_sphere','continuum Born solvation of spherical ion from vacuum into dielectric',{'z':N('signed ionic charge number','z'),'r':L('ionic radius','r'),'er':P('relative permittivity','er')},('G',ENERGY('single ion solvation energy'),'G=-(z e)^2/(8 pi eps0 r)(1-1/er)',lambda d:ck(-(d['z']*E)**2/(8*PI*EPS*d['r'])*(1-1/d['er']),d['er']>=1))),
 model('ideal_distinct_gas_mixing','mixing two ideal gases initially distinct at fixed temperature and pressure',{'n1':MOL('first gas amount','n1'),'n2':MOL('second gas amount','n2'),'T':TEMP('absolute temperature','T')},('G',ENERGY('Gibbs energy change of mixing'),'G=RT sum(n_i ln x_i)',mix)),
)

def inbred(d,which):
    p=d['p'];q=1-p;f=d['F'];return {'AA':p*p+f*p*q,'Aa':2*p*q*(1-f),'aa':q*q+f*p*q}[which]
def ld(d):
    p,q,f=d['pA'],d['pB'],d['pAB']
    if not max(0.,p+q-1)<=f<=min(p,q):raise ValueError('inconsistent frequencies')
    return f-p*q

def competition(d,key):
    a,b,K1,K2=d['a'],d['b'],d['K1'],d['K2'];det=1-a*b
    if abs(det)<1e-12:raise ValueError('singular competition')
    x,y=(K1-a*K2)/det,(K2-b*K1)/det
    if x<=0 or y<=0:raise ValueError('nonpositive coexistence')
    return x if key=='N1' else y
BIOLOGY=(
 model('biallelic_inbreeding_genotypes','biallelic diploid genotype frequencies with inbreeding coefficient',{'p':Q('dominant allele frequency','p'),'F':Q('inbreeding coefficient','F')},('AA',Q('dominant homozygote frequency'),'P(AA)=p^2+Fpq',lambda d:inbred(d,'AA')),('Aa',Q('heterozygote frequency'),'P(Aa)=2pq(1-F)',lambda d:inbred(d,'Aa')),('aa',Q('recessive homozygote frequency'),'P(aa)=q^2+Fpq',lambda d:inbred(d,'aa'))),
 model('wright_fst_heterozygosity','Wright fixation index from total and mean subpopulation heterozygosity',{'Ht':Q('total heterozygosity','Ht'),'Hs':Q('mean within population heterozygosity','Hs')},('Fst',Q('fixation index Fst'),'Fst=(Ht-Hs)/Ht',lambda d:ck((d['Ht']-d['Hs'])/d['Ht'],0<d['Ht'] and d['Hs']<=d['Ht']))),
 model('effective_size_unequal_sex_counts','ideal diploid unequal breeding sex count effective population model',{'Nm':COUNT('breeding male count','Nm'),'Nf':COUNT('breeding female count','Nf')},('Ne',P('effective population size'),'Ne=4Nm Nf/(Nm+Nf)',lambda d:4*d['Nm']*d['Nf']/(d['Nm']+d['Nf']))),
 model('wright_fisher_single_generation_variance','neutral diploid Wright Fisher sampling one generation',{'p':Q('parental allele frequency','p'),'N':COUNT('diploid population size','N')},('var',NN('offspring allele frequency variance'),"Var(p')=p(1-p)/(2N)",lambda d:d['p']*(1-d['p'])/(2*d['N'])),('H',Q('expected heterozygosity next generation'),"H'=2p(1-p)(1-1/(2N))",lambda d:2*d['p']*(1-d['p'])*(1-1/(2*d['N'])))),
 model('neutral_heterozygosity_drift_generations','neutral finite diploid Wright Fisher heterozygosity decay without mutation',{'H':Q('initial heterozygosity','H0'),'N':COUNT('effective diploid population size','Ne'),'t':NN('generation count','t')},('H',Q('final expected heterozygosity'),'H_t=H0(1-1/(2Ne))^t',lambda d:ck(d['H']*(1-1/(2*d['N']))**d['t'],d['t'].is_integer()))),
 model('biallelic_two_locus_disequilibrium','biallelic two locus haplotype linkage disequilibrium',{'pA':Q('allele A frequency','pA'),'pB':Q('allele B frequency','pB'),'pAB':Q('haplotype AB frequency','pAB')},('D',N('linkage disequilibrium coefficient','D'),'D=pAB-pA pB',ld),('r2',Q('squared allelic correlation','r squared'),'r^2=D^2/[pA(1-pA)pB(1-pB)]',lambda d:ld(d)**2/(d['pA']*(1-d['pA'])*d['pB']*(1-d['pB'])))),
 model('linkage_disequilibrium_recombination_decay','random mating two locus disequilibrium decay by recombination alone',{'D':N('initial linkage disequilibrium coefficient','D0'),'r':Q('recombination fraction','r'),'t':NN('generation count','t')},('D',N('final linkage disequilibrium coefficient'),'D_t=D0(1-r)^t',lambda d:ck(d['D']*(1-d['r'])**d['t'],d['t'].is_integer() and d['r']<=.5 and abs(d['D'])<=.25))),
 model('additive_narrow_sense_heritability','additive variance narrow sense heritability decomposition',{'Va':NN('additive genetic variance','VA'),'Vp':P('phenotypic variance','VP')},('h',Q('narrow sense heritability'),'h^2=VA/VP',lambda d:ck(d['Va']/d['Vp'],d['Va']<=d['Vp']))),
 model('quantitative_trait_breeders_equation','single generation additive quantitative trait breeder equation',{'h':Q('narrow sense heritability','h2'),'S':N('selection differential','S')},('R',N('predicted response to selection'),'R=h^2 S',lambda d:d['h']*d['S'])),
 model('haldane_genetic_map_distance','Haldane genetic map model with independent crossovers',{'r':Q('recombination fraction','r')},('m',NN('genetic map distance','morgan genetic map distance'),'m=-ln(1-2r)/2',lambda d:ck(-.5*math.log1p(-2*d['r']),d['r']<.5)),('cm',NN('centimorgan genetic map distance'),'cM=-50 ln(1-2r)',lambda d:ck(-50*math.log1p(-2*d['r']),d['r']<.5))),
 model('kosambi_genetic_map_distance','Kosambi genetic map mapping function',{'r':Q('recombination fraction','r')},('m',NN('genetic map distance','morgan genetic map distance'),'m=ln((1+2r)/(1-2r))/4',lambda d:ck(math.atanh(2*d['r'])/2,d['r']<.5)),('cm',NN('centimorgan genetic map distance'),'cM=25 ln((1+2r)/(1-2r))',lambda d:ck(50*math.atanh(2*d['r']),d['r']<.5))),
 model('lotka_volterra_positive_coexistence','classical Lotka Volterra predator prey coexistence equilibrium',{'a':FREQ('intrinsic prey growth rate','a'),'b':FREQ('predation rate coefficient per predator count','b'),'c':FREQ('predator mortality rate','c'),'e':FREQ('predator increase coefficient per prey count','e')},('x',P('equilibrium prey count'),'x*=c/e',lambda d:d['c']/d['e']),('y',P('equilibrium predator count'),'y*=a/b',lambda d:d['a']/d['b']),('w',R(ANGULAR_RATE,'rad/s','small oscillation angular frequency'),'omega=sqrt(ac)',lambda d:math.sqrt(d['a']*d['c']))),
 model('holling_type_two_functional_response','Holling type two consumption functional response',{'a':FREQ('attack coefficient per prey count','a'),'N':NN('prey count','N'),'h':T('handling time','h')},('f',FREQ('consumption rate per predator'),'f=aN/(1+ahN)',lambda d:d['a']*d['N']/(1+d['a']*d['h']*d['N']))),
 model('holling_type_three_functional_response','Holling type three consumption functional response with squared prey abundance',{'a':FREQ('attack coefficient per squared prey count','a'),'N':NN('prey count','N'),'h':T('handling time','h')},('f',FREQ('consumption rate per predator'),'f=aN^2/(1+ahN^2)',lambda d:d['a']*d['N']**2/(1+d['a']*d['h']*d['N']**2))),
 model('finite_habitat_colonization_extinction','Levins mean field patch occupancy model',{'c':FREQ('colonization rate coefficient','c'),'e':FREQ('local extinction rate coefficient','e')},('p',Q('stable equilibrium occupied patch fraction'),'p*=max(0,1-e/c)',lambda d:max(0.,1-d['e']/d['c']))),
 model('two_species_continuous_competition_equilibrium','two species Lotka Volterra logistic competition positive coexistence equilibrium',{'K1':P('species one carrying capacity','K1'),'K2':P('species two carrying capacity','K2'),'a':NN('species two effect on species one coefficient','alpha'),'b':NN('species one effect on species two coefficient','beta')},('N1',P('equilibrium species one count'),'N1=(K1-alpha K2)/(1-alpha beta)',lambda d:competition(d,'N1')),('N2',P('equilibrium species two count'),'N2=(K2-beta K1)/(1-alpha beta)',lambda d:competition(d,'N2'))),
 model('ideal_island_species_equilibrium','linear island biogeography immigration extinction model',{'P':COUNT('mainland species pool count','P'),'i':FREQ('per unoccupied species immigration rate','i'),'e':FREQ('per present species extinction rate','e')},('S',NN('equilibrium expected species richness'),'S*=i P/(i+e)',lambda d:d['i']*d['P']/(d['i']+d['e']))),
 model('abstract_allometric_scaling_comparison','general allometric power law two positive body masses',{'m1':M('first body mass','m1'),'m2':M('second body mass','m2'),'b':N('allometric exponent','b')},('ratio',P('second to first trait ratio'),'trait ratio=(m2/m1)^b',lambda d:(d['m2']/d['m1'])**d['b'])),
 model('single_compartment_constitutive_molecular_turnover','abstract constant production first order molecular turnover model',{'s':R((0,0,-1,0,1,0),'mol/s','constant production rate','s',domain='nonnegative'),'k':FREQ('first order removal rate constant','k')},('n',MOL('steady state molecular amount'),'n*=s/k',lambda d:d['s']/d['k']),('tau',T('relaxation time'),'tau=1/k',lambda d:1/d['k'])),
 model('ideal_buffered_population_logistic_growth_time','constant carrying capacity logistic population relaxation from positive initial count',{'N0':P('initial population count','N0'),'K':P('carrying capacity','K'),'r':FREQ('intrinsic growth rate','r'),'t':T0('elapsed time','t')},('N',P('final population count'),'N(t)=K/[1+(K/N0-1) exp(-rt)]',lambda d:d['K']/(1+(d['K']/d['N0']-1)*math.exp(-d['r']*d['t'])))),
 model('poisson_random_quadrats_species_presence','homogeneous Poisson event abundance in sampling quadrat',{'mu':NN('expected individuals per quadrat','mu')},('empty',Q('probability of empty quadrat'),'P(X=0)=exp(-mu)',lambda d:math.exp(-d['mu'])),('present',Q('probability of occupied quadrat'),'P(X>=1)=1-exp(-mu)',lambda d:-math.expm1(-d['mu']))),
 model('genealogical_relatedness_through_independent_paths','single unambiguous additive common ancestor pedigree path model',{'n1':NN('first individual meiosis count','n1'),'n2':NN('second individual meiosis count','n2'),'F':Q('common ancestor inbreeding coefficient','F')},('phi',Q('kinship coefficient contribution'),'phi=(1+F)/2^(n1+n2+1)',lambda d:ck((1+d['F'])*2**(-d['n1']-d['n2']-1),d['n1'].is_integer() and d['n2'].is_integer() and d['n1']+d['n2']>0))),
)
MODELS=(*PHYSICS,*CHEMISTRY,*BIOLOGY)

def find_scientific_scalar_models_r28(question,choices):
    return solve_extended_models(MODELS,question,choices)
