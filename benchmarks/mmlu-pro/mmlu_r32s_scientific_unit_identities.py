# SPDX-License-Identifier: Apache-2.0
"""Metrological unit quantities and exact or defining relations."""
from mmlu_r30s_common import make_graph
G=make_graph("scientific_unit_identities_r32","""
metre^^measurement unit^unit of length;si base unit of length^characteristic=si base unit of length;target=length
kilogram^^measurement unit^unit of mass;si base unit of mass^characteristic=si base unit of mass;target=mass
second unit^^measurement unit^unit of time;si base unit of time^characteristic=si base unit of time;target=time
ampere^^measurement unit^unit of electric current;si base unit of electric current^characteristic=si base unit of electric current;target=electric current
kelvin^^measurement unit^unit of thermodynamic temperature;si base unit of thermodynamic temperature^characteristic=si base unit of thermodynamic temperature;target=thermodynamic temperature
mole^^measurement unit^unit of amount of substance;si base unit of amount of substance^characteristic=si base unit of amount of substance;target=amount of substance
candela^^measurement unit^unit of luminous intensity;si base unit of luminous intensity^characteristic=si base unit of luminous intensity;target=luminous intensity
hertz^^measurement unit^unit of frequency;reciprocal second^characteristic=reciprocal second;target=frequency
newton unit^^measurement unit^unit of force;kilogram metre per second squared^characteristic=kilogram metre per second squared;target=force
pascal unit^^measurement unit^unit of pressure;newton per square metre^characteristic=newton per square metre;target=pressure
joule^^measurement unit^unit of energy;newton metre energy dimension^characteristic=newton metre energy dimension;target=energy
watt^^measurement unit^unit of power;joule per second^characteristic=joule per second;target=power
coulomb unit^^measurement unit^unit of electric charge;ampere second^characteristic=ampere second;target=electric charge
volt^^measurement unit^unit of electric potential difference;watt per ampere^characteristic=watt per ampere;target=electric potential difference
farad^^measurement unit^unit of capacitance;coulomb per volt^characteristic=coulomb per volt;target=capacitance
ohm unit^^measurement unit^unit of electrical resistance;volt per ampere^characteristic=volt per ampere;target=electrical resistance
siemens unit^^measurement unit^unit of electrical conductance;ampere per volt^characteristic=ampere per volt;target=electrical conductance
weber^^measurement unit^unit of magnetic flux;volt second^characteristic=volt second;target=magnetic flux
tesla unit^^measurement unit^unit of magnetic flux density;weber per square metre^characteristic=weber per square metre;target=magnetic flux density
henry unit^^measurement unit^unit of inductance;weber per ampere^characteristic=weber per ampere;target=inductance
lumen^^measurement unit^unit of luminous flux;candela steradian^characteristic=candela steradian;target=luminous flux
lux^^measurement unit^unit of illuminance;lumen per square metre^characteristic=lumen per square metre;target=illuminance
becquerel^^measurement unit^unit of radioactive activity;one nuclear transformation per second^characteristic=one nuclear transformation per second;target=radioactive activity
gray unit^^measurement unit^unit of absorbed dose;joule per kilogram absorbed energy^characteristic=joule per kilogram absorbed energy;target=absorbed dose
sievert^^measurement unit^unit of equivalent dose;joule per kilogram radiation weighted dose^characteristic=joule per kilogram radiation weighted dose;target=equivalent dose
katal^^measurement unit^unit of catalytic activity;mole per second^characteristic=mole per second;target=catalytic activity
radian^^measurement unit^unit of plane angle;arc length divided by radius^characteristic=arc length divided by radius;target=plane angle
steradian^^measurement unit^unit of solid angle;sphere area divided by radius squared^characteristic=sphere area divided by radius squared;target=solid angle
litre^^measurement unit^unit of volume;one cubic decimetre^characteristic=one cubic decimetre;target=volume
tonne^^measurement unit^unit of mass;one thousand kilograms^characteristic=one thousand kilograms;target=mass
hectare^^measurement unit^unit of area;ten thousand square metres^characteristic=ten thousand square metres;target=area
electronvolt^^measurement unit^unit of energy;energy gained by elementary charge across one volt^characteristic=energy gained by elementary charge across one volt;target=energy
angstrom^^measurement unit^unit of length;one tenth nanometre^characteristic=one tenth nanometre;target=length
bar unit^^measurement unit^unit of pressure;exactly one hundred thousand pascals^characteristic=exactly one hundred thousand pascals;target=pressure
standard atmosphere^^measurement unit^unit of pressure;exactly one hundred one thousand three hundred twenty five pascals^characteristic=exactly one hundred one thousand three hundred twenty five pascals;target=pressure
torr unit^^measurement unit^unit of pressure;one seven hundred sixtieth of standard atmosphere^characteristic=one seven hundred sixtieth of standard atmosphere;target=pressure
nautical mile^^measurement unit^unit of length;exactly one thousand eight hundred fifty two metres^characteristic=exactly one thousand eight hundred fifty two metres;target=length
knot unit^^measurement unit^unit of speed;nautical mile per hour^characteristic=nautical mile per hour;target=speed
degree Celsius^^measurement unit^unit of temperature interval;same increment as kelvin^characteristic=same increment as kelvin;target=temperature interval
dyne^^measurement unit^unit of force;one gram centimetre per second squared^characteristic=one gram centimetre per second squared;target=force
erg^^measurement unit^unit of energy;dyne centimetre^characteristic=dyne centimetre;target=energy
""")
infer=G.infer
