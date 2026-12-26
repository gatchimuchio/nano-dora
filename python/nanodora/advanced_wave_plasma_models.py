# SPDX-License-Identifier: Apache-2.0
"""Forward models for interference devices, collective plasmas and elasticity."""
import math
from .physics_model_support import Model, R, solve_models, ANGLE, ANGULAR_RATE, FIELD_B, TIME
from .quantity_laws import _DIMLESS,_LENGTH,_ENERGY,_MASS,_PRESSURE,_DENSITY,_SPEED,_FORCE,_FREQUENCY,_TEMPERATURE,_VOLTAGE

_C=299792458.
_H=6.62607015e-34
_E=1.602176634e-19
_K=1.380649e-23
_M_E=9.1093837139e-31
_EPS0=8.8541878188e-12
L=lambda *n:R(_LENGTH,"m",*n,domain="positive")
NUM=lambda *n:R(_DIMLESS,"1",*n)
POS=lambda *n:R(_DIMLESS,"1",*n,domain="positive")
PROB=lambda *n:R(_DIMLESS,"1",*n,domain="probability")
COUNT=lambda *n:R(_DIMLESS,"1",*n,domain="count")
ANG=lambda *n:R(ANGLE,"rad",*n)
F=lambda *n:R(_FREQUENCY,"Hz",*n,domain="positive")
V=lambda *n:R(_SPEED,"m/s",*n,domain="positive")
P=lambda *n:R(_PRESSURE,"Pa",*n,domain="positive")
WAVELENGTH=L("vacuum wavelength","wavelength","lambda","λ")
REFRACTIVE=POS("refractive index","n")
DENSITY=R(_DENSITY,"kg/m^3","mass density","density","rho","ρ",domain="positive")
TEMPERATURE=R(_TEMPERATURE,"K","electron temperature","temperature","T",domain="positive")
NUM_DENSITY=R((0,-3,0,0,0,0),"m^-3","electron number density","electron density","n",domain="positive")
E=lambda *n:R(_ENERGY,"J",*n,domain="positive")
ORDER=NUM("signed diffraction order","diffraction order","order","m")
D=R(FIELD_B,"T","magnetic field","field strength","B",domain="positive")
MU=R(_MASS,"kg","particle mass","mass","m",domain="positive")
C=R((0,0,1,0,0,1),"C","charge magnitude","absolute charge","q",domain="positive")
ALPHA=R((1,0,-2,0,0,0),"N/m","surface tension","gamma","γ",domain="positive")
G=R((0,1,-2,0,0,0),"m/s^2","gravitational acceleration","g",domain="positive")
THETA=ANG("contact angle","theta","θ")

def _grating(d):
    if not d["m"].is_integer() or not -math.pi/2<=d["theta"]<=math.pi/2:
        raise ValueError("diffraction order or angle")
    return math.asin(math.sin(d["theta"])+d["m"]*d["lambda"]/d["d"])

def _photon_compton(d):
    angle=d["theta"]
    if not 0<=angle<=math.pi:
        raise ValueError("scattering angle")
    return d["lambda"]+_H/(_M_E*_C)*(1-math.cos(angle))

def _debye(d):
    return math.sqrt(_EPS0*_K*d["T"]/(d["n"]*_E**2))

def _omega_plasma(d):
    return math.sqrt(d["n"]*_E**2/(_EPS0*_M_E))

def _fabry_finesse(d):
    if not 0<d["R"]<1:
        raise ValueError("finite reflectivity")
    # Exact Airy intensity half-power finesse only exists if minimum < 1/2.
    x=(1-d["R"])/(2*math.sqrt(d["R"]))
    if x>=1:
        raise ValueError("half-power width absent")
    return math.pi/(2*math.asin(x))

def _capillary(d):
    if not 0<=d["theta"]<=math.pi:
        raise ValueError("contact angle")
    return 0. if d["theta"]==math.pi/2 else 2*d["gamma"]*math.cos(d["theta"])/(d["rho"]*d["g"]*d["r"])

def _longitudinal(d):
    return math.sqrt((d["K"]+4*d["G"]/3)/d["rho"])

def _plate_buckling(d):
    return math.pi**2*d["E"]*d["I"]/(d["K"]*d["L"])**2

def _photoelectron(d):
    result=_H*_C/d["lambda"]-d["phi"]
    if result<0:
        raise ValueError("no photoemission")
    return result

def _helix_gamma(d):
    beta2=(d["vp"]/_C)**2+(d["vz"]/_C)**2
    if beta2>=1:
        raise ValueError("subluminal total velocity")
    return 1/math.sqrt(1-beta2)

def _helix_omega(d):
    return d["q"]*d["B"]/(_helix_gamma(d)*d["m"])

def _spring_normal(d,index):
    m1,m2=d["m1"],d["m2"]
    a=(d["k1"]+d["kc"])/m1
    b=(d["k2"]+d["kc"])/m2
    off=d["kc"]/math.sqrt(m1*m2)
    upper=(a+b+math.hypot(a-b,2*off))/2
    # determinant uses positive terms rather than subtracting similar products
    determinant=(d["k1"]*d["k2"]+d["kc"]*(d["k1"]+d["k2"]))/(m1*m2)
    return math.sqrt(upper if index else determinant/upper)

_SPRING=lambda *n:R((1,0,-2,0,0,0),"N/m",*n,domain="positive")
_MODELS=(
    Model("oblique_incidence_transmission_grating",("oblique transmission grating in vacuum","oblique incidence diffraction grating in vacuum"),
          {"lambda":WAVELENGTH,"d":L("groove spacing","grating spacing","d"),"m":ORDER,
           "theta":ANG("signed incidence angle","incidence angle","theta_i")},
          {"angle":(ANG("signed transmitted diffraction angle","diffraction angle","theta_o"),"sin(theta_o)=sin(theta_i)+m lambda/d (same tangent sign convention)",_grating)}),
    Model("rayleigh_circular_aperture",("Rayleigh criterion circular aperture","diffraction limited circular aperture"),
          {"lambda":WAVELENGTH,"D":L("diameter","aperture diameter","D")},
          {"angular_resolution":(ANG("Rayleigh angular resolution","angular resolution"),"theta≈1.22 lambda/D (small angle)",lambda d:1.22*d["lambda"]/d["D"] if d["lambda"]/d["D"]<.1 else math.nan)}),
    Model("thin_film_one_phase_reversal",("normal incidence thin film with one phase reversal","one phase reversal thin film"),
          {"n":REFRACTIVE,"lambda":WAVELENGTH,"m":R(_DIMLESS,"1","interference index","m",domain="nonnegative")},
          {"constructive_thickness":(L("constructive reflection thickness","constructive thickness"),"2nt=(m+1/2)lambda",lambda d:(d["m"]+.5)*d["lambda"]/(2*d["n"]) if d["m"].is_integer() else math.nan),
           "destructive_thickness":(R(_LENGTH,"m","destructive reflection thickness","destructive thickness"),"2nt=m lambda",lambda d:d["m"]*d["lambda"]/(2*d["n"]) if d["m"].is_integer() else math.nan)}),
    Model("thin_film_zero_phase_reversal",("normal incidence thin film with zero phase reversals","thin film with equal reflection phases"),
          {"n":REFRACTIVE,"lambda":WAVELENGTH,"m":R(_DIMLESS,"1","interference index","m",domain="nonnegative")},
          {"destructive_thickness":(L("destructive reflection thickness","destructive thickness"),"2nt=(m+1/2)lambda",lambda d:(d["m"]+.5)*d["lambda"]/(2*d["n"]) if d["m"].is_integer() else math.nan),
           "constructive_thickness":(R(_LENGTH,"m","constructive reflection thickness","constructive thickness"),"2nt=m lambda",lambda d:d["m"]*d["lambda"]/(2*d["n"]) if d["m"].is_integer() else math.nan)}),
    Model("fabry_perot_cavity",("lossless Fabry-Perot cavity","symmetric lossless Fabry Perot cavity"),
          {"n":REFRACTIVE,"L":L("cavity length","mirror separation","L"),"R":PROB("mirror intensity reflectivity","reflectivity","R")},
          {"fsr":(F("free spectral range","FSR"),"FSR=c/(2nL)",lambda d:_C/(2*d["n"]*d["L"])),
           "finesse":(POS("finesse"),"exact Airy finesse=pi/[2asin((1-R)/(2sqrt(R)))]",_fabry_finesse),
           "linewidth":(F("full width at half maximum","linewidth","FWHM"),"FWHM=FSR/finesse",lambda d:_C/(2*d["n"]*d["L"]*_fabry_finesse(d)))}),
    Model("electron_debye_length",("classical electron Debye screening model","electron Debye screening"),
          {"n":NUM_DENSITY,"T":TEMPERATURE},
          {"debye_length":(L("Debye length","screening length"),"lambdaD=sqrt(epsilon0 kT/(n e^2))",_debye)}),
    Model("cold_electron_plasma",("cold unmagnetized electron plasma","electron Langmuir oscillation model"),
          {"n":NUM_DENSITY},
          {"angular_frequency":(R(ANGULAR_RATE,"rad/s","plasma angular frequency","angular frequency","omega","ω"),"omega_p=sqrt(n e^2/(epsilon0 m_e))",_omega_plasma),
           "frequency":(F("plasma frequency","frequency"),"f_p=omega_p/(2pi)",lambda d:_omega_plasma(d)/(2*math.pi)),
           "cutoff_wavelength":(L("vacuum cutoff wavelength","cutoff wavelength"),"lambda_c=2pi c/omega_p",lambda d:2*math.pi*_C/_omega_plasma(d))}),
    Model("cold_plasma_em_dispersion",("cold unmagnetized plasma electromagnetic wave","cold plasma electromagnetic wave"),
          {"n":NUM_DENSITY,"f":F("wave frequency","frequency","f")},
          {"refractive_index":(POS("refractive index"),"n_r=sqrt(1-omega_p^2/omega^2)",lambda d:math.sqrt(1-(_omega_plasma(d)/(2*math.pi*d["f"]))**2)),
           "group_velocity":(V("group velocity","group speed"),"v_g=c sqrt(1-omega_p^2/omega^2)",lambda d:_C*math.sqrt(1-(_omega_plasma(d)/(2*math.pi*d["f"]))**2)),
           "phase_velocity":(V("phase velocity","phase speed"),"v_phase=c/sqrt(1-omega_p^2/omega^2)",lambda d:_C/math.sqrt(1-(_omega_plasma(d)/(2*math.pi*d["f"]))**2))}),
    Model("relativistic_magnetic_helix",("relativistic charged particle magnetic helix","relativistic helical motion in uniform magnetic field"),
          {"m":MU,"q":C,"B":D,
           "vp":V("perpendicular speed","transverse speed","v_perp"),
           "vz":R(_SPEED,"m/s","signed parallel velocity","parallel velocity","v_parallel")},
          {"angular_frequency":(R(ANGULAR_RATE,"rad/s","cyclotron angular frequency","angular frequency"),"omega=|q|B/(gamma m); gamma from total velocity",_helix_omega),
           "radius":(L("cyclotron radius","Larmor radius","helix radius","radius"),"r=v_perp/omega",lambda d:d["vp"]/_helix_omega(d)),
           "frequency":(F("cyclotron frequency","frequency"),"f=omega/(2pi)",lambda d:_helix_omega(d)/(2*math.pi)),
           "pitch":(R(_LENGTH,"m","signed helix pitch","signed pitch","pitch"),"pitch=v_parallel * 2pi/omega",lambda d:d["vz"]*2*math.pi/_helix_omega(d))}),
    Model("compton_photon_scattering",("Compton scattering on a stationary electron","Compton scattering with electron initially at rest"),
          {"lambda":WAVELENGTH,"theta":ANG("photon scattering angle","scattering angle","theta","θ")},
          {"scattered_wavelength":(L("scattered photon wavelength","scattered wavelength"),"lambda'=lambda+h/(m_e c)(1-cos theta)",_photon_compton),
           "scattered_energy":(E("scattered photon energy"),"E'=hc/lambda'",lambda d:_H*_C/_photon_compton(d)),
           "recoil_energy":(R(_ENERGY,"J","electron recoil kinetic energy","recoil energy"),"K=hc/lambda-hc/lambda'",lambda d:_H*_C*(1/d["lambda"]-1/_photon_compton(d)))}),
    Model("single_photon_photoemission",("single photon photoelectric emission model","photoelectric surface model"),
          {"lambda":WAVELENGTH,"phi":E("work function","phi","φ")},
          {"maximum_kinetic_energy":(E("maximum photoelectron kinetic energy","maximum kinetic energy"),"Kmax=hc/lambda-phi",_photoelectron),
           "stopping_voltage":(R(_VOLTAGE,"V","stopping voltage","stopping potential"),"Vs=Kmax/e",lambda d:_photoelectron(d)/_E)}),
    Model("circular_capillary",("static circular capillary model","circular capillary equilibrium"),
          {"rho":DENSITY,"r":L("capillary radius","radius","r"),"gamma":ALPHA,"theta":THETA,"g":G},
          {"height":(R(_LENGTH,"m","capillary height","rise height","height"),"h=2gamma cos(theta)/(rho g r)",_capillary)}),
    Model("laplace_spherical_droplet",("spherical liquid droplet interface","spherical droplet Laplace pressure"),
          {"r":L("radius","r"),"gamma":ALPHA},{"overpressure":(P("Laplace pressure","pressure difference","overpressure"),"delta P=2gamma/r",lambda d:2*d["gamma"]/d["r"])}),
    Model("laplace_spherical_soap_bubble",("spherical soap bubble with two interfaces","spherical soap bubble Laplace pressure"),
          {"r":L("radius","r"),"gamma":ALPHA},{"overpressure":(P("Laplace pressure","pressure difference","overpressure"),"delta P=4gamma/r",lambda d:4*d["gamma"]/d["r"])}),
    Model("isotropic_elastic_waves",("homogeneous isotropic linear elastic solid","isotropic elastic wave medium"),
          {"rho":DENSITY,"K":P("bulk modulus","K"),"G":P("shear modulus","G")},
          {"longitudinal_speed":(V("longitudinal wave speed","P wave speed"),"vL=sqrt((K+4G/3)/rho)",_longitudinal),
           "transverse_speed":(V("transverse wave speed","shear wave speed","S wave speed"),"vT=sqrt(G/rho)",lambda d:math.sqrt(d["G"]/d["rho"]))}),
    Model("euler_column_buckling",("Euler elastic column buckling model","slender elastic Euler column"),
          {"E":P("Young modulus","Young's modulus","E"),"I":R((0,4,0,0,0,0),"m^4","second moment of area","I",domain="positive"),
           "K":POS("effective length factor","K"),"L":L("column length","length","L")},
          {"critical_load":(R(_FORCE,"N","critical buckling load","critical load"),"Pcr=pi^2EI/(KL)^2",_plate_buckling)}),
    Model("two_mass_spring_normal_modes",("two wall springs and coupling spring oscillator","two masses with wall springs and coupling spring"),
          {"m1":R(_MASS,"kg","first mass","m1",domain="positive"),"m2":R(_MASS,"kg","second mass","m2",domain="positive"),
           "k1":_SPRING("first wall spring constant","k1"),"k2":_SPRING("second wall spring constant","k2"),"kc":_SPRING("coupling spring constant","kc")},
          {"lower":(R(ANGULAR_RATE,"rad/s","lower normal angular frequency","lower angular frequency"),"omega^2=min eig(M^-1/2 K M^-1/2)",lambda d:_spring_normal(d,0)),
           "upper":(R(ANGULAR_RATE,"rad/s","higher normal angular frequency","upper angular frequency"),"omega^2=max eig(M^-1/2 K M^-1/2)",lambda d:_spring_normal(d,1)),
           "lower_hz":(F("lower normal frequency","lower frequency"),"f=omega_min/(2pi)",lambda d:_spring_normal(d,0)/(2*math.pi)),
           "upper_hz":(F("higher normal frequency","upper frequency"),"f=omega_max/(2pi)",lambda d:_spring_normal(d,1)/(2*math.pi))}),
)
def find_advanced_wave_plasma_models(question,choices):
    return solve_models(_MODELS,question,choices)
