# SPDX-License-Identifier: Apache-2.0
"""Case-sensitive unit identities and exact scale factors for field projection."""
from fractions import Fraction as F
import re
# Dimension names are deliberately distinct; e.g. absolute temperature is
# not a temperature difference, and mass is not force. Offset scales absent.
_GROUPS={
 "length":(("m","meter","meters","metre","metres"),("km",1000),("cm",F(1,100)),("mm",F(1,1000)),("µm",F(1,10**6)),("μm",F(1,10**6)),("nm",F(1,10**9))),
 "area":(("m^2","meters^2","metres^2","square meters","square metres"),("cm^2",F(1,10**4)),("mm^2",F(1,10**6)),("km^2",10**6)),
 "volume":(("m^3","meters^3","metres^3","cubic meters","cubic metres"),("L",F(1,1000)),("l",F(1,1000)),("liters",F(1,1000)),("litres",F(1,1000)),("mL",F(1,10**6)),("ml",F(1,10**6)),("milliliters",F(1,10**6)),("millilitres",F(1,10**6)),("cm^3",F(1,10**6))),
 "area_moment":(("m^4","meters^4","metres^4"),("cm^4",F(1,10**8)),("mm^4",F(1,10**12))),
 "mass":(("kg","kilogram","kilograms"),("g",F(1,1000)),("gram",F(1,1000)),("grams",F(1,1000)),("mg",F(1,10**6)),("µg",F(1,10**9)),("t",1000)),
 "time":(("s","sec","second","seconds"),("ms",F(1,1000)),("min",60),("minute",60),("minutes",60),("h",3600),("hr",3600),("hour",3600),("hours",3600),("day",86400),("days",86400)),
 "force":(("N","newton","newtons"),("kN",1000),("MN",10**6),("mN",F(1,1000))),
 "pressure":(("Pa","pascal","pascals"),("kPa",1000),("MPa",10**6),("GPa",10**9),("bar",100000),("mbar",100),("atm",101325)),
 "energy":(("J","joule","joules"),("kJ",1000),("MJ",10**6),("mJ",F(1,1000)),("Wh",3600),("kWh",3600000)),
 "power":(("W","watt","watts"),("kW",1000),("MW",10**6),("mW",F(1,1000))),
 "voltage":(("V","volt","volts"),("mV",F(1,1000)),("kV",1000),("µV",F(1,10**6))),
 "current":(("A","amp","amps","ampere","amperes"),("mA",F(1,1000)),("µA",F(1,10**6)),("μA",F(1,10**6)),("kA",1000)),
 "resistance":(("Ω","ohm","ohms"),("kΩ",1000),("MΩ",10**6),("kohm",1000),("megaohm",10**6),("kilohm",1000)),
 "capacitance":(("F","farad","farads"),("mF",F(1,1000)),("µF",F(1,10**6)),("μF",F(1,10**6)),("nF",F(1,10**9)),("pF",F(1,10**12))),
 "inductance":(("H","henry","henries"),("mH",F(1,1000)),("µH",F(1,10**6)),("μH",F(1,10**6))),
 "frequency":(("Hz","hertz"),("kHz",1000),("MHz",10**6),("GHz",10**9)),
 "charge":(("C","coulomb","coulombs"),("mC",F(1,1000)),("µC",F(1,10**6))),
 "speed":(("m/s","meters per second","metres per second"),("km/h",F(5,18)),("km/hr",F(5,18)),("kilometers per hour",F(5,18)),("cm/s",F(1,100))),
 "acceleration":(("m/s^2","meters per second squared"),("cm/s^2",F(1,100))),
 "torque":(("N m","N·m","newton meters"),("kN m",1000),("N mm",F(1,1000))),
 "rate":(("1/s","s^-1","per second"),("1/min",F(1,60)),("min^-1",F(1,60))),
 "amount":(("mol","mole","moles"),("mmol",F(1,1000)),("µmol",F(1,10**6))),
 "temperature":(("K","kelvin"),),
}
EXACT={}
for dim,rows in _GROUPS.items():
    for u in rows[0]:EXACT[u]=(dim,F(1))
    for u,k in rows[1:]:EXACT[u]=(dim,F(k))
# Unambiguous spelled SI prefixed units, never inferred from a mistyped symbol.
for dim,base,variants in (
    ("length","meter",("metre",)),("mass","gram",()),("force","newton",()),
    ("pressure","pascal",()),("energy","joule",()),("power","watt",()),
    ("voltage","volt",()),("current","ampere",()),("frequency","hertz",()),
    ("charge","coulomb",()),("capacitance","farad",()),("inductance","henry",()),
    ("amount","mole",()),
):
    for prefix,k in (("kilo",F(1000)),("mega",F(10**6)),("giga",F(10**9)),
                     ("centi",F(1,100)),("milli",F(1,1000)),("micro",F(1,10**6)),("nano",F(1,10**9))):
        for name in (base,*variants):
            for suffix in ("","s"):
                EXACT.setdefault(prefix+name+suffix,(dim,k/(1000 if dim=="mass" else 1)))
# Model declarations were normalized to lowercase. A lowercase symbol may
# have come from a conventional uppercase base unit, but a user token must
# respect actual case. Only unique normalized model-unit dimensions qualify.
LOW={}
for u,(dim,k) in EXACT.items():LOW.setdefault(u.lower(),set()).add((dim,k))
# Words, not compact symbols, permit case-insensitive spelling.
WORDS={u.lower():x for u,x in EXACT.items() if len(u)>3 and u.isalpha() and u.islower()}
def observed(raw):
    if raw in EXACT:return EXACT[raw]
    return WORDS.get(raw.lower())

def factor(raw,declared):
    """Number of declared units represented by one observed unit.

    The pair lists alias and already-declared scale to the model's basis.
    Return None for ambiguous/incompatible conversions.
    """
    got=observed(raw)
    if got is None:return None
    dim,k=got;values=set()
    # Use the first recognized declared alias as the basis identity.
    # Other aliases may include an overloaded compact token (e.g. nm).
    basis=next((LOW.get(a.lower()) for a,_ in declared if LOW.get(a.lower())),None)
    if not basis or {d for d,_ in basis}!={dim}:return None
    for alias,m in declared:
        candidates=LOW.get(alias.lower(),set())
        for d,a in candidates:
            if d==dim:values.add(k/a*m)
    return values.pop() if len(values)==1 else None
