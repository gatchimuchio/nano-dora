# SPDX-License-Identifier: Apache-2.0
"""Typed, independently scoped scalar engineering and linear-response models.

All quantities are explicitly supplied by the caller, and formulas are valid
only in the named idealization.  No choice-dependent model selection.
"""
import math,re
from .physics_model_support import Model,R,ANGLE,ANGULAR_RATE,TIME,POWER
from .quantity_laws import _DIMLESS,_LENGTH,_MASS,_SPEED,_ENERGY,_VOLTAGE,_CURRENT,_RESISTANCE,_TEMPERATURE,_FREQUENCY,_FORCE as _FORCE_DIM,_PRESSURE
from .extended_physical_support import solve_extended_models

_N=lambda *n:R(_DIMLESS,"1",*n)
_P=lambda *n:R(_DIMLESS,"1",*n,domain="positive")
_Q=lambda *n:R(_DIMLESS,"1",*n,domain="probability")
_L=lambda *n:R(_LENGTH,"m",*n,domain="positive")
_M=lambda *n:R(_MASS,"kg",*n,domain="positive")
_T=lambda *n:R(TIME,"s",*n,domain="positive")
_F=lambda *n:R(_FREQUENCY,"Hz",*n,domain="positive")
_W=lambda *n:R(ANGULAR_RATE,"rad/s",*n,domain="positive")
_R=lambda *n:R(_RESISTANCE,"ohm",*n,domain="positive")
_C=lambda *n:R((-1,-2,4,0,0,2),"F",*n,domain="positive")
_H=lambda *n:R((1,2,-2,0,0,-2),"H",*n,domain="positive")
_E=lambda *n:R(_PRESSURE,"Pa",*n,domain="positive")
_A=lambda *n:R((0,2,0,0,0,0),"m^2",*n,domain="positive")
_I=lambda *n:R((0,4,0,0,0,0),"m^4",*n,domain="positive")
_FORCE=lambda *n:R(_FORCE_DIM,"N",*n)
_VOLT=lambda *n:R(_VOLTAGE,"V",*n)
_POWER=lambda *n:R(POWER,"W",*n)
_FLOW=lambda *n:R((0,3,-1,0,0,0),"m^3/s",*n,domain="positive")
_DENS=lambda *n:R((1,-3,0,0,0,0),"kg/m^3",*n,domain="positive")
_V=lambda *n:R(_SPEED,"m/s",*n,domain="positive")
_G=R((0,1,-2,0,0,0),"m/s^2","gravitational acceleration","g",domain="positive")
_K=R((1,0,-2,0,0,0),"N/m","spring constant","stiffness","k",domain="positive")
_D=R((1,0,-1,0,0,0),"N s/m","viscous damping coefficient","damping coefficient","b",domain="nonnegative")
_ANGLE=lambda *n:R(ANGLE,"rad",*n)
_GAIN=_N("voltage gain","gain","transfer magnitude","magnitude")
_PH=_ANGLE("phase shift","phase angle","phase")
_R0=_R("resistance","R")
_CAP=_C("capacitance","C")
_IND=_H("inductance","L")
_FREQ=_F("frequency","f")
_OMEGA=_W("angular frequency","omega")
_EY=_E("Young modulus","Young's modulus","elastic modulus","E")
_LEN=_L("beam length","length","L")
_BI=_I("second moment of area","area moment of inertia","I")
_FLOAD=_FORCE("applied force","point load","force","F")
_MOM=R(_ENERGY,"N m","applied torque","torque","T")
_RAD=_L("outer radius","radius","r")
_TAU=_T("time constant","tau")
_PI=math.pi

def _out(role,law,func):return role,law,func
def _omega(d):return 2*_PI*d["f"]
def _rcx(d):return _omega(d)*d["R"]*d["C"]
def _rlx(d):return _omega(d)*d["L"]/d["R"]
def _rlc(d):
    w=_omega(d);return w*d["L"]-1/(w*d["C"])
def _zeta(d):return d["b"]/(2*math.sqrt(d["k"]*d["m"]))
def _wn(d):return math.sqrt(d["k"]/d["m"])
def _resonance(d):
    z=_zeta(d)
    return _wn(d)*math.sqrt(1-2*z*z) if z<1/math.sqrt(2) else math.nan
def _over(d):
    z=d["z"]
    if not 0<z<1:raise ValueError("underdamped model")
    return math.exp(-_PI*z/math.sqrt(1-z*z))
def _peak(d):
    if not 0<d["z"]<1:raise ValueError("underdamped model")
    return _PI/(d["wn"]*math.sqrt(1-d["z"]**2))
def _feedback_denominator(d):
    g=d["A"]*d["beta"]
    if g<0:raise ValueError("negative feedback loop gain nonnegative")
    return 1+g
def _closed(d):
    return d["A"]/_feedback_denominator(d)
def _drive_lag(d):
    x=d["k"]-d["m"]*d["omega"]**2;y=d["b"]*d["omega"]
    if (x==0 and y==0) or d["F"]<=0:raise ValueError("response phase undefined")
    return math.atan2(y,x)
def _loss(d):
    return 20*math.log10(d["ratio"])
def _noise(d):
    return 1.380649e-23*d["T"]*d["B"]
def _pol(d):
    return d["I"]*math.cos(d["theta"])**2
def _interference(d):
    return d["I1"]+d["I2"]+2*math.sqrt(d["I1"]*d["I2"])*math.cos(d["phi"])
def _vis(d):
    return 2*math.sqrt(d["I1"]*d["I2"])/(d["I1"]+d["I2"])
def _gauss(d):
    zr=_PI*d["w0"]**2/d["lam"]
    return d["w0"]*math.hypot(1,d["z"]/zr)
def _fluid(d):
    return d["rho"]*d["g"]*d["Q"]*d["h"]

_INT=R((1,0,-3,0,0,0),"W/m^2","intensity","I",domain="positive")
_INT1=R((1,0,-3,0,0,0),"W/m^2","first beam intensity","I1",domain="positive")
_INT2=R((1,0,-3,0,0,0),"W/m^2","second beam intensity","I2",domain="positive")
_OUT_INT=R((1,0,-3,0,0,0),"W/m^2","output intensity","resultant intensity","transmitted intensity","intensity")
_DRIVE={"m":_M("mass","m"),"k":_K,"b":_D,"omega":_OMEGA,"F":_FORCE("driving force amplitude","force amplitude","F0")}
_BEAM={"E":_EY,"I":_BI,"L":_LEN,"F":_FLOAD}
_BENDING={"I":_BI,"M":R(_ENERGY,"N m","bending moment","moment","M"),"c":_L("outer fiber distance","fiber distance","c")}
_HYDRAULIC={"rho":_DENS("fluid density","density","rho"),"g":_G,"h":_L("head","pressure head","h"),"Q":_FLOW("volume flow rate","flow rate","Q")}
MODELS=(
 Model("rc_low_pass",("ideal first order RC low pass filter","series RC low-pass filter output across capacitor"),{"R":_R0,"C":_CAP,"f":_FREQ},
       {"gain":_out(_GAIN,"|H|=1/sqrt(1+(2 pi f RC)^2)",lambda d:1/math.hypot(1,_rcx(d))),
        "phase":_out(_PH,"phase=-atan(2 pi f RC)",lambda d:-math.atan(_rcx(d))),
        "corner":_out(_F("cutoff frequency","corner frequency"),"fc=1/(2pi RC)",lambda d:1/(2*_PI*d["R"]*d["C"]))}),
 Model("rc_high_pass",("ideal first order RC high pass filter","series RC high-pass filter output across resistor"),{"R":_R0,"C":_CAP,"f":_FREQ},
       {"gain":_out(_GAIN,"|H|=x/sqrt(1+x^2), x=2 pi f RC",lambda d:_rcx(d)/math.hypot(1,_rcx(d))),
        "phase":_out(_PH,"phase=atan(1/x)",lambda d:math.atan2(1,_rcx(d)))}),
 Model("rl_low_pass",("ideal first order RL low pass filter","series RL low-pass filter output across resistor"),{"R":_R0,"L":_IND,"f":_FREQ},
       {"gain":_out(_GAIN,"|H|=1/sqrt(1+(2 pi f L/R)^2)",lambda d:1/math.hypot(1,_rlx(d))),
        "phase":_out(_PH,"phase=-atan(2 pi f L/R)",lambda d:-math.atan(_rlx(d)))}),
 Model("rl_high_pass",("ideal first order RL high pass filter","series RL high-pass filter output across inductor"),{"R":_R0,"L":_IND,"f":_FREQ},
       {"gain":_out(_GAIN,"|H|=x/sqrt(1+x^2), x=2 pi f L/R",lambda d:_rlx(d)/math.hypot(1,_rlx(d))),
        "phase":_out(_PH,"phase=atan(1/x)",lambda d:math.atan2(1,_rlx(d)))}),
 Model("series_rlc_bandpass",("ideal series RLC band pass filter output across resistor","series RLC resistive-output bandpass filter"),{"R":_R0,"L":_IND,"C":_CAP,"f":_FREQ},
       {"gain":_out(_GAIN,"|H|=R/sqrt(R^2+(omega L-1/(omega C))^2)",lambda d:d["R"]/math.hypot(d["R"],_rlc(d))),
        "phase":_out(_PH,"phase=-atan((omega L-1/(omega C))/R)",lambda d:-math.atan2(_rlc(d),d["R"]))}),
 Model("series_rlc_bandwidth",("ideal series RLC resistive-response bandwidth","series RLC half power bandwidth model"),{"R":_R0,"L":_IND,"C":_CAP},
       {"bandwidth":_out(_F("half power bandwidth","bandwidth"),"delta f=R/(2 pi L)",lambda d:d["R"]/(2*_PI*d["L"])),
        "quality":_out(_P("quality factor","Q factor"),"Q=sqrt(L/C)/R",lambda d:math.sqrt(d["L"]/d["C"])/d["R"])}),
 Model("inverting_op_amp",("ideal inverting operational amplifier in linear feedback region","ideal unsaturated inverting op amp"),{"Rin":_R("input resistance","Rin"),"Rf":_R("feedback resistance","Rf"),"Vin":_VOLT("input voltage","Vin")},
       {"gain":_out(_GAIN,"gain=-Rf/Rin",lambda d:-d["Rf"]/d["Rin"]),
        "voltage":_out(_VOLT("output voltage"),"Vout=-Vin Rf/Rin",lambda d:-d["Vin"]*d["Rf"]/d["Rin"])}),
 Model("noninverting_op_amp",("ideal noninverting operational amplifier in linear feedback region","ideal unsaturated noninverting op amp"),{"Rg":_R("ground resistance","Rg"),"Rf":_R("feedback resistance","Rf"),"Vin":_VOLT("input voltage","Vin")},
       {"gain":_out(_GAIN,"gain=1+Rf/Rg",lambda d:1+d["Rf"]/d["Rg"]),
        "voltage":_out(_VOLT("output voltage"),"Vout=Vin(1+Rf/Rg)",lambda d:d["Vin"]*(1+d["Rf"]/d["Rg"]))}),
 Model("ideal_transformer",("ideal lossless transformer with resistive secondary load","ideal transformer with resistive secondary load"),{"Np":R(_DIMLESS,"1","primary turns","Np",domain="count"),"Ns":R(_DIMLESS,"1","secondary turns","Ns",domain="count"),"Vp":_VOLT("primary rms voltage","Vp"),"R":_R("secondary load resistance","load resistance","R")},
       {"voltage":_out(_VOLT("secondary rms voltage","secondary voltage"),"Vs=Vp Ns/Np",lambda d:d["Vp"]*d["Ns"]/d["Np"]),
        "resistance":_out(_R("reflected primary resistance","input resistance"),"Rin=(Np/Ns)^2 R",lambda d:d["R"]*(d["Np"]/d["Ns"])**2),
        "power":_out(_POWER("load power","secondary power"),"P=(Vp Ns/Np)^2/R",lambda d:(d["Vp"]*d["Ns"]/d["Np"])**2/d["R"])}),
 Model("algebraic_feedback",("static scalar negative feedback with no dynamic elements","algebraic negative feedback amplifier"),{"A":_N("open loop gain","A"),"beta":_N("feedback factor","beta")},
       {"gain":_out(_GAIN,"G=A/(1+A beta)",_closed),
        "sensitivity":_out(_N("fractional gain sensitivity","relative sensitivity"),"sensitivity=1/(1+A beta)",lambda d:1/_feedback_denominator(d))}),
 Model("voltage_decibel",("voltage amplitude ratio in decibels","equal impedance voltage ratio decibel model"),{"ratio":_P("voltage amplitude ratio","amplitude ratio","ratio")},
       {"db":_out(_N("decibel value","decibel gain"),"dB=20 log10(ratio)",_loss)}),
 Model("thermal_noise_available_power",("classical matched resistor available Johnson noise","matched Johnson thermal noise power"),{"T":R(_TEMPERATURE,"K","absolute temperature","temperature","T",domain="positive"),"B":_F("noise bandwidth","bandwidth","B")},
       {"power":_out(_POWER("available noise power","noise power"),"Pn=k_B T B",_noise)}),
 Model("driven_damped_mechanical_amplitude",("steady sinusoidally driven linear viscously damped mechanical oscillator","driven mass spring damper steady displacement"),_DRIVE,
       {"amplitude":_out(_L("displacement amplitude","response amplitude"),"X=|F0|/sqrt((k-m omega^2)^2+(b omega)^2)",lambda d:abs(d["F"])/math.hypot(d["k"]-d["m"]*d["omega"]**2,d["b"]*d["omega"])),
        "lag":_out(_ANGLE("displacement phase lag","phase lag"),"lag=atan2(b omega,k-m omega^2)",_drive_lag),
        "power":_out(_POWER("average dissipated power"),"P=b omega^2 X^2/2",lambda d:d["b"]*d["omega"]**2*d["F"]**2/(2*((d["k"]-d["m"]*d["omega"]**2)**2+(d["b"]*d["omega"])**2)))}),
 Model("damped_mechanical_resonant_peak",("linear viscously damped mechanical displacement resonance","mass spring damper displacement resonance"),{"m":_M("mass","m"),"k":_K,"b":_D},
       {"resonant":_out(_W("peak response angular frequency","resonant angular frequency"),"omega_peak=omega_n sqrt(1-2 zeta^2) for zeta<1/sqrt(2)",_resonance),
        "zeta":_out(_N("damping ratio","zeta"),"zeta=b/(2 sqrt(km))",_zeta)}),
 Model("second_order_unit_step",("canonical unity gain underdamped second order unit step response","standard underdamped second-order step response without zeros"),{"z":_P("damping ratio","zeta"),"wn":_W("undamped natural angular frequency","natural angular frequency","omega_n")},
       {"overshoot":_out(_Q("fractional overshoot","overshoot fraction"),"Mp=exp(-pi zeta/sqrt(1-zeta^2))",_over),
        "peak_time":_out(_T("first peak time","peak time"),"tp=pi/(omega_n sqrt(1-zeta^2))",_peak)}),
 Model("cantilever_tip_force",("uniform small deflection Euler Bernoulli cantilever beam tip point load","uniform cantilever beam with transverse tip point load"),_BEAM,
       {"displacement":_out(R(_LENGTH,"m","signed tip deflection","tip deflection"),"delta=F L^3/(3EI), sign along force",lambda d:d["F"]*d["L"]**3/(3*d["E"]*d["I"])),
        "moment":_out(R(_ENERGY,"N m","fixed end moment magnitude","maximum bending moment"),"|M|=|F|L",lambda d:abs(d["F"])*d["L"])}),
 Model("simply_supported_center_load",("uniform small deflection simply supported beam midpoint point load","uniform simply supported Euler Bernoulli beam central point load"),_BEAM,
       {"deflection":_out(R(_LENGTH,"m","midpoint deflection","central deflection"),"delta=F L^3/(48 EI), sign along force",lambda d:d["F"]*d["L"]**3/(48*d["E"]*d["I"])),
        "moment":_out(R(_ENERGY,"N m","maximum bending moment","maximum moment"),"|M|=|F|L/4",lambda d:abs(d["F"])*d["L"]/4)}),
 Model("elastic_beam_bending_stress",("linear elastic beam bending stress at outer fiber","elementary pure beam bending model"),_BENDING,
       {"stress":_out(R(_PRESSURE,"Pa","bending stress magnitude","outer fiber stress magnitude"),"|sigma|=|M|c/I",lambda d:abs(d["M"])*d["c"]/d["I"])}),
 Model("solid_circular_shaft_torsion",("uniform solid circular shaft linear elastic torsion","solid round shaft Saint Venant torsion"),{"T":_MOM,"r":_RAD,"L":_L("shaft length","length","L"),"G":_E("shear modulus","G")},
       {"stress":_out(R(_PRESSURE,"Pa","maximum shear stress magnitude","maximum shear stress"),"tau_max=2|T|/(pi r^3)",lambda d:2*abs(d["T"])/(_PI*d["r"]**3)),
        "twist":_out(_ANGLE("signed angle of twist","twist angle"),"theta=2TL/(pi G r^4)",lambda d:2*d["T"]*d["L"]/(_PI*d["G"]*d["r"]**4))}),
 Model("hydraulic_power_head",("steady incompressible flow hydraulic head power","ideal hydraulic head flow power model"),_HYDRAULIC,
       {"power":_out(_POWER("hydraulic power","fluid power"),"P=rho g Q h",_fluid)}),
 Model("pump_efficiency",("steady pump hydraulic efficiency model","incompressible steady-flow pump with stated efficiency"),{**_HYDRAULIC,"eta":_Q("pump efficiency","efficiency","eta")},
       {"power":_out(_POWER("shaft input power","input power"),"Pshaft=rho g Q h/eta",lambda d:_fluid(d)/d["eta"])}),
 Model("darcy_weisbach",("Darcy Weisbach major head loss in straight uniform pipe","steady incompressible straight pipe Darcy-Weisbach major loss"),{"f":_P("Darcy friction factor","friction factor","f"),"L":_L("pipe length","length","L"),"D":_L("pipe diameter","diameter","D"),"v":_V("mean flow speed","flow speed","v"),"g":_G},
       {"head":_out(_L("major head loss","head loss"),"hf=f (L/D) v^2/(2g)",lambda d:d["f"]*d["L"]*d["v"]**2/(2*d["D"]*d["g"]))}),
 Model("malus_law",("ideal linear polarizer illuminated by linearly polarized light","Malus law for ideal linear polarizer"),{"I":_INT,"theta":_ANGLE("polarization angle to transmission axis","angle","theta")},
       {"intensity":_out(_OUT_INT,"Iout=I cos^2(theta)",_pol)}),
 Model("coherent_interference",("two perfectly coherent equal polarization optical beams","two monochromatic coherent beams of identical polarization"),{"I1":_INT1,"I2":_INT2,"phi":_ANGLE("relative phase","phase difference","phi")},
       {"intensity":_out(_OUT_INT,"I=I1+I2+2 sqrt(I1 I2) cos(phi)",_interference),
        "visibility":_out(_Q("fringe visibility","visibility"),"V=2sqrt(I1 I2)/(I1+I2)",_vis)}),
 Model("paraxial_gaussian_beam",("ideal paraxial fundamental Gaussian beam","paraxial TEM00 Gaussian beam in vacuum"),{"w0":_L("beam waist radius","waist radius","w0"),"lam":_L("vacuum wavelength","wavelength","lambda"),"z":R(_LENGTH,"m","distance from waist","axial distance","z")},
       {"radius":_out(_L("beam radius","spot radius"),"w(z)=w0 sqrt(1+(z/zR)^2), zR=pi w0^2/lambda",_gauss),
        "rayleigh":_out(_L("Rayleigh range","Rayleigh length"),"zR=pi w0^2/lambda",lambda d:_PI*d["w0"]**2/d["lam"]),
        "divergence":_out(_ANGLE("far field half angle divergence","divergence half angle"),"theta=lambda/(pi w0) in paraxial limit",lambda d:d["lam"]/(_PI*d["w0"]) if d["lam"]/(_PI*d["w0"])<.1 else math.nan)}),
)
def find_engineering_system_models(question,choices):
    if not isinstance(question,str) or any(not isinstance(c,str) for c in choices):return ()
    # Normalize standard spelled resistance prefix only at unit boundaries.
    def normalize(s):
        return re.sub(r"(?<=\d)\s*([kMmun])ohms?\b",lambda m:" "+m[1]+"Ω",s)
    normalized=normalize(question)
    proposals=solve_extended_models(MODELS,normalized,tuple(normalize(c) for c in choices))
    return tuple((i,law,v,u,(f"original question={question}",*trace)) for i,law,v,u,trace in proposals) if normalized!=question else proposals
