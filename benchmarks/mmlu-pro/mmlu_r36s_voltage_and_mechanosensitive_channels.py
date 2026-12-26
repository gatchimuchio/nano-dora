# SPDX-License-Identifier: Apache-2.0
"""Typed voltage and mechanosensitive channels identities and mechanistic relations."""
from mmlu_r30s_common import make_graph
G=make_graph("voltage_and_mechanosensitive_channels_r36", """
Nav1 1^^membrane ion channel subtype^sodium channel enriched in selected inhibitory interneurons;supports action potential firing^characteristic=sodium channel enriched in selected inhibitory interneurons;function=supports action potential firing
Nav1 2^^membrane ion channel subtype^sodium channel prominent in central neurons;contributes excitability and propagation^characteristic=sodium channel prominent in central neurons;function=contributes excitability and propagation
Nav1 4^^membrane ion channel subtype^skeletal muscle voltage gated sodium channel;generates regenerative muscle depolarization^characteristic=skeletal muscle voltage gated sodium channel;function=generates regenerative muscle depolarization
Nav1 5^^membrane ion channel subtype^principal cardiac voltage gated sodium channel;contributes rapid cardiac upstroke^characteristic=principal cardiac voltage gated sodium channel;function=contributes rapid cardiac upstroke
Nav1 6^^membrane ion channel subtype^sodium channel enriched at mature axonal nodes;supports saltatory conduction^characteristic=sodium channel enriched at mature axonal nodes;function=supports saltatory conduction
Nav1 7^^membrane ion channel subtype^sodium channel prominent in sensory neurons;amplifies subthreshold nociceptor depolarization^characteristic=sodium channel prominent in sensory neurons;function=amplifies subthreshold nociceptor depolarization
Nav1 8^^membrane ion channel subtype^tetrodotoxin resistant sensory sodium channel;supports nociceptor action potential depolarization^characteristic=tetrodotoxin resistant sensory sodium channel;function=supports nociceptor action potential depolarization
Cav1 1^^membrane ion channel subtype^skeletal muscle L type calcium channel;acts as voltage sensor coupled to ryanodine receptor^characteristic=skeletal muscle L type calcium channel;function=acts as voltage sensor coupled to ryanodine receptor
Cav1 2^^membrane ion channel subtype^L type calcium channel prominent in cardiac and smooth muscle;contributes calcium entry during depolarization^characteristic=L type calcium channel prominent in cardiac and smooth muscle;function=contributes calcium entry during depolarization
Cav1 3^^membrane ion channel subtype^low threshold L type calcium channel subtype;contributes pacemaker and sensory activity^characteristic=low threshold L type calcium channel subtype;function=contributes pacemaker and sensory activity
Cav2 1^^membrane ion channel subtype^P Q type calcium channel;supports transmitter release at selected synapses^characteristic=P Q type calcium channel;function=supports transmitter release at selected synapses
Cav2 2^^membrane ion channel subtype^N type presynaptic calcium channel;couples depolarization with transmitter release^characteristic=N type presynaptic calcium channel;function=couples depolarization with transmitter release
Cav3 1^^membrane ion channel subtype^T type low voltage activated calcium channel;supports low threshold spikes^characteristic=T type low voltage activated calcium channel;function=supports low threshold spikes
Kv1 2^^membrane ion channel subtype^voltage gated delayed rectifier potassium channel;regulates neuronal excitability^characteristic=voltage gated delayed rectifier potassium channel;function=regulates neuronal excitability
Kv2 1^^membrane ion channel subtype^delayed rectifier potassium channel in neurons;participates repolarization^characteristic=delayed rectifier potassium channel in neurons;function=participates repolarization
Kv3 1^^membrane ion channel subtype^rapid activating and deactivating potassium channel;supports high frequency interneuron firing^characteristic=rapid activating and deactivating potassium channel;function=supports high frequency interneuron firing
Kv4 2^^membrane ion channel subtype^transient outward potassium channel in neurons;contributes dendritic A type current^characteristic=transient outward potassium channel in neurons;function=contributes dendritic A type current
KCNQ1 channel^^membrane ion channel subtype^cardiac slow delayed rectifier component;forms regulated complexes with accessory subunits^characteristic=cardiac slow delayed rectifier component;function=forms regulated complexes with accessory subunits
KCNQ2 channel^^membrane ion channel subtype^neuronal M current potassium channel;stabilizes subthreshold excitability^characteristic=neuronal M current potassium channel;function=stabilizes subthreshold excitability
hERG channel^^membrane ion channel subtype^rapid delayed rectifier potassium channel;contributes ventricular repolarization^characteristic=rapid delayed rectifier potassium channel;function=contributes ventricular repolarization
HCN4 channel^^membrane ion channel subtype^hyperpolarization activated cyclic nucleotide regulated channel;contributes pacemaker current^characteristic=hyperpolarization activated cyclic nucleotide regulated channel;function=contributes pacemaker current
Piezo1 channel^^membrane ion channel subtype^mechanically activated cation channel;transduces membrane tension into ionic current^characteristic=mechanically activated cation channel;function=transduces membrane tension into ionic current
Piezo2 channel^^membrane ion channel subtype^mechanically activated sensory cation channel;contributes touch and proprioception^characteristic=mechanically activated sensory cation channel;function=contributes touch and proprioception
""")
infer=G.infer
