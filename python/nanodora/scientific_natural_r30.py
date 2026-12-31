# SPDX-License-Identifier: Apache-2.0
"""Textbook scientific relations directly from ordinary subject-relation prose.

A bounded grammar requires all model conditions, every observation and one
requested role to be present. No model-name label, dataset content, candidate
feature, guessed number or discarded assumption selects a law. Units, domains,
subject and complete consumption are checked before candidate comparison.
"""
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
import math
import re
from .physics_model_support import (
    Role, R, admissible, exact_choice, physical_unit, target_request,
    ANGLE, TIME, POWER, FIELD_B,
)
from .quantity_laws import (
    _DIMLESS, _MASS, _LENGTH, _VOLUME, _DENSITY, _SPEED, _FREQUENCY, _ENERGY,
    _PRESSURE, _TEMPERATURE, _AMOUNT, _CURRENT, _VOLTAGE, _RESISTANCE,
    _ACCELERATION, _FORCE, _SPRING_CONSTANT, Unit, _QTY, _number,
)
from .scientific_prose_adapter import _read

PI=math.pi
G=6.67430e-11
C=299792458.
H=6.62607015e-34
E=1.602176634e-19
KB=1.380649e-23
RG=8.31446261815324
EPS=8.8541878188e-12
MU=1.25663706212e-6
SIGMA=5.670374419e-8
ME=9.1093837139e-31

# Distinct dimensions and explicit domains; aliases are supplied by each law.
def r(dims,unit,domain="any"):
    return R(dims,unit,domain=domain)
N=r(_DIMLESS,"1"); P=r(_DIMLESS,"1","positive")
NN=r(_DIMLESS,"1","nonnegative"); Q=r(_DIMLESS,"1","probability")
CNT=r(_DIMLESS,"1","count")
M=r(_MASS,"kg","positive"); M0=r(_MASS,"kg","nonnegative")
L=r(_LENGTH,"m","positive"); L0=r(_LENGTH,"m","nonnegative")
LS=r(_LENGTH,"m"); AREA=r((0,2,0,0,0,0),"m^2","positive")
VOL=r(_VOLUME,"m^3","positive")
V=r(_SPEED,"m/s","positive"); V0=r(_SPEED,"m/s","nonnegative")
VS=r(_SPEED,"m/s"); A=r(_ACCELERATION,"m/s^2","positive")
AS=r(_ACCELERATION,"m/s^2"); F=r(_FORCE,"N","positive")
FS=r(_FORCE,"N"); T=r(TIME,"s","positive"); T0=r(TIME,"s","nonnegative")
TEMP=r(_TEMPERATURE,"K","positive"); DT=r(_TEMPERATURE,"K")
ENERGY=r(_ENERGY,"J"); ENP=r(_ENERGY,"J","positive")
MOM=r((1,1,-1,0,0,0),"kg m/s"); W=r(POWER,"W")
FREQ=r(_FREQUENCY,"Hz","positive"); ANG=r(ANGLE,"rad")
PRESS=r(_PRESSURE,"Pa","positive"); DENS=r(_DENSITY,"kg/m^3","positive")
SPR=r(_SPRING_CONSTANT,"N/m","positive")
VOLT=r(_VOLTAGE,"V","positive"); RES=r(_RESISTANCE,"ohm","positive")
CUR=r(_CURRENT,"A","nonnegative")
CAP=r((-1,-2,4,0,0,2),"F","positive")
CHR=r((0,0,1,0,0,1),"C"); CHRP=r((0,0,1,0,0,1),"C","positive")
EF=r((1,1,-3,0,0,-1),"V/m"); BF=r(FIELD_B,"T","positive")
LINEN=r((0,-1,0,0,0,0),"m^-1","positive")
MOL=r(_AMOUNT,"mol","positive"); MOL0=r(_AMOUNT,"mol","nonnegative")
MM=r((1,0,0,0,-1,0),"kg/mol","positive")
CONC=r((0,-3,0,0,1,0),"mol/m^3","positive")
CONC0=r((0,-3,0,0,1,0),"mol/m^3","nonnegative")
RATE=r((0,-3,-1,0,1,0),"mol/m^3/s","positive")
MOLEN=r((1,2,-2,0,-1,0),"J/mol")
MOLENP=r((1,2,-2,0,-1,0),"J/mol","positive")
MOLENT=r((1,2,-2,-1,-1,0),"J/mol/K")
HC=r((0,2,-2,-1,0,0),"J/kg/K","positive")
HEAT=r((1,2,-2,-1,0,0),"J/K","positive")
EXT=r((0,2,0,0,-1,0),"m^2/mol","positive")

@dataclass(frozen=True)
class Rule:
    name:str
    texts:tuple
    fields:dict
    outputs:dict
    subjects:tuple

def rule(name,texts,fields,*outputs,subjects=()):
    # Keep names distinct and witnesses fully consumed. Outputs use aliases
    # for common question words, not for inferring the underlying conditions.
    return Rule(name,(texts,) if isinstance(texts,str) else tuple(texts),fields,
        {key:(Role(role.dimensions,role.si,tuple(aliases.split("|")),role.domain),formula,fn)
          for key,role,aliases,formula,fn in outputs},tuple(subjects))

def check(condition,value):
    if not condition:raise ValueError("scope or physical boundary")
    return value

def classical(v):
    return abs(v)<=.01*C

def lens_image(d):
    if d["s"]==d["f"]:raise ValueError("focus at infinity")
    return d["f"]*d["s"]/(d["s"]-d["f"])

def elastic(d,which):
    m,M,u,v=(d[k] for k in ("m","M","u","v"))
    if not classical(u) or not classical(v):raise ValueError("nonrelativistic model")
    return ((m-M)*u+2*M*v)/(m+M) if which==1 else (2*m*u+(M-m)*v)/(m+M)

def stick(d):
    return check(classical(d["v"]),d["m"]*d["v"]/(d["m"]+d["M"]))

def temp_difference(a,b):
    return a-b

# Quantity placeholders retain their complete wording up to the next
# grammatical boundary. Named units are verified, never stripped as labels.
_ART=r"(?:a |an |the )?"
_BODY=r"(?:object|body|particle|block|cart|ball)"
_MOVE=r"(?:moves|travels|is moving|is travelling|is traveling|moving|travelling|traveling)"
_MASS_PHRASE=r"(?:of mass |with a mass of |with mass )"
_SPEED=r"(?:at (?:a speed of )?|with (?:a )?speed (?:of )?)"
_AND=r"(?:\s*,\s*|\s*;\s*|\s*\.\s+|\s+and\s+|\s+with\s+)"
_SCI=(
# Mechanics and orbital dynamics.
rule("classical_translating_body",
     (rf"{_ART}{_BODY} {_MASS_PHRASE}@m@ {_MOVE} {_SPEED}@v@",
      rf"{_ART}@m@ {_BODY} {_MOVE} {_SPEED}@v@",
      rf"{_ART}{_BODY} (?:has mass|has a mass of) @m@{_AND}(?:has (?:a )?speed of|{_MOVE} {_SPEED}) @v@"),
     {"m":M,"v":V0},
     ("ke",ENERGY,"kinetic energy|translational kinetic energy","K=mv^2/2",lambda d:check(classical(d["v"]),d["m"]*d["v"]**2/2)),
     ("p",MOM,"momentum magnitude|linear momentum magnitude|momentum","p=mv",lambda d:check(classical(d["v"]),d["m"]*d["v"])),subjects=("body","object","particle","block","cart","ball")),
rule("constant_parallel_force_work",
     (r"(?:a |the )?constant force(?: of magnitude| of)? @f@ (?:acts on|pushes|pulls) (?:an? |the )?(?:object|body|block|cart) (?:through|over|for) (?:a distance of )?@x@ (?:in the direction of the force|along the force direction)",
      r"(?:a |the )?(?:body|object|block) moves @x@ in the direction of a constant force of @f@"),
     {"f":F,"x":L0},("w",ENERGY,"work|work done|work done by the force","W=Fx",lambda d:d["f"]*d["x"])),
rule("force_work_at_angle",
     (r"(?:a |the )?constant force(?: of magnitude| of)? @f@ acts through (?:a displacement of magnitude |a displacement of )?@x@ at (?:an )?angle of @a@ to the (?:force|displacement)",
      r"(?:a |the )?displacement of magnitude @x@ makes an angle of @a@ with (?:a |the )?constant force of @f@"),
     {"f":F,"x":L0,"a":ANG},("w",ENERGY,"work|work done by the force","W=Fx cos(theta)",lambda d:check(0<=d["a"]<=PI,d["f"]*d["x"]*math.cos(d["a"])))),
rule("uniform_gravity_energy",
     (r"(?:a |the )?(?:body|object|mass) of mass @m@ is raised (?:vertically )?(?:through|by) (?:a height of )?@h@ (?:against constant gravity of|in a uniform gravitational field of) @g@",
      r"(?:a |the )?mass of @m@ (?:rises|is lifted) by @h@ (?:with|where) gravitational acceleration (?:is|equals) @g@"),
     {"m":M,"h":L0,"g":A},
     ("u",ENERGY,"increase in gravitational potential energy|gravitational potential energy increase|change in gravitational potential energy","Delta U=mgh",lambda d:d["m"]*d["g"]*d["h"])),
rule("from_rest_constant_acceleration",
     (rf"{_ART}{_BODY} (?:starts from rest|starts at rest|is initially at rest) and (?:accelerates uniformly|has constant acceleration) (?:at |of )?@a@ for @t@",
      rf"{_ART}{_BODY} (?:accelerates uniformly|has constant acceleration) (?:at |of )?@a@ from rest for @t@"),
     {"a":A,"t":T0},
     ("v",V0,"final speed|speed|speed at the end","v=at",lambda d:check(classical(d["a"]*d["t"]),d["a"]*d["t"])),
     ("x",L0,"distance traveled|distance travelled|distance|displacement magnitude","s=at^2/2",lambda d:check(classical(d["a"]*d["t"]),d["a"]*d["t"]**2/2)),subjects=("body","object","particle","block","cart")),
rule("signed_one_dimensional_acceleration",
     r"(?:a |the )?(?:particle|body|cart) moving along (?:the )?(?:x axis|x-axis|a straight line) has initial velocity @u@{sep}(?:constant )?acceleration (?:of |is )?@a@{sep}(?:elapsed time|duration) (?:of |is )?@t@".format(sep=_AND),
     {"u":VS,"a":AS,"t":T0},
     ("v",VS,"final velocity|velocity","v=u+at",lambda d:check(classical(d["u"]) and classical(d["u"]+d["a"]*d["t"]),d["u"]+d["a"]*d["t"])),
     ("x",LS,"signed displacement|displacement","x=ut+at^2/2",lambda d:check(classical(d["u"]) and classical(d["u"]+d["a"]*d["t"]),d["u"]*d["t"]+d["a"]*d["t"]**2/2))),
rule("sticking_two_body_collision",
     (r"(?:a |the )?(?:body|cart|block|mass) of mass @m@ (?:moving|travelling|traveling) at @v@ (?:hits|collides with|strikes) (?:an? |the )?(?:initially )?stationary (?:body|cart|block|mass) of mass @M@ and (?:they stick together|sticks to it)",
      r"(?:a |the )?mass of @m@ moving at @v@ and a stationary mass of @M@ (?:collide and stick together|undergo a perfectly inelastic collision)"),
     {"m":M,"v":V0,"M":M},
     ("u",V0,"combined speed|final speed|common speed|speed after collision","u=m v/(m+M)",stick),
     ("loss",ENERGY,"kinetic energy lost|loss of kinetic energy","Delta K=m v^2/2-(m+M)u^2/2",lambda d:d["m"]*d["v"]**2/2-(d["m"]+d["M"])*stick(d)**2/2)),
rule("head_on_elastic_collision",
     r"(?:two |the two )?(?:bodies|particles|carts) of masses @m@ and @M@ have (?:initial )?velocities @u@ and @v@ respectively (?:along the same axis|along one axis|in one dimension) and collide elastically",
     {"m":M,"M":M,"u":VS,"v":VS},
     ("v1",VS,"first body's final velocity|first particle final velocity|final velocity of the first body","v1=((m-M)u+2Mv)/(m+M)",lambda d:elastic(d,1)),
     ("v2",VS,"second body's final velocity|second particle final velocity|final velocity of the second body","v2=(2mu+(M-m)v)/(m+M)",lambda d:elastic(d,2))),
rule("linear_stretch_spring",
     (r"(?:an? |the )?(?:ideal |linear |hookean )spring (?:with (?:a )?spring constant of|of spring constant|has (?:a )?spring constant of) @k@ (?:is stretched|is extended|is compressed) (?:from equilibrium )?by @x@",
      r"(?:an? |the )?(?:linear |ideal )?spring of stiffness @k@ is stretched through @x@"),
     {"k":SPR,"x":L0},("f",FS,"restoring force magnitude|force magnitude|spring force magnitude","|F|=kx",lambda d:d["k"]*d["x"]),
     ("e",ENERGY,"elastic potential energy|spring potential energy|stored energy","U=kx^2/2",lambda d:d["k"]*d["x"]**2/2),subjects=("spring",)),
rule("ideal_mass_spring_oscillator",
     (r"(?:a |the )?mass of @m@ oscillates on (?:an? |the )?(?:ideal |linear )?spring of (?:spring constant|stiffness) @k@ (?:without damping|with negligible damping)",
      r"(?:a |the )?mass of @m@ is attached to (?:an? |the )?spring of (?:spring constant|stiffness) @k@ and oscillates without friction"),
     {"m":M,"k":SPR},("t",T,"period|oscillation period","T=2pi sqrt(m/k)",lambda d:2*PI*math.sqrt(d["m"]/d["k"])),
     ("f",FREQ,"frequency|oscillation frequency","f=sqrt(k/m)/(2pi)",lambda d:math.sqrt(d["k"]/d["m"])/(2*PI))),
rule("small_swing_pendulum",
     (r"(?:a |the )?simple pendulum of length @l@ (?:oscillates|swings) (?:at small angles|with small amplitude|in the small angle limit) (?:where|with) gravitational acceleration (?:is|of) @g@",
      r"(?:a |the )?simple pendulum of length @l@ is in a uniform gravitational field of @g@ and oscillates at small amplitude"),
     {"l":L,"g":A},("t",T,"period|oscillation period","T=2pi sqrt(L/g)",lambda d:2*PI*math.sqrt(d["l"]/d["g"])),subjects=("pendulum",)),
rule("planetary_test_particle_orbit",
     (r"(?:a |the )?(?:small |test )?(?:satellite|test particle) (?:moves|travels) in a circular orbit of radius @r@ around (?:a |the )?much more massive (?:planet|star|body) of mass @m@ (?:under Newtonian gravity|in Newtonian gravity)",
      r"(?:a |the )?satellite of negligible mass orbits (?:a |the )?(?:planet|star) of mass @m@ in a circular orbit of radius @r@"),
     {"m":M,"r":L},
     ("v",V,"orbital speed|speed","v=sqrt(GM/r)",lambda d:check(G*d["m"]/(d["r"]*C*C)<1e-4,math.sqrt(G*d["m"]/d["r"]))),
     ("t",T,"orbital period|period","T=2pi sqrt(r^3/GM)",lambda d:check(G*d["m"]/(d["r"]*C*C)<1e-4,2*PI*math.sqrt(d["r"]**3/(G*d["m"])))),
     ("a",A,"centripetal acceleration magnitude|centripetal acceleration|gravitational acceleration","a=GM/r^2",lambda d:check(G*d["m"]/(d["r"]*C*C)<1e-4,G*d["m"]/d["r"]**2)),subjects=("satellite","test particle")),
rule("spherical_surface_gravity",
     (r"(?:a |the )?(?:nonrotating )?spherical (?:planet|star|celestial body) has mass @m@{sep}(?:a )?radius (?:of |is )?@r@".format(sep=_AND),
      r"(?:a |the )?nonrotating spherical (?:planet|body) of mass @m@ has (?:a )?radius of @r@"),
     {"m":M,"r":L},
     ("g",A,"Newtonian surface gravity|gravitational acceleration at the surface|surface gravity","g=GM/R^2",lambda d:check(G*d["m"]/(d["r"]*C*C)<1e-4,G*d["m"]/d["r"]**2)),
     ("e",V,"escape speed from the surface|Newtonian escape speed from the surface|escape velocity","v=sqrt(2GM/R)",lambda d:check(G*d["m"]/(d["r"]*C*C)<1e-4,math.sqrt(2*G*d["m"]/d["r"])))),
# Waves, light and electrical quantities.
rule("wave_frequency_wavelength",
     (r"(?:a |the )?wave has (?:a )?frequency (?:of )?@f@{sep}(?:a )?wavelength (?:of |is )?@l@".format(sep=_AND),
      r"(?:a |the )?wave of wavelength @l@ oscillates at (?:a frequency of )?@f@"),
     {"f":FREQ,"l":L},("v",V,"wave speed|phase speed|speed","v=f lambda",lambda d:d["f"]*d["l"]),subjects=("wave",)),
rule("vacuum_light_wavelength",
     (r"(?:a |the )?photon has (?:a )?(?:vacuum )?wavelength (?:of )?@l@",
      r"(?:a |the )?photon of wavelength @l@ (?:travels|propagates) in (?:a )?vacuum",
      r"(?:light|electromagnetic radiation) in (?:a )?vacuum has (?:a )?wavelength (?:of )?@l@"),
     {"l":L},("e",ENP,"photon energy|energy","E=hc/lambda",lambda d:H*C/d["l"]),
     ("f",FREQ,"frequency|photon frequency","f=c/lambda",lambda d:C/d["l"]),subjects=("photon",)),
rule("vacuum_light_frequency",
     (r"(?:a |the )?photon has (?:a )?frequency (?:of )?@f@",
      r"(?:a |the )?photon of frequency @f@ (?:travels|propagates) in (?:a )?vacuum",
      r"(?:light|electromagnetic radiation) in (?:a )?vacuum has (?:a )?frequency (?:of )?@f@"),
     {"f":FREQ},("e",ENP,"photon energy|energy","E=hf",lambda d:H*d["f"]),
     ("l",L,"vacuum wavelength|wavelength","lambda=c/f",lambda d:C/d["f"]),subjects=("photon",)),
rule("nonrelativistic_de_broglie_body",
     (r"(?:a |the )?nonrelativistic particle of mass @m@ (?:moves|travels) at (?:a speed of )?@v@",
      r"(?:a |the )?particle of mass @m@ has (?:nonrelativistic )?speed @v@"),
     {"m":M,"v":V},("l",L,"de Broglie wavelength|matter wavelength|wavelength","lambda=h/(mv)",lambda d:check(classical(d["v"]),H/(d["m"]*d["v"]))),subjects=("particle",)),
rule("open_pipe_fundamental",
     (r"(?:a |the )?(?:pipe|tube) of length @l@ is open at both ends{sep}(?:the )?speed of sound (?:is|equals) @v@".format(sep=_AND),
      r"(?:an? |the )?pipe open at both ends of length @l@ has sound speed @v@"),
     {"l":L,"v":V},("f",FREQ,"fundamental frequency|lowest resonant frequency","f=v/(2L)",lambda d:d["v"]/(2*d["l"])),subjects=("pipe","tube")),
rule("one_closed_pipe_fundamental",
     r"(?:a |the )?(?:pipe|tube) of length @l@ is closed at one end and open at the other{sep}(?:the )?speed of sound (?:is|equals) @v@".format(sep=_AND),
     {"l":L,"v":V},("f",FREQ,"fundamental frequency|lowest resonant frequency","f=v/(4L)",lambda d:d["v"]/(4*d["l"])),subjects=("pipe","tube")),
rule("thin_lens_real_object",
     (r"(?:a |the )?real object is (?:placed |located )?@s@ (?:in front of|from) a thin (?:converging )?lens of (?:positive )?focal length @f@",
      r"(?:a |the )?thin converging lens of focal length @f@ has a real object at (?:a distance of )?@s@"),
     {"s":L,"f":L},
     ("v",LS,"signed image distance|image distance","1/f=1/s+1/v",lens_image),
     ("m",N,"signed transverse magnification|signed linear magnification","m=-v/s",lambda d:-lens_image(d)/d["s"]),subjects=("lens",)),
rule("single_slit_first_dark_fringe",
     r"(?:a |the )?single slit of width @a@ is illuminated (?:normally |at normal incidence )by (?:monochromatic )?light of wavelength @l@",
     {"a":L,"l":L},("theta",ANG,"angle of first dark minimum|angle of first diffraction minimum|first minimum angle","a sin(theta)=lambda",lambda d:check(d["l"]<=d["a"],math.asin(min(1,d["l"]/d["a"]))))),
rule("ohmic_resistor_voltage",
     (r"(?:a |the )?(?:ohmic |ideal )?resistor of resistance @r@ has (?:a )?(?:potential difference|voltage) of @u@ (?:across it|across its terminals)",
      r"(?:a |the )?potential difference of @u@ is applied across (?:an? |the )?(?:ohmic |ideal )?resistor of resistance @r@",
      r"(?:a |the )?@r@ (?:ohmic )?resistor is connected across (?:an? |the )?ideal @u@ (?:voltage source|battery)"),
     {"r":RES,"u":VOLT},("i",CUR,"current|current through the resistor|current magnitude","I=V/R",lambda d:d["u"]/d["r"]),
     ("p",W,"power|power dissipated|power dissipation","P=V^2/R",lambda d:d["u"]**2/d["r"]),subjects=("resistor",)),
rule("two_series_resistors",
     (r"(?:two )?(?:ideal )?resistors of resistances @r1@ and @r2@ are connected in series",
      r"(?:an? |the )?@r1@ resistor and (?:an? |the )?@r2@ resistor are connected in series"),
     {"r1":RES,"r2":RES},("r",RES,"equivalent resistance|total resistance","R=R1+R2",lambda d:d["r1"]+d["r2"])),
rule("two_parallel_resistors",
     (r"(?:two )?(?:ideal )?resistors of resistances @r1@ and @r2@ are connected in parallel",
      r"(?:an? |the )?@r1@ resistor and (?:an? |the )?@r2@ resistor are connected in parallel"),
     {"r1":RES,"r2":RES},("r",RES,"equivalent resistance|total resistance","1/R=1/R1+1/R2",lambda d:1/(1/d["r1"]+1/d["r2"]))),
rule("charge_on_linear_capacitor",
     (r"(?:an? |the )?(?:ideal |linear )?capacitor of capacitance @c@ (?:is charged to|has a potential difference of|has a voltage of) @v@",
      r"(?:a |the )?potential difference of @v@ is applied across (?:an? |the )?(?:ideal |linear )?capacitor of capacitance @c@"),
     {"c":CAP,"v":VOLT},("q",CHRP,"charge magnitude|stored charge|charge on one plate","Q=CV",lambda d:d["c"]*d["v"]),
     ("e",ENERGY,"stored energy|energy stored|electrostatic energy","U=CV^2/2",lambda d:d["c"]*d["v"]**2/2),subjects=("capacitor",)),
rule("rc_series_time_constant",
     r"(?:an? |the )?ideal resistor of resistance @r@ and capacitor of capacitance @c@ are connected in series to form an RC circuit",
     {"r":RES,"c":CAP},("t",T,"time constant|RC time constant","tau=RC",lambda d:d["r"]*d["c"])),
rule("air_core_long_solenoid",
     r"(?:a |the )?long air core solenoid has (?:a )?turn density of @n@ and carries (?:a current of )?@i@",
     {"n":LINEN,"i":CUR},("b",r(FIELD_B,"T","nonnegative"),"magnetic flux density inside|magnetic field magnitude inside|magnetic flux density","B=mu0 nI",lambda d:MU*d["n"]*d["i"]),subjects=("solenoid",)),
rule("perpendicular_magnetic_force",
     r"(?:a |the )?(?:charged particle|particle) of charge magnitude @q@ (?:moves|travels) at @v@ perpendicular to a uniform magnetic field of @b@",
     {"q":CHRP,"v":V0,"b":BF},("f",FS,"magnetic force magnitude|force magnitude","F=|q|vB",lambda d:check(d["v"]<C,d["q"]*d["v"]*d["b"])),subjects=("particle",)),
# Thermodynamics and fluid mechanics.
rule("ideal_gas_from_amount_temperature_pressure",
     (r"(?:an? |the )?ideal gas (?:contains|consists of) @n@ (?:of gas )?at (?:an absolute )?temperature of @t@ and (?:a )?pressure of @p@",
      r"@n@ of (?:an? )?ideal gas (?:is|are) at @t@ and @p@"),
     {"n":MOL,"t":TEMP,"p":PRESS},("v",VOL,"gas volume|volume","V=nRT/P",lambda d:d["n"]*RG*d["t"]/d["p"]),subjects=("gas",)),
rule("ideal_gas_from_amount_volume_temperature",
     (r"@n@ of (?:an? )?ideal gas occupies (?:a volume of )?@v@ at (?:an absolute temperature of )?@t@",
      r"(?:an? |the )?ideal gas contains @n@{sep}(?:occupies|has (?:a )?volume of) @v@{sep}(?:is |at )?(?:at )?(?:an absolute )?temperature (?:of |is )?@t@".format(sep=_AND)),
     {"n":MOL,"v":VOL,"t":TEMP},("p",PRESS,"gas pressure|pressure","P=nRT/V",lambda d:d["n"]*RG*d["t"]/d["v"]),subjects=("gas",)),
rule("ideal_gas_amount_from_pvt",
     (r"(?:an? |the )?ideal gas occupies (?:a volume of )?@v@ at (?:a pressure of )?@p@ and (?:an absolute temperature of )?@t@",
      r"(?:an? |the )?ideal gas at @p@ and @t@ occupies @v@"),
     {"v":VOL,"p":PRESS,"t":TEMP},("n",MOL,"amount of gas|amount of substance|number of moles|gas amount","n=PV/(RT)",lambda d:d["p"]*d["v"]/(RG*d["t"])),subjects=("gas",)),
rule("ideal_gas_absolute_temperature",
     r"@n@ of (?:an? )?ideal gas occupies (?:a volume of )?@v@ at (?:a pressure of )?@p@",
     {"n":MOL,"v":VOL,"p":PRESS},("t",TEMP,"absolute temperature|gas temperature|temperature","T=PV/(nR)",lambda d:d["p"]*d["v"]/(RG*d["n"])),subjects=("gas",)),
rule("constant_heat_capacity_temperature_rise",
     (r"(?:a |the )?(?:sample|body|material) of mass @m@ and constant specific heat capacity @c@ (?:is heated|warms) from @t1@ to @t2@ without (?:a )?phase change",
      r"(?:a |the )?@m@ sample of specific heat capacity @c@ changes temperature from @t1@ to @t2@ without phase change"),
     {"m":M,"c":HC,"t1":TEMP,"t2":TEMP},
     ("q",ENERGY,"heat supplied|heat added|signed heat transfer|heat absorbed","Q=mc(T2-T1)",lambda d:d["m"]*d["c"]*(d["t2"]-d["t1"])),subjects=("sample","body")),
rule("ideal_heat_engine_first_law",
     r"(?:a |the )?cyclic heat engine (?:absorbs|takes in) (?:heat of )?@qh@ from (?:a |the )?hot reservoir and (?:rejects|releases) (?:heat of )?@qc@ to (?:a |the )?cold reservoir per cycle",
     {"qh":ENP,"qc":ENERGY},("w",ENERGY,"net work per cycle|work output|work done per cycle","W=Qh-Qc",lambda d:check(0<=d["qc"]<=d["qh"],d["qh"]-d["qc"])),
     ("eta",Q,"thermal efficiency|efficiency","eta=1-Qc/Qh",lambda d:check(0<=d["qc"]<=d["qh"],1-d["qc"]/d["qh"])),subjects=("engine",)),
rule("carnot_engine_from_reservoirs",
     (r"(?:a |the )?(?:reversible |Carnot )?Carnot (?:heat )?engine operates between (?:a hot reservoir at )?@th@ and (?:a cold reservoir at )?@tc@",
      r"(?:a |the )?reversible heat engine operates between a hot reservoir at @th@ and a cold reservoir at @tc@"),
     {"th":TEMP,"tc":TEMP},("eta",Q,"thermal efficiency|maximum theoretical efficiency|efficiency","eta=1-Tc/Th",lambda d:check(d["tc"]<=d["th"],1-d["tc"]/d["th"])),subjects=("engine",)),
rule("blackbody_total_emission",
     (r"(?:a |the )?blackbody of surface area @a@ (?:is|radiates) at (?:an absolute temperature of )?@t@",
      r"(?:a |the )?perfect blackbody has (?:a )?surface area of @a@ and (?:an absolute )?temperature of @t@"),
     {"a":AREA,"t":TEMP},("p",W,"emitted radiant power|total emitted power|radiated power","P=sigma A T^4",lambda d:SIGMA*d["a"]*d["t"]**4),subjects=("blackbody",)),
rule("isothermal_gas_kinetic_rms",
     r"(?:an? |the )?ideal gas at (?:an absolute temperature of )?@t@ contains molecules of (?:individual )?mass @m@",
     {"t":TEMP,"m":M},("v",V,"root mean square molecular speed|rms molecular speed|rms speed","v_rms=sqrt(3kT/m)",lambda d:check(3*KB*d["t"]/(d["m"]*C*C)<1e-4,math.sqrt(3*KB*d["t"]/d["m"])))),
rule("static_liquid_pressure_difference",
     (r"(?:a |the )?(?:homogeneous |incompressible )?liquid of density @rho@ is at rest (?:under constant gravity of|in a uniform gravitational field of) @g@{sep}(?:the )?depth (?:of interest )?(?:is|equals) @h@".format(sep=_AND),
      r"(?:a |the )?point (?:lies|is) @h@ below the surface of a static liquid of density @rho@ (?:where|with) gravitational acceleration (?:is|of) @g@"),
     {"rho":DENS,"g":A,"h":L0},("p",r(_PRESSURE,"Pa","nonnegative"),"pressure above surface pressure|gauge pressure relative to the surface|hydrostatic pressure difference","Delta P=rho g h",lambda d:d["rho"]*d["g"]*d["h"])),
rule("archimedes_buoyant_force",
     (r"(?:an? |the )?object displaces (?:a volume of )?@v@ of liquid of density @rho@ (?:where|with) gravitational acceleration (?:is|of) @g@",
      r"(?:an? |the )?object of volume @v@ is fully submerged in a liquid of density @rho@ under constant gravity of @g@"),
     {"v":VOL,"rho":DENS,"g":A},("f",F,"buoyant force|buoyancy force magnitude|buoyant force magnitude","F_b=rho g V",lambda d:d["rho"]*d["g"]*d["v"]),subjects=("object",)),
rule("incompressible_flow_continuity",
     r"(?:an? |the )?incompressible fluid flows steadily through a pipe of cross sectional area @a1@ at (?:a speed of )?@v1@ and then through a section of area @a2@",
     {"a1":AREA,"v1":V,"a2":AREA},("v",V,"speed in the second section|second section flow speed|second speed","A1 v1=A2 v2",lambda d:d["a1"]*d["v1"]/d["a2"]),
     ("q",r((0,3,-1,0,0,0),"m^3/s","positive"),"volumetric flow rate|volume flow rate","Q=A1 v1",lambda d:d["a1"]*d["v1"])),
)
_CHEM=(
# Independently stipulated generic chemistry; no laboratory procedures.
rule("mole_amount_from_mass",
     (r"(?:a |the )?(?:pure )?(?:sample|substance) has (?:a )?mass of @m@ and (?:a )?molar mass of @mm@",
      r"(?:a |the )?pure substance of molar mass @mm@ has a sample of mass @m@"),
     {"m":M,"mm":MM},("n",MOL,"amount of substance|number of moles|amount","n=m/M",lambda d:d["m"]/d["mm"]),subjects=("sample","substance")),
rule("amount_from_solute_concentration",
     (r"(?:a |the )?solution has (?:a )?volume of @v@ and (?:a )?(?:solute )?molar concentration of @c@",
      r"(?:a |the )?solution of volume @v@ contains a solute at (?:a concentration of )?@c@"),
     {"v":VOL,"c":CONC0},("n",MOL0,"solute amount|amount of solute|number of moles of solute","n=cV",lambda d:d["v"]*d["c"])),
rule("concentration_from_amount_solution_volume",
     (r"(?:a |the )?solution of (?:total )?volume @v@ contains @n@ of solute",
      r"(?:a |the )?solution contains @n@ of solute (?:in|and has) (?:a total |a )?volume of @v@"),
     {"v":VOL,"n":MOL0},("c",CONC0,"molar concentration|solute molarity|molarity|solute concentration","c=n/V",lambda d:d["n"]/d["v"])),
rule("conserved_solute_volume_change",
     r"(?:a |the )?solution initially has (?:a )?volume of @v1@ and (?:a )?solute concentration of @c1@{sep}(?:its |the )?volume (?:is changed|changes) to @v2@ without (?:any )?(?:gain or loss of solute|change in solute amount)".format(sep=_AND),
     {"v1":VOL,"c1":CONC0,"v2":VOL},
     ("c",CONC0,"final solute concentration|final molar concentration|final molarity","c2=c1 V1/V2",lambda d:d["c1"]*d["v1"]/d["v2"])),
rule("chemical_percent_yield",
     (r"(?:a |the )?reaction has (?:a )?theoretical yield of @th@ and (?:an )?actual yield of @ac@",
      r"(?:a |the )?reaction produces @ac@ compared with (?:a )?theoretical yield of @th@"),
     {"ac":M0,"th":M},("y",Q,"fractional yield|percent yield|percentage yield","Y=actual/theoretical",lambda d:check(d["ac"]<=d["th"],d["ac"]/d["th"]))),
rule("binary_isotope_mean_atomic_mass",
     (r"(?:an? |the )?element has two isotopes of masses @m1@ and @m2@ with (?:a )?fractional abundance of @p@ for the first isotope",
      r"(?:an? |the )?element has isotopes with masses @m1@ and @m2@{sep}(?:the )?relative abundance of the first isotope is @p@".format(sep=_AND)),
     {"m1":M,"m2":M,"p":Q},("m",M,"average atomic mass|mean atomic mass|weighted average atomic mass","mbar=p m1+(1-p)m2",lambda d:d["p"]*d["m1"]+(1-d["p"])*d["m2"])),
rule("ideal_gas_component_partial_pressure",
     r"(?:an? |the )?ideal gas mixture has (?:a )?total pressure of @p@ and (?:a )?mole fraction of @x@ for (?:one component|the component of interest|gas A)",
     {"p":PRESS,"x":Q},("p",r(_PRESSURE,"Pa","nonnegative"),"partial pressure|component partial pressure|partial pressure of gas A","P_i=x_i P_total",lambda d:d["p"]*d["x"])),
rule("ideal_gas_mass_density_pmt",
     r"(?:an? |the )?ideal gas of molar mass @m@ is at (?:a pressure of )?@p@ and (?:an absolute temperature of )?@t@",
     {"m":MM,"p":PRESS,"t":TEMP},("rho",DENS,"gas density|mass density|density","rho=PM/(RT)",lambda d:d["p"]*d["m"]/(RG*d["t"])),subjects=("gas",)),
rule("hydrogen_ion_activity_ph",
     r"(?:a |the )?solution has (?:a )?(?:dimensionless )?hydrogen ion activity of @a@",
     {"a":P},("ph",N,"pH|hydrogen ion activity pH","pH=-log10(a_H+)",lambda d:-math.log10(d["a"]))),
rule("ideal_dilute_hydrogen_concentration_ph",
     r"(?:an? |the )?ideal dilute aqueous solution has (?:a )?hydrogen ion concentration of @c@",
     {"c":CONC},("ph",N,"pH","pH=-log10([H+]/(1 mol/L))",lambda d:check(d["c"]<=100,-math.log10(d["c"]/1000)))),
rule("ideal_buffer_acid_base_ratio",
     (r"(?:an? |the )?ideal dilute buffer has (?:an acid )?pKa of @p@ and (?:a )?conjugate base to acid activity ratio of @r@",
      r"(?:a |the )?weak acid and its conjugate base form an ideal buffer with pKa @p@ and base to acid activity ratio @r@"),
     {"p":N,"r":P},("ph",N,"pH|buffer pH","pH=pKa+log10(a_base/a_acid)",lambda d:d["p"]+math.log10(d["r"]))),
rule("first_order_remaining_concentration",
     (r"(?:an? |the )?abstract first order (?:decay|reaction) starts with (?:an initial concentration of )?@c@ and has (?:a )?rate constant of @k@{sep}(?:the )?elapsed time (?:is|equals) @t@".format(sep=_AND),
      r"(?:a |the )?species undergoing simple first order decay has initial concentration @c@ and rate constant @k@{sep}(?:it decays |it is observed )?for @t@".format(sep=_AND)),
     {"c":CONC0,"k":FREQ,"t":T0},
     ("c",CONC0,"remaining concentration|final concentration","c=c0 exp(-kt)",lambda d:d["c"]*math.exp(-d["k"]*d["t"])),
     ("f",Q,"fraction remaining|remaining fraction","f=exp(-kt)",lambda d:math.exp(-d["k"]*d["t"])),
     ("half",T,"half life|half-life","t_half=ln(2)/k",lambda d:math.log(2)/d["k"])),
rule("arrhenius_temperature_rate_ratio",
     r"(?:a |the )?reaction follows the Arrhenius law with (?:constant prefactor and )?activation energy @e@ (?:and )?(?:a )?temperature change from @t1@ to @t2@ (?:at constant prefactor|with unchanged prefactor)",
     {"e":MOLENP,"t1":TEMP,"t2":TEMP},
     ("k",P,"final to initial rate constant ratio|ratio of final to initial rate constants","k2/k1=exp[(Ea/R)(1/T1-1/T2)]",lambda d:math.exp(d["e"]/RG*(1/d["t1"]-1/d["t2"])))),
rule("reaction_gibbs_signed_molar",
     (r"(?:a |the )?reaction at (?:an absolute temperature of )?@t@ has (?:a )?molar enthalpy change of @h@ and (?:a )?molar entropy change of @s@",
      r"(?:a |the )?reaction has (?:a )?molar enthalpy change of @h@ and (?:a )?molar entropy change of @s@ at @t@"),
     {"h":MOLEN,"s":MOLENT,"t":TEMP},
     ("g",MOLEN,"molar Gibbs free energy change|Gibbs free energy change|molar Gibbs energy change","Delta G=Delta H-T Delta S",lambda d:d["h"]-d["t"]*d["s"])),
rule("equilibrium_constant_free_energy",
     r"(?:a |the )?reaction at (?:an absolute temperature of )?@t@ has (?:a )?dimensionless equilibrium constant of @k@",
     {"t":TEMP,"k":P},("g",MOLEN,"standard molar Gibbs free energy change|standard Gibbs energy change|standard Gibbs free energy change","Delta G^0=-RT ln K",lambda d:-RG*d["t"]*math.log(d["k"]))),
rule("ideal_nondissociating_osmotic_pressure",
     r"(?:an? |the )?ideal dilute solution of (?:a )?non dissociating solute has (?:a )?molar concentration of @c@ at (?:an absolute temperature of )?@t@",
     {"c":CONC0,"t":TEMP},("p",r(_PRESSURE,"Pa","nonnegative"),"osmotic pressure","Pi=cRT",lambda d:d["c"]*RG*d["t"])),
rule("radiometric_beer_lambert",
     (r"(?:a |the )?dilute solution obeys the Beer Lambert law with (?:a )?molar absorption coefficient of @e@{sep}(?:a )?concentration (?:of |is )?@c@{sep}(?:an? )?(?:optical )?path length (?:of |is )?@l@".format(sep=_AND),
      r"(?:a |the )?solution of concentration @c@ has molar absorptivity @e@ and optical path length @l@ (?:under |following )?Beer Lambert law"),
     {"e":EXT,"c":CONC0,"l":L},
     ("a",NN,"absorbance|decadic absorbance","A=epsilon c L",lambda d:d["e"]*d["c"]*d["l"]),
     ("t",Q,"transmitted fraction|transmittance","T=10^-A",lambda d:10**(-d["e"]*d["c"]*d["l"]))),
rule("unimolecular_isomer_equilibrium",
     r"(?:two |the two )?ideal dilute species A and B interconvert at equilibrium as A (?:<=>|⇌|↔) B{sep}(?:the )?equilibrium concentrations (?:are|are given as) @a@ and @b@ respectively".format(sep=_AND),
     {"a":CONC,"b":CONC},("k",P,"equilibrium constant|A to B equilibrium constant","K=a_B/a_A=[B]/[A]",lambda d:d["b"]/d["a"])),
)
_BIO=(
# Abstract genotype frequencies, ecology and biological math (no organism
# interventions, disease-specific conditions or experimental design).
rule("half_life_fraction_decay",
     (r"(?:a |the )?(?:radioactive isotope|radioactive species|radioisotope) has (?:a )?half life of @h@{sep}(?:the )?elapsed time (?:is|equals) @t@".format(sep=_AND),
      r"(?:a |the )?radioactive isotope with (?:a )?half life of @h@ decays for @t@",
      r"(?:a |the )?radioactive isotope with (?:a )?half-life of @h@ decays for @t@"),
     {"h":T,"t":T0},("f",Q,"fraction of original nuclei remaining|fraction remaining|remaining fraction","f=2^(-t/t_half)",lambda d:2**(-d["t"]/d["h"])),
     ("df",Q,"fraction decayed|decayed fraction","1-f=1-2^(-t/t_half)",lambda d:-math.expm1(-math.log(2)*d["t"]/d["h"]))),
rule("half_life_mass_decay",
     r"(?:an? |the )?initial mass of @m@ of a radioactive isotope with (?:a )?half life of @h@ decays for @t@",
     {"m":M,"h":T,"t":T0},("m",M0,"remaining mass|mass of undecayed isotope","m=m0 2^(-t/t_half)",lambda d:d["m"]*2**(-d["t"]/d["h"]))),
rule("hardy_weinberg_recessive_frequency",
     (r"(?:a |the )?diploid population in Hardy[- ]Weinberg equilibrium has (?:a )?recessive allele frequency of @q@",
      r"In a diploid population in Hardy[- ]Weinberg equilibrium the frequency of the recessive allele is @q@"),
     {"q":Q},
     ("p",Q,"dominant allele frequency","p=1-q",lambda d:1-d["q"]),
     ("aa",Q,"recessive homozygote frequency|homozygous recessive frequency","q^2",lambda d:d["q"]**2),
     ("Aa",Q,"heterozygote frequency|heterozygous carrier frequency|carrier frequency","2pq",lambda d:2*(1-d["q"])*d["q"]),
     ("AA",Q,"dominant homozygote frequency|homozygous dominant frequency","p^2",lambda d:(1-d["q"])**2)),
rule("hardy_weinberg_recessive_phenotype",
     r"(?:a |the )?diploid population in Hardy[- ]Weinberg equilibrium has a completely recessive trait expressed by (?:a fraction of )?@f@ of individuals",
     {"f":Q},
     ("q",Q,"recessive allele frequency","q=sqrt(f)",lambda d:math.sqrt(d["f"])),
     ("h",Q,"heterozygote frequency|heterozygous carrier frequency|carrier frequency","2q(1-q)",lambda d:2*math.sqrt(d["f"])*(1-math.sqrt(d["f"])))),
rule("neutral_population_doubling",
     (r"(?:an? |the )?(?:ideal |abstract )?population starts with (?:a count of )?@n@ individuals and doubles every @dt@{sep}(?:the )?elapsed time (?:is|equals) @t@".format(sep=_AND),
      r"(?:an? |the )?population grows exponentially from @n@ individuals with a doubling time of @dt@ for @t@"),
     {"n":CNT,"dt":T,"t":T0},("n",P,"expected final population size|final population size|population size","N=N0 2^(t/d)",lambda d:d["n"]*2**(d["t"]/d["dt"]))),
rule("logistic_growth_rate_formula",
     r"(?:a |the )?population follows continuous logistic growth with (?:a )?carrying capacity of @k@{sep}(?:an )?intrinsic per capita growth rate (?:of |is )?@r@{sep}(?:a )?current population size (?:of |is )?@n@".format(sep=_AND),
     {"k":P,"r":FREQ,"n":NN},
     ("g",r(_FREQUENCY,"Hz"),"instantaneous population growth rate|instantaneous net growth rate","dN/dt=rN(1-N/K)",lambda d:d["r"]*d["n"]*(1-d["n"]/d["k"])),
     ("s",N,"fraction of carrying capacity occupied|population to carrying capacity ratio","N/K",lambda d:d["n"]/d["k"])),
rule("michaelis_menten_natural",
     (r"(?:an? |the )?enzyme follows Michaelis[- ]Menten kinetics with (?:a )?(?:Michaelis constant|Km) of @km@{sep}(?:a )?(?:maximum (?:reaction )?rate|Vmax) (?:of |is )?@vm@{sep}(?:a )?substrate concentration (?:of |is )?@s@".format(sep=_AND),
      r"(?:an? |the )?uninhibited enzyme obeying Michaelis[- ]Menten kinetics has Km @km@ and Vmax @vm@ at substrate concentration @s@"),
     {"km":CONC,"vm":RATE,"s":CONC0},
     ("v",r((0,-3,-1,0,1,0),"mol/m^3/s","nonnegative"),"initial reaction rate|reaction rate|initial velocity","v=Vmax[S]/(Km+[S])",lambda d:d["vm"]*d["s"]/(d["km"]+d["s"])),
     ("f",Q,"fraction of maximum rate|fraction of maximum velocity","v/Vmax=S/(Km+S)",lambda d:d["s"]/(d["km"]+d["s"])),subjects=("enzyme",)),
rule("single_independent_site_binding",
     r"(?:a |the )?ligand binds reversibly to one independent site per receptor with (?:an equilibrium )?dissociation constant of @kd@{sep}(?:the )?free ligand concentration (?:is|equals) @l@".format(sep=_AND),
     {"kd":CONC,"l":CONC0},("f",Q,"fractional site occupancy|fraction occupied|fraction of sites occupied","theta=L/(KD+L)",lambda d:d["l"]/(d["kd"]+d["l"]))),
rule("ecological_density_from_area",
     (r"(?:an? |the )?ecological survey counts @n@ individuals in (?:a sampled area of )?@a@",
      r"(?:a |the )?sampled habitat area of @a@ contains @n@ individuals"),
     {"n":CNT,"a":AREA},("d",r((0,-2,0,0,0,0),"m^-2"),"observed population density|number density per unit area|population density","density=N/A",lambda d:d["n"]/d["a"])),
rule("diploid_drift_sampling_variance",
     r"(?:an? |the )?ideal diploid Wright[- ]Fisher population of effective size @n@ has parental allele frequency @p@",
     {"n":CNT,"p":Q},("v",NN,"allele frequency sampling variance|offspring allele frequency variance","Var(p')=p(1-p)/(2Ne)",lambda d:d["p"]*(1-d["p"])/(2*d["n"]))),
rule("reproductive_mixture_selection",
     r"(?:a |the )?haploid population consists of two types with (?:an initial )?frequency @p@ for the first type and relative fitnesses @w1@ and @w2@ respectively",
     {"p":Q,"w1":P,"w2":P},
     ("p",Q,"first type frequency after selection|post selection frequency of the first type","p'=pw1/[pw1+(1-p)w2]",lambda d:d["p"]*d["w1"]/(d["p"]*d["w1"]+(1-d["p"])*d["w2"])),
     ("w",P,"mean relative fitness|mean fitness","wbar=pw1+(1-p)w2",lambda d:d["p"]*d["w1"]+(1-d["p"])*d["w2"])),
rule("abstract_ecology_two_trophic_transfers",
     r"(?:a |the )?food chain starts with @e@ of energy at the first trophic level{sep}(?:the )?next two trophic transfer efficiencies (?:are|are given as) @a@ and @b@ respectively".format(sep=_AND),
     {"e":ENP,"a":Q,"b":Q},("e",ENERGY,"energy reaching the third trophic level|third trophic level energy","E3=E1 eta12 eta23",lambda d:d["e"]*d["a"]*d["b"])),
)
RULES=(*_SCI,*_CHEM,*_BIO)

# Body grammar has no answer-dependent selection and is compiled once.
_PREFIX=re.compile(r"^(?:(?:consider|suppose|assume|given|imagine)\s+(?:that\s+)?|there is\s+)",re.I)
_ASK=re.compile(r"\b(?:what\s+(?:is|are|was|would be|will be)|calculate|determine|find|compute|evaluate|how much is)\s+",re.I)
_JOIN=re.compile(r"\s+(?:for|if|when|given that|in the case that)\s+",re.I)
_TAG=re.compile(r"@([A-Za-z][A-Za-z0-9]*)@")

@lru_cache(maxsize=512)
def _body_regex(text):
    # Restrict individual observation text length; every placeholder is
    # validated by the shared dimensional number parser.
    return re.compile(_TAG.sub(lambda m:r"(?P<"+m[1]+r">.{1,150}?)",text),re.I)

def _body(s):
    s=s.strip(" .,!?:;")
    return _PREFIX.sub("",s,count=1).strip()

_ATOMIC=Unit(_MASS,Fraction("1.66053906892e-27"))

def _natural_unit(text):
    if not isinstance(text,str):return None
    if text.strip() in {"u","amu","Da","dalton","daltons","atomic mass unit","atomic mass units"}:
        return _ATOMIC
    return physical_unit(text)

def _observed(raw,role):
    result=_read(raw,role)
    if result is not None:return result
    if role.dimensions==_MASS:
        m=_QTY.fullmatch(raw)
        if m and _natural_unit(m["unit"])==_ATOMIC:
            value=float(_number(m["number"])[0]*_ATOMIC.scale)
            if math.isfinite(value) and admissible(value,role.domain):return raw,value
    if role.dimensions==_TEMPERATURE:
        # Affine unit conversion is valid only for absolute temperature;
        # temperature differences never use an offset.
        from .finite_science_units import quantity
        try:
            q=quantity(raw,role.dimensions)
            if q and admissible(q[0],role.domain) and role.domain=="positive":
                return raw,q[0]
        except (ArithmeticError,ValueError,TypeError):pass
    return None

def _target(text,rule):
    s=text.strip(" .?!")
    s=re.sub(r"^(?:(?:the|its|a|an)\s+|value of\s+)*","",s,flags=re.I)
    s=re.sub(r"\s+(?:will|would)\s+(?:it\s+)?be$","",s,flags=re.I)
    s=re.sub(r",?\s+(?:expressed|measured|reported|given)\s+in\s+"," in ",s,flags=re.I)
    s=re.sub(r"\s*\(in ([^)]+)\)$",r" in \1",s,flags=re.I)
    variants={s}
    if rule.subjects:
        subjects="|".join(map(re.escape,rule.subjects))
        variants.add(re.sub(r"\s+of (?:the|this) (?:"+subjects+r")(?=\s+in\s+|$)","",s,flags=re.I))
        variants.add(re.sub(r"^(?:"+subjects+r")(?:'s|’s)\s+","",s,flags=re.I))
    hits=set()
    for text in variants:
        for key,(role,_,_) in rule.outputs.items():
            for label in role.names:
                m=re.fullmatch(re.escape(label)+r"(?:\s+in\s+(.+))?",text,re.I)
                if m is None:continue
                u=m[1]
                display=None
                if u:
                    display=_natural_unit(role.si if u.casefold()=="si units" else u)
                    if display is None or display.offset or display.dimensions!=role.dimensions:continue
                elif label.startswith(("percent ","percentage ")):
                    display=physical_unit("%")
                hits.add((key,display))
    return next(iter(hits)) if len(hits)==1 else None

def _choice(choices,value,role,display):
    # Local atomic mass unit support without changing prior readers.
    if role.dimensions!=_MASS:return exact_choice(choices,value,role,display)
    if not 2<=len(choices)<=26:return None
    hits=[]
    for i,text in enumerate(choices):
        if not isinstance(text,str) or len(text)>256:return None
        m=_QTY.fullmatch(text.strip())
        if m is None:return None
        unit=_natural_unit(m["unit"]) if m["unit"] else display
        if unit is None or unit.offset:return None
        if unit.dimensions!=role.dimensions:continue
        n,p=_number(m["number"])
        candidate,precision=float(n*unit.scale),float(p*unit.scale)
        tolerance=max(min(precision,abs(value)*.015),abs(value)*1e-9,1e-14 if value==0 else 0)
        if math.isfinite(candidate) and abs(candidate-value)<=tolerance:hits.append(i)
    return hits[0] if len(hits)==1 else None

def _views(question):
    ask=tuple(_ASK.finditer(question))
    if len(ask)!=1:return ()
    a=ask[0]
    if a.start()>0:
        if question[a.start()-1] not in " :;,.?!":return ()
        pre=_body(question[:a.start()])
        goal=question[a.end():].strip()
        return ((pre,goal),)
    # Goal-first questions name the complete observed state after a structural
    # connector; all splits remain candidates until full grammar validation.
    rest=question[a.end():]
    return tuple((_body(rest[m.end():]),rest[:m.start()].strip()) for m in _JOIN.finditer(rest))

def find_scientific_natural_r30(question,choices):
    if not isinstance(question,str) or not 12<=len(question)<=3200:return ()
    # Typographic adjective notation (2-kg) is value-unit punctuation, not
    # arithmetic subtraction. All remaining quantities are parsed in full.
    q=" ".join(question.replace("−","-").split()).rstrip(" .?!")
    q=re.sub(r"(?<=\d)-(?=[A-Za-zµμΩ]+(?:\b|/))"," ",q)
    interpretations={}
    for body,goal in _views(q):
        for rule in RULES:
            out=_target(goal,rule)
            if out is None:continue
            key,display=out
            role,law,operation=rule.outputs[key]
            for template in rule.texts:
                matched=_body_regex(template).fullmatch(body)
                if matched is None:continue
                values={};witness=[]
                for name,raw in matched.groupdict().items():
                    field=rule.fields[name]
                    result=_observed(raw.strip(),field)
                    if result is None:break
                    text,value=result
                    values[name]=value
                    witness.append((name,text,value,field.si))
                if set(values)!=set(rule.fields):continue
                # Equivalent alternative surface grammar is the same parse.
                ident=(rule.name,key,display,tuple(sorted(values.items())))
                interpretations[ident]=(role,law,operation,values,tuple(sorted(witness)))
    if len(interpretations)!=1:return ()
    (name,key,display,_),(role,law,operation,values,witness)=next(iter(interpretations.items()))
    try:
        result=float(operation(values))
        if not math.isfinite(result):return ()
        if role.domain!="any" and not admissible(result,role.domain):return ()
        choice=_choice(choices,result,role,display)
    except (ArithmeticError,ValueError,TypeError):return ()
    if choice is None:return ()
    trace=("complete subject-relation natural-language witness",*(f"observed {k}={raw} = {v:.17g} {u}" for k,raw,v,u in witness),
           f"law={law}",f"derived {key}={result:.17g} {role.si}")
    return ((choice,f"natural_r30:{name}:{key}",result,role.si,trace),)
