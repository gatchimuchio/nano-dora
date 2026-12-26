# SPDX-License-Identifier: Apache-2.0
"""Explicit geometric/wave optics and Newtonian/relativistic stellar models."""
import math
from .physics_model_support import *
from .quantity_laws import _DIMLESS,_LENGTH,_SPEED,_MASS,_ENERGY,_FREQUENCY,_TEMPERATURE

C=299792458.
G=6.67430e-11
SIGMA=5.670374419e-8
FLUX_DENSITY=(1,0,-3,0,0,0)
N1=R(_DIMLESS,"1","refractive index of incident medium","incident refractive index","incident index","n1",domain="positive")
N2=R(_DIMLESS,"1","refractive index of transmitted medium","transmitted refractive index","transmitted index","n2",domain="positive")
LAM=R(_LENGTH,"m","vacuum wavelength","wavelength","λ",domain="positive")
D=R(_LENGTH,"m","distance","observer distance","distance from observer","d",domain="positive")
M=R(_MASS,"kg","central mass","mass of central body","mass","M",domain="positive")
A=R(_LENGTH,"m","semimajor axis","semi-major axis","semi major axis","a",domain="positive")
RAD=R(_LENGTH,"m","orbital radius","radius","radial distance","r",domain="positive")
TEM=R(_TEMPERATURE,"K","effective temperature","absolute temperature","temperature","T",domain="positive")

def _image(x):
    f,u=x["f"],x["u"]
    if f==0 or f==u:
        raise ValueError("zero focal length or image at infinity")
    return f*u/(u-f)

def _critical(x):
    if x["n1"]<=x["n2"]:
        raise ValueError("no total internal reflection under stated incidence")
    return math.asin(x["n2"]/x["n1"])

def _radius_orbit(x,key):
    rp,ra=x["rp"],x["ra"]
    if ra<rp:
        raise ValueError("apsis order")
    a=(ra+rp)/2
    e=(ra-rp)/(ra+rp)
    mu=G*x["m"]
    h=math.sqrt(mu*a*(1-e**2))
    return {"a":a,"e":e,"t":2*math.pi*math.sqrt(a**3/mu),"vp":h/rp,
            "va":h/ra,"h":h,"energy":-mu/(2*a)}[key]

def _vis_viva(x):
    if x["r"]>=2*x["a"]:
        raise ValueError("invalid bound ellipse")
    return math.sqrt(G*x["m"]*(2/x["r"]-1/x["a"]))

def _gr_factor(x):
    rs=2*G*x["m"]/C**2
    if x["r"]<=rs:
        raise ValueError("static observer inside horizon")
    return math.sqrt(1-rs/x["r"])

def _doppler(x):
    beta=x["v"]/C
    if abs(beta)>=1:
        raise ValueError("light-speed boundary")
    return math.sqrt((1-beta)/(1+beta))

def _rect_modes(x,k):
    m,n=x["m"],x["n"]
    if int(m)!=m or int(n)!=n or (m==0 and n==0):
        raise ValueError("TE00 mode absent")
    cutoff=.5*C*math.hypot(m/x["a"],n/x["b"])
    if k=="cutoff":
        return cutoff
    if x["f"]<=cutoff:
        raise ValueError("nonpropagating mode")
    factor=math.sqrt(1-(cutoff/x["f"])**2)
    return {"vg":C*factor,"vp":C/factor,"lambda_g":C/(x["f"]*factor)}[k]

def _reflectance(x):
    return ((x["n1"]-x["n2"])/(x["n1"]+x["n2"]))**2

def _luminosity(x):
    return 4*math.pi*x["r"]**2*SIGMA*x["t"]**4

def _fraunhofer(x):
    val=x["m"]*x["lambda"]/x["s"]
    if abs(val)>1:
        raise ValueError("nonexistent propagating order")
    return math.asin(val)

_MODES={
    "a":R(_LENGTH,"m","waveguide width","width","a",domain="positive"),
    "b":R(_LENGTH,"m","waveguide height","height","b",domain="positive"),
    "m":R(_DIMLESS,"1","mode index m","mode m","m",domain="nonnegative"),
    "n":R(_DIMLESS,"1","mode index n","mode n","n",domain="nonnegative")
}
_MODELS=(
    Model("signed_thin_lens",("thin lens with real object using real-is-positive sign convention","thin lens using real-is-positive sign convention",
                     "ideal thin lens with positive real object distance"),
          {"f":R(_LENGTH,"m","signed focal length","focal length","f"),
           "u":R(_LENGTH,"m","object distance","real object distance","u",domain="positive")},{
        "v":(R(_LENGTH,"m","signed image distance","image distance","v"),"1/f=1/u+1/v",_image),
        "m":(R(_DIMLESS,"1","signed transverse magnification","signed magnification","magnification"),"m=-v/u",lambda x:-_image(x)/x["u"]),
        "p":(R(INV_LENGTH,"1/m","optical power","lens power"),"P=1/f",lambda x:1/x["f"])}),
    Model("normal_incidence_fresnel",("normally incident plane wave at an interface between two lossless nonmagnetic media",
                    "normal incidence at an interface between two lossless nonmagnetic media",
                    "normal-incidence interface between lossless nonmagnetic media"),
          {"n1":N1,"n2":N2},{
        "r":(R(_DIMLESS,"1","power reflection coefficient","reflectance","reflected fraction"),"R=((n1−n2)/(n1+n2))²",_reflectance),
        "t":(R(_DIMLESS,"1","power transmission coefficient","transmittance","transmitted fraction"),"T=1−R",lambda x:1-_reflectance(x)),
        "a":(R(_DIMLESS,"1","electric field reflection amplitude coefficient","signed electric field reflection coefficient"),"r=(n1−n2)/(n1+n2)",lambda x:(x["n1"]-x["n2"])/(x["n1"]+x["n2"]))}),
    Model("brewster_critical",("lossless nonmagnetic dielectric interface","interface between two lossless nonmagnetic dielectrics"),
          {"n1":N1,"n2":N2},{
        "b":(R(ANGLE,"rad","Brewster angle","Brewster's angle"),"θ_B=atan(n2/n1)",lambda x:math.atan(x["n2"]/x["n1"])),
        "c":(R(ANGLE,"rad","critical angle for total internal reflection","critical angle"),"θ_c=asin(n2/n1), n1>n2",_critical)}),
    Model("double_slit_paraxial",("double-slit interference in the small-angle approximation","paraxial Young double slit experiment",
                                 "Young's double-slit experiment in the small-angle approximation"),
          {"lambda":LAM,"s":R(_LENGTH,"m","slit separation","center-to-center separation","slit spacing","d",domain="positive"),
           "l":R(_LENGTH,"m","screen distance","distance to screen","L",domain="positive")},{
        "spacing":(R(_LENGTH,"m","bright fringe spacing","fringe spacing","fringe separation"),"Δy=λL/d",lambda x:x["lambda"]*x["l"]/x["s"])}),
    Model("diffraction_grating_order",("normally illuminated diffraction grating in vacuum","normal incidence on a diffraction grating in vacuum"),
          {"lambda":LAM,"s":R(_LENGTH,"m","grating spacing","grating period","line spacing","d",domain="positive"),
           "m":R(_DIMLESS,"1","signed diffraction order","diffraction order","order","m")},{
        "angle":(R(ANGLE,"rad","signed diffraction angle","diffraction angle"),"sinθ=mλ/d",lambda x:_fraunhofer(x) if x["m"].is_integer() else math.nan)}),
    Model("elliptical_apsis_orbit",("Newtonian elliptical test-particle orbit","Newtonian test particle in an elliptical orbit"),
          {"m":M,"rp":R(_LENGTH,"m","periapsis distance","pericenter distance","perihelion distance","r_p",domain="positive"),
           "ra":R(_LENGTH,"m","apoapsis distance","apocenter distance","aphelion distance","r_a",domain="positive")},{
        "a":(A,"a=(rp+ra)/2",lambda x:_radius_orbit(x,"a")),
        "e":(R(_DIMLESS,"1","eccentricity","e"),"e=(ra−rp)/(ra+rp)",lambda x:_radius_orbit(x,"e")),
        "t":(R(TIME,"s","orbital period","period","T"),"T=2πsqrt(a³/GM)",lambda x:_radius_orbit(x,"t")),
        "vp":(R(_SPEED,"m/s","speed at periapsis","periapsis speed","pericenter speed","perihelion speed"),"v_p=h/rp; h=sqrt(GMa(1−e²))",lambda x:_radius_orbit(x,"vp")),
        "va":(R(_SPEED,"m/s","speed at apoapsis","apoapsis speed","apocenter speed","aphelion speed"),"v_a=h/ra",lambda x:_radius_orbit(x,"va")),
        "h":(R(SPEC_MOMENTUM,"m^2/s","specific angular momentum"),"h=sqrt(GMa(1−e²))",lambda x:_radius_orbit(x,"h")),
        "energy":(R(SPEC_ENERGY,"J/kg","specific orbital energy","specific mechanical energy"),"ε=−GM/(2a)",lambda x:_radius_orbit(x,"energy"))}),
    Model("newtonian_vis_viva",("Newtonian bound Kepler orbit","test particle in a Newtonian bound Kepler orbit",
                                "Newtonian elliptical orbit"),
          {"m":M,"a":A,"r":RAD},{
        "v":(R(_SPEED,"m/s","orbital speed","speed"),"v²=GM(2/r−1/a)",_vis_viva),
        "e":(R(SPEC_ENERGY,"J/kg","specific orbital energy"),"ε=−GM/(2a)",lambda x:-G*x["m"]/(2*x["a"]) if _vis_viva(x)>0 else math.nan)}),
    Model("static_schwarzschild_frequency",("static photon emitter outside a Schwarzschild mass observed at infinity",
                            "static light emitter in Schwarzschild spacetime observed at infinity"),
          {"m":M,"r":R(_LENGTH,"m","emission radius","Schwarzschild radial coordinate","radius","r",domain="positive"),
           "f":R(_FREQUENCY,"Hz","locally emitted frequency","emitted frequency","local frequency",domain="positive")},{
        "fobs":(R(_FREQUENCY,"Hz","frequency observed at infinity","observed frequency"),"ν∞=ν_local sqrt(1−2GM/(rc²))",lambda x:x["f"]*_gr_factor(x)),
        "z":(R(_DIMLESS,"1","gravitational redshift","redshift"),"1+z=1/sqrt(1−2GM/(rc²))",lambda x:1/_gr_factor(x)-1)}),
    Model("longitudinal_relativistic_doppler",("relativistic longitudinal Doppler shift with positive recession velocity",
                                 "longitudinal relativistic Doppler effect with signed recession velocity"),
          {"v":R(_SPEED,"m/s","signed recession velocity","recession velocity","v"),"f":R(_FREQUENCY,"Hz","emitted frequency","rest-frame frequency","source frequency",domain="positive")},{
        "fobs":(R(_FREQUENCY,"Hz","observed frequency","received frequency"),"ν_obs=ν_emit sqrt((1−β)/(1+β))",lambda x:x["f"]*_doppler(x)),
        "z":(R(_DIMLESS,"1","Doppler redshift","redshift"),"z=ν_emit/ν_obs−1",lambda x:1/_doppler(x)-1)}),
    Model("spherical_blackbody_flux",("spherical blackbody star with isotropic emission","spherical blackbody radiating star"),
          {"r":R(_LENGTH,"m","stellar radius","radius","R",domain="positive"),"t":TEM,"d":D},{
        "l":(R(POWER,"W","bolometric luminosity","luminosity","total radiant power"),"L=4πR²σT⁴",_luminosity),
        "f":(R(FLUX_DENSITY,"W/m^2","bolometric flux at observer","observed bolometric flux","bolometric flux"),"F=L/(4πd²)",lambda x:_luminosity(x)/(4*math.pi*x["d"]**2))}),
    Model("rectangular_waveguide_cutoff",("vacuum-filled rectangular waveguide TE mode","rectangular vacuum waveguide transverse-electric mode"),
          _MODES,{"cutoff":(R(_FREQUENCY,"Hz","cutoff frequency"),"f_c=c/2 sqrt((m/a)²+(n/b)²)",lambda x:_rect_modes(x,"cutoff"))}),
    Model("rectangular_waveguide_propagation",("vacuum-filled rectangular waveguide TE mode","rectangular vacuum waveguide transverse-electric mode"),
          {**_MODES,"f":R(_FREQUENCY,"Hz","operating frequency","frequency","f",domain="positive")},{
        "cutoff":(R(_FREQUENCY,"Hz","cutoff frequency"),"f_c=c/2 sqrt((m/a)²+(n/b)²)",lambda x:_rect_modes(x,"cutoff")),
        "vg":(R(_SPEED,"m/s","group velocity","group speed"),"v_g=c sqrt(1−(f_c/f)²)",lambda x:_rect_modes(x,"vg")),
        "vp":(R(_SPEED,"m/s","phase velocity","phase speed"),"v_p=c/sqrt(1−(f_c/f)²)",lambda x:_rect_modes(x,"vp")),
        "lambda_g":(R(_LENGTH,"m","guide wavelength","guided wavelength"),"λ_g=c/(f sqrt(1−(f_c/f)²))",lambda x:_rect_modes(x,"lambda_g"))})
)
def find_optical_astro_models(question,choices):
    return solve_models(_MODELS,question,choices)
