# SPDX-License-Identifier: Apache-2.0
"""Power system topology, transmission, distribution and protective concepts."""
from mmlu_r30s_common import make_graph
G=make_graph("power_systems_r31","""
electric transmission system^^power system component^bulk electrical power movement|long-distance electricity transfer;high voltage network|high voltage lines^function=deliver bulk power between regions
electric distribution system^^power system component^local delivery to end users|electricity to consumers;lower voltage feeder network|distribution feeders^function=deliver electricity locally
electrical substation^^power system component^switching and voltage transformation installation|network connection facility;contains electrical switchgear|busbar switching equipment^component=switchgear
busbar^^power system component^common conductive node|shared metallic conductor;multiple circuits connect|collects and distributes circuit current^function=interconnect circuits
feeder^^distribution circuit^circuit from distribution substation|outgoing distribution supply;supplies downstream distribution points|feeds a service area^function=distribute electrical power
service drop^^distribution connection^final overhead connection|overhead service conductor;connects utility distribution to premises|customer supply connection^location=between distribution and customer premises
radial distribution network^^distribution topology^single supply path to each load|tree-like distribution paths;loss of upstream branch interrupts downstream customers|no alternate path^characteristic=single supply path
ring main distribution^^distribution topology^feeders form loop|closed loop supply arrangement;alternative feed direction available|load can be supplied from either side^characteristic=alternative supply path
mesh distribution network^^distribution topology^multiple interconnected feeder paths|meshed circuit topology;loads have alternate supply routes|multiple paths from sources^characteristic=multiple supply paths
transmission line sag^^line geometry^conductor hangs between supports|vertical droop of suspended conductor;depends on tensile force and weight|tension influences deflection^characteristic=vertical conductor displacement
corona discharge^^high voltage phenomenon^electric field ionizes surrounding air|gas ionization around conductor;localized partial electrical discharge|glow around high voltage conductor^cause=high local electric field
insulator string^^line component^series suspended insulator units|insulator discs connected in string;supports conductor while isolating tower|mechanical support and electrical isolation^function=electrically isolate conductor
surge arrester^^protection device^nonlinear protective impedance|voltage dependent conduction;diverts transient overvoltage current toward earth|limits surge voltage^function=limit transient overvoltage
disconnect switch^^switching equipment^provides visible isolation|isolating mechanical separation;not intended to interrupt full load current|operates after load interruption^function=electrical isolation
current transformer^^instrument transformer^primary conductor current sensed magnetically|current measuring transformer;scaled current secondary for metering|proportional secondary current^function=current measurement
voltage transformer^^instrument transformer^primary electrical voltage sensed magnetically|potential measuring transformer;scaled secondary voltage for metering|proportional secondary voltage^function=voltage measurement
overcurrent protection^^protective principle^measures magnitude of circuit current|excess current detection;trip threshold and timing comparison|operates above allowed current^stimulus=excessive current
differential protection^^protective principle^compares currents entering and leaving zone|measures current difference;internal fault yields imbalance|imbalance within protected zone^function=detect internal faults
distance protection^^protective principle^measures apparent impedance to fault|voltage current ratio measured;defined impedance zones|estimates electrical fault distance^function=detect faults within impedance zones
earth fault protection^^protective principle^detects current to ground|senses residual ground current;trips faulty circuit when ground leakage exceeds threshold|detects ground fault^stimulus=ground fault current
reverse power relay^^protection device^direction of active power monitored|power flow direction sensing;operates on unintended opposite flow|detects generator motoring^function=detect reverse active power
load flow analysis^^power system analysis^steady state network calculation|steady operating point network;solves bus voltage and power flows|bus power balance equations^product=bus voltages and line power flows
slack bus^^power flow bus type^voltage magnitude and phase angle specified|reference voltage angle;real and reactive power balance network losses|absorbs power balance mismatch^function=provide system angle reference and power balance
pv bus^voltage controlled bus^power flow bus type^active power and voltage magnitude specified|generated power and voltage fixed;reactive power and phase angle solved|unknown reactive generation^characteristic=specified active power and voltage magnitude
pq bus^load bus^power flow bus type^active and reactive power specified|fixed real and reactive demand;voltage magnitude and angle solved|unknown bus voltage^characteristic=specified real and reactive power
per unit system^^engineering normalization^quantity divided by selected base value|normalized to base quantity;dimensionless representation of engineering magnitudes|scaled numerical system^unit=dimensionless
short circuit level^^power system quantity^fault current available at bus|prospective fault strength;expressed as fault apparent power or current|depends on network source impedance^characteristic=available fault capacity
electrical load factor^^power system utilization ratio^average demand divided by peak demand|mean load over maximum load;defined over time interval|same period comparison^unit=dimensionless
demand factor^^power system utilization ratio^maximum demand divided by total connected load|peak demand relative to connected rating;coincidence of loads reduces demand|connected capacity denominator^unit=dimensionless
diversity factor^^power system utilization ratio^sum individual maxima divided by coincident system maximum|noncoincident peaks summed;system peak denominator|load peak not simultaneous^unit=dimensionless
capacity factor^^generation utilization ratio^actual energy over period|actual generated energy;divided by rated power times period|maximum possible energy denominator^unit=dimensionless
spinning reserve^^power system reserve^generation online and synchronized|connected running generators;available upward power margin|rapid increase above current output^function=respond to power imbalance
automatic generation control^^power system control^adjusts generator setpoints automatically|secondary generation regulation;restores frequency and scheduled interchange|area control error correction^function=restore scheduled power exchange and frequency
governor droop^^power system control^steady state frequency power relationship|speed changes with load;allows parallel generator load sharing|frequency deviation determines active power response^function=primary active power sharing
voltage stability^^power system stability^ability maintain acceptable bus voltages|maintains voltages after disturbances;reactive capability important|reactive power balance limits^characteristic=maintain voltage equilibrium
transient stability^^power system stability^synchronous machines retain synchronism|rotor angles remain bounded;following large network disturbance|large disturbance stability^characteristic=large disturbance rotor angle stability
power system frequency^^power system quantity^rate of ac electrical cycles|alternating voltage periodicity;affected by active generation load balance|active power imbalance changes frequency^unit=hertz
shunt capacitor bank^^compensation equipment^capacitor units connected across bus|parallel capacitance to network;provides capacitive reactive power|local reactive compensation^function=supply capacitive reactive power
shunt reactor^^compensation equipment^inductor connected in parallel with network|parallel inductance;absorbs capacitive line charging power|consumes reactive power^function=absorb reactive power
series compensation^^transmission compensation^reactive element inserted in line series|series capacitor in transmission path;changes effective line reactance|reduces equivalent inductive reactance when capacitive^function=modify line series impedance
static var compensator^^power electronic compensation^thyristor controlled reactors or switched capacitors|thyristor based shunt compensation;rapid reactive power adjustment|voltage regulation through variable susceptance^function=dynamic reactive compensation
hvdc transmission^^electric transmission class^high voltage direct current link|dc bulk transmission;converter stations at ac interfaces|ac dc conversion terminals^component=converter stations
""")
infer=G.infer
