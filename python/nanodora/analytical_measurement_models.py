# SPDX-License-Identifier: Apache-2.0
"""Signal, time and concentration ledgers for explicit analytical models."""
import math
from .chemical_model_input import CONC,TIME,role,read_state,checked_value,close_columns,reader
from .quantity_laws import _DIMLESS,_VOLUME

_POS=lambda x:x>0
_NONNEG=lambda x:x>=0
_ANY=math.isfinite
_SLOPE=tuple(-x for x in CONC)


def _chromatography(question,width_kind):
    headers={
      "base":("two-peak chromatography model with baseline widths","two-peak chromatographic model with baseline widths"),
      "half":("two-peak chromatography model with half-height widths","two-peak chromatographic model with half-height widths"),
    }[width_kind]
    width_label="baseline width" if width_kind=="base" else "half-height width"
    roles={
      "t0":role(TIME,"s","dead time","hold-up time","unretained elution time","t0","tm"),
      "t1":role(TIME,"s","first retention time","retention time of first peak","retention time 1","tR1"),
      "t2":role(TIME,"s","second retention time","retention time of second peak","retention time 2","tR2"),
      "w1":role(TIME,"s","first "+width_label,width_label+" of first peak","width 1","w1"),
      "w2":role(TIME,"s","second "+width_label,width_label+" of second peak","width 2","w2"),
    }
    targets={
       "a1":role(TIME,"s","first adjusted retention time","adjusted retention time 1"),
       "a2":role(TIME,"s","second adjusted retention time","adjusted retention time 2"),
       "k1":role(_DIMLESS,"1","first retention factor","retention factor 1","k1"),
       "k2":role(_DIMLESS,"1","second retention factor","retention factor 2","k2"),
       "alpha":role(_DIMLESS,"1","selectivity","selectivity factor","separation factor","alpha"),
       "r":role(_DIMLESS,"1","resolution","chromatographic resolution","Rs"),
       "n1":role(_DIMLESS,"1","theoretical plates of first peak","first theoretical plate count","plate count 1","N1"),
       "n2":role(_DIMLESS,"1","theoretical plates of second peak","second theoretical plate count","plate count 2","N2"),
    }
    z=read_state(question,headers,roles,targets)
    if z is None:return None
    s,target,spec,display=z
    if min(s.values())<=0:return None
    if "t1" in s and "t2" in s and s["t2"]<=s["t1"]:return None
    if "t0" in s and any(s[t]<s["t0"] for t in ("t1","t2") if t in s):return None
    out={}
    for i in (1,2):
        t,w=f"t{i}",f"w{i}"
        if {t,"t0"}<=s.keys():
            out[f"a{i}"]=s[t]-s["t0"]
            out[f"k{i}"]=out[f"a{i}"]/s["t0"]
        if {t,w}<=s.keys():
            coeff=16. if width_kind=="base" else 8*math.log(2)
            out[f"n{i}"]=coeff*(s[t]/s[w])**2
    if {"k1","k2"}<=out.keys() and out["k1"]>0:
        out["alpha"]=out["k2"]/out["k1"]
    if {"t1","t2","w1","w2"}<=s.keys():
        # Baseline widths ≈4σ; FWHM=2sqrt(2ln 2)σ for Gaussian peaks.
        coeff=2. if width_kind=="base" else math.sqrt(2*math.log(2))
        out["r"]=coeff*(s["t2"]-s["t1"])/(s["w1"]+s["w2"])
    if target not in out:return None
    return checked_value("analytical_chromatography_"+width_kind+"_"+target,out[target],target,spec,display,s,
                         "retention factors use dead time; peak width convention="+width_kind)


def _calibration(question):
    roles={
       "m":role(_SLOPE,"m^3/mol","calibration slope","sensitivity","slope","m"),
       "b":role(_DIMLESS,"1","blank signal","intercept","calibration intercept","b"),
       "c":role(CONC,"mol/m^3","analyte concentration","concentration","c"),
       "s":role(_DIMLESS,"1","observed signal","sample signal","signal"),
    }
    z=read_state(question,("linear analytical calibration model","linear signal-concentration calibration model"),
                 roles,roles)
    if not z:return None
    s,target,spec,display=z
    if target in s or set(s)!=(set(roles)-{target}):return None
    forms=(
      ("s",("m","c","b"),lambda m,c,b:m*c+b),
      ("c",("s","b","m"),lambda s,b,m:(s-b)/m),
      ("m",("s","b","c"),lambda s,b,c:(s-b)/c if c else None),
      ("b",("s","m","c"),lambda s,m,c:s-m*c),
    )
    v=close_columns(s,{"m":_POS,"c":_NONNEG,"b":_ANY,"s":_ANY},forms)
    if not v or target not in v:return None
    return checked_value("linear_analytical_calibration_"+target,v[target],target,spec,display,s,"signal=slope*concentration+blank")


def _detection_limit(question):
    roles={
      "sigma":role(_DIMLESS,"1","blank standard deviation","signal standard deviation","noise standard deviation","sigma"),
      "m":role(_SLOPE,"m^3/mol","calibration slope","sensitivity","slope"),
      "factor":role(_DIMLESS,"1","stated detection factor","stated threshold factor","threshold multiplier","factor"),
    }
    targets={"c":role(CONC,"mol/m^3","concentration detection limit","concentration threshold","detection limit")}
    z=read_state(question,("linear calibration signal threshold model","explicit analytical concentration threshold model"),
                 roles,targets)
    if not z:return None
    s,target,spec,display=z
    if set(s)!=set(roles) or min(s.values())<=0:return None
    return checked_value("calibration_concentration_threshold",s["factor"]*s["sigma"]/s["m"],target,spec,display,s,
                         "explicit threshold multiplier times noise/sensitivity; no assumed LOD convention")


def _standard_addition(question):
    roles={
       "vs":role(_VOLUME,"m^3","original sample volume","sample aliquot volume","sample volume"),
       "cs":role(CONC,"mol/m^3","added standard concentration","standard concentration"),
       "va":role(_VOLUME,"m^3","added standard volume","standard volume"),
       "s0":role(_DIMLESS,"1","unspiked signal","original signal","unspiked response"),
       "s1":role(_DIMLESS,"1","spiked signal","spiked response"),
       "vf":role(_VOLUME,"m^3","common final volume","final volume"),
    }
    targets={
      "cx":role(CONC,"mol/m^3","original analyte concentration","original sample concentration"),
      "c0":role(CONC,"mol/m^3","unspiked final concentration","unspiked diluted concentration"),
      "c1":role(CONC,"mol/m^3","spiked final concentration","spiked diluted concentration"),
    }
    z=read_state(question,("zero-intercept linear standard addition model with equal final volumes",
                          "blank-corrected standard addition model with equal final volumes"),roles,targets)
    if not z:return None
    s,target,spec,display=z
    required={"vs","cs","va","s0","s1"}
    if not required<=s.keys() or min(s.values())<=0 or s["s1"]<=s["s0"]:return None
    if "vf" in s and s["vf"]<s["vs"]+s["va"]:return None
    cx=s["cs"]*s["va"]*s["s0"]/(s["vs"]*(s["s1"]-s["s0"]))
    out={"cx":cx}
    if "vf" in s:
        out.update(c0=cx*s["vs"]/s["vf"],
                   c1=(cx*s["vs"]+s["cs"]*s["va"])/s["vf"])
    if target not in out:return None
    return checked_value("equal_volume_standard_addition_"+target,out[target],target,spec,display,s,
                         "S1/S0=(Cx*Vs+Cs*Va)/(Cx*Vs); same final volume and zero intercept")


def _thin_layer(question):
    length=(0,1,0,0,0,0)
    roles={
      "s":role(length,"m","spot migration distance","solute migration distance","spot distance"),
      "f":role(length,"m","solvent front distance","solvent migration distance","front distance"),
      "r":role(_DIMLESS,"1","retardation factor","Rf","retention factor"),
    }
    p=read_state(question,("ideal thin-layer chromatography distance model","thin-layer chromatographic distance model"),roles,roles)
    if not p:return None
    s,target,spec,display=p
    if target in s or set(s)!=(set(roles)-{target}):return None
    forms=(("r",("s","f"),lambda s,f:s/f),
           ("s",("r","f"),lambda r,f:r*f),
           ("f",("r","s"),lambda r,s:s/r if r else None))
    v=close_columns(s,{"s":_NONNEG,"f":_POS,"r":lambda x:0<=x<=1},forms)
    if not v or target not in v:return None
    return checked_value("thin_layer_distance_"+target,v[target],target,spec,display,s,"Rf=spot distance/solvent front distance")


def find_analytical_measurement_models(question,choices):
    return reader(question,choices,(lambda q:_chromatography(q,"base"),lambda q:_chromatography(q,"half"),
                                    _calibration,_detection_limit,_standard_addition,_thin_layer))
