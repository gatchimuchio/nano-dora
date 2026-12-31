# SPDX-License-Identifier: Apache-2.0
"""Independent science and engineering natural-scope relation networks."""
from fractions import Fraction as F
from mmlu_r40q_natural import Role as R,Family,law as L,relation as E
P=lambda n,u="1":R(n,u,"positive")
N=lambda n,u="1":R(n,u,"nonnegative")
A=lambda n,u="1":R(n,u)
Q=lambda n:R(n,"rate","prob")
C=lambda n:R(n,"1","positive_count")
PI=F("3.141592653589793238462643383279")
GAS=F("8.31446261815324")
H=F("6.62607015e-34")
LIGHT=299792458
FAMILIES=[]
def add(n,s,roles,laws,pronouns="",approx=False):
    FAMILIES.append(Family(n,s,roles,laws,pronouns,approx))

# Mechanics: a single Newtonian object; every force is explicitly net force
# or its weight, never a guessed component or applied-force identity.
add("newtonian_object",r"(?:newtonian\s+)?(?:object|body|block|cart|particle|vehicle|car|truck|ball|stone|mass)",
 {"m":P("mass","kg"),"f":A("net force|resultant force","N"),"a":A("acceleration|accelerates|accelerating","m/s^2"),
  "v":N("speed|moves at|moving at","m/s"),"p":N("momentum magnitude|linear momentum magnitude","kg*m/s"),"K":N("kinetic energy","J"),
  "w":N("weight|gravitational force magnitude","N"),"g":P("gravitational acceleration|gravity","m/s^2"),
  "V":P("volume","m^3"),"rho":P("density|mass density","kg/m^3")},
 [E("Newton second law","f","m a"),E("linear momentum magnitude","p","m v"),L("kinetic energy",(2,"K"),(-1,"m v v")),
  E("weight","w","m g"),E("mass density","m","rho V")],r"object|body|block|cart|particle|vehicle|car|truck|ball|stone")

add("uniform_acceleration",r"(?:object|particle|car|vehicle|body|train|block|ball|cart)\s+(?:moving\s+)?(?:with|under)\s+constant acceleration|uniformly accelerated (?:object|particle|car|vehicle|body|train|block|ball|cart)",
 {"u":R("initial velocity|starts with velocity|initially moves with velocity","m/s","any",((r"(?:it\s+)?starts from rest",0),(r"(?:it is\s+)?initially at rest",0))),
  "v":R("final velocity|ends with velocity|reaches velocity","m/s","any",((r"(?:it\s+)?comes to rest",0),(r"(?:it\s+)?stops",0))),
  "a":A("acceleration|accelerates|accelerating","m/s^2"),"t":N("elapsed time|time|duration|for","s"),
  "s":A("displacement|signed displacement","m")},
 [L("velocity evolution",(1,"v"),(-1,"u"),(-1,"a t")),
  L("displacement evolution",(2,"s"),(-2,"u t"),(-1,"a t t")),
  L("eliminate time",(1,"v v"),(-1,"u u"),(-2,"a s")),
  L("mean velocity",(2,"s"),(-1,"u t"),(-1,"v t"))],r"object|particle|car|vehicle|body|train|block|ball|cart")

add("ideal_hooke_spring",r"(?:ideal linear|hookean|linear elastic|ideal Hooke law) spring",
 {"k":P("spring constant|stiffness","N/m"),"x":N("extension|compression magnitude|displacement magnitude","m"),
  "f":N("spring force magnitude|force magnitude|force","N"),"U":N("stored elastic energy|elastic potential energy|stored energy","J")},
 [E("Hooke magnitude","f","k x"),L("spring energy",(2,"U"),(-1,"k x x"))],r"spring")
add("constant_parallel_work",r"(?:constant force in the direction of displacement|constant force parallel and codirectional with displacement)",
 {"f":N("force magnitude|force","N"),"s":N("displacement magnitude|distance|displacement","m"),
  "W":N("work done|work|energy transferred","J"),"P":N("average power|power","W"),"t":P("elapsed time|time|duration","s")},
 [E("constant parallel work","W","f s"),E("average work rate","W","P t")])
add("rotating_shaft",r"(?:rotating shaft|shaft rotating at constant angular speed)",
 {"T":N("shaft torque|torque","N*m"),"w":N("angular speed|angular velocity magnitude","1/s"),
  "P":N("shaft power|input power|power","W"),"Q":N("output power","W"),"eta":Q("transmission efficiency|efficiency"),
  "loss":N("power loss","W")},[E("shaft power","P","T w"),E("transmission efficiency","Q","P eta"),
  L("power balance",(1,"P"),(-1,"Q"),(-1,"loss"))])
add("small_angle_pendulum",r"(?:small angle|small-angle) (?:simple|ideal) pendulum|simple pendulum undergoing small oscillations",
 {"l":P("length|string length|pendulum length","m"),"g":P("gravitational acceleration|gravity","m/s^2"),
  "t":P("period|oscillation period","s"),"f":P("frequency|oscillation frequency","Hz")},
 [L("small angle period",(1,"t t g"),(-4*PI*PI,"l"),approximate=True),L("period-frequency reciprocal",(1,"t f"),(-1,""))],approx=True)
add("circular_motion",r"(?:object|particle|body|mass) (?:in uniform circular motion|moving in a circle at constant speed)",
 {"r":P("radius|orbit radius|path radius","m"),"v":N("speed|tangential speed","m/s"),
  "a":N("centripetal acceleration|radial acceleration","m/s^2"),"m":P("mass","kg"),"f":N("centripetal force|radial net force","N"),
  "t":P("period|rotation period","s"),"w":N("angular speed","1/s")},
 [L("radial acceleration",(1,"a r"),(-1,"v v")),E("radial force","f","m a"),E("angular speed","v","r w"),
  L("orbital circumference",(1,"v t"),(-2*PI,"r"),approximate=True)],approx=True)
add("linear_elastic_rod",r"(?:uniform|prismatic) (?:linearly elastic|linear elastic) (?:rod|bar) under axial load",
 {"F":A("axial force|axial load","N"),"A":P("cross sectional area|cross-sectional area|area","m^2"),
  "s":A("normal stress|axial stress|stress","Pa"),"E":P("Young'?s modulus|elastic modulus","Pa"),
  "e":A("axial strain|strain"),"L":P("original length|rod length|length","m"),"d":A("signed elongation|elongation|extension","m")},
 [E("normal stress","F","s A"),E("linear elasticity","s","E e"),E("engineering strain","d","e L")])
add("uniform_axial_column",r"(?:uniform|prismatic) (?:column|compression member) with pinned ends",
 {"L":P("unsupported length|column length|length","m"),"E":P("elastic modulus|Young'?s modulus","Pa"),
  "I":P("area moment of inertia|second moment of area","m^4"),"P":P("Euler critical load|critical buckling load","N")},
 [L("Euler pinned critical load",(1,"P L L"),(-PI*PI,"E I"),approximate=True)],approx=True)
add("cantilever_tip",r"(?:uniform|prismatic) cantilever beam with (?:a |one )?point load at (?:its |the )?free end",
 {"P":N("tip force|end load|point load|load","N"),"L":P("beam length|length","m"),
  "E":P("Young'?s modulus|elastic modulus","Pa"),"I":P("second moment of area|area moment of inertia","m^4"),"d":N("tip deflection|end deflection|deflection","m"),
  "M":N("maximum bending moment|fixed end moment","N*m")},
 [L("cantilever flexure",(3,"d E I"),(-1,"P L L L")),E("cantilever fixed moment","M","P L")])

# Electricity and circuit models.
add("ohmic_resistor",r"(?:ideal |ohmic |linear )?resistor",
 {"r":P("resistance","ohm"),"v":A("voltage|voltage drop|potential difference|connected across","V"),"i":A("current|current flowing|current flow","A"),
  "p":N("power|dissipated power|power dissipation|power dissipated","W")},
 [E("Ohm law","v","i r"),E("electric power","p","v i"),E("Joule loss","p","i i r"),L("voltage power",(1,"p r"),(-1,"v v"))],r"resistor")
add("dc_source_load",r"(?:direct current|dc|constant voltage) source with series internal resistance and (?:a )?resistive load",
 {"e":A("emf|open circuit voltage|source voltage","V"),"r":N("internal resistance","ohm"),"R":P("load resistance","ohm"),
  "v":A("terminal voltage|load voltage","V"),"i":A("load current|current","A"),
  "p":N("load power|delivered power","W"),"q":N("internal power loss","W")},
 [L("terminal relation",(1,"e"),(-1,"v"),(-1,"i r")),E("load Ohm law","v","i R"),
  E("load power","p","v i"),E("internal dissipation","q","i i r")])
add("series_resistor_pair",r"(?:two resistors in series|series connection of two resistors|series resistor pair)",
 {"r1":P("first resistance|resistance of first resistor|r1","ohm"),"r2":P("second resistance|resistance of second resistor|r2","ohm"),
  "r":P("total resistance|equivalent resistance","ohm"),"v":A("total voltage|applied voltage","V"),
  "i":A("series current|current","A"),"v1":A("first voltage drop","V"),"v2":A("second voltage drop","V")},
 [L("series resistance",(1,"r"),(-1,"r1"),(-1,"r2")),E("series Ohm law","v","i r"),E("first drop","v1","i r1"),E("second drop","v2","i r2"),
  L("Kirchhoff voltage",(1,"v"),(-1,"v1"),(-1,"v2"))])
add("parallel_resistor_pair",r"(?:two resistors in parallel|parallel connection of two resistors|parallel resistor pair)",
 {"r1":P("first resistance|resistance of first resistor|r1","ohm"),"r2":P("second resistance|resistance of second resistor|r2","ohm"),
  "r":P("total resistance|equivalent resistance","ohm"),"v":A("common voltage|applied voltage|voltage","V"),
  "i":A("total current|current","A"),"i1":A("first branch current","A"),"i2":A("second branch current","A")},
 [L("parallel resistance",(1,"r r1"),(1,"r r2"),(-1,"r1 r2")),E("parallel Ohm law","v","i r"),E("first branch","v","i1 r1"),E("second branch","v","i2 r2"),
  L("Kirchhoff current",(1,"i"),(-1,"i1"),(-1,"i2"))])
add("ideal_capacitor",r"(?:ideal |linear )?capacitor",
 {"c":P("capacitance","F"),"v":A("voltage|potential difference","V"),"q":A("charge|stored charge","C"),"u":N("energy|stored energy|electrostatic energy","J")},
 [E("capacitor charge","q","c v"),L("capacitor energy",(2,"u"),(-1,"c v v")),L("charge voltage energy",(2,"u"),(-1,"q v"))],r"capacitor")
add("ideal_inductor",r"(?:ideal |linear )?inductor",
 {"l":P("inductance","H"),"i":A("current","A"),"u":N("magnetic stored energy|stored energy|energy","J"),
  "v":A("voltage|induced voltage","V"),"d":A("current change rate|rate of change of current","A/s")},
 [E("inductance voltage","v","l d"),L("inductor energy",(2,"u"),(-1,"l i i"))],r"inductor")
add("rc_filter",r"(?:ideal |first order |first-order )?(?:RC low pass filter|RC low-pass filter|RC high pass filter|RC high-pass filter|series RC circuit)",
 {"r":P("resistance","ohm"),"c":P("capacitance","F"),"t":P("time constant|RC time constant","s"),
  "f":P("cutoff frequency|corner frequency","Hz")},
 [E("RC time constant","t","r c"),L("RC corner frequency",(2*PI,"f t"),(-1,""),approximate=True)],approx=True)
add("ideal_transformer",r"(?:ideal|lossless ideal) transformer",
 {"n1":C("primary turns|primary turn count|turns on primary"),"n2":C("secondary turns|secondary turn count|turns on secondary"),
  "v1":A("primary voltage","V"),"v2":A("secondary voltage","V"),"i1":A("primary current","A"),"i2":A("secondary current","A"),
  "r1":P("reflected primary resistance|primary equivalent resistance","ohm"),"r2":P("secondary load resistance|load resistance","ohm")},
 [L("turn voltage relation",(1,"v1 n2"),(-1,"v2 n1")),L("turn current relation",(1,"i1 n1"),(-1,"i2 n2")),
  L("resistive reflected load",(1,"r1 n2 n2"),(-1,"r2 n1 n1")),E("secondary Ohm law","v2","i2 r2")])
add("sinusoidal_inductive_reactance",r"(?:ideal )?inductor under sinusoidal steady state",
 {"l":P("inductance","H"),"f":P("frequency","Hz"),"x":P("inductive reactance|reactance magnitude|reactance","ohm")},
 [E("inductive reactance","x","f l",2*PI)],approx=True)
add("sinusoidal_capacitive_reactance",r"(?:ideal )?capacitor under sinusoidal steady state",
 {"c":P("capacitance","F"),"f":P("frequency","Hz"),"x":P("capacitive reactance|reactance magnitude|reactance","ohm")},
 [L("capacitive reactance",(2*PI,"x f c"),(-1,""),approximate=True)],approx=True)
add("steady_electric_charge",r"(?:constant electric current|constant direct current|steady dc current)",
 {"i":A("current|current magnitude","A"),"t":N("elapsed time|time|duration","s"),"q":A("transferred charge|charge","C"),
  "v":A("voltage|potential difference","V"),"W":A("electrical energy transferred|energy","J"),"p":A("power","W")},
 [E("electric charge transfer","q","i t"),E("electric power","p","v i"),E("electrical energy","W","p t"),E("charge voltage energy","W","v q")])

# Thermal, fluids, wave optics.
add("sensible_heating",r"(?:body|sample|material|liquid|solid) (?:heated|cooled) without phase change|sensible heating of (?:a )?(?:body|sample|material)",
 {"m":P("mass","kg"),"c":P("specific heat capacity|specific heat","J/(kg*K)"),"d":A("temperature change|temperature difference","K"),
  "Q":A("heat transferred|heat energy|heat|thermal energy","J"),"P":A("constant heating power|thermal power|power","W"),"t":N("elapsed time|duration|time","s")},
 [E("sensible heating","Q","m c d"),E("constant heat rate","Q","P t")])
add("latent_heat",r"(?:complete phase change|complete melting|complete vaporization) at constant temperature",
 {"m":P("mass","kg"),"l":P("specific latent heat|latent heat per unit mass|specific enthalpy of phase change","J/kg"),"Q":P("required heat|heat absorbed|heat","J")},
 [E("latent heat","Q","m l")])
add("ideal_gas",r"(?:closed )?ideal gas(?: sample)?",
 {"p":P("pressure|absolute pressure","Pa"),"V":P("volume","m^3"),"n":P("gas amount|amount of gas|mole count|amount","mol"),
  "T":P("absolute temperature|temperature","K")},
 [L("ideal gas equation",(1,"p V"),(-GAS,"n T"),approximate=True)],r"gas",True)
add("isothermal_ideal_gas",r"(?:fixed amount of |closed )ideal gas (?:undergoing an isothermal change|at constant temperature|compressed isothermally)",
 {"p1":P("initial pressure","Pa"),"v1":P("initial volume","m^3"),"p2":P("final pressure","Pa"),"v2":P("final volume","m^3")},
 [L("Boyle law",(1,"p1 v1"),(-1,"p2 v2"))])
add("isobaric_ideal_gas",r"(?:fixed amount of |closed )ideal gas (?:undergoing an isobaric change|at constant pressure|heated at constant pressure)",
 {"t1":P("initial absolute temperature|initial temperature","K"),"v1":P("initial volume","m^3"),"t2":P("final absolute temperature|final temperature","K"),"v2":P("final volume","m^3")},
 [L("Charles law",(1,"v1 t2"),(-1,"v2 t1"))])
add("hydrostatic_uniform_liquid",r"(?:stationary|static) (?:uniform|constant density) liquid",
 {"r":P("liquid density|density","kg/m^3"),"g":P("gravitational acceleration|gravity","m/s^2"),"h":N("depth|liquid depth","m"),
  "p":N("gauge pressure|hydrostatic pressure","Pa"),"p0":N("surface pressure|ambient pressure","Pa"),"P":N("absolute pressure","Pa")},
 [E("hydrostatic pressure","p","r g h"),L("absolute pressure",(1,"P"),(-1,"p0"),(-1,"p"))])
add("archimedes_displacement",r"(?:object submerged in a liquid|immersed object|floating object displacing fluid)",
 {"r":P("fluid density|liquid density","kg/m^3"),"g":P("gravitational acceleration|gravity","m/s^2"),
  "V":N("displaced fluid volume|submerged volume|displaced volume","m^3"),"F":N("buoyant force|buoyancy force","N")},
 [E("Archimedes principle","F","r g V")])
add("steady_incompressible_flow",r"(?:steady incompressible flow through a pipe|steady incompressible pipe flow|incompressible fluid flowing steadily through a pipe)",
 {"a1":P("inlet cross sectional area|inlet cross-sectional area|inlet area","m^2"),"a2":P("outlet cross sectional area|outlet cross-sectional area|outlet area","m^2"),
  "v1":N("inlet velocity|inlet speed","m/s"),"v2":N("outlet velocity|outlet speed","m/s"),"q":N("volume flow rate|volumetric flow rate|flow rate","m^3/s"),
  "r":P("fluid density|density","kg/m^3"),"m":N("mass flow rate","kg/s")},
 [E("inlet continuity","q","a1 v1"),E("outlet continuity","q","a2 v2"),E("mass flow","m","r q")])
add("plane_wall_conduction",r"(?:steady one dimensional conduction through a plane wall|steady conduction through a homogeneous flat wall)",
 {"k":P("thermal conductivity","W/(m*K)"),"A":P("cross sectional area|area","m^2"),"L":P("wall thickness|thickness","m"),
  "d":A("temperature difference|hot minus cold temperature","K"),"Q":A("heat transfer rate|heat flow rate|thermal power","W"),
  "R":P("thermal resistance","K/W")},
 [L("plane wall conduction",(1,"Q L"),(-1,"k A d")),L("thermal resistance",(1,"R k A"),(-1,"L")),E("thermal transfer","d","Q R")])
add("wave_propagation",r"(?:traveling wave|travelling wave|periodic wave|sinusoidal wave)",
 {"v":P("wave speed|propagation speed|speed","m/s"),"f":P("frequency","Hz"),"l":P("wavelength","m"),"t":P("period","s")},
 [E("wave dispersion kinematic","v","f l"),L("period reciprocal",(1,"f t"),(-1,""))],r"wave")
add("photon_vacuum",r"(?:photon in vacuum|vacuum photon|light quantum in vacuum)",
 {"e":P("photon energy|energy","J"),"f":P("frequency","Hz"),"l":P("vacuum wavelength|wavelength","m")},
 [E("Planck relation","e","f",H),L("vacuum light propagation",(1,"f l"),(-LIGHT,"")),L("photon wavelength-energy",(1,"e l"),(-H*LIGHT,""))])
add("positive_thin_lens_real",r"(?:thin converging lens producing a real image|converging thin lens with real object and real image)",
 {"f":P("focal length","m"),"u":P("object distance","m"),"v":P("image distance","m"),"M":P("magnification magnitude|absolute magnification")},
 [L("thin lens equation",(1,"u v"),(-1,"f u"),(-1,"f v")),E("magnification magnitude","v","M u")])
