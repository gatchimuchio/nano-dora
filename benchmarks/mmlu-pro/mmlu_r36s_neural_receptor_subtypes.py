# SPDX-License-Identifier: Apache-2.0
"""Typed neural receptor subtypes identities and mechanistic relations."""
from mmlu_r30s_common import make_graph
G=make_graph("neural_receptor_subtypes_r36", """
AMPA GluA1 subunit^^neural receptor subtype^fast excitatory glutamate receptor component;participates activity regulated receptor trafficking^characteristic=fast excitatory glutamate receptor component;function=participates activity regulated receptor trafficking
AMPA GluA2 subunit^^neural receptor subtype^RNA editing sensitive glutamate receptor subunit;limits calcium permeability when appropriately edited^characteristic=RNA editing sensitive glutamate receptor subunit;function=limits calcium permeability when appropriately edited
NMDA GluN1 subunit^^neural receptor subtype^obligate conventional NMDA receptor component;contributes glycine coagonist recognition^characteristic=obligate conventional NMDA receptor component;function=contributes glycine coagonist recognition
NMDA GluN2B subunit^^neural receptor subtype^NMDA receptor regulatory component;influences gating kinetics and signaling^characteristic=NMDA receptor regulatory component;function=influences gating kinetics and signaling
GABA A alpha1 subunit^^neural receptor subtype^inhibitory receptor alpha subtype;contributes fast chloride mediated synaptic transmission^characteristic=inhibitory receptor alpha subtype;function=contributes fast chloride mediated synaptic transmission
GABA A gamma2 subunit^^neural receptor subtype^inhibitory receptor accessory pore subunit;contributes clustering and benzodiazepine modulation^characteristic=inhibitory receptor accessory pore subunit;function=contributes clustering and benzodiazepine modulation
GABA B1 subunit^^neural receptor subtype^metabotropic GABA ligand binding component;forms functional dimer with GABA B2^characteristic=metabotropic GABA ligand binding component;function=forms functional dimer with GABA B2
GABA B2 subunit^^neural receptor subtype^metabotropic GABA signaling component;mediates G protein interaction^characteristic=metabotropic GABA signaling component;function=mediates G protein interaction
nicotinic alpha7 receptor^^neural receptor subtype^homomeric neuronal nicotinic subtype;forms acetylcholine gated cation channel with calcium permeability^characteristic=homomeric neuronal nicotinic subtype;function=forms acetylcholine gated cation channel with calcium permeability
nicotinic alpha4 beta2 receptor^^neural receptor subtype^heteromeric neuronal nicotinic subtype;responds to acetylcholine in central neurotransmission^characteristic=heteromeric neuronal nicotinic subtype;function=responds to acetylcholine in central neurotransmission
muscarinic M1 receptor^^neural receptor subtype^Gq coupled muscarinic subtype;activates phosphoinositide signaling^characteristic=Gq coupled muscarinic subtype;function=activates phosphoinositide signaling
muscarinic M2 receptor^^neural receptor subtype^Gi coupled muscarinic subtype;modulates cardiac and neuronal signaling^characteristic=Gi coupled muscarinic subtype;function=modulates cardiac and neuronal signaling
muscarinic M3 receptor^^neural receptor subtype^Gq coupled muscarinic subtype in glands and smooth muscle;contributes secretion and contractile responses^characteristic=Gq coupled muscarinic subtype in glands and smooth muscle;function=contributes secretion and contractile responses
dopamine D1 receptor^^neural receptor subtype^Gs or Golf coupled dopamine subtype;stimulates adenylate cyclase^characteristic=Gs or Golf coupled dopamine subtype;function=stimulates adenylate cyclase
dopamine D2 receptor^^neural receptor subtype^Gi coupled dopamine subtype;inhibits adenylate cyclase and modulates channels^characteristic=Gi coupled dopamine subtype;function=inhibits adenylate cyclase and modulates channels
serotonin 5HT1A receptor^^neural receptor subtype^Gi coupled serotonin subtype;modulates inhibitory G protein signaling^characteristic=Gi coupled serotonin subtype;function=modulates inhibitory G protein signaling
serotonin 5HT2A receptor^^neural receptor subtype^Gq coupled serotonin subtype;activates phospholipase C signaling^characteristic=Gq coupled serotonin subtype;function=activates phospholipase C signaling
serotonin 5HT3 receptor^^neural receptor subtype^ionotropic serotonin subtype;forms ligand gated cation channel^characteristic=ionotropic serotonin subtype;function=forms ligand gated cation channel
serotonin 5HT4 receptor^^neural receptor subtype^Gs coupled serotonin subtype;stimulates cyclic AMP signaling^characteristic=Gs coupled serotonin subtype;function=stimulates cyclic AMP signaling
adrenergic alpha1 receptor^^neural receptor subtype^Gq coupled adrenoceptor class;promotes phosphoinositide signaling^characteristic=Gq coupled adrenoceptor class;function=promotes phosphoinositide signaling
adrenergic alpha2 receptor^^neural receptor subtype^Gi coupled adrenoceptor class;can inhibit presynaptic transmitter release^characteristic=Gi coupled adrenoceptor class;function=can inhibit presynaptic transmitter release
adrenergic beta1 receptor^^neural receptor subtype^Gs coupled adrenoceptor prominent in heart;supports cyclic AMP linked cardiac response^characteristic=Gs coupled adrenoceptor prominent in heart;function=supports cyclic AMP linked cardiac response
adrenergic beta2 receptor^^neural receptor subtype^Gs coupled adrenoceptor prominent in smooth muscle;supports cyclic AMP associated relaxation^characteristic=Gs coupled adrenoceptor prominent in smooth muscle;function=supports cyclic AMP associated relaxation
""")
infer=G.infer
