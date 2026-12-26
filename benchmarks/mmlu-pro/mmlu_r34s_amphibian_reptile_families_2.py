# SPDX-License-Identifier: Apache-2.0
"""Typed amphibian reptile families 2 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("amphibian_reptile_families_2_r34","""
Pythonidae^^herpetological family^classification as serpentine family;includes pythons^characteristic=classification as serpentine family;characteristic=includes pythons
Elapidae^^herpetological family^classification as serpentine family;includes cobras kraits and mambas^characteristic=classification as serpentine family;characteristic=includes cobras kraits and mambas
Viperidae^^herpetological family^classification as serpentine family;includes vipers and rattlesnakes^characteristic=classification as serpentine family;characteristic=includes vipers and rattlesnakes
Colubridae^^herpetological family^classification as serpentine family;includes racer and kingsnake genera^characteristic=classification as serpentine family;characteristic=includes racer and kingsnake genera
Natricidae^^herpetological family^classification as serpentine family;includes garter snakes and watersnakes^characteristic=classification as serpentine family;characteristic=includes garter snakes and watersnakes
Typhlopidae^^herpetological family^classification as serpentine family;includes many blindsnakes^characteristic=classification as serpentine family;characteristic=includes many blindsnakes
Leptotyphlopidae^^herpetological family^classification as serpentine family;includes threadsnakes^characteristic=classification as serpentine family;characteristic=includes threadsnakes
Ranidae^^herpetological family^classification as anuran family;includes true frogs^characteristic=classification as anuran family;characteristic=includes true frogs
Bufonidae^^herpetological family^classification as anuran family;includes true toads^characteristic=classification as anuran family;characteristic=includes true toads
Dendrobatidae^^herpetological family^classification as anuran family;includes poison dart frogs^characteristic=classification as anuran family;characteristic=includes poison dart frogs
Hylidae^^herpetological family^classification as anuran family;includes numerous treefrogs^characteristic=classification as anuran family;characteristic=includes numerous treefrogs
Microhylidae^^herpetological family^classification as anuran family;includes narrow mouthed frogs^characteristic=classification as anuran family;characteristic=includes narrow mouthed frogs
Pipidae^^herpetological family^classification as anuran family;includes African clawed frogs^characteristic=classification as anuran family;characteristic=includes African clawed frogs
Bombinatoridae^^herpetological family^classification as anuran family;includes fire bellied toads^characteristic=classification as anuran family;characteristic=includes fire bellied toads
Pelobatidae^^herpetological family^classification as anuran family;includes European spadefoot toads^characteristic=classification as anuran family;characteristic=includes European spadefoot toads
Scaphiopodidae^^herpetological family^classification as anuran family;includes North American spadefoot toads^characteristic=classification as anuran family;characteristic=includes North American spadefoot toads
Rhacophoridae^^herpetological family^classification as anuran family;includes many Asian flying frogs^characteristic=classification as anuran family;characteristic=includes many Asian flying frogs
Centrolenidae^^herpetological family^classification as anuran family;includes glass frogs^characteristic=classification as anuran family;characteristic=includes glass frogs
Leptodactylidae^^herpetological family^classification as anuran family;includes South American foam nest frogs^characteristic=classification as anuran family;characteristic=includes South American foam nest frogs
Salamandridae^^herpetological family^classification as caudate family;includes true salamanders and newts^characteristic=classification as caudate family;characteristic=includes true salamanders and newts
Ambystomatidae^^herpetological family^classification as caudate family;includes mole salamanders and axolotl^characteristic=classification as caudate family;characteristic=includes mole salamanders and axolotl
Plethodontidae^^herpetological family^classification as caudate family;includes lungless salamanders^characteristic=classification as caudate family;characteristic=includes lungless salamanders
Cryptobranchidae^^herpetological family^classification as caudate family;includes giant salamanders and hellbender^characteristic=classification as caudate family;characteristic=includes giant salamanders and hellbender
Proteidae^^herpetological family^classification as caudate family;includes mudpuppies and olm^characteristic=classification as caudate family;characteristic=includes mudpuppies and olm
Sirenidae^^herpetological family^classification as caudate family;includes sirens with reduced limbs^characteristic=classification as caudate family;characteristic=includes sirens with reduced limbs
Hynobiidae^^herpetological family^classification as caudate family;includes Asiatic salamanders^characteristic=classification as caudate family;characteristic=includes Asiatic salamanders
Amphiumidae^^herpetological family^classification as caudate family;includes amphiumas^characteristic=classification as caudate family;characteristic=includes amphiumas
Rhinatrematidae^^herpetological family^classification as gymnophionan family;includes neotropical beaked caecilians^characteristic=classification as gymnophionan family;characteristic=includes neotropical beaked caecilians
Ichthyophiidae^^herpetological family^classification as gymnophionan family;includes Asian tailed caecilians^characteristic=classification as gymnophionan family;characteristic=includes Asian tailed caecilians
Typhlonectidae^^herpetological family^classification as gymnophionan family;includes aquatic caecilians^characteristic=classification as gymnophionan family;characteristic=includes aquatic caecilians
""")
infer=G.infer
