# SPDX-License-Identifier: Apache-2.0
"""Computer execution microarchitecture and memory mechanisms."""
from mmlu_r30s_common import make_graph
G=make_graph("computer_architecture_advanced_r32","""
instruction set architecture^^computer architecture^programmer visible instruction semantics;specifies architectural state and operations^characteristic=machine programmer interface
microarchitecture^^computer architecture^internal implementation organization;realizes instruction set semantics^function=implement instruction set
hardwired control^^processor implementation^control signals from fixed combinational sequencing;contrasts programmable control store^characteristic=fixed control logic
microprogrammed control^^processor implementation^control words stored in control memory;microinstructions sequence datapath actions^component=control store
superscalar processor^^processor organization^issues multiple instructions per cycle;multiple execution resources^characteristic=multiple issue
very long instruction word^vliw^processor organization^compiler schedules parallel operations;long instruction encodes operation bundle^characteristic=static multiple issue
out of order execution^^processor mechanism^executes ready operations before stalled older operations;preserves architectural ordering at retirement^function=exploit instruction parallelism
register renaming^^processor mechanism^maps architectural registers to physical registers;removes name based anti and output dependencies^function=eliminate false dependencies
reorder buffer^^processor structure^holds in flight instruction results;commits results in program order^function=ordered retirement
reservation station^^processor structure^holds operation and operand availability;issues ready operations to execution units^function=dynamic instruction scheduling
scoreboarding^^processor mechanism^centralized tracking of resource and dependency status;controls issue and execution order^function=dynamic hazard tracking
tomasulo algorithm^^processor mechanism^reservation stations with operand tags;uses implicit register renaming^function=dynamic instruction scheduling
read after write hazard^^pipeline hazard^reader depends on prior writer;true data dependence^characteristic=true dependency
write after read hazard^^pipeline hazard^later writer may overwrite value needed by prior reader;anti dependence^characteristic=anti dependency
write after write hazard^^pipeline hazard^multiple writers to same destination;requires correct final write ordering^characteristic=output dependency
control hazard^^pipeline hazard^next instruction address depends on branch outcome;fetch may follow wrong path^cause=unresolved control transfer
structural hazard^^pipeline hazard^simultaneous demand for insufficient hardware resources;one operation must wait^cause=resource conflict
operand forwarding^^pipeline mechanism^routes result directly to dependent operation;avoids waiting for register writeback^function=reduce data stalls
branch target buffer^^processor structure^caches predicted branch target addresses;used by fetch stage^function=branch target prediction
return address stack^^processor structure^pushes call return addresses;predicts return targets with last in first out order^function=return target prediction
local branch predictor^^processor mechanism^tracks outcome patterns per individual branch;uses branch local history^function=conditional branch prediction
global branch predictor^^processor mechanism^uses history of recent branch outcomes across branches;captures interbranch correlation^function=conditional branch prediction
speculative execution^^processor mechanism^executes before uncertainty resolved;discards work following misprediction^function=hide control latency
direct mapped cache^^cache organization^each memory block maps to one cache line;single candidate location^characteristic=one way per set
fully associative cache^^cache organization^block may occupy any available line;all tags searched^characteristic=single unrestricted set
set associative cache^^cache organization^block maps to a particular set;multiple candidate ways within set^characteristic=multiple ways per set
write through cache^^cache policy^writes update lower memory immediately;cache often buffers outgoing writes^function=propagate writes immediately
write back cache^^cache policy^modified line marked dirty;lower memory updated on replacement or flush^characteristic=dirty write deferred
write allocate cache^^cache policy^write miss fetches or allocates line;store then updates cached line^characteristic=allocate on write miss
no write allocate cache^^cache policy^write miss updates lower layer;does not reserve cache line^characteristic=bypass on write miss
compulsory cache miss^^cache phenomenon^first reference to previously unseen block;cold start event^cause=first block access
capacity cache miss^^cache phenomenon^working set exceeds cache capacity;may occur even with full associativity^cause=insufficient cache capacity
conflict cache miss^^cache phenomenon^multiple active blocks map to same limited set;avoidable by sufficient associativity^cause=cache mapping collision
victim cache^^cache structure^small buffer of recently evicted cache lines;checked before lower memory fetch^function=reduce conflict misses
cache coherence^^multiprocessor mechanism^maintains consistent cached copies of shared locations;coordinates updates or invalidations^function=consistent shared cache values
false sharing^independent variable cache contention^multiprocessor phenomenon^processors update distinct data on same cache line;coherence traffic despite distinct locations^cause=shared cache line
memory consistency model^^multiprocessor model^defines allowable order of memory operations observed;constrains visibility across processors^function=specify observable memory ordering
memory barrier^^processor instruction^restricts reordering of memory operations;enforces specified ordering constraints^function=memory ordering enforcement
page table walk^^memory management operation^traverses translation table entries;resolves virtual address mapping^function=virtual address translation
direct memory access^^computer mechanism^device transfers data to memory;avoids per word cpu copying^function=bulk device memory transfer
memory mapped io^^computer mechanism^device registers occupy memory address space;accessed through loads and stores^characteristic=shared address space
interrupt vector^^processor structure^maps interrupt identifier to handler;determines service routine entry^function=interrupt dispatch
""")
infer=G.infer
