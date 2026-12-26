# SPDX-License-Identifier: Apache-2.0
"""Digital hardware and logic circuit concepts."""
from mmlu_r30s_common import make_graph
G=make_graph("digital_logic_devices_r32","""
half adder^^digital circuit^two one bit inputs;produces sum and carry^product=one bit sum
full adder^^digital circuit^two operand bits and carry input;produces sum and carry output^product=carry out
half subtractor^^digital circuit^two one bit operand inputs;produces difference and borrow^product=borrow out
full subtractor^^digital circuit^two operand bits and borrow input;produces difference and borrow output^product=difference bit
ripple carry adder^^digital circuit^carry propagates through successive stages;delay grows with bit width^characteristic=serial carry propagation
carry lookahead adder^^digital circuit^computes carries using generate and propagate terms;reduces serial carry delay^function=parallel carry computation
carry save adder^^digital circuit^reduces multiple operands into sum and carry words;postpones carry propagation^function=multioperand addition
binary comparator^^digital circuit^compares two binary words;indicates relative magnitude^function=binary magnitude comparison
priority encoder^^digital circuit^multiple asserted input lines permitted;encodes highest priority asserted line^function=priority encoding
gray code counter^^digital circuit^adjacent state codes differ by one bit;counts in reflected binary order^characteristic=one bit state transitions
ring counter^^digital circuit^single asserted bit recirculates in shift register;number of ordinary states equals register length^characteristic=recirculating one hot state
johnson counter^^digital circuit^inverted final stage feeds initial stage;twice register length ordinary states^characteristic=twisted ring feedback
synchronous counter^^digital circuit^all storage stages share clock;logic determines state transitions^characteristic=common stage clock
asynchronous counter^ripple counter^digital circuit^output of preceding stage clocks following stage;transitions ripple across stages^characteristic=sequential clock propagation
up down counter^^digital circuit^selectable counting direction;increments or decrements stored value^function=bidirectional counting
sr latch^^storage circuit^set and reset level inputs;retains one bit state^function=binary state storage
d latch^^storage circuit^data input and level enable;transparent during active enable^characteristic=level sensitive storage
d flip flop^^storage circuit^samples data at active clock edge;stores sampled bit between edges^characteristic=edge triggered storage
jk flip flop^^storage circuit^set and reset style inputs;both asserted causes toggle^characteristic=toggle when both asserted
t flip flop^^storage circuit^toggle input with clock;changes state when toggle asserted^function=divide clock frequency by two
master slave flip flop^^storage circuit^two cascaded latches;opposite clock phases^component=two latches
parallel in serial out register^^storage circuit^loads multiple bits simultaneously;emits bits sequentially^function=parallel to serial conversion
serial in parallel out register^^storage circuit^accepts bits sequentially;exposes stored word simultaneously^function=serial to parallel conversion
schmitt trigger^^threshold circuit^different rising and falling switching thresholds;hysteresis suppresses noisy transitions^characteristic=hysteretic switching
monostable multivibrator^^timing circuit^one stable state;triggered temporary output pulse^function=pulse generation
astable multivibrator^^timing circuit^two quasi stable states;oscillates autonomously^function=oscillation
bistable multivibrator^^storage circuit^two stable states;retains state until switching input^function=binary memory
open drain output^^digital output^pulls signal low through transistor;requires external pull up for high level^component=pull up resistor
tri state buffer^^digital output^drives high or low;output also has high impedance state^characteristic=high impedance state
level shifter circuit^^digital interface^translates one logic voltage domain;interfaces circuits with differing logic levels^function=voltage domain translation
metastability^^digital phenomenon^storage timing violation near sampling edge;temporary unresolved intermediate voltage^cause=setup or hold violation
setup time^^digital timing constraint^minimum interval input remains stable before sampling edge;specified by storage element^direction=before clock edge
hold time^^digital timing constraint^minimum interval input remains stable after sampling edge;specified by storage element^direction=after clock edge
clock skew^^digital timing phenomenon^difference in clock arrival times;between sequential elements^characteristic=differential clock arrival
clock jitter^^digital timing phenomenon^temporal variation of clock edges;relative to ideal edge position^characteristic=edge time variation
fan out^^digital electrical property^number of similar logic inputs driven;limited by output load^characteristic=supported input loading
noise margin^^digital electrical property^difference between guaranteed output and input threshold;indicates tolerance to perturbation^function=quantify logic noise tolerance
hazard in logic circuit^^digital phenomenon^temporary spurious output transition;caused by unequal path delays^cause=unequal propagation delay
static one hazard^^digital phenomenon^temporary low pulse;output logically should remain high^characteristic=high low high transition
static zero hazard^^digital phenomenon^temporary high pulse;output logically should remain low^characteristic=low high low transition
""")
infer=G.infer
