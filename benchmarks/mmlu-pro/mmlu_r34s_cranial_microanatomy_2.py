# SPDX-License-Identifier: Apache-2.0
"""Typed cranial microanatomy 2 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("cranial_microanatomy_2_r34","""
striae of Retzius^^human anatomical structure^incremental enamel lines;record periodic enamel formation^characteristic=incremental enamel lines;function=record periodic enamel formation
pulp chamber^^human anatomical structure^central crown cavity;contains vascular neural dental pulp^characteristic=central crown cavity;function=contains vascular neural dental pulp
apical foramen^^human anatomical structure^opening near tooth root tip;permits pulpal neurovascular communication^characteristic=opening near tooth root tip;function=permits pulpal neurovascular communication
von Ebner gland^^human anatomical structure^lingual serous gland;secretes fluid into circumvallate trenches^characteristic=lingual serous gland;function=secretes fluid into circumvallate trenches
filiform papilla^^human anatomical structure^keratinized lingual papilla;provides friction for manipulating food^characteristic=keratinized lingual papilla;function=provides friction for manipulating food
fungiform papilla^^human anatomical structure^mushroom shaped lingual papilla;contains anterior tongue taste buds^characteristic=mushroom shaped lingual papilla;function=contains anterior tongue taste buds
foliate papilla^^human anatomical structure^posterolateral tongue fold;houses taste buds within lateral clefts^characteristic=posterolateral tongue fold;function=houses taste buds within lateral clefts
circumvallate papilla^^human anatomical structure^large lingual papilla surrounded by trench;houses taste buds along trench walls^characteristic=large lingual papilla surrounded by trench;function=houses taste buds along trench walls
""")
infer=G.infer
