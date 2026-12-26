# SPDX-License-Identifier: Apache-2.0
"""Network architecture and operating-system concepts, non-operational scope."""
from mmlu_r30s_common import make_graph
G=make_graph("network_systems_r30","""
physical layer^^network layer^transmission of raw bits|bit signals on physical medium;electrical optical or radio signaling|signal representation^function=transmit raw bits
data link layer^^network layer^frames over local link|link-layer frames;local addressing and media access|mac addressing^function=local link frame delivery
network layer^^network layer^logical addressing across networks|internetwork addressing;routing packets between networks|packet forwarding^function=route packets across networks
transport layer^^network layer^end-to-end process communication|process to process delivery;ports and segmentation|transport endpoint multiplexing^function=end-to-end process transport
session layer^^network layer^manages dialogues between endpoints|session establishment and termination;synchronization of communication sessions|dialogue control^function=manage application sessions
presentation layer^^network layer^data representation transformation|format conversion;syntax translation for applications|encoding of transferred data^function=translate data representations
application layer^^network layer^network services for applications|application-facing protocols;supports user-level services|application communication services^function=provide application network services
packet switching^^communication method^messages divided into packets|data split into packets;shared network resources|independent packet forwarding^characteristic=shared packet-based forwarding
circuit switching^^communication method^establishes reserved end-to-end channel|dedicated circuit;resources allocated for session duration|capacity reserved while connected^characteristic=reserved circuit
datagram service^^network service^connectionless packet delivery|no connection establishment;packets routed independently|independent forwarding decisions^characteristic=connectionless forwarding
virtual circuit service^^network service^logical route established before transfer|pre-established logical path;packets associated with virtual connection|connection identifiers used^characteristic=pre-established logical connection
encapsulation in networking^^network processing^adds protocol headers|wraps payload with control information;passes data to lower layer|nested protocol units^function=package payload with protocol information
multiplexing^^communication method^multiple signals share link|many streams share channel;combined transmission|shared communication resource^function=share channel capacity
time division multiplexing^tdm^multiplexing method^separate time slots|different scheduled intervals;users share channel by time|alternating access times^characteristic=time-separated channels
frequency division multiplexing^fdm^multiplexing method^different frequency bands|separate frequency channels;simultaneous transmission|shared medium at different frequencies^characteristic=frequency-separated channels
wavelength division multiplexing^wdm^multiplexing method^multiple optical wavelengths|different light wavelengths;shared optical fiber|one fiber carries multiple channels^characteristic=wavelength-separated optical channels
simplex communication^^communication direction^one-way transmission only|unidirectional communication;no reverse channel for data|single transmission direction^characteristic=one-way communication
half duplex^^communication direction^both communication directions possible|two-way communication;not simultaneous in both directions|one direction at a time^characteristic=alternating directions
full duplex^^communication direction^two-way communication|both directions supported;simultaneous transmission and reception|both directions active concurrently^characteristic=simultaneous directions
network bandwidth^^network quantity^maximum data transfer capacity|available link rate;bits per unit time|nominal data capacity^unit=bit per second
network throughput^^network quantity^actual data delivery rate|observed transfer rate;over a time interval|delivered bits per time^unit=bit per second
network latency^^network quantity^time elapsed during data delivery|communication delay;from transmission to reception|end-to-end delay^unit=second
network jitter^^network quantity^variation in packet delay|delay variation;successive packets arrive at irregular intervals|varying interarrival delay^characteristic=delay variability
packet loss^^network phenomenon^transmitted packets never reach destination|packets fail delivery;fraction of sent packets missing|missing packet ratio^characteristic=undelivered packets
network broadcast^^network delivery mode^one sender to all nodes in scope|all hosts within broadcast domain;common broadcast delivery|all local recipients^characteristic=delivery to all nodes in scope
network multicast^^network delivery mode^one sender to subscribed group|selected recipient group;group addressed packets|one-to-many group delivery^characteristic=delivery to group
network unicast^^network delivery mode^single sender to one recipient|one destination endpoint;point-to-point addressing|one-to-one delivery^characteristic=delivery to one recipient
network anycast^^network delivery mode^same address represents multiple endpoints|multiple destinations advertise same address;packet delivered to one selected instance|route-selected member^characteristic=one selected member among group
process^^operating system abstraction^program in execution|executing program instance;address space and execution resources|owns system resources^characteristic=executing program instance
thread^^operating system abstraction^execution stream within process|unit of execution within process;shares process address space|shares process resources^part of=process
context switch^^operating system operation^saves execution state of running task|stores processor context;restores state of another task|switches active task^function=change executing task
system call^^operating system interface^program requests kernel service|user program invokes operating system;controlled transition to privileged code|kernel handles request^function=request operating system service
kernel mode^^processor privilege mode^privileged execution state|full processor privilege;access to protected instructions and resources|can execute privileged instructions^characteristic=privileged access
user mode^^processor privilege mode^restricted privilege execution|unprivileged program execution;cannot directly execute protected instructions|limited hardware access^characteristic=restricted privilege
interrupt^^processor event^event transfers processor control|asynchronous notification;handler is invoked|interrupt service routine^effect=temporary transfer of control
page fault^^memory event^virtual page missing or invalid mapping|page access requires handling;processor traps to operating system|memory access exception^cause=page access requiring translation or recovery
translation lookaside buffer^tlb^memory component^cache of address translations|virtual-to-physical page mappings;accelerates virtual memory lookup|avoids page table lookup^function=cache address translations
memory fragmentation^^memory management phenomenon^wasted memory due to allocation pattern|unusable memory portions;space lost between or within allocations|inefficient free space^effect=unusable allocated or free memory
internal fragmentation^^memory management phenomenon^allocated block larger than request|unused space within allocated block;fixed allocation size overhead|wasted bytes inside allocation^location=within allocated blocks
external fragmentation^^memory management phenomenon^free memory divided into small holes|separate free blocks;total free space may suffice but contiguous block unavailable|no sufficiently large contiguous free block^location=between allocated blocks
demand paging^^memory management method^loads page when first referenced|fault on absent page;pages brought from backing storage as needed|load only on access^function=load virtual pages on demand
thrashing^^memory management phenomenon^excessive page faults|frequent page replacements;system spends more time paging than executing|little productive execution^effect=severe paging overhead
""")
infer=G.infer
