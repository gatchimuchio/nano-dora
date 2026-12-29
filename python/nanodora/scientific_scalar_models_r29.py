# SPDX-License-Identifier: Apache-2.0
"""Independent scalar textbook models, with explicit scope and typed observations.

All computations precede candidate matching; physical and mathematical model
assumptions are mandatory. No measurement corpus or experimental procedures.
"""
import math
from .physics_model_support import Model, R, ANGLE, TIME, POWER, FIELD_B, admissible
from .extended_physical_support import solve_extended_models
from .quantity_laws import (
    _DIMLESS, _LENGTH, _MASS, _VOLUME, _DENSITY, _SPEED, _FREQUENCY,
    _ENERGY, _PRESSURE, _TEMPERATURE, _AMOUNT, _VOLTAGE, _ACCELERATION,
    _FORCE,
)

PI=math.pi
G=6.67430e-11
C=299792458.
H=6.62607015e-34
HBAR=H/(2*PI)
E=1.602176634e-19
KB=1.380649e-23
RG=8.31446261815324
EPS=8.8541878188e-12
F=96485.33212

def role(d,u,domain="any"):
    return lambda *n:R(d,u,*n,domain=domain)

N=role(_DIMLESS,"1"); NN=role(_DIMLESS,"1","nonnegative")
P=role(_DIMLESS,"1","positive"); Q=role(_DIMLESS,"1","probability")
COUNT=role(_DIMLESS,"1","count")
L=role(_LENGTH,"m","positive"); L0=role(_LENGTH,"m","nonnegative")
M=role(_MASS,"kg","positive"); V=role(_VOLUME,"m^3","positive")
DENS=role(_DENSITY,"kg/m^3","positive")
SPEED=role(_SPEED,"m/s","nonnegative"); SP=role(_SPEED,"m/s","positive")
ACC=role(_ACCELERATION,"m/s^2","positive"); FORCE=role(_FORCE,"N","positive")
ENERGY=role(_ENERGY,"J"); ENP=role(_ENERGY,"J","positive")
TEMP=role(_TEMPERATURE,"K","positive"); PRESS=role(_PRESSURE,"Pa")
PRESSP=role(_PRESSURE,"Pa","positive"); T=role(TIME,"s","positive")
T0=role(TIME,"s","nonnegative"); FREQ=role(_FREQUENCY,"Hz","positive")
FREQ0=role(_FREQUENCY,"Hz","nonnegative"); TH=role(ANGLE,"rad")
W=role(POWER,"W"); AREA=role((0,2,0,0,0,0),"m^2","positive")
KNUM=role((0,-1,0,0,0,0),"m^-1","positive")
STEN=role((1,0,-2,0,0,0),"N/m","positive")
VISC=role((1,-1,-1,0,0,0),"Pa s","positive")
SURFD=role((1,-2,0,0,0,0),"kg/m^2","positive")
COND=role((1,1,-3,-1,0,0),"W/m/K","positive")
THERMR=role((-1,-2,3,1,0,0),"K/W","positive")
INERT=role((1,2,0,0,0,0),"kg m^2","positive")
SDEN=role((0,-2,0,0,0,0),"m^-2","positive")
NDEN=role((0,-3,0,0,0,0),"m^-3","nonnegative")
PDEN=role((0,-3,0,0,0,0),"m^-3","positive")
MOB=role((-1,0,2,0,0,1),"m^2/V/s","positive")
ECOND=role((-1,-3,3,0,0,2),"A/V/m","positive")
SEEB=role((1,2,-3,-1,0,-1),"V/K")
VP=role(_VOLTAGE,"V","positive")
MOL=role(_AMOUNT,"mol","positive")
CONC=role((0,-3,0,0,1,0),"mol/m^3","positive")
MOLVOL=role((0,3,0,0,-1,0),"m^3/mol","positive")
MOLENT=role((1,2,-2,-1,-1,0),"J/mol/K")
DIFF=role((0,2,-1,0,0,0),"m^2/s","positive")

def model(name,scope,inputs,*outputs):
    # Keep the declared result domain enforceable, including underflow to
    # zero in models whose physical output must be strictly positive.
    def validated(r,op):
        def derive(d):
            value=float(op(d))
            if not math.isfinite(value) or not admissible(value,r.domain):
                raise ValueError("derived result outside stated role domain")
            return value
        return derive
    return Model(name,(scope,),inputs,{key:(r,law,validated(r,op)) for key,r,law,op in outputs})

def check(condition,value):
    if not condition:
        raise ValueError("model validity or boundary")
    return value

def integer(x):
    return x.is_integer()

def omega_gc(d):
    return math.sqrt(d["g"]*d["k"]+d["gamma"]*d["k"]**3/d["rho"])

def omega_depth(d):
    return math.sqrt(d["g"]*d["k"]*math.tanh(d["k"]*d["h"]))

def shell_r(d):
    return check(d["b"]>d["a"],(1/d["a"]-1/d["b"])/(4*PI*d["k"]))

def conical_period(d):
    return check(0<d["theta"]<PI/2,2*PI*math.sqrt(max(0,d["L"]*math.cos(d["theta"])/d["g"])))

def radiation_pressure(d):
    theta=d["theta"]
    if not 0<=theta<=PI/2:
        raise ValueError("incident angle outside hemisphere")
    if theta==PI/2:
        return 0.
    return 2*d["I"]*math.cos(theta)**2/C

def two_carrier_sigma(d):
    return E*(d["n"]*d["un"]+d["p"]*d["up"])

def two_carrier_hall(d):
    return (d["p"]*d["up"]**2-d["n"]*d["un"]**2)/(E*(d["n"]*d["un"]+d["p"]*d["up"])**2)

PHYSICS=(
 model("deep_gravity_capillary_dispersion","deep water linear gravity capillary wave with negligible air inertia",
       {"g":ACC("gravitational acceleration","g"),"k":KNUM("wave number","k"),"gamma":STEN("surface tension","gamma"),"rho":DENS("liquid mass density","rho")},
       ("f",FREQ("wave frequency"),"omega^2=gk+gamma k^3/rho, f=omega/(2pi)",lambda d:omega_gc(d)/(2*PI)),
       ("vp",SP("phase speed"),"v_p=omega/k",lambda d:omega_gc(d)/d["k"]),
       ("vg",SP("group speed"),"v_g=(g+3gamma k^2/rho)/(2omega)",lambda d:(d["g"]+3*d["gamma"]*d["k"]**2/d["rho"])/(2*omega_gc(d)))),
 model("finite_depth_gravity_dispersion","linear surface gravity wave of finite uniform depth without surface tension",
       {"g":ACC("gravitational acceleration","g"),"k":KNUM("wave number","k"),"h":L("water depth","h")},
       ("f",FREQ("wave frequency"),"omega^2=gk tanh(kh)",lambda d:omega_depth(d)/(2*PI)),
       ("vp",SP("phase speed"),"v_p=omega/k",lambda d:omega_depth(d)/d["k"]),
       ("vg",SP("group speed"),"v_g=g[tanh(kh)+kh(1-tanh^2(kh))]/(2omega)",lambda d:d["g"]*(math.tanh(d["k"]*d["h"])+d["k"]*d["h"]*(1-math.tanh(d["k"]*d["h"])**2))/(2*omega_depth(d)))),
 model("steady_pure_quadratic_drag","steady opposing quadratic fluid drag with positive net driving force",
       {"F":FORCE("net driving force","F"),"rho":DENS("fluid density","rho"),"Cd":P("drag coefficient","Cd"),"A":AREA("frontal area","A")},
       ("v",SP("terminal speed"),"F=rho Cd A v^2/2",lambda d:math.sqrt(2*d["F"]/(d["rho"]*d["Cd"]*d["A"])))),
 model("plane_couette_no_slip","steady plane Couette Newtonian fluid with zero pressure gradient and one moving wall",
       {"eta":VISC("dynamic viscosity","eta"),"v":SP("moving wall speed","v"),"h":L("wall separation","h"),"A":AREA("moving wall area","A")},
       ("tau",PRESSP("shear stress magnitude"),"tau=eta v/h",lambda d:d["eta"]*d["v"]/d["h"]),
       ("P",W("viscous dissipation power"),"P=eta A v^2/h",lambda d:d["eta"]*d["A"]*d["v"]**2/d["h"])),
 model("spherical_shell_radial_conduction","steady radial conduction through homogeneous spherical shell without generation",
       {"a":L("inner radius","a"),"b":L("outer radius","b"),"k":COND("thermal conductivity","k"),"Ti":TEMP("inner surface temperature","Ti"),"To":TEMP("outer surface temperature","To")},
       ("R",THERMR("thermal resistance"),"R=(1/a-1/b)/(4pi k)",shell_r),
       ("Q",W("outward heat transfer rate"),"Q=(Ti-To)/R",lambda d:(d["Ti"]-d["To"])/shell_r(d))),
 model("thick_annular_cylinder_axial_inertia","uniform annular cylinder moment of inertia about central symmetry axis",
       {"m":M("cylinder mass","m"),"a":L0("inner radius","a"),"b":L("outer radius","b")},
       ("I",INERT("axial moment of inertia"),"I=m(a^2+b^2)/2",lambda d:check(d["b"]>d["a"],d["m"]*(d["a"]**2+d["b"]**2)/2))),
 model("conical_pendulum_period","ideal conical pendulum uniform rotation with angle measured from vertical",
       {"L":L("pendulum string length","L"),"g":ACC("gravitational acceleration","g"),"theta":TH("angle from vertical","theta")},
       ("T",T("rotation period"),"T=2pi sqrt(L cos(theta)/g)",conical_period),
       ("v",SP("tangential speed"),"v=2pi L sin(theta)/T",lambda d:2*PI*d["L"]*math.sin(d["theta"])/conical_period(d))),
 model("fixed_circular_membrane_fundamental","ideal uniformly tensioned circular membrane clamped at edge fundamental mode",
       {"r":L("membrane radius","r"),"s":STEN("tension per unit length","s"),"rho":SURFD("surface mass density","rho")},
       ("f",FREQ("fundamental frequency"),"f=j_01 sqrt(s/rho)/(2pi r), j_01=2.404825557695773",lambda d:2.404825557695773*math.sqrt(d["s"]/d["rho"])/(2*PI*d["r"]))),
 model("brillouin_zone_boundary_1d","one dimensional periodic lattice primitive spacing and first Brillouin zone",
       {"a":L("primitive lattice spacing","a")},
       ("G",KNUM("reciprocal lattice spacing"),"G=2pi/a",lambda d:2*PI/d["a"]),
       ("k",KNUM("first zone positive boundary wave number"),"k=pi/a",lambda d:PI/d["a"])),
 model("two_dimensional_rectangular_quantum_well","nonrelativistic two dimensional rectangular infinite quantum well stationary level",
       {"m":M("particle mass","m"),"a":L("first side length","a"),"b":L("second side length","b"),"nx":COUNT("first quantum number","nx"),"ny":COUNT("second quantum number","ny")},
       ("E",ENP("stationary energy"),"E=h^2(nx^2/a^2+ny^2/b^2)/(8m)",lambda d:H**2*(d["nx"]**2/d["a"]**2+d["ny"]**2/d["b"]**2)/(8*d["m"]))),
 model("two_dimensional_zero_temperature_fermi_gas","ideal nonrelativistic two dimensional spin one half Fermi gas at zero temperature",
       {"n":SDEN("areal particle number density","n"),"m":M("particle mass","m")},
       ("k",KNUM("Fermi wave number"),"k_F=sqrt(2pi n)",lambda d:math.sqrt(2*PI*d["n"])),
       ("E",ENP("Fermi energy"),"E_F=pi hbar^2 n/m",lambda d:PI*HBAR**2*d["n"]/d["m"])),
 model("intrinsic_non_degenerate_semiconductor","intrinsic nondegenerate semiconductor with specified effective densities of states",
       {"Nc":NDEN("conduction band effective density of states","Nc"),"Nv":NDEN("valence band effective density of states","Nv"),"Eg":ENP("band gap energy","Eg"),"T":TEMP("absolute temperature","T")},
       ("n",PDEN("intrinsic carrier number density"),"n_i=sqrt(Nc Nv) exp(-Eg/(2k_B T))",lambda d:check(d["Nc"]>0 and d["Nv"]>0,math.sqrt(d["Nc"]*d["Nv"])*math.exp(-d["Eg"]/(2*KB*d["T"]))))),
 model("weak_field_two_carrier_hall","weak field isotropic semiconductor independent electron and hole carrier transport",
       {"n":NDEN("electron number density","n"),"p":NDEN("hole number density","p"),"un":MOB("electron mobility","un"),"up":MOB("hole mobility","up")},
       ("sigma",ECOND("zero field conductivity"),"sigma=e(n un+p up)",lambda d:check(d["n"]+d["p"]>0,two_carrier_sigma(d))),
       ("R",R((0,3,-1,0,0,-1),"m^3/C","signed low field Hall coefficient"),"R_H=(p up^2-n un^2)/(e(n un+p up)^2)",two_carrier_hall)),
 model("dimensionless_thermoelectric_merit","homogeneous thermoelectric material with total thermal conductivity",
       {"S":SEEB("Seebeck coefficient","S"),"sigma":ECOND("electrical conductivity","sigma"),"k":COND("total thermal conductivity","k"),"T":TEMP("absolute temperature","T")},
       ("ZT",NN("dimensionless figure of merit"),"ZT=S^2 sigma T/k",lambda d:d["S"]**2*d["sigma"]*d["T"]/d["k"])),
 model("josephson_voltage_frequency","ideal Josephson junction alternating phase evolution under constant positive voltage",
       {"V":VP("junction voltage","V")},
       ("f",FREQ("Josephson oscillation frequency"),"f=2eV/h",lambda d:2*E*d["V"]/H)),
 model("oblique_reflection_radiation_pressure","plane light wave incident on perfect mirror with angle from surface normal",
       {"I":R((1,0,-3,0,0,0),"W/m^2","incident beam intensity","I",domain="positive"),"theta":TH("incident angle","theta")},
       ("p",PRESS("normal radiation pressure"),"p=2I cos(theta)^2/c",radiation_pressure)),
 model("fluid_roche_limit_approximation","classical fluid satellite Roche limit approximation for circular synchronous orbit",
       {"R":L("primary radius","R"),"rhoP":DENS("primary mean density","rhoP"),"rhoS":DENS("satellite mean density","rhoS")},
       ("d",L("orbital Roche limit radius"),"d=2.44 R (rhoP/rhoS)^(1/3)",lambda d:2.44*d["R"]*(d["rhoP"]/d["rhoS"])**(1/3))),
 model("virial_uniform_spherical_system","uniform self gravitating sphere in scalar virial equilibrium with isotropic velocity dispersion",
       {"r":L("sphere radius","r"),"s":SP("one dimensional velocity dispersion","s")},
       ("m",M("virial mass"),"2K+U=0, K=3M s^2/2, U=-3GM^2/(5r), M=5s^2 r/G",lambda d:5*d["s"]**2*d["r"]/G)),
)

def virial_z(d):
    return check(abs(d["B"]/d["v"])<=.1,1+d["B"]/d["v"])

def lever(d):
    return check(d["xa"]!=d["xb"] and min(d["xa"],d["xb"])<=d["x"]<=max(d["xa"],d["xb"]),(d["x"]-d["xa"])/(d["xb"]-d["xa"]))

def relative_volatility(d):
    a,x=d["a"],d["x"]
    if x==0. or x==1.:
        return x
    return check(a*x>0,a*x/((1-x)+a*x))

def langevin(x):
    if abs(x)<1e-4:return x/3-x**3/45+2*x**5/945
    return 1/math.tanh(x)-1/x

def worm_msd(d):
    x=d["L"]/d["p"]
    if x<1e-4:
        return d["L"]**2*(1-x/3+x*x/12-x**3/60)
    return 2*d["p"]*d["L"]+2*d["p"]**2*math.expm1(-x)

def mix_entropy(d):
    x=d["x"]
    return -RG*sum(p*math.log(p) for p in (x,1-x) if p)

CHEMISTRY=(
 model("second_virial_dilute_gas","molar volume virial gas truncation retaining only second virial coefficient with small correction",
       {"B":R((0,3,0,0,-1,0),"m^3/mol","signed second virial coefficient","B"),"v":MOLVOL("molar volume","v"),"T":TEMP("absolute temperature","T")},
       ("Z",P("compressibility factor"),"Z=1+B/v (|B/v|<=0.1)",virial_z),
       ("p",PRESSP("gas pressure"),"p=ZRT/v",lambda d:virial_z(d)*RG*d["T"]/d["v"])),
 model("van_der_waals_critical_point","van der Waals fluid critical point from attraction and covolume constants",
       {"a":R((1,5,-2,0,-2,0),"Pa m^6/mol^2","attraction constant","a",domain="positive"),"b":MOLVOL("covolume constant","b")},
       ("T",TEMP("critical temperature"),"Tc=8a/(27Rb)",lambda d:8*d["a"]/(27*RG*d["b"])),
       ("p",PRESSP("critical pressure"),"Pc=a/(27b^2)",lambda d:d["a"]/(27*d["b"]**2)),
       ("v",MOLVOL("critical molar volume"),"vc=3b",lambda d:3*d["b"])),
 model("kelvin_convex_liquid_surface","Kelvin equilibrium vapor pressure relation for convex spherical pure liquid droplet",
       {"gamma":STEN("surface tension","gamma"),"v":MOLVOL("liquid molar volume","v"),"r":L("droplet radius","r"),"T":TEMP("absolute temperature","T")},
       ("ratio",P("curved to planar equilibrium vapor pressure ratio"),"p(r)/p(infinity)=exp(2gamma v/(rRT))",lambda d:math.exp(2*d["gamma"]*d["v"]/(d["r"]*RG*d["T"])))),
 model("two_phase_mass_fraction_lever_rule","binary equilibrium two phase region with composition measured in mass fractions",
       {"x":Q("overall solute mass fraction","x"),"xa":Q("phase alpha solute mass fraction","xa"),"xb":Q("phase beta solute mass fraction","xb")},
       ("b",Q("phase beta mass fraction"),"f_beta=(x-xa)/(xb-xa)",lever),
       ("a",Q("phase alpha mass fraction"),"f_alpha=1-f_beta",lambda d:1-lever(d))),
 model("constant_relative_volatility_binary","binary vapor liquid equilibrium with composition independent relative volatility of component one to two",
       {"a":P("relative volatility","alpha"),"x":Q("component one liquid mole fraction","x")},
       ("y",Q("component one vapor mole fraction"),"y=alpha x/(1+(alpha-1)x)",relative_volatility)),
 model("symmetric_monovalent_electrolyte_screening","ideal dilute symmetric monovalent electrolyte Debye screening with equal concentrations of each ion",
       {"er":P("relative permittivity","er"),"T":TEMP("absolute temperature","T"),"c":CONC("concentration of each ion","c")},
       ("l",L("Debye screening length"),"lambda_D=sqrt(eps0 er RT/(2F^2 c))",lambda d:math.sqrt(EPS*d["er"]*RG*d["T"]/(2*F**2*d["c"])))),
 model("independent_diffusive_ionic_conductivity","ideal dilute independent single ionic species Nernst Einstein conductivity contribution",
       {"z":COUNT("absolute charge number","z"),"D":DIFF("diffusion coefficient","D"),"c":CONC("ionic concentration","c"),"T":TEMP("absolute temperature","T")},
       ("sigma",ECOND("partial electrical conductivity"),"sigma=z^2 F^2 D c/(RT)",lambda d:d["z"]**2*F**2*d["D"]*d["c"]/(RG*d["T"]))),
 model("normalized_butler_volmer_relation","abstract dimensionless Butler Volmer relation with anodic transfer coefficient",
       {"a":Q("anodic transfer coefficient","alpha"),"x":N("dimensionless overpotential","x")},
       ("j",N("normalized net current"),"j/i0=exp(alpha x)-exp(-(1-alpha)x)",lambda d:check(0<d["a"]<1,math.exp(d["a"]*d["x"])-math.exp(-(1-d["a"])*d["x"])))),
 model("van_deemter_height_model","classical positive coefficient van Deemter plate height relation",
       {"A":L("eddy diffusion length coefficient","A"),"B":DIFF("longitudinal diffusion coefficient","B"),"C":T("mass transfer time coefficient","C"),"u":SP("linear velocity","u")},
       ("h",L("plate height"),"H=A+B/u+Cu",lambda d:d["A"]+d["B"]/d["u"]+d["C"]*d["u"]),
       ("u",SP("minimum height velocity"),"u*=sqrt(B/C)",lambda d:math.sqrt(d["B"]/d["C"])),
       ("min",L("minimum plate height"),"H_min=A+2sqrt(BC)",lambda d:d["A"]+2*math.sqrt(d["B"]*d["C"]))),
 model("perrin_fluorescence_anisotropy","ideal single lifetime Perrin fluorescence anisotropy with isotropic rotational diffusion",
       {"r0":N("fundamental anisotropy","r0"),"t":T("fluorescence lifetime","t"),"phi":T("rotational correlation time","phi")},
       ("r",N("observed steady state anisotropy"),"r=r0/(1+t/phi), -0.2<=r0<=0.4",lambda d:check(-.2<=d["r0"]<=.4,d["r0"]/(1+d["t"]/d["phi"])))),
 model("nuclear_spin_thermal_polarization","independent spin one half magnetic two state thermal equilibrium with specified positive splitting frequency",
       {"f":FREQ("energy splitting frequency","f"),"T":TEMP("absolute temperature","T")},
       ("p",Q("population polarization"),"p=tanh(h f/(2k_B T))",lambda d:math.tanh(H*d["f"]/(2*KB*d["T"]))),
       ("ratio",P("higher to lower state occupation ratio"),"N_high/N_low=exp(-hf/k_B T)",lambda d:math.exp(-H*d["f"]/(KB*d["T"])))),
 model("ideal_inversion_recovery_magnetization","ideal spin ensemble normalized longitudinal magnetization with complete inversion and single relaxation time",
       {"t":T0("elapsed time","t"),"T1":T("longitudinal relaxation time","T1")},
       ("m",N("normalized longitudinal magnetization"),"M_z/M0=1-2 exp(-t/T1)",lambda d:1-2*math.exp(-d["t"]/d["T1"]))),
 model("pure_transverse_spin_echo_decay","ideal normalized transverse spin echo with single exponential transverse relaxation",
       {"t":T0("total echo evolution time","t"),"T2":T("transverse relaxation time","T2")},
       ("m",P("normalized echo amplitude"),"M/M0=exp(-t/T2)",lambda d:math.exp(-d["t"]/d["T2"]))),
 model("freely_jointed_chain_end_to_end","ideal freely jointed polymer chain with independent equal length segments",
       {"n":COUNT("segment count","n"),"b":L("segment length","b")},
       ("r",L("root mean square end to end distance"),"sqrt(<R^2>)=b sqrt(n)",lambda d:d["b"]*math.sqrt(d["n"])),
       ("r2",AREA("mean squared end to end distance"),"<R^2>=n b^2",lambda d:d["n"]*d["b"]**2)),
 model("wormlike_chain_end_to_end","continuous ideal wormlike chain in three dimensions",
       {"L":L("contour length","L"),"p":L("persistence length","p")},
       ("r2",AREA("mean squared end to end distance"),"<R^2>=2pL-2p^2(1-exp(-L/p))",worm_msd),
       ("r",L("root mean square end to end distance"),"R_rms=sqrt(<R^2>)",lambda d:math.sqrt(worm_msd(d)))),
 model("ideal_step_growth_conversion","ideal stoichiometrically balanced bifunctional step growth chain number average model without cyclization",
       {"p":Q("fractional functional group conversion","p")},
       ("Xn",P("number average degree of polymerization"),"X_n=1/(1-p)",lambda d:check(d["p"]<1,1/(1-d["p"])))),
 model("ideal_binary_lattice_mixing_entropy","random ideal binary lattice substitution with independent occupations",
       {"x":Q("site fraction of first component","x")},
       ("s",MOLENT("molar configurational entropy of mixing"),"Delta S=-R[x ln x+(1-x) ln(1-x)]",mix_entropy)),
 model("classical_permanent_dipole_orientation","classical independent permanent electric dipoles in a uniform field with dimensionless field energy",
       {"x":N("dimensionless dipole field energy","x")},
       ("m",N("mean orientation cosine"),"<cos(theta)>=coth(x)-1/x",lambda d:langevin(d["x"]))),
)

def mutation_p(d):
    return d["v"]/(d["u"]+d["v"])

def haploid_p(d):
    p=d["p"]
    den=p*d["w1"]+(1-p)*d["w2"]
    return p*d["w1"]/den

def rarefaction(d):
    n,c,k=map(int,(d["N"],d["c"],d["k"]))
    if not(0<=c<=n and 0<=k<=n and n<=100000 and k<=10000):
        raise ValueError("sampling support")
    if k>n-c:return 1.
    # sequential no-hit probability, stable with moderate bounded sizes
    logp=math.fsum(math.log1p(-c/(n-i)) for i in range(k))
    return -math.expm1(logp)

def chao(d):
    return check(integer(d["f1"]) and integer(d["f2"]) and d["f1"]+d["f2"]<=d["S"],d["S"]+d["f1"]*(d["f1"]-1)/(2*(d["f2"]+1)))

def chapman(d):
    m,n,k=d["M"],d["n"],d["k"]
    return check(integer(k) and k<=min(m,n),(m+1)*(n+1)/(k+1)-1)

def jukes(d):
    return check(d["p"]<.75,-.75*math.log1p(-4*d["p"]/3))

def kimura(d):
    p,q=d["P"],d["Q"]
    return check(1-2*p-q>0 and 1-2*q>0,-.5*math.log(1-2*p-q)-.25*math.log1p(-2*q))

def all_occupied(d):
    p,n=d["p"],d["n"]
    if p in (0.,1.):return p
    value=p**n
    return check(value>0,value)

def any_occupied(d):
    p,n=d["p"],d["n"]
    if p in (0.,1.):return p
    return -math.expm1(n*math.log1p(-p))

def mwc(d):
    a,c,l=d["a"],d["c"],d["L"]
    r=1+a;t=1+c*a
    return a*(r+l*c*t)/(r*r+l*t*t)

BIOLOGY=(
 model("two_way_mutation_stationary_fraction","neutral deterministic two allele population with bidirectional mutation each generation",
       {"u":Q("forward mutation probability from A to a","u"),"v":Q("reverse mutation probability from a to A","v")},
       ("p",Q("stationary first allele frequency"),"p_A=v/(u+v)",mutation_p),
       ("q",Q("stationary second allele frequency"),"p_a=u/(u+v)",lambda d:1-mutation_p(d))),
 model("haploid_viability_selection_frequency","deterministic haploid two type viability selection before reproduction",
       {"p":Q("initial type A fraction","p"),"w1":NN("relative fitness of type A","w1"),"w2":NN("relative fitness of type B","w2")},
       ("p",Q("post selection type A frequency"),"p'=p w1/[p w1+(1-p)w2]",haploid_p),
       ("w",P("initial population mean relative fitness"),"wbar=p w1+(1-p)w2",lambda d:d["p"]*d["w1"]+(1-d["p"])*d["w2"])),
 model("one_way_migrant_pool_mixture","single generation one way neutral migrant replacement from separate source population",
       {"p":Q("resident allele frequency","p"),"q":Q("source allele frequency","q"),"m":Q("migrant replacement fraction","m")},
       ("f",Q("new resident allele frequency"),"p'=(1-m)p+mq",lambda d:(1-d["m"])*d["p"]+d["m"]*d["q"])),
 model("harmonic_effective_size_two_generations","ideal randomly mating population alternating two generation sizes for equal numbers of generations",
       {"N1":COUNT("first generation population size","N1"),"N2":COUNT("second generation population size","N2")},
       ("Ne",P("temporal harmonic effective size"),"Ne=2/(1/N1+1/N2)",lambda d:2/(1/d["N1"]+1/d["N2"]))),
 model("neutral_diploid_pair_coalescence","ideal diploid Wright Fisher ancestral pair coalescence with constant effective size",
       {"N":COUNT("diploid effective population size","Ne")},
       ("p",Q("pair coalescence probability one generation back"),"p_c=1/(2Ne)",lambda d:1/(2*d["N"])),
       ("t",P("expected pairwise coalescence generations"),"E[T2]=2Ne",lambda d:2*d["N"])),
 model("infinite_alleles_mutation_drift_approx","neutral diploid infinite alleles equilibrium under diffusion approximation",
       {"N":COUNT("diploid effective population size","Ne"),"u":Q("mutation probability per gene copy per generation","mu")},
       ("H",Q("equilibrium expected heterozygosity"),"H=theta/(1+theta), theta=4Ne mu",lambda d:4*d["N"]*d["u"]/(1+4*d["N"]*d["u"])),
       ("I",Q("equilibrium identical-state probability"),"I=1/(1+theta)",lambda d:1/(1+4*d["N"]*d["u"]))),
 model("jukes_cantor_pair_distance","equal base frequency equal rate Jukes Cantor nucleotide substitution distance model",
       {"p":Q("observed nucleotide mismatch fraction","p")},
       ("d",NN("corrected substitutions per site"),"d=-(3/4)ln(1-4p/3)",jukes)),
 model("kimura_two_parameter_substitution_distance","Kimura two parameter nucleotide substitution distance with equal base frequencies",
       {"P":Q("observed transition fraction","P"),"Q":Q("observed transversion fraction","Q")},
       ("d",NN("corrected substitutions per site"),"d=-1/2 ln(1-2P-Q)-1/4 ln(1-2Q)",kimura)),
 model("strict_two_lineage_clock","strict equal molecular clock two independently diverging lineages with corrected substitution distance",
       {"d":NN("corrected pairwise substitutions per site","d"),"r":FREQ("substitution rate per site per lineage","r")},
       ("t",T0("elapsed divergence time"),"t=d/(2r)",lambda d:d["d"]/(2*d["r"]))),
 model("chao1_bias_corrected_richness","abundance based bias corrected Chao1 species richness estimate",
       {"S":COUNT("observed species richness","S"),"f1":NN("singleton species count","f1"),"f2":NN("doubleton species count","f2")},
       ("S",P("estimated total species richness"),"S_est=S+f1(f1-1)/(2(f2+1))",chao)),
 model("chapman_closed_population_estimator","closed population two occasion Chapman capture recapture estimator with equal detection",
       {"M":COUNT("first occasion marked count","M"),"n":COUNT("second occasion sampled count","n"),"k":NN("marked recapture count","k")},
       ("N",P("estimated population size"),"Nhat=(M+1)(n+1)/(k+1)-1",chapman)),
 model("rarefaction_species_presence_probability","uniform sampling without replacement from finite assemblage with one focal species",
       {"N":COUNT("total individual count","N"),"c":NN("focal species individual count","c"),"k":NN("subsample count","k")},
       ("p",Q("probability focal species is represented"),"P=1-C(N-c,k)/C(N,k)",lambda d:check(integer(d["c"]) and integer(d["k"]),rarefaction(d)))),
 model("whittaker_multiplicative_beta_diversity","multiplicative Whittaker beta diversity from pooled and mean local richness",
       {"gamma":COUNT("pooled species richness","gamma"),"alpha":P("mean local species richness","alpha")},
       ("beta",P("multiplicative beta diversity"),"beta=gamma/alpha",lambda d:check(d["gamma"]>=d["alpha"],d["gamma"]/d["alpha"]))),
 model("two_stage_ecological_energy_transfer","two sequential ecological trophic transitions with fixed fractional transfer efficiencies",
       {"E0":ENP("initial trophic energy","E0"),"e1":Q("first transfer efficiency","e1"),"e2":Q("second transfer efficiency","e2")},
       ("E",ENERGY("final trophic energy"),"E2=E0 e1 e2",lambda d:d["E0"]*d["e1"]*d["e2"]),
       ("eta",Q("overall transfer efficiency"),"eta=e1 e2",lambda d:d["e1"]*d["e2"])),
 model("binary_branching_lineage_extinction","abstract independent generation branching lineage with either zero or two descendants",
       {"p":Q("probability of two descendants","p")},
       ("q",Q("eventual lineage extinction probability"),"q=min(1,(1-p)/p), q=1 for p<=1/2",lambda d:1. if d["p"]<=.5 else (1-d["p"])/d["p"]),
       ("m",NN("expected descendants per individual"),"m=2p",lambda d:2*d["p"])),
 model("two_site_mwc_equilibrium_occupancy","ideal concerted Monod Wyman Changeux two equivalent sites with dimensionless ligand activities",
       {"a":NN("active conformation normalized ligand activity","a"),"c":P("inactive to active affinity ratio","c"),"L":P("unliganded inactive to active statistical weight","L")},
       ("Y",Q("mean fractional ligand occupancy"),"Y=a[(1+a)+Lc(1+ca)]/[(1+a)^2+L(1+ca)^2]",mwc),
       ("R",Q("active conformation fraction"),"P_R=(1+a)^2/[(1+a)^2+L(1+ca)^2]",lambda d:(1+d["a"])**2/((1+d["a"])**2+d["L"]*(1+d["c"]*d["a"])**2))),
 model("ideal_two_step_molecular_motor","abstract molecular motor with two sequential irreversible exponentially distributed steps and fixed forward displacement per cycle",
       {"d":L("displacement per complete cycle","d"),"k1":FREQ("first transition rate","k1"),"k2":FREQ("second transition rate","k2")},
       ("f",FREQ("mean completed cycle rate"),"f=1/(1/k1+1/k2)",lambda d:1/(1/d["k1"]+1/d["k2"])),
       ("v",SP("mean forward speed"),"v=d/(1/k1+1/k2)",lambda d:d["d"]/(1/d["k1"]+1/d["k2"]))),
 model("geometric_independent_site_occupancy","abstract chain of independent equally occupied molecular sites with fixed count",
       {"n":COUNT("independent site count","n"),"p":Q("individual site occupancy probability","p")},
       ("all",Q("probability all sites occupied"),"P_all=p^n",all_occupied),
       ("any",Q("probability at least one occupied site"),"P_any=1-(1-p)^n",any_occupied),
       ("var",NN("occupied site count variance"),"Var=n p(1-p)",lambda d:d["n"]*d["p"]*(1-d["p"]))),
)

MODELS=(*PHYSICS,*CHEMISTRY,*BIOLOGY)

def find_scientific_scalar_models_r29(question,choices):
    return solve_extended_models(MODELS,question,choices)
