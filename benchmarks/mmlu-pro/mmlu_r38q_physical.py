# SPDX-License-Identifier: Apache-2.0
"""Independent physics and engineering calculation families with complete assumptions."""
from mmlu_r38q_support import *
MODELS=[]
def add(*a):MODELS.append(declare(*a))

def stress_invariants(s):
    sym_matrix(s)
    if len(s)!=3:raise ValueError("three dimensional stress tensor")
    hydro=sum(s[i][i] for i in range(3))/3
    d=tuple(tuple(s[i][j]-(hydro if i==j else 0) for j in range(3)) for i in range(3))
    j2=sum(x*x for row in d for x in row)/2
    return hydro,d,j2,sqrt(3*j2)
add("symmetric three dimensional stress tensor in consistent stress units",
    {"s":Mx("stress tensor matrix|stress tensor")},
    "stress_deviatoric_invariants","Subtract one third trace from diagonal; compute deviatoric second invariant and von Mises stress.",stress_invariants,
    ("hydrostatic mean stress",("deviatoric stress tensor","matrix"),"deviatoric second invariant",("von mises equivalent stress","number",True)))

def strain_transverse(e,nu):
    between(nu,F(-1),F(1,2))
    return -nu*e,e*(1-2*nu)
add("isotropic material under uniaxial small strain with traction free sides",
    {"e":S("longitudinal strain|axial strain"),"nu":S("poisson ratio|poisson coefficient")},
    "poisson_transverse_volumetric","Lateral strain is negative Poisson ratio times axial strain for both free transverse axes.",strain_transverse,
    ("each transverse strain","volumetric strain"))

def beam_many(l,x,p):
    positive(l);same_length(x,p);between(min(x),0,l);between(max(x),0,l)
    r=sum(t*f for t,f in zip(x,p))/l;a=sum(p)-r
    # Signed load direction, sagging moment positive.
    moments=tuple(a*t-sum(f*(t-u) for u,f in zip(x,p) if u<t) for t in sorted(set(x)|{F(0),l}))
    return a,r,max(moments),min(moments)
add("simply supported uniform span beam with signed downward concentrated loads in consistent units",
    {"l":S("span length|beam length"),"x":V("load position vector from left support|load positions"),"p":V("signed downward load vector|downward loads")},
    "multi_point_beam_static","Balance vertical forces and moments, then evaluate moment extrema at piecewise-linear breakpoints.",beam_many,
    ("left support reaction","right support reaction","maximum bending moment","minimum bending moment"))

def generator(e,r,load):
    nonnegative(r);positive(load);i=e/(r+load)
    return i,i*load,i*i*load,i*i*r
add("dc voltage source with series internal resistance and resistive load in consistent electrical units",
    {"e":S("open circuit voltage|source voltage"),"r":S("internal resistance"),"load":S("load resistance")},
    "source_load_power","Use total series resistance and distinguish terminal voltage, delivered power and internal loss.",generator,
    ("load current","terminal voltage","power delivered to load","internal lost power"))

def transformer(z,vs,np,ns):
    np=integer(np,1,10**8);ns=integer(ns,1,10**8);positive(z);a=F(np,ns)
    return vs/a,z*a*a,vs/(z*a*a),(vs/a)/z
add("ideal step transformer with resistive secondary load and specified primary voltage",
    {"z":S("secondary load resistance|load resistance"),"vs":S("primary voltage"),"np":S("primary turn count|primary turns"),"ns":S("secondary turn count|secondary turns")},
    "transformer_reflected_load","Ideal turns ratio scales secondary voltage, reflects impedance by squared ratio and conserves power.",transformer,
    ("secondary voltage","reflected primary resistance","primary current","secondary current"))

def rlc_parallel(r,xl,xc,v):
    positive(r,xl,xc)
    g=1/r;b=1/xc-1/xl
    m=sqrt(g*g+b*b)
    return g,b,v*v*g,v*v*(-b),v*m
add("parallel sinusoidal resistor inductor capacitor branches with rms voltage and reactance magnitudes",
    {"r":S("resistance"),"xl":S("inductive reactance magnitude|inductive reactance"),"xc":S("capacitive reactance magnitude|capacitive reactance"),"v":S("rms voltage")},
    "parallel_rlc_admittance","Sum signed susceptances separately; real and reactive power follow from RMS voltage.",rlc_parallel,
    ("equivalent admittance real part","equivalent admittance imaginary part","real power","inductive positive reactive power",("rms current magnitude","number",True)))

def cylinder_wall(ri,ro,k,length,delta):
    positive(ri,ro,k,length);between(ri,0,ro)
    if ri==ro:raise ValueError("zero thickness")
    r=math.log(float(ro/ri))/(2*math.pi*float(k*length))
    return r,float(delta)/r
add("steady radial cylindrical wall with fixed surface temperature difference and constant conductivity",
    {"ri":S("inner radius"),"ro":S("outer radius"),"k":S("thermal conductivity"),"length":S("cylinder length|length"),"delta":S("inner minus outer temperature difference")},
    "cylinder_radial_conduction","Integrate Fourier radial heat flow using cylindrical area.",cylinder_wall,
    (("radial thermal resistance","number",True),("outward heat transfer rate","number",True)))

def slab_generation(q,k,l,temp):
    positive(k,l);nonnegative(q)
    return temp+q*l*l/(2*k),q*l
add("symmetric steady planar slab with uniform volumetric heat generation and equal fixed surface temperatures",
    {"q":S("volumetric heat generation rate|heat generation density"),"k":S("thermal conductivity"),"l":S("half thickness"),"temp":S("surface temperature")},
    "slab_generation_centerline","Solve symmetric conduction with zero gradient at center and prescribed temperature at half thickness.",slab_generation,
    ("centerline temperature","outward heat flux per face"))

def otto(r,k,q):
    positive(r);between(k,1,3)
    if r<=1 or k<=1 or q<0:raise ValueError("ideal cycle range")
    eta=1-float(r)**(1-float(k))
    return eta,float(q)*eta,float(q)*(1-eta)
add("air standard otto cycle with constant heat capacity ratio",{"r":S("compression ratio"),"k":S("specific heat ratio|heat capacity ratio"),"q":S("heat input")},
    "otto_cycle_efficiency","Use isentropic compression ratio; work is net heat input minus rejection.",otto,
    (("thermal efficiency","number",True),("net cycle work","number",True),("rejected heat","number",True)))

def shaft(r,k,eta):
    positive(r,k);between(eta,0,1);return r*k*eta,r*k*(1-eta)
add("rotating shaft transmission with scalar torque speed and efficiency",
    {"r":S("shaft torque|input torque"),"k":S("angular speed"),"eta":rate_fraction("transmission efficiency|efficiency")},
    "shaft_power_transfer","Input power is torque times angular speed; partition by efficiency.",shaft,
    ("output power","power loss"))

def mass_spring(k,m,x,v):
    positive(k,m);return k*x*x/2,m*v*v/2,k*x*x/2+m*v*v/2,sqrt(k/m)
add("undamped ideal simple harmonic mass spring system at one state in consistent units",
    {"k":S("spring constant|spring stiffness"),"m":S("mass"),"x":S("displacement from equilibrium|displacement"),"v":S("instantaneous velocity|velocity")},
    "harmonic_energy_frequency","Quadratic potential and kinetic energies sum; natural angular frequency is square root of spring mass ratio.",mass_spring,
    ("spring potential energy","kinetic energy","total mechanical energy",("natural angular frequency","number",True)))

def venturi(a1,a2,v1,rho):
    positive(a1,a2,rho);v2=v1*a1/a2
    return v2,v1*a1,rho*(v2*v2-v1*v1)/2
add("horizontal inviscid incompressible venturi between two sections",
    {"a1":S("upstream cross sectional area"),"a2":S("throat cross sectional area"),"v1":S("upstream velocity"),"rho":S("fluid density|density")},
    "venturi_continuity_pressure","Combine continuity with Bernoulli at equal elevations.",venturi,
    ("throat velocity","volumetric flow rate","upstream minus throat pressure"))

def buoyancy(a,h,rho,g,weight):
    positive(a,rho,g);nonnegative(h,weight);fb=rho*a*h*g
    return fb,fb-weight,weight/(rho*a*g)
add("uniform vertical prismatic buoy with partial immersed height and no other external forces",
    {"a":S("constant cross sectional area"),"h":S("immersed height"),"rho":S("liquid density"),"g":S("gravitational acceleration"),"weight":S("body weight")},
    "prismatic_buoyancy","Displaced fluid weight gives buoyant force; solve floating equilibrium immersion.",buoyancy,
    ("buoyant force","net upward force","immersion height required for equilibrium"))

def optical_oblique(n1,n2,c1,c2):
    positive(n1,n2,c1,c2);between(c1,0,1);between(c2,0,1)
    if n1*n1*(1-c1*c1)!=n2*n2*(1-c2*c2):raise ValueError("angles violate snell refraction")
    rs=((n1*c1-n2*c2)/(n1*c1+n2*c2))**2
    rp=((n2*c1-n1*c2)/(n2*c1+n1*c2))**2
    return rs,rp,(rs+rp)/2,1-(rs+rp)/2
add("oblique incidence at transparent nonmagnetic optical interface with consistent direction cosines",
    {"n1":S("incident refractive index"),"n2":S("transmitted refractive index"),"c1":S("incident angle cosine"),"c2":S("transmitted angle cosine")},
    "fresnel_oblique","Enforce Snell law exactly then calculate s and p polarization reflectances separately.",optical_oblique,
    ("s polarized reflectance","p polarized reflectance","unpolarized reflectance","unpolarized transmittance"))

def reverse_voltage(vin,r1,r2):
    positive(r1,r2);return -vin*r2/r1,vin/r1
add("ideal inverting operational amplifier with grounded noninverting input",
    {"vin":S("input voltage"),"r1":S("input resistance"),"r2":S("feedback resistance")},
    "inverting_opamp_virtual_ground","Zero input current and virtual ground give resistor ratio gain.",reverse_voltage,
    ("output voltage","input resistor current"))

MODELS=tuple(MODELS)
