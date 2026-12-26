# SPDX-License-Identifier: Apache-2.0
"""Electrical and electronic component functions and circuit concepts."""
from mmlu_r30s_common import make_graph
G=make_graph("electrical_components_r30","""
resistor^^circuit component^opposes current flow|resists electric current;dissipates electric energy as heat|converts electrical energy to heat^unit=ohm
capacitor^^circuit component^two conductive electrodes|separated conducting plates;stores energy in electric field|electric charge storage^function=store energy in electric field
inductor^^circuit component^coil or inductive conductor|wire winding;stores energy in magnetic field|opposes sudden current change^function=store energy in magnetic field
impedance^^circuit quantity^complex ratio of sinusoidal voltage to current|phasor voltage divided by current;resistive and reactive components|combines resistance and reactance^unit=ohm
admittance^^circuit quantity^reciprocal of impedance|inverse impedance;conductance and susceptance|complex admittance components^unit=siemens
reactance^^circuit quantity^imaginary part of impedance|reactive component of impedance;associated with energy storage|inductive or capacitive response^unit=ohm
conductance^^circuit quantity^reciprocal of resistance|inverse resistance;ease of current conduction|conducts electric current^unit=siemens
electric current^^circuit quantity^flow of electric charge|charge passing cross section;rate per unit time|charge per second^unit=ampere
electromotive force^emf^circuit quantity^work per unit charge supplied by source|energy provided per charge;open circuit source voltage|source driving potential^unit=volt
ohm law^^circuit law^voltage proportional to current|linear voltage-current relation;constant resistance|fixed proportionality resistance^function=relate current voltage and resistance
kirchhoff current law^kcl^circuit law^sum of currents at node|currents entering and leaving junction;conservation of charge|net current zero^function=express node current balance
kirchhoff voltage law^kvl^circuit law^sum of voltage differences around closed loop|signed voltage changes around loop;conservation of electrostatic energy|net voltage sum zero^function=express loop voltage balance
series circuit^^circuit topology^elements connected end to end|single current path;same current through components|common current^characteristic=same current
parallel circuit^^circuit topology^branches connected across common nodes|same pair of terminals;same voltage across branches|common voltage^characteristic=same voltage
thevenin equivalent^^circuit model^ideal voltage source|single equivalent voltage source;series resistance|resistance in series^component=voltage source;component=series resistance
norton equivalent^^circuit model^ideal current source|single equivalent current source;parallel resistance|resistance in parallel^component=current source;component=parallel resistance
superposition theorem^^circuit theorem^linear circuit response|linear circuit;sum of responses to independent sources|each independent source evaluated separately^function=combine independent source responses
voltage divider^^circuit configuration^series impedances|series resistor chain;output voltage is fraction of input|takes voltage across one impedance^function=obtain a fraction of input voltage
current divider^^circuit configuration^parallel conductance branches|parallel impedances;current splits among branches|branch current fractions determined by impedance^function=split current among branches
power factor^^ac circuit quantity^real power divided by apparent power|ratio of active to apparent power;phase difference between sinusoidal current and voltage|cosine of voltage-current phase angle^characteristic=ratio of real to apparent power
active power^^ac circuit quantity^time-average transfer of electrical energy|average actual power;net energy delivered to load|useful or dissipated electrical power^unit=watt
reactive power^^ac circuit quantity^oscillatory energy exchange|repeated storage and return of energy;associated with voltage-current quadrature|phase-shifted component^unit=var
apparent power^^ac circuit quantity^rms voltage times rms current|product of effective voltage and current;ignores phase angle|magnitude of complex power^unit=volt ampere
rms value^root mean square value^signal measure^square signal samples|mean of squared instantaneous values;square root of mean square|equivalent resistive heating value^characteristic=effective magnitude
diode^^semiconductor device^two-terminal junction device|semiconductor junction;preferential current in one direction|conducts mainly forward direction^function=directional conduction
light emitting diode^led^semiconductor device^forward biased junction|carrier injection;electron-hole recombination emits light|radiative recombination^product=light
zener diode^^semiconductor device^reverse breakdown region|controlled reverse breakdown;approximately constant reverse voltage|voltage reference behavior^function=voltage reference
schottky diode^^semiconductor device^metal-semiconductor junction|metal semiconductor barrier;majority carrier conduction|fast charge recovery^characteristic=metal-semiconductor barrier
bipolar junction transistor^bjt^semiconductor device^emitter base collector regions|three doped regions;current-controlled behavior|base current controls collector current^component=emitter;component=base;component=collector
field effect transistor^fet^semiconductor device^electric field controls conducting channel|gate field modulates channel;source and drain terminals|current between source and drain^function=field-controlled conduction
mosfet^^field effect transistor^insulated gate|metal oxide gate;source drain channel|electric field modulates channel^component=insulating gate dielectric
operational amplifier^op amp^analog circuit^high differential voltage gain|amplifies input voltage difference;inverting and noninverting inputs|two differential inputs^function=amplify differential voltage
comparator^^analog circuit^compares two input voltages|relative input magnitude;binary-like output state|switches output state^function=compare input voltages
low-pass filter^^frequency filter^passes low frequencies|transmits low-frequency components;attenuates high frequencies|rejects high-frequency components^function=attenuate high frequencies
high-pass filter^^frequency filter^passes high frequencies|transmits high-frequency components;attenuates low frequencies|rejects low-frequency components^function=attenuate low frequencies
band-pass filter^^frequency filter^passes bounded frequency interval|passes selected band;attenuates above and below band|rejects frequencies outside band^function=pass selected frequency band
band-stop filter^notch filter^frequency filter^attenuates a selected band|rejects specific frequency interval;passes frequencies outside rejected band|transmits higher and lower frequencies^function=reject selected frequency band
cutoff frequency^^filter property^boundary of passband|specified attenuation boundary;commonly three decibels down|half-power point convention^unit=hertz
bridge rectifier^^rectifier topology^four rectifying elements|four diode bridge;both input half cycles rectified|full-wave rectification^product=pulsating direct voltage
voltage regulator^^circuit component^maintains output voltage|regulated output voltage;despite changing input or load|reduces voltage variation from load and supply^function=maintain output voltage
fuse^^circuit protection component^fusible conducting element|melts when excessive current persists;opens circuit|interrupts current path^function=protect circuit against overcurrent
circuit breaker^^circuit protection component^switching protection device|protective switch;opens automatically on fault current|automatically interrupts overcurrent^function=interrupt overcurrent
""")
infer=G.infer
