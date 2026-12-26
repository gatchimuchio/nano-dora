# SPDX-License-Identifier: Apache-2.0
"""Typed fish families 3 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("fish_families_3_r34","""
Tetraodontidae^^fish family^classification as tetraodontiform family;includes pufferfishes^characteristic=classification as tetraodontiform family;characteristic=includes pufferfishes
Diodontidae^^fish family^classification as tetraodontiform family;includes porcupinefishes^characteristic=classification as tetraodontiform family;characteristic=includes porcupinefishes
Balistidae^^fish family^classification as tetraodontiform family;includes triggerfishes^characteristic=classification as tetraodontiform family;characteristic=includes triggerfishes
Molidae^^fish family^classification as tetraodontiform family;includes ocean sunfishes^characteristic=classification as tetraodontiform family;characteristic=includes ocean sunfishes
Ostraciidae^^fish family^classification as tetraodontiform family;includes boxfishes^characteristic=classification as tetraodontiform family;characteristic=includes boxfishes
Poeciliidae^^fish family^classification as cyprinodontiform family;includes guppies and mollies^characteristic=classification as cyprinodontiform family;characteristic=includes guppies and mollies
Cyprinodontidae^^fish family^classification as cyprinodontiform family;includes pupfishes^characteristic=classification as cyprinodontiform family;characteristic=includes pupfishes
Atherinidae^^fish family^classification as atheriniform family;includes Old World silversides^characteristic=classification as atheriniform family;characteristic=includes Old World silversides
Latimeriidae^^fish family^classification as sarcopterygian family;includes living coelacanths^characteristic=classification as sarcopterygian family;characteristic=includes living coelacanths
Neoceratodontidae^^fish family^classification as sarcopterygian family;includes Australian lungfish^characteristic=classification as sarcopterygian family;characteristic=includes Australian lungfish
Protopteridae^^fish family^classification as sarcopterygian family;includes African lungfishes^characteristic=classification as sarcopterygian family;characteristic=includes African lungfishes
""")
infer=G.infer
